"""List what Harvest Moon: Back to Nature's disc does with each event flag.

Usage:
    event-flags DISC [--decomp DECOMP] [--events] [--flag N ...] [--why EVENT]

Reads the game's archive, A_FILE.BIN, from the disc image DISC, and two tables
from a checkout of the coalslav/hmbtn-decomp decompilation at DECOMP, by default
../hmbtn-decomp beside the repository (see find_decomp): the start
of each event script in archive member 12, and the farm's section table. The
decompilation matches the North American release, SLUS-01115, so the script
reads that release only. It finds the flags in three kinds of data:

- The event scripts. A script is a list of 16-byte steps; step type 66 sets or
  tests the flag its x field names, the variable steps (types 13, 14, 17,
  19, 20, 22, 87, and 88) name flag n as variable 0x30 + n, and step type 50
  starts another event, whose done flag counts as named.
- The trigger tables, one for each farm section. Each 0x24-byte entry starts
  an event when its conditions hold; it can need up to three events' done
  flags set and three clear, a story flag set and one clear, and it skips an
  event whose done flag is set.
- The treasure zones, kind 48, of each section's area data. Picking one up
  sets flag 0xA1 plus the zone's story value.

The report lists each flag that the data names, and the flags that nothing on
the disc names. With --events, it lists each event's trigger entries instead,
decoded. With --flag, it lists only the flags given. With --why, it reads RAM
from PCSX-Redux and checks each of EVENT's triggers in the current area's
section against it, test by test, to show why the event didn't start.

The decompilation's C code names more flags than the disc's data. Its use of
them isn't read here: search the C code for event_flag_get and event_flag_set.
"""

from __future__ import annotations

import argparse
import re
import struct
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from retrosave.identify_disc import (
    DiscError,
    detect_format,
    find_file,
    list_directory,
    read_extent,
    read_primary_volume,
)

FLAG_COUNT = 1184
DONE_FLAG_BASE = 0xFB  # event n's done flag
STORY_FLAG_BASE = 0xC8  # a trigger's story id n is flag 0xC8 + n
TREASURE_FLAG_BASE = 0xA1
NO_ID = 0x3FF  # a packed 10-bit id of all ones names nothing

DECOMP_URL = "https://github.com/coalslav/hmbtn-decomp.git"
DECOMP_COMMIT = "a2dd23e4554154bb34a4c8a09d1a74b4039028dc"  # the commit games/harvest-moon-back-to-nature/README.md cites
DEFAULT_DECOMP = Path(__file__).resolve().parents[3] / "hmbtn-decomp"

SCRIPT_MEMBER = 12  # objcg\event_s.bin
SCRIPT_OFFSETS = "src/overlay/11_GF_FARM/event/event_script.c", "event_script_offsets"
SECTION_TABLE = "src/overlay/common/farm_section_table.h", "section_table"

STEP_SIZE = 16
STEP_END = 0xFF
STEP_EVENT_FLAG = 66
STEPS_TEST_VAR = {13, 14, 17, 87}
STEPS_SET_VAR = {19, 20, 88}
STEP_READ_VAR = 22
STEP_QUEUE_EVENT = 50  # starts the event its command names, unless x says it is a variable
FLAG_VAR_BIAS = 0x30
FLAG_VAR_FIRST = 0x31
FLAG_VAR_COUNT = 751
SLOT_MARKED = 0x4000  # the block entry that holds the script's steps
BLOCK_SLOTS = 24

TRIGGER_SIZE = 0x24
TRIGGER_SLOTS = 100
TRIGGER_END = 0xFFFF
TRIGGER_REPEATABLE = 0x8000  # the event starts without setting its done flag
TRIGGER_BOND_BELOW = 0x4000
TRIGGER_INVERT_RANGE = 0x0400
TRIGGER_OTHER_PLACE = 0x80000000
PLACE_ANY = 0x3F

AREA_HEAD_SIZE = 0x10
ZONE_SIZE = 0x2C
ZONE_COUNT = 50
ZONE_TREASURE = 48

SEASONS = ((0x40000000, "Spring"), (0x20000000, "Summer"), (0x10000000, "Fall"), (0x08000000, "Winter"))
WEEKDAYS = (
    (0x04000000, "Sun"), (0x02000000, "Mon"), (0x01000000, "Tue"), (0x00800000, "Wed"),
    (0x00400000, "Thu"), (0x00200000, "Fri"), (0x00100000, "Sat"),
)
WEATHERS = ((0x00080000, "sunny"), (0x00002000, "rain"), (0x00040000, "snow"),
            (0x00001000, "storm"), (0x00000800, "blizzard"))


class EventDataError(Exception):
    """The disc or the decompilation doesn't hold what the script expects."""


@dataclass(frozen=True)
class Step:
    index: int
    type: int
    command: int
    operand: int
    x: int
    y: int
    # The steps to go to when the handler returns 1 and otherwise (STEP_NEXT: the
    # next step), and the step's flags, whose bit 0 stops the script for the frame.
    next_done: int = 0xFF
    next_other: int = 0xFF
    flags: int = 0


@dataclass(frozen=True)
class Use:
    """One place that names a flag: what it does with it, and where."""

    action: str
    where: str


@dataclass(frozen=True)
class Trigger:
    event: int
    place: int
    var: int
    element: int
    low: int
    high: int
    window: int
    role: int
    bond_villager: int
    bond_amount: int
    need_set: tuple[int, ...]
    need_clear: tuple[int, ...]
    story_set: int | None
    story_clear: int | None
    flags: int
    availability: int
    mode: int
    mode_value: int

    @property
    def done_flag(self) -> int:
        return DONE_FLAG_BASE + self.event

    @property
    def repeatable(self) -> bool:
        return bool(self.flags & TRIGGER_REPEATABLE)

    def describe(self) -> str:
        """The trigger's conditions in a line, with the game's own numbers."""
        parts = []
        place = "any" if self.place == PLACE_ANY else str(self.place)
        if self.flags & TRIGGER_OTHER_PLACE:
            place += ", from another place"
        parts.append(f"place {place}")
        parts.append(f"mode {self.mode}" + (f" ({self.mode_value})" if self.mode in (3, 4) else ""))
        year_min, year_max, days, hours = unpack_window(self.window)
        if year_min is not None or year_max is not None:
            parts.append(f"year {_bound(year_min)} to {_bound(year_max)}, from 0")
        if days is not None:
            first, span = days[0] + 1, min(days[1], 29)
            parts.append(f"day {first} of the season, from 1" if span == 0
                         else f"days {first} to {first + span} of the season, from 1")
        if hours is not None:
            start, count = hours
            if count == 0:
                parts.append(f"at {start}:00")
            else:
                last = (start + min(count, 24) - 1) % 24
                parts.append(f"{start}:00 to {last}:59")
        for table, name in ((SEASONS, "season"), (WEEKDAYS, "weekday"), (WEATHERS, "weather")):
            names = [label for bit, label in table if self.flags & bit]
            if len(names) != len(table):
                parts.append(f"{name} {', '.join(names) or 'none'}")
        if self.bond_villager != 0xFF:
            sign = "at most" if self.flags & TRIGGER_BOND_BELOW else "at least"
            parts.append(f"villager {self.bond_villager}'s bond {sign} {self.bond_amount}")
        if self.var != 0xFF:
            invert = ", inverted" if self.flags & TRIGGER_INVERT_RANGE else ""
            parts.append(f"variable {self.var}[{self.element}] {self.low} to {self.high}{invert}")
        if self.need_set:
            parts.append("done " + ", ".join(f"{n:#x}" for n in self.need_set))
        if self.need_clear:
            parts.append("not done " + ", ".join(f"{n:#x}" for n in self.need_clear))
        if self.story_set is not None:
            parts.append(f"story flag {self.story_set:#x} set")
        if self.story_clear is not None:
            parts.append(f"story flag {self.story_clear:#x} clear")
        if self.availability != 0xFF:
            parts.append(f"condition {self.availability}")
        if self.repeatable:
            parts.append("repeatable: sets no done flag")
        return "; ".join(parts)


def _bound(value: int | None) -> str:
    return "any" if value is None else str(value)


def unpack_window(packed: int) -> tuple[int | None, int | None, tuple[int, int] | None, tuple[int, int] | None]:
    """The year range, the first day (from 0) and span, and the first hour and span.

    The window packs six 5-bit fields, from bit 25 down; 31 in a field matches
    anything. The year and day fields count from 1.
    """
    fields = [(packed >> shift) & 0x1F for shift in (25, 20, 15, 10, 5, 0)]
    any_value = 0x1F
    year_min = None if fields[0] == any_value else fields[0] - 1
    year_max = None if fields[1] == any_value else fields[1] - 1
    days = None if any_value in fields[2:4] else (fields[2] - 1, fields[3])
    hours = None if any_value in fields[4:6] else (fields[4], fields[5])
    return year_min, year_max, days, hours


def read_archive(image_path: Path) -> tuple[bytes, list[int]]:
    """A_FILE.BIN and the start of each member, from A_FILE.HDT, with the end last."""
    with image_path.open("rb") as image:
        fmt = detect_format(image, image_path.stat().st_size)
        _, root = read_primary_volume(image, fmt)
        records = list_directory(read_extent(image, fmt, root.extent, root.size))
        files = {}
        for name in ("A_FILE.BIN", "A_FILE.HDT"):
            record = find_file(records, name)
            if record is None:
                raise EventDataError(f"the disc has no {name}")
            files[name] = read_extent(image, fmt, record.extent, record.size)
    directory = files["A_FILE.HDT"]
    offsets = list(struct.unpack(f"<{len(directory) // 4}I", directory))
    if offsets[-1] != len(files["A_FILE.BIN"]):
        raise EventDataError("A_FILE.HDT doesn't end at the size of A_FILE.BIN")
    return files["A_FILE.BIN"], offsets


def find_decomp(given: Path | None, default: Path = DEFAULT_DECOMP) -> Path:
    """The decompilation's checkout: `given`, or the default beside the repository.

    A folder without the decompilation's event script raises an error that
    says how to clone it at the cited commit.
    """
    path = given if given is not None else default
    if not (path / SCRIPT_OFFSETS[0]).is_file():
        where = "the folder you gave" if given is not None else "the default folder"
        raise EventDataError(
            f"no checkout of the decompilation at {path} ({where}). Clone it at the cited commit:\n"
            f"  git clone {DECOMP_URL} \"{path}\"\n"
            f"  git -C \"{path}\" checkout {DECOMP_COMMIT}")
    return path


def decomp_commit(path: Path) -> str | None:
    """The commit that a checkout has checked out, or None when git can't tell."""
    try:
        result = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                                capture_output=True, text=True, check=False)
    except OSError:
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def check_decomp(given: Path | None) -> Path:
    """find_decomp, with a warning on stderr when the checkout isn't at the cited commit."""
    path = find_decomp(given)
    commit = decomp_commit(path)
    if commit is not None and commit != DECOMP_COMMIT:
        print(f"warning: {path} is at commit {commit[:12]}, not the cited {DECOMP_COMMIT[:12]}; "
              "its tables may not match the disc", file=sys.stderr)
    return path


def c_table(text: str, name: str) -> list[int]:
    """The hexadecimal numbers of the C array `name` in `text`."""
    match = re.search(re.escape(name) + r"\[\d*\]\s*=\s*\{(.*?)\};", text, re.S)
    if match is None:
        raise EventDataError(f"no array {name} in the C source")
    return [int(value, 16) for value in re.findall(r"0x[0-9A-Fa-f]+", match.group(1))]


def read_decomp_table(decomp: Path, table: tuple[str, str]) -> list[int]:
    path, name = table
    try:
        return c_table((decomp / path).read_text(encoding="utf-8"), name)
    except OSError as error:
        raise EventDataError(f"can't read {path} in the decompilation: {error}") from error


def script_steps(block: bytes) -> list[Step]:
    """The steps of one event script block, up to the end step.

    The block starts with a 2-byte header, the count of its entry offsets less
    one, 24 slot flags, then the entry offsets; the entries' data follows the
    offsets. The steps are the first entry whose slot flag has bit 14 set.
    """
    if len(block) < 4 + 2 * BLOCK_SLOTS:
        raise EventDataError("a script block is shorter than its header")
    _, last = struct.unpack_from("<Hh", block, 0)
    slots = struct.unpack_from(f"<{BLOCK_SLOTS}h", block, 4)
    offsets_at = 4 + 2 * BLOCK_SLOTS
    offsets = struct.unpack_from(f"<{last + 1}i", block, offsets_at)
    data_at = offsets_at + 4 * (last + 1)
    marked = next((i for i, flags in enumerate(slots) if flags & SLOT_MARKED), None)
    if marked is None or marked + 1 >= len(offsets):
        raise EventDataError("a script block has no step entry")
    data = block[data_at + offsets[marked]: data_at + offsets[marked + 1]]
    steps = []
    for index in range(len(data) // STEP_SIZE):
        kind, done, other, flags, command, operand, x, y = struct.unpack_from(
            "<BBBBhhii", data, index * STEP_SIZE)
        if kind == STEP_END:
            break
        steps.append(Step(index, kind, command, operand, x, y, done, other, flags))
    return steps


def flag_variable(index: int) -> int | None:
    """The flag that a script variable index names, if it names one."""
    index &= 0xFFFF
    if FLAG_VAR_FIRST <= index < FLAG_VAR_FIRST + FLAG_VAR_COUNT:
        return index - FLAG_VAR_BIAS
    return None


def step_flag_uses(step: Step) -> list[tuple[int, str]]:
    """The flags a step names, each with what the step does with it."""
    if step.type == STEP_QUEUE_EVENT and step.x == 0:
        return [(DONE_FLAG_BASE + (step.command & NO_ID), "is the done flag of the event started by")]
    if step.type == STEP_EVENT_FLAG:
        if step.command == 0:
            return [(step.x & 0xFFFF, "sets" if step.operand else "clears")]
        return [(step.x & 0xFFFF, "tests")]
    flag = flag_variable(step.command)
    if flag is None:
        return []
    if step.type in STEPS_TEST_VAR:
        return [(flag, "tests")]
    if step.type in STEPS_SET_VAR:
        if step.type == 19:
            return [(flag, "sets" if step.x else "clears")]
        return [(flag, "sets or clears")]
    if step.type == STEP_READ_VAR:
        return [(flag, "reads")]
    return []


def _packed_ids(packed: int, count: int, base: int) -> tuple[int, ...]:
    ids = ((packed >> (10 * i)) & NO_ID for i in range(count))
    return tuple(base + value for value in ids if value != NO_ID)


def trigger_entries(table: bytes) -> list[Trigger]:
    """A section's trigger entries, up to the end marker."""
    triggers = []
    for slot in range(TRIGGER_SLOTS):
        entry = table[slot * TRIGGER_SIZE:(slot + 1) * TRIGGER_SIZE]
        if len(entry) < TRIGGER_SIZE or struct.unpack_from("<H", entry)[0] == TRIGGER_END:
            break
        (ident, var, element, low, high, window, role, bond_villager, bond_amount,
         need, clear, story, flags, _, availability, mode, mode_value) = struct.unpack(
            "<HBBHHIBBHIIIIBBBB", entry)
        triggers.append(Trigger(
            event=ident & NO_ID, place=ident >> 10, var=var, element=element, low=low, high=high,
            window=window, role=role, bond_villager=bond_villager, bond_amount=bond_amount,
            need_set=_packed_ids(need, 3, DONE_FLAG_BASE),
            need_clear=_packed_ids(clear, 3, DONE_FLAG_BASE),
            story_set=None if story & NO_ID == NO_ID else STORY_FLAG_BASE + (story & NO_ID),
            story_clear=None if (story >> 10) & NO_ID == NO_ID
            else STORY_FLAG_BASE + ((story >> 10) & NO_ID),
            flags=flags, availability=availability, mode=mode, mode_value=mode_value,
        ))
    return triggers


def treasure_zones(area: bytes) -> list[tuple[int, int, int]]:
    """Each treasure zone of an area's data: its index, its flag, and its item."""
    found = []
    for index in range(ZONE_COUNT):
        at = AREA_HEAD_SIZE + index * ZONE_SIZE
        if at + 8 > len(area):
            break
        _, kind, item, story = struct.unpack_from("<HHhH", area, at)
        if kind == ZONE_TREASURE and story != 0xFFFF:
            found.append((index, TREASURE_FLAG_BASE + story, item))
    return found


@dataclass
class Report:
    uses: dict[int, list[Use]]
    triggers: dict[int, list[tuple[int, Trigger]]]
    scripts: int
    sections: int


def scan(archive: bytes, members: list[int], script_offsets: list[int], sections: list[int]) -> Report:
    """Every flag that the scripts, trigger tables, and treasure zones name."""
    uses: dict[int, list[Use]] = defaultdict(list)
    scripts = 0
    base = members[SCRIPT_MEMBER]
    for script, (start, end) in enumerate(zip(script_offsets, script_offsets[1:])):
        if end <= start:
            continue
        scripts += 1
        for step in script_steps(archive[base + start: base + end]):
            for flag, action in step_flag_uses(step):
                uses[flag].append(Use(action, f"script {script} step {step.index}"))
    triggers: dict[int, list[tuple[int, Trigger]]] = defaultdict(list)
    count = (len(sections) - 1) // 4
    for section in range(count):
        row = sections[section * 4: section * 4 + 5]
        for index, flag, item in treasure_zones(archive[row[0]: row[1]]):
            uses[flag].append(Use(f"set by picking up item {item:#x}", f"section {section} zone {index}"))
        for trigger in trigger_entries(archive[row[2]: row[3]]):
            triggers[trigger.event].append((section, trigger))
    for event, entries in triggers.items():
        seen: set[tuple[str, int]] = set()
        for section, trigger in entries:
            where = f"event {event}'s trigger"
            names = [("needs set", n) for n in trigger.need_set]
            names += [("needs clear", n) for n in trigger.need_clear]
            if trigger.story_set is not None:
                names.append(("needs set", trigger.story_set))
            if trigger.story_clear is not None:
                names.append(("needs clear", trigger.story_clear))
            for action, flag in names:
                if (action, flag) not in seen:
                    seen.add((action, flag))
                    uses[flag].append(Use(action, where))
        done = DONE_FLAG_BASE + event
        if any(not trigger.repeatable for _, trigger in entries):
            uses[done].append(Use("is the done flag of", f"event {event}, which a trigger starts"))
        else:
            uses[done].append(Use("is left alone by", f"event {event}, whose triggers are repeatable"))
    return Report(dict(uses), dict(triggers), scripts, count)


def format_flags(report: Report, wanted: list[int] | None = None) -> list[str]:
    lines = []
    flags = wanted if wanted is not None else sorted(report.uses)
    for flag in flags:
        uses = report.uses.get(flag, [])
        if not uses:
            lines.append(f"{flag:#05x}: named by nothing on the disc")
            continue
        grouped: dict[str, list[str]] = defaultdict(list)
        for use in uses:
            grouped[use.action].append(use.where)
        parts = [f"{action} {_summarize(where)}" for action, where in grouped.items()]
        lines.append(f"{flag:#05x}: " + "; ".join(parts))
    if wanted is None:
        unnamed = [flag for flag in range(FLAG_COUNT) if flag not in report.uses]
        lines.append(f"named by nothing on the disc: {len(unnamed)} flags, {_ranges(unnamed)}")
    return lines


def _summarize(places: list[str], limit: int = 6) -> str:
    unique = list(dict.fromkeys(places))
    text = ", ".join(unique[:limit])
    return text + (f", and {len(unique) - limit} more" if len(unique) > limit else "")


def _ranges(values: list[int], number=lambda value: f"{value:#x}") -> str:
    spans = []
    for value in values:
        if spans and spans[-1][1] == value - 1:
            spans[-1][1] = value
        else:
            spans.append([value, value])
    return ", ".join(number(a) if a == b else f"{number(a)} to {number(b)}" for a, b in spans)


def format_events(report: Report) -> list[str]:
    lines = []
    for event in sorted(report.triggers):
        lines.append(f"event {event}, done flag {DONE_FLAG_BASE + event:#x}:")
        described: dict[str, list[int]] = defaultdict(list)
        for section, trigger in report.triggers[event]:
            described[trigger.describe()].append(section)
        for text, sections in described.items():
            lines.append(f"  sections {_ranges(sorted(set(sections)), str)}: {text}")
    return lines


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="List what Harvest Moon: Back to Nature's disc does with each event flag."
    )
    parser.add_argument("disc", type=Path, help="the disc image, SLUS-01115")
    parser.add_argument("--decomp", type=Path,
                        help="a checkout of coalslav/hmbtn-decomp; ..\\hmbtn-decomp beside the repository by default")
    parser.add_argument("--events", action="store_true", help="list each event's triggers instead")
    parser.add_argument("--flag", type=lambda text: int(text, 0), action="append",
                        help="list only this flag; repeat for more")
    parser.add_argument("--why", type=lambda text: int(text, 0), metavar="EVENT",
                        help="check EVENT's triggers in the current area against RAM from PCSX-Redux")
    return parser


def format_why(report: Report, event: int, ram: bytes) -> list[str]:
    """Each of `event`'s triggers in the current area's section, checked against `ram`."""
    from retrosave.trigger_check import AREA, RAM_BASE, explain, format_checks, read_live_state

    section = struct.unpack_from("<i", ram, AREA - RAM_BASE + 4)[0]
    state = read_live_state(ram)
    entries = [trigger for where, trigger in report.triggers.get(event, []) if where == section]
    lines = [f"event {event} in section {section}, place {state.location}:"]
    if not entries:
        others = sorted({where for where, _ in report.triggers.get(event, [])})
        lines.append("  no trigger here; sections with one: "
                     + (", ".join(str(where) for where in others) or "none"))
        return lines
    for number, trigger in enumerate(entries, 1):
        lines.append(f"trigger {number}: {trigger.describe()}")
        lines.extend(format_checks(explain(trigger, state)))
    return lines


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        decomp = check_decomp(args.decomp)
        archive, members = read_archive(args.disc)
        report = scan(archive, members, read_decomp_table(decomp, SCRIPT_OFFSETS),
                      read_decomp_table(decomp, SECTION_TABLE))
    except (DiscError, EventDataError, OSError, struct.error) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.why is not None:
        from retrosave.emulator_link import LinkError, ReduxClient
        try:
            ram = ReduxClient().read_ram()
        except (LinkError, OSError) as error:
            print(f"error: can't read RAM from PCSX-Redux: {error}", file=sys.stderr)
            return 1
        print("\n".join(format_why(report, args.why, ram)))
        return 0
    print(f"scripts: {report.scripts}, sections: {report.sections}, events with triggers: {len(report.triggers)}")
    lines = format_events(report) if args.events else format_flags(report, args.flag)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
