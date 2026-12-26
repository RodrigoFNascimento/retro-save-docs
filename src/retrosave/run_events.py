"""Run Suikoden's events from edited saves, and compare the flags they set.

Usage:
    run-events DISC --base CARD [--kind auto|press|object] [--recruits]
               [--event AREA:SCREEN:EVENT ...] [--limit N] [--log FILE]
               [--name NAME] [--dry-run]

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
    RECRUIT_OFFSET,
    TEMP_OFFSET,
    Area,
    Event,
    EventError,
    bits,
    read_areas,
)

GAME = "suikoden"
DOCS = ROOT / "games" / GAME

# RAM holds the save from this offset on.
STATE_ADDRESS = 0x801B8000
STATE_SAVE_OFFSET = 0x284
FLAGS_END = 0x500
RECRUIT_COUNT = 0x6C
# The address of the command that the game's script runs next, or 0.
SCRIPT_POINTER = 0x8017AF84

SAVES_PER_CARD = 7
HERO = 8
PARTY_SIZE = 6
PARTY_LIST, PARTY_ORDER = 0x28C, 0x292
CASTLE_LEVEL = 0x2B8
# Two commands that name party members who act: a list of them after a count, and
# four bytes for each, which start with the character and end with a position.
OP_CAST, OP_LINE_UP = 0x3B, 0x34
OP_ACTOR = 0x07

# Trigger conditions.
FACING, PRESS = 0x04, 0x05
FLAG_SET, FLAG_CLEAR, TEMP_SET, TEMP_CLEAR = 0x07, 0x08, 0x09, 0x0A
X_RANGE, Y_RANGE = (0x01, 0x0B), (0x02, 0x0C)
IN_PARTY, NOT_IN_PARTY = 0x0E, 0x0F
ACTIVE, NEVER, GONE, LEVEL_CASTLE, RANDOM, ACTIVE_COUNT, EVER = (
    0x10, 0x11, 0x12, 0x14, 0x15, 0x16, 0x19,
)  # fmt: skip
SUPPORTED = {
    *X_RANGE, *Y_RANGE, FACING, PRESS, FLAG_SET, FLAG_CLEAR, TEMP_SET, TEMP_CLEAR,
    IN_PARTY, NOT_IN_PARTY, ACTIVE, NEVER, GONE, LEVEL_CASTLE, RANDOM, ACTIVE_COUNT,
    EVER,
}  # fmt: skip

# An event record with this bit prepares the screen, such as where people stand.
PREPARES = 0x10
PERSON = 0x01
# A position that a script sets later.
PLACED_LATER = (0xFE, 0xFF)

# Where to stand on a screen that no script sends the party to.
UNKNOWN_POSITION = (0x17, 0x17)

# Presses with no script running before the script gives an event up: before it
# starts, and after it ends. And presses without a new command, as in a menu.
GIVE_UP, ENDED, STUCK = 10, 5, 40
LOAD_TRIES = 4

# The hero's money tells the saves of a card apart, because a press in the
# list of saves can get lost.
MONEY = 0x2A0
MONEY_TAG = 5000

# Where the hero stands to act on something, in the order tried, as the offset
# from it and the button that faces it.
SIDES = {
    "below": ((0, 2), "UP"),
    "left": ((-2, 0), "RIGHT"),
    "right": ((2, 0), "LEFT"),
    "above": ((0, -2), "DOWN"),
}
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
    return {
        address: event_name(area, event)
        for event in events_of(area)
        for step in event.steps
        if step.op != OP_END
        for address in range(step.address, step.address + 1 + len(step.args))
    }


def running(area: Area, pointer: int) -> str | None:
    """The event whose script the pointer is in, if the area has one there."""
    return _commands(area).get(pointer)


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


def standing(events: list[Event], event: Event) -> tuple[Event, list[Event]]:
    """The record that places a person or an object, and those that come before this one.

    A person with several events has one record for each. The first gives the
    position, and the rest have 0, 0. The game runs the first whose trigger
    holds.
    """
    before = []
    here = events.index(event)
    for other in reversed(events[: here + 1]):
        if other is not event:
            if other.actor != event.actor or not other.flags & PERSON:
                break
            before.append(other)
        if other.position != (0, 0):
            return other, before
    raise SkipError("no position")


def placed_by(events: list[Event], head: Event, needed: list) -> tuple[tuple[int, int], list]:
    """Where an event that prepares the screen puts a person, and its conditions.

    Command 7 takes the person's number on the screen, 1 for the position from
    left to right or 2 for top to bottom, and the value.
    """
    people = [e for e in events if e.flags & PERSON and e.position != (0, 0)]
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


def _conflict(first: list, second: list) -> bool:
    """Whether two lists of conditions ask for the same flag set and clear."""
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
        else:
            true = op in (FACING, PRESS, RANDOM)
        if not true:
            return False
    return True


def _condition_edits(conditions: list[tuple[int, bytes]]) -> tuple[list[str], dict]:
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
              original: bytes, side: str = "below") -> Plan:
    """Build the save that starts an event. `original` is the unedited save."""
    if area.name not in places:
        raise SkipError("no place byte is known")
    zone, number = places[area.name]
    kind = event_kind(event)
    on_screen = [e for e in events_of(area) if e.screen == event.screen]
    want, recruits = flags_set(event), recruited(event)

    before: list[Event] = []
    shown = event.visible
    position: tuple[int, int] | None = None
    button = None
    if kind != "auto":
        head, before = standing(on_screen, event)
        if before:
            shown = head.visible
        position = head.position
        if position[0] in PLACED_LATER:
            position, prepared = placed_by(on_screen, head, event.conditions + shown)
            shown = shown + prepared
        (dx, dy), button = SIDES[side]
        position = position[0] + dx, position[1] + dy
        if min(position) < 0:
            raise SkipError(f"no room {side}")
    needed = event.conditions + event.object_flags + shown
    if event.object_flags:
        needed = event.conditions + shown + [
            (FLAG_SET if op == FLAG_SET else FLAG_CLEAR, args)
            for op, args in event.object_flags
        ]  # fmt: skip
    edits, asks = _condition_edits(needed)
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

    members = [HERO, *(n for n in cast(event) + asks["in"] if n != HERO)]
    members = [n for n in dict.fromkeys(members) if n not in asks["out"]]
    if len(members) == 1 and not cast(event):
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
    return Plan(event_name(area, event), kind, " ".join(edits), want, recruits,
                button, side if kind != "auto" else "", area)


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


def verdict(plan: Plan, old: bytes, new: bytes, ran: Iterable[str] = ()) -> str:
    on, _ = changed_bits(old, new)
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
           ran: Iterable[str] = ()) -> str:
    on, off = changed_bits(old, new)
    return (
        f"{plan.name} {word} want {show_bits(plan.want)} on {show_bits(on)} "
        f"off {show_bits(off)} recruits {show_people(plan.recruits)} "
        f"joined {show_people(new_recruits(old, new))} "
        f"side {plan.side or '-'} presses {presses} "
        f"ran {','.join(ran) or '-'}"
    )


class Runner:
    """Run plans in PCSX-Redux, a card of saves at a time."""

    def __init__(self, base: bytes, name: str, client: ReduxClient, driver: Driver,
                 slot: int = 7, presses: int = 150, answer: int = 1, log=print) -> None:
        self.base, self.name, self.client, self.driver = base, name, client, driver
        self.slot, self.presses, self.answer, self.log = slot, presses, answer, log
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
            f"{MONEY:#x}=u32:{MONEY_TAG + n} {plan.edits}" for n, plan in enumerate(plans, 1)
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
            try:
                self.driver.pick(self.profile, number)
            except StoppedError:
                raise
            except LoadError:
                pass  # an event over a black screen looks like a load that didn't end
            address = STATE_ADDRESS + MONEY - STATE_SAVE_OFFSET
            if self.client.read_i32(address) == MONEY_TAG + number:
                return
        raise StoppedError(f"save {number} didn't load in {LOAD_TRIES} tries")

    def page(self, plan: Plan, save: bytes) -> str:
        """Page through one loaded event, and return the result's line."""
        ran: list[str] = []
        count = idle = still = last = 0
        now = self.state(save)
        while count < self.presses and verdict(plan, save, now) not in ("OK", "EXTRA"):
            (pointer,) = struct.unpack("<I", self.client.read(SCRIPT_POINTER))
            name = running(plan.area, pointer)
            if name and name not in ran:
                ran.append(name)
            idle = 0 if name else idle + 1
            still = still + 1 if name and pointer == last else 0
            last = pointer
            if idle > (ENDED if plan.name in ran else GIVE_UP) or still > STUCK:
                break
            if plan.button and not name and plan.name not in ran:
                self.driver.press(plan.button, 12, 3)
            elif name:
                for _ in range(self.answer - 1):
                    self.driver.press("DOWN", 12, 3)
            self.driver.press("CROSS", 30, 3)
            count += 1
            now = self.state(save)
        self.driver.wait(30)
        now = self.state(save)
        line = report(plan, verdict(plan, save, now, ran), save, now, count, ran)
        return line + (f" stuck at {pointer:x}" if still > STUCK else "")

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
                except StoppedError:
                    line = f"{plan.name} STOP side {plan.side or '-'}"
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
    """The events to run: those named, or those that set a flag still open."""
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
                        help="run this event, whatever its flags' status")
    parser.add_argument("--side", action="append", choices=tuple(SIDES),
                        help="where to stand for a press; by default below, then left, right, and above")
    parser.add_argument("--answer", type=int, default=1, metavar="N",
                        help="pick the Nth answer of every choice; the first by default")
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
        runner = Runner(base, args.name, driver.client, driver, args.slot, answer=args.answer, log=log)
        skipped: dict[str, str] = {}
        for side in args.side or SIDES:
            plans = []
            for area, event in picked:
                if side != "below" and not args.side and event_kind(event) == "auto":
                    continue
                try:
                    plans.append(make_plan(areas, places, area, event, original, side))
                    skipped.pop(event_name(area, event), None)
                except SkipError as error:
                    skipped[event_name(area, event)] = str(error)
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
