"""Run steps in PCSX-Redux, and print each byte of the save's copy in RAM that changes.

Usage:
    probe-save --game GAME [--card CARD] [--sheet FILE] [--all] STEP [STEP ...]

Load a card first, such as with load-card. The steps are redux-control's
buttons, `wait:FRAMES`, `save:SLOT`, and `load:SLOT`, and two more:

    shot        take a screenshot for the sheet
    talk:N      press X N times, 60 frames apart, with a shot after every 10

After each step, the script reads the save's copy in RAM, and prints the bytes
that differ from the previous read, by save offset, as OFFSET:OLD>NEW. With
--card, the first read is compared with that card's save, which shows what
loading it changed. Bytes that change all the time, such as a screen fade, are
left out unless you give --all. --sheet joins the screenshots into one PNG.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from retrosave.emulator_link import LinkError, ReduxClient
from retrosave.load_card import LoadError, find_card
from retrosave.psx_memcard import CardError, read_card
from retrosave.redux_control import StepError, parse_step, run_step
from retrosave.screen import Image, PngError, contact_sheet, decode_png, encode_png

READ_LIMIT = 0x1000
TALK_WAIT = 60
TALK_SHOTS = 10


@dataclass(frozen=True)
class SaveCopy:
    """Where a game keeps its save in RAM, as one unbroken copy."""

    address: int
    offset: int  # the save offset of the first byte
    size: int
    noise: tuple[tuple[int, int], ...]  # save offsets, first and last, that always change


# Suikoden, SLUS-00292 Rev 1: E003 for the copy, E012 and E015 for the noise.
# Suikoden II, SLUS-00958: E002 and E003 for the copy, E003 for the play time.
GAMES = {
    "suikoden": SaveCopy(0x801B8000, 0x284, 0x1D60, ((0x2B4, 0x2B5), (0x1E20, 0x1FE3))),
    "suikoden-ii": SaveCopy(0x800690AE, 0x280, 0x1F50, ((0x1C24, 0x1C29),)),
}


def changes(copy: SaveCopy, old: bytes, new: bytes, noise: bool = False) -> list[tuple[int, int, int]]:
    """The save offset, old value, and new value of each byte that differs."""
    found = []
    for n, (before, after) in enumerate(zip(old, new)):
        offset = copy.offset + n
        quiet = noise or not any(first <= offset <= last for first, last in copy.noise)
        if before != after and quiet:
            found.append((offset, before, after))
    return found


class Probe:
    def __init__(self, client: ReduxClient, copy: SaveCopy, noise: bool = False, log=print) -> None:
        self.client, self.copy, self.noise, self.log = client, copy, noise, log
        self.shots: list[Image] = []
        self.last = self.read()

    def read(self) -> bytes:
        parts = []
        for start in range(0, self.copy.size, READ_LIMIT):
            size = min(READ_LIMIT, self.copy.size - start)
            parts.append(self.client.read(self.copy.address + start, size))
        return b"".join(parts)

    def report(self, label: str) -> None:
        now = self.read()
        if found := changes(self.copy, self.last, now, self.noise):
            text = " ".join(f"{offset:#x}:{old:02x}>{new:02x}" for offset, old, new in found)
            self.log(f"{label}: {text}")
        self.last = now

    def shot(self) -> None:
        self.shots.append(decode_png(self.client.screenshot()))

    def run(self, step: str) -> None:
        name, number = parse_step(step)
        if name == "shot":
            return self.shot()
        if name != "talk":
            run_step(self.client, step)
            return self.report(step)
        for press in range(1, (number or 1) + 1):
            self.client.tap("CROSS", 3, TALK_WAIT)
            self.report(f"talk {press}")
            if press % TALK_SHOTS == 0:
                self.shot()


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run steps in PCSX-Redux, and print each byte of the save's copy in RAM that changes."
    )
    parser.add_argument("steps", nargs="+", metavar="STEP")
    parser.add_argument("--game", required=True, choices=sorted(GAMES))
    parser.add_argument("--card", help="compare the first read with this card's save")
    parser.add_argument("--sheet", type=Path, metavar="FILE", help="join the screenshots into this PNG")
    parser.add_argument("--all", action="store_true", help="also print the bytes that always change")
    parser.add_argument("--port", type=int, default=8080)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    copy = GAMES[args.game]
    try:
        probe = Probe(ReduxClient(port=args.port), copy, args.all)
        if args.card:
            card = read_card(find_card(args.card, args.game).read_bytes())
            save = card.save_bytes(card.find_save())
            probe.last = save[copy.offset : copy.offset + copy.size]
            probe.report("loaded")
        try:
            for step in args.steps:
                probe.run(step)
        finally:
            if args.sheet and probe.shots:
                args.sheet.parent.mkdir(parents=True, exist_ok=True)
                args.sheet.write_bytes(encode_png(contact_sheet(probe.shots)))
                print(f"sheet: {args.sheet}, {len(probe.shots)} screenshots")
    except (CardError, LinkError, LoadError, PngError, StepError, ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
