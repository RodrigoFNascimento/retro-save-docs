"""Build a memory card with edited saves, from a card that holds a real one.

Usage:
    build-card BASE -o OUT --game GAME --in-place "EDITS"
    build-card BASE -o OUT --game GAME --add "EDITS" [--add "EDITS" ...]

EDITS is a list of changes to one save, separated by spaces. Offsets count
from the save's title frame, in hex with 0x or in decimal:

    0x285=02          write these hex bytes from offset 0x285
    0x2A0=u32:1111    write a little-endian number of 8, 16, or 32 bits
    0x414+0x80        set the bits of this mask
    0x414-0x80        clear the bits of this mask

--in-place edits the card's own save, so that the card holds one save, which
`load-card` can load. --add keeps that save and adds an edited copy of it for
each time you give it, under the next free filename.

The script then repairs what the game checks: for Suikoden, the checksum of
the first copy and the second copy of the save. Suikoden II checks nothing. It
never writes over BASE.
"""

from __future__ import annotations

import argparse
import re
import struct
import sys
from collections.abc import Callable
from pathlib import Path

from retrosave.psx_memcard import (
    BLOCK_COUNT,
    BLOCK_SIZE,
    FRAME_SIZE,
    NO_NEXT_BLOCK,
    STATE_FIRST,
    STATE_FREE,
    STATES_DELETED,
    CardError,
    frame_checksum,
    read_card,
)

_EDIT = re.compile(r"(0x[0-9A-Fa-f]+|\d+)([=+-])(\S+)")
_NUMBERS = {"u8": "<B", "u16": "<H", "u32": "<I"}

SUIKODEN_CHECKSUM = 0x210
SUIKODEN_SUMMED = 0x1FE4  # the bytes before this offset are in the sum


def suikoden_checksum(save: bytes) -> int:
    """The low 16 bits of the sum, with the checksum's own bytes counted as 0."""
    own = sum(save[SUIKODEN_CHECKSUM : SUIKODEN_CHECKSUM + 2])
    return (sum(save[:SUIKODEN_SUMMED]) - own) & 0xFFFF


def _repair_suikoden(save: bytearray) -> None:
    struct.pack_into("<H", save, SUIKODEN_CHECKSUM, suikoden_checksum(save))
    save[BLOCK_SIZE : 2 * BLOCK_SIZE] = save[:BLOCK_SIZE]


def _repair_nothing(save: bytearray) -> None:
    """Suikoden II's save has no checksum and no second copy."""


# What each game needs after an edit, and how much of the save an edit may touch.
GAMES: dict[str, tuple[Callable[[bytearray], None], int]] = {
    "suikoden": (_repair_suikoden, SUIKODEN_SUMMED),
    "suikoden-ii": (_repair_nothing, 2 * BLOCK_SIZE),
}


def apply_edits(save: bytearray, edits: str, limit: int) -> None:
    """Apply each edit in turn. Offsets at or past `limit` are refused."""
    for text in edits.split():
        match = _EDIT.fullmatch(text)
        if not match:
            raise ValueError(f"can't read the edit {text!r}")
        offset, sign, value = int(match[1], 0), match[2], match[3]
        if sign == "=":
            kind, _, number = value.rpartition(":")
            try:
                if kind:
                    data = struct.pack(_NUMBERS[kind], int(number, 0))
                else:
                    data = bytes.fromhex(value)
            except (KeyError, ValueError, struct.error) as error:
                raise ValueError(f"can't read the value of {text!r}: {error}") from error
        else:
            mask = int(value, 0)
            if not 0 < mask < 0x100:
                raise ValueError(f"{text!r}: a mask covers one byte")
            if offset >= limit:
                raise ValueError(f"{text!r}: offset is past {limit:#x}")
            old = save[offset]
            data = bytes([old | mask if sign == "+" else old & ~mask])
        if offset + len(data) > limit:
            raise ValueError(f"{text!r}: the edit runs past {limit:#x}")
        save[offset : offset + len(data)] = data


def _write_frame(card: bytearray, block: int, frame: bytearray) -> None:
    frame[FRAME_SIZE - 1] = frame_checksum(bytes(frame))
    card[block * FRAME_SIZE : (block + 1) * FRAME_SIZE] = frame


def _next_name(name: str, used: set[str]) -> str:
    """The first free filename that differs from `name` in its number: two
    decimal digits, or one hexadecimal digit from 1 to F after a hyphen, as
    Suikoden II names its files."""
    if name[-2:].isdigit():
        names = [f"{name[:-2]}{number:02}" for number in range(100)]
    elif re.fullmatch(r".*-[1-9A-F]", name):
        names = [f"{name[:-1]}{number:X}" for number in range(1, 16)]
    else:
        raise CardError(f"{name!r} doesn't end in a number")
    for found in names:
        if found not in used:
            return found
    raise CardError("no free filename")


def build(base: bytes, game: str, in_place: str | None, added: list[str]) -> bytes:
    """The bytes of a card with the edited saves."""
    repair, limit = GAMES[game]
    card = read_card(base)
    save = card.find_save()
    original = card.save_bytes(save)
    out = bytearray(base)

    def write(blocks: list[int], edits: str) -> None:
        data = bytearray(original)
        apply_edits(data, edits, limit)
        repair(data)
        for n, block in enumerate(blocks):
            out[block * BLOCK_SIZE : (block + 1) * BLOCK_SIZE] = data[
                n * BLOCK_SIZE : (n + 1) * BLOCK_SIZE
            ]

    if in_place is not None:
        write(save.blocks, in_place)
    free = [e.block for e in card.entries if e.state in (STATE_FREE, *STATES_DELETED)]
    used = {save.filename}
    for edits in added:
        if len(free) < len(save.blocks):
            raise CardError(f"no room for {len(added)} more saves on the card")
        blocks = [free.pop(0) for _ in save.blocks]
        name = _next_name(save.filename, used)
        used.add(name)
        for n, (block, source) in enumerate(zip(blocks, save.blocks)):
            frame = bytearray(base[source * FRAME_SIZE : (source + 1) * FRAME_SIZE])
            last = n + 1 == len(blocks)
            pointer = NO_NEXT_BLOCK if last else blocks[n + 1] - 1
            struct.pack_into("<H", frame, 8, pointer)
            if struct.unpack_from("<I", frame, 0)[0] == STATE_FIRST:
                frame[0x0A : 0x0A + len(name)] = name.encode("ascii")
            _write_frame(out, block, frame)
        write(blocks, edits)

    if warnings := read_card(bytes(out)).warnings:
        raise CardError("; ".join(warnings))
    return bytes(out)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build a memory card with edited saves, from a card that holds one save."
    )
    parser.add_argument("base", type=Path, help="a raw card image that holds one save")
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--game", required=True, choices=sorted(GAMES))
    parser.add_argument("--in-place", metavar="EDITS", help="edit the card's own save")
    parser.add_argument(
        "--add", action="append", default=[], metavar="EDITS",
        help="add an edited copy of the save; give it once for each copy",
    )
    parser.add_argument("--force", action="store_true", help="overwrite the output file")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.in_place is None and not args.add:
        parser.error("give --in-place or --add")
    try:
        if args.output.exists():
            if args.output.samefile(args.base):
                raise ValueError("the output is the base card")
            if not args.force:
                raise ValueError(f"{args.output} exists; pass --force to overwrite it")
        out = build(args.base.read_bytes(), args.game, args.in_place, args.add)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(out)
    except (OSError, ValueError) as error:  # CardError is a ValueError
        print(f"error: {error}", file=sys.stderr)
        return 1
    saves = ", ".join(save.filename for save in read_card(out).saves)
    print(f"{args.output}: {saves}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
