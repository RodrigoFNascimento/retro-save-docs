"""Load a memory card into PCSX-Redux and wait until the game shows a room.

Usage:
    load-card CARD [--game GAME] [--pick N] [--save-state SLOT] [--list-state SLOT]
              [--screens DIR] [--keep-screens DIR] [--watch]
    load-card --from-list SLOT [--pick N] [--game GAME] [--save-state SLOT]
    load-card --no-restart [--game GAME] [--save-state SLOT]

PCSX-Redux reads the card in slot 1 only when it starts, so the script stops
the emulator, copies CARD into its memcards folder, starts it again with that
card and the control script, and waits until its web server answers from the
new emulator. Then it drives the game's own way from the title to a loaded
save, which a GameProfile describes: for Harvest Moon: Back to Nature, it
presses START until the title menu shows, picks Continue and the card, checks
that the diary list shows, picks the first diary, and takes a screenshot every
120 frames until one is large enough to be a room.

The title menu and the diary list are recognized by comparing a part of the
screen with reference screenshots in the game's local screens folder. They
are screenshots of the game, so they stay in local/ and are never committed.

To test several edited saves without starting the emulator for each, put them
on one card, and load it with --list-state, which saves a state at the list
of saves. Then --from-list loads any of them, --pick N for the Nth, from there.

CARD is a path to a .mcd file, or the name of a card in the game's edited/ or
cards/ folder under local/games/GAME/, without .mcd.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from retrosave.emulator_link import LinkError, ReduxClient
from retrosave.screen import Image, PngError, decode_png

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local"
EMULATOR_DIR = LOCAL / "emulators" / "pcsx-redux"
CONTROL_SCRIPT = ROOT / "src" / "retrosave" / "lua" / "pcsx_redux_control.lua"
WATCH_SCRIPT = CONTROL_SCRIPT.with_name("pcsx_redux_watch.lua")  # loads the control script too
# The emulator runs from an image named pcsx-redux.main, without .exe, which
# pcsx-redux.exe starts.
PROCESS_NAMES = ("pcsx-redux.main", "pcsx-redux.exe")
START_TIMEOUT = 60.0  # seconds for the new emulator's web server to answer
STALL_TIMEOUT = 30.0  # seconds without a new frame before the game counts as stopped
LIST_WAIT = 14  # frames between presses in the list of saves, and after its state loads
NEW_EMULATOR_FRAMES = 600  # a new emulator's control script has counted fewer frames than this


class LoadError(Exception):
    """The game didn't reach the screen that the next step needs."""


class StoppedError(LoadError):
    """The game stopped counting frames, so only a restart helps."""


@dataclass(frozen=True)
class ScreenCheck:
    """A part of the screen that must match a reference screenshot."""

    reference: str  # the file name in the screens folder
    box: tuple[int, int, int, int]  # left, top, right, bottom; right and bottom excluded
    limit: float  # the largest mean difference, in grey levels, that still matches
    # Where the screenshot's box sits relative to the reference's, such as a
    # cursor on a lower row of a list.
    offset: tuple[int, int] = (0, 0)


@dataclass(frozen=True)
class GameProfile:
    disc: str  # the disc image, relative to local/games/GAME/
    bios: str  # the BIOS, relative to local/
    boot_frames: int  # frames from the start to the title screen
    title: ScreenCheck
    title_press: str
    title_wait: int
    title_presses: int
    # Steps from the title menu to the list of saves: (button, frames to wait after it).
    to_saves: tuple[tuple[str, int], ...]
    saves: ScreenCheck
    pick_save: tuple[tuple[str, int], ...]
    room_bytes: int  # a screenshot of a room is larger than this
    room_wait: int
    room_tries: int
    # Saves in one column of the list, where it has more than one column.
    rows: int | None = None


# Harvest Moon: Back to Nature, SLUS-01115, as E068 and E069 loaded their cards.
PROFILES = {
    "harvest-moon-back-to-nature": GameProfile(
        disc="disc/HARVESTMOON.iso",
        bios="bios/SCPH101.BIN",
        boot_frames=1500,
        title=ScreenCheck("title-menu.png", (95, 140, 230, 165), 8.0),
        title_press="START",
        title_wait=90,
        title_presses=12,
        to_saves=(("CROSS", 720), ("CROSS", 300)),
        saves=ScreenCheck("diary-list.png", (40, 0, 280, 110), 25.0),
        pick_save=(("CROSS", 150),),
        room_bytes=60_000,
        room_wait=120,
        room_tries=20,
    ),
    # Suikoden, SLUS-00292 Rev 1, as E012 loaded its cards. The title menu
    # opens on "Continue game". "Load file?" takes a second press, and
    # "Loading file" stays over the sky for some 300 frames.
    "suikoden": GameProfile(
        disc="disc/Suikoden (v1.1).cue",
        bios="bios/SCPH101.BIN",
        boot_frames=1500,
        title=ScreenCheck("redux-title-menu.png", (90, 100, 222, 134), 8.0),
        title_press="START",
        title_wait=90,
        title_presses=16,
        to_saves=(("CROSS", 600),),
        saves=ScreenCheck("redux-file-list.png", (28, 28, 120, 58), 25.0),
        pick_save=(("CROSS", 90), ("CROSS", 600)),
        room_bytes=20_000,
        room_wait=120,
        room_tries=20,
    ),
    # Suikoden II, SLUS-00958, as E003 loaded its first save. The title menu
    # opens on CONTINUE, and "Okay to load this file?" takes a second press.
    "suikoden-ii": GameProfile(
        disc="disc/Suikoden II.cue",
        bios="bios/SCPH101.BIN",
        boot_frames=1500,
        title=ScreenCheck("title-menu.png", (108, 144, 218, 176), 14.0),
        title_press="START",
        title_wait=90,
        title_presses=16,
        to_saves=(("CROSS", 420), ("CROSS", 300)),
        saves=ScreenCheck("file-list.png", (40, 14, 280, 40), 25.0),
        pick_save=(("CROSS", 90), ("CROSS", 500)),
        room_bytes=20_000,
        room_wait=60,
        room_tries=20,
        rows=3,
    ),
}


def grey(image: Image, x: int, y: int) -> float:
    """A pixel's grey level, weighted as Pillow's convert("L") weighs it."""
    r, g, b = image.rgb(x, y)
    return (r * 299 + g * 587 + b * 114) / 1000


def difference(image: Image, reference: Image, box: tuple[int, int, int, int],
               offset: tuple[int, int] = (0, 0)) -> float:
    """The mean difference in grey levels between a box of the reference and
    the same box of the image, moved by `offset`."""
    left, top, right, bottom = box
    dx, dy = offset
    total = 0.0
    for y in range(top, bottom):
        for x in range(left, right):
            total += abs(grey(image, x + dx, y + dy) - grey(reference, x, y))
    return total / ((right - left) * (bottom - top))


def find_card(card: str, game: str, local: Path = LOCAL) -> Path:
    path = Path(card)
    if path.suffix.lower() == ".mcd" and path.is_file():
        return path
    for folder in ("edited", "cards"):
        candidate = local / "games" / game / folder / f"{card}.mcd"
        if candidate.is_file():
            return candidate
    raise LoadError(f"no card {card}: give a .mcd file, or a card's name in "
                    f"local/games/{game}/edited/ or cards/")


def launch_arguments(profile: GameProfile, game: str, card_name: str,
                     emulator_dir: Path = EMULATOR_DIR, watch: bool = False) -> list[str]:
    """PCSX-Redux's arguments, with paths relative to its folder, as the emulator setup gives them.

    With `watch`, it runs with what breakpoints need, and with the watch script.
    """
    def relative(path: Path) -> str:
        return os.path.relpath(path, emulator_dir)
    return [
        "-portable",
        "-bios", relative(LOCAL / profile.bios),
        "-iso", relative(LOCAL / "games" / game / profile.disc),
        "-memcard1", str(Path("memcards") / card_name),
        "-webserver",
        *(("-interpreter", "-debugger") if watch else ()),
        "-dofile", relative(WATCH_SCRIPT if watch else CONTROL_SCRIPT),
        "-run",
    ]


class Driver:
    """Drive a game through a ReduxClient, and stop when it stops counting frames."""

    def __init__(self, client: ReduxClient, screens: Path, keep: Path | None = None,
                 stall_timeout: float = STALL_TIMEOUT, log=print) -> None:
        self.client = client
        self.screens = screens
        self.keep = keep
        self.stall_timeout = stall_timeout
        self.log = log
        self.shots = 0

    def wait(self, count: int) -> int:
        end = self.client.frames() + count
        last, last_change = None, time.monotonic()
        while (now := self.client.frames()) < end:
            if now != last:
                last, last_change = now, time.monotonic()
            elif time.monotonic() - last_change > self.stall_timeout:
                raise StoppedError(f"the game stopped at frame {now}: no new frame in {self.stall_timeout:.0f} s")
            time.sleep(0.02)
        return now

    def press(self, button: str, wait: int, frames: int = 10) -> None:
        self.client.press(button, frames)
        self.wait(frames + wait)

    def screenshot(self, label: str) -> bytes:
        png = self.client.screenshot()
        self.shots += 1
        if self.keep is not None:
            self.keep.mkdir(parents=True, exist_ok=True)
            (self.keep / f"{self.shots:02}-{label}.png").write_bytes(png)
        return png

    def wait_for_room(self, room_bytes: int, room_wait: int, room_tries: int) -> int:
        """Take a screenshot every room_wait frames until one is larger than room_bytes."""
        for tries in range(1, room_tries + 1):
            frame = self.wait(room_wait)
            size = len(self.screenshot("room"))
            if size > room_bytes:
                self.log(f"in a room at frame {frame}, after {tries} checks ({size} bytes)")
                return frame
        raise LoadError(f"no room after {room_tries} checks of {room_wait} frames "
                        f"(last screenshot {size} bytes); an event over a black screen looks the same, "
                        "so look at the screen or read RAM before you call the game stuck")

    def matches(self, check: ScreenCheck, label: str) -> tuple[bool, float]:
        path = self.screens / check.reference
        try:
            reference = decode_png(path.read_bytes())
        except OSError as error:
            raise LoadError(f"no reference screenshot {path}: {error}") from error
        shown = decode_png(self.screenshot(label))
        score = difference(shown, reference, check.box, check.offset)
        return score <= check.limit, score

    def load(self, profile: GameProfile, save_state: int | None = None, pick: int = 1,
             list_state: int | None = None) -> int:
        """From a newly started game to a room; returns the frame count there."""
        self.open_list(profile)
        if list_state is not None:
            self.client.save_state(list_state)
            self.log(f"saved state {list_state} at the list of saves")
        return self.pick(profile, pick, save_state)

    def load_from_list(self, profile: GameProfile, list_state: int, pick: int = 1,
                       save_state: int | None = None) -> int:
        """From a save state at the list of saves to a room, on the same card."""
        self.client.load_state(list_state)
        self.wait(LIST_WAIT)
        return self.pick(profile, pick, save_state)

    def open_list(self, profile: GameProfile) -> None:
        """From a newly started game to the list of saves."""
        self.wait(profile.boot_frames)
        for presses in range(1, profile.title_presses + 1):
            self.press(profile.title_press, profile.title_wait)
            found, score = self.matches(profile.title, "title")
            if found:
                self.log(f"title menu after {presses} presses of {profile.title_press} (difference {score:.1f})")
                break
        else:
            raise LoadError(f"no title menu after {profile.title_presses} presses (last difference {score:.1f})")
        for button, wait in profile.to_saves:
            self.press(button, wait)
        found, score = self.matches(profile.saves, "saves")
        if not found:
            raise LoadError(f"the list of saves didn't show (difference {score:.1f})")
        self.log(f"list of saves shown (difference {score:.1f})")

    def pick(self, profile: GameProfile, number: int = 1, save_state: int | None = None) -> int:
        """Load the save with this number, counted from 1, from the list of saves."""
        columns, down = divmod(number - 1, profile.rows or number)
        for button in ["RIGHT"] * columns + ["DOWN"] * down:
            self.press(button, LIST_WAIT, 4)
        for button, wait in profile.pick_save:
            self.press(button, wait)
        frame = self.wait_for_room(profile.room_bytes, profile.room_wait, profile.room_tries)
        if save_state is not None:
            self.client.save_state(save_state)
            self.log(f"saved state {save_state}")
        return frame


def stop_emulator() -> None:
    for name in PROCESS_NAMES:
        subprocess.run(["taskkill", "/F", "/IM", name], capture_output=True, check=False)


def answers(client: ReduxClient) -> int | None:
    try:
        return client.frames()
    except (LinkError, ValueError):
        return None


def restart(profile: GameProfile, game: str, card: Path, client: ReduxClient,
            emulator_dir: Path = EMULATOR_DIR, watch: bool = False) -> None:
    """Stop PCSX-Redux, copy the card in, start it again, and wait for the new web server."""
    stop_emulator()
    deadline = time.monotonic() + START_TIMEOUT
    while answers(client) is not None:
        if time.monotonic() > deadline:
            raise LoadError("the old emulator's web server still answers on its port")
        time.sleep(0.5)
    target = emulator_dir / "memcards" / card.name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(card, target)
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    arguments = launch_arguments(profile, game, card.name, emulator_dir, watch)
    subprocess.Popen([str(emulator_dir / "pcsx-redux.exe"), *arguments],
                     cwd=emulator_dir, creationflags=flags,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while (frames := answers(client)) is None:
        if time.monotonic() > deadline:
            raise LoadError(f"PCSX-Redux's web server didn't answer within {START_TIMEOUT:.0f} s")
        time.sleep(0.5)
    if frames >= NEW_EMULATOR_FRAMES:
        raise LoadError(f"the emulator that answers has counted {frames} frames: is an old one still running?")


def _positive(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("count saves from 1")
    return number


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Load a memory card into PCSX-Redux and wait until the game shows a room."
    )
    parser.add_argument("card", nargs="?", help="a .mcd file, or a card's name in the game's edited/ or cards/ folder")
    parser.add_argument("--game", default="harvest-moon-back-to-nature", choices=sorted(PROFILES))
    parser.add_argument("--screens", type=Path,
                        help="the reference screenshots' folder; local/games/GAME/screens by default")
    parser.add_argument("--save-state", type=int, metavar="SLOT",
                        help="save a state in this slot once a room shows")
    parser.add_argument("--pick", type=_positive, default=1, metavar="N",
                        help="load the Nth save of the list, counted from 1; tested on Suikoden only")
    parser.add_argument("--list-state", type=int, metavar="SLOT",
                        help="save a state in this slot at the list of saves, for --from-list")
    parser.add_argument("--from-list", type=int, metavar="SLOT",
                        help="load the state that --list-state saved, instead of starting the emulator again")
    parser.add_argument("--keep-screens", type=Path, metavar="DIR",
                        help="write each screenshot that the script takes to DIR, to see where it stopped")
    parser.add_argument("--no-restart", action="store_true",
                        help="don't restart: drive the emulator that is running from its start, without a card")
    parser.add_argument("--watch", action="store_true",
                        help="start the emulator with breakpoints and the watch script, for watch-code")
    parser.add_argument("--port", type=int, default=8080)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.from_list is not None and (args.card or args.no_restart or args.list_state is not None):
        parser.error("--from-list uses the card in the running emulator: "
                     "leave out the card, --no-restart, and --list-state")
    if args.card is None and not args.no_restart and args.from_list is None:
        parser.error("give a card, or --no-restart or --from-list to drive the emulator that is running")
    if args.watch and args.card is None:
        parser.error("--watch starts the emulator again, so it needs a card")
    profile = PROFILES[args.game]
    client = ReduxClient(port=args.port)
    screens = args.screens or LOCAL / "games" / args.game / "screens"
    try:
        driver = Driver(client, screens, args.keep_screens)
        if args.from_list is not None:
            driver.load_from_list(profile, args.from_list, args.pick, args.save_state)
            return 0
        if not args.no_restart:
            card = find_card(args.card, args.game)
            restart(profile, args.game, card, client, watch=args.watch)
            print(f"PCSX-Redux started with {card.name}")
        driver.load(profile, args.save_state, args.pick, args.list_state)
    except LoadError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except (LinkError, PngError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
