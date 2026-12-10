"""Tests for the trigger check, on synthetic RAM only."""

from __future__ import annotations

import struct
from dataclasses import replace

from retrosave.event_flags import Report, Trigger, format_why
from retrosave.trigger_check import (
    AREA,
    CLOCK,
    DATE,
    EVENT_FLAGS,
    PREVIOUS_AREA,
    RAM_BASE,
    REQUESTS,
    WEATHER,
    day_matches,
    explain,
    hour_matches,
    read_live_state,
    window_fields,
)

ANY_WINDOW = 0x3FFFFFFF
SUMMER_ALL_WEEK_ANY_WEATHER = 0x27FCB800


def _window(year_min=0x1F, year_max=0x1F, day=0x1F, span=0x1F, hour=0x1F, count=0x1F) -> int:
    return year_min << 25 | year_max << 20 | day << 15 | span << 10 | hour << 5 | count


def _trigger(**fields) -> Trigger:
    base = dict(event=414, place=63, var=0xFF, element=0, low=0, high=0, window=ANY_WINDOW,
                role=0xF7, bond_villager=0xFF, bond_amount=0, need_set=(), need_clear=(),
                story_set=None, story_clear=None, flags=SUMMER_ALL_WEEK_ANY_WEATHER,
                availability=0xFF, mode=2, mode_value=0)
    base.update(fields)
    return Trigger(**base)


def _ram(season=1, day=1, weekday=4, hour=10, minute=0, weather=0, flags=(), location=44,
         previous=42, requests=()) -> bytearray:
    ram = bytearray(0x200000)

    def put(address, data):
        ram[address - RAM_BASE: address - RAM_BASE + len(data)] = data

    put(DATE, struct.pack("<4h", 0, season, day, weekday))
    put(CLOCK, struct.pack("<2h", hour, minute))
    put(WEATHER, struct.pack("<h", weather))
    put(AREA, struct.pack("<hhiH", 19, location, 57, 0))
    put(PREVIOUS_AREA, struct.pack("<hhiH", 19, previous, 53, 0))
    for flag in flags:
        ram[EVENT_FLAGS - RAM_BASE + flag // 8] |= 1 << (flag % 8)
    slots = list(requests) + [(-1, 0)] * (5 - len(requests))
    for index, (kind, event) in enumerate(slots):
        put(REQUESTS + 12 * index, struct.pack("<6h", kind, event, 0, 0, 0, 0))
    return ram


def _failed(checks) -> list[str]:
    return [check.name for check in checks if check.passed is False]


def test_window_fields_store_the_first_three_one_lower():
    assert window_fields(_window(3, 5, 2, 0, 10, 8)) == [2, 4, 1, 0, 10, 8]
    assert window_fields(ANY_WINDOW) == [0, 0x7FFE, 0x1E, 0x1F, 0x1F, 0x1F]


def test_day_window():
    assert day_matches(1, 0, 1)
    assert not day_matches(1, 0, 2)
    assert day_matches(1, 2, 3)
    assert day_matches(0x1E, 0x1F, 9)  # a wildcard span passes any day


def test_hour_window():
    assert hour_matches(10, 8, 17, 59)
    assert not hour_matches(10, 8, 18, 0)
    assert hour_matches(22, 4, 1, 0)  # wraps past midnight
    assert hour_matches(6, 0, 6, 0)
    assert not hour_matches(6, 0, 6, 1)  # a zero count needs the hour exactly


def test_read_live_state():
    state = read_live_state(_ram(weather=1, flags=(0x02,), requests=((0, 448),)))
    assert (state.season, state.day, state.weekday, state.hour) == (1, 1, 4, 10)
    assert (state.weather, state.location, state.previous_location) == (1, 44, 42)
    assert state.flag(0x02) and not state.flag(0x03)
    assert state.requests[0] == (0, 448)


def test_a_matching_trigger_fails_nothing():
    trigger = _trigger(window=_window(day=2, span=0, hour=10, count=8))
    checks = explain(trigger, read_live_state(_ram()))
    assert _failed(checks) == []
    assert [check.passed for check in checks if check.name == "mode"] == [None]


def test_each_failing_test_is_named():
    trigger = _trigger(window=_window(day=2, span=0, hour=10, count=8), need_set=(0x200,))
    state = read_live_state(_ram(season=0, day=5, hour=9, flags=(0x02, 0xFB + 414)))
    assert _failed(explain(trigger, state)) == [
        "no request busy", "day", "hour", "done flag set", "season", "not done"]


def test_place_is_compared_with_the_last_area():
    state = read_live_state(_ram(location=44, previous=42))
    assert _failed(explain(_trigger(place=42), state)) == []
    assert _failed(explain(_trigger(place=44), state)) == ["place"]
    assert _failed(explain(_trigger(place=42, flags=SUMMER_ALL_WEEK_ANY_WEATHER | 0x80000000), state)) == ["place"]


def test_weather_and_queued_request():
    sunny_only = (SUMMER_ALL_WEEK_ANY_WEATHER & ~0x000C3800) | 0x00080000
    state = read_live_state(_ram(weather=1, requests=((0, 414),)))
    assert _failed(explain(_trigger(flags=sunny_only), state)) == ["weather", "not done"]


def test_unread_tests_are_marked_unchecked():
    trigger = _trigger(var=40, element=8, bond_villager=3, role=0x51, availability=12)
    checks = explain(trigger, read_live_state(_ram()))
    unchecked = {check.name for check in checks if check.passed is None}
    assert {"variable", "bond", "role", "condition", "mode"} <= unchecked


def test_format_why_uses_the_current_section():
    trigger = _trigger()
    report = Report(uses={}, triggers={414: [(57, trigger)], 420: [(56, replace(trigger, event=420))]},
                    scripts=0, sections=0)
    lines = format_why(report, 414, bytes(_ram()))
    assert lines[0] == "event 414 in section 57, place 44:"
    assert lines[1].startswith("trigger 1: place any")
    lines = format_why(report, 420, bytes(_ram()))
    assert lines[1] == "  no trigger here; sections with one: 56"
