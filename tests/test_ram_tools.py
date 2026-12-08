"""Tests for the RAM snapshot, narrowing, and steering scripts, on synthetic bytes only."""

from __future__ import annotations

import pytest

from retrosave.emulator_link import RAM_BASE, RAM_SIZE
from retrosave.narrow_ram import describe, load_snapshots, narrow, parse_rule
from retrosave.redux_control import format_values, parse_show, parse_step
from retrosave.snapshot_ram import save_snapshot
from retrosave.steer import Controls, choose_presses, read_position, steer


def _snapshot(values: dict[int, bytes], size: int = 64) -> bytes:
    data = bytearray(size)
    for offset, raw in values.items():
        data[offset : offset + len(raw)] = raw
    return bytes(data)


def test_save_snapshot_numbers_and_labels(tmp_path):
    first = save_snapshot(tmp_path, "Facing down!", b"\x01")
    second = save_snapshot(tmp_path, "  ", b"\x02")
    assert first.name == "001-facing-down.bin"
    assert second.name == "002-unlabeled.bin"
    assert second.read_bytes() == b"\x02"


def test_load_snapshots_keys_by_number(tmp_path):
    (tmp_path / "001-a.bin").write_bytes(b"a")
    (tmp_path / "010-b.bin").write_bytes(b"b")
    (tmp_path / "notes.txt").write_bytes(b"x")
    assert load_snapshots(tmp_path) == {1: b"a", 10: b"b"}
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(ValueError):
        load_snapshots(empty)


def test_parse_rule():
    assert parse_rule("same:1,3") == ("same", 1, 3)
    with pytest.raises(ValueError):
        parse_rule("same:1")


def test_narrow_keeps_values_that_change_and_return():
    snapshots = {
        1: _snapshot({8: b"\x00", 9: b"\x05", 10: b"\x07"}),
        2: _snapshot({8: b"\x01", 9: b"\x06", 10: b"\x07"}),
        3: _snapshot({8: b"\x00", 9: b"\x07", 10: b"\x07"}),
    }
    assert narrow(snapshots, [parse_rule("diff:1,2"), parse_rule("same:1,3")]) == [8]
    assert narrow(snapshots, [parse_rule("up:1,2"), parse_rule("up:2,3")]) == [9]


def test_narrow_signed_words():
    minus = (-5).to_bytes(4, "little", signed=True)
    plus = (3).to_bytes(4, "little", signed=True)
    snapshots = {1: _snapshot({16: minus}), 2: _snapshot({16: plus})}
    assert narrow(snapshots, [parse_rule("up:1,2")], width=4, signed=True) == [16]
    # Unsigned, -5 is a large number, so the value went down.
    assert narrow(snapshots, [parse_rule("down:1,2")], width=4) == [16]


def test_narrow_unknown_snapshot():
    with pytest.raises(ValueError):
        narrow({1: bytes(4)}, [parse_rule("same:1,2")])


def test_describe_lists_addresses_and_limit():
    snapshots = {1: _snapshot({}), 2: _snapshot({4: b"\x09"})}
    lines = describe(snapshots, [4, 5, 6], 1, False, limit=1)
    assert lines[0].startswith("3 addresses pass")
    assert lines[1] == f"{RAM_BASE + 4:#010x}\t0\t9"
    assert "2 more" in lines[2]


def test_redux_control_parsing():
    assert parse_step("UP:4") == ("up", 4)
    assert parse_step("cross") == ("cross", None)
    assert parse_show("0x80071A5C") == (0x80071A5C, 4)
    assert parse_show("0x80071A38:1") == (0x80071A38, 1)
    with pytest.raises(ValueError):
        parse_show("0x80071A38:3")


def test_format_values():
    ram = bytearray(RAM_SIZE)
    ram[0x100:0x104] = (-2).to_bytes(4, "little", signed=True)
    [line] = format_values(bytes(ram), [(RAM_BASE + 0x100, 4)])
    assert line == "0x80000100: 4294967294 (signed -2, bytes fe ff ff ff)"


def test_choose_presses_larger_gap_first():
    controls = Controls()
    assert choose_presses(0, 0, 100, -30, 12, controls) == [("RIGHT", 8), ("DOWN", 4)]
    assert choose_presses(0, 0, -5, 200, 12, controls) == [("UP", 8)]
    assert choose_presses(0, 0, 12, -12, 12, controls) == []


class _FakeGame:
    """A character on a grid that moves 10 units per press, with a wall at x = 50."""

    def __init__(self, x: int, z: int) -> None:
        self.x, self.z = x, z
        self.presses: list[str] = []

    def read_ram(self) -> bytes:
        ram = bytearray(RAM_SIZE)
        ram[0x100:0x104] = self.x.to_bytes(4, "little", signed=True)
        ram[0x108:0x10C] = self.z.to_bytes(4, "little", signed=True)
        return bytes(ram)

    def tap(self, button: str, frames: int, settle: int = 2) -> None:
        self.presses.append(button)
        step = {"RIGHT": (10, 0), "LEFT": (-10, 0), "UP": (0, 10), "DOWN": (0, -10)}[button]
        if self.x + step[0] <= 50:
            self.x += step[0]
            self.z += step[1]


def test_read_position_signed():
    game = _FakeGame(-1115, -607)
    assert read_position(game.read_ram(), RAM_BASE + 0x100, RAM_BASE + 0x108) == (-1115, -607)


def test_steer_reaches_target():
    game = _FakeGame(0, 0)
    position, presses, reached = steer(game, (-40, 30), RAM_BASE + 0x100, RAM_BASE + 0x108,
                                       tolerance=5)
    assert reached and position == (-40, 30) and presses == 7


def test_steer_stops_when_blocked():
    game = _FakeGame(0, 0)
    position, _, reached = steer(game, (200, 0), RAM_BASE + 0x100, RAM_BASE + 0x108)
    assert not reached and position == (50, 0)


def test_steer_gives_up_after_max_presses():
    game = _FakeGame(0, 0)
    _, presses, reached = steer(game, (0, 500), RAM_BASE + 0x100, RAM_BASE + 0x108,
                                max_presses=3)
    assert not reached and presses == 3
