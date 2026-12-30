"""Read Suikoden II's event scripts from a disc image.

Usage:
    suikoden-ii-events DISC [--area NAME] [--flag OFFSET:MASK] [--scripts]
                            [--text]

Each area file on the disc, and each world map, holds the area's screens, and each screen a list of
events: a trigger, which is a list of conditions, and a script of commands. The
scripts set, clear, and test the event flags at save offset 0x20A9 and a second
array at 0x21B1. The script lists every place that uses each flag, by area
file, screen, and event, or prints the scripts themselves.

The format comes from reading the game's code (E030 in
games/suikoden-ii/evidence-log.md). It is for the North American release.
"""

from __future__ import annotations

import argparse
import re
import struct
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from retrosave.identify_disc import (
    DiscError,
    detect_format,
    list_directory,
    read_extent,
    read_primary_volume,
)

# An area file loads at one of these addresses; its first word tells which.
BASES = (0x8010DC50, 0x8015DC50)
# The files with screens and scripts: the areas, such as VB05, and the world maps
# WA to WK. WF has another layout and no code, and no script loads it.
AREA_FILE = re.compile(r"(V[A-K]\d\d|W[A-EG-K])\.BIN")
FLAGS_OFFSET = 0x20A9
SECOND_OFFSET = 0x21B1

SCREEN_SIZE = 24
EVENT_SIZE = 12
MAX_SCREENS = 64
MAX_NESTING = 8

COND_FLAG_SET = 0x03
COND_FLAG_CLEAR = 0x04
COND_SECOND_SET = 0x1B
COND_SECOND_CLEAR = 0x1C
OP_SET = 0x09
OP_CLEAR = 0x0A
OP_TEXT = 0x18
OP_ANSWER = 0x29
OP_TOGETHER = 0x31
OP_JUMP = 0x33
OP_WAIT_FLAG = 0x35
OP_SECOND_SET = 0x61
OP_SECOND_CLEAR = 0x62
# These list the characters who act in the scene.
OP_CAST = 0x21
OP_CAST_WITH = 0x4B
OP_LABEL = 0xFF
LABEL_END = 0xFE

CONDITIONS = {
    COND_FLAG_SET: (FLAGS_OFFSET, "if set"),
    COND_FLAG_CLEAR: (FLAGS_OFFSET, "if clear"),
    COND_SECOND_SET: (SECOND_OFFSET, "if set"),
    COND_SECOND_CLEAR: (SECOND_OFFSET, "if clear"),
}
# One byte through which the text of a message tells a script how far it is.
SIGNALS_OFFSET = 0x21A8
SIGNAL_CONDITIONS = {0x13: "if set", 0x14: "if clear"}
SIGNAL_COMMANDS = {0x4F: "set", 0x50: "clear"}
OP_WAIT_SIGNAL = 0x51
CLEAR_ALL = 0xFE
COMMANDS = {
    OP_SET: (FLAGS_OFFSET, "set"),
    OP_CLEAR: (FLAGS_OFFSET, "clear"),
    OP_SECOND_SET: (SECOND_OFFSET, "set"),
    OP_SECOND_CLEAR: (SECOND_OFFSET, "clear"),
}

# How many bytes follow each condition and each command of a fixed length.
# fmt: off
CONDITION_SIZES = {
    0x00: 0, 0x01: 2, 0x02: 2, 0x03: 2, 0x04: 2, 0x05: 1,
    0x06: 1, 0x07: 1, 0x08: 1, 0x09: 1, 0x0a: 1, 0x0b: 1,
    0x0c: 1, 0x0d: 1, 0x0e: 3, 0x0f: 3, 0x10: 2, 0x11: 0,
    0x12: 2, 0x13: 1, 0x14: 1, 0x15: 1, 0x16: 1, 0x17: 2,
    0x18: 2, 0x19: 1, 0x1a: 5, 0x1b: 2, 0x1c: 2, 0x1d: 2,
    0x1e: 2, 0x1f: 4, 0x20: 4, 0x21: 2, 0x22: 2, 0x23: 2,
    0x24: 3, 0x25: 5, 0x26: 2, 0x28: 2,
}
COMMAND_SIZES = {
    0x00: 1, 0x01: 1, 0x02: 3, 0x03: 2, 0x04: 4, 0x07: 1,
    0x08: 0, 0x09: 2, 0x0a: 2, 0x0b: 3, 0x0c: 3, 0x12: 0,
    0x14: 3, 0x15: 0, 0x16: 1, 0x17: 2, 0x18: 3, 0x19: 4,
    0x1a: 2, 0x1b: 6, 0x1c: 3, 0x1d: 1, 0x1f: 3,
    0x22: 0, 0x24: 1, 0x25: 1, 0x26: 0, 0x27: 0, 0x2a: 6,
    0x2b: 2, 0x2c: 0, 0x2d: 0, 0x2e: 0, 0x2f: 0, 0x30: 7,
    0x32: 0, 0x35: 3, 0x36: 2, 0x37: 4, 0x38: 7, 0x39: 0,
    0x3a: 0, 0x3b: 0, 0x3c: 2, 0x3d: 2, 0x3e: 2, 0x40: 0,
    0x42: 0, 0x44: 5, 0x45: 1, 0x46: 2, 0x47: 2, 0x49: 1,
    0x4a: 1, 0x4c: 5, 0x4e: 1, 0x4f: 1, 0x50: 1,
    0x51: 2, 0x52: 0, 0x53: 2, 0x54: 2, 0x56: 5, 0x57: 1,
    0x58: 0, 0x5b: 2, 0x5c: 5, 0x5d: 3, 0x5e: 4, 0x5f: 0,
    0x61: 2, 0x62: 2, 0x63: 2, 0x64: 2, 0x65: 2, 0x66: 1,
    0x67: 0, 0x68: 3, 0x69: 3, 0x6a: 2, 0x6b: 2, 0x6c: 1,
    0x6d: 2, 0x6e: 0, 0x6f: 0, 0x71: 0, 0x72: 3, 0x73: 2,
    0x74: 4, 0x75: 2, 0x76: 5, 0x77: 4, 0x78: 4, 0x79: 1,
    0x7a: 1, 0x7c: 2, 0x7d: 2, 0x7e: 2, 0x7f: 3, 0x82: 2,
    0x83: 2, 0x84: 2, 0x85: 1,
}
# fmt: on

LETTERS = {
    0x0E: " / ",
    0x10: " ",
    0x65: ",",
    0x66: ".",
    0x67: "!",
    0x68: "?",
    0x6C: "-",
    0xA4: '"',
    0xA6: "'",
}
LETTERS |= {0x11 + i: chr(ord("a") + i) for i in range(15)}
LETTERS |= {0x20 + i: chr(ord("p") + i) for i in range(11)}
LETTERS |= {0x3B + i: chr(ord("A") + i) for i in range(26)}
LETTERS |= {0x98 + i: str(i) for i in range(10)}
TEXT_NAME = 0x05


class EventError(Exception):
    """The file doesn't follow the layout of an area."""


@dataclass(frozen=True)
class Step:
    """One command of a script."""

    address: int
    op: int
    args: bytes


@dataclass(frozen=True)
class Event:
    """One event of a screen. `error` says why its script couldn't be read.

    `labels` holds the address after each label with its number, and `branches`
    the addresses at which the script and its later branches start.
    """

    screen: int
    index: int
    conditions: tuple[tuple[int, bytes], ...] = ()
    steps: tuple[Step, ...] = ()
    error: str = ""
    labels: tuple[tuple[int, int], ...] = ()
    branches: tuple[int, ...] = ()


@dataclass(frozen=True)
class Use:
    """One place that uses a flag."""

    place: str
    action: str

    def __str__(self) -> str:
        return f"{self.place} {self.action}"


def decode_text(data: bytes) -> str:
    """Read a line up to its 0. Names are {n}, and unknown letters are ~."""
    shown = []
    position = 0
    while position < len(data) and data[position]:
        if data[position] == TEXT_NAME and position + 1 < len(data):
            shown.append(f"{{{data[position + 1]}}}")
            position += 2
            continue
        shown.append(LETTERS.get(data[position], "~"))
        position += 1
    return "".join(shown)


class Area:
    """The events and texts of one area file."""

    def __init__(self, name: str, data: bytes) -> None:
        self.name = name
        self.data = data
        if len(data) < 4:
            raise EventError("the file is too short")
        first = struct.unpack_from("<I", data)[0]
        self.base = BASES[1] if first >= BASES[1] else BASES[0]
        self.header = self._word(self.base)
        # The first screen's address, and the address of the text tables.
        roots = self._word(self.header)
        self.screens = self._word(roots)
        self.texts = self._word(roots + 4)
        self.screen_count = self._word(self.header + 4)
        if not 0 < self.screen_count <= MAX_SCREENS:
            raise EventError(f"{self.screen_count} screens")

    def _byte(self, address: int) -> int:
        offset = address - self.base
        if not 0 <= offset < len(self.data):
            raise EventError(f"address {address:#x} is outside the file")
        return self.data[offset]

    def _word(self, address: int) -> int:
        offset = address - self.base
        if not 0 <= offset <= len(self.data) - 4:
            raise EventError(f"address {address:#x} is outside the file")
        return struct.unpack_from("<I", self.data, offset)[0]

    def conditions(self, address: int) -> tuple[tuple[int, bytes], ...]:
        found = []
        while (op := self._byte(address)) != 0xFF:
            if op == 0x27:
                size = 4 if self._byte(address + 1) == 0 else 3
            elif op in CONDITION_SIZES:
                size = CONDITION_SIZES[op]
            else:
                raise EventError(f"unknown condition {op:#04x} at {address:#x}")
            found.append((op, self._bytes(address + 1, size)))
            address += 1 + size
        return tuple(found)

    def _bytes(self, address: int, size: int) -> bytes:
        return bytes(self._byte(address + i) for i in range(size))

    def _command_size(self, address: int, op: int) -> int:
        """How many bytes follow a command, some of which depend on its own."""

        def arg(index: int) -> int:
            return self._byte(address + index)

        def upto(end: int, step: int, start: int) -> int:
            size = start
            while arg(1 + size) != end:
                size += step
            return size

        if op in COMMAND_SIZES:
            return COMMAND_SIZES[op]
        if op in (0x05, 0x4D, 0x5A):
            return upto(0x1E, 2, 1) + 1
        if op in (0x0D, 0x23):
            return 6 if arg(1) in (5, 7) else 3
        if op in (0x1E, 0x80):
            return 2 + arg(2)
        if op == 0x20:
            return 6 if arg(1) == 9 else 4
        if op in (0x28, 0x43):
            return (3 if op == 0x28 else 5) + 2 * arg(3)
        if op == OP_ANSWER:
            return upto(0xFF, 1, 0)
        if op == OP_JUMP:
            return 1
        if op in (0x34, 0x41):
            return 1 + 5 * arg(1)
        if op in (OP_CAST, 0x3F, OP_CAST_WITH, 0x70, 0x86):
            return 1 + arg(1)
        if op == 0x48:
            return 3 if arg(1) == 1 else 2
        if op == 0x55:
            return 3 + arg(3)
        if op == 0x59:
            return 3 if arg(2) == 2 else 2
        if op == 0x60:
            return 7 + arg(7)
        if op == 0x7B:
            return 3 if arg(1) in (2, 3) else 2
        if op == 0x81:
            return 4 if arg(1) == 0 else 3
        raise EventError(f"unknown command {op:#04x} at {address:#x}")

    def script(self, address: int, limit: int | None = None) -> tuple[Step, ...]:
        """Every command of a script, in the order of the file."""
        return self._whole_script(address, limit)[0]

    def _whole_script(
        self, address: int, limit: int | None
    ) -> tuple[tuple[Step, ...], tuple[tuple[int, int], ...], tuple[int, ...]]:
        """The commands, the labels, and the starts of the branches of a script.

        An answer to a question, or a jump, goes to a label, FF and a number.
        The game looks for it from the script's start, past the ends of the
        branches before it, so a label right after an end starts a new branch.
        In a few scripts, other bytes come first: with the address of the next
        script as the limit, those are searched for the labels still missing.
        """
        steps: list[Step] = []
        labels: dict[int, int] = {}
        branches = [address]
        address = self._read_script(address, steps, 0, labels)
        while True:
            while (
                (limit is None or address < limit)
                and self._byte(address) == OP_LABEL
                and self._byte(address + 1) != LABEL_END
            ):
                branches.append(address)
                address = self._read_script(address, steps, 0, labels)
            whole = tuple(steps), tuple(labels.items()), tuple(branches)
            if limit is None:
                return whole
            missing = {
                label
                for step in steps
                if step.op in (OP_ANSWER, OP_JUMP)
                for label in step.args[step.op == OP_ANSWER :]
            } - set(labels.values())
            found = next(
                (
                    at
                    for at in range(address, limit - 1)
                    if self._byte(at) == OP_LABEL and self._byte(at + 1) in missing
                ),
                None,
            )
            if found is None:
                return whole
            address = found

    def _read_script(
        self, address: int, steps: list[Step], depth: int, labels: dict[int, int]
    ) -> int:
        if depth > MAX_NESTING:
            raise EventError(f"scripts nest too deep at {address:#x}")
        while True:
            op = self._byte(address)
            if op == OP_LABEL:
                label = self._byte(address + 1)
                address += 2
                if label == LABEL_END:
                    return address
                labels[address] = label
                continue
            if op == OP_TOGETHER:
                count = self._byte(address + 1)
                address += 2
                for _ in range(count):
                    address = self._read_script(address, steps, depth + 1, labels)
                continue
            args = self._bytes(address + 1, self._command_size(address, op))
            steps.append(Step(address, op, args))
            address += 1 + len(args)

    def events(self) -> Iterator[Event]:
        for screen in range(self.screen_count):
            record = self.screens + SCREEN_SIZE * screen
            count = self._word(record + 8) >> 16
            table = self._word(record + 20)
            starts = sorted(
                self._word(table + EVENT_SIZE * index + 8) for index in range(count)
            )
            for index in range(count):
                entry = table + EVENT_SIZE * index
                start = self._word(entry + 8)
                limit = next((other for other in starts if other > start), None)
                try:
                    conditions = self.conditions(self._word(entry + 4))
                    steps, labels, branches = self._whole_script(start, limit)
                    yield Event(
                        screen, index, conditions, steps, labels=labels, branches=branches
                    )
                except EventError as error:
                    yield Event(screen, index, error=str(error))

    def text(self, step: Step) -> str | None:
        """The line that a text command shows."""
        if step.op != OP_TEXT:
            return None
        _, table, line = step.args
        try:
            start = self._word(self._word(self.texts + 4 * table) + 4 * line)
        except EventError:
            return None
        offset = start - self.base
        if not 0 <= offset < len(self.data):
            return None
        return decode_text(self.data[offset:])


def flag_uses(event: Event) -> Iterator[tuple[tuple[int, str], bytes]]:
    """What a trigger and a script do to flags: a list's offset and an action, a byte and a mask."""
    for op, args in event.conditions:
        if op in CONDITIONS:
            yield CONDITIONS[op], args
        elif op in SIGNAL_CONDITIONS:
            yield (SIGNALS_OFFSET, SIGNAL_CONDITIONS[op]), bytes([0, args[0]])
    for step in event.steps:
        if step.op in COMMANDS:
            yield COMMANDS[step.op], step.args
        elif step.op in SIGNAL_COMMANDS:
            mask = 0xFF if step.op == 0x50 and step.args[0] == CLEAR_ALL else step.args[0]
            yield (SIGNALS_OFFSET, SIGNAL_COMMANDS[step.op]), bytes([0, mask])
        elif step.op in (OP_WAIT_FLAG, OP_WAIT_SIGNAL):
            # These hold the script until a flag is set, or until it's clear.
            start = FLAGS_OFFSET if step.op == OP_WAIT_FLAG else SIGNALS_OFFSET
            args = step.args[1:] if step.op == OP_WAIT_FLAG else bytes([0, step.args[1]])
            yield (start, "wait set" if step.args[0] == 1 else "wait clear"), args


def area_uses(area: Area) -> dict[tuple[int, int], list[Use]]:
    """Every use of a flag in an area, by save offset and mask."""
    uses: dict[tuple[int, int], list[Use]] = {}
    for event in area.events():
        place = f"{area.name}:{event.screen}:{event.index}"
        for (start, action), (number, mask) in flag_uses(event):
            use = Use(place, action)
            places = uses.setdefault((start + number, mask), [])
            if use not in places:
                places.append(use)
    return uses


def read_areas(disc: Path) -> Iterator[Area]:
    """Every area file on the disc, in directory order."""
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
                    continue
                if match := AREA_FILE.match(entry.name):
                    name = match[1]
                    content = read_extent(image, fmt, entry.extent, entry.size)
                    try:
                        yield Area(name, content)
                    except EventError as error:
                        raise EventError(f"{name}: {error}") from None

        yield from walk(root)


def _pair(text: str) -> tuple[int, int]:
    offset, _, mask = text.partition(":")
    try:
        return int(offset, 0), int(mask, 0)
    except ValueError:
        raise argparse.ArgumentTypeError("write a flag as 0x20A9:0x01") from None


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="suikoden-ii-events",
        description="List what Suikoden II's event scripts do to the event flags.",
    )
    parser.add_argument("disc", type=Path, help="the disc image's .bin file")
    parser.add_argument("--area", action="append", help="only this area, such as VB03 or WB")
    parser.add_argument(
        "--flag", type=_pair, help="only this flag, by save offset and mask"
    )
    parser.add_argument(
        "--scripts", action="store_true", help="print each event's commands instead"
    )
    parser.add_argument(
        "--text", action="store_true", help="with --scripts, print the text shown"
    )
    return parser


def _touches(event: Event, flag: tuple[int, int]) -> bool:
    return any((start + args[0], args[1]) == flag for (start, _), args in flag_uses(event))


def _print_scripts(area: Area, text: bool, flag: tuple[int, int] | None) -> None:
    for event in area.events():
        if flag and not _touches(event, flag):
            continue
        trigger = " ".join(f"{op:02x}[{args.hex()}]" for op, args in event.conditions)
        place = f"{area.name}:{event.screen}:{event.index}"
        print(f"{place} {event.error or 'if ' + (trigger or 'always')}")
        for step in event.steps:
            print(f"  {step.address:x} {step.op:02x} {step.args.hex(' ')}")
            if text and (shown := area.text(step)):
                print(f"    {shown}")


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    wanted = {name.upper() for name in args.area or []}
    flags: dict[tuple[int, int], list[Use]] = {}
    areas = events = 0
    unread: list[str] = []
    try:
        for area in read_areas(args.disc):
            if wanted and area.name not in wanted:
                continue
            areas += 1
            if args.scripts:
                _print_scripts(area, args.text, args.flag)
                continue
            for event in area.events():
                events += 1
                if event.error:
                    unread.append(f"{area.name}:{event.screen}:{event.index}")
            for key, uses in area_uses(area).items():
                flags.setdefault(key, []).extend(uses)
    except (OSError, DiscError, EventError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.scripts:
        return 0
    if args.flag:
        flags = {args.flag: flags.get(args.flag, [])}
    print(f"{areas} areas, {events} events, {len(flags)} flags")
    if unread:
        print(f"not read: {', '.join(unread)}")
    for (offset, mask), places in sorted(flags.items()):
        print(f"{offset:#x}:{mask:#04x}  " + "; ".join(map(str, places)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
