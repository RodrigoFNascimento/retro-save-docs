"""Drive PCSX-Redux from the shell: press buttons, wait, read memory, take screenshots.

Usage:
    redux-control STEP [STEP ...] [--port PORT] [--screenshot FILE] [--show ADDRESS[:SIZE] ...]

Each STEP runs in order:
    BUTTON or BUTTON:FRAMES   press a pad 1 button, such as CROSS or UP:4, and wait
                              until it's released (default: 10 frames)
    wait:FRAMES               let the game run this many frames
    save:SLOT, load:SLOT      save or load a save state
    reset                     hard-reset the console
    close or close:PRESSES    press --close-press until the text box that --box
                              and --box-color describe is gone, at most PRESSES
                              times in all (default: 30); with --close-settle,
                              the box must stay closed that many frames

PCSX-Redux must run with its web server on (-webserver) and the control
script loaded (-dofile src/retrosave/lua/pcsx_redux_control.lua).
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from retrosave.emulator_link import (
    REDUX_WEB_PORT,
    LinkError,
    ReduxClient,
    parse_number,
)
from retrosave.screen import decode_png

DEFAULT_CLOSE_LIMIT = 30
SETTLE_CHECK = 30


class StepError(Exception):
    """A step ran but didn't reach its goal."""


@dataclass(frozen=True)
class TextBox:
    """Pixels that show the game's text box, its color, and how far a pixel may differ."""

    pixels: tuple[tuple[int, int], ...]
    color: tuple[int, int, int]
    tolerance: int = 16

    def is_open(self, png: bytes) -> bool:
        """True when every pixel is within the tolerance of the color, in each channel."""
        image = decode_png(png)
        return all(
            all(abs(a - b) <= self.tolerance for a, b in zip(image.rgb(x, y), self.color))
            for x, y in self.pixels
        )


@dataclass(frozen=True)
class CloseOptions:
    box: TextBox | None = None
    button: str = "CROSS"
    frames: int = 3
    wait: int = 120
    settle: int = 0


def close_text_box(client: ReduxClient, options: CloseOptions, limit: int) -> int:
    """Press the button until the text box is gone. Returns the number of presses.

    The box is checked before each press, so a box that isn't open takes none.
    With a settle time, the box must also stay closed that many frames, checked
    every SETTLE_CHECK frames; a box that opens again takes more presses.
    """
    if options.box is None:
        raise ValueError("close needs --box and --box-color")
    presses = 0
    while True:
        while options.box.is_open(client.screenshot()):
            if presses >= limit:
                raise StepError(f"the text box was still open after {limit} presses")
            client.tap(options.button, options.frames)
            client.wait_frames(options.wait)
            presses += 1
        if not _opens_again(client, options):
            return presses


def _opens_again(client: ReduxClient, options: CloseOptions) -> bool:
    waited = 0
    while waited < options.settle:
        step = min(SETTLE_CHECK, options.settle - waited)
        client.wait_frames(step)
        waited += step
        if options.box.is_open(client.screenshot()):
            return True
    return False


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


def parse_pixel(text: str) -> tuple[int, int]:
    """Read X,Y, such as 60,222."""
    parts = text.split(",")
    if len(parts) != 2:
        raise ValueError(f"a pixel is X,Y, such as 60,222: {text}")
    x, y = (int(part) for part in parts)
    return x, y


def parse_color(text: str) -> tuple[int, int, int]:
    """Read R,G,B, such as 246,205,139."""
    parts = text.split(",")
    if len(parts) != 3 or not all(0 <= int(part) <= 255 for part in parts):
        raise ValueError(f"a color is R,G,B from 0 to 255, such as 246,205,139: {text}")
    r, g, b = (int(part) for part in parts)
    return r, g, b


def run_step(client: ReduxClient, step: str, close: CloseOptions | None = None) -> str:
    name, number = parse_step(step)
    if name == "close":
        limit = DEFAULT_CLOSE_LIMIT if number is None else number
        if limit < 0:
            raise ValueError("close needs a limit of 0 or more presses")
        options = close or CloseOptions()
        presses = close_text_box(client, options, limit)
        return f"text box closed after {presses} presses of {options.button}"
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


def format_value(address: int, raw: bytes) -> str:
    return (f"{address:#010x}: {int.from_bytes(raw, 'little')} "
            f"(signed {int.from_bytes(raw, 'little', signed=True)}, bytes {raw.hex(' ')})")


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
    box = parser.add_argument_group("text boxes, for the close step")
    box.add_argument("--box", action="append", default=[], metavar="X,Y",
                     help="a screenshot pixel that shows the text box while it's open, "
                     "such as 60,222; repeat for more, and the box is open when all match")
    box.add_argument("--box-color", metavar="R,G,B",
                     help="the box's color at those pixels, such as 246,205,139")
    box.add_argument("--box-tolerance", type=int, default=16,
                     help="how far each channel may differ from the color (default: 16)")
    box.add_argument("--close-press", default="CROSS:3", metavar="BUTTON[:FRAMES]",
                     help="the press that advances the text (default: CROSS:3)")
    box.add_argument("--close-wait", type=int, default=120, metavar="FRAMES",
                     help="frames to wait after each press before checking again (default: 120)")
    box.add_argument("--close-settle", type=int, default=0, metavar="FRAMES",
                     help="frames the box must stay closed, for events with gaps between "
                     "boxes; a box that opens again takes more presses (default: 0)")
    return parser


def close_options(args: argparse.Namespace) -> CloseOptions:
    button, frames = parse_step(args.close_press)
    frames = frames or 10
    if not 1 <= frames <= 600:
        raise ValueError("press for 1 to 600 frames")
    if args.close_wait < 1:
        raise ValueError("--close-wait needs at least 1 frame")
    if args.close_settle < 0:
        raise ValueError("--close-settle can't be negative")
    if bool(args.box) != bool(args.box_color):
        raise ValueError("give --box and --box-color together")
    box = None
    if args.box:
        box = TextBox(tuple(parse_pixel(text) for text in args.box),
                      parse_color(args.box_color), args.box_tolerance)
    return CloseOptions(box, button.upper(), frames, args.close_wait, args.close_settle)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    client = ReduxClient(port=args.port)
    try:
        shows = [parse_show(text) for text in args.show]
        close = close_options(args)
        for step in args.steps:
            print(run_step(client, step, close))
        if args.screenshot:
            args.screenshot.write_bytes(client.screenshot())
            print(f"screenshot: {args.screenshot}")
        if shows:
            for address, size in shows:
                print(format_value(address, client.read(address, size)))
        print(f"frame {client.frames()}")
        return 0
    except (LinkError, OSError, ValueError, StepError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
