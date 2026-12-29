"""List the instructions in a disc's program files that read or write chosen save bytes.

Usage:
    find-code SOURCE --game GAME TARGET [TARGET ...] [--near N] [--files] [--pointers DUMP]

SOURCE is a disc image, or a dump of main RAM, which holds the program files
that were loaded when it was made. A TARGET is a save offset such as
0x2BC:0x38 for Suikoden and Suikoden II, or one of card-fields' fields for Harvest Moon.

The script traces each register back, over the whole routine, to an address
that the code builds from constants, or to a pointer that some program file
sets to the game's copy of the save. Each line gives the file, the
instruction's offset in it and its address in RAM where that is known, the
instruction, and the save bytes. "indexed from" means that the code adds an
unknown index to that address, so it may reach the bytes after it; --near sets
how far before the bytes such an address can be. "pass" means that a call gets
the address as an argument.

When a call passes an address in the save's copy, the script traces the called
routine with it, and marks what that finds "from a caller". It follows calls
inside a program file, and from any file into the executables, whose place in
RAM is certain. It follows the four arguments that calls pass in registers.

--pointers also takes every pointer to the save's copy that a dump of main RAM
holds. A program can set one in a way that the search on the disc misses, such
as through a structure.

The first search of a disc with a dump keeps what it found in
local/scratch/find-code/, and later ones for any bytes reuse it.

It also knows the routines that return an address in the save's copy, such as one
that finds a character's record, and goes on from their result.

No result isn't proof that nothing uses the bytes: an address that comes from a
structure or the stack's arguments isn't traced. Watch the bytes while the game runs too, with watch-code.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
from bisect import bisect_left
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from dataclasses import astuple, dataclass, replace
from pathlib import Path

from retrosave.card_fields import (
    LIVE_VILLAGER_SIZE,
    LIVE_VILLAGERS,
    RAM_REGIONS,
    VILLAGER_COUNT,
    FieldError,
)
from retrosave.emulator_link import RAM_BASE, RAM_SIZE
from retrosave.identify_disc import (
    DiscError,
    detect_format,
    find_file,
    list_directory,
    read_extent,
    read_primary_volume,
)
from retrosave.mips_trace import (
    Program,
    Reach,
    Tracer,
    Value,
    call_spots,
    find_gp,
    gp_spots,
    highs_for,
    infer_base,
    lui_spots,
)
from retrosave.probe_save import GAMES as SAVE_COPIES
from retrosave.save_targets import GAMES, Labels, Target, TargetError, find_targets

EXE_MAGIC = b"PS-X EXE"
EXE_HEADER = 0x800
ARCHIVE = ("A_FILE.BIN", "A_FILE.HDT")  # Harvest Moon's program and data files, and their offsets
NEAR = 0x40
SEARCH_CODE = ("find_code", "mips_trace", "identify_disc", "probe_save", "card_fields")  # what a search depends on
CACHE = Path("local/scratch/find-code")  # what earlier searches found
CALL_LIMIT = 64  # how many different sets of arguments to trace one routine with
# Files whose address in RAM is known: Suikoden's area files and army battles
# (E010 and E017 in its evidence log). The others' is worked out from their calls.
KNOWN_BASES = {"suikoden": (("V", "WAR_"), 0x80010000)}
# Where a game loads its overlays, when each starts with a pointer to its own
# header. The pointer is little above the file's start, so it tells which address
# the file is for: E006 in Suikoden II's evidence log.
OVERLAY_SLOTS = {"suikoden-ii": (0x8010DC50, 0x8015DC50, 0x80171C50)}


# Cells that hold the start of the block that a game keeps its save's copy in,
# which --pointers can't tell from other addresses (E006 in Suikoden II's log).
BASE_POINTERS = {"suikoden-ii": {0x8010D6D0: 0x80061000, 0x8010BDE0: 0x80061000}}
GETTER_DEPTH = 4  # how many routines deep to follow a returned address


@dataclass(frozen=True)
class Use:
    program: str
    base: int | None
    reach: Reach
    label: str
    within: bool = True  # False when an index starts before the bytes
    called: bool = False  # the address came from a caller


def save_regions(game: str) -> list[tuple[int, int]]:
    """The RAM that holds the game's copy of the save, as (start, end)."""
    if game in SAVE_COPIES:
        copy = SAVE_COPIES[game]
        return [(copy.address, copy.address + copy.size)]
    villagers = (LIVE_VILLAGERS, LIVE_VILLAGERS + LIVE_VILLAGER_SIZE * VILLAGER_COUNT)
    return [*((address, address + size) for _, address, size in RAM_REGIONS), villagers]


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


def slot_base(data: bytes, slots: tuple[int, ...]) -> int | None:
    """The overlay address that the pointer at a file's start fits, if there is one."""
    if len(data) < 4:
        return None
    pointer = struct.unpack_from("<I", data)[0]
    return max((slot for slot in slots if slot <= pointer < slot + len(data)), default=None)


def with_base(program: Program, game: str) -> Program:
    """The program with the address it runs at, if that is known or can be worked out."""
    if program.base is not None:
        return program
    prefixes, base = KNOWN_BASES.get(game, ((), None))
    if not program.name.startswith(tuple(prefixes)):
        base = slot_base(program.data, OVERLAY_SLOTS.get(game, ())) or infer_base(program.data)
    return Program(program.name, program.data, base)


def _run_all(work, jobs: list[tuple]) -> list:
    """Do one job for each program, on several processors when there are many."""
    if len(jobs) < 32:
        return [work(job) for job in jobs]
    with ProcessPoolExecutor(max(1, min(8, (os.cpu_count() or 2) - 2))) as pool:
        return list(pool.map(work, jobs, chunksize=4))


def _own_pointers(job: tuple) -> dict[int, int]:
    """The addresses where one program stores a pointer to the save's copy."""
    program, regions, gp = job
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

    if spots := lui_spots(program.data, set().union(*(highs_for(start, end) for start, end in regions))):
        Tracer(program, gp=gp).trace(spots, emit)
    return {address: value for address, value in cells.items() if address not in mixed}


def find_getters(programs: list[Program], cells: list[dict[int, int]], regions: list[tuple[int, int]],
                 gp: int | None) -> list[dict[int, Value]]:
    """The routines that return an address in the save's copy, for each program: its
    own and the executables'. A routine can call another, so look again for those."""
    shared: dict[int, Value] = {}
    for program, held in zip(programs, cells):
        if program.executable:
            shared |= _own_getters((program, held, regions, gp, {}))
    others = [(program, held, regions, gp, shared) for program, held in zip(programs, cells)]
    return [shared | own for own in _run_all(_own_getters, others)]


def _own_getters(job: tuple) -> dict[int, Value]:
    program, held, regions, gp, known = job
    if program.base is None or (program.executable and known):
        return {}
    wanted = [*regions, *((value, value + 1) for value in held.values())]
    found: dict[int, Value] = {}
    callees = None
    for _ in range(GETTER_DEPTH):
        spots = sorted({*_spots(program, held, regions, gp), *call_spots(program.data, known | found)})
        if not spots:
            break
        tracer = Tracer(program, held, gp, getters=known | found)
        callees = tracer.callees() if callees is None else callees
        new = {}
        for address in callees:
            start = (address - program.base) // 4
            at = bisect_left(spots, start)
            if address in found or at == len(spots) or spots[at] >= tracer.routine_end(address):
                continue
            value = tracer.result(address)
            if value and value[0] in "ci" and any(low <= value[1] < high for low, high in wanted):
                new[address] = value
        if not new:
            break
        found |= new
    return found


def find_pointers(programs: list[Program], regions: list[tuple[int, int]],
                  gp: int | None) -> dict[str, dict[int, int]]:
    """Where each program stores a pointer to the save's copy: address, and what it holds.

    A pointer that an executable sets counts for every program. One that
    another file sets counts for that file, since others can use its memory.
    """
    shared: dict[int, int] = {}
    found: dict[str, dict[int, int]] = {}
    for program, cells in zip(programs, _run_all(_own_pointers, [(program, regions, gp) for program in programs])):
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


def called_program(address: int, caller: int, programs: list[Program]) -> int | None:
    """Which program a call leads to: the caller's own file, or an executable."""
    for number in (caller, *(n for n, program in enumerate(programs) if program.executable)):
        program = programs[number]
        if program.base is not None and program.base <= address < program.base + len(program.data):
            return number
    return None


def find_uses(programs: list[Program], cells: list[dict[int, int]], labels: Labels,
              regions: list[tuple[int, int]], gp: int | None, near: int = NEAR,
              getters: list[dict[int, Value]] | None = None) -> tuple[list[list[Use]], int]:
    """Every instruction of each program that reaches the labelled bytes, and how many
    calls were left out because their routine had too many different arguments."""
    getters = getters or [{} for _ in programs]
    jobs = [(program, held, labels, regions, gp, near, known)
            for program, held, known in zip(programs, cells, getters)]
    first = _run_all(_direct_uses, jobs)
    uses: list[dict[Reach, Use]] = [found for found, _ in first]
    tracers = [Tracer(program, held, gp, regions, known) for program, held, known in zip(programs, cells, getters)]
    for tracer, (_, calls) in zip(tracers, first):
        tracer.calls = calls
    done: dict[tuple[int, int], set] = {}
    left_out: set = set()
    waiting = [number for number, tracer in enumerate(tracers) if tracer.calls]
    while waiting:
        caller = waiting.pop()
        calls, tracers[caller].calls = sorted(tracers[caller].calls), set()
        for address, arguments in calls:
            number = called_program(address, caller, programs)
            if number is None:
                continue
            traced = done.setdefault((number, address), set())
            if arguments in traced:
                continue
            if len(traced) >= CALL_LIMIT:
                left_out.add((number, address, arguments))
                continue
            traced.add(arguments)
            tracers[number].trace_call(
                address, arguments, _collector(programs[number], uses[number], labels, regions, near, True))
            if tracers[number].calls and number not in waiting:
                waiting.append(number)
    return [[found[reach] for reach in sorted(found, key=lambda reach: (reach.offset, reach.address))]
            for found in uses], len(left_out)


def _direct_uses(job: tuple) -> tuple[dict[Reach, Use], set]:
    """What one program reaches by itself, and its calls that pass an address in the copy."""
    program, cells, labels, regions, gp, near, getters = job
    tracer, uses = Tracer(program, cells, gp, regions, getters), {}
    if spots := _spots(program, cells, regions, gp) + call_spots(program.data, getters):
        tracer.trace(spots, _collector(program, uses, labels, regions, near, False))
    return uses, tracer.calls


def _spots(program: Program, cells: dict[int, int], regions: list[tuple[int, int]], gp: int | None) -> list[int]:
    """Where a program loads an address in the save's copy, or a pointer to it."""
    highs = set().union(*(highs_for(start, end) for start, end in regions),
                        *(highs_for(cell, cell + 4) for cell in cells))
    spots = lui_spots(program.data, highs)
    if gp is not None:
        spots += gp_spots(program.data, gp, cells)
    return spots


def _collector(program: Program, uses: dict[Reach, Use], labels: Labels, regions: list[tuple[int, int]],
               near: int, called: bool):
    """A function that takes what a tracer finds, and keeps the uses of the labelled bytes."""

    def emit(index, name, address, width, store, value) -> None:
        kind, at = address
        if name in ("lwl", "lwr", "swl", "swr"):
            at -= at % 4
        reach = Reach(index * 4, name, at, width, kind == "i", store)
        label, within = match(reach, labels, regions, near)
        if label is not None:
            uses.setdefault(reach, Use(program.name, program.base, reach, label, within, called))

    return emit


def match(reach: Reach, labels: Labels, regions: list[tuple[int, int]], near: int) -> tuple[str | None, bool]:
    """The labelled byte that an instruction reaches or, for an index, starts
    before, and whether it reaches the byte without the index."""
    label = labels.find(reach.address, reach.width)
    if label is not None or not reach.indexed:
        return label, label is not None
    inside = any(start <= reach.address < end for start, end in regions)
    return (labels.find(reach.address, near) if inside else None), False


def pick_uses(found: list[list[Use]], labels: Labels, regions: list[tuple[int, int]],
              near: int = NEAR) -> list[list[Use]]:
    """Of the uses of the whole save, those that reach the labelled bytes."""
    picked = []
    for uses in found:
        kept = []
        for use in uses:
            label, within = match(use.reach, labels, regions, near)
            if label is not None:
                kept.append(replace(use, label=label, within=within))
        picked.append(kept)
    return picked


def search_save(source: Path, game: str, dump: Path | None = None) -> tuple[list[tuple[str, list[Use]]], int]:
    """Every use of the whole save in each program file, and how many calls were left out.

    The search takes about a minute for a disc with many overlays, and doesn't
    depend on the bytes you ask for, so its result is kept in CACHE. The file's
    name covers the inputs and the code that searches, so a change of either
    searches again.
    """
    ram = dump.read_bytes() if dump else b""
    if dump and len(ram) != RAM_SIZE:
        raise ValueError(f"{dump} isn't a dump of all {RAM_SIZE} bytes of main RAM")
    state = source.stat()
    key = hashlib.sha256(repr((str(source.resolve()), state.st_size, state.st_mtime_ns, game)).encode() + ram)
    for code in SEARCH_CODE:
        key.update(Path(__file__).with_name(f"{code}.py").read_bytes())
    kept = CACHE / f"{game}-{key.hexdigest()[:24]}.json"
    if kept.exists():
        programs, left_out = json.loads(kept.read_text(encoding="utf-8"))
        return [(name, [Use(name, base, Reach(*reach), "", True, called) for reach, called in uses])
                for name, base, uses in programs], left_out
    regions = save_regions(game)
    programs = [with_base(program, game) for program in read_programs(source)]
    gp = next((value for program in programs if program.executable and (value := find_gp(program))), None)
    held = dump_pointers(ram, regions)
    held |= BASE_POINTERS.get(game, {})
    pointers = {name: held | cells for name, cells in find_pointers(programs, regions, gp).items()}
    whole = Labels([Target(start, end - start) for start, end in regions])
    cells = [pointers[program.name] for program in programs]
    getters = find_getters(programs, cells, regions, gp)
    found, left_out = find_uses(programs, cells, whole, regions, gp, getters=getters)
    CACHE.mkdir(parents=True, exist_ok=True)
    rows = [(program.name, program.base, [(astuple(use.reach), use.called) for use in uses])
            for program, uses in zip(programs, found)]
    partial = kept.with_suffix(f".{os.getpid()}.tmp")  # so that two searches at once can't mix their files
    partial.write_text(json.dumps((rows, left_out)), encoding="utf-8")
    partial.replace(kept)
    return [(program.name, uses) for program, uses in zip(programs, found)], left_out


def describe(use: Use, copy: Labels) -> str:
    """A use on one line. `copy` names the bytes of the whole save, where it can."""
    reach = use.reach
    place = f"{use.program}+{reach.offset:#x}"
    if use.base is not None:
        place += f" ({use.base + reach.offset:#010x})"
    origin = ", from a caller" if use.called else ""
    if reach.indexed:
        start = copy.find(reach.address) or f"{reach.address:#010x}"
        return f"{place}: {reach.name} indexed from {start}" + ("" if use.within else f", before {use.label}") + origin
    return f"{place}: {reach.name} {use.label}{origin}"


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
        searched, left_out = search_save(args.source, args.game, args.pointers)
    except (DiscError, FieldError, TargetError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    labels, regions = Labels(targets), save_regions(args.game)
    whole = labels
    if copy := SAVE_COPIES.get(args.game):
        whole = Labels([Target(copy.address, copy.size, None, copy.offset)])
    total = files = 0
    found = pick_uses([uses for _, uses in searched], labels, regions, args.near)
    for (name, _), uses in zip(searched, found):
        total += len(uses)
        files += bool(uses)
        if uses and args.files:
            names = list(dict.fromkeys(use.label for use in uses))
            print(f"{name}: {len(uses)} uses of {' '.join(names[:12])}{' ...' if len(names) > 12 else ''}")
        elif uses:
            for use in uses:
                print(describe(use, whole))
    print(f"{total} uses in {files} of {len(searched)} program files")
    if left_out:
        print(f"warning: {left_out} calls weren't followed, because their routines get more than "
              f"{CALL_LIMIT} different sets of arguments", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
