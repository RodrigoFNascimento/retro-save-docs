"""Extract a single save from a raw PlayStation memory card image.

Usage:
    extract-save CARD --list
    extract-save CARD -o OUTPUT [--name FILENAME]

The output is the save's blocks joined in chain order, so offset 0 is the
start of its title frame. Without --name, the card must hold exactly one save.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from retrosave.psx_memcard import BLOCK_SIZE, CardError, read_card


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="extract-save",
        description="Extract a single save from a raw PlayStation memory card image.",
    )
    parser.add_argument("card", type=Path, help="the card image, such as a .mcd file")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument(
        "--list", action="store_true", help="list the saves on the card and exit"
    )
    action.add_argument(
        "-o", "--output", type=Path, help="the file to write the save to"
    )
    parser.add_argument(
        "--name",
        help="the save's filename in the card directory; needed when the card "
        "holds more than one save",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite the output file if it exists",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        card = read_card(args.card.read_bytes())
        for warning in card.warnings:
            print(f"warning: {warning}", file=sys.stderr)

        if args.list:
            if not card.saves:
                print("no saves on the card")
            for save in card.saves:
                blocks = ", ".join(str(b) for b in save.blocks)
                print(
                    f"{save.filename}\t{len(save.blocks)} blocks "
                    f"({len(save.blocks) * BLOCK_SIZE} bytes)\tblocks {blocks}"
                )
            return 0

        save = card.find_save(args.name)
        if args.output.exists() and not args.force:
            raise CardError(f"{args.output} exists; use --force to overwrite it")
        data = card.save_bytes(save)
        args.output.write_bytes(data)
        print(
            f"wrote {save.filename} ({len(data)} bytes, blocks "
            f"{', '.join(str(b) for b in save.blocks)}) to {args.output}"
        )
        return 0
    except (CardError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
