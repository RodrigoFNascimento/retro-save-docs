"""Drive PCSX-Redux from the shell: press buttons, wait, read memory, take screenshots.

Usage:
    redux-control STEP [STEP ...] [--port PORT] [--screenshot FILE] [--show ADDRESS[:SIZE] ...]

Each STEP runs in order:
    BUTTON or BUTTON:FRAMES   press a pad 1 button, such as CROSS or UP:4, and wait
                              until it's released (default: 10 frames)
    wait:FRAMES               let the game run this many frames
    save:SLOT, load:SLOT      save or load a save state
    reset                     hard-reset the console

PCSX-Redux must run with its web server on (-webserver) and the control
script loaded (-dofile src/retrosave/lua/pcsx_redux_control.lua).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from retrosave.emulator_link import (
    REDUX_WEB_PORT,
    LinkError,
    ReduxClient,
    parse_number,
    ram_offset,
)


def parse_step(text: str) -> tuple[str, int | None]:
    """Split a step such as UP:4 into its name and number."""
    name, _, number = text.partition(":")
    if not name:
        raise ValueError(f"empty step: {text!r}")
    return name.lower(), (int(number) if number else None)


def parse_show(text: str) -> tuple[int, int]:
    """Split ADDRESS[:SIZE], such as 0x80071A5C:4, into an address and a size."""
    address, _, size = text.partition(":")
    size_value = int(size) if size else 4
    if size_value not in (1, 2, 4):
        raise ValueError(f"--show sizes are 1, 2, or 4 bytes: {text}")
    return parse_number(address), size_value


def run_step(client: ReduxClient, step: str) -> str:
    name, number = parse_step(step)
    if name == "wait":
        if number is None or number < 1:
            raise ValueError("wait needs a number of frames, such as wait:60")
        client.wait_frames(number)
        return f"waited {number} frames"
    if name in ("save", "load"):
        if number is None:
            raise ValueError(f"{name} needs a slot, such as {name}:1")
        return client.save_state(number) if name == "save" else client.load_state(number)
    if name == "reset":
        client.reset()
        return "reset"
    frames = number or 10
    if not 1 <= frames <= 600:
        raise ValueError("press for 1 to 600 frames")
    client.tap(name.upper(), frames)
    return f"pressed {name.upper()} for {frames} frames"


def format_values(ram: bytes, shows: list[tuple[int, int]]) -> list[str]:
    lines = []
    for address, size in shows:
        offset = ram_offset(address)
        raw = ram[offset : offset + size]
        lines.append(
            f"{address:#010x}: {int.from_bytes(raw, 'little')} "
            f"(signed {int.from_bytes(raw, 'little', signed=True)}, bytes {raw.hex(' ')})"
        )
    return lines


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="redux-control",
        description="Press buttons and read memory in PCSX-Redux through its web server.",
    )
    parser.add_argument("steps", nargs="*", help="steps to run in order, such as CROSS UP:4 wait:60")
    parser.add_argument("--port", type=int, default=REDUX_WEB_PORT,
                        help=f"the web server's port (default: {REDUX_WEB_PORT})")
    parser.add_argument("--screenshot", type=Path,
                        help="after the steps, save the screen to this PNG file")
    parser.add_argument("--show", action="append", default=[], metavar="ADDRESS[:SIZE]",
                        help="after the steps, print the little-endian value at this RAM "
                        "address, such as 0x80071A5C:4; repeat for more")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    client = ReduxClient(port=args.port)
    try:
        shows = [parse_show(text) for text in args.show]
        for step in args.steps:
            print(run_step(client, step))
        if args.screenshot:
            args.screenshot.write_bytes(client.screenshot())
            print(f"screenshot: {args.screenshot}")
        if shows:
            for line in format_values(client.read_ram(), shows):
                print(line)
        print(f"frame {client.frames()}")
        return 0
    except (LinkError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
