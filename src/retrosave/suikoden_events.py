"""Read Suikoden's event scripts from a disc image.

Usage:
    suikoden-events DISC [--area NAME] [--flag OFFSET:MASK] [--character ID]
                         [--scripts] [--text]

Each area file on the disc holds the area's screens, and each screen a list of
events: a trigger, which is a list of conditions, and a script of commands. The
scripts set and clear the event flags at save offset 0x414 and the temporary
bits at 0x504, recruit characters, and open chests. An event that is a person
on the screen can also have a list of conditions that says when they show. The
script lists every place that uses each of them, by area file, screen, and
event.

The format comes from reading the game's code (E010, E011, and E017 in
games/suikoden/evidence-log.md). It is for the North American release, Rev 1.
"""

from __future__ import annotations

import argparse
import struct
import sys
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from retrosave.identify_disc import (
    DiscError,
    detect_format,
    list_directory,
    read_extent,
    read_primary_volume,
)

BASE = 0x80010000
FLAGS_OFFSET = 0x414
TEMP_OFFSET = 0x504
RECRUIT_OFFSET = 0x1D78

EVENT_SIZE = 0x18
SCREEN_EVENTS_SIZE = 0x10
# Event records with either of these bits belong to an object such as a chest,
# whose own flag list says whether it is still there.
OBJECT_FLAGS = 0x60
# And with either of these, to a person.
PERSON_FLAGS = 0x101

OP_WAIT = 0x02
OP_GO = 0x03
OP_TEXT = 0x04
OP_SET = 0x09
OP_JUMP = 0x14
OP_SWITCH = 0x15
OP_TEMP_SET = 0x16
OP_AREA_TEXT = 0x1C
OP_JOIN = 0x1F
OP_LEAVE = 0x20
OP_BACK = 0x23
OP_CLEAR = 0x29
OP_LABEL_BACK = 0x2D
OP_LABEL_FORWARD = 0x2E
OP_LABEL_SWITCH = 0x2F
OP_NATIVE = 0x3D
OP_RECRUIT = 0x45
OP_ITEM = 0x49
OP_MONEY = 0x4C
OP_END = 0xFD

# Commands whose argument bytes never vary in number. The others are in
# _argument_count.
_FIXED = {
    0x00: 5, 0x01: 1, 0x02: 0, 0x05: 3, 0x08: 2, 0x09: 2, 0x0A: 1, 0x0B: 1,
    0x0C: 0, 0x0E: 0, 0x10: 2, 0x11: 2, 0x12: 2, 0x13: 0, 0x14: 1, 0x16: 2,
    0x17: 1, 0x18: 0, 0x19: 0, 0x1A: 1, 0x1B: 1, 0x1C: 3, 0x1D: 1, 0x1E: 0,
    0x21: 2, 0x23: 1, 0x24: 0, 0x25: 0, 0x26: 2, 0x29: 2, 0x2A: 0, 0x2B: 0,
    0x2C: 0, 0x2D: 1, 0x2E: 1, 0x30: 0, 0x31: 0, 0x33: 0, 0x35: 1, 0x36: 0,
    0x37: 0, 0x38: 0, 0x39: 0, 0x3A: 1, 0x3C: 1, 0x3E: 1, 0x3F: 2,
    0x41: 1, 0x42: 1, 0x43: 2, 0x44: 1, 0x46: 0, 0x48: 1, 0x4A: 2, 0x4E: 1,
    0x51: 2,
}  # fmt: skip

# Command 0x3D runs a function in the area file, which can read more of the
# script. Most area files carry the same library of functions, and these are
# the bytes each one reads, by its number. None marks a list: three bytes, the
# last of them a count, then three for each.
_NATIVE = {
    0x00: 2, 0x01: 1, 0x02: 1, 0x03: 1, 0x05: None, 0x06: 4, 0x07: 4, 0x08: 2,
    0x0A: 2, 0x0B: 3, 0x0C: 2, 0x0D: 3, 0x0E: 2, 0x0F: 2, 0x10: 3, 0x11: 2,
    0x12: 4, 0x13: 1, 0x16: 2, 0x18: 1, 0x19: 6, 0x1A: 1, 0x1B: 2, 0x1C: 3,
}  # fmt: skip
_NATIVE_BY_AREA = {
    ("VA1", 0x00): 3, ("VB7D", 0x00): 3, ("VAD", 0x01): 5, ("VAD", 0x02): 8,
}  # fmt: skip
# These two pick the branch of the switch that follows them.
NATIVE_TEST_FLAG = 0x16
NATIVE_TEST_RECRUITED = 0x1A

# Codes in a text that take argument bytes, and how many (E021).
TEXT_NAME = 0x06
_TEXT_CODES = {0x04: 1, 0x05: 1, TEXT_NAME: 1, 0x07: 2, 0x08: 1}
_TEXT_NAMES = {0: "{HERO}", 1: "{CASTLE}"}

# Trigger conditions: the number of argument bytes of each.
CONDITION_END = 0x06
_CONDITIONS = {
    0x01: 2, 0x02: 2, 0x03: 0, 0x04: 1, 0x05: 0, 0x07: 2, 0x08: 2, 0x09: 2,
    0x0A: 2, 0x0B: 2, 0x0C: 2, 0x0D: 1, 0x0E: 1, 0x0F: 1, 0x10: 1, 0x11: 1,
    0x12: 1, 0x13: 2, 0x14: 2, 0x15: 1, 0x16: 1, 0x17: 1, 0x18: 1, 0x19: 1,
}  # fmt: skip


class EventError(Exception):
    """The bytes don't follow the format."""


@dataclass(frozen=True)
class Step:
    """One script command."""

    address: int
    op: int
    args: bytes


@dataclass(frozen=True)
class Use:
    """One place that uses a flag, a temporary bit, or a character."""

    action: str
    area: str
    screen: int
    event: int
    detail: str = ""

    def __str__(self) -> str:
        text = f"{self.action} {self.area}:{self.screen}:{self.event}"
        return f"{text} ({self.detail})" if self.detail else text


@dataclass
class Event:
    """One event record: where it is, its trigger, and its script."""

    screen: int
    index: int
    flags: int
    conditions: list[tuple[int, bytes]]
    object_flags: list[tuple[int, bytes]]
    visible: list[tuple[int, bytes]]
    script: int
    steps: list[Step] = field(default_factory=list)
    position: tuple[int, int] = (0, 0)
    actor: int = 0  # the character or figure that the event shows
    # Whether the record has a person of its own on the screen. The record of a
    # person with several events shares the person of the one before.
    own: bool = False

    @property
    def number(self) -> tuple[int, int]:
        return self.screen, self.index


class Area:
    """An area file, which the game loads at 0x80010000."""

    def __init__(self, name: str, data: bytes) -> None:
        self.name = name
        self.data = data
        header = self.u32(BASE)
        self.map_count = self.u32(header)
        self.screens = self.u32(header + 4)
        self.screen_events = self.u32(header + 8)
        self.area_text = self.u32(header + 0x14)
        if not 0 < self.map_count < 256:
            raise EventError(f"{name}: {self.map_count} maps")
        self.u32(self.screens)
        self.screen_count = self._count_screens()

    def _count_screens(self) -> int:
        """The length of the table of screens, which the file doesn't state.

        The table ends where the first thing it points at, or the header's
        text table, begins.
        """
        end = self.area_text if self.area_text > self.screen_events else 1 << 32
        entry = self.screen_events
        count = 0
        while entry + SCREEN_EVENTS_SIZE <= end:
            pointers = self.u32(entry), self.u32(entry + 0xC)
            entry += SCREEN_EVENTS_SIZE
            if pointers[0] >= BASE:
                count = (entry - self.screen_events) // SCREEN_EVENTS_SIZE
            elif pointers[0] or self.u8(entry - SCREEN_EVENTS_SIZE + 4):
                break
            # Otherwise the entry is empty. VB3 has one in the middle.
            end = min([end, *(at for at in pointers if at > self.screen_events)])
        return count

    def _offset(self, address: int, size: int) -> int:
        offset = address - BASE
        if not 0 <= offset <= len(self.data) - size:
            raise EventError(f"{self.name}: address {address:#x} is outside the file")
        return offset

    def u8(self, address: int) -> int:
        return self.data[self._offset(address, 1)]

    def u32(self, address: int) -> int:
        return struct.unpack_from("<I", self.data, self._offset(address, 4))[0]

    def take(self, address: int, size: int) -> bytes:
        offset = self._offset(address, size)
        return self.data[offset : offset + size]

    def events(self) -> Iterator[Event]:
        """Every event of every screen, with its script decoded."""
        for screen in range(self.screen_count):
            entry = self.screen_events + SCREEN_EVENTS_SIZE * screen
            records, count = self.u32(entry), self.u8(entry + 4)
            for index in range(count):
                record = records + EVENT_SIZE * index
                if not self.u32(record + 0x10) or not self.u32(record + 0x14):
                    continue  # one screen of VA1 points at bytes of another
                flags = struct.unpack("<H", self.take(record + 4, 2))[0]
                conditions = self.conditions(self.u32(record + 0x10))
                objects, visible = [], []
                shown = self.u32(record + 0xC)
                if flags & OBJECT_FLAGS:
                    objects = self.object_flags(shown)
                elif shown:
                    visible = self.conditions(shown)
                script = self.u32(record + 0x14)
                event = Event(
                    screen, index, flags, conditions, objects, visible, script
                )
                event.position = struct.unpack("<HH", self.take(record, 4))
                event.actor = self.u8(record + 6)
                event.own = bool(flags & PERSON_FLAGS and shown)
                event.steps = self.script(event.script)
                yield event

    def conditions(self, address: int) -> list[tuple[int, bytes]]:
        """Read a trigger or a visibility list: conditions that must all hold."""
        found = []
        while (op := self.u8(address)) != CONDITION_END:
            if op not in _CONDITIONS:
                raise EventError(f"{self.name}: condition {op:#x} at {address:#x}")
            size = _CONDITIONS[op]
            found.append((op, self.take(address + 1, size)))
            address += 1 + size
        return found

    def object_flags(self, address: int) -> list[tuple[int, bytes]]:
        """Read an object's flag list: 7 for set, and any other for clear."""
        found = []
        while (op := self.u8(address)) != CONDITION_END:
            found.append((op, self.take(address + 1, 2)))
            address += 3
        return found

    def script(self, start: int) -> list[Step]:
        """Decode every command that the script can reach, in address order."""
        steps: dict[int, Step] = {}
        todo = [start]
        while todo:
            address = todo.pop()
            while address not in steps:
                step = Step(address, self.u8(address), b"")
                size = _argument_count(self, address)
                step = Step(address, step.op, self.take(address + 1, size))
                steps[address] = step
                targets, falls = self._next(step)
                todo += targets
                if not falls:
                    break
                address += 1 + size
        return [steps[key] for key in sorted(steps)]

    def _next(self, step: Step) -> tuple[list[int], bool]:
        """The jump targets of a command, and whether it runs on past itself."""
        op, args, at = step.op, step.args, step.address + 1
        after = at + len(args)
        if op in (OP_END, OP_GO):
            return [], False
        if op == OP_JUMP:
            return [at + args[0]], False
        if op == OP_BACK:
            return [at - args[0]], False
        if op == OP_SWITCH:
            last = at + len(args) - 1
            return [last + offset for offset in args[1:]], True
        if op == OP_LABEL_BACK:
            found = at - 1
            while self.u8(found) != args[0]:
                found -= 1
            return [found + 1], False
        if op == OP_LABEL_FORWARD:
            return [self._label(after, args[0]) + 1], False
        if op == OP_LABEL_SWITCH:
            return [self._label(after + 1, label) for label in args[1:]], True
        return [], True

    def _label(self, address: int, label: int) -> int:
        while self.u8(address) != label:
            address += 1
        return address

    def actor_character(self, screen: int, actor: int) -> int:
        """The character number of an actor on a screen."""
        entry = self.screen_events + SCREEN_EVENTS_SIZE * screen
        info = self.u32(self.screens + 4 * self.u8(entry + 5))
        first, actors = self.u32(info + 0x1C), self.u32(info + 0x20)
        return self.u8(self.u32(actors + 4 * (first + actor)))

    def text(self, screen: int, step: Step) -> str | None:
        """The text that a command shows, or None if it shows none here."""
        if step.op == OP_AREA_TEXT:
            group = self.u32(self.area_text + 4 * step.args[1])
            return decode_text(self, self.u32(group + 4 * step.args[2]))
        if step.op != OP_TEXT or step.args[1] == 0xFF:
            return None
        entry = self.screen_events + SCREEN_EVENTS_SIZE * screen
        return decode_text(self, self.u32(self.u32(entry + 0xC) + 4 * step.args[1]))


def _argument_count(area: Area, address: int) -> int:
    """The number of argument bytes of the command at an address."""
    op = area.u8(address)
    if op in _FIXED:
        return _FIXED[op]
    if 0xF0 <= op or op == OP_END:
        return 0
    first = area.u8(address + 1)
    if op == OP_GO:
        return {0xFF: 1, 0xFE: 3, 0xFD: 5, 0xFC: 5, 0xFB: 4, 0xFA: 6}.get(first, 3)
    if op == OP_TEXT:
        return 3 if area.u8(address + 2) == 0xFF else 2
    if op == 0x06:
        return 1 + 3 * first
    if op == 0x07:
        return 2 + {0: 1, 1: 1, 2: 1, 3: 1, 4: 3}.get(area.u8(address + 2), 0)
    if op in (0x0D, 0x3B):
        return 1 + first
    if op == OP_SWITCH:
        return max(first, 1)
    if op == OP_LABEL_SWITCH:
        return max(first & 0x3F, 1)
    if op in (0x0F, OP_JOIN, OP_RECRUIT, 0x47):
        return 2 if first == 0xFF else 1
    if op == OP_LEAVE:
        return 2 if first in (0xFC, 0xFE) else 1
    if op == 0x22:
        return 2 if first == 2 else 1
    if op == 0x32:
        end = address + 2
        while area.u8(end) != 5:
            end += 2
        return end - address
    if op == 0x34:
        return 1 if first == 0xFF else 1 + 4 * first
    if op == 0x40:
        return {0xFE: 4, 0xFD: 2}.get(first, 1)
    if op == OP_NATIVE:
        extra = _NATIVE_BY_AREA.get((area.name, first), _NATIVE.get(first, 0))
        if extra is None:
            extra = 3 + 3 * area.u8(address + 4)
        return 1 + extra
    if op == OP_ITEM:
        return 2 if first == 0xFD else 1
    if op == 0x4B:
        return 3 if first in (0, 1, 2) else 2
    if op == OP_MONEY:
        if first == 0 and area.u8(address + 2) == 0:
            return 3
        return {0: 2, 1: 2, 2: 2, 3: 4}.get(first, 1)
    if op == 0x4D:
        return 3 if first == 3 else 2
    if op == 0x4F:
        return 1 if first == 1 else 3
    if op == 0x50:
        return 2 if first < 3 else 1
    raise EventError(f"{area.name}: command {op:#x} at {address:#x}")


def decode_text(area: Area, address: int) -> str:
    """Read a text up to its 0 byte, with other codes in angle brackets.

    A code's argument can be 0, which doesn't end the text. Code 6 prints a
    name that the player chose: 0 for the hero's, and 1 for the castle's.
    """
    out = []
    while code := area.u8(address):
        if code == 0x10:
            out.append(" ")
        elif 0x11 <= code <= 0x2A:
            out.append(chr(ord("a") + code - 0x11))
        elif 0x2B <= code <= 0x44:
            out.append(chr(ord("A") + code - 0x2B))
        elif 0x45 <= code <= 0x4E:
            out.append(chr(ord("0") + code - 0x45))
        else:
            args = area.take(address + 1, _TEXT_CODES.get(code, 0))
            named = _TEXT_NAMES.get(args[0]) if code == TEXT_NAME else None
            out.append(named or f"<{bytes([code, *args]).hex(' ')}>")
            address += len(args)
        address += 1
    return "".join(out)


def bits(mask: int) -> list[int]:
    """The single-bit masks in a mask."""
    return [1 << bit for bit in range(8) if mask >> bit & 1]


def area_uses(area: Area) -> tuple[dict, dict, dict]:
    """The uses of flags, temporary bits, and characters in one area.

    Flags and bits are keyed by save offset and mask, characters by number.
    """
    flags: dict[tuple[int, int], list[Use]] = defaultdict(list)
    temps: dict[tuple[int, int], list[Use]] = defaultdict(list)
    people: dict[int, list[Use]] = defaultdict(list)

    for event in area.events():

        def add(uses, start: int, pair: bytes, action: str, detail: str = "") -> None:
            for mask in bits(pair[1]):
                uses[start + pair[0], mask].append(
                    Use(action, area.name, event.screen, event.index, detail)  # noqa: B023
                )

        def person(number: int, action: str) -> None:
            people[number].append(Use(action, area.name, event.screen, event.index))  # noqa: B023

        # A trigger's conditions, then those that show or hide a person.
        listed = [("if", *condition) for condition in event.conditions]
        listed += [("show if", *condition) for condition in event.visible]
        for word, op, args in listed:
            if op in (0x07, 0x08):
                add(flags, FLAGS_OFFSET, args, f"{word} {'set' if op == 7 else 'clear'}")
            elif op in (0x09, 0x0A):
                add(temps, TEMP_OFFSET, args, f"{word} {'set' if op == 9 else 'clear'}")
            elif op in (0x0E, 0x0F):
                person(args[0], f"{word} {'' if op == 0x0E else 'not '}in party")
            elif op in (0x10, 0x11, 0x19):
                action = {0x10: "active", 0x11: "never", 0x19: "ever"}
                person(args[0], f"{word} {action[op]} recruited")
        items = [
            step.args[0]
            for step in event.steps
            if step.op == OP_ITEM and step.args[0] < 0xFD
        ]
        for op, args in event.object_flags:
            detail = ", ".join(f"item {item:#04x}" for item in items)
            add(flags, FLAGS_OFFSET, args, "if set" if op == 7 else "object", detail)
        for step in event.steps:
            if step.op in (OP_SET, OP_CLEAR):
                action = "set" if step.op == OP_SET else "clear"
                add(flags, FLAGS_OFFSET, step.args, action)
            elif step.op == OP_NATIVE and step.args[0] == NATIVE_TEST_FLAG:
                add(flags, FLAGS_OFFSET, step.args[1:], "switch on")
            elif step.op == OP_NATIVE and step.args[0] == NATIVE_TEST_RECRUITED:
                person(step.args[1], "switch on recruited")
            elif step.op == OP_TEMP_SET:
                add(temps, TEMP_OFFSET, step.args, "set")
            elif step.op == OP_RECRUIT:
                flip = step.args[0] == 0xFF
                person(step.args[-1], "flip recruited" if flip else "recruit")
            elif step.op == OP_JOIN:
                if step.args[0] == 0xFF:
                    number = step.args[1]
                else:
                    number = area.actor_character(event.screen, step.args[0])
                person(number, "join party")
            elif step.op == OP_LEAVE and step.args[0] < 0xFC:
                person(step.args[0], "leave party")
    return flags, temps, people


def read_areas(disc: Path, skipped: list[str] | None = None) -> Iterator[Area]:
    """Every area file on the disc, in directory order.

    Files named like an area that don't have its layout go in `skipped`.
    """
    with disc.open("rb") as image:
        fmt = detect_format(image, disc.stat().st_size)
        _, root = read_primary_volume(image, fmt)

        def walk(record) -> Iterator[Area]:
            data = read_extent(image, fmt, record.extent, record.size)
            for entry in list_directory(data):
                if entry.name in ("", ".", "..", "\0", "\1"):
                    continue
                if entry.is_directory:
                    yield from walk(entry)
                elif entry.name.startswith("V") and ".BIN" in entry.name:
                    content = read_extent(image, fmt, entry.extent, entry.size)
                    try:
                        yield Area(entry.name.split(".")[0], content)
                    except EventError:
                        if skipped is not None:
                            skipped.append(entry.name.split(".")[0])

        yield from walk(root)


def merge(into: dict, new: dict) -> None:
    for key, uses in new.items():
        into.setdefault(key, []).extend(uses)


def _pair(text: str) -> tuple[int, int]:
    offset, _, mask = text.partition(":")
    try:
        return int(offset, 0), int(mask, 0)
    except ValueError:
        raise argparse.ArgumentTypeError("write a flag as 0x414:0x01") from None


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="suikoden-events",
        description="List what Suikoden's event scripts do to flags and characters.",
    )
    parser.add_argument("disc", type=Path, help="the disc image's .bin file")
    parser.add_argument("--area", action="append", help="only this area, such as VA1")
    parser.add_argument(
        "--flag", type=_pair, help="only this flag, by save offset and mask"
    )
    parser.add_argument(
        "--character", type=lambda text: int(text, 0), help="only this character number"
    )
    parser.add_argument(
        "--scripts", action="store_true", help="print each event's commands instead"
    )
    parser.add_argument(
        "--text", action="store_true", help="with --scripts, print the text shown"
    )
    return parser


def _print_scripts(area: Area, text: bool) -> None:
    for event in area.events():
        trigger = " ".join(f"{op:02x}[{args.hex()}]" for op, args in event.conditions)
        objects = " ".join(f"{op:02x}[{args.hex()}]" for op, args in event.object_flags)
        visible = " ".join(f"{op:02x}[{args.hex()}]" for op, args in event.visible)
        print(f"{area.name}:{event.screen}:{event.index} if {trigger or 'always'}")
        if visible:
            print(f"  show if {visible}")
        if objects:
            print(f"  object {objects}")
        for step in event.steps:
            print(f"  {step.address:x} {step.op:02x} {step.args.hex(' ')}")
            if text and (shown := area.text(event.screen, step)):
                print(f"    {shown}")


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    wanted = {name.upper() for name in args.area or []}
    flags: dict = {}
    temps: dict = {}
    people: dict = {}
    count = events = 0
    skipped: list[str] = []
    try:
        for area in read_areas(args.disc, skipped):
            if wanted and area.name not in wanted:
                continue
            count += 1
            if args.scripts:
                _print_scripts(area, args.text)
                continue
            events += sum(1 for _ in area.events())
            for into, new in zip((flags, temps, people), area_uses(area), strict=True):
                merge(into, new)
    except (OSError, DiscError, EventError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.scripts:
        return 0
    if args.flag:
        flags = {args.flag: flags.get(args.flag, [])}
        temps, people = {}, {}
    if args.character is not None:
        people = {args.character: people.get(args.character, [])}
        flags, temps = {}, {}
    print(f"{count} areas, {events} events")
    if skipped:
        print(f"not read, no area layout: {', '.join(skipped)}")
    for title, uses in (("Flags", flags), ("Temporary bits", temps)):
        if uses:
            print(f"\n{title}: {len(uses)}")
        for (offset, mask), places in sorted(uses.items()):
            print(f"{offset:#x}:{mask:#04x}  " + "; ".join(map(str, places)))
    if people:
        print(f"\nCharacters: {len(people)}")
    for number, places in sorted(people.items()):
        offset = RECRUIT_OFFSET + number
        print(f"{number:#04x} at {offset:#x}  " + "; ".join(map(str, places)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
