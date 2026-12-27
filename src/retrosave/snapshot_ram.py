"""Save a labeled snapshot of the PlayStation's main RAM from a running emulator or a save state.

Usage:
    snapshot-ram DEST LABEL... [--from duckstation|pcsx-redux] [--port PORT]
    snapshot-ram DEST LABEL... --state FILE

The snapshot is the 2 MiB of main RAM, saved as DEST/NNN-LABEL.bin with the
next free number, so offset 0 is address 0x80000000. From DuckStation it's read
through the GDB server, which pauses the game while it reads; from PCSX-Redux
it's read through the web server. With --state, it's read from a DuckStation
save state file, and no emulator needs to run.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from retrosave.duckstation_state import state_ram
from retrosave.emulator_link import LinkError, read_ram
from retrosave.watch_cards import clean_label, next_number


def save_snapshot(dest: Path, label: str, ram: bytes) -> Path:
    """Write ram to DEST/NNN-LABEL.bin with the next free number."""
    dest.mkdir(parents=True, exist_ok=True)
    name = clean_label(label) or "unlabeled"
    path = dest / f"{next_number(dest):03d}-{name}.bin"
    path.write_bytes(ram)
    return path


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="snapshot-ram",
        description="Save a labeled snapshot of main RAM from a running emulator or a save state.",
    )
    parser.add_argument("dest", type=Path, help="the folder for the snapshots")
    parser.add_argument("label", nargs="+", help="what changed in the game, such as facing down")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--from", dest="emulator", choices=("duckstation", "pcsx-redux"),
                        default="duckstation", help="the emulator to read (default: duckstation)")
    source.add_argument("--state", type=Path, metavar="FILE",
                        help="read a DuckStation save state (.sav) instead of a running emulator")
    parser.add_argument("--port", type=int,
                        help="the GDB server's or web server's port (default: 2345 or 8080)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.state and args.port is not None:
        parser.error("--port is for a running emulator, not for --state")
    try:
        ram = state_ram(args.state.read_bytes()) if args.state else read_ram(args.emulator, args.port)
        path = save_snapshot(args.dest, " ".join(args.label), ram)
        print(path)
        return 0
    except (LinkError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
