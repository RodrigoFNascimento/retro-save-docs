"""Find the RAM addresses whose values follow a series of in-game changes.

Usage:
    narrow-ram DIR RULE [RULE ...] [--width 1|2|4] [--signed] [--limit COUNT]

DIR holds RAM snapshots named NNN-LABEL.bin, such as those from snapshot-ram.
Each RULE compares two snapshots by number and keeps the addresses that pass:
    same:A,B   the value is equal in snapshots A and B
    diff:A,B   the value differs
    up:A,B     the value is greater in B than in A
    down:A,B   the value is smaller in B than in A
For example, after turning a character and turning it back, same:1,3 diff:1,2
keeps the values that changed and then returned. Values are little-endian and
aligned to their width. The script prints each address that passes every rule,
with its value in each snapshot.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from retrosave.emulator_link import RAM_BASE

_NUMBERED = re.compile(r"^(\d{3,})-.*\.bin$")
_RULE = re.compile(r"^(same|diff|up|down):(\d+),(\d+)$")
_FORMATS = {(1, False): "B", (1, True): "b", (2, False): "H", (2, True): "h",
            (4, False): "I", (4, True): "i"}


def load_snapshots(folder: Path) -> dict[int, bytes]:
    """Read every NNN-LABEL.bin in the folder, keyed by its number."""
    snapshots = {}
    for path in sorted(folder.iterdir()):
        if match := _NUMBERED.match(path.name):
            snapshots[int(match.group(1))] = path.read_bytes()
    if not snapshots:
        raise ValueError(f"no NNN-LABEL.bin snapshots in {folder}")
    return snapshots


def parse_rule(text: str) -> tuple[str, int, int]:
    match = _RULE.match(text)
    if not match:
        raise ValueError(f"not a rule: {text!r}; use same:A,B, diff:A,B, up:A,B, or down:A,B")
    return match.group(1), int(match.group(2)), int(match.group(3))


def _passes(kind: str, a: int, b: int) -> bool:
    if kind == "same":
        return a == b
    if kind == "diff":
        return a != b
    if kind == "up":
        return b > a
    return b < a


def narrow(snapshots: dict[int, bytes], rules: list[tuple[str, int, int]],
           width: int = 1, signed: bool = False) -> list[int]:
    """Return the offsets, aligned to width, whose values pass every rule."""
    fmt = _FORMATS[(width, signed)]
    size = min(len(data) for data in snapshots.values()) // width * width
    views = {n: memoryview(data[:size]).cast(fmt) for n, data in snapshots.items()}
    for _, a, b in rules:
        for n in (a, b):
            if n not in views:
                raise ValueError(f"no snapshot numbered {n:03d}")
    candidates = range(size // width)
    for kind, a, b in rules:
        va, vb = views[a], views[b]
        candidates = [i for i in candidates if _passes(kind, va[i], vb[i])]
    return [i * width for i in candidates]


def describe(snapshots: dict[int, bytes], offsets: list[int], width: int, signed: bool,
             limit: int) -> list[str]:
    numbers = sorted(snapshots)
    lines = [f"{len(offsets)} addresses pass; snapshots {', '.join(f'{n:03d}' for n in numbers)}"]
    for offset in offsets[:limit]:
        values = [int.from_bytes(snapshots[n][offset : offset + width], "little", signed=signed)
                  for n in numbers]
        lines.append(f"{RAM_BASE + offset:#010x}\t" + "\t".join(str(v) for v in values))
    if len(offsets) > limit:
        lines.append(f"... and {len(offsets) - limit} more; add rules or raise --limit")
    return lines


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="narrow-ram",
        description="Find the RAM addresses whose values follow a series of in-game changes.",
    )
    parser.add_argument("folder", type=Path, help="the folder of NNN-LABEL.bin snapshots")
    parser.add_argument("rules", nargs="+", help="rules such as same:1,3 diff:1,2 up:5,6")
    parser.add_argument("--width", type=int, choices=(1, 2, 4), default=1,
                        help="the size of each value in bytes (default: 1)")
    parser.add_argument("--signed", action="store_true", help="read values as signed")
    parser.add_argument("--limit", type=int, default=40,
                        help="the most addresses to print (default: 40)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        rules = [parse_rule(text) for text in args.rules]
        snapshots = load_snapshots(args.folder)
        offsets = narrow(snapshots, rules, args.width, args.signed)
        for line in describe(snapshots, offsets, args.width, args.signed, args.limit):
            print(line)
        return 0
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
