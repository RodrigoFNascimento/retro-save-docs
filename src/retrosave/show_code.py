"""Print windows of PlayStation machine code, several instructions to a line.

Usage:
    show-code SOURCE START-END [START-END ...] [--base ADDRESS]

SOURCE is a dump of main RAM, a PlayStation executable, or another program file
of the disc with --base, the address that its first byte is loaded at. START and
END are addresses in RAM, in hex, and END is left out of the window.

The output leaves out nop, the $ of registers, and the first two digits of each
address. It is the game's code, so keep it in local/ and never commit it.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterator
from pathlib import Path

import capstone

from retrosave.emulator_link import RAM_BASE, RAM_SIZE

HEADER = 0x800
LINE = 6


class CodeError(ValueError):
    """The file has no code at the address, or its address isn't known."""


def place(data: bytes, base: int | None = None) -> tuple[int, bytes]:
    """The address that the code is loaded at, and the code."""
    if base is not None:
        return base, data
    if data[:8] == b"PS-X EXE":
        return int.from_bytes(data[0x18:0x1C], "little"), data[HEADER:]
    if len(data) == RAM_SIZE:
        return RAM_BASE, data
    raise CodeError("this is no RAM dump or executable: give --base, the address that the file is loaded at")


def window(text: str) -> tuple[int, int]:
    """START-END as two addresses."""
    start, _, end = text.partition("-")
    try:
        found = int(start, 16), int(end, 16)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text}: give START-END, in hex") from None
    if found[0] >= found[1] or found[0] % 4:
        raise argparse.ArgumentTypeError(f"{text}: START must be a multiple of 4, and before END")
    return found


def instructions(address: int, code: bytes, start: int, end: int) -> Iterator[str]:
    """The window's instructions, without nop."""
    if not address <= start < end <= address + len(code):
        raise CodeError(f"{start:x}-{end:x} is outside the file, which is at {address:x}-{address + len(code):x}")
    decoder = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32)
    decoder.skipdata = True
    for each in decoder.disasm(code[start - address : end - address], start):
        if each.mnemonic != "nop":
            yield f"{each.address & 0xFFFFFF:06x} {each.mnemonic} {each.op_str}".replace("$", "").rstrip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path, metavar="SOURCE")
    parser.add_argument("windows", nargs="+", type=window, metavar="START-END")
    parser.add_argument("--base", type=lambda text: int(text, 16), metavar="ADDRESS",
                        help="where the file is loaded, in hex")
    args = parser.parse_args(argv)
    try:
        address, code = place(args.source.read_bytes(), args.base)
        for number, (start, end) in enumerate(args.windows):
            found = list(instructions(address, code, start, end))
            if number:
                print()
            for i in range(0, len(found), LINE):
                print(" | ".join(found[i : i + LINE]))
    except (CodeError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
