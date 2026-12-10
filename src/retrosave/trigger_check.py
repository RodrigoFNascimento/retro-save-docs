"""Check a Harvest Moon: Back to Nature event trigger against the game's RAM.

The game starts an event when one of its trigger entries passes every test of
`event_triggers_fire` in the decompilation's `event/event_commands.c`. This
module repeats those tests, in the game's order, on a RAM dump, and says which
pass, which fail, and which it can't check from the fields it reads. Use it
through `event-flags DISC DECOMP --why EVENT`, which reads RAM from PCSX-Redux.

The game tests a trigger only at the moment a trigger mode is posted, such as
mode 2 on entering an area, so a dump taken later shows the state then, not at
that moment. The mode itself isn't in RAM afterwards: the report says what
posts it.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass

from retrosave.event_flags import (
    DONE_FLAG_BASE,
    PLACE_ANY,
    SEASONS,
    TRIGGER_BOND_BELOW,
    TRIGGER_OTHER_PLACE,
    WEATHERS,
    WEEKDAYS,
    Trigger,
)

RAM_BASE = 0x80000000
EVENT_FLAGS = 0x8006C870
EVENT_FLAG_BYTES = 0x94
DATE = 0x80070CF0  # year, season, day, weekday: four s16
CLOCK = 0x80070CF8  # hour, minute: two s16
WEATHER = 0x8007AD00  # today's weather, s16: 0 sunny, 1 rain, 2 snow, 3 storm, 4 blizzard
AREA = 0x8009F78C  # the current area's head: map s16, location s16, scene s32, flags u16
PREVIOUS_AREA = AREA + 0xBDC  # the head of the area left last, in the same layout
REQUESTS = 0x800742B0  # five request slots of six s16: kind (-1 free), then the event
REQUEST_SLOTS = 5
REQUEST_SIZE = 12

FLAG_REQUEST_BUSY = 0x02
AREA_FLAG_SKIP = 0x1000
MODE_ALWAYS = 1
MODE_ENTER = 2
FREE_HAND = 0x00010000
TOOL_ROOM = 0x00020000
WEATHER_ANY = 0x000C3800
WINDOW_ANY = 0x1F
ROLE_ANY_KIND = 7
ROLE_WHEN_SINGLE = 0x40
ROLE_WHEN_ENGAGED = 0x80

# The weather value's order; WEATHERS lists the trigger bits by name.
WEATHER_ORDER = ("sunny", "rain", "snow", "storm", "blizzard")
MODE_NAMES = {
    2: "posted on entering an area",
    3: "talking to villager {value}",
    4: "giving villager {value} a gift",
    5: "an ax or hammer hitting an estate record",
}


@dataclass(frozen=True)
class LiveState:
    """The RAM fields a trigger's tests read."""

    year: int
    season: int
    day: int
    weekday: int
    hour: int
    minute: int
    weather: int
    flags: bytes
    location: int
    area_flags: int
    previous_location: int
    previous_flags: int
    requests: tuple[tuple[int, int], ...]  # each slot's kind and event

    def flag(self, number: int) -> bool:
        return bool(self.flags[number // 8] >> (number % 8) & 1)


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool | None  # None: not checked from RAM
    detail: str


def _at(address: int) -> int:
    return address - RAM_BASE


def read_live_state(ram: bytes) -> LiveState:
    """The fields of LiveState from a dump of main RAM, which starts at 0x80000000."""
    year, season, day, weekday = struct.unpack_from("<4h", ram, _at(DATE))
    hour, minute = struct.unpack_from("<2h", ram, _at(CLOCK))
    (weather,) = struct.unpack_from("<h", ram, _at(WEATHER))
    _, location, _, area_flags = struct.unpack_from("<hhiH", ram, _at(AREA))
    _, previous_location, _, previous_flags = struct.unpack_from("<hhiH", ram, _at(PREVIOUS_AREA))
    requests = tuple(
        struct.unpack_from("<hh", ram, _at(REQUESTS) + slot * REQUEST_SIZE)
        for slot in range(REQUEST_SLOTS)
    )
    flags = bytes(ram[_at(EVENT_FLAGS): _at(EVENT_FLAGS) + EVENT_FLAG_BYTES])
    return LiveState(year, season, day, weekday, hour, minute, weather, flags,
                     location, area_flags, previous_location, previous_flags, requests)


def window_fields(packed: int) -> list[int]:
    """The six window values as the game's event_window_unpack stores them."""
    wildcards = (1, 0x7FFF, WINDOW_ANY, WINDOW_ANY, WINDOW_ANY, WINDOW_ANY)
    out = []
    for index, shift in enumerate((25, 20, 15, 10, 5, 0)):
        field = (packed >> shift) & 0x1F
        if field == WINDOW_ANY:
            field = wildcards[index]
        out.append(field - 1 if index < 3 else field)
    return out


def day_matches(first: int, span: int, day: int) -> bool:
    """The game's event_day_window_match."""
    first &= 0xFFFF
    span &= 0xFFFF
    if WINDOW_ANY in (first, span):
        return True
    for offset in range(min(span, 29) + 1):
        slot = first + offset
        if slot >= 31:
            slot -= 29
        if slot == day:
            return True
    return False


def hour_matches(start: int, count: int, hour: int, minute: int) -> bool:
    """The game's event_hour_window_match."""
    start &= 0xFFFF
    count &= 0xFFFF
    if WINDOW_ANY in (start, count):
        return True
    if count == 0:
        return start == hour and minute == 0
    return any((start + offset) % 24 == hour for offset in range(min(count, 24)))


def _named(bit_names: list[str]) -> str:
    return ", ".join(bit_names) or "none"


def explain(trigger: Trigger, state: LiveState) -> list[Check]:
    """Each of the game's tests of `trigger`, in the game's order, against `state`."""
    checks = []
    busy = state.flag(FLAG_REQUEST_BUSY)
    checks.append(Check(
        "no request busy", not busy,
        "flag 0x02 is set, so the game posts no trigger mode" if busy else "flag 0x02 is clear"))

    if trigger.mode == MODE_ENTER:
        skip = bool(state.previous_flags & AREA_FLAG_SKIP and state.area_flags & AREA_FLAG_SKIP)
        exempt = 240 <= trigger.event < 250
        checks.append(Check(
            "area flags", not skip or exempt,
            f"this area's flags {state.area_flags:#06x}, the last area's {state.previous_flags:#06x}; "
            "mode 2 is skipped when both have bit 0x1000"))
    if trigger.mode == MODE_ALWAYS:
        checks.append(Check("mode", True, "mode 1 passes whenever any mode is posted"))
    else:
        what = MODE_NAMES.get(trigger.mode, "posted by the game's code").format(value=trigger.mode_value)
        checks.append(Check("mode", None, f"mode {trigger.mode}: {what}"))

    year_min, year_max, day_first, day_span, hour_start, hour_count = window_fields(trigger.window)
    checks.append(Check(
        "year", year_min <= state.year <= year_max,
        f"year {state.year}, from 0; the window allows {year_min} to {year_max}"))
    if WINDOW_ANY in (day_first, day_span):
        days = "any day"
    else:
        days = f"day {day_first + 1}" + (f" and the {day_span} after it" if day_span else "")
    checks.append(Check(
        "day", day_matches(day_first, day_span, state.day),
        f"today is day {state.day + 1} of the season, from 1; the window allows {days}"))
    checks.append(Check(
        "hour", hour_matches(hour_start, hour_count, state.hour, state.minute),
        f"{state.hour}:{state.minute:02}; the window starts at {hour_start} for {hour_count} hours"))

    if trigger.place == PLACE_ANY:
        checks.append(Check("place", True, "any place"))
    else:
        other = bool(trigger.flags & TRIGGER_OTHER_PLACE)
        same = trigger.place == state.previous_location
        checks.append(Check(
            "place", same != other,
            f"the trigger wants {'a place other than' if other else 'place'} {trigger.place}; "
            f"the game compares the last area's head, place {state.previous_location} "
            f"(this area is place {state.location})"))

    if trigger.var == 0xFF:
        checks.append(Check("variable", True, "no variable test"))
    else:
        checks.append(Check("variable", None, f"variable {trigger.var}[{trigger.element}] "
                                              f"{trigger.low} to {trigger.high}: not read"))

    kind = trigger.role & 7
    enabled_both = trigger.role & ROLE_WHEN_SINGLE and trigger.role & ROLE_WHEN_ENGAGED
    if enabled_both and kind == ROLE_ANY_KIND:
        checks.append(Check("role", True, f"role {trigger.role:#04x} passes for anyone"))
    else:
        checks.append(Check("role", None, f"role {trigger.role:#04x}: needs the bride and villager flags, not read"))

    if trigger.bond_villager == 0xFF:
        checks.append(Check("bond", True, "no bond test"))
    else:
        sign = "under" if trigger.flags & TRIGGER_BOND_BELOW else "at least"
        checks.append(Check("bond", None, f"villager {trigger.bond_villager} {sign} "
                                          f"{trigger.bond_amount}: not read"))

    for flag in trigger.need_set:
        checks.append(Check("done flag set", state.flag(flag), f"flag {flag:#x} is "
                            + ("set" if state.flag(flag) else "clear")))
    for flag in trigger.need_clear:
        checks.append(Check("done flag clear", not state.flag(flag), f"flag {flag:#x} is "
                            + ("set" if state.flag(flag) else "clear")))
    if trigger.story_set is not None:
        checks.append(Check("story flag set", state.flag(trigger.story_set),
                            f"flag {trigger.story_set:#x} is " + ("set" if state.flag(trigger.story_set) else "clear")))
    if trigger.story_clear is not None:
        checks.append(Check("story flag clear", not state.flag(trigger.story_clear),
                            f"flag {trigger.story_clear:#x} is "
                            + ("set" if state.flag(trigger.story_clear) else "clear")))

    season_bit = SEASONS[state.season][0] if 0 <= state.season < 4 else 0
    checks.append(Check(
        "season", bool(trigger.flags & season_bit),
        f"season {state.season}; the trigger allows "
        + _named([name for bit, name in SEASONS if trigger.flags & bit])))
    weekday_bit = WEEKDAYS[state.weekday][0] if 0 <= state.weekday < 7 else 0
    checks.append(Check(
        "weekday", bool(trigger.flags & weekday_bit),
        f"weekday {state.weekday}, 0 for Sunday; the trigger allows "
        + _named([name for bit, name in WEEKDAYS if trigger.flags & bit])))
    if trigger.flags & WEATHER_ANY == WEATHER_ANY:
        checks.append(Check("weather", True, "any weather"))
    else:
        bits = dict((name, bit) for bit, name in WEATHERS)
        name = WEATHER_ORDER[state.weather] if 0 <= state.weather < len(WEATHER_ORDER) else None
        checks.append(Check(
            "weather", bool(name and trigger.flags & bits[name]),
            f"weather {state.weather} ({name or 'unknown'}); the trigger allows "
            + _named([label for bit, label in WEATHERS if trigger.flags & bit])))
    for bit, what in ((TOOL_ROOM, "a free tool slot in the rucksack"), (FREE_HAND, "an empty item hand")):
        if trigger.flags & bit:
            checks.append(Check("room", None, f"needs {what}: not read"))

    done = DONE_FLAG_BASE + trigger.event
    queued = any(kind == 0 and event == trigger.event for kind, event in state.requests)
    checks.append(Check(
        "not done", not state.flag(done) and not queued,
        f"done flag {done:#x} is {'set' if state.flag(done) else 'clear'}"
        + ("; a request for the event is already queued" if queued else "")))

    if trigger.availability == 0xFF:
        checks.append(Check("condition", True, "no condition"))
    else:
        checks.append(Check("condition", None, f"condition {trigger.availability}: not read"))
    return checks


def format_checks(checks: list[Check]) -> list[str]:
    marks = {True: "pass", False: "FAIL", None: "  ? "}
    return [f"  {marks[check.passed]}  {check.name}: {check.detail}" for check in checks]
