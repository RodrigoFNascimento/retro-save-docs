"""Walk a character to a position read from RAM, in PCSX-Redux.

Usage:
    steer X Z --x-address ADDRESS --z-address ADDRESS [--tolerance UNITS]
          [--x-plus BUTTON] [--x-minus BUTTON] [--z-plus BUTTON] [--z-minus BUTTON]
          [--max-presses COUNT] [--port PORT]

The script presses the D-pad a few frames at a time and reads the position
after each press, until both coordinates are within the tolerance of the
target. It moves along the axis with the larger gap first, and tries the other
axis when something blocks the way. Positions are signed 32-bit values.

PCSX-Redux must run with its web server on and the control script loaded; see
redux-control.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

from retrosave.emulator_link import REDUX_WEB_PORT, LinkError, ReduxClient, parse_number, ram_offset


@dataclass(frozen=True)
class Controls:
    """The buttons that raise and lower each coordinate."""

    x_plus: str = "RIGHT"
    x_minus: str = "LEFT"
    z_plus: str = "UP"
    z_minus: str = "DOWN"


def choose_presses(x: int, z: int, tx: int, tz: int, tolerance: int,
                   controls: Controls) -> list[tuple[str, int]]:
    """The presses to try next, best first, as (button, frames).

    Empty when the position is within the tolerance on both axes.
    """
    gaps = [("x", tx - x), ("z", tz - z)]
    gaps.sort(key=lambda gap: -abs(gap[1]))
    presses = []
    for axis, gap in gaps:
        if abs(gap) <= tolerance:
            continue
        if axis == "x":
            button = controls.x_plus if gap > 0 else controls.x_minus
        else:
            button = controls.z_plus if gap > 0 else controls.z_minus
        presses.append((button, 4 if abs(gap) < 60 else 8))
    return presses


def read_position(ram: bytes, x_address: int, z_address: int) -> tuple[int, int]:
    def i32(address: int) -> int:
        offset = ram_offset(address)
        return int.from_bytes(ram[offset : offset + 4], "little", signed=True)

    return i32(x_address), i32(z_address)


def steer(client, target: tuple[int, int], x_address: int, z_address: int,
          tolerance: int = 12, controls: Controls = Controls(),
          max_presses: int = 200) -> tuple[tuple[int, int], int, bool]:
    """Walk toward the target. Return the final position, the presses made, and success."""
    presses = 0
    position = read_position(client.read_ram(), x_address, z_address)
    while presses < max_presses:
        options = choose_presses(*position, *target, tolerance, controls)
        if not options:
            return position, presses, True
        for button, frames in options:
            client.tap(button, frames, settle=3)
            presses += 1
            moved_to = read_position(client.read_ram(), x_address, z_address)
            if moved_to != position:
                position = moved_to
                break
        else:
            return position, presses, False  # blocked on every useful axis
    return position, presses, False


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="steer",
        description="Walk a character to a position read from RAM, in PCSX-Redux.",
    )
    parser.add_argument("x", type=parse_number, help="the target X")
    parser.add_argument("z", type=parse_number, help="the target Z")
    parser.add_argument("--x-address", type=parse_number, required=True,
                        help="the RAM address of X, a signed 32-bit value")
    parser.add_argument("--z-address", type=parse_number, required=True,
                        help="the RAM address of Z, a signed 32-bit value")
    parser.add_argument("--tolerance", type=int, default=12,
                        help="how close counts as there, in the game's units (default: 12)")
    defaults = Controls()
    for field in ("x_plus", "x_minus", "z_plus", "z_minus"):
        parser.add_argument(f"--{field.replace('_', '-')}", default=getattr(defaults, field),
                            help=f"the button for {field.replace('_', ' ')} "
                            f"(default: {getattr(defaults, field)})")
    parser.add_argument("--max-presses", type=int, default=200,
                        help="give up after this many presses (default: 200)")
    parser.add_argument("--port", type=int, default=REDUX_WEB_PORT,
                        help=f"the web server's port (default: {REDUX_WEB_PORT})")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    controls = Controls(args.x_plus.upper(), args.x_minus.upper(),
                        args.z_plus.upper(), args.z_minus.upper())
    try:
        (x, z), presses, reached = steer(
            ReduxClient(port=args.port), (args.x, args.z), args.x_address, args.z_address,
            args.tolerance, controls, args.max_presses,
        )
    except (LinkError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    status = "reached" if reached else "stopped short of"
    print(f"{status} ({args.x}, {args.z}): at ({x}, {z}) after {presses} presses")
    return 0 if reached else 2


if __name__ == "__main__":
    sys.exit(main())
