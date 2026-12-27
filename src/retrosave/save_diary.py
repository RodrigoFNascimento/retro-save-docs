"""Save Harvest Moon: Back to Nature to a diary in PCSX-Redux, and wait for the morning.

Usage:
    save-diary DIARY [--card-slot N] [--no-walk] [--screens DIR] [--keep-screens DIR]
               [--nights N] [--show FIELD ...] [--stopped FILE]

With the farmer in his house, the script walks him to the diary with the
route script's walk, opens it, chooses "Make diary entry and then sleep",
picks the memory card slot and diary DIARY, 1 to 3, answers Yes when the game
asks to overwrite a diary, and waits until a screenshot is the size of a room.
Before each press it checks the screen against reference screenshots in the
game's local screens folder, as load-card does, so that a lost press stops the
script instead of choosing the wrong row.

With --nights, it does so N nights in a row, over the same diary. --show names
a field as card-fields does, and prints its value in RAM before and after each
night. When a morning event has taken the farmer out of his house, or a night
fails in another way, the script writes a screenshot to --stopped and stops.

The game writes the card file in PCSX-Redux's memcards folder; copy it to the
game's cards folder to keep it.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from retrosave.area_zones import Area, Zone, read_area
from retrosave.card_fields import FieldError, Spec, load_spec, ram_address, ram_reader, show
from retrosave.emulator_link import LinkError, ReduxClient
from retrosave.load_card import LOCAL, Driver, LoadError, ScreenCheck
from retrosave.routes import DEFAULT_TOLERANCE, RouteError, go_to_zone
from retrosave.screen import PngError

GAME = "harvest-moon-back-to-nature"
STOPPED = LOCAL / "scratch" / "save-diary-stopped.png"


@dataclass(frozen=True)
class SaveProfile:
    diary_zone: str  # the kind of the zone where X opens the diary
    open_press: tuple[str, int, int]  # button, frames held, frames to wait after
    menu: ScreenCheck  # the diary's menu, whichever row the cursor is on
    menu_cursor: ScreenCheck  # the cursor on the menu's first row
    menu_row: int  # the row of "Make diary entry and then sleep", from 0
    menu_row_step: int  # pixels between the menu's rows
    sleep_wait: int  # frames from choosing the row to the card slots
    card_slots: ScreenCheck
    slot_wait: int  # frames from choosing a card slot to the list of diaries
    diaries: ScreenCheck  # the list of diaries to save to
    diary_cursor: ScreenCheck  # the cursor on the first diary
    diary_row_step: int
    diary_count: int
    choose_wait: int  # frames from choosing a diary to the overwrite question
    overwrite: ScreenCheck  # the question whether to overwrite the diary
    overwrite_yes: ScreenCheck  # the question's cursor on Yes
    cursor_wait: int  # frames after each press that moves a cursor
    room_bytes: int
    room_wait: int
    room_tries: int


# Harvest Moon: Back to Nature, SLUS-01115, as E070 saved. The boxes are on
# the 320x240 screenshots that PCSX-Redux takes. A box of sparse text scores
# 14 to 38 against another screen and 0 to 3 against its own, so text boxes
# match up to 8. A cursor scores up to 13 on the right row, where the row's
# own background differs a little, and about 40 on a wrong one.
PROFILE = SaveProfile(
    diary_zone="pick_menu",
    open_press=("CROSS", 3, 120),
    menu=ScreenCheck("diary-menu.png", (30, 14, 185, 100), 8.0),
    menu_cursor=ScreenCheck("diary-menu.png", (10, 22, 26, 40), 20.0),
    menu_row=1,
    menu_row_step=28,
    sleep_wait=1000,
    card_slots=ScreenCheck("save-card-slots.png", (96, 72, 268, 104), 8.0),
    slot_wait=300,
    diaries=ScreenCheck("save-list.png", (54, 181, 88, 193), 8.0),
    diary_cursor=ScreenCheck("save-list.png", (40, 22, 60, 40), 20.0),
    diary_row_step=49,
    diary_count=3,
    choose_wait=150,
    overwrite=ScreenCheck("save-overwrite.png", (30, 166, 160, 180), 8.0),
    overwrite_yes=ScreenCheck("save-overwrite.png", (18, 198, 44, 214), 20.0),
    cursor_wait=20,
    room_bytes=60_000,
    room_wait=120,
    room_tries=30,
)


def _moved(check: ScreenCheck, rows: int, step: int) -> ScreenCheck:
    return ScreenCheck(check.reference, check.box, check.limit, (0, rows * step))


def _expect(driver: Driver, check: ScreenCheck, label: str, what: str) -> None:
    found, score = driver.matches(check, label)
    if not found:
        raise LoadError(f"{what} didn't show (difference {score:.1f})")
    driver.log(f"{what} shown (difference {score:.1f})")


def save(driver: Driver, profile: SaveProfile, diary: int, card_slot: int = 1) -> int:
    """From the open diary's zone to the next morning; returns the frame count there."""
    if not 1 <= diary <= profile.diary_count:
        raise LoadError(f"no diary {diary}: give 1 to {profile.diary_count}")
    if card_slot not in (1, 2):
        raise LoadError("the card slot is 1 or 2")
    button, frames, wait = profile.open_press
    driver.press(button, wait, frames)
    _expect(driver, profile.menu, "menu", "the diary's menu")
    _expect(driver, profile.menu_cursor, "menu", "the menu's cursor on the first row")
    for _ in range(profile.menu_row):
        driver.press("DOWN", profile.cursor_wait)
    _expect(driver, _moved(profile.menu_cursor, profile.menu_row, profile.menu_row_step), "menu",
            '"Make diary entry and then sleep" under the cursor')
    driver.press("CROSS", profile.sleep_wait)
    _expect(driver, profile.card_slots, "slots", "the memory card slots")
    if card_slot == 2:
        driver.press("DOWN", profile.cursor_wait)
    driver.press("CROSS", profile.slot_wait)
    _expect(driver, profile.diaries, "diaries", "the list of diaries to save to")
    for _ in range(diary - 1):
        driver.press("DOWN", profile.cursor_wait)
    _expect(driver, _moved(profile.diary_cursor, diary - 1, profile.diary_row_step), "diaries",
            f"the cursor on diary {diary}")
    driver.press("CROSS", profile.choose_wait)
    asked, score = driver.matches(profile.overwrite, "overwrite")
    if asked:
        driver.log(f"the game asks to overwrite diary {diary} (difference {score:.1f})")
        driver.press("UP", profile.cursor_wait)
        _expect(driver, profile.overwrite_yes, "overwrite", "the cursor on Yes")
        driver.press("CROSS", 0)
    else:
        driver.log(f"no overwrite question (difference {score:.1f}): diary {diary} was empty")
    return driver.wait_for_room(profile.room_bytes, profile.room_wait, profile.room_tries)


def find_diary(client: ReduxClient, profile: SaveProfile) -> tuple[Area, Zone]:
    area = read_area(client)
    try:
        return area, area.find(profile.diary_zone)
    except KeyError as error:
        raise LoadError(f"no diary here ({error.args[0]}): is the farmer in his house?") from error


def walk_to_diary(client: ReduxClient, profile: SaveProfile) -> None:
    area, zone = find_diary(client, profile)
    go_to_zone(client, area, zone, DEFAULT_TOLERANCE)


def read_fields(client: ReduxClient, spec: Spec, paths: list[str]) -> dict[str, str]:
    """Each field's value in RAM, as card-fields prints it, all from one read."""
    lines: list[str] = []
    if paths:
        show(spec, paths, ram_reader(client), lines.append)
    return dict(line.split(": ", 1) for line in lines)


def night_line(night: int, before: dict[str, str], after: dict[str, str]) -> str:
    """One night's fields on one line: a changed one as "old -> new", another as its value."""
    parts = []
    for field, old in before.items():
        new = after[field]
        parts.append(f"{field.split(' @')[0]} {old}" + (f" -> {new}" if new != old else ""))
    return f"night {night}: " + "; ".join(parts or ["slept"])


def sleep_nights(nights: int, sleep: Callable[[], object], read: Callable[[], dict[str, str]],
                 check_morning: Callable[[], object], out=print) -> None:
    """Sleep night after night, and print one line for each.

    The fields are read again before each night, because the farmer's morning
    can change them. A morning event stops the run after its night's line.
    """
    for night in range(1, nights + 1):
        before = read()
        try:
            sleep()
        except (LoadError, RouteError) as error:
            raise LoadError(f"night {night} of {nights} failed: {error}") from error
        out(night_line(night, before, read()))
        try:
            check_morning()
        except LoadError as error:
            raise LoadError(f"stopped on the morning after night {night} of {nights}: {error}") from error


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Save Harvest Moon: Back to Nature to a diary in PCSX-Redux, and wait for the morning."
    )
    parser.add_argument("diary", type=int, help="the diary to save to, 1 to 3")
    parser.add_argument("--card-slot", type=int, default=1, choices=(1, 2))
    parser.add_argument("--no-walk", action="store_true",
                        help="don't walk to the diary: the farmer already stands where X opens it")
    parser.add_argument("--screens", type=Path,
                        help="the reference screenshots' folder; local/games/GAME/screens by default")
    parser.add_argument("--keep-screens", type=Path, metavar="DIR",
                        help="write each screenshot that the script takes to DIR")
    parser.add_argument("--nights", type=int, default=1, metavar="N",
                        help="sleep N nights in a row, over the same diary (default: 1)")
    parser.add_argument("--show", action="append", default=[], metavar="FIELD",
                        help="print this field's value in RAM before and after each night, such as "
                        "villagers[3].affection; repeat for more")
    parser.add_argument("--stopped", type=Path, default=STOPPED, metavar="FILE",
                        help="where the screenshot goes when a run of nights stops early "
                        "(default: local/scratch/save-diary-stopped.png)")
    parser.add_argument("--port", type=int, default=8080)
    return parser


def run_nights(client: ReduxClient, driver: Driver, args: argparse.Namespace, spec: Spec) -> None:
    """Sleep args.nights nights; on a stop, print the last night's steps and take a screenshot."""
    steps: list[str] = []
    driver.log = steps.append

    def sleep() -> None:
        steps.clear()
        if not args.no_walk:
            area, zone = find_diary(client, PROFILE)
            go_to_zone(client, area, zone, DEFAULT_TOLERANCE, out=steps.append)
        save(driver, PROFILE, args.diary, args.card_slot)

    def check_morning() -> None:
        if args.nights > 1:
            find_diary(client, PROFILE)

    try:
        sleep_nights(args.nights, sleep, lambda: read_fields(client, spec, args.show), check_morning,
                     out=lambda line: print(line, flush=True))
    except LoadError:
        print("\n".join(steps))
        args.stopped.parent.mkdir(parents=True, exist_ok=True)
        args.stopped.write_bytes(client.screenshot())
        print(f"screenshot: {args.stopped}")
        raise


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.nights < 1:
        parser.error("--nights needs at least 1")
    if args.nights > 1 and args.no_walk:
        parser.error("--no-walk works for one night: the farmer wakes away from the diary")
    client = ReduxClient(port=args.port)
    screens = args.screens or LOCAL / "games" / GAME / "screens"
    try:
        driver = Driver(client, screens, args.keep_screens)
        if args.nights > 1 or args.show:
            spec = load_spec()
            for path in args.show:  # a wrong name stops the run before the first night
                for field in spec.leaves(spec.find(path)):
                    ram_address(field.offset, field.size)
            run_nights(client, driver, args, spec)
        else:
            if not args.no_walk:
                walk_to_diary(client, PROFILE)
            save(driver, PROFILE, args.diary, args.card_slot)
    except (FieldError, LoadError, RouteError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except (LinkError, PngError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
