"""Compare two saves and list the bytes that changed.

Usage:
    compare-saves OLD NEW [--name FILENAME] [--start OFFSET] [--length COUNT]
                  [--gap BYTES] [--max-bytes COUNT]

Each input is a save extracted with extract-save, a memory dump, or a raw
PlayStation card image. A card image is read as the save it holds, so offsets
count from the save's title frame, as in extract-save's output. Pass --raw to
compare card images byte for byte instead.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from retrosave.psx_memcard import CARD_SIZE, CardError, read_card


@dataclass(frozen=True)
class Run:
    """A range of offsets, from start up to but not including end."""

    start: int
    end: int

    @property
    def length(self) -> int:
        return self.end - self.start


def changed_runs(old: bytes, new: bytes, gap: int = 0) -> list[Run]:
    """Group the offsets where old and new differ into runs.

    Only offsets inside both inputs are compared. Two runs separated by at
    most `gap` unchanged bytes are joined into one.
    """
    runs: list[Run] = []
    start = None
    last = None
    for offset in range(min(len(old), len(new))):
        if old[offset] == new[offset]:
            continue
        if start is not None and offset - last - 1 <= gap:
            last = offset
            continue
        if start is not None:
            runs.append(Run(start, last + 1))
        start = last = offset
    if start is not None:
        runs.append(Run(start, last + 1))
    return runs


def count_changed(old: bytes, new: bytes) -> int:
    """Count the offsets inside both inputs where the bytes differ."""
    return sum(1 for a, b in zip(old, new) if a != b)


def _hex(data: bytes, limit: int) -> str:
    shown = " ".join(f"{b:02X}" for b in data[:limit])
    if len(data) > limit:
        shown += f" ... (+{len(data) - limit})"
    return shown


def format_runs(old: bytes, new: bytes, runs: list[Run], base: int, limit: int) -> list[str]:
    """One line per run: offset, length, old bytes, and new bytes."""
    lines = []
    for run in runs:
        before = old[run.start : run.end]
        after = new[run.start : run.end]
        lines.append(
            f"{base + run.start:#07x}\t{run.length:>5} bytes\t"
            f"{_hex(before, limit)} -> {_hex(after, limit)}"
        )
    return lines


def _load(path: Path, name: str | None, raw: bool) -> tuple[bytes, str]:
    """Return the bytes to compare, and a note on how the file was read."""
    data = path.read_bytes()
    if raw or len(data) != CARD_SIZE or data[:2] != b"MC":
        return data, f"{path}: {len(data)} bytes"
    card = read_card(data)
    for warning in card.warnings:
        print(f"warning: {path}: {warning}", file=sys.stderr)
    save = card.find_save(name)
    data = card.save_bytes(save)
    return data, f"{path}: card image, save {save.filename} ({len(data)} bytes)"


def _int(text: str) -> int:
    return int(text, 0)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="compare-saves",
        description="Compare two saves and list the bytes that changed.",
    )
    parser.add_argument("old", type=Path, help="the earlier save, dump, or card image")
    parser.add_argument("new", type=Path, help="the later save, dump, or card image")
    parser.add_argument(
        "--name",
        help="the save's filename on the card images; needed when a card "
        "holds more than one save",
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="compare card images byte for byte, instead of the save they hold",
    )
    parser.add_argument(
        "--start",
        type=_int,
        default=0,
        help="the first offset to compare, such as 0x137830 (default: 0)",
    )
    parser.add_argument(
        "--length",
        type=_int,
        help="how many bytes to compare from --start (default: to the end)",
    )
    parser.add_argument(
        "--gap",
        type=_int,
        default=0,
        help="join changes separated by at most this many unchanged bytes "
        "into one line (default: 0)",
    )
    parser.add_argument(
        "--max-bytes",
        type=_int,
        default=16,
        help="the most bytes to show for each side of a line (default: 16)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.start < 0 or (args.length is not None and args.length < 0):
            raise ValueError("--start and --length can't be negative")
        if args.gap < 0 or args.max_bytes < 1:
            raise ValueError("--gap can't be negative, and --max-bytes must be at least 1")
        old, old_note = _load(args.old, args.name, args.raw)
        new, new_note = _load(args.new, args.name, args.raw)
        print(f"old: {old_note}")
        print(f"new: {new_note}")
        if len(old) != len(new):
            print(
                f"warning: the inputs differ in size; only the first "
                f"{min(len(old), len(new))} bytes are compared",
                file=sys.stderr,
            )

        end = None if args.length is None else args.start + args.length
        old_part = old[args.start : end]
        new_part = new[args.start : end]
        compared = min(len(old_part), len(new_part))
        if compared == 0:
            raise ValueError(f"no bytes to compare from offset {args.start:#x}")

        runs = changed_runs(old_part, new_part, args.gap)
        for line in format_runs(old_part, new_part, runs, args.start, args.max_bytes):
            print(line)
        print(
            f"{count_changed(old_part, new_part)} of {compared} bytes differ, "
            f"in {len(runs)} {'run' if len(runs) == 1 else 'runs'}, from offset "
            f"{args.start:#x} to {args.start + compared - 1:#x}"
        )
        return 0
    except (CardError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
