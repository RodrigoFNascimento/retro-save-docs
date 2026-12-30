"""Run Suikoden II's events from one save state, and log the flags they set.

Usage:
    run-suikoden-ii-events DISC --base CARD --log FILE [--copies N] [--first N]
                           [--states NAMES] [--limit SECONDS] [--test FLAG]
                           [--party IDS] [--save OFFSET:BYTES] [--ram ADDRESS:BYTES]
                           [--answer N] [--menu BUTTONS] [--until FLAG] [--interpreter]
                           EVENT...|@FILE

An event is AREA:SCREEN:EVENT, such as VF05:0:12, as suikoden-ii-events prints
it, and @FILE names a file that lists events. For each, the script takes the
first save of the card, writes the event's place, a position, and the flags,
people, and party that its trigger asks for, and puts that save in RAM over the
one that the game has just read. The game then goes on as if it had loaded it.
The script puts the hero where the trigger wants, and presses X through the
scene. A script that asks something runs again with other answers, and each try
that brings a flag on, or brings it on with less help, gets a line in the log.
Its first word is:

    OK      every flag that the script sets went on, from the event's own trigger
    SHOW    the same, but someone the script waits for had to be put on the screen
    STEER   the same, but the script was made to take the branch with the flag
    SKIP    the same, but the script was stepped past commands that stood still
    HAND    the same, but the script was started by a write to RAM
    PART    some of the flags went on
    MISS    none did
    FAIL    the game stopped, or the emulator did

After it come the flags that went on, by the help that the scene had had by
then (alone, shown, steered, stepped, or by-hand), those that stayed off, the flags that
went on besides, the events that ran, the conditions of the trigger that didn't
hold, and the command at which the script stood still.

--states names the saves to try for each event, in turn, until every flag has
gone on without help:

    all     every other flag is on
    none    every other flag is off
    story   the flags are on that must be on for the event to be reached: those
            that every event which sets a needed flag needs itself, and so on

--test OFFSET:MASK tests a flag instead: each event, whose trigger must test the
flag, runs twice, the second time with only that flag changed. The line says
GOOD when it ran the first time only, BOTH when it ran both times, and NONE when
it didn't run.

Some scenes need more than their trigger says. These options change every try:

    --party 1,1C        the party, as character IDs in hex. A party of the hero
                        alone, 1, helps when followers can't walk to the hero
    --save 1C18:F0048003  bytes to write in the save, such as the start position,
                        in pixels. Start off the trigger's spot when an exit
                        shares it, or when the area must load a file first
    --ram 800EB7E4:54A10E80  bytes to write in RAM before the area loads
    --answer 1          answer every question with this answer, counted from 0
    --menu DOWN,CROSS/TRIANGLE  what to press in the menus that a script opens, over
                        and over, with a slash before the buttons of the next menu
    --until 20FF:40     go on until this flag is on too, for one that a program
                        sets after the script opens it, such as a battle's
    --interpreter       run without the recompiler, which hides reads from bad
                        addresses. A line that says "stopped" then has the
                        instruction in epc. Some scenes run in one mode only

A file named stop in the log's folder stops the run after the events that are
running. The results are for the North American release, SLUS-00958.
"""

from __future__ import annotations

import argparse
import random
import struct
import sys
import time
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path

from retrosave.identify_disc import DiscError
from retrosave.load_card import LoadError, StoppedError, find_card
from retrosave.psx_memcard import CardError, read_card
from retrosave.run_saves import HERO_POSITION, STATES, CopiesInUse, Copy, claim, move_hero, run_jobs
from retrosave.suikoden_ii_events import (
    BASES,
    COMMANDS,
    CONDITIONS,
    LABEL_END,
    OP_ANSWER,
    OP_CAST,
    OP_CAST_WITH,
    OP_CLEAR,
    OP_JUMP,
    OP_SECOND_CLEAR,
    OP_SECOND_SET,
    OP_SET,
    OP_TEXT,
    SCREEN_SIZE,
    Area,
    Event,
    EventError,
    Step,
    read_areas,
)

GAME = "suikoden-ii"
BLOCK = STATES[GAME]

# Save offsets.
CHARACTERS, CHARACTER_SIZE, CHARACTER_COUNT = 0xA64, 36, 83
PARTY = 0x1637
PARTY_SIZE = 6
GUESTS = 2  # two more slots, for people who come along and don't fight
CHARACTER_FLAGS = 0x2C6  # two bytes for each ID
GUEST_BIT = 0x80  # of the second byte: doesn't fight
MONEY = 0x16CA
BAG, BAG_SIZE = 0x1680, 30  # an ID and a category for each item
TIMERS = 0x1F42  # four bytes each, with the seconds in the last two
CASTLE_LEVEL = 0x1ACA
ITEMS = 0x1AD0
AREA_LETTER, AREA_NUMBER, SCREEN, POSITION, AREA_HALF = 0x1C10, 0x1C12, 0x1C16, 0x1C18, 0x1C1C
MAP_LETTER, MAP_HALF = 12, 2  # what the first and the last hold on a world map
RECRUITED = 0x1FE2
FLAGS_START, FLAGS_END = 0x20A9, 0x21D0
# Bytes of the flags that aren't flags of the story: the save keeps its own.
KEPT = (range(0x2193, 0x219B), range(0x21A7, 0x21B1), range(0x21CC, 0x21D0))
HERO = 1
FILLERS = (0x1C, 0x16)
PARTY_BITS = 0x06  # recruited, and in the party

# Conditions of a trigger.
X_RANGE, Y_RANGE, TALK, SIGNAL_ON, SIGNAL_OFF, FACING = 0x01, 0x02, 0x05, 0x06, 0x07, 0x09
IN_PARTY, PERSON_IS, PERSON_IS_NOT = 0x10, 0x17, 0x18
TEMP_ON, TEMP_OFF, LEVEL, ITEM_ON, ITEM_OFF = 0x1D, 0x1E, 0x21, 0x22, 0x23
BYTE_ON, BYTE_OFF = 0x13, 0x14
X_FROM, Y_FROM, X_TO, Y_TO = 0x0A, 0x0B, 0x0C, 0x0D
X_WIDE, Y_WIDE = 0x1F, 0x20  # X_RANGE and Y_RANGE with two bytes for each tile, the high one first
HAS_MONEY = 0x12
HAS_ITEM = 0x1A  # 0 for at least or 1 for at most, the category, the ID, the count, and where to look
TIMER_AT = 0x25  # 0 for at least or 1 for at most, the timer, hours, minutes, and seconds
PERSON_STATES = {0: 0x01, 1: 0x02, 2: 0x04, 3: 0x08, 4: 0x10, 5: 0x20, 7: 0x80}
# Each condition that tests bits of the save: the offset of its first byte, and the value.
BIT_TESTS = {
    **{op: (start, action == "if set") for op, (start, action) in CONDITIONS.items()},
    PERSON_IS: (RECRUITED, True),
    PERSON_IS_NOT: (RECRUITED, False),
    ITEM_ON: (ITEMS, True),
    ITEM_OFF: (ITEMS, False),
    BYTE_ON: (0x21A8, True),
    BYTE_OFF: (0x21A8, False),
}
IN_PARTY_BIT = PERSON_STATES[2]
CASTS = (OP_CAST, OP_CAST_WITH, 0x3F)
OP_QUESTION = 0x28  # its third byte is the number of answers
OP_WAIT_SIGNAL = 0x36  # waits for the events that a signal started, which clear it when they end
OP_SIGNAL = 0x24  # sets temporary flags, and with them starts other events
CLEAR_ALL = LABEL_END  # clearing with this mask writes 0 to the byte
WALKS = (0x04, 0x37)
# Commands that wait for a person, by the first byte after them.
ACTING = (*WALKS, 0x05, 0x30, 0x59, 0x5A)
FLAG_COMMANDS = (OP_SET, OP_CLEAR, OP_SECOND_SET, OP_SECOND_CLEAR)
CHILD_EVENT = 0xFFFF  # the slot of one of the scripts that command 31 runs together

# RAM. The area's block holds the state of the screen, and the scripts that run.
SCREEN_BLOCK = 0x80025660
SCREEN_READY, SIGNALS, SCREEN_NUMBER, TILE = 0, 4, 5, 0x1A
SLOTS, SLOT_SIZE, SLOT_COUNT = 0x74, 16, 35
SLOT_STEP, SLOT_EVENT, SLOT_COMMAND = 1, 4, 8
PEOPLE_POINTER, PERSON_SIZE = 0x80025924, 0x50
PERSON_KIND, PERSON_SHOWN, PERSON_FACING, PERSON_SIZES, PERSON_X, PERSON_Y = 0, 1, 6, 0x22, 0x36, 0x3A
WALKING_KIND, NOBODY = 1, 0xFF
TEMP_POINTER, TEMP_FLAGS = 0x8010BDE0, 0x12B0
# People walk in whole steps of this size. A walk to a place never ends for someone
# who starts between two steps.
TILE_PIXELS = 8
FACINGS = {0: "DOWN", 1: "UP", 2: "LEFT", 3: "RIGHT"}
# When a trigger asks for no facing, down comes last: it's the one that most exits want.
FACING_ORDER = ("UP", "LEFT", "RIGHT", "DOWN")

# What the screen's program does now.
MODE = 0x80025948
MENU_MODES = (0x3A, 0x3E)  # the choice of the party, and a shop
BATTLE_MODES = (0x2A, 0x2B)
BATTLE_SECONDS = 60
WEAKEN_SECONDS = 20
# In a battle, a record for each fighter: the party's first, then the enemies'.
FIGHTER_SIZE, FIGHTER_MAX_HP, FIGHTER_HP, MOST_ENEMIES = 124, 0x10, 0x12, 6
FIGHTERS_AREA = range(0x100000, 0x200000 - FIGHTER_SIZE * (PARTY_SIZE + MOST_ENEMIES), 4)

LOADED_STATE = 2
ANSWER_TRIES = 6
STUCK_POLLS = 30  # polls of 20 frames without a new command
SHOW_POLLS = 4  # polls without a new command after which a missing person is shown
MOST_SKIPPED = 40
MENU_POLLS = 8  # polls without a new command after which a menu may be open
TEXT_BUTTONS = ("CROSS",) * 6 + ("DOWN",)
# The window in which someone joins ends with a question whose cursor starts on No, above it Yes.
MENU_BUTTONS = ("CROSS", "UP") * 4 + ("CIRCLE", "CROSS", "UP", "CROSS", "TRIANGLE")
TEXT_FRAMES, MENU_FRAMES = 20, 70  # a menu needs time to open before the next press
BUTTONS = ("UP", "DOWN", "LEFT", "RIGHT", "CROSS", "CIRCLE", "SQUARE", "TRIANGLE", "START", "SELECT")
SCENE_SECONDS = 80
STATE_NAMES = ("all", "none", "story")

Flag = tuple[int, int]


def area_of(name: str) -> str:
    """The area file of an event such as VB05:0:3, or the world map of one such as WB:0:3."""
    return name.split(":")[0]


def place_of(area: str) -> tuple[int, int]:
    """The bytes at 0x1C10 and 0x1C12 for an area or a world map."""
    if area[0] == "W":
        return MAP_LETTER, ord(area[1]) - ord("A")
    return ord(area[1]) - ord("A"), int(area[2:]) - 1


def split_bits(offset: int, mask: int) -> list[Flag]:
    return [(offset, 1 << bit) for bit in range(8) if mask >> bit & 1]


def normalize(event: Event) -> Event:
    """The event with the conditions that test bits all as an offset and a mask."""
    conditions = []
    for op, args in event.conditions:
        if op in (PERSON_IS, PERSON_IS_NOT):
            conditions.append((op, bytes((args[0], PERSON_STATES[args[1]]))))
            if op == PERSON_IS and args[1] == 1:
                # Recruited, and not in the party.
                conditions.append((IN_PARTY, bytes((0, args[0]))))
        elif op in (BYTE_ON, BYTE_OFF):
            conditions.append((op, bytes((0, args[0]))))
        else:
            conditions.append((op, args))
    return replace(event, conditions=tuple(conditions))


def flags_set_by(step: Step) -> list[Flag]:
    if step.op not in (OP_SET, OP_SECOND_SET) or step.args[1] in (0, CLEAR_ALL):
        return []
    return list(split_bits(COMMANDS[step.op][0] + step.args[0], step.args[1]))


def expected_flags(event: Event) -> set[Flag]:
    """The flags, bit by bit, that the script sets, also those it clears again."""
    return {flag for step in event.steps for flag in flags_set_by(step)}


def needed_flags(event: Event) -> dict[Flag, bool]:
    """The bits of the save that the trigger tests, and the value it wants."""
    return {
        flag: BIT_TESTS[op][1]
        for op, args in event.conditions
        if op in BIT_TESTS
        for flag in split_bits(BIT_TESTS[op][0] + args[0], args[1])
    }


@dataclass
class Game:
    """The events of the disc, and what the script needs to know about their places."""

    events: dict[str, Event]
    halves: dict[str, int] = field(default_factory=dict)
    objects: dict[tuple[str, int], list[tuple[int, int]]] = field(default_factory=dict)
    implied: dict[Flag, frozenset[Flag]] = field(default_factory=dict)
    by_screen: dict[tuple[str, int], list[str]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        setters: dict[Flag, list[set[Flag]]] = {}
        for name, event in self.events.items():
            self.by_screen.setdefault((area_of(name), event.screen), []).append(name)
            sets = expected_flags(event)
            before = {flag for flag, on in needed_flags(event).items() if on}
            for flag in sets:
                setters.setdefault(flag, []).append((before | sets) - {flag})
        self.implied = {flag: frozenset(set.intersection(*ways)) for flag, ways in setters.items()}

    def story_before(self, flags: Iterable[Flag]) -> set[Flag]:
        """The flags that must have gone on before all of these were."""
        found: set[Flag] = set()
        left = list(flags)
        while left:
            flag = left.pop()
            if flag not in found:
                found.add(flag)
                left.extend(self.implied.get(flag, ()))
        return found


def area_objects(area: Area, screen: int) -> list[tuple[int, int]]:
    """The positions, in pixels, of the people and objects of a screen."""
    record = area.screens + SCREEN_SIZE * screen
    count, table = area._word(record + 8) & 0xFFFF, area._word(record + 16)
    places = [area._word(table + 20 * number + 12) for number in range(count)]
    return [((place & 0xFFFF) * 8, (place >> 16) * 8) for place in places]


def read_game(disc: Path) -> Game:
    events, halves, objects = {}, {}, {}
    for area in read_areas(disc):
        halves[area.name] = MAP_HALF if place_of(area.name)[0] == MAP_LETTER else int(area.base == BASES[1])
        for screen in range(area.screen_count):
            objects[area.name, screen] = area_objects(area, screen)
        for event in area.events():
            if not event.error:
                events[f"{area.name}:{event.screen}:{event.index}"] = normalize(event)
    return Game(events, halves, objects)


def level_holds(args: bytes, level: int) -> bool:
    kind, value = args
    return {0: level == value, 1: level >= value, 2: level <= value}.get(kind, True)


def ranges_meet(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return a[0] <= b[1] and b[0] <= a[1]


def tile_ranges(event: Event) -> tuple[tuple[int, int] | None, tuple[int, int] | None]:
    """The tiles, from the lowest to the highest, that the trigger wants the hero's x and y in."""
    found: list[tuple[int, int] | None] = [None, None]
    for op, args in event.conditions:
        if op in (X_RANGE, Y_RANGE):
            found[op == Y_RANGE] = args[0], args[1]
        elif op in (X_WIDE, Y_WIDE):
            found[op == Y_WIDE] = struct.unpack(">HH", args)
    return found[0], found[1]


def could_replace(event: Event, other: Event) -> bool:
    """Whether the other event starts by the same action, or by itself."""
    mine, its = dict(event.conditions), dict(other.conditions)
    if TALK in its:
        return mine.get(TALK) == its[TALK]
    my_x, my_y = tile_ranges(event)
    its_x, its_y = tile_ranges(other)
    if its_x and its_y:
        if TALK in mine or not my_x or not my_y:
            return False
        return ranges_meet(its_x, my_x) and ranges_meet(its_y, my_y)
    return not (its_x or its_y or {SIGNAL_ON, SIGNAL_OFF} & set(its))


def switch_off_rivals(save: bytearray, event: Event, others: Iterable[Event]) -> None:
    """Change flags that the event doesn't test so that no other event runs in its place."""
    rivals = [other for other in others if other.steps and could_replace(event, other)]
    fixed = set(needed_flags(event)) | expected_flags(event)
    choose = random.Random(1)
    for _ in range(300):
        active = False
        for rival in rivals:
            needs = needed_flags(rival)
            if any(bool(save[offset] & mask) != on for (offset, mask), on in needs.items()):
                continue
            if any(op == LEVEL and not level_holds(args, save[CASTLE_LEVEL])
                   for op, args in rival.conditions):
                continue
            free = [flag for flag in needs
                    if flag not in fixed and flag[0] >= FLAGS_START and not is_kept(flag[0])]
            if free:
                active = True
                offset, mask = choose.choice(sorted(free))
                save[offset] ^= mask
        if not active:
            return


def is_kept(offset: int) -> bool:
    return any(offset in kept for kept in KEPT)


def agrees(event: Event, other: Event) -> bool:
    """Whether the triggers of two events can ask for the same flags."""
    mine = needed_flags(event)
    return all(mine.get(flag, on) == on for flag, on in needed_flags(other).items())


def helpers(event: Event, others: Iterable[Event]) -> list[Event]:
    """The events that the script starts by the signals that it sets, and those that they start."""
    left = [other for other in others if any(op == SIGNAL_ON for op, _ in other.conditions)
            and agrees(event, other)]
    found: list[Event] = []
    starting = [event]
    while starting:
        signals = 0
        for step in starting.pop().steps:
            if step.op == OP_SIGNAL:
                signals |= step.args[0]
        started = [other for other in left
                   if any(op == SIGNAL_ON and args[0] & signals for op, args in other.conditions)]
        left = [other for other in left if other not in started]
        found += started
        starting += started
    return found


def cast(event: Event, others: Iterable[Event] = ()) -> tuple[list[int], set[int]]:
    """The characters who must be in the party, and those who must not.

    The others are events that run in the same scene.
    """
    barred = set()
    wanted = []
    for op, args in event.conditions:
        if op == IN_PARTY:
            wanted.append(args[1]) if args[0] else barred.add(args[1])
        elif op == PERSON_IS and args[1] == IN_PARTY_BIT:
            wanted.append(args[0])
        elif op == PERSON_IS_NOT and args[1] == IN_PARTY_BIT:
            barred.add(args[0])
    for step in (step for scene in (event, *others) for step in scene.steps):
        # The game stops when it loads the actors and one isn't in the party.
        if step.op in CASTS:
            wanted += step.args[1:]
    return [who for who in dict.fromkeys(wanted) if HERO < who < 0x80 and who not in barred], barred


def party_slots(save: bytes, people: Iterable[int]) -> bytes:
    """The party's slots: the hero and five others, then the two for guests."""
    fighters, guests = [HERO], []
    for who in people:
        guest = save[CHARACTER_FLAGS + 2 * who + 1] & GUEST_BIT
        (guests if guest and len(guests) < GUESTS else fighters).append(who)
    guests = [*guests, *fighters[PARTY_SIZE:]][:GUESTS]
    return bytes(fighters[:PARTY_SIZE]).ljust(PARTY_SIZE, b"\0") + bytes(guests).ljust(GUESTS, b"\0")


def fill_bag(save: bytearray, event: Event) -> None:
    """Put the items that the trigger asks for in the bag, and nothing else."""
    wanted = [args for op, args in event.conditions if op == HAS_ITEM]
    if wanted:
        items = b"".join(bytes([args[2], args[1]]) * args[3] for args in wanted if args[0] == 0)
        save[BAG:BAG + 2 * BAG_SIZE] = items[:2 * BAG_SIZE].ljust(2 * BAG_SIZE, b"\0")


def set_timers(save: bytearray, event: Event) -> None:
    """Set each timer that the trigger tests between its limits, half a minute off if it can."""
    limits: dict[int, list[int]] = {}
    for op, args in event.conditions:
        if op == TIMER_AT:
            at_most, timer, hours, minutes, seconds = args
            limit = limits.setdefault(timer, [0, 0xFFFF])
            limit[1 if at_most else 0] = min(3600 * hours + 60 * minutes + seconds, 0xFFFF)
    for timer, (low, high) in limits.items():
        value = max(high - 30, 0) if low == 0 else min(low + 30, (low + high) // 2)
        struct.pack_into("<H", save, TIMERS + 4 * timer + 2, value)


@dataclass(frozen=True)
class Plan:
    name: str
    event: Event
    save: bytes
    x: int | None
    y: int | None
    talk: int | None
    others: tuple[Event, ...] = ()  # the other events of the screen


@dataclass(frozen=True)
class Extras:
    """What a scene needs besides what its trigger says."""

    party: tuple[int, ...] = ()
    save: tuple[tuple[int, bytes], ...] = ()
    ram: tuple[tuple[int, bytes], ...] = ()
    answer: int | None = None
    menus: tuple[tuple[str, ...], ...] = ()
    until: tuple[Flag, ...] = ()

    def change(self, plan: Plan) -> Plan:
        save = bytearray(plan.save)
        if self.party:
            save[PARTY:PARTY + PARTY_SIZE + GUESTS] = party_slots(save, self.party[1:])
            for who in self.party:
                save[RECRUITED + who] |= PARTY_BITS
        for offset, content in self.save:
            save[offset:offset + len(content)] = content
        for offset, mask in self.until:
            save[offset] &= ~mask & 0xFF
        return replace(plan, save=bytes(save))


def prepare_base(save: bytes) -> bytearray:
    """The first save, with a party that wins its battles."""
    base = bytearray(save)
    if base[PARTY] != HERO:
        raise ValueError("the base save's party must start with the hero")
    for number in range(CHARACTER_COUNT):
        start = CHARACTERS + CHARACTER_SIZE * number
        base[start] = 60
        struct.pack_into("<HHH", base, start + 4, 999, 999, 999)
        base[start + 12:start + 19] = b"\xf0" * 7
        base[start + 0x13] = 16  # the weapon's level
    return base


def walk_target(event: Event) -> tuple[int, int] | None:
    """The tile to which the script first makes the hero walk."""
    return next(((step.args[1], step.args[2]) for step in event.steps
                 if step.op in WALKS and step.args[0] == 0), None)


def nearest(low: int, high: int, target: int | None) -> int:
    """The position in pixels to stand at: the middle of the range, or nearer the target."""
    tile = (low + high) // 2 if target is None else min(max(target, low), high)
    return tile * TILE_PIXELS


def make_plan(game: Game, base: bytes, name: str, state: str) -> Plan:
    """The save that starts an event, with the other flags as `state` says."""
    event = game.events[name]
    area = area_of(name)
    save = bytearray(base)
    save[AREA_LETTER], save[AREA_NUMBER] = place_of(area)
    save[SCREEN], save[AREA_HALF] = event.screen, game.halves[area]
    for offset in range(FLAGS_START, FLAGS_END):
        if not is_kept(offset):
            save[offset] = 0xFF if state == "all" else 0
    needs = needed_flags(event)
    if state == "story":
        for offset, mask in game.story_before(flag for flag, on in needs.items() if on):
            save[offset] |= mask
    for offset, mask in expected_flags(event):
        save[offset] &= ~mask & 0xFF
    for (offset, mask), on in needs.items():
        save[offset] = save[offset] | mask if on else save[offset] & ~mask & 0xFF
    x = y = talk = None
    target = walk_target(event) or (None, None)
    x_tiles, y_tiles = tile_ranges(event)
    if x_tiles:
        x = nearest(*x_tiles, target[0])
    if y_tiles:
        y = nearest(*y_tiles, target[1])
    for op, args in event.conditions:
        if op == TALK:
            talk = args[0]
        elif op in (X_FROM, X_TO) and x is None:
            x = args[0] * TILE_PIXELS
        elif op in (Y_FROM, Y_TO) and y is None:
            y = args[0] * TILE_PIXELS
        elif op == LEVEL:
            save[CASTLE_LEVEL] = args[1]
        elif op == HAS_MONEY:
            struct.pack_into("<I", save, MONEY, args[1] * 100 if args[0] else 0)
    fill_bag(save, event)
    set_timers(save, event)
    others = [game.events[other] for other in game.by_screen[area, event.screen] if other != name]
    switch_off_rivals(save, event, others)
    acting, barred = cast(event, helpers(event, others))
    if acting or barred:
        fillers = [who for who in FILLERS if who not in barred]
        party = party_slots(save, acting or fillers)
        save[PARTY:PARTY + len(party)] = party
        for who in party:
            if who:
                save[RECRUITED + who] |= PARTY_BITS & ~sum(
                    mask for (offset, mask), on in needs.items() if offset == RECRUITED + who and not on)
    if talk is not None and x is None and y is None:
        places = game.objects[area, event.screen]
        place = places[talk - 8] if 0 <= talk - 8 < len(places) else (0, 0)
        if place != (0, 0):
            struct.pack_into("<HH", save, POSITION, place[0] + 16, place[1] + 24)
    if x is None and y is None and talk is None and target != (None, None):
        # The trigger holds anywhere, so start where no wall is in the way of the walk.
        struct.pack_into("<HH", save, POSITION, *(value * TILE_PIXELS for value in target))
    if x is not None:
        struct.pack_into("<H", save, POSITION, x)
    if y is not None:
        struct.pack_into("<H", save, POSITION + 2, y)
    return Plan(name, event, bytes(save), x, y, talk, tuple(others))


def steer(event: Event, target: int) -> dict[int, int] | None:
    """The label to take at each branch, so that the script reaches the target's address.

    A branch goes to a label by the answer to a question, or by the result of a
    routine of the area, which can look at things that the save doesn't have.
    """
    transfers = [step for step in event.steps if step.op in (OP_ANSWER, OP_JUMP)]
    waiting: list[tuple[int, dict[int, int]]] = [(target, {})]
    seen: set[int] = set()
    while waiting:
        address, choices = waiting.pop(0)
        start = max((branch for branch in event.branches if branch <= address), default=address)
        before = max((step.address for step in transfers if start <= step.address < address), default=None)
        if before is None and start == min(event.branches, default=start):
            return choices
        for at, label in event.labels:
            if not (start if before is None else before) < at <= address or label in seen:
                continue
            seen.add(label)
            for step in transfers:
                if step.op == OP_JUMP and step.args[0] == label:
                    waiting.append((step.address, choices))
                elif step.op == OP_ANSWER and label in step.args[1:] and step.address not in choices:
                    waiting.append((step.address, {**choices, step.address: label}))
    return None


def routes(event: Event, flags: Iterable[Flag]) -> list[dict[int, int]]:
    """Ways to steer the script to the commands that set the flags, each once."""
    found: list[dict[int, int]] = []
    for flag in sorted(flags):
        for step in event.steps:
            if flag in flags_set_by(step):
                route = steer(event, step.address)
                if route and route not in found:
                    found.append(route)
    return found


def enemies(ram: bytes, party: bytes) -> list[int]:
    """The offsets in RAM of the enemies' records in a battle."""
    fighters = [who for who in party if who]
    for start in FIGHTERS_AREA:
        if all(ram[start + FIGHTER_SIZE * n] == who for n, who in enumerate(fighters)):
            found = []
            for n in range(len(fighters), len(fighters) + MOST_ENEMIES):
                record = start + FIGHTER_SIZE * n
                most, now = struct.unpack_from("<HH", ram, record + FIGHTER_MAX_HP)
                if not 0 <= now <= most or not most:
                    break
                found.append(record)
            if found:
                return found
    return []


def flags_on(old: bytes, new: bytes, start: int = FLAGS_START) -> set[Flag]:
    """The bits that are on in the new bytes and weren't in the old ones."""
    return {flag for offset, (a, b) in enumerate(zip(old, new, strict=True), start)
            for flag in split_bits(offset, b & ~a)}


def show_flags(flags: Iterable[Flag]) -> str:
    return " ".join(f"{offset:x}:{mask:02x}" for offset, mask in sorted(flags)) or "-"


@dataclass(frozen=True)
class Slot:
    """One of the scripts that run on the screen."""

    number: int
    event: int
    command: int


def read_slots(block: bytes) -> list[Slot]:
    """The scripts that run, from the bytes at SCREEN_BLOCK."""
    found = []
    for number in range(SLOT_COUNT):
        start = SLOTS + SLOT_SIZE * number
        if block[start] == 1:
            event = struct.unpack_from("<H", block, start + SLOT_EVENT)[0]
            command = struct.unpack_from("<I", block, start + SLOT_COMMAND)[0]
            found.append(Slot(number, event, command))
    return found


def failing(event: Event, ram: bytes) -> list[str]:
    """The conditions of the trigger that don't hold in this RAM."""
    def pointer(address: int) -> int:
        return struct.unpack_from("<I", ram, address & 0x1FFFFF)[0] & 0x1FFFFF

    base = BLOCK.address & 0x1FFFFF
    screen = SCREEN_BLOCK & 0x1FFFFF
    people, temps = pointer(PEOPLE_POINTER), pointer(TEMP_POINTER) + TEMP_FLAGS
    x, y = struct.unpack_from("<hh", ram, screen + TILE)
    party = ram[base + PARTY:base + PARTY + PARTY_SIZE + GUESTS]
    bad = []
    for op, args in event.conditions:
        if op in BIT_TESTS:
            start, on = BIT_TESTS[op]
            value = ram[base + start + args[0]] & args[1]
            holds = value == args[1] if on else value == 0
        elif op == X_RANGE:
            holds = args[0] <= x <= args[1]
        elif op == Y_RANGE:
            holds = args[0] <= y <= args[1]
        elif op in (X_WIDE, Y_WIDE):
            low, high = struct.unpack(">HH", args)
            holds = low <= (x if op == X_WIDE else y) <= high
        elif op == TALK:
            holds = ram[people + PERSON_SIZE * args[0] + PERSON_SHOWN] == 1
        elif op in (SIGNAL_ON, SIGNAL_OFF):
            holds = bool(ram[screen + SIGNALS] & args[0]) == (op == SIGNAL_ON)
        elif op == FACING:
            holds = ram[people + PERSON_FACING] & 3 == args[0] & 3
        elif op == IN_PARTY:
            holds = (args[1] in party) == bool(args[0])
        elif op in (X_FROM, X_TO):
            holds = x >= args[0] if op == X_FROM else x <= args[0]
        elif op in (Y_FROM, Y_TO):
            holds = y >= args[0] if op == Y_FROM else y <= args[0]
        elif op in (TEMP_ON, TEMP_OFF):
            holds = bool(ram[temps + args[0]] & args[1]) == (op == TEMP_ON)
        elif op == LEVEL:
            holds = level_holds(args, ram[base + CASTLE_LEVEL])
        else:
            holds = None
        if not holds:
            bad.append(f"{op:02x}[{args.hex()}]{'?' if holds is None else ''}")
    return bad


HELP = ("alone", "shown", "steered", "stepped", "by-hand")  # what it took, from the least help to the most


@dataclass
class Result:
    name: str
    state: str
    wanted: set[Flag]
    # The flags that went on, with the help that the scene had had by then.
    got: dict[Flag, str] = field(default_factory=dict)
    besides: set[Flag] = field(default_factory=set)
    ran: list[str] = field(default_factory=list)
    started_by_hand: bool = False
    steered: bool = False
    showed: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    failing: list[str] = field(default_factory=list)
    stuck: str = ""

    def help(self) -> str:
        if self.started_by_hand:
            return "by-hand"
        return ("stepped" if self.skipped else "steered" if self.steered
                else "shown" if self.showed else "alone")

    def left(self) -> set[Flag]:
        return self.wanted - set(self.got)

    def word(self) -> str:
        if self.left():
            return "PART" if self.got else "MISS"
        worst = max((HELP.index(help) for help in self.got.values()), default=HELP.index(self.help()))
        return ("OK", "SHOW", "STEER", "SKIP", "HAND")[worst]

    def line(self) -> str:
        parts = [f"{self.word()} {self.name} {self.state}"]
        parts += [f"{help} {show_flags(flags)}" for help in HELP
                  if (flags := [flag for flag, how in self.got.items() if how == help])]
        parts += [f"left {show_flags(self.left())}", f"besides {show_flags(self.besides)}",
                  f"ran {' '.join(self.ran) or '-'}"]
        for title, values in (("showed", self.showed), ("skipped", self.skipped), ("failing", self.failing)):
            if values:
                parts.append(f"{title} {' '.join(values)}")
        if self.stuck:
            parts.append(f"stuck {self.stuck}")
        return " | ".join(parts)


class Runner:
    """Plays one plan on one copy of the emulator."""

    def __init__(self, copy: Copy, plan: Plan, state: str, shots: Path | None = None,
                 answers: int = 0, route: Mapping[int, int] | None = None,
                 extras: Extras = Extras()) -> None:
        self.extras = extras
        self.menu: tuple[int, ...] | None = None  # where the scripts stood when it opened
        self.menu_number, self.menu_presses = -1, 0
        self.client, self.driver, self.copy = copy.client, copy.driver, copy
        self.plan, self.event = plan, plan.event
        self.result = Result(plan.name, state, expected_flags(plan.event) | set(extras.until))
        self.started = time.monotonic()
        self.positions: list[tuple[int, ...]] = []
        self.battle_until = 0.0
        self.weakened = False
        self.answers = answers
        self.route = route or {}
        self.result.steered = bool(route)
        self.choose = random.Random(answers)
        self.at_question: int | None = None
        self.answer = 0
        self.shots = shots

    def begin(self) -> None:
        """Put the save in RAM over the one that was just loaded, and wait for its screen."""
        self._load()
        for step in self.event.steps:
            if step.address in self.route:
                # Every answer now goes to the same label.
                count = len(step.args) - 1
                self.client.write_ram(step.address + 2, bytes([self.route[step.address]]) * count)

    def _load(self) -> None:
        self.client.bring_state(LOADED_STATE)
        for address, content in self.extras.ram:
            self.client.write_ram(address, content)
        self.client.write_ram(BLOCK.address + BLOCK.start, self.plan.save[BLOCK.start:BLOCK.end])
        self.client.gather(BLOCK.address + FLAGS_START, FLAGS_END - FLAGS_START)
        self.driver.wait(240)
        tile = tuple(value // 8 for value in struct.unpack_from("<HH", self.plan.save, POSITION))
        still = 0
        for _ in range(16):
            block = self.client.read(SCREEN_BLOCK, 0x20)
            there = (block[SCREEN_READY] == 2 and block[SCREEN_NUMBER] == self.event.screen
                     and struct.unpack_from("<hh", block, TILE) == tile)
            still = still + 1 if there else 0
            if still == 2:
                return
            self.driver.wait(20)

    def _late(self) -> bool:
        return time.monotonic() - self.started > SCENE_SECONDS

    def _ran(self) -> bool:
        return str(self.event.index) in self.result.ran

    def _look(self) -> bytes:
        """Read the flags and the scripts that run."""
        before = self.plan.save[FLAGS_START:FLAGS_END]
        on = flags_on(before, self.client.gathered())
        for flag in on & self.result.wanted:
            self.result.got.setdefault(flag, self.result.help())
        self.result.besides = {flag for flag in on - self.result.wanted if not is_kept(flag[0])}
        block = self.client.read(SCREEN_BLOCK, SLOTS + SLOT_SIZE * SLOT_COUNT)
        ran = self.result.ran
        if block[SCREEN_NUMBER] != self.event.screen:
            mark = f"screen{block[SCREEN_NUMBER]}"
            if ran[-1:] != [mark]:
                ran.append(mark)
        elif block[SCREEN_READY] == 2:
            for slot in read_slots(block):
                if slot.event != CHILD_EVENT and str(slot.event) not in ran:
                    ran.append(str(slot.event))
        return block

    def done(self) -> bool:
        return not self.result.left() and self._ran()

    def _waiting(self, block: bytes) -> list[Slot]:
        """The slots that hold the event back: those of the scripts that it runs together, or its own."""
        slots = read_slots(block)
        own = next((slot for slot in slots if slot.event == self.event.index), None)
        if own is None or block[SCREEN_NUMBER] != self.event.screen:
            return []
        steps = self.event.steps
        together = [slot for slot in slots if slot.event == CHILD_EVENT
                    and steps[0].address <= slot.command <= steps[-1].address]
        return together or [own]

    def _show_actors(self, waiting: Iterable[Slot], block: bytes) -> None:
        """Show whoever a command waits for, when an earlier event of the visit would have."""
        at = {step.address: step for step in self.event.steps}
        for slot in waiting:
            step = at.get(slot.command)
            if step is not None and step.op == OP_WAIT_SIGNAL:
                # The one who is missing holds back an event that this one started.
                running = {each.event for each in read_slots(block)}
                for other in self.plan.others:
                    if other.index in running:
                        for each in other.steps:
                            self._show_actor(each)
            elif step is not None:
                self._show_actor(step)

    def _show_actor(self, step: Step) -> None:
        if step.op not in ACTING:
            return
        address = self._people() + PERSON_SIZE * step.args[0]
        person = self.client.read(address, PERSON_SIZE)
        if person[PERSON_KIND] != NOBODY and not person[PERSON_SHOWN]:
            self.client.write_ram(address + PERSON_SHOWN, b"\1")
            self.result.showed.append(f"{step.args[0]:x}")

    def _step_past(self, slot: Slot) -> bool:
        """Move a slot past its command, if the script can go on without it."""
        steps = self.event.steps
        number = next((n for n, step in enumerate(steps) if step.address >= slot.command), None)
        if number is None:
            self.result.stuck = f"at {slot.command:x}, after the last command"
            return False
        # A command that is done but waits, such as a change of the scene, leaves the
        # position after itself.
        begun = steps[number].address == slot.command
        at = number if begun else max(number - 1, 0)
        self.result.stuck = f"at {at}/{len(steps)} " + " ".join(
            f"{step.op:02x}[{step.args.hex()}]" for step in steps[max(at - 2, 0):at + 2])
        step = steps[at]
        if begun and (step.op in FLAG_COMMANDS or at + 1 >= len(steps)):
            return False
        after = step.address + 1 + len(step.args) if begun else steps[number].address
        self.result.skipped.append(f"{at}:{step.op:02x}")
        start = SCREEN_BLOCK + SLOTS + SLOT_SIZE * slot.number
        self.client.write_ram(start + SLOT_COMMAND, struct.pack("<I", after))
        # The next command would go on from this one's step, and stop the game.
        self.client.write_ram(start + SLOT_STEP, b"\0")
        return True

    def _stuck(self, block: bytes) -> bool:
        """Whether the event's script stands still. Step it past the command when that can help."""
        waiting = self._waiting(block)
        if not waiting:
            return False
        self.positions.append(tuple(slot.command for slot in waiting))
        still = self._still()
        if still == SHOW_POLLS:
            self._show_actors(waiting, block)
        if still < STUCK_POLLS:
            return False
        if self.shots:
            name = f"{self.plan.name.replace(':', '-')}-{self.result.state}-{len(self.result.skipped)}.png"
            (self.shots / name).write_bytes(self.client.screenshot())
        self.positions.clear()
        if len(self.result.skipped) >= MOST_SKIPPED or self._late():
            return True
        return not all([self._step_past(slot) for slot in waiting])

    def _weaken(self) -> None:
        """Leave the enemies of a long battle with 1 HP."""
        self.weakened = True
        ram = self.client.read_ram()
        party = (BLOCK.address & 0x1FFFFF) + PARTY
        for record in enemies(ram, ram[party:party + PARTY_SIZE]):
            if ram[record + FIGHTER_HP:record + FIGHTER_HP + 2] != b"\0\0":
                self.client.write_ram(0x80000000 + record + FIGHTER_HP, b"\1\0")

    def _answer(self) -> bool:
        """Answer a question: with the first answer, the last one, or, in later tries, any."""
        at = self.positions[-1][0] if self.positions else None
        step = next((step for step in self.event.steps if step.address == at and step.op == OP_QUESTION), None)
        if step is None:
            self.at_question = None
            return False
        if self.at_question != at:
            self.at_question = at
            count = step.args[2]
            self.answer = (self.extras.answer if self.extras.answer is not None else 0 if self.answers == 0 else count - 1 if self.answers == 1
                           else self.choose.randrange(count))
        # A press before the question is complete completes it, and the next poll answers.
        for _ in range(self.answer):
            self.client.press("DOWN", 4)
            self.driver.wait(12)
        self.client.press("CROSS", 4)
        self.driver.wait(TEXT_FRAMES)
        return True

    def _press_in_menu(self) -> bool:
        """Press the next button of a menu that the script opened, if any were given for it."""
        if not self.extras.menus or self.client.read(MODE, 1)[0] not in MENU_MODES:
            return False
        block = self.client.read(SCREEN_BLOCK, SLOTS + SLOT_SIZE * SLOT_COUNT)
        at = tuple(slot.command for slot in read_slots(block))
        if at != self.menu:
            self.menu, self.menu_presses = at, 0
            self.menu_number += 1
        buttons = self.extras.menus[min(self.menu_number, len(self.extras.menus) - 1)]
        self.client.press(buttons[self.menu_presses % len(buttons)], 4)
        self.menu_presses += 1
        self.driver.wait(TEXT_FRAMES)
        self.positions.clear()
        return True

    def _still(self) -> int:
        """For how many polls the script has stood at the same commands."""
        count = 0
        for position in reversed(self.positions):
            if position != self.positions[-1]:
                break
            count += 1
        return count

    def mash(self, presses: int) -> bool:
        """Press X until the flags are on, nothing runs any more, or the script stands still."""
        idle = 0
        count = 0
        while not self._late():
            # A script that waits may show a menu that X alone doesn't leave.
            if self.client.read(MODE, 1)[0] in BATTLE_MODES:
                # X alone picks an attack for everyone. A battle isn't a script that stands still.
                self.client.press("CROSS", 4)
                self.driver.wait(TEXT_FRAMES)
                self.positions.clear()
                self.started = time.monotonic()
                now = time.monotonic()
                self.battle_until = self.battle_until or now + BATTLE_SECONDS
                if not self.weakened and now > self.battle_until - BATTLE_SECONDS + WEAKEN_SECONDS:
                    self._weaken()
                if now > self.battle_until:
                    self.result.stuck = "in a battle"
                    return False
                continue
            pressed = self._still() - MENU_POLLS
            if self._press_in_menu() or self._answer():
                pass
            elif pressed > 0:
                self.client.press(MENU_BUTTONS[(pressed - 1) % len(MENU_BUTTONS)], 4)
                self.driver.wait(MENU_FRAMES)
            else:
                # DOWN moves the cursor of a choice, but it walks the hero off a trigger.
                button = TEXT_BUTTONS[count % len(TEXT_BUTTONS)] if self.result.ran else "CROSS"
                self.client.press(button, 4)
                self.driver.wait(TEXT_FRAMES)
            count += 1
            seen = len(self.result.ran)
            block = self._look()
            if self.done():
                return True
            if self._stuck(block):
                return False
            # An event can hand its scene on to another one.
            runs = (any(slot.event == self.event.index for slot in read_slots(block))
                    or len(self.result.ran) > seen)
            busy = block[SCREEN_READY] != 2
            idle = 0 if runs or busy else idle + 1
            # A program that the scene opened can still set a flag.
            if self._ran() and idle > 8 and not self.extras.until:
                return False
            if not self._ran() and count >= presses:
                return False
        return False

    def _write_temps(self) -> None:
        """Set the signals and the temporary flags that the trigger tests."""
        for op, args in self.event.conditions:
            if op in (SIGNAL_ON, SIGNAL_OFF):
                address, mask, on = SCREEN_BLOCK + SIGNALS, args[0], op == SIGNAL_ON
            elif op in (TEMP_ON, TEMP_OFF):
                table = struct.unpack("<I", self.client.read(TEMP_POINTER, 4))[0]
                address, mask, on = table + TEMP_FLAGS + args[0], args[1], op == TEMP_ON
            else:
                continue
            value = self.client.read(address, 1)[0]
            self.client.write_ram(address, bytes((value | mask if on else value & ~mask & 0xFF,)))

    def _people(self) -> int:
        return struct.unpack("<I", self.client.read(PEOPLE_POINTER, 4))[0]

    def stand(self, x: int, y: int, facing: str) -> None:
        x, y = (value // TILE_PIXELS * TILE_PIXELS for value in (x, y))
        code = next(code for code, name in FACINGS.items() if name == facing)
        self.client.write_ram(self._people() + PERSON_FACING, bytes((code,)))
        move_hero(self.copy, x, y)
        self.client.write_ram(SCREEN_BLOCK + TILE, struct.pack("<hh", x // TILE_PIXELS, y // TILE_PIXELS))
        self._write_temps()
        self.driver.wait(4)

    def _go_and_play(self) -> bool:
        plan = self.plan
        x, y = struct.unpack("<hh", self.client.read(HERO_POSITION, 4))
        x, y = plan.x if plan.x is not None else x, plan.y if plan.y is not None else y
        wanted = [FACINGS.get(args[0], "UP") for op, args in self.event.conditions if op == FACING]
        for facing in wanted or FACING_ORDER:
            self.stand(x, y, facing)
            if self.mash(12):
                return True
            if self._ran():
                break
        return False

    def _bring(self, number: int) -> None:
        """Show someone, in front of the hero if the screen's data gives no place."""
        address = self._people() + PERSON_SIZE * number
        person = self.client.read(address, PERSON_SIZE)
        if person[PERSON_KIND] == NOBODY or person[PERSON_SHOWN]:
            return
        place = struct.unpack_from("<h", person, PERSON_X) + struct.unpack_from("<h", person, PERSON_Y)
        if place == (0, 0):
            x, y = struct.unpack("<hh", self.client.read(HERO_POSITION, 4))
            self.client.write_ram(address + PERSON_X, struct.pack("<h", x))
            self.client.write_ram(address + PERSON_Y, struct.pack("<h", y - 2 * TILE_PIXELS))
        self.client.write_ram(address + PERSON_SHOWN, b"\1")
        self.result.showed.append(f"{number:x}")

    def _talk_and_play(self) -> bool:
        for _ in range(4):
            person = self.client.read(self._people() + PERSON_SIZE * self.plan.talk, PERSON_SIZE)
            if person[PERSON_SHOWN] != 1:
                self.mash(10)
                if not self._ran():
                    self._bring(self.plan.talk)
                continue
            x, y = struct.unpack_from("<h", person, PERSON_X)[0], struct.unpack_from("<h", person, PERSON_Y)[0]
            width, height = struct.unpack_from("<HH", person, PERSON_SIZES)
            kind = person[PERSON_KIND]
            # Talking works from a few pixels off, measured from the middle or the corner.
            if kind == WALKING_KIND:
                middle, below = x, y + 8
            elif kind >= 4:
                middle, below = x + max(width, 16) // 2, y + height + 8
            else:
                middle, below = x + 16, y + 8
            places = [(middle, below, "UP"), (middle, y - 8, "DOWN"), (x - 20, y, "RIGHT")]
            if self.plan.x is not None or self.plan.y is not None:
                # The trigger also says where to stand, such as on the other side of a counter.
                places.insert(0, (middle if self.plan.x is None else self.plan.x,
                                  below if self.plan.y is None else self.plan.y, "UP"))
            for place in places:
                self.stand(*place)
                if self.mash(8):
                    return True
                if self._ran():
                    return False
        return False

    def _start_by_hand(self) -> bool:
        block = self.client.read(SCREEN_BLOCK, SLOTS + SLOT_SIZE * SLOT_COUNT)
        if block[SCREEN_NUMBER] != self.event.screen or not self.event.steps:
            return False
        used = {slot.number for slot in read_slots(block)}
        free = next((number for number in range(SLOT_COUNT) if number not in used), None)
        if free is None:
            return False
        self.result.started_by_hand = True
        self.started = time.monotonic()
        self.positions.clear()
        self.client.write_ram(
            SCREEN_BLOCK + SLOTS + SLOT_SIZE * free,
            b"\1\0\1\xff" + struct.pack("<HHII", self.event.index, 0, self.event.steps[0].address, 0))
        return self.mash(20)

    def trigger(self) -> None:
        """Meet the trigger's conditions, and play what starts."""
        self._write_temps()
        if self.plan.talk is not None:
            self._talk_and_play()
            return
        if self.mash(20) or self._ran():
            return
        if self.plan.x is not None or self.plan.y is not None:
            self._go_and_play()

    def play(self) -> Result:
        self.begin()
        self.trigger()
        if not self._ran():
            self.result.failing = failing(self.event, self.client.read_ram())
            self._start_by_hand()
        self._look()
        if self.done():
            self.result.stuck = ""
        return self.result


def catch_load(copy: Copy, base: bytes) -> None:
    """Load the first save, and keep the state in which it's in RAM and not yet used."""
    copy.to_list()
    copy.driver.press("CROSS", 90)
    copy.client.press("CROSS", 10)
    start = (BLOCK.address & 0x1FFFFF) + BLOCK.start
    until = time.monotonic() + 20
    while time.monotonic() < until:
        ram = copy.client.read_ram()[start:start + BLOCK.end - BLOCK.start]
        if sum(a != b for a, b in zip(ram, base[BLOCK.start:BLOCK.end], strict=True)) < 6:
            copy.client.keep_state(LOADED_STATE)
            return
    raise LoadError("the first save never showed in RAM")


class EventCopy(Copy):
    """A copy that also keeps the state in which its first save has just loaded."""

    def __init__(self, number: int, card: Path, save: bytes) -> None:
        super().__init__(number, GAME, card)
        self.first_save = save

    def start(self) -> None:
        super().start()
        try:
            catch_load(self, self.first_save)
        except BaseException:
            self.stop()
            raise


def crash_note(copy: Copy) -> str:
    """Where a stopped game stands."""
    registers = copy.client.registers()
    return " ".join(f"{name} {registers[name]:08x}" 
                    for name in ("pc", "epc", "cause", "badvaddr", "r31", "r4", "r5") if name in registers)


def tries(event: Event, states: Iterable[str]) -> list[tuple[str, int]]:
    """The saves to try, each with a way to answer the questions that the script asks."""
    states = list(states)
    asks = any(step.op == OP_QUESTION for step in event.steps)
    return [(state, 0) for state in states] + ([(states[0], n) for n in range(1, ANSWER_TRIES)] if asks else [])


def run_event(copy: EventCopy, game: Game, base: bytes, name: str, states: Iterable[str],
              shots: Path | None = None, extras: Extras = Extras()) -> str:
    """Try the event until every flag went on unaided, and return a line for each useful try."""
    best: dict[Flag, int] = {}
    lines: list[str] = []
    last = ""
    event = game.events[name]
    wanted = expected_flags(event) | set(extras.until)

    def attempt(state: str, answers: int = 0, route: Mapping[int, int] | None = None) -> None:
        nonlocal last
        shown = f"{state}-{answers}" if answers else state
        runner = Runner(copy, extras.change(make_plan(game, base, name, state)), shown, shots, answers, route, extras)
        try:
            last = runner.play().line()
        except StoppedError:
            last = f"{runner.result.line()} | stopped {crash_note(copy)}"
            if not runner.result.got:
                last = last.replace("MISS", "FAIL", 1)
            copy.stop()
            copy.start()
        news = {flag: HELP.index(help) for flag, help in runner.result.got.items()
                if HELP.index(help) < best.get(flag, len(HELP))}
        if news:
            best.update(news)
            lines.append(last)

    states = list(states)
    for state, answers in tries(event, states):
        attempt(state, answers)
        if set(best) == wanted and not any(best.values()):
            break
    for route in routes(event, wanted - set(best)):
        attempt(states[0], route=route)
    return "\n".join(lines or [last])


def check_flag(copy: EventCopy, game: Game, base: bytes, name: str, flag: Flag,
              states: Iterable[str]) -> str:
    """Run an event with and without one change to a flag that its trigger tests."""
    shown = show_flags([flag])
    on = needed_flags(game.events[name])[flag]
    word = "NONE"
    for state in states:
        plan = make_plan(game, base, name, state)
        runs = []
        for change in (False, True):
            save = bytearray(plan.save)
            if change:
                save[flag[0]] ^= flag[1]
            runner = Runner(copy, Plan(plan.name, plan.event, bytes(save), plan.x, plan.y, plan.talk), state)
            runner.begin()
            runner.trigger()
            runs.append(runner._ran())
            if not change and not runs[0]:
                break
        if runs == [True, False]:
            return f"GOOD {shown} {name} {state} runs only when it's {'set' if on else 'clear'}"
        if runs == [True, True]:
            word = "BOTH"
    return f"{word} {shown} {name}"


def read_names(texts: Iterable[str], known: Mapping[str, Event]) -> list[str]:
    names: list[str] = []
    for text in texts:
        names += Path(text[1:]).read_text(encoding="utf-8").split() if text.startswith("@") else [text]
    unknown = [name for name in names if name not in known]
    if unknown:
        raise ValueError(f"no event {unknown[0]} on the disc")
    return list(dict.fromkeys(names))


def parse_flag(text: str) -> Flag:
    offset, _, mask = text.partition(":")
    try:
        flag = int(offset, 16), int(mask, 16)
    except ValueError:
        raise argparse.ArgumentTypeError("write a flag as 20A9:01") from None
    if bin(flag[1]).count("1") != 1:
        raise argparse.ArgumentTypeError("give one bit, as 20A9:01")
    return flag


def parse_states(text: str) -> tuple[str, ...]:
    names = tuple(text.split(","))
    if not names or any(name not in STATE_NAMES for name in names):
        raise argparse.ArgumentTypeError(f"choose from {', '.join(STATE_NAMES)}")
    return names


def parse_party(text: str) -> tuple[int, ...]:
    try:
        party = tuple(int(who, 16) for who in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("write the IDs in hex, as 1,1C") from None
    if party[0] != HERO or len(party) > PARTY_SIZE + GUESTS or not all(0 < who < 0x80 for who in party):
        raise argparse.ArgumentTypeError("start with the hero, 1, and give at most 8 IDs")
    return party


def parse_bytes(text: str) -> tuple[int, bytes]:
    place, _, content = text.partition(":")
    try:
        parsed = int(place, 16), bytes.fromhex(content)
    except ValueError:
        raise argparse.ArgumentTypeError("write bytes as 1C18:F0048003") from None
    if not parsed[1]:
        raise argparse.ArgumentTypeError("give the bytes after a colon")
    return parsed


def parse_menus(text: str) -> tuple[tuple[str, ...], ...]:
    menus = tuple(tuple(menu.split(",")) for menu in text.upper().split("/"))
    if any(button not in BUTTONS for menu in menus for button in menu):
        raise argparse.ArgumentTypeError(f"choose from {', '.join(BUTTONS)}")
    return menus


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run-suikoden-ii-events",
        description="Run Suikoden II's events from one save state, and log the flags they set.")
    parser.add_argument("disc", type=Path, help="the disc image's .bin file")
    parser.add_argument("events", nargs="+", metavar="EVENT", help="an event, as VF05:0:12, or @FILE")
    parser.add_argument("--base", required=True, metavar="CARD", help="a card whose first save has the hero alone")
    parser.add_argument("--log", type=Path, required=True, help="the file to add the results to")
    parser.add_argument("--copies", type=int, default=6, help="how many copies to run (default: 6)")
    parser.add_argument("--first", type=int, default=0, help="the number of the first copy (default: 0)")
    parser.add_argument("--states", type=parse_states, default=("story", "all", "none"),
                        help="the saves to try, in order (default: story,all,none)")
    parser.add_argument("--limit", type=float, help="stop after this many seconds")
    parser.add_argument("--shots", type=Path, metavar="FOLDER",
                        help="save a screenshot here each time that a script stands still")
    parser.add_argument("--test", type=parse_flag, metavar="FLAG", help="test a flag that the triggers test")
    parser.add_argument("--party", type=parse_party, default=(), metavar="IDS", help="the party, as 1,1C")
    parser.add_argument("--save", type=parse_bytes, action="append", default=[], metavar="OFFSET:BYTES",
                        help="bytes to write in the save")
    parser.add_argument("--ram", type=parse_bytes, action="append", default=[], metavar="ADDRESS:BYTES",
                        help="bytes to write in RAM before the area loads")
    parser.add_argument("--answer", type=int, metavar="N", help="answer every question with this answer")
    parser.add_argument("--menu", type=parse_menus, default=(), metavar="BUTTONS",
                        help="what to press in menus, as DOWN,CROSS/TRIANGLE")
    parser.add_argument("--until", type=parse_flag, action="append", default=[], metavar="FLAG",
                        help="go on until this flag is on too")
    parser.add_argument("--interpreter", action="store_true",
                        help="run without the recompiler, to see where a scene that stops the game fails")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        card = find_card(args.base, GAME)
        content = read_card(card.read_bytes())
        first = content.save_bytes(min(content.saves, key=lambda save: save.filename))
        base = prepare_base(first)
        game = read_game(args.disc)
        names = read_names(args.events, game.events)
        if args.test:
            for name in names:
                if args.test not in needed_flags(game.events[name]):
                    raise ValueError(f"the trigger of {name} doesn't test that flag")
        copies = range(args.first, args.first + max(1, min(args.copies, len(names))))
        if args.shots:
            args.shots.mkdir(parents=True, exist_ok=True)
        locks = claim(copies)
        log = args.log.open("a", encoding="utf-8", newline="\n")
    except (OSError, ValueError, LoadError, CardError, DiscError, EventError, CopiesInUse) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    counts: dict[str, int] = {}
    extras = Extras(args.party, tuple(args.save), tuple(args.ram), args.answer, args.menu, tuple(args.until))

    def work(copy: EventCopy, name: str) -> str:
        if args.test:
            return check_flag(copy, game, base, name, args.test, args.states)
        return run_event(copy, game, base, name, args.states, args.shots, extras)

    def report(line: str) -> None:
        for each in line.splitlines():
            counts[each.split()[0]] = counts.get(each.split()[0], 0) + 1
        log.write(line + "\n")
        log.flush()

    stop = args.log.with_name("stop")
    with log:
        machines = [EventCopy(number, card, first) for number in copies]
        for machine in machines:
            machine.interpreter = args.interpreter
        run_jobs(names, machines, work, report,
                 args.limit, stop.exists)
    for lock in locks:
        lock.close()
    print(", ".join(f"{count} {word}" for word, count in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
