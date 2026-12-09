"""Walk a character to a position read from RAM, in PCSX-Redux.

Usage:
    steer X Z --x-address ADDRESS --z-address ADDRESS [--tolerance UNITS] [--run]
          [--x-plus BUTTON] [--x-minus BUTTON] [--z-plus BUTTON] [--z-minus BUTTON]
          [--max-frames COUNT] [--port PORT]

The control script walks the character inside the emulator: each frame, it
reads the position and holds the D-pad button for the axis with the larger gap,
until both coordinates are within the tolerance of the target. It tries the
other axis when something blocks the way, and with --run it holds the run
button on long stretches. Positions are signed 32-bit values.

PCSX-Redux must run with its web server on and the control script loaded; see
redux-control.
"""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass

from retrosave.emulator_link import (
    REDUX_WEB_PORT,
    LinkError,
    ReduxClient,
    WalkStatus,
    parse_number,
)


@dataclass(frozen=True)
class Controls:
    """The buttons that raise and lower each coordinate."""

    x_plus: str = "RIGHT"
    x_minus: str = "LEFT"
    z_plus: str = "UP"
    z_minus: str = "DOWN"


def steer(client, target: tuple[int, int], x_address: int, z_address: int,
          tolerance: int = 12, controls: Controls = Controls(), run: bool = False,
          max_frames: int = 1800, poll: float = 0.05, timeout: float = 120.0,
          watch: int | None = None) -> WalkStatus:
    """Walk toward the target and wait until the walk ends. Return its last status.

    With a watch address, the walk ends as "changed" when the 32-bit value
    there changes, such as the area's scene when the character walks through a door.

    The timeout is in seconds of real time: when the game stops, frames stop too,
    so the walk never ends on its own. Then the walk is stopped and LinkError raised.
    """
    options = {"watch": watch} if watch is not None else {}
    client.walk(x_address, z_address, *target, tolerance=tolerance, run=run, frames=max_frames,
                xplus=controls.x_plus, xminus=controls.x_minus,
                zplus=controls.z_plus, zminus=controls.z_minus, **options)
    deadline = time.monotonic() + timeout
    while True:
        status = client.walk_status()
        if status.state != "walking":
            return status
        if time.monotonic() > deadline:
            client.stop_walk()
            raise LinkError(f"the walk didn't end in {timeout:g} s; is the game running?")
        time.sleep(poll)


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
    parser.add_argument("--run", action="store_true",
                        help="hold CIRCLE to run while more than 300 units away")
    defaults = Controls()
    for field in ("x_plus", "x_minus", "z_plus", "z_minus"):
        parser.add_argument(f"--{field.replace('_', '-')}", default=getattr(defaults, field),
                            help=f"the button for {field.replace('_', ' ')} "
                            f"(default: {getattr(defaults, field)})")
    parser.add_argument("--max-frames", type=int, default=1800,
                        help="give up after this many frames (default: 1800)")
    parser.add_argument("--port", type=int, default=REDUX_WEB_PORT,
                        help=f"the web server's port (default: {REDUX_WEB_PORT})")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    controls = Controls(args.x_plus.upper(), args.x_minus.upper(),
                        args.z_plus.upper(), args.z_minus.upper())
    try:
        status = steer(ReduxClient(port=args.port), (args.x, args.z), args.x_address,
                       args.z_address, args.tolerance, controls, args.run, args.max_frames)
    except (LinkError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"{status.state} ({args.x}, {args.z}): at ({status.x}, {status.z}) "
          f"after {status.frames} frames")
    return 0 if status.state == "reached" else 2


if __name__ == "__main__":
    sys.exit(main())
