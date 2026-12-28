"""Tests for reading event scripts and areas, on synthetic bytes only."""

from __future__ import annotations

import struct

import pytest

from retrosave.area_zones import AREA_SIZE, HEAD_SIZE, ZONE_COUNT, ZONE_SIZE
from retrosave.disc_data import (
    MESSAGE_MEMBERS,
    MESSAGE_SIZE,
    MESSAGE_TEXT_AT,
    DiscData,
    Levels,
    c_enum,
    c_names,
    decode_text,
    describe_step,
    find_path,
    find_uses,
    format_scripts,
    format_zones,
    zone_kind,
)
from retrosave.event_flags import SCRIPT_MEMBER, EventDataError, Step


def _step(kind, command=0, operand=0, x=0, y=0, done=0xFF, other=0xFF, flags=0):
    return struct.pack("<BBBBhhii", kind, done, other, flags, command, operand, x, y)


def _block(steps: bytes) -> bytes:
    """A script block whose only entry, slot 0, holds the steps and an end step."""
    steps += _step(0xFF)
    slots = [0x4000] + [0] * 23
    head = struct.pack("<Hh", 0, 1) + struct.pack("<24h", *slots)
    return head + struct.pack("<2i", 0, len(steps)) + steps


def _zone(kind, box=(0, 0, 100, 100), flags=0, entry=(0, 0, 0)):
    zone = bytearray(ZONE_SIZE)
    struct.pack_into("<HHhHhhh", zone, 0, flags, kind, 0, 0xFFFF, 999, 0x63, 0)
    x_min, z_min, x_max, z_max = box
    struct.pack_into("<3h", zone, 0x0E, x_min, 0, z_min)
    struct.pack_into("<3h", zone, 0x14, x_max, 0, z_max)
    struct.pack_into("<3h", zone, 0x26, *entry)
    return bytes(zone)


def _area(place, zones=()):
    """An area's data: the head with the place, then the zones, padded to the block's size."""
    data = bytearray(AREA_SIZE)
    struct.pack_into("<hhiH", data, 0, place[0], place[1], 0, 0)
    for index in range(ZONE_COUNT):
        zone = zones[index] if index < len(zones) else _zone(0xFFFF)
        data[HEAD_SIZE + index * ZONE_SIZE: HEAD_SIZE + (index + 1) * ZONE_SIZE] = zone
    return bytes(data)


HANDLERS = ["first", "second", "event_cmd_is_birthday"] + [f"h{n}" for n in range(3, 81)] + ["event_cmd_dispatch"]


def _data(scripts=(), areas=()):
    """DiscData over an archive of the areas, one section each, then the scripts' member."""
    archive = bytearray()
    sections = []
    for area in areas:
        sections += [len(archive), len(archive) + len(area), len(archive) + len(area), len(archive) + len(area)]
        archive += area
    sections.append(len(archive))
    members = [0] * SCRIPT_MEMBER + [len(archive)]
    offsets = [0]
    for block in scripts:
        archive += block
        offsets.append(offsets[-1] + len(block))
    members.append(len(archive))
    return DiscData(bytes(archive), members, offsets, sections, HANDLERS, {6: "EVENT_CMD_ESTATE_BITS"})


def test_c_names_reads_a_list_without_comments():
    text = "static const H handlers[3] = {\n  a, /* one */\n  b, // two\n  c,\n};\nint other[1] = {d};"
    assert c_names(text, "handlers") == ["a", "b", "c"]


def test_c_enum_reads_values_and_needs_each_one():
    assert c_enum("enum C {\n  C_A = 1, /* x */\n  C_B = 0x1F,\n};", "C") == {1: "C_A", 0x1F: "C_B"}
    with pytest.raises(EventDataError):
        c_enum("enum C { C_A = 1, C_B };", "C")


def test_describe_step_names_the_handler_branch_command_and_flag():
    data = _data()
    text = describe_step(data, Step(4, 81, 6, 0x20, 1, 0, 9, 0xFF, 1))
    assert "event_cmd_dispatch" in text and "done->9 else->next" in text
    assert "stop" in text and "[EVENT_CMD_ESTATE_BITS]" in text
    flag = describe_step(data, Step(0, 66, 0, 1, 0xA5, 0))
    assert "h66" in flag and "sets flag 0xa5" in flag and "done->" not in flag


def _text(*codes):
    return struct.pack(f"<{len(codes)}H", *codes)


def test_decode_text_reads_glyphs_and_codes():
    line = _text(0x07, 0x28, 0x8C, 0xFFD, 0x400A, 0x63, 0xFFFE, 0x41, 0xFFB, 0xFFA, 0x18, 0xE00, 0x7E, 0xFFFF, 0x00)
    assert decode_text(line) == "Hi, <0xa>!\n1\n\n[choice of 2]Y{7e}"
    assert decode_text(b"") == ""


def test_format_scripts_adds_the_text_of_each_message():
    data = _data(scripts=[_block(_step(2, 1, 1) + _step(2, 1, 9) + _step(2, 1, 0, y=1) + _step(3))])
    start = len(data.archive)
    message = bytes(MESSAGE_TEXT_AT) + _text(0x00, 0xFFFE, 0x01, 0xFFFF)
    data.archive += bytes(MESSAGE_SIZE) + message.ljust(MESSAGE_SIZE, b"\0")
    data.members[MESSAGE_MEMBERS[1]: MESSAGE_MEMBERS[1] + 2] = [start, len(data.archive)]
    lines = format_scripts(data, [0], text=True)
    shown = [line.strip() for line in lines if line.lstrip().startswith("|")]
    assert shown == ["| A", "| B", "| (no message 9 on channel 1)"]
    assert not any("|" in line for line in format_scripts(data, [0]))


def test_script_steps_keep_their_branches():
    data = _data(scripts=[_block(_step(2, done=3, other=0xFF, flags=1))])
    (step,) = data.script(0)
    assert (step.next_done, step.next_other, step.flags) == (3, 0xFF, 1)
    with pytest.raises(EventDataError):
        data.script(1)


def test_find_uses_filters_by_handler_command_and_operand():
    data = _data(scripts=[
        _block(_step(81, 6, 0x20) + _step(81, 6, 0x40) + _step(2)),
        _block(_step(81, 5, 0x20)),
    ])
    assert [(n, s.index) for n, s in find_uses(data, 81)] == [(0, 0), (0, 1), (1, 0)]
    assert [(n, s.index) for n, s in find_uses(data, 81, command=6)] == [(0, 0), (0, 1)]
    assert [(n, s.index) for n, s in find_uses(data, 81, operand=0x20)] == [(0, 0), (1, 0)]
    assert data.handler_index("event_cmd_is_birthday") == 2
    assert data.handler_index("81") == 81
    with pytest.raises(EventDataError, match="event_cmd_is_birthday"):
        data.handler_index("birthday")


def test_zone_kind_takes_a_name_a_number_or_exit():
    assert zone_kind("treasure") == 48
    assert zone_kind("0x30") == 48
    assert zone_kind("exit") == "exit"
    with pytest.raises(EventDataError):
        zone_kind("nothing")


def test_format_zones_groups_equal_zones_and_skips_exits_of_the_same_number():
    treasure = _zone(48, flags=0x4000)
    exit_48 = _zone(48, entry=(10, 0, 20))
    data = _data(areas=[_area((1, 1), [treasure]), _area((1, 1), [treasure]),
                        _area((2, 3), [exit_48]), _area((2, 4), [_zone(48, box=(0, 0, 50, 50), flags=0x4000)])])
    lines = format_zones(data, 48)
    assert lines[0].startswith("sections 0 to 1 (place 1/0x1):")
    assert lines[1].startswith("sections 3 (place 2/0x4):")
    assert lines[-1] == "3 zones in 3 sections"
    assert format_zones(data, "exit")[-1] == "1 zones in 1 sections"


@pytest.mark.parametrize("levels, selection, expected", [
    (Levels(), 0, 0),
    (Levels(season=2), 0, 2),
    (Levels(house=0, coop=1), 0, 4),
    (Levels(house=1, barn=2, season=3), 0, 15),
    (Levels(house=2, greenhouse=1, season=1), 0, 21),
    (Levels(house=1, season=2), 0x50, 0x56),
    (Levels(coop=2, season=1), 0x70, 0x79),
    (Levels(barn=1), 0x60, 0x64),
    (Levels(season=3), 0x24, 0x24),
])
def test_levels_resolve_like_the_game(levels, selection, expected):
    assert levels.resolve(selection) == expected


def test_find_path_follows_exits_to_the_goals_place():
    # Section 0 leads to 1 and 2; 2 leads to 3, which has the same place as section 4.
    areas = [
        _area((0, 1), [_zone(1, entry=(1, 0, 1)), _zone(2, entry=(2, 0, 2))]),
        _area((0, 2), [_zone(0, entry=(5, 0, 5))]),
        _area((0, 3), [_zone(3, entry=(3, 0, 3))]),
        _area((7, 9)),
        _area((7, 9)),
        _area((8, 8)),
    ]
    data = _data(areas=areas)
    hops = find_path(data, 0, 4, Levels())
    assert [(hop.section, hop.zone.index, hop.to) for hop in hops] == [(0, 1, 2), (2, 0, 3)]
    assert find_path(data, 3, 4, Levels()) == []
    assert find_path(data, 0, 5, Levels()) is None
