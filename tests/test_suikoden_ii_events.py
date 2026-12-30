"""Tests for reading Suikoden II's event scripts, on synthetic bytes only."""

from __future__ import annotations

import struct

import pytest

from retrosave.suikoden_ii_events import (
    AREA_FILE,
    BASES,
    Area,
    EventError,
    area_uses,
    decode_text,
    main,
)

BASE = BASES[0]
HEADER, ROOTS, SCREENS, EVENTS, TRIGGER, SCRIPT, TABLES, LINES, LINE = (
    0x10,
    0x20,
    0x40,
    0x60,
    0x80,
    0x100,
    0x180,
    0x190,
    0x1A0,
)
END = b"\xff\xfe"


def _data(script: bytes, trigger: bytes = b"", base: int = BASE) -> bytes:
    """An area file with one screen that has one event."""
    data = bytearray(0x200)

    def words(offset: int, *values: int) -> None:
        struct.pack_into(f"<{len(values)}I", data, offset, *values)

    words(0, base + HEADER)
    words(HEADER, base + ROOTS, 1)
    words(ROOTS, base + SCREENS, base + TABLES)
    words(SCREENS, 0, 0, 1 << 16, 0, 0, base + EVENTS)
    words(EVENTS, 0, base + TRIGGER, base + SCRIPT)
    words(TABLES, 0, base + LINES)
    words(LINES, 0, 0, base + LINE)
    data[LINE : LINE + 7] = bytes([0x42, 0x19, 0x10, 0x05, 0x00, 0x67, 0x00])
    data[TRIGGER : TRIGGER + len(trigger) + 1] = trigger + b"\xff"
    data[SCRIPT : SCRIPT + len(script)] = script
    return bytes(data)


def _area(script: bytes, trigger: bytes = b"") -> Area:
    return Area("VA01", _data(script, trigger))


def _uses(area: Area) -> dict[tuple[int, int], list[str]]:
    return {flag: [str(use) for use in uses] for flag, uses in area_uses(area).items()}


def test_reads_a_persons_range_as_three_bytes() -> None:
    # Conditions 0E and 0F take a person, and the lowest and the highest tile.
    area = _area(END, bytes([0x0E, 0x0A, 0x44, 0x45, 0x0F, 0x0A, 0x24, 0x26, 0x07, 0x01]))
    (event,) = area.events()
    assert not event.error
    assert event.conditions == ((0x0E, b"\x0a\x44\x45"), (0x0F, b"\x0a\x24\x26"), (0x07, b"\x01"))


def test_reads_the_branches_after_the_first_end() -> None:
    question = bytes([0x29, 0x02, 0x02, 0x03])
    second, third = bytes([0xFF, 2, 0x09, 0, 1]), bytes([0xFF, 3, 0x09, 0, 2, 0x33, 4])
    area = _area(question + second + END + third + END + bytes([0xFF, 4]) + END)
    (event,) = area.events()
    assert not event.error
    assert [(step.op, step.args) for step in event.steps] == [
        (0x29, b"\x02\x02\x03"), (0x09, b"\x00\x01"), (0x09, b"\x00\x02"), (0x33, b"\x04")]


def test_searches_for_a_label_up_to_the_next_script() -> None:
    script = bytes([0x33, 5]) + END + END + bytes([0xFF, 5, 0x09, 0, 1]) + END
    area = _area(script + bytes([0xFF, 6, 0x09, 0, 2]) + END)
    start = BASE + SCRIPT
    assert [step.op for step in area.script(start, start + len(script))] == [0x33, 0x09]
    assert [step.op for step in area.script(start)] == [0x33]


def test_lists_the_flags_of_a_trigger_and_a_script() -> None:
    trigger = bytes([0x03, 0x00, 0x01, 0x04, 0x02, 0x80, 0x1B, 0x01, 0x04])
    area = _area(bytes([0x09, 0x02, 0x80, 0x0A, 0x00, 0x01, 0x61, 3, 2]) + END, trigger)
    assert _uses(area) == {
        (0x20A9, 0x01): ["VA01:0:0 if set", "VA01:0:0 clear"],
        (0x20AB, 0x80): ["VA01:0:0 if clear", "VA01:0:0 set"],
        (0x21B2, 0x04): ["VA01:0:0 if set"],
        (0x21B4, 0x02): ["VA01:0:0 set"],
    }


def test_lists_the_signals_between_a_message_and_a_script() -> None:
    script = bytes([0x4F, 0x01, 0x50, 0xFE, 0x51, 1, 0x02, 0x51, 0, 0x02]) + END
    assert _uses(_area(script, bytes([0x13, 0x04, 0x14, 0x08]))) == {
        (0x21A8, 0x04): ["VA01:0:0 if set"],
        (0x21A8, 0x08): ["VA01:0:0 if clear"],
        (0x21A8, 0x01): ["VA01:0:0 set"],
        (0x21A8, 0xFF): ["VA01:0:0 clear"],
        (0x21A8, 0x02): ["VA01:0:0 wait set", "VA01:0:0 wait clear"],
    }


def test_lists_the_flag_that_a_script_waits_for() -> None:
    area = _area(bytes([0x35, 1, 0x04, 0x08, 0x35, 0, 0x04, 0x10]) + END)
    assert _uses(area) == {
        (0x20AD, 0x08): ["VA01:0:0 wait set"],
        (0x20AD, 0x10): ["VA01:0:0 wait clear"],
    }


def test_reads_scripts_that_run_together() -> None:
    first = bytes([0x09, 0x01, 0x01]) + END
    second = bytes([0xFF, 0x02, 0x09, 0x01, 0x02]) + END
    area = _area(bytes([0x31, 2]) + first + second + bytes([0x09, 0x01, 0x04]) + END)
    (event,) = area.events()
    assert [step.args for step in event.steps] == [b"\1\1", b"\1\2", b"\1\4"]


@pytest.mark.parametrize(
    "command",
    [
        "05 07 01 02 1e",
        "0d 05 0 0 0 0 0",
        "0d 01 0 0",
        "1e 01 02 00 00",
        "21 02 12 7c",
        "20 09 0 0 0 0 0",
        "28 0 0 01 0 0",
        "29 02 02 03",
        "34 01 0 0 0 0 0",
        "48 01 0 0",
        "59 0 02 0",
        "60 0 0 0 0 0 0 02 0 0",
        "7b 02 0 0",
        "81 00 0 0 0",
    ],
)
def test_reads_past_commands_of_any_length(command: str) -> None:
    raw = bytes(int(value, 16) for value in command.split())
    after = END if raw[0] != 0x29 else b"\xff\x02" + END
    area = _area(
        raw + (b"\xff\x02" if raw[0] == 0x29 else b"") + b"\x09\x05\x10" + after
    )
    (event,) = area.events()
    assert event.error == ""
    assert event.steps[0].args == raw[1:]
    assert event.steps[-1].args == b"\x05\x10"


def test_says_which_event_it_cannot_read() -> None:
    (event,) = _area(b"\xf0" + END).events()
    assert "unknown command 0xf0" in event.error


def test_shows_the_line_of_a_text_command() -> None:
    area = _area(bytes([0x18, 0x07, 0x01, 0x02, 0x18, 0x07, 0x00, 0x02]) + END)
    (event,) = area.events()
    assert [area.text(step) for step in event.steps] == ["Hi {0}!", None]


def test_reads_a_file_that_loads_at_the_other_address() -> None:
    area = Area("VK01", _data(bytes([0x09, 0, 1]) + END, base=BASES[1]))
    assert _uses(area) == {(0x20A9, 0x01): ["VK01:0:0 set"]}


def test_takes_the_areas_and_the_world_maps_as_script_files() -> None:
    names = (
        "VA01.BIN;1", "VK33.BIN;1", "WA.BIN;1", "WK.BIN;1", "WF.BIN;1", "WAR_01.BIN;1", "VL01.BIN;1"
    )
    found = [match[1] for name in names if (match := AREA_FILE.match(name))]
    assert found == ["VA01", "VK33", "WA", "WK"]


def test_text_marks_unknown_letters() -> None:
    assert decode_text(bytes([0x3B, 0x20, 0xF0, 0x98, 0, 0x11])) == "Ap~0"


@pytest.mark.parametrize("data", [b"", bytes(64)])
def test_refuses_a_file_that_is_no_area(data: bytes) -> None:
    with pytest.raises(EventError):
        Area("VA01", data)


def test_reports_a_file_that_is_no_disc(tmp_path, capsys) -> None:
    disc = tmp_path / "disc.bin"
    disc.write_bytes(bytes(100))
    assert main([str(disc)]) == 1
    assert "error" in capsys.readouterr().err
