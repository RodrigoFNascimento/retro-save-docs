"""Join screenshots into one sheet, so that one look shows them all.

Usage:
    contact-sheet SHEET SHOT [SHOT ...] [--folder FOLDER] [--columns N]

SHEET and each SHOT are PNG files, with or without ".png", in FOLDER unless they
name another place. The shots go from left to right and from top to bottom, in
the order given. A shot that doesn't exist leaves a purple cell, so that the
others keep their places. Shots of other sizes keep theirs, and each cell has the
size of the largest.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from retrosave.screen import Image, PngError, contact_sheet, decode_png, encode_png

MISSING = b"\x5a\x00\x5a"


def png(folder: Path, name: str) -> Path:
    """The file that a name means."""
    path = folder / name
    return path if path.suffix.lower() == ".png" else path.with_name(path.name + ".png")


def join(paths: list[Path], columns: int = 4) -> tuple[Image, list[Path]]:
    """The sheet, and the files that don't exist."""
    shots = [decode_png(path.read_bytes()) if path.exists() else None for path in paths]
    found = [shot for shot in shots if shot]
    if not found:
        raise PngError("none of the screenshots exists")
    width, height = max(i.width for i in found), max(i.height for i in found)
    blank = Image(width, height, 3, MISSING * (width * height))
    missing = [path for path, shot in zip(paths, shots, strict=True) if shot is None]
    return contact_sheet([shot or blank for shot in shots], columns), missing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sheet", metavar="SHEET", help="the file to write")
    parser.add_argument("shots", nargs="+", metavar="SHOT")
    parser.add_argument("--folder", type=Path, default=Path(), help="where the files are (default: here)")
    parser.add_argument("--columns", type=int, default=4, help="how many shots in a row (default: 4)")
    args = parser.parse_args(argv)
    target = png(args.folder, args.sheet)
    try:
        sheet, missing = join([png(args.folder, name) for name in args.shots], args.columns)
        target.write_bytes(encode_png(sheet))
    except (PngError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    for path in missing:
        print(f"missing: {path}")
    print(f"{target}: {sheet.width}x{sheet.height}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
