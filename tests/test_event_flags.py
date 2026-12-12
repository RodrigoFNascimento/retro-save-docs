"""Tests for the event flag scan, on synthetic bytes only."""

from __future__ import annotations

import struct

import pytest

from retrosave.event_flags import (
    AREA_HEAD_SIZE,
    TRIGGER_SIZE,
    ZONE_SIZE,
    EventDataError,
    Step,
    c_table,
    format_flags,
    scan,
    script_steps,
    step_flag_uses,
    treasure_zones,
    trigger_entries,
    unpack_window,
)


def _step(kind, command=0, operand=0, x=0, y=0):
    return struct.pack("<BBBBhhii", kind, 0xFF, 0xFF, 0, command, operand, x, y)


def _block(steps: bytes, marked: int = 1) -> bytes:
    """A script block with two entries: a dummy one, then the steps in entry `marked`."""
    slots = [0] * 24
    slots[marked] = 0x4000
    entries = [b"\x00" * 8, steps]
    if marked == 0:
        entries.reverse()
    offsets = [0, len(entries[0]), len(entries[0]) + len(entries[1])]
    head = struct.pack("<Hh", 0, len(offsets) - 1) + struct.pack("<24h", *slots)
    return head + struct.pack(f"<{len(offsets)}i", *offsets) + b"".join(entries)


def _trigger(event=5, place=0x3F, need=(), clear=(), story=(0x3FF, 0x3FF), flags=0x7FFC3800,
             bond=(0xFF, 0), window=0x3FFFFFFF):
    def pack(ids):
        ids = list(ids) + [0x3FF] * (3 - len(ids))
        return ids[0] | ids[1] << 10 | ids[2] << 20
    return struct.pack(
        "<HBBHHIBBHIIIIBBBB", event | place << 10, 0xFF, 0xFF, 0xFF, 0xFF, window, 0x77,
        bond[0], bond[1], pack(need), pack(clear), story[0] | story[1] << 10, flags, 0, 0xFF, 2, 0)


def test_script_steps_reads_the_marked_entry_up_to_the_end():
    steps = _step(66, 0, 1, 0xA5) + _step(13, 0x31 + 0x40, x=0, y=1) + _step(0xFF) + _step(66, 0, 1, 0x99)
    parsed = script_steps(_block(steps))
    assert [s.type for s in parsed] == [66, 13]
    assert parsed[0].x == 0xA5


def test_script_steps_without_a_marked_entry_is_an_error():
    block = bytearray(_block(_step(0xFF)))
    struct.pack_into("<h", block, 4 + 2, 0)
    with pytest.raises(EventDataError):
        script_steps(bytes(block))


@pytest.mark.parametrize("step, expected", [
    (Step(0, 66, 0, 1, 0xA5, 0), [(0xA5, "sets")]),
    (Step(0, 66, 0, 0, 0xA5, 0), [(0xA5, "clears")]),
    (Step(0, 66, 1, 0, 0xA5, 0), [(0xA5, "tests")]),
    (Step(0, 13, 0x31, 0, 0, 1), [(0x01, "tests")]),
    (Step(0, 19, 0x30 + 0x2EF, 0, 1, 0), [(0x2EF, "sets")]),
    (Step(0, 19, 0x30 + 0x2F0, 0, 1, 0), []),
    (Step(0, 19, 0x30, 0, 1, 0), []),
    (Step(0, 50, 20, 0, 0, 0), [(0xFB + 20, "is the done flag of the event started by")]),
    (Step(0, 50, 3, 0, 1, 0), []),
    (Step(0, 3, 0x40, 0, 0, 0), []),
])
def test_step_flag_uses(step, expected):
    assert step_flag_uses(step) == expected


def test_trigger_entries_unpack_ids_and_stop_at_the_end_marker():
    table = _trigger(event=20, place=2, need=(1, 2), clear=(7,), story=(0x10, 0x3FF)) + b"\xff\xff" + b"\x00" * 34
    (trigger,) = trigger_entries(table)
    assert (trigger.event, trigger.place, trigger.done_flag) == (20, 2, 0xFB + 20)
    assert trigger.need_set == (0xFC, 0xFD)
    assert trigger.need_clear == (0x102,)
    assert (trigger.story_set, trigger.story_clear) == (0xD8, None)


def test_trigger_describe_names_the_conditions():
    (trigger,) = trigger_entries(_trigger(bond=(14, 15000), flags=0x7FFC3800 | 0x8000,
                                          window=(31 << 25) | (31 << 20) | (31 << 15) | (31 << 10) | (14 << 5) | 3))
    text = trigger.describe()
    assert "villager 14's bond at least 15000" in text
    assert "14:00 to 16:59" in text
    assert "repeatable" in text
    assert "season" not in text


def test_unpack_window():
    packed = (2 << 25) | (31 << 20) | (14 << 15) | (0 << 10) | (31 << 5) | 0
    assert unpack_window(packed) == (1, None, (13, 0), None)


def test_treasure_zones():
    area = bytearray(AREA_HEAD_SIZE + 50 * ZONE_SIZE)
    struct.pack_into("<HHhH", area, AREA_HEAD_SIZE + 3 * ZONE_SIZE, 0x4000, 48, 0x67, 0)
    struct.pack_into("<HHhH", area, AREA_HEAD_SIZE + 4 * ZONE_SIZE, 0, 48, -1, 0xFFFF)
    struct.pack_into("<HHhH", area, AREA_HEAD_SIZE + 5 * ZONE_SIZE, 0x4000, 2, 0x66, 1)
    assert treasure_zones(bytes(area)) == [(3, 0xA1, 0x67)]


def test_c_table_reads_one_array():
    text = "static u32 other[2] = {0x1, 0x2};\nstatic s32 wanted[3] = {\n    0x00000,\n    0x07800, 0x0D000,\n};"
    assert c_table(text, "wanted") == [0, 0x7800, 0xD000]
    with pytest.raises(EventDataError):
        c_table(text, "missing")


def test_scan_joins_scripts_triggers_and_zones():
    block = _block(_step(66, 0, 1, 0x1C1) + _step(0xFF))
    area = bytearray(AREA_HEAD_SIZE + 50 * ZONE_SIZE)
    struct.pack_into("<HHhH", area, AREA_HEAD_SIZE, 0x4000, 48, 0x66, 1)
    triggers = _trigger(event=7, need=(12,)) + _trigger(event=430, flags=0x7FFC3800 | 0x8000) + b"\xff\xff"
    triggers += b"\x00" * (-len(triggers) % 0x800)
    section_at = 0x800
    trigger_at = section_at + 0x1000
    end = trigger_at + len(triggers)
    script_at = end
    archive = bytearray(script_at + len(block))
    archive[section_at:section_at + len(area)] = area
    archive[trigger_at:trigger_at + len(triggers)] = triggers
    archive[script_at:] = block
    members = [0] * 12 + [script_at, len(archive)]
    sections = [section_at, trigger_at, trigger_at, trigger_at + TRIGGER_SIZE * 3, end]
    report = scan(bytes(archive), members, [0, len(block)], sections)
    assert report.scripts == 1 and report.sections == 1
    lines = "\n".join(format_flags(report))
    assert "0x1c1: sets script 0 step 0" in lines
    assert "0x0a2: set by picking up item 0x66 section 0 zone 0" in lines
    assert "0x107: needs set event 7's trigger" in lines
    assert "0x102: is the done flag of event 7" in lines
    assert "0x2a9: is left alone by event 430" in lines


def _checkout(path):
    script = path / "src/overlay/11_GF_FARM/event/event_script.c"
    script.parent.mkdir(parents=True)
    script.write_text("", encoding="utf-8")
    return path


def test_find_decomp_takes_the_given_folder_or_the_default(tmp_path):
    from retrosave.event_flags import find_decomp
    given = _checkout(tmp_path / "given")
    default = _checkout(tmp_path / "default")
    assert find_decomp(given, default) == given
    assert find_decomp(None, default) == default


def test_find_decomp_says_how_to_clone_it(tmp_path):
    from retrosave.event_flags import DECOMP_COMMIT, find_decomp
    with pytest.raises(EventDataError, match="the default folder") as error:
        find_decomp(None, tmp_path / "missing")
    assert "git clone https://github.com/coalslav/hmbtn-decomp.git" in str(error.value)
    assert f"checkout {DECOMP_COMMIT}" in str(error.value)
    with pytest.raises(EventDataError, match="the folder you gave"):
        find_decomp(tmp_path, tmp_path / "missing")


@pytest.mark.parametrize("commit, warned", [(None, False), ("a2dd23e4554154bb34a4c8a09d1a74b4039028dc", False),
                                            ("0123456789ab" + "0" * 28, True)])
def test_check_decomp_warns_about_another_commit(tmp_path, monkeypatch, capsys, commit, warned):
    from retrosave import event_flags
    _checkout(tmp_path)
    monkeypatch.setattr(event_flags, "decomp_commit", lambda path: commit)
    assert event_flags.check_decomp(tmp_path) == tmp_path
    assert ("not the cited a2dd23e45541" in capsys.readouterr().err) == warned
