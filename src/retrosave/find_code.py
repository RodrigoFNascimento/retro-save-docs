"""List the instructions in a disc's program files that read or write chosen save bytes.

Usage:
    find-code SOURCE --game GAME TARGET [TARGET ...] [--near N] [--files] [--pointers DUMP]

SOURCE is a disc image, or a dump of main RAM, which holds the program files
that were loaded when it was made. A TARGET is a save offset such as
0x2BC:0x38 for Suikoden, or one of card-fields' fields for Harvest Moon.

The script traces each register back, over the whole routine, to an address
that the code builds from constants, or to a pointer that some program file
sets to the game's copy of the save. Each line gives the file, the
instruction's offset in it and its address in RAM where that is known, the
instruction, and the save bytes. "indexed from" means that the code adds an
unknown index to that address, so it may reach the bytes after it; --near sets
how far before the bytes such an address can be. "pass" means that a call gets
the address as an argument, and what the routine does with it isn't followed.

--pointers also takes every pointer to the save's copy that a dump of main RAM
holds. A program can set one in a way that the search on the disc misses, such
as through a structure.

No result isn't proof that nothing uses the bytes: a routine that gets a
pointer from its caller, or from a structure, isn't traced past that. Watch
the bytes while the game runs too, with watch-code.
"""

from __future__ import annotations

import argparse
import struct
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from retrosave.card_fields import RAM_REGIONS, FieldError
from retrosave.emulator_link import RAM_BASE, RAM_SIZE
from retrosave.identify_disc import (
    DiscError,
    detect_format,
    find_file,
    list_directory,
    read_extent,
    read_primary_volume,
)
from retrosave.mips_trace import Program, Reach, Tracer, find_gp, gp_spots, highs_for, infer_base, lui_spots
from retrosave.probe_save import GAMES as SAVE_COPIES
from retrosave.save_targets import GAMES, Labels, Target, TargetError, find_targets

EXE_MAGIC = b"PS-X EXE"
EXE_HEADER = 0x800
ARCHIVE = ("A_FILE.BIN", "A_FILE.HDT")  # Harvest Moon's program and data files, and their offsets
NEAR = 0x40
# Files whose address in RAM is known: Suikoden's area files and army battles
# (E010 and E017 in its evidence log). The others' is worked out from their calls.
KNOWN_BASES = {"suikoden": (("V", "WAR_"), 0x80010000)}


@dataclass(frozen=True)
class Use:
    program: str
    base: int | None
    reach: Reach
    label: str
    within: bool = True  # False when an index starts before the bytes


def save_regions(game: str) -> list[tuple[int, int]]:
    """The RAM that holds the game's copy of the save, as (start, end)."""
    if game in SAVE_COPIES:
        copy = SAVE_COPIES[game]
        return [(copy.address, copy.address + copy.size)]
    return [(address, address + size) for _, address, size in RAM_REGIONS]


def executable(name: str, data: bytes) -> Program:
    """A PS-X EXE file's code, at the address that its header gives."""
    return Program(name, data[EXE_HEADER:], struct.unpack_from("<I", data, 0x18)[0], executable=True)


def disc_programs(path: Path) -> Iterator[Program]:
    """Every file on the disc that can hold code: executables and .BIN files, each
    member of an archive on its own."""
    with path.open("rb") as image:
        fmt = detect_format(image, path.stat().st_size)
        _, root = read_primary_volume(image, fmt)

        def walk(record) -> Iterator[Program]:
            entries = list_directory(read_extent(image, fmt, record.extent, record.size))
            directory = find_file(entries, ARCHIVE[1])
            for entry in entries:
                name = entry.name.split(";")[0]
                if name in ("", ".", ".."):
                    continue
                if entry.is_directory:
                    yield from walk(entry)
                    continue
                is_exe = read_extent(image, fmt, entry.extent, min(entry.size, 8)) == EXE_MAGIC
                if not is_exe and not name.upper().endswith(".BIN"):
                    continue
                data = read_extent(image, fmt, entry.extent, entry.size)
                if is_exe:
                    yield executable(name, data)
                elif name == ARCHIVE[0] and directory:
                    table = read_extent(image, fmt, directory.extent, directory.size)
                    offsets = struct.unpack(f"<{len(table) // 4}I", table[: len(table) // 4 * 4])
                    for number, (start, end) in enumerate(zip(offsets, offsets[1:])):
                        yield Program(f"{name}[{number}]", data[start:end])
                else:
                    yield Program(name, data)

        yield from walk(root)


def read_programs(path: Path) -> list[Program]:
    if path.stat().st_size == RAM_SIZE:
        return [Program(path.name, path.read_bytes(), RAM_BASE, executable=True)]
    return list(disc_programs(path))


def with_base(program: Program, game: str) -> Program:
    """The program with the address it runs at, if that is known or can be worked out."""
    if program.base is not None:
        return program
    prefixes, base = KNOWN_BASES.get(game, ((), None))
    if not program.name.startswith(tuple(prefixes)):
        base = infer_base(program.data)
    return Program(program.name, program.data, base)


def find_pointers(programs: list[Program], regions: list[tuple[int, int]],
                  gp: int | None) -> dict[str, dict[int, int]]:
    """Where each program stores a pointer to the save's copy: address, and what it holds.

    A pointer that an executable sets counts for every program. One that
    another file sets counts for that file, since others can use its memory.
    """
    highs = set().union(*(highs_for(start, end) for start, end in regions))
    shared: dict[int, int] = {}
    found: dict[str, dict[int, int]] = {}
    for program in programs:
        cells: dict[int, int] = {}
        mixed: set[int] = set()

        def emit(index, name, address, width, store, value) -> None:
            if name != "sw" or address[0] != "c" or not value or value[0] != "c":
                return
            if not RAM_BASE <= address[1] < RAM_BASE + RAM_SIZE:
                return
            if any(start <= value[1] < end for start, end in regions):
                if cells.setdefault(address[1], value[1]) != value[1]:
                    mixed.add(address[1])

        spots = lui_spots(program.data, highs)
        if spots:
            Tracer(program, gp=gp).trace(spots, emit)
        for address in mixed:
            del cells[address]
        found[program.name] = cells
        if program.executable:
            shared |= cells
    return {name: shared | cells for name, cells in found.items()}


def dump_pointers(ram: bytes, regions: list[tuple[int, int]]) -> dict[int, int]:
    """Every word in a RAM dump, outside the save's copy, that holds an address in the copy."""
    found = {}
    for index, value in enumerate(memoryview(ram).cast("I")):
        address = RAM_BASE + index * 4
        if value >> 24 == 0x80 and any(start <= value < end for start, end in regions):
            if not any(start <= address < end for start, end in regions):
                found[address] = value
    return found


def find_uses(program: Program, cells: dict[int, int], labels: Labels, regions: list[tuple[int, int]],
              gp: int | None, near: int = NEAR) -> list[Use]:
    """Every instruction of a program that reaches the labelled bytes."""
    highs = set().union(*(highs_for(start, end) for start, end in regions),
                        *(highs_for(cell, cell + 4) for cell in cells))
    spots = lui_spots(program.data, highs)
    if gp is not None:
        spots += gp_spots(program.data, gp, cells)
    if not spots:
        return []
    uses: dict[Reach, Use] = {}

    def emit(index, name, address, width, store, value) -> None:
        kind, at = address
        if name in ("lwl", "lwr", "swl", "swr"):
            at -= at % 4
        indexed = kind == "i"
        label = labels.find(at, width)
        within = label is not None
        if label is None and indexed and any(start <= at < end for start, end in regions):
            label = labels.find(at, near)
        if label is not None:
            reach = Reach(index * 4, name, at, width, indexed, store)
            uses[reach] = Use(program.name, program.base, reach, label, within)

    Tracer(program, cells, gp).trace(spots, emit)
    return [uses[reach] for reach in sorted(uses, key=lambda reach: (reach.offset, reach.address))]


def describe(use: Use, copy: Labels) -> str:
    """A use on one line. `copy` names the bytes of the whole save, where it can."""
    reach = use.reach
    place = f"{use.program}+{reach.offset:#x}"
    if use.base is not None:
        place += f" ({use.base + reach.offset:#010x})"
    if reach.indexed:
        start = copy.find(reach.address) or f"{reach.address:#010x}"
        return f"{place}: {reach.name} indexed from {start}" + ("" if use.within else f", before {use.label}")
    return f"{place}: {reach.name} {use.label}"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="find-code",
        description="List the instructions in a disc's program files that read or write chosen save bytes.",
    )
    parser.add_argument("source", type=Path, help="a disc image, or a 2 MiB dump of main RAM")
    parser.add_argument("targets", nargs="+", metavar="TARGET",
                        help="save bytes, such as 0x2BC:0x38 for Suikoden, or a field for Harvest Moon")
    parser.add_argument("--game", required=True, choices=GAMES)
    parser.add_argument("--near", type=lambda text: int(text, 0), default=NEAR, metavar="N",
                        help="how many bytes before the save bytes an indexed address can start "
                        f"(default: {NEAR:#x})")
    parser.add_argument("--pointers", type=Path, metavar="DUMP",
                        help="also follow the pointers to the save's copy that this 2 MiB dump of main RAM holds")
    parser.add_argument("--files", action="store_true",
                        help="print one line for each file, with its count of uses, not each instruction")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        targets = find_targets(args.game, args.targets)
        programs = read_programs(args.source)
        ram = args.pointers.read_bytes() if args.pointers else b""
        if args.pointers and len(ram) != RAM_SIZE:
            raise ValueError(f"{args.pointers} isn't a dump of all {RAM_SIZE} bytes of main RAM")
    except (DiscError, FieldError, TargetError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    labels, regions = Labels(targets), save_regions(args.game)
    gp = next((value for program in programs if program.executable and (value := find_gp(program))), None)
    programs = [with_base(program, args.game) for program in programs]
    held = dump_pointers(ram, regions)
    pointers = {name: held | cells for name, cells in find_pointers(programs, regions, gp).items()}
    whole = labels
    if copy := SAVE_COPIES.get(args.game):
        whole = Labels([Target(copy.address, copy.size, None, copy.offset)])
    total = files = 0
    for program in programs:
        uses = find_uses(program, pointers[program.name], labels, regions, gp, args.near)
        total += len(uses)
        files += bool(uses)
        if uses and args.files:
            names = list(dict.fromkeys(use.label for use in uses))
            print(f"{program.name}: {len(uses)} uses of {' '.join(names[:12])}{' ...' if len(names) > 12 else ''}")
        elif uses:
            for use in uses:
                print(describe(use, whole))
    print(f"{total} uses in {files} of {len(programs)} program files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
