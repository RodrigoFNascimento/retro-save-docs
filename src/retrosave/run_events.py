"""Run Suikoden's events from edited saves, and compare the flags they set.

Usage:
    run-events DISC --base CARD [--kind auto|press|object] [--recruits]
               [--event AREA:SCREEN:EVENT ...] [--limit N] [--log FILE]
               [--answer N] [--edit EDITS] [--at X,Y] [--money N]
               [--presses N] [--seed N] [--name NAME] [--dry-run]

The script reads the event scripts from the disc, as suikoden-events does, and
picks the events that set a flag that event-flags.md still marks hypothesized.
For each, it writes down the flags and recruitments that the script names, and
builds a save that starts the event: the place, a position, the flags and
characters that the trigger asks for, and the party that acts in the event. It
packs up to 7 saves on a card, starts PCSX-Redux once for each card, loads each
save from the list, pages through the event with X, and compares RAM with the
save. --dry-run prints the saves and the expected results, and runs nothing.

Each result is one line, with a word first:

    OK      every flag and recruitment expected is on, and nothing else
    EXTRA   the same, and other flags went on too
    PART    some of those expected are on, as when a script has branches
    MISS    the event started, but none of those expected went on
    NOSTART the event didn't start
    STOP    the game stopped or loaded another save, and the script starts the emulator again

An event that sets no flag and recruits nobody is skipped, because there is
nothing to check.

The results show what the scripts do, and only for North America, Rev 1.
"""

from __future__ import annotations

import argparse
import re
import struct
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

from retrosave.build_card import GAMES, apply_edits, build
from retrosave.emulator_link import LinkError, ReduxClient
from retrosave.identify_disc import DiscError
from retrosave.load_card import (
    LIST_WAIT,
    LOCAL,
    PROFILES,
    ROOT,
    Driver,
    LoadError,
    StoppedError,
    restart,
)
from retrosave.psx_memcard import read_card
from retrosave.screen import PngError
from retrosave.suikoden_events import (
    FLAGS_OFFSET,
    OBJECT_FLAGS,
    OP_END,
    OP_GO,
    OP_JOIN,
    OP_RECRUIT,
    OP_SET,
    PERSON_FLAGS,
    RECRUIT_OFFSET,
    TEMP_OFFSET,
    Area,
    Event,
    EventError,
    bits,
    read_areas,
)
from retrosave.tile_walk import walk

GAME = "suikoden"
DOCS = ROOT / "games" / GAME

# RAM holds the save from this offset on.
STATE_ADDRESS = 0x801B8000
STATE_SAVE_OFFSET = 0x284
FLAGS_END = 0x500
RECRUIT_COUNT = 0x6C
# The address of the command that the game's script runs next, or 0.
SCRIPT_POINTER = 0x8017AF84
# The hero's record on the screen, and the pointer to those of the screen's people.
# Each is 0x18 bytes, and starts with the position from left to right and from top
# to bottom. The records have the order that command 0x07 counts in.
HERO_ACTOR, PEOPLE_POINTER, ACTOR_SIZE = 0x8017BD74, 0x8017DAA0, 0x18
# The pointer to the screen's map. It starts with its width and height in blocks of
# 2 by 2 positions, and holds a pointer to the blocks' numbers, 2 bytes each, and one
# to 4 bits for each number, which say what quarters of the block can't be entered.
MAP_POINTER, MAP_SIZE, MAP_BLOCKS, MAP_BLOCKED = 0x8017AAE4, 0x34, 0x14, 0x30
READ_LIMIT = 0x1000
# The seed of the BIOS's random numbers. A save state brings the same one back each
# time, so an event with a random condition starts always or never.
RANDOM_SEED = 0x80009010
# How long a direction is held to walk one tile, and the wait after it.
TILE_FRAMES, TILE_WAIT = 4, 12
# How many short walks to follow a person who walks about for.
CHASE_MOVES = 60

SAVES_PER_CARD = 7
HERO = 8
PARTY_SIZE = 6
PARTY_LIST, PARTY_ORDER = 0x28C, 0x292
CASTLE_LEVEL = 0x2B8
# Two commands that name party members who act: a list of them after a count, and
# four bytes for each, which start with the character and end with a position.
OP_CAST, OP_LINE_UP = 0x3B, 0x34
OP_CHOICE = 0x05
OP_ACTOR = 0x07
# Commands whose first byte is who acts: a person's number on the screen, or from
# 0x40 on, a member of the party. Command 0x33 waits until everyone stops walking.
ACTING = {OP_ACTOR, 0x0B, 0x11, 0x17, 0x32}
PARTY_ACTORS = 0x40

# Trigger conditions.
BUTTON, FACING, PRESS = 0x03, 0x04, 0x05
MONEY_LEAST, CARRIES = 0x0D, 0x17
FLAG_SET, FLAG_CLEAR, TEMP_SET, TEMP_CLEAR = 0x07, 0x08, 0x09, 0x0A
X_RANGE, Y_RANGE = (0x01, 0x0B), (0x02, 0x0C)
IN_PARTY, NOT_IN_PARTY = 0x0E, 0x0F
ACTIVE, NEVER, GONE, LEVEL_CASTLE, RANDOM, ACTIVE_COUNT, EVER = (
    0x10, 0x11, 0x12, 0x14, 0x15, 0x16, 0x19,
)  # fmt: skip
# Conditions on a character that can't hold together.
OPPOSITES = {
    IN_PARTY: (NOT_IN_PARTY,), NOT_IN_PARTY: (IN_PARTY,),
    ACTIVE: (NEVER, GONE), NEVER: (ACTIVE, GONE, EVER), GONE: (ACTIVE, NEVER), EVER: (NEVER,),
}  # fmt: skip
SUPPORTED = {
    *X_RANGE, *Y_RANGE, FACING, PRESS, FLAG_SET, FLAG_CLEAR, TEMP_SET, TEMP_CLEAR,
    IN_PARTY, NOT_IN_PARTY, ACTIVE, NEVER, GONE, LEVEL_CASTLE, RANDOM, ACTIVE_COUNT,
    EVER, BUTTON, MONEY_LEAST, CARRIES,
}  # fmt: skip

# An event record with this bit prepares the screen, such as where people stand.
PREPARES = 0x10
# A position that a script sets later.
PLACED_LATER = (0xFE, 0xFF)

# The hero's record: how many item slots are in use, and the slots, 4 bytes each.
ITEM_COUNT, ITEMS, ITEM_SLOTS = 0x518 + 0x1F, 0x518 + 0x20, 9

# Where to stand on a screen that no script sends the party to.
UNKNOWN_POSITION = (0x17, 0x17)

# Presses with no script running before the script gives an event up: before it
# starts, and after it ends. And presses without a new command, as in a menu.
GIVE_UP, ENDED, STUCK = 10, 5, 40
LOAD_TRIES = 4
TEXT_WAIT = 60

# The hero's money tells the saves of a card apart, because a press in the
# list of saves can get lost.
MONEY = 0x2A0
# Condition 0x0D counts money in hundreds.
MONEY_UNIT = 100
MONEY_TAG = 5000

# Where the hero stands to act on something, in the order tried, as the offset
# from it and the button that faces it.
SIDES = {
    "below": ((0, 2), "UP"),
    "left": ((-2, 0), "RIGHT"),
    "right": ((2, 0), "LEFT"),
    "above": ((0, -2), "DOWN"),
}
# Where the game looks for a person when X is pressed, for each direction that the
# hero faces. They can also stand one position to either side of it.
REACH = {"UP": (0, -1), "DOWN": (0, 2), "LEFT": (-2, 0), "RIGHT": (2, 0)}
# The direction in byte 4 of a record on the screen.
ACTOR_FACING = ("DOWN", "UP", "LEFT", "RIGHT")
FACING_BUTTONS = ("UP", "RIGHT", "DOWN", "LEFT")

Bit = tuple[int, int]


class SkipError(Exception):
    """This event can't be set up, for the reason given."""


@dataclass
class Plan:
    """One event, the save that starts it, and what its script should do."""

    name: str
    kind: str
    edits: str
    want: set[Bit]
    recruits: set[int] = field(default_factory=set)
    button: str | None = None
    side: str = ""
    area: Area | None = None
    # With `first`, the event that leads to this one, and its area.
    first: str = ""
    first_area: Area | None = None
    # The events to go through, in order: those after `first`, and this one last.
    way: list[tuple[Area, Event]] = field(default_factory=list)
    # The largest number that a random condition of the trigger draws up to.
    random: int = 0


@cache
def events_of(area: Area) -> tuple[Event, ...]:
    """The events of an area, decoded once: decoding all of them takes seconds."""
    return tuple(area.events())


@cache
def moves(area: Area) -> tuple[bytes, ...]:
    """The arguments of the area's commands that send the party somewhere."""
    return tuple({s.args: 0 for e in events_of(area) for s in e.steps if s.op == OP_GO})


@cache
def _commands(area: Area) -> dict[int, str]:
    """The event of each command's address, and of the bytes after it."""
    found = {
        address: event_name(area, event)
        for event in events_of(area)
        for step in event.steps
        if step.op != OP_END
        for address in range(step.address, step.address + 1 + len(step.args))
    }
    # After a script ends, the pointer can stay on the byte after its last command,
    # where another branch or another event's script often starts.
    for event in events_of(area):
        for step in event.steps:
            if step.op == OP_END:
                found.pop(step.address + 1, None)
    return found


def running(area: Area, pointer: int) -> str | None:
    """The event whose script the pointer is in, if the area has one there."""
    return _commands(area).get(pointer)


@cache
def _choices(area: Area) -> frozenset[int]:
    """The addresses where the script pointer stays while the player picks an answer."""
    return frozenset(
        address
        for event in events_of(area)
        for step in event.steps
        if step.op == OP_CHOICE
        for address in range(step.address, step.address + 2 + len(step.args))
    )


def event_name(area: Area, event: Event) -> str:
    return f"{area.name}:{event.screen}:{event.index}"


def event_kind(event: Event) -> str:
    if event.flags & OBJECT_FLAGS:
        return "object"
    return "press" if any(op == PRESS for op, _ in event.conditions) else "auto"


def read_places(text: str) -> dict[str, tuple[int, int]]:
    """The first zone and area byte of each area file, from save-layout.md."""
    places: dict[str, tuple[int, int]] = {}
    for zone, area, name in re.findall(
        r"^\| (\d+) \| (0x[0-9A-F]+) \| `(\w+)` \|", text, re.MULTILINE
    ):
        places.setdefault(name, (int(zone), int(area, 16)))
    return places


def read_open_flags(text: str) -> dict[str, set[Bit]]:
    """The flags that event-flags.md marks hypothesized, by the event that sets them."""
    found: dict[str, set[Bit]] = {}
    for line in text.splitlines():
        cells = [cell.strip(" `") for cell in line.split("|")]
        match = re.fullmatch(r"(0x[0-9A-F]+) bit (\d)", cells[1]) if len(cells) > 7 else None
        if match and cells[6] == "Hypothesized":
            bit = int(match[1], 16), 1 << int(match[2])
            found.setdefault(cells[3], set()).add(bit)
    return found


def flags_set(event: Event) -> set[Bit]:
    """Every flag that the event's script can set."""
    return {
        (FLAGS_OFFSET + step.args[0], mask)
        for step in event.steps
        if step.op == OP_SET
        for mask in bits(step.args[1])
    }


def flags_taken(event: Event) -> set[Bit]:
    """The flags that say an object is gone, such as an opened chest.

    The object shows while they're clear. Some chests' scripts don't set theirs.
    """
    if not event.flags & OBJECT_FLAGS:
        return set()
    return {
        (FLAGS_OFFSET + args[0], mask)
        for op, args in event.object_flags
        if op != FLAG_SET
        for mask in bits(args[1])
    }


def recruited(event: Event) -> set[int]:
    return {
        step.args[0]
        for step in event.steps
        if step.op == OP_RECRUIT and step.args[0] != 0xFF
    }


def cast(event: Event) -> list[int]:
    """The characters who act in the event, without those who join in it."""
    joining, found = set(), []
    for step in event.steps:
        if step.op == OP_JOIN and step.args[0] == 0xFF:
            joining.add(step.args[1])
            continue
        if step.op == OP_CAST:
            acting = step.args[1:]
        elif step.op == OP_LINE_UP and step.args[0] != 0xFF:
            acting = step.args[1::4]
        else:
            continue
        found += [n for n in acting if n not in joining and n not in found]
    return found


def map_walls(width: int, height: int, blocks: tuple[int, ...], blocked: bytes) -> set[tuple[int, int]]:
    """The positions of a map where the hero, who takes 2 by 2 of them, can't stand."""
    closed = set()
    for at, number in enumerate(blocks):
        # Two numbers share a byte, and the even one has the high bits.
        quarters = blocked[number >> 1] >> (0 if number & 1 else 4) & 0xF
        x, y = at % width * 2, at // width * 2
        closed |= {(x + (n & 1), y + (n >> 1)) for n in range(4) if quarters >> n & 1}
    return {
        (x, y) for x in range(2 * width) for y in range(2 * height)
        if x == 2 * width - 1 or y == 2 * height - 1
        or closed & {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
    }


def around(x: int, y: int) -> set[tuple[int, int]]:
    """The positions that a person who stands at x, y keeps the hero from."""
    return {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}


def reaches(hero: tuple[int, int], facing: str, person: tuple[int, int]) -> bool:
    """Whether a press of X acts on a person, from the hero's position and direction."""
    dx, dy = REACH[facing]
    off = person[0] - hero[0] - dx, person[1] - hero[1] - dy
    return off[0 if dx else 1] == 0 and abs(off[1 if dx else 0]) <= 1


def people_of(events: Iterable[Event]) -> list[Event]:
    """The records of a screen's people, in the order that command 0x07 counts in."""
    return [event for event in events if event.own]


def standing(events: list[Event], event: Event) -> tuple[Event, list[Event]]:
    """The record that places a person or an object, and those that come before this one.

    A person with several events has one record for each. The first has the
    person, and the rest share it. The game runs the first whose trigger holds.
    """
    if not event.flags & PERSON_FLAGS:
        if event.position == (0, 0):
            raise SkipError("no position")
        return event, []
    before = []
    here = events.index(event)
    for other in reversed(events[: here + 1]):
        if not other.flags & PERSON_FLAGS:
            continue
        if other is not event:
            before.append(other)
        if other.own:
            return other, before
    raise SkipError("no position")


def person_number(area: Area, event: Event) -> int | None:
    """The number, on its screen, of the person who has the event, if it needs a press."""
    if event_kind(event) != "press":
        return None
    on_screen = [e for e in events_of(area) if e.screen == event.screen]
    try:
        head = standing(on_screen, event)[0]
    except SkipError:
        return None
    people = people_of(on_screen)
    return people.index(head) if head in people else None


def people_shown(events: list[Event], event: Event, needed: list) -> list:
    """The conditions that show the people who act in the event.

    The game stops, or waits for ever, when a script acts on someone who isn't
    there. Conditions that contradict the ones needed are left out: the script
    has a branch for them, or an event before this one showed the person.
    """
    people = people_of(events)
    acting = {step.args[0] for step in event.steps if step.op in ACTING}
    found: list = []
    for number in sorted(n for n in acting if n < min(len(people), PARTY_ACTORS)):
        shown = people[number].visible
        if not _conflict(needed + found, shown):
            found += [c for c in shown if c not in needed + found]
    return found


def placed_by(events: list[Event], head: Event, needed: list) -> tuple[tuple[int, int], list]:
    """Where an event that prepares the screen puts a person, and its conditions.

    Command 7 takes the person's number on the screen, 1 for the position from
    left to right or 2 for top to bottom, and the value.
    """
    people = people_of(events)
    if head not in people:
        raise SkipError("a script places the person")
    number = people.index(head)
    found = []
    for other in events:
        ranged = any(op in X_RANGE + Y_RANGE for op, _ in other.conditions)
        if not other.flags & PREPARES or ranged or _conflict(needed, other.conditions):
            continue
        at = {}
        for step in other.steps:
            if step.op == OP_ACTOR and step.args[0] == number and step.args[1] in (1, 2):
                at[step.args[1]] = step.args[2]
        if len(at) == 2 and not set(at.values()) & set(PLACED_LATER):
            shared = len(_named_flags(needed) & _named_flags(other.conditions))
            found.append((-shared, other.index, (at[1], at[2]), other.conditions))
    if not found:
        raise SkipError("a script places the person")
    return min(found)[2:]


def _prepared(events: list[Event], save: bytes) -> dict[int, tuple[int, int]]:
    """Where the events that prepare the screen leave its people, for this save.

    Command 7 takes the person's number, 1 for the position from left to right
    or 2 for top to bottom, and the value. All those whose trigger holds run.
    """
    at: dict[int, dict[int, int]] = {}
    for event in events:
        if event.flags & PREPARES and holds(save, event.conditions):
            for step in event.steps:
                if step.op == OP_ACTOR and step.args[1] in (1, 2):
                    at.setdefault(step.args[0], {})[step.args[1]] = step.args[2]
    return {number: (way[1], way[2]) for number, way in at.items() if len(way) == 2}


def _conflict(first: list, second: list) -> bool:
    """Whether two lists of conditions contradict each other on a flag or a character."""
    wanted = {(op, args) for op, args in first}
    for op, args in second:
        if op in OPPOSITES and any((other, args) in wanted for other in OPPOSITES[op]):
            return True
    asked: list[set[Bit]] = [set(), set()]
    for op, args in [*first, *second]:
        if op in (FLAG_SET, FLAG_CLEAR):
            asked[op == FLAG_SET] |= _named_flags([(op, args)])
    return bool(asked[0] & asked[1])


def entrances(areas: Iterable[Area], places: dict, name: str, screen: int) -> list:
    """Where the scripts of all areas put the party when they send it to a screen."""
    zone, number = places[name]
    found = []
    for area in areas:
        for args in moves(area):
            if args[0] < 0xFA:
                here = area.name == name and args[0] == screen
            elif args[0] == 0xFC:
                same_zone = places.get(area.name, (None,))[0] == zone
                here = same_zone and args[1:3] == bytes([number, screen])
            elif args[0] == 0xFA:
                here = args[1:4] == bytes([zone, number, screen])
            else:
                here = False
            if here and any(args[-2:]) and tuple(args[-2:]) not in found:
                found.append(tuple(args[-2:]))
    return found


def holds(save: bytes, conditions: list[tuple[int, bytes]]) -> bool:
    """Whether a save makes the conditions true. One that isn't read counts as false."""

    def recruit(number: int) -> int:
        return save[RECRUIT_OFFSET + number] & 3

    party = save[PARTY_LIST : PARTY_LIST + PARTY_SIZE]
    for op, args in conditions:
        if op in (FLAG_SET, FLAG_CLEAR, TEMP_SET, TEMP_CLEAR):
            start = FLAGS_OFFSET if op in (FLAG_SET, FLAG_CLEAR) else TEMP_OFFSET
            found = bool(save[start + args[0]] & args[1])
            true = found == (op in (FLAG_SET, TEMP_SET))
        elif op in X_RANGE + Y_RANGE:
            true = args[0] <= save[0x288 if op in X_RANGE else 0x28A] <= args[1]
        elif op in (IN_PARTY, NOT_IN_PARTY):
            true = (args[0] in party) == (op == IN_PARTY)
        elif op in (ACTIVE, NEVER, GONE, EVER):
            state = recruit(args[0])
            true = {
                ACTIVE: state == 1, NEVER: state == 0, GONE: state >= 2, EVER: state > 0,
            }[op]  # fmt: skip
        elif op == LEVEL_CASTLE:
            true = save[CASTLE_LEVEL] >= args[1]
        elif op == ACTIVE_COUNT:
            true = sum(recruit(n) == 1 for n in range(RECRUIT_COUNT)) >= args[0]
        elif op == MONEY_LEAST:
            true = int.from_bytes(save[MONEY : MONEY + 4], "little") >= MONEY_UNIT * args[0]
        elif op == CARRIES:
            slots = range(min(save[ITEM_COUNT], ITEM_SLOTS))
            true = any(save[ITEMS + 4 * n] == args[0] for n in slots)
        else:
            true = op in (BUTTON, FACING, PRESS, RANDOM)
        if not true:
            return False
    return True


def _condition_edits(conditions: list[tuple[int, bytes]],
                     money: int = MONEY_TAG) -> tuple[list[str], dict]:
    """The edits that make conditions true, and what they ask of the party."""
    edits: list[str] = []
    asks: dict = {"in": [], "out": [], "x": None, "y": None, "face": None}
    for op, args in conditions:
        if op not in SUPPORTED:
            raise SkipError(f"condition {op:#04x} isn't supported")
        if op in (FLAG_SET, FLAG_CLEAR):
            sign = "+" if op == FLAG_SET else "-"
            edits.append(f"{FLAGS_OFFSET + args[0]:#x}{sign}{args[1]:#04x}")
        elif op in (TEMP_SET, TEMP_CLEAR):
            sign = "+" if op == TEMP_SET else "-"
            edits.append(f"{TEMP_OFFSET + args[0]:#x}{sign}{args[1]:#04x}")
        elif op in X_RANGE:
            asks["x"] = args[0], args[1]
        elif op in Y_RANGE:
            asks["y"] = args[0], args[1]
        elif op == FACING:
            asks["face"] = FACING_BUTTONS[args[0] & 3]
        elif op in (IN_PARTY, NOT_IN_PARTY):
            asks["in" if op == IN_PARTY else "out"].append(args[0])
        elif op in (ACTIVE, NEVER, GONE, EVER):
            state = {ACTIVE: 1, NEVER: 0, GONE: 2, EVER: 1}[op]
            edits.append(f"{RECRUIT_OFFSET + args[0]:#x}={state:02x}")
        elif op == LEVEL_CASTLE:
            edits.append(f"{CASTLE_LEVEL:#x}={args[1]:02x}")
        elif op == MONEY_LEAST and MONEY_UNIT * args[0] > money:
            raise SkipError(f"it needs {MONEY_UNIT * args[0]} in money: give it with --money")
        elif op == CARRIES:
            # The hero's first slot, one item, not worn.
            edits.append(f"{ITEM_COUNT:#x}=01 {ITEMS:#x}={args[0]:02x}000001")
        elif op == ACTIVE_COUNT:
            numbers = [n for n in range(RECRUIT_COUNT) if n != HERO][: args[0]]
            edits += [f"{RECRUIT_OFFSET + n:#x}=01" for n in numbers]
    return edits, asks


def _party_edits(members: list[int]) -> str:
    listed = bytes(members).ljust(PARTY_SIZE, b"\xff")
    order = bytes(range(len(members))).ljust(PARTY_SIZE, b"\xff")
    return (
        f"{0x287:#x}={len(members):02x} {PARTY_LIST:#x}={listed.hex()} "
        f"{PARTY_ORDER:#x}={order.hex()}"
    )


def _named_flags(conditions: list[tuple[int, bytes]]) -> set[Bit]:
    return {
        (FLAGS_OFFSET + args[0], mask)
        for op, args in conditions
        if op in (FLAG_SET, FLAG_CLEAR)
        for mask in bits(args[1])
    }


def make_plan(areas: dict[str, Area], places: dict, area: Area, event: Event,
              original: bytes, side: str = "below",
              goal: tuple[Area, Event] | None = None, extra: str = "",
              at: tuple[int, int] | None = None, money: int = MONEY_TAG,
              through: Iterable[tuple[Area, Event]] = ()) -> Plan:
    """Build the save that starts an event. `original` is the unedited save.

    With `goal`, the event leads to that one, whose flags are the ones expected.
    `through` lists the events to go through between the two.
    `extra` holds more edits, made last. `at` is where a person stands, for one
    whom a script moves in a way that the events don't tell.
    """
    if area.name not in places:
        raise SkipError("no place byte is known")
    zone, number = places[area.name]
    kind = event_kind(event)
    on_screen = [e for e in events_of(area) if e.screen == event.screen]
    target_area, target = goal or (area, event)
    want, recruits = flags_set(target) | flags_taken(target), recruited(target)
    if not want and not recruits:
        raise SkipError("its script sets no flag, so there is nothing to check")

    before: list[Event] = []
    shown = event.visible
    position: tuple[int, int] | None = None
    button = None
    if kind != "auto":
        if at:
            head = next((e for e in people_of(on_screen) if e.actor == event.actor), event)
        else:
            head, before = standing(on_screen, event)
        if before or at:
            shown = head.visible
        position = at or head.position
        if position[0] in PLACED_LATER:
            try:
                position, prepared = placed_by(on_screen, head, event.conditions + shown)
                shown = shown + prepared
            except SkipError:
                # The hero walks from an entrance to where RAM says that the person is.
                if not head.own:
                    raise
                position = None
        (dx, dy), button = SIDES[side]
        if position is not None:
            position = position[0] + dx, position[1] + dy
            if min(position) < 0:
                raise SkipError(f"no room {side}")
    needed = event.conditions + event.object_flags + shown
    if event.object_flags:
        needed = event.conditions + shown + [
            (FLAG_SET if op == FLAG_SET else FLAG_CLEAR, args)
            for op, args in event.object_flags
        ]  # fmt: skip
    needed = needed + people_shown(on_screen, event, needed)
    if goal:
        there = [e for e in events_of(target_area) if e.screen == target.screen]
        needed = needed + people_shown(there, target, needed)
    edits, asks = _condition_edits(needed, money)
    tested = _named_flags(needed)
    # Flags that the event sets start clear, unless its trigger asks for them.
    edits = [f"{o:#x}-{m:#04x}" for o, m in sorted(want - tested)] + edits
    want = {bit for bit in want if not _starts_set(needed, bit)}

    if asks["face"]:
        button = asks["face"]
    if position is None:
        others = [e for e in on_screen if e is not event and event_kind(e) == "auto"]
        ways = entrances(areas.values(), places, area.name, event.screen)
        position = _place(asks["x"], asks["y"], ways, others)

    acting = cast(event)
    for other in on_screen if not acting else ():
        # An event that prepares the screen for this one can line the party up.
        shared = _named_flags(event.conditions) & _named_flags(other.conditions)
        if other.flags & PREPARES and shared and not _conflict(needed, other.conditions):
            acting += [n for n in cast(other) if n not in acting]
    if goal:
        acting += [n for n in cast(target) if n not in acting]
    members = [HERO, *(n for n in acting + asks["in"] if n != HERO)]
    members = [n for n in dict.fromkeys(members) if n not in asks["out"]]
    if len(members) == 1 and not acting:
        size = original[0x287]
        members = [n for n in original[PARTY_LIST : PARTY_LIST + size] if n not in asks["out"]]
    members = members[:PARTY_SIZE]

    where = [
        f"0x284={number:02x}{event.screen:02x}{zone:02x}",
        f"0x288=u16:{position[0]}",
        f"0x28a=u16:{position[1]}",
        _party_edits(members),
    ]
    if not any(op == LEVEL_CASTLE for op, _ in needed):
        # The castle has a set of areas for each level.
        level = {"VB5B": 2, "VB5C": 3}.get(area.name[:4], 1)
        where.append(f"{CASTLE_LEVEL:#x}={level:02x}")
    edits = where + edits
    placed = bytearray(original)
    apply_edits(placed, " ".join(edits), GAMES[GAME][1])
    recruits = {n for n in recruits if not placed[RECRUIT_OFFSET + n] & 1}

    # Keep other events that the save would start from running first.
    protected = tested | want
    others = before + [
        e for e in on_screen
        if e is not event and event_kind(e) == "auto" and not e.flags & PREPARES
    ]  # fmt: skip
    for other in others:
        save = bytearray(original)
        apply_edits(save, " ".join(edits), GAMES[GAME][1])
        if not holds(bytes(save), other.conditions):
            continue
        for op, args in other.conditions:
            pair = _named_flags([(op, args)])
            if pair and not pair & protected:
                sign = "-" if op == FLAG_SET else "+"
                edits.append(f"{FLAGS_OFFSET + args[0]:#x}{sign}{args[1]:#04x}")
                protected |= pair
                break
    if extra:
        edits.append(extra)
    if kind == "press" and not at:
        # An event that prepares the screen can have moved the person.
        save = bytearray(original)
        apply_edits(save, " ".join(edits), GAMES[GAME][1])
        people = people_of(on_screen)
        moved = _prepared(on_screen, bytes(save)).get(people.index(head)) if head in people else None
        if moved and not set(moved) & set(PLACED_LATER) and moved != head.position:
            x, y = moved[0] + dx, moved[1] + dy
            edits.append(f"0x288=u16:{x} 0x28a=u16:{y}")
    return Plan(event_name(target_area, target), kind, " ".join(edits), want, recruits,
                button, side if kind != "auto" else "", target_area,
                event_name(area, event) if goal else "", area if goal else None,
                [*through, (target_area, target)],
                max((args[0] for op, args in event.conditions if op == RANDOM), default=0))


def _place(across: tuple | None, down: tuple | None, ways: list,
           others: list[Event]) -> tuple[int, int]:
    """A position in the trigger's range, or at an entrance, that starts no other event."""
    x, y = ways[0] if ways else UNKNOWN_POSITION
    if across or down:
        left, right = across or (x, x)
        top, bottom = down or (y, y)
        middle = (left + right) // 2, (top + bottom) // 2
        ways = sorted(
            ((a, b) for a in range(left, right + 1) for b in range(top, bottom + 1)),
            key=lambda way: abs(way[0] - middle[0]) + abs(way[1] - middle[1]),
        )
    ways = ways or [UNKNOWN_POSITION]
    clear = (way for way in ways if not any(_covers(e.conditions, way) for e in others))
    return next(clear, ways[0])


def _starts_set(conditions: list[tuple[int, bytes]], bit: Bit) -> bool:
    return any(op == FLAG_SET and bit in _named_flags([(op, args)]) for op, args in conditions)


def _covers(conditions: list[tuple[int, bytes]], position: tuple[int, int]) -> bool:
    """Whether a trigger has a range of positions, and this one is in it."""
    ranges = [(op, args) for op, args in conditions if op in X_RANGE + Y_RANGE]
    return bool(ranges) and all(
        args[0] <= position[0 if op in X_RANGE else 1] <= args[1] for op, args in ranges
    )


def changed_bits(old: bytes, new: bytes) -> tuple[set[Bit], set[Bit]]:
    """The event flags that went on, and those that went off. Offsets are the save's."""
    on, off = set(), set()
    for offset in range(FLAGS_OFFSET, FLAGS_END):
        on |= {(offset, mask) for mask in bits(new[offset] & ~old[offset])}
        off |= {(offset, mask) for mask in bits(old[offset] & ~new[offset])}
    return on, off


def new_recruits(old: bytes, new: bytes) -> set[int]:
    return {
        number for number in range(RECRUIT_COUNT)
        if new[RECRUIT_OFFSET + number] & 1 > old[RECRUIT_OFFSET + number] & 1
    }  # fmt: skip


def verdict(plan: Plan, old: bytes, new: bytes, ran: Iterable[str] = (),
            seen: Iterable[Bit] = ()) -> str:
    """The result's word. `seen` holds flags that went on, and that a later script cleared."""
    on = changed_bits(old, new)[0] | (set(seen) & plan.want)
    joined = new_recruits(old, new)
    if plan.want <= on and plan.recruits <= joined:
        return "OK" if (on, joined) == (plan.want, plan.recruits) else "EXTRA"
    if plan.want & on or plan.recruits & joined:
        return "PART"
    return "MISS" if plan.name in ran else "NOSTART"


def show_bits(found: set[Bit]) -> str:
    return ",".join(f"{o:x}.{m.bit_length() - 1}" for o, m in sorted(found)) or "-"


def show_people(found: set[int]) -> str:
    return ",".join(f"{n:02x}" for n in sorted(found)) or "-"


def report(plan: Plan, word: str, old: bytes, new: bytes, presses: int,
           ran: Iterable[str] = (), seen: Iterable[Bit] = ()) -> str:
    on, off = changed_bits(old, new)
    cleared = (set(seen) & plan.want) - on
    return (
        f"{plan.name} {word} want {show_bits(plan.want)} on {show_bits(on)} "
        f"off {show_bits(off)} recruits {show_people(plan.recruits)} "
        f"joined {show_people(new_recruits(old, new))} "
        f"side {plan.side or '-'} presses {presses} "
        f"ran {','.join(ran) or '-'}"
        + (f" on for a while {show_bits(cleared)}" if cleared else "")
    )


class Runner:
    """Run plans in PCSX-Redux, a card of saves at a time."""

    def __init__(self, base: bytes, name: str, client: ReduxClient, driver: Driver,
                 slot: int = 7, presses: int = 150, answer: int = 1, log=print,
                 money: int = MONEY_TAG, seed: int | None = None) -> None:
        self.base, self.name, self.client, self.driver = base, name, client, driver
        self.slot, self.presses, self.answer, self.log = slot, presses, answer, log
        self.money, self.seed = money, seed
        self.cards = 0
        self.profile = PROFILES[GAME]

    def state(self, save: bytes) -> bytes:
        """The save, with the bytes that RAM holds now in their place."""
        ram = self.client.read(STATE_ADDRESS, 0x1000) + self.client.read(STATE_ADDRESS + 0x1000, 0xB60)
        return save[:STATE_SAVE_OFFSET] + ram

    def start(self, plans: list[Plan]) -> list[bytes]:
        """Pack the saves on a card, and start the emulator at the list of saves."""
        self.cards += 1
        path = LOCAL / "games" / GAME / "edited" / f"{self.name}{self.cards}.mcd"
        first, *rest = [
            f"{MONEY:#x}=u32:{self.money + n} {plan.edits}" for n, plan in enumerate(plans, 1)
        ]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(build(self.base, GAME, first, rest))
        self.log(f"# card {path.stem}: {' '.join(plan.name for plan in plans)}")
        restart(self.profile, GAME, path, self.client)
        self.driver.open_list(self.profile)
        self.client.save_state(self.slot)
        card = read_card(path.read_bytes())
        return [card.save_bytes(save) for save in card.saves]

    def load(self, number: int) -> None:
        """Load a save from the list, and again if its money says it is another one."""
        for _ in range(LOAD_TRIES):
            self.client.load_state(self.slot)
            self.driver.wait(LIST_WAIT)
            if self.seed is not None:
                self.client.write_ram(RANDOM_SEED, struct.pack("<I", self.seed & 0xFFFFFFFF))
            try:
                self.driver.pick(self.profile, number)
            except StoppedError:
                raise
            except LoadError:
                pass  # an event over a black screen looks like a load that didn't end
            address = STATE_ADDRESS + MONEY - STATE_SAVE_OFFSET
            if self.client.read_i32(address) == self.money + number:
                return
        raise StoppedError(f"save {number} didn't load in {LOAD_TRIES} tries")

    def position(self) -> tuple[int, int]:
        x, y = self.client.read(HERO_ACTOR, 2)
        return x, y

    def block(self, address: int, size: int) -> bytes:
        """Read more bytes than one request returns."""
        return b"".join(
            self.client.read(address + at, min(READ_LIMIT, size - at)) for at in range(0, size, READ_LIMIT)
        )

    def map(self) -> set[tuple[int, int]]:
        """Where the map of the screen shown now has walls."""
        (start,) = struct.unpack("<I", self.client.read(MAP_POINTER))
        head = self.client.read(start, MAP_SIZE)
        width, height = struct.unpack_from("<hh", head)
        (blocks_at,), (blocked_at,) = (struct.unpack_from("<I", head, at) for at in (MAP_BLOCKS, MAP_BLOCKED))
        blocks = struct.unpack(f"<{width * height}H", self.block(blocks_at, 2 * width * height))
        return map_walls(width, height, blocks, self.block(blocked_at, max(blocks) // 2 + 1))

    def people(self, count: int) -> list[tuple[int, int]]:
        """Where the first people of the screen stand now."""
        (start,) = struct.unpack("<I", self.client.read(PEOPLE_POINTER))
        records = self.client.read(start, ACTOR_SIZE * count)
        return [(records[at], records[at + 1]) for at in range(0, len(records), ACTOR_SIZE)]

    def approach(self, area: Area, event: Event, save: bytes, tried: set[str], walls: set) -> bool:
        """Walk next to the person or the spot of an event, on a side not tried yet, and turn to it."""
        if save[0x285] != event.screen:
            return False
        on_screen = [e for e in events_of(area) if e.screen == event.screen]
        people = self.people(len(people_of(on_screen)))
        number = person_number(area, event)
        x, y = event.position if number is None else people[number]
        if {x, y} & set(PLACED_LATER) or (x, y) == (0, 0):
            return False
        # Stay off the positions that start another event, such as an exit.
        for other in on_screen:
            rest = [c for c in other.conditions if c[0] not in X_RANGE + Y_RANGE]
            if event_kind(other) == "auto" and len(rest) < len(other.conditions) and holds(save, rest):
                walls |= {(a, b) for a in range(128) for b in range(128) if _covers(other.conditions, (a, b))}
        for index, place in enumerate(people):
            if index != number:
                walls |= around(*place)
        walls |= self.map()

        def hold(button: str, tiles: int) -> None:
            self.driver.press(button, TILE_WAIT, TILE_FRAMES * tiles)

        def started() -> bool:
            (pointer,) = struct.unpack("<I", self.client.read(SCRIPT_POINTER))
            return running(area, pointer) is not None

        def person() -> tuple[int, int]:
            return self.people(len(people))[number] if number is not None else (x, y)

        for side, ((dx, dy), button) in SIDES.items():
            if side in tried:
                continue
            tried.add(side)
            near = around(x, y) if number is not None else {(x, y)}
            if walk(self.position, hold, [(x + dx, y + dy)], walls | near, started):
                if person() == (x, y):
                    hold(button, 1)
                    return True
                return self.chase(person, hold, walls, started)
            if started():
                return False
            if person() != (x, y):
                return self.chase(person, hold, walls, started)
        return False

    def chase(self, person, hold, walls: set, started) -> bool:
        """Follow a person who walks about, until a press of X would reach them."""
        for _ in range(CHASE_MOVES):
            x, y = person()
            hx, hy, *_, facing = self.client.read(HERO_ACTOR, 5)
            sides = [button for button in REACH if reaches((hx, hy), button, (x, y))]
            if ACTOR_FACING[facing & 3] in sides:
                return True
            if sides:
                hold(sides[0], 1)
                continue
            goals = [
                (a, b) for a in range(max(x - 2, 0), x + 3) for b in range(max(y - 2, 0), y + 3)
                if any(reaches((a, b), button, (x, y)) for button in REACH)
            ]
            walk(self.position, hold, goals, walls, started, moves=1)
            if started():
                break
        return False

    def page(self, plan: Plan, save: bytes) -> str:
        """Page through one loaded event, and return the result's line."""
        ran: list[str] = []
        area = plan.first_area or plan.area
        count = idle = still = last = answered = 0
        give_up = GIVE_UP * (2 if plan.first else 1) + 8 * plan.random
        now = self.state(save)
        seen: set[Bit] = set()
        tried: set[str] = set()
        walls: set[tuple[int, int]] = set()
        way = list(plan.way)
        on: set[Bit] = set()
        while count < self.presses and verdict(plan, save, now, seen=seen) not in ("OK", "EXTRA"):
            (pointer,) = struct.unpack("<I", self.client.read(SCRIPT_POINTER))
            if plan.first_area and now[0x284:0x287:2] != save[0x284:0x287:2]:
                area = plan.area
            name = running(area, pointer)
            if name and name not in ran:
                ran.append(name)
            idle = 0 if name else idle + 1
            still = still + 1 if name and pointer == last else 0
            last = pointer
            if idle > (ENDED if plan.name in ran else give_up) or still > STUCK:
                break
            # A short event can start and end between two reads.
            ready = idle > (1 if plan.first in ran else 4 if plan.first else 2)
            while way and (event_name(*way[0]) in ran or flags_set(way[0][1]) & on):
                del way[0]
                tried, walls = set(), set()
            if way and ran and not name and not ready and event_kind(way[0][1]) != "auto":
                # Another press would talk again to the person of the event before.
                self.driver.wait(TILE_WAIT)
                continue
            if (way and ready and len(tried) < len(SIDES) and event_kind(way[0][1]) != "auto"
                    and self.approach(*way[0], now, tried, walls)):
                pass
            elif plan.button and not name and not {plan.name, plan.first} & set(ran):
                self.driver.press(plan.button, 12, 3)
            elif not name and plan.first in ran and plan.name not in ran:
                # The event before left the hero near the person, one way or another.
                self.driver.press(FACING_BUTTONS[idle % 4], 12, 3)
            elif name and self.answer > 1 and pointer != answered and pointer in _choices(area):
                # Once for each choice, after its text is drawn: another press of
                # DOWN would move on from the answer.
                self.driver.wait(TEXT_WAIT)
                for _ in range(self.answer - 1):
                    self.driver.press("DOWN", 12, 3)
                answered = pointer
            self.driver.press("CROSS", 30, 3)
            count += 1
            now = self.state(save)
            on = changed_bits(save, now)[0]
            seen |= on
        self.driver.wait(30)
        now = self.state(save)
        seen |= changed_bits(save, now)[0]
        line = report(plan, verdict(plan, save, now, ran, seen), save, now, count, ran, seen)
        return line + (f" stuck at {pointer:x}" if still > STUCK else "")

    def stopped(self, plan: Plan, save: bytes) -> str:
        """What RAM holds after a freeze: the flags on, and the script's next command."""
        try:
            ram = self.client.read_ram()
        except LinkError:
            return "RAM not read"
        start = STATE_ADDRESS & 0x1FFFFF
        now = save[:STATE_SAVE_OFFSET] + ram[start : start + 0x1B60]
        (pointer,) = struct.unpack_from("<I", ram, SCRIPT_POINTER & 0x1FFFFF)
        return f"on {show_bits(changed_bits(save, now)[0])} script at {pointer:x}"

    def run(self, plans: list[Plan], shots: Path | None = None) -> dict[str, str]:
        """Run each plan. Returns each event's result word."""
        words: dict[str, str] = {}
        queue = list(plans)
        while queue:
            group = queue[:SAVES_PER_CARD]
            saves = self.start(group)
            for number, plan in enumerate(group, 1):
                queue.pop(0)
                save = saves[number - 1]
                try:
                    self.load(number)
                    line = self.page(plan, save)
                except StoppedError as error:
                    line = f"{plan.name} STOP {self.stopped(plan, save)} {error}"
                words[plan.name] = line.split()[1]
                self.log(line)
                if shots is not None:
                    shots.mkdir(parents=True, exist_ok=True)
                    picture = shots / f"{plan.name.replace(':', '-')}.png"
                    picture.write_bytes(self.client.screenshot())
                if words[plan.name] == "STOP":
                    break
        return words


def logged(text: str, retry: bool) -> set[str]:
    """The events in a log, or with `retry`, only those that set all their flags."""
    lines = [line.split() for line in text.splitlines() if line and line[0] != "#"]
    return {words[0] for words in lines if not retry or words[1] in ("OK", "EXTRA")}


def choose(areas: dict[str, Area], open_flags: dict[str, set[Bit]], kinds: set[str],
           names: set[str], recruits: bool) -> list[tuple[Area, Event]]:
    """The events to run: those named, or those that set a flag still open.

    A name can be several events with slashes between them, for those that lead
    to another. Only the last is returned.
    """
    names = {name.split("/")[-1] for name in names}
    found = []
    for area in areas.values():
        for event in events_of(area):
            name = event_name(area, event)
            if names:
                if name in names:
                    found.append((area, event))
            elif name in open_flags and event_kind(event) in kinds:
                if not recruits or recruited(event):
                    found.append((area, event))
    return found


def _position(text: str) -> tuple[int, int]:
    x, y = text.split(",")
    return int(x, 0), int(y, 0)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run-events",
        description="Run Suikoden's events in PCSX-Redux, and compare the flags they set.",
    )
    parser.add_argument("disc", type=Path, help="the disc image's .bin file")
    parser.add_argument("--base", type=Path, required=True, help="a card that holds one save")
    parser.add_argument("--kind", action="append", choices=("auto", "press", "object"),
                        help="only events that start this way; give it once for each")
    parser.add_argument("--recruits", action="store_true", help="only events that recruit someone")
    parser.add_argument("--event", action="append", default=[], metavar="AREA:SCREEN:EVENT",
                        help="run this event, whatever its flags' status; give FIRST/EVENT, or "
                             "more with slashes, to start from FIRST, which leads to it")
    parser.add_argument("--side", action="append", choices=tuple(SIDES),
                        help="where to stand for a press; by default below, then left, right, and above")
    parser.add_argument("--answer", type=int, default=1, metavar="N",
                        help="pick the Nth answer of every choice; the first by default")
    parser.add_argument("--edit", default="", metavar="EDITS",
                        help="more edits for every save, as build-card takes them, made last")
    parser.add_argument("--at", type=_position, metavar="X,Y",
                        help="where the person stands, for one that the script can't place")
    parser.add_argument("--money", type=int, default=MONEY_TAG,
                        help=f"the hero's money, plus the save's number; {MONEY_TAG} by default")
    parser.add_argument("--seed", type=lambda text: int(text, 0), metavar="N",
                        help="the seed of the random numbers when a save loads, for a trigger that draws one")
    parser.add_argument("--presses", type=int, default=150,
                        help="how many presses of X to give an event; 150 by default")
    parser.add_argument("--limit", type=int, help="run at most this many events")
    parser.add_argument("--log", type=Path, help="append the results here, and skip events already in it")
    parser.add_argument("--retry", action="store_true",
                        help="with --log, run again the events in it that never set all their flags")
    parser.add_argument("--shots", type=Path, help="write a screenshot of each event's end to this folder")
    parser.add_argument("--name", default="run-events-", help="how the cards' names start")
    parser.add_argument("--slot", type=int, default=7, help="the save state slot to use")
    parser.add_argument("--dry-run", action="store_true", help="print the saves, and run nothing")
    parser.add_argument("--port", type=int, default=8080)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        areas = {area.name: area for area in read_areas(args.disc)}
        places = read_places((DOCS / "save-layout.md").read_text(encoding="utf-8"))
        open_flags = read_open_flags((DOCS / "event-flags.md").read_text(encoding="utf-8"))
        base = args.base.read_bytes()
        card = read_card(base)
        original = card.save_bytes(card.find_save())
        done = set()
        if args.log and args.log.exists():
            done = logged(args.log.read_text(encoding="utf-8"), args.retry)
        kinds = set(args.kind or ("auto", "press", "object"))
        leads = {name.split("/")[-1]: name.split("/")[:-1] for name in args.event if "/" in name}
        by_name = {event_name(a, e): (a, e) for a in areas.values() for e in events_of(a)}
        if unknown := {n for name in args.event for n in name.split("/")} - set(by_name):
            raise ValueError(f"no such event: {', '.join(sorted(unknown))}")
        picked = [
            (area, event)
            for area, event in choose(areas, open_flags, kinds, set(args.event), args.recruits)
            if event_name(area, event) not in done
        ][: args.limit]

        def log(line: str) -> None:
            print(line, flush=True)
            if args.log and not args.dry_run:
                with args.log.open("a", encoding="utf-8", newline="\n") as file:
                    file.write(line + "\n")

        driver = Driver(ReduxClient(port=args.port), LOCAL / "games" / GAME / "screens",
                        stall_timeout=8, log=lambda _: None)
        runner = Runner(base, args.name, driver.client, driver, args.slot, args.presses, args.answer, log, args.money,
                        args.seed)
        skipped: dict[str, str] = {}
        for side in args.side or SIDES:
            plans = []
            for area, event in picked:
                name = event_name(area, event)
                start, goal, through = (area, event), None, []
                if name in leads:
                    (start, *through), goal = [by_name[lead] for lead in leads[name]], (area, event)
                if side != "below" and not args.side and event_kind(start[1]) == "auto":
                    continue
                try:
                    plans.append(make_plan(areas, places, *start, original, side, goal,
                                           args.edit, args.at, args.money, through))
                    skipped.pop(name, None)
                except SkipError as error:
                    skipped[name] = str(error)
            if args.dry_run:
                for plan in plans:
                    print(f"{plan.name} {plan.kind} want {show_bits(plan.want)} "
                          f"recruits {show_people(plan.recruits)}\n  {plan.edits}")
                break
            words = runner.run(plans, args.shots)
            # Try the next side only for those that didn't start.
            again = {name for name, word in words.items() if word == "NOSTART"}
            again |= set(skipped)
            picked = [(a, e) for a, e in picked if event_name(a, e) in again]
        for name, reason in sorted(skipped.items()):
            print(f"# skipped {name}: {reason}")
    except (OSError, ValueError, DiscError, EventError, LinkError, PngError, LoadError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
