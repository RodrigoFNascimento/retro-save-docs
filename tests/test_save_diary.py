"""Tests for saving to a diary through the game's screens, with a fake emulator and synthetic images."""

from __future__ import annotations

from pathlib import Path

import pytest
from test_load_card import DARK, LIGHT, FakeClient, _png

from retrosave.load_card import Driver, LoadError, ScreenCheck
from retrosave.save_diary import PROFILE, SaveProfile, save

GREY = (120, 120, 120, 255)  # grey levels: DARK 10, ASK 60, GREY 120, LIGHT 200

# Each check has its own reference, so a screenshot of another screen fails it.
TEST_PROFILE = SaveProfile(
    diary_zone="pick_menu",
    open_press=("CROSS", 3, 120),
    menu=ScreenCheck("menu.png", (0, 0, 4, 4), 25.0),
    menu_cursor=ScreenCheck("menu.png", (0, 0, 4, 2), 25.0),
    menu_row=1, menu_row_step=1, sleep_wait=1000,
    card_slots=ScreenCheck("slots.png", (0, 0, 4, 4), 25.0), slot_wait=300,
    diaries=ScreenCheck("list.png", (0, 0, 4, 4), 25.0),
    diary_cursor=ScreenCheck("list.png", (0, 0, 4, 2), 25.0),
    diary_row_step=1, diary_count=3, choose_wait=150,
    overwrite=ScreenCheck("overwrite.png", (0, 0, 4, 4), 25.0),
    overwrite_yes=ScreenCheck("overwrite.png", (0, 0, 4, 2), 25.0),
    cursor_wait=20, room_bytes=1000, room_wait=120, room_tries=3,
)
MENU, SLOTS, LIST, ASK = _png(LIGHT), _png(DARK), _png(GREY), _png((60, 60, 60, 255))
ROOM = b"x" * 2000


@pytest.fixture
def screens(tmp_path: Path) -> Path:
    for name, png in (("menu.png", MENU), ("slots.png", SLOTS), ("list.png", LIST), ("overwrite.png", ASK)):
        (tmp_path / name).write_bytes(png)
    return tmp_path


def _driver(client, screens, lines=None):
    return Driver(client, screens, log=(lines.append if lines is not None else lambda line: None))


def test_save_over_a_diary_answers_yes(screens):
    client = FakeClient([MENU, MENU, MENU, SLOTS, LIST, LIST, ASK, ASK, ROOM])
    lines = []
    save(_driver(client, screens, lines), TEST_PROFILE, diary=2)
    assert client.presses == ["CROSS", "DOWN", "CROSS", "CROSS", "DOWN", "CROSS", "UP", "CROSS"]
    assert not client.screens
    assert any("asks to overwrite diary 2" in line for line in lines)


def test_save_to_an_empty_diary_in_card_slot_2(screens):
    client = FakeClient([MENU, MENU, MENU, SLOTS, LIST, LIST, MENU, ROOM])
    lines = []
    save(_driver(client, screens, lines), TEST_PROFILE, diary=3, card_slot=2)
    assert client.presses == ["CROSS", "DOWN", "CROSS", "DOWN", "CROSS", "DOWN", "DOWN", "CROSS"]
    assert any("diary 3 was empty" in line for line in lines)


@pytest.mark.parametrize("shots, message", [
    ([SLOTS], "the diary's menu didn't show"),
    ([MENU, MENU, MENU, MENU], "memory card slots didn't show"),
    ([MENU, MENU, MENU, SLOTS, SLOTS], "list of diaries to save to didn't show"),
    ([MENU, MENU, MENU, SLOTS, LIST, LIST, ASK, LIST], "cursor on Yes didn't show"),
    ([MENU, MENU, MENU, SLOTS, LIST, LIST, ASK, ASK, b"x", b"x", b"x"], "no room after 3 checks"),
])
def test_save_stops_where_the_screen_is_wrong(screens, shots, message):
    with pytest.raises(LoadError, match=message):
        save(_driver(FakeClient(shots), screens), TEST_PROFILE, diary=1)


def test_save_needs_a_diary_and_card_slot_that_exist(screens):
    with pytest.raises(LoadError, match="no diary 4"):
        save(_driver(FakeClient([]), screens), TEST_PROFILE, diary=4)
    with pytest.raises(LoadError, match="card slot"):
        save(_driver(FakeClient([]), screens), TEST_PROFILE, diary=1, card_slot=3)


def test_harvest_moons_boxes_fit_the_screen():
    checks = [PROFILE.menu, PROFILE.card_slots, PROFILE.diaries, PROFILE.overwrite, PROFILE.overwrite_yes]
    checks.append(ScreenCheck("", PROFILE.menu_cursor.box, 0, (0, PROFILE.menu_row * PROFILE.menu_row_step)))
    checks.append(ScreenCheck("", PROFILE.diary_cursor.box, 0,
                              (0, (PROFILE.diary_count - 1) * PROFILE.diary_row_step)))
    for check in checks:
        left, top, right, bottom = check.box
        dx, dy = check.offset
        assert 0 <= left + dx < right + dx <= 320 and 0 <= top + dy < bottom + dy <= 240
