"""Tests for loading a card through the game's screens, with a fake emulator and synthetic images."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from retrosave.load_card import (
    PROFILES,
    Driver,
    GameProfile,
    LoadError,
    ScreenCheck,
    difference,
    find_card,
    launch_arguments,
    main,
)
from retrosave.screen import decode_png
from test_screen import make_png

DARK, LIGHT = (10, 10, 10, 255), (200, 200, 200, 255)


def _png(color, width=4, height=4) -> bytes:
    return make_png([[color] * width for _ in range(height)])


PROFILE = GameProfile(
    disc="disc/GAME.iso", bios="bios/BIOS.BIN", boot_frames=100,
    title=ScreenCheck("title.png", (0, 0, 4, 2), 8.0), title_press="START", title_wait=90, title_presses=3,
    to_saves=(("CROSS", 720), ("CROSS", 300)),
    saves=ScreenCheck("saves.png", (0, 0, 4, 4), 25.0), pick_save=(("CROSS", 150),),
    room_bytes=1000, room_wait=120, room_tries=3,
)


class FakeClient:
    """Counts frames as the game would, and returns the screenshots it's given, in turn."""

    def __init__(self, screens: list[bytes], stall_at: int | None = None) -> None:
        self.frame = 0
        self.screens = list(screens)
        self.presses: list[str] = []
        self.states: list[int] = []
        self.stall_at = stall_at

    def frames(self) -> int:
        if self.stall_at is None or self.frame < self.stall_at:
            self.frame += 50
        return self.frame

    def press(self, button: str, frames: int = 10) -> str:
        self.presses.append(button)
        return "OK"

    def screenshot(self) -> bytes:
        return self.screens.pop(0)

    def save_state(self, slot: int) -> str:
        self.states.append(slot)
        return "OK"

    def load_state(self, slot: int) -> str:
        self.presses.append(f"load {slot}")
        return "OK"


@pytest.fixture
def screens(tmp_path: Path) -> Path:
    (tmp_path / "title.png").write_bytes(_png(LIGHT))
    (tmp_path / "saves.png").write_bytes(_png(DARK))
    return tmp_path


def test_difference_is_the_mean_grey_difference_in_the_box():
    light, dark = decode_png(_png(LIGHT)), decode_png(_png(DARK))
    assert difference(light, light, (0, 0, 4, 4)) == 0
    assert difference(light, dark, (0, 0, 2, 2)) == pytest.approx(190)


def test_load_goes_from_the_title_to_a_room(screens):
    room = b"x" * 2000
    client = FakeClient([_png(DARK), _png(LIGHT), _png(DARK), b"x" * 10, room])
    lines = []
    frame = Driver(client, screens, log=lines.append).load(PROFILE, save_state=3)
    assert client.presses == ["START", "START", "CROSS", "CROSS", "CROSS"]
    assert client.states == [3]
    assert frame > 0 and not client.screens
    assert lines[0].startswith("title menu after 2 presses")
    assert lines[-2].startswith("in a room") and "after 2 checks" in lines[-2]


def test_load_picks_a_save_and_keeps_a_state_at_the_list(screens):
    client = FakeClient([_png(LIGHT), _png(DARK), b"x" * 2000])
    Driver(client, screens, log=lambda _: None).load(PROFILE, pick=3, list_state=7)
    assert client.presses == ["START", "CROSS", "CROSS", "DOWN", "DOWN", "CROSS"]
    assert client.states == [7]


def test_pick_moves_by_columns_where_the_list_has_them(screens):
    client = FakeClient([_png(LIGHT), _png(DARK), b"x" * 2000])
    Driver(client, screens, log=lambda _: None).load(replace(PROFILE, rows=3), pick=6)
    assert client.presses == ["START", "CROSS", "CROSS", "RIGHT", "DOWN", "DOWN", "CROSS"]


def test_load_from_list_skips_the_title(screens):
    client = FakeClient([b"x" * 2000])
    Driver(client, screens, log=lambda _: None).load_from_list(PROFILE, 7, pick=2, save_state=5)
    assert client.presses == ["load 7", "DOWN", "CROSS"]
    assert client.states == [5]


@pytest.mark.parametrize("arguments", [["card", "--from-list", "7"], ["--from-list", "7", "--no-restart"],
                                       ["card", "--pick", "0"], []])
def test_arguments_that_do_not_fit_are_refused(arguments):
    with pytest.raises(SystemExit):
        main(arguments)


def test_load_keeps_each_screenshot(screens, tmp_path):
    keep = tmp_path / "kept"
    client = FakeClient([_png(LIGHT), _png(DARK), b"x" * 2000])
    Driver(client, screens, keep=keep, log=lambda line: None).load(PROFILE)
    assert sorted(path.name for path in keep.iterdir()) == ["01-title.png", "02-saves.png", "03-room.png"]


@pytest.mark.parametrize("shots, message", [
    ([_png(DARK)] * 3, "no title menu after 3 presses"),
    ([_png(LIGHT), _png(LIGHT)], "list of saves didn't show"),
    ([_png(LIGHT), _png(DARK), b"x", b"x", b"x"], "no room after 3 checks"),
])
def test_load_stops_where_the_screen_is_wrong(screens, shots, message):
    with pytest.raises(LoadError, match=message):
        Driver(FakeClient(shots), screens, log=lambda line: None).load(PROFILE)


def test_load_stops_when_the_game_stops(screens):
    driver = Driver(FakeClient([], stall_at=60), screens, stall_timeout=0.05, log=lambda line: None)
    with pytest.raises(LoadError, match="the game stopped at frame 100"):
        driver.load(PROFILE)


def test_load_needs_the_reference_screenshots(tmp_path):
    with pytest.raises(LoadError, match="no reference screenshot"):
        Driver(FakeClient([_png(LIGHT)]), tmp_path, log=lambda line: None).load(PROFILE)


def test_find_card_takes_a_file_or_a_name_in_edited_or_cards(tmp_path):
    game = tmp_path / "games" / "g"
    (game / "edited").mkdir(parents=True)
    (game / "cards").mkdir()
    (game / "edited" / "e1.mcd").write_bytes(b"")
    (game / "cards" / "c1.mcd").write_bytes(b"")
    assert find_card("e1", "g", tmp_path) == game / "edited" / "e1.mcd"
    assert find_card("c1", "g", tmp_path) == game / "cards" / "c1.mcd"
    assert find_card(str(game / "cards" / "c1.mcd"), "g", tmp_path) == game / "cards" / "c1.mcd"
    with pytest.raises(LoadError):
        find_card("none", "g", tmp_path)


def test_launch_arguments_are_relative_to_the_emulator_folder():
    arguments = launch_arguments(PROFILES["harvest-moon-back-to-nature"], "harvest-moon-back-to-nature", "e1.mcd")
    paths = {flag: arguments[arguments.index(flag) + 1] for flag in ("-bios", "-iso", "-memcard1", "-dofile")}
    assert Path(paths["-bios"]) == Path("../../bios/SCPH101.BIN")
    assert Path(paths["-iso"]) == Path("../../games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso")
    assert Path(paths["-memcard1"]) == Path("memcards/e1.mcd")
    assert Path(paths["-dofile"]) == Path("../../../src/retrosave/lua/pcsx_redux_control.lua")
    assert arguments[0] == "-portable" and arguments[-1] == "-run" and "-webserver" in arguments
