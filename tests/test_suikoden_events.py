"""Tests for reading Suikoden's event scripts, on synthetic bytes only."""

from __future__ import annotations

import struct

import pytest

from retrosave.suikoden_events import BASE, Area, EventError, area_uses, decode_text

HEADER, SCREENS, INFO, ACTORS, ACTOR = 0x10, 0x40, 0x50, 0x80, 0x90
EVENTS, TEXTS, RECORD, OBJECT, TRIGGER, SCRIPT = (
    0x100,
    0x140,
    0x160,
    0x1A0,
    0x1B0,
    0x200,
)
VISIBLE = 0x1C0


def _area(
    script: bytes, trigger: bytes = b"\x06", objects: bytes = b"", visible: bytes = b""
) -> Area:
    """An area file with one screen that has one event."""
    data = bytearray(0x400)

    def words(offset: int, *values: int) -> None:
        struct.pack_into(f"<{len(values)}I", data, offset, *values)

    words(0, BASE + HEADER)
    words(HEADER, 1, BASE + SCREENS, BASE + EVENTS, 0, 0, BASE + TEXTS)
    words(SCREENS, BASE + INFO)
    words(INFO + 0x1C, 1, BASE + ACTORS)
    words(ACTORS, 0, BASE + ACTOR)
    data[ACTOR] = 0x33
    words(EVENTS, BASE + RECORD, 1, 0, BASE + TEXTS)
    words(TEXTS, 0)
    struct.pack_into("<H", data, RECORD + 4, 0x20 if objects else 0)
    words(RECORD + 0xC, BASE + OBJECT, BASE + TRIGGER, BASE + SCRIPT)
    if visible:
        words(RECORD + 0xC, BASE + VISIBLE)
        data[VISIBLE : VISIBLE + len(visible)] = visible
    elif not objects:
        words(RECORD + 0xC, 0)
    data[OBJECT : OBJECT + len(objects) + 1] = objects + b"\x06"
    data[TRIGGER : TRIGGER + len(trigger)] = trigger
    data[SCRIPT : SCRIPT + len(script)] = script
    return Area("VX1", bytes(data))


def _ops(script: bytes) -> list[int]:
    (event,) = _area(script).events()
    return [step.op for step in event.steps]


def test_set_clear_and_trigger_flags():
    area = _area(b"\x09\x02\x81\x29\x03\x04\xfd", b"\x07\x01\x10\x08\x05\x01\x06")
    flags, temps, people = area_uses(area)
    assert {key: [use.action for use in uses] for key, uses in flags.items()} == {
        (0x415, 0x10): ["if set"],
        (0x419, 0x01): ["if clear"],
        (0x416, 0x01): ["set"],
        (0x416, 0x80): ["set"],
        (0x417, 0x04): ["clear"],
    }
    assert not temps and not people
    assert str(flags[0x417, 0x04][0]) == "clear VX1:0:0"


def test_characters_by_number_and_by_actor():
    script = b"\x45\x12\x45\xff\x13\x1f\xff\x14\x1f\x00\x20\x15\xfd"
    _, _, people = area_uses(_area(script, b"\x10\x16\x06"))
    assert {number: uses[0].action for number, uses in people.items()} == {
        0x16: "if active recruited",
        0x12: "recruit",
        0x13: "flip recruited",
        0x14: "join party",
        0x33: "join party",
        0x15: "leave party",
    }


def test_chest_names_its_flag_and_item():
    flags, _, _ = area_uses(_area(b"\x49\x1c\x49\xff\xfd", objects=b"\x08\x0a\x40"))
    (use,) = flags[0x41E, 0x40]
    assert (use.action, use.detail) == ("object", "item 0x1c")


def test_conditions_that_show_a_person():
    area = _area(b"\xfd", visible=b"\x07\x02\x08\x08\x03\x01\x10\x21\x0f\x22\x06")
    (event,) = area.events()
    assert [op for op, _ in event.visible] == [0x07, 0x08, 0x10, 0x0F]
    assert not event.object_flags
    flags, _, people = area_uses(area)
    assert flags[0x416, 0x08][0].action == "show if set"
    assert flags[0x417, 0x01][0].action == "show if clear"
    assert people[0x21][0].action == "show if active recruited"
    assert people[0x22][0].action == "show if not in party"


def test_no_visibility_list_means_always_shown():
    (event,) = _area(b"\xfd").events()
    assert event.visible == [] and event.object_flags == []


def test_native_flag_test():
    flags, _, _ = area_uses(_area(b"\x3d\x16\x02\x08\xfd"))
    assert flags[0x416, 0x08][0].action == "switch on"


def test_scripts_follow_every_branch():
    # A switch between the next command and one 5 bytes after its last offset.
    assert _ops(b"\x15\x02\x05\x09\x00\x01\xfd\x29\x00\x01\xfd") == [
        0x15, 0x09, 0xFD, 0x29, 0xFD,
    ]  # fmt: skip
    # A switch that looks for a label byte.
    assert _ops(b"\x2f\x82\xfb\x02\xfd\xfb\x18\xfd") == [
        0x2F, 0x02, 0xFD, 0xFB, 0x18, 0xFD,
    ]  # fmt: skip
    # A jump over bytes that aren't commands.
    assert _ops(b"\x14\x03\x77\x77\xfd") == [0x14, 0xFD]


def test_unknown_command_is_an_error():
    with pytest.raises(EventError, match="command 0x77"):
        list(_area(b"\x77").events())


def test_decode_text():
    area = _area(b"\x2b\x11\x10\x45\x01\x00")
    assert decode_text(area, BASE + SCRIPT) == "Aa 0<01>"


def test_decode_text_reads_the_arguments_of_a_code():
    area = _area(b"\x2b\x06\x00\x11\x06\x01\x07\x00\x02\x05\x1f\x12\x00")
    assert decode_text(area, BASE + SCRIPT) == "A{HERO}a{CASTLE}<07 00 02><05 1f>b"


def test_area_text_is_picked_by_group_and_number():
    data = bytearray(_area(b"\x1c\x00\x01\x02\xfd").data)
    group, text = 0x300, 0x340
    struct.pack_into("<I", data, TEXTS + 4, BASE + group)
    struct.pack_into("<I", data, group + 8, BASE + text)
    data[text : text + 3] = b"\x2b\x11\x00"
    area = Area("VX1", bytes(data))
    (event,) = area.events()
    assert area.text(0, event.steps[0]) == "Aa"


def test_an_empty_screen_does_not_end_the_table():
    data = bytearray(_area(b"\x09\x0d\x10\xfd").data)
    entry = data[EVENTS : EVENTS + 0x10]
    data[EVENTS : EVENTS + 0x20] = bytes(0x10) + entry
    area = Area("VX1", bytes(data))
    assert area.screen_count == 2
    (event,) = area.events()
    assert event.screen == 1
