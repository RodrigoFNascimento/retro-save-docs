"""Log the instructions that read or write chosen save bytes while the game runs in PCSX-Redux.

Usage:
    watch-code --game GAME TARGET [TARGET ...] [--steps STEP [STEP ...]] [--clear] [--all]

Start the emulator with `load-card CARD --watch`. The first call starts
watching the save bytes that the TARGETs name: save offsets such as 0x2BC:0x38
for Suikoden, or card-fields' fields for Harvest Moon. Play, by hand or with
--steps, which are redux-control's, and call it again with the same targets to
print what used them since. --clear forgets what was watched and logged before.

Each line gives an instruction's address, whether it reads or writes, its
width, how many times it ran, its first caller's return address and frame, and
the save bytes it reached. A copy made by DMA or by the emulator itself, such
as loading a save state, isn't logged.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

from retrosave.card_fields import FieldError
from retrosave.emulator_link import LinkError, ReduxClient
from retrosave.redux_control import StepError, run_step
from retrosave.save_targets import GAMES, Labels, TargetError, find_targets, merge
from retrosave.screen import PngError

SHOWN_PLACES = 6


@dataclass(frozen=True)
class Access:
    """One instruction's reads or writes at one address."""

    kind: str  # R or W
    pc: int
    address: int
    width: int
    count: int
    caller: int
    frame: int


def parse_log(text: str) -> tuple[list[Access], int]:
    """The accesses in the watch script's log, and how many it dropped."""
    lines = text.splitlines()
    if not lines or not lines[-1].startswith("dropped "):
        raise LinkError(f"unexpected watch log: {text[:80]!r}")
    accesses = []
    for line in lines[:-1]:
        kind, pc, address, width, count, caller, frame = line.split()
        accesses.append(Access(kind, int(pc, 16), int(address, 16), int(width), int(count),
                               int(caller, 16), int(frame)))
    return accesses, int(lines[-1].split()[1])


def report(accesses: list[Access], labels: Labels, every_place: bool = False) -> list[str]:
    """One line for each instruction, by address, with the save bytes that it reached."""
    groups: dict[tuple[int, str, int], list[tuple[Access, str]]] = {}
    for access in accesses:
        label = labels.find(access.address, access.width)
        if label is not None:
            groups.setdefault((access.pc, access.kind, access.width), []).append((access, label))
    lines = []
    for (pc, kind, width), found in sorted(groups.items()):
        first = min((access for access, _ in found), key=lambda access: access.frame)
        places = [label for _, label in sorted(found, key=lambda pair: pair[0].address)]
        more = 0 if every_place else max(0, len(places) - SHOWN_PLACES)
        text = " ".join(places[: len(places) - more]) + (f" and {more} more" if more else "")
        word = "reads" if kind == "R" else "writes"
        lines.append(f"{pc:#010x} {word} {width}, {sum(a.count for a, _ in found)}x, "
                     f"ra {first.caller:#010x}, frame {first.frame}: {text}")
    return lines


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="watch-code",
        description="Log the instructions that read or write chosen save bytes while the game runs in PCSX-Redux.",
    )
    parser.add_argument("targets", nargs="+", metavar="TARGET",
                        help="save bytes, such as 0x2BC:0x38 for Suikoden, or a field for Harvest Moon")
    parser.add_argument("--game", required=True, choices=GAMES)
    parser.add_argument("--steps", nargs="+", default=[], metavar="STEP",
                        help="redux-control steps to run before the log is printed, such as CROSS wait:60")
    parser.add_argument("--clear", action="store_true",
                        help="first stop watching everything, and forget what was logged")
    parser.add_argument("--all", action="store_true",
                        help=f"print every place that an instruction reached, not only {SHOWN_PLACES}")
    parser.add_argument("--port", type=int, default=8080)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    client = ReduxClient(port=args.port)
    try:
        targets = find_targets(args.game, args.targets)
        if args.clear:
            client.watch_clear()
        started = sum(client.watch(address, size) for address, size in merge(targets))
        if started:
            print(f"started watching {started} ranges")
        try:
            for step in args.steps:
                print(run_step(client, step))
        finally:
            accesses, dropped = parse_log(client.watch_log())
            lines = report(accesses, Labels(targets), args.all)
            print("\n".join(lines) if lines else "nothing used these bytes")
            if dropped:
                print(f"warning: the log is full, and left out {dropped} accesses: use --clear", file=sys.stderr)
    except (FieldError, LinkError, PngError, StepError, TargetError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
