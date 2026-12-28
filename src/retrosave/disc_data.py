"""Read Harvest Moon: Back to Nature's event scripts and areas from the disc.

Usage:
    disc-data DISC [--decomp DECOMP] script N [N ...] [--steps FROM:TO] [--text]
    disc-data DISC [--decomp DECOMP] uses HANDLER [--command N] [--operand N]
    disc-data DISC [--decomp DECOMP] zones KIND [--section N ...]
    disc-data DISC [--decomp DECOMP] path FROM TO [--season S] [--house N] [--coop N] [--barn N] [--greenhouse N]

Like event-flags, it reads the archive A_FILE.BIN from the disc image DISC and
the tables it needs from a checkout of the coalslav/hmbtn-decomp decompilation
at DECOMP, by default ../hmbtn-decomp beside the repository, which matches the
North American release, SLUS-01115, only:

- script prints each step of event scripts N, with its handler's name from the
  decompilation's event_script_handlers table, where the step goes next, and
  the flags it names. A step of type 81, event_cmd_dispatch, also names its
  command from the EventCommand list in event_commands.h. With --text, each step
  that shows a message is followed by the message's text, which is the game's
  own: use it to work out what a scene shows, and never commit it.
- uses lists the steps of every script whose handler is HANDLER, given by
  index or by name, such as 94 or event_cmd_is_birthday.
- zones lists the zones of a kind in every section's area data, given by the
  decompilation's name, as `route zones` prints it, such as treasure, by
  number, or as exit. Sections whose zone reads the same are listed together.
- path finds the shortest chain of exit zones from section FROM to an area
  with the place of section TO, the way the game picks the section that an
  exit leads to.

A section's area data starts with the block that the game copies into RAM when
the farmer enters the area, which area_zones reads from RAM. A section's
number is its scene, and an exit zone's kind is the section it leads to.
"""

from __future__ import annotations

import argparse
import re
import struct
import sys
from collections import defaultdict, deque
from dataclasses import dataclass
from pathlib import Path

from retrosave.area_zones import ZONE_KINDS, Area, Zone, describe_zone, parse_area
from retrosave.event_flags import (
    SCRIPT_MEMBER,
    SCRIPT_OFFSETS,
    SECTION_TABLE,
    EventDataError,
    Step,
    check_decomp,
    _ranges,
    read_archive,
    read_decomp_table,
    script_steps,
    step_flag_uses,
)
from retrosave.identify_disc import DiscError

HANDLERS = "src/overlay/11_GF_FARM/event/event_script.c", "event_script_handlers"
COMMANDS = "src/overlay/11_GF_FARM/event/event_commands.h", "EventCommand"
STEP_DISPATCH = 81
STEP_NEXT = 0xFF
STEP_STOP = 0x01

# A message step's command is its channel, and its operand the message's number,
# unless its y says that the number is in a script variable. Each channel has an
# archive member, whose records hold a picture and, at its end, the text
# (menu_window_values and menu_load_result in main/ui/menu_window.c).
STEP_MESSAGE = 2
MESSAGE_MEMBERS = (2, 3, 4, 5, 6)
MESSAGE_SIZE = 0x2000
MESSAGE_TEXT_AT = 0x1800
TEXT_END = 0xFFFF
TEXT_LINE = 0xFFFE
TEXT_CHOICES = {0xFFA: 2, 0xFF9: 3, 0xFF8: 4}
TEXT_PAGE = 0xFFB
TEXT_INSERT = 0x4000
TEXT_SYMBOLS = {
    0x50: "'t", 0x51: "'s", 0x52: "'l", 0x53: "'d", 0x54: "'m", 0x55: "'r", 0x56: "'v",
    0x62: "?", 0x63: "!", 0x65: "*", 0x66: ":", 0x69: "-", 0x6A: "(", 0x6B: ")", 0x6C: ".",
    0x71: "/", 0x7F: "...", 0x8C: ",", 0x8D: "'", 0x8E: '"', 0xFFD: " ",
}

# scene_resolve_selection and farm_layout_index in the decompilation's
# world/scene.c: the sections an exit's kind leaves to the game to pick.
FARM_SELECTION = 0
HOUSE_BASE, BARN_BASE, COOP_BASE = 0x50, 0x60, 0x70
HOUSE_LEVEL_OFFSETS = (0, 8, 16, 0)
BARN_LAYOUT_OFFSETS = (0, 4, 8, 12)
COOP_LAYOUT_OFFSETS = (0, 4, 8, 0)
GREENHOUSE_LEVEL_OFFSETS = (0, 4)
# The selections that the game remaps on some days or in the mines, which path
# doesn't follow: see Levels.resolve.
FESTIVAL_SELECTIONS = range(0x34, 0x38)
SEASONS = ("spring", "summer", "fall", "winter")


def c_names(text: str, name: str) -> list[str]:
    """The names listed in the C array or enum `name` in `text`, in order, without comments."""
    match = re.search(r"\b" + re.escape(name) + r"\b[^{;]*\{(.*?)\};", text, re.S)
    if match is None:
        raise EventDataError(f"no list {name} in the C source")
    body = re.sub(r"/\*.*?\*/|//[^\n]*", "", match.group(1), flags=re.S)
    return [item.strip() for item in body.split(",") if item.strip()]


def c_enum(text: str, name: str) -> dict[int, str]:
    """The values of the C enum `name` in `text`, each given its own value."""
    values = {}
    for item in c_names(text, "enum " + name):
        label, _, value = item.partition("=")
        if not value:
            raise EventDataError(f"enum {name} has a member without a value: {label.strip()}")
        values[int(value.strip(), 0)] = label.strip()
    return values


def _read_source(decomp: Path, path: str) -> str:
    try:
        return (decomp / path).read_text(encoding="utf-8")
    except OSError as error:
        raise EventDataError(f"can't read {path} in the decompilation: {error}") from error


@dataclass
class DiscData:
    archive: bytes
    members: list[int]
    script_offsets: list[int]
    sections: list[int]
    handlers: list[str]
    commands: dict[int, str]

    @classmethod
    def load(cls, disc: Path, decomp: Path) -> DiscData:
        archive, members = read_archive(disc)
        return cls(
            archive, members,
            read_decomp_table(decomp, SCRIPT_OFFSETS),
            read_decomp_table(decomp, SECTION_TABLE),
            c_names(_read_source(decomp, HANDLERS[0]), HANDLERS[1]),
            c_enum(_read_source(decomp, COMMANDS[0]), COMMANDS[1]),
        )

    @property
    def script_count(self) -> int:
        return len(self.script_offsets) - 1

    def script(self, number: int) -> list[Step]:
        if not 0 <= number < self.script_count:
            raise EventDataError(f"no script {number}: the scripts are 0 to {self.script_count - 1}")
        start, end = self.script_offsets[number], self.script_offsets[number + 1]
        if end <= start:
            return []
        base = self.members[SCRIPT_MEMBER]
        return script_steps(self.archive[base + start: base + end])

    def message(self, channel: int, number: int) -> str:
        """The text of a channel's message, or a note when the disc has none."""
        member = MESSAGE_MEMBERS[channel] if 0 <= channel < len(MESSAGE_MEMBERS) else MESSAGE_MEMBERS[0]
        start, end = self.members[member], self.members[member + 1]
        at = start + number * MESSAGE_SIZE
        if number < 0 or at + MESSAGE_SIZE > end:
            return f"(no message {number} on channel {channel})"
        return decode_text(self.archive[at + MESSAGE_TEXT_AT: at + MESSAGE_SIZE])

    @property
    def section_count(self) -> int:
        return (len(self.sections) - 1) // 4

    def area(self, section: int) -> Area:
        if not 0 <= section < self.section_count:
            raise EventDataError(f"no section {section}: the sections are 0 to {self.section_count - 1}")
        start, end = self.sections[section * 4], self.sections[section * 4 + 1]
        return parse_area(self.archive[start:end], address=section, check_pointer=False)

    def handler_index(self, key: str) -> int:
        if key.isdigit():
            index = int(key)
            if index >= len(self.handlers):
                raise EventDataError(f"no handler {index}: the handlers are 0 to {len(self.handlers) - 1}")
            return index
        if key in self.handlers:
            return self.handlers.index(key)
        close = [name for name in self.handlers if key in name]
        hint = f"; names that contain it: {', '.join(close)}" if close else ""
        raise EventDataError(f"no handler named {key}{hint}")

    def handler_name(self, kind: int) -> str:
        return self.handlers[kind] if kind < len(self.handlers) else f"handler_{kind}"


def decode_text(raw: bytes) -> str:
    """A message's text: 16-bit glyphs and control codes, up to its end code.

    Pages are separated by a blank line, a choice is marked with the count of
    its rows, a name or number that the game fills in is written <0xNNN>, and
    the codes for portraits, waits, and sound are left out.
    """
    out = []
    for (code,) in struct.iter_unpack("<H", raw[: len(raw) // 2 * 2]):
        if code == TEXT_END:
            break
        if code < 26:
            out.append(chr(ord("A") + code))
        elif 0x20 <= code < 0x20 + 26:
            out.append(chr(ord("a") + code - 0x20))
        elif 0x40 <= code < 0x4A:
            out.append(chr(ord("0") + code - 0x40))
        elif code in TEXT_SYMBOLS:
            out.append(TEXT_SYMBOLS[code])
        elif code == TEXT_LINE:
            out.append("\n")
        elif code == TEXT_PAGE:
            out.append("\n\n")
        elif code in TEXT_CHOICES:
            out.append(f"[choice of {TEXT_CHOICES[code]}]")
        elif code & 0xF000 == TEXT_INSERT:
            out.append(f"<{code & 0xFFF:#x}>")
        elif code < 0xE00:
            out.append(f"{{{code:x}}}")
    return re.sub(r"\n{3,}", "\n\n", "".join(out)).strip()


def step_message(step: Step) -> tuple[int, int] | None:
    """The channel and number of the message that a step shows, when the step itself gives them."""
    if step.type != STEP_MESSAGE or step.y != 0:
        return None
    return step.command, step.operand


def _target(value: int) -> str:
    return "next" if value == STEP_NEXT else str(value)


def describe_step(data: DiscData, step: Step) -> str:
    text = (f"{step.index:3}  {step.type:3} {data.handler_name(step.type)}"
            f"  cmd {step.command:#x} op {step.operand:#x} x {step.x:#x} y {step.y:#x}")
    if step.next_done != STEP_NEXT or step.next_other != STEP_NEXT:
        text += f"  done->{_target(step.next_done)} else->{_target(step.next_other)}"
    if step.flags & STEP_STOP:
        text += "  stop"
    if step.type == STEP_DISPATCH:
        text += f"  [{data.commands.get(step.command, f'command {step.command}')}]"
    uses = step_flag_uses(step)
    if uses:
        text += "  (" + "; ".join(f"{action} flag {flag:#x}" for flag, action in uses) + ")"
    return text


def format_scripts(data: DiscData, numbers: list[int], first: int = 0, last: int | None = None,
                   text: bool = False) -> list[str]:
    lines = []
    for number in numbers:
        steps = data.script(number)
        lines.append(f"script {number}: {len(steps)} steps")
        for step in steps[first:last]:
            lines.append("  " + describe_step(data, step))
            message = step_message(step) if text else None
            if message is not None:
                lines += ["        | " + line for line in data.message(*message).splitlines()]
    return lines


def find_uses(data: DiscData, handler: int, command: int | None = None,
              operand: int | None = None) -> list[tuple[int, Step]]:
    found = []
    for number in range(data.script_count):
        for step in data.script(number):
            if step.type != handler:
                continue
            if command is not None and step.command != command:
                continue
            if operand is not None and step.operand != operand:
                continue
            found.append((number, step))
    return found


def format_uses(data: DiscData, uses: list[tuple[int, Step]]) -> list[str]:
    scripts = sorted({number for number, _ in uses})
    lines = [f"script {number} step {describe_step(data, step).lstrip()}" for number, step in uses]
    lines.append(f"{len(uses)} steps in {len(scripts)} scripts")
    return lines


def zone_kind(key: str) -> int | str:
    """A zone kind's number from its name or number, or 'exit' for every exit."""
    if key == "exit":
        return key
    try:
        return int(key, 0)
    except ValueError:
        pass
    for number, name in ZONE_KINDS.items():
        if name == key:
            return number
    raise EventDataError(f"no zone kind named {key}; the names are {', '.join(sorted(ZONE_KINDS.values()))}")


def _matches(zone: Zone, kind: int | str) -> bool:
    if kind == "exit":
        return zone.is_exit
    # An exit's kind is the section it leads to, not a zone kind.
    return not zone.is_exit and zone.kind == kind


def format_zones(data: DiscData, kind: int | str, sections: list[int] | None = None) -> list[str]:
    """Each matching zone, with the sections where it reads the same."""
    grouped: dict[tuple[str, str], list[int]] = defaultdict(list)
    for section in sections if sections is not None else range(data.section_count):
        area = data.area(section)
        place = f"place {area.map}/{area.location:#x}"
        for zone in area.zones:
            if _matches(zone, kind):
                grouped[(place, describe_zone(zone))].append(section)
    lines = [f"sections {_ranges(found, str)} ({place}): {text}"
             for (place, text), found in sorted(grouped.items(), key=lambda item: item[1][0])]
    lines.append(f"{sum(len(found) for found in grouped.values())} zones in "
                 f"{len({s for found in grouped.values() for s in found})} sections")
    return lines


@dataclass(frozen=True)
class Levels:
    """The season and the buildings' levels that pick the section an exit leads to."""

    season: int = 0
    house: int = 0
    coop: int = 0
    barn: int = 0
    greenhouse: int = 0

    def farm_layout(self) -> int:
        """farm_layout_index: the farm's section, which the buildings' levels choose."""
        total = 0
        if self.house == 0:
            total = HOUSE_LEVEL_OFFSETS[0] + COOP_LAYOUT_OFFSETS[0 if self.coop == 0 else 1]
        if self.house == 1:
            total = HOUSE_LEVEL_OFFSETS[1] + BARN_LAYOUT_OFFSETS[0 if self.barn == 0 else 1]
        if self.house == 2:
            total = HOUSE_LEVEL_OFFSETS[2] + GREENHOUSE_LEVEL_OFFSETS[self.greenhouse]
        return total + self.season

    def resolve(self, selection: int) -> int:
        """scene_resolve_selection, without the remaps that depend on the day or the mines.

        On a festival day, the game can send selections 0x34 to 0x37 elsewhere,
        and in the mines, event flags change where an exit leads; neither is
        followed here, nor event script 0x12D's own section.
        """
        if selection == FARM_SELECTION:
            selection = self.farm_layout()
        if selection == HOUSE_BASE:
            selection = HOUSE_BASE + self.house * 4 + self.season
        if selection == COOP_BASE:
            selection = COOP_BASE + self.coop * 4 + self.season
        if selection == BARN_BASE:
            selection = BARN_BASE + self.barn * 4 + self.season
        return selection


@dataclass(frozen=True)
class Hop:
    section: int
    zone: Zone
    to: int


def find_path(data: DiscData, start: int, goal: int, levels: Levels) -> list[Hop] | None:
    """The shortest chain of exits from section `start` to an area with `goal`'s place."""
    goal_area = data.area(goal)
    goal_place = (goal_area.map, goal_area.location)
    came: dict[int, Hop | None] = {start: None}
    queue = deque([start])
    while queue:
        section = queue.popleft()
        area = data.area(section)
        if (area.map, area.location) == goal_place:
            hops = []
            while came[section] is not None:
                hop = came[section]
                hops.append(hop)
                section = hop.section
            return hops[::-1]
        for zone in area.zones:
            if not zone.is_exit:
                continue
            to = levels.resolve(zone.kind)
            if to in came or not 0 <= to < data.section_count:
                continue
            came[to] = Hop(section, zone, to)
            queue.append(to)
    return None


def format_path(data: DiscData, start: int, goal: int, levels: Levels) -> list[str]:
    hops = find_path(data, start, goal, levels)
    area = data.area(goal)
    lines = [f"from section {start} to place {area.map}/{area.location:#x}, in {SEASONS[levels.season]}, "
             f"house {levels.house}, coop {levels.coop}, barn {levels.barn}, greenhouse {levels.greenhouse}:"]
    if hops is None:
        lines.append("  no chain of exits leads there")
        return lines
    if not hops:
        lines.append(f"  section {start} is already there")
    for hop in hops:
        lines.append(f"  section {hop.section}: {describe_zone(hop.zone)} -> section {hop.to}")
    remapped = [hop for hop in hops if hop.to in FESTIVAL_SELECTIONS]
    if remapped:
        lines.append("  on a festival day, the game may send section "
                     + ", ".join(str(hop.to) for hop in remapped) + "'s exit elsewhere")
    return lines


def _number(text: str) -> int:
    return int(text, 0)


def _span(text: str) -> tuple[int, int | None]:
    first, _, last = text.partition(":")
    return int(first or 0), int(last) if last else None


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read Harvest Moon: Back to Nature's event scripts and areas from the disc."
    )
    parser.add_argument("disc", type=Path, help="the disc image, SLUS-01115")
    parser.add_argument("--decomp", type=Path,
                        help="a checkout of coalslav/hmbtn-decomp; ..\\hmbtn-decomp beside the repository by default")
    commands = parser.add_subparsers(dest="action", required=True)

    script = commands.add_parser("script", help="print the steps of event scripts")
    script.add_argument("numbers", type=_number, nargs="+", metavar="N")
    script.add_argument("--steps", type=_span, default=(0, None), metavar="FROM:TO",
                        help="print only steps FROM to TO - 1, such as 10:20")
    script.add_argument("--text", action="store_true",
                        help="print the text of each message that a step shows; never commit it")

    uses = commands.add_parser("uses", help="list the steps that use a handler")
    uses.add_argument("handler", help="the handler's index or name, such as 94 or event_cmd_is_birthday")
    uses.add_argument("--command", type=_number, help="only steps with this command")
    uses.add_argument("--operand", type=_number, help="only steps with this operand")

    zones = commands.add_parser("zones", help="list the zones of a kind in every section")
    zones.add_argument("kind", help="a kind's name, such as treasure, its number, or exit")
    zones.add_argument("--section", type=_number, action="append",
                       help="only this section; repeat for more")

    path = commands.add_parser("path", help="find a chain of exits between two areas")
    path.add_argument("start", type=_number, metavar="FROM", help="the section to start in")
    path.add_argument("goal", type=_number, metavar="TO", help="a section with the place to reach")
    path.add_argument("--season", type=_number, choices=range(4),
                      help="0 spring to 3 winter; by default FROM's number modulo 4")
    for building, top in (("house", 2), ("coop", 2), ("barn", 2), ("greenhouse", 1)):
        path.add_argument(f"--{building}", type=_number, default=0, choices=range(top + 1),
                          help=f"the {building}'s level, 0 by default")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        data = DiscData.load(args.disc, check_decomp(args.decomp))
        if args.action == "script":
            lines = format_scripts(data, args.numbers, *args.steps, text=args.text)
        elif args.action == "uses":
            lines = format_uses(data, find_uses(data, data.handler_index(args.handler),
                                                args.command, args.operand))
        elif args.action == "zones":
            lines = format_zones(data, zone_kind(args.kind), args.section)
        else:
            season = args.start % 4 if args.season is None else args.season
            levels = Levels(season, args.house, args.coop, args.barn, args.greenhouse)
            lines = format_path(data, args.start, args.goal, levels)
    except (DiscError, EventDataError, OSError, struct.error) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
