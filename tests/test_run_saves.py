"""Tests for running a card's saves on several copies, on synthetic bytes only."""

from __future__ import annotations

import struct
import threading
import time

import pytest

from retrosave.emulator_link import LinkError
from retrosave.run_saves import (
    HERO_POSITION,
    LOCK_PORT,
    CopiesInUse,
    Job,
    StateBlock,
    changes,
    claim,
    move_hero,
    parse_jobs,
    parse_step,
    run_jobs,
    run_save,
    settings,
)

BLOCK = StateBlock(0x80010000, 0x10, 0x20, ((0x12, 0x14),))


class FakeClient:
    """RAM that a test can change when a button is pressed."""

    def __init__(self, size: int = 0x70000) -> None:
        self.ram = bytearray(size)
        self.pressed: list[tuple[str, int]] = []
        self.on_press: dict[str, tuple[int, bytes]] = {}

    def read_ram(self) -> bytes:
        return bytes(self.ram)

    def read(self, address: int, size: int) -> bytes:
        return bytes(self.ram[address & 0x1FFFFF:][:size])

    def write_ram(self, address: int, data: bytes) -> None:
        start = address & 0x1FFFFF
        self.ram[start:start + len(data)] = data

    def press(self, button: str, frames: int) -> None:
        self.pressed.append((button, frames))
        if button in self.on_press:
            self.write_ram(*self.on_press[button])

    def screenshot(self) -> bytes:
        return b"png"


class FakeDriver:
    def __init__(self) -> None:
        self.waited: list[int] = []
        self.picked: list[int] = []

    def wait(self, frames: int) -> None:
        self.waited.append(frames)

    def pick(self, profile, number: int) -> None:
        self.picked.append(number)


class FakeCopy:
    profile = None

    def __init__(self) -> None:
        self.client, self.driver = FakeClient(), FakeDriver()
        self.started = self.stopped = 0

    def start(self) -> None:
        self.started += 1

    def stop(self) -> None:
        self.stopped += 1

    def to_list(self) -> None:
        pass


def test_parses_jobs_for_several_saves():
    assert parse_jobs(["1/3 DOWN:8 poke:80010011:ff", "0 w:60"]) == [
        Job(1, (("DOWN", "8"), ("poke", "80010011", "ff"))),
        Job(3, (("DOWN", "8"), ("poke", "80010011", "ff"))),
        Job(0, (("w", "60"),)),
    ]


@pytest.mark.parametrize("text", ["jump", "w", "w:x", "poke:1", "poke:80010000:f", "peek:zz:1",
                                  "tp:5", "DOWN:a", "DOWN:1:2:3", "diff:1", "shot"])
def test_rejects_a_step_that_cannot_run(text):
    with pytest.raises(ValueError):
        parse_step(text)


def test_lists_changes_outside_the_skipped_ranges():
    assert changes(b"\0\1\2\3", b"\0\5\6\3", 0x10) == "11:01>05 12:02>06"
    assert changes(b"\0\1\2\3", b"\0\5\6\3", 0x10, [(0x12, 0x14)]) == "11:01>05"


def test_settings_give_each_copy_its_own_ports():
    source = {"emulator": {"Debug": {"WebServerPort": 8080}}, "SPU": {"Mute": False}}
    first, second = settings(source, 0), settings(source, 1)
    ports = [made["emulator"]["Debug"][name] for made in (first, second)
             for name in ("WebServerPort", "GdbServerPort")]
    assert len(set(ports)) == 4
    assert first["SPU"]["Mute"] is True
    assert first["emulator"]["Dynarec"] is True
    assert settings(source, 0, interpreter=True)["emulator"]["Dynarec"] is False
    assert source == {"emulator": {"Debug": {"WebServerPort": 8080}}, "SPU": {"Mute": False}}


def test_run_save_prints_what_changed(tmp_path):
    copy = FakeCopy()
    saved = bytes(0x20)
    copy.client.on_press = {"CROSS": (0x80010011, b"\5\6")}
    job = parse_jobs(["2 chg:a CROSS:8:30 chg:b poke:80010018:07 diff peek:18:2 shot:one ram:two"])[0]
    line = run_save(copy, job, BLOCK, saved, tmp_path)
    assert line == "save 2: b 11:00>05 | diff 11:00>05 18:00>07 | 18=0700"
    assert copy.driver.picked == [2]
    assert copy.driver.waited == [38]
    assert (tmp_path / "one.png").read_bytes() == b"png"
    assert (tmp_path / "two.bin").stat().st_size == 0x70000
    assert (tmp_path / "r2.png").exists()


def test_run_save_can_stay_at_the_list(tmp_path):
    copy = FakeCopy()
    run_save(copy, parse_jobs(["0 w:5"])[0], BLOCK, None, tmp_path)
    assert copy.driver.picked == []
    with pytest.raises(ValueError, match="diff"):
        run_save(copy, parse_jobs(["0 diff"])[0], BLOCK, None, tmp_path)


def test_move_hero_writes_every_record_of_the_position():
    copy = FakeCopy()
    old = struct.pack("<ii", 40 << 16, 56 << 16)
    copy.client.write_ram(HERO_POSITION, struct.pack("<hh", 40, 56))
    for address in (0x80030000, 0x80048004):
        copy.client.write_ram(address, old)
    move_hero(copy, 8, 16)
    for address in (0x80030000, 0x80048004):
        assert copy.client.read(address, 8) == struct.pack("<ii", 8 << 16, 16 << 16)


def test_a_copy_starts_again_after_a_failure():
    copy = FakeCopy()
    lines = []

    def work(_, job):
        if job == "bad":
            raise LinkError("gone")
        return f"done {job}"

    run_jobs(["a", "bad", "b"], [copy], work, lines.append)
    assert lines == ["done a", "FAIL bad LinkError: gone", "done b"]
    assert copy.started == 2
    assert copy.stopped == 2


def test_the_time_limit_stops_the_copies():
    copy = FakeCopy()
    stopped = threading.Event()
    copy.stop = stopped.set
    lines = []

    def work(_, job):
        assert stopped.wait(10)
        raise LinkError("closed")

    begun = time.monotonic()
    run_jobs(["a", "b"], [copy], work, lines.append, limit=0.05)
    assert time.monotonic() - begun < 5
    assert lines[0].startswith("FAIL a")
    assert "1 jobs not started" in lines[-1]


def test_a_run_can_be_stopped_between_jobs():
    lines = []
    run_jobs(["a", "b"], [FakeCopy()], lambda _, job: job, lines.append, stopping=lambda: bool(lines))
    assert lines == ["a"]


def test_a_failure_prints_only_the_start_of_a_long_job():
    def work(_, job):
        raise LinkError("closed")

    lines = []
    run_jobs(["a" * 9000], [FakeCopy()], work, lines.append)
    assert lines[0].startswith("FAIL aaa")
    assert len(lines[0]) < 200


def test_two_runs_cannot_share_a_copy(monkeypatch):
    # A range that a real run doesn't use.
    monkeypatch.setattr("retrosave.run_saves.LOCK_PORT", LOCK_PORT + 500)
    held = claim([1])
    try:
        with pytest.raises(CopiesInUse, match="copy 1"):
            claim([0, 1])
        for lock in claim([0]):
            lock.close()
    finally:
        for lock in held:
            lock.close()
