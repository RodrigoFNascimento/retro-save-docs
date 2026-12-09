"""Tests for the RAM snapshot, narrowing, and steering scripts, on synthetic bytes only."""

from __future__ import annotations

import pytest

from retrosave.emulator_link import RAM_BASE, LinkError, WalkStatus
from retrosave.narrow_ram import describe, load_snapshots, narrow, parse_rule
from retrosave.redux_control import format_value, parse_show, parse_step
from retrosave.snapshot_ram import save_snapshot
from retrosave.steer import Controls, steer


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


def test_format_value():
    line = format_value(RAM_BASE + 0x100, (-2).to_bytes(4, "little", signed=True))
    assert line == "0x80000100: 4294967294 (signed -2, bytes fe ff ff ff)"


class _FakeWalker:
    """Answers walk requests with a fixed series of statuses."""

    def __init__(self, statuses: list[str]) -> None:
        self.statuses = [WalkStatus.parse(s) for s in statuses]
        self.walks: list[tuple] = []
        self.stopped = False

    def walk(self, *args, **options):
        self.walks.append((args, options))
        return self.statuses[0]

    def walk_status(self):
        return self.statuses.pop(0) if len(self.statuses) > 1 else self.statuses[0]

    def stop_walk(self):
        self.stopped = True
        return WalkStatus("stopped", 0, 0, 0)


def test_steer_waits_until_the_walk_ends():
    walker = _FakeWalker(["walking 0 0 0", "walking 10 0 5", "reached 40 0 9"])
    status = steer(walker, (40, 0), RAM_BASE + 0x100, RAM_BASE + 0x108, tolerance=21,
                   controls=Controls(z_plus="DOWN", z_minus="UP"), run=True, poll=0)
    assert status == WalkStatus("reached", 40, 0, 9)
    [(args, options)] = walker.walks
    assert args == (RAM_BASE + 0x100, RAM_BASE + 0x108, 40, 0)
    assert options["tolerance"] == 21 and options["run"] is True
    assert (options["zplus"], options["zminus"]) == ("DOWN", "UP")


def test_steer_reports_a_blocked_walk():
    walker = _FakeWalker(["walking 0 0 0", "blocked 50 0 30"])
    status = steer(walker, (200, 0), RAM_BASE + 0x100, RAM_BASE + 0x108, poll=0)
    assert status.state == "blocked" and status.x == 50


def test_steer_stops_a_walk_that_never_ends():
    walker = _FakeWalker(["walking 0 0 0"])
    with pytest.raises(LinkError):
        steer(walker, (200, 0), RAM_BASE + 0x100, RAM_BASE + 0x108, poll=0, timeout=0)
    assert walker.stopped
