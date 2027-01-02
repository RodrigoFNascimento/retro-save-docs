"""Tests for the Suikoden save spec, on synthetic bytes only."""

from __future__ import annotations

import struct

import pytest

from retrosave.parsers.suikoden_save import SuikodenSave

COPY_SIZE = 0x2000


def put(copy: bytearray, offset: int, fmt: str, *values: int) -> None:
    struct.pack_into("<" + fmt, copy, offset, *values)


@pytest.fixture
def save() -> SuikodenSave:
    """A save with one known value in each region."""
    copy = bytearray(COPY_SIZE)
    put(copy, 0x208, "B", 12)
    put(copy, 0x20C, "I", 216_000)
    put(copy, 0x210, "H", 0xBEEF)
    put(copy, 0x284, "4B", 5, 2, 1, 3)
    put(copy, 0x28C, "6B", 8, 2, 1, 255, 255, 255)
    put(copy, 0x2A0, "I", 123_456)
    put(copy, 0x2AC, "6B", 1, 255, 255, 255, 255, 255)
    put(copy, 0x2B8, "4B", 3, 0x82, 0x3F, 0xFF)
    put(copy, 0x314 + 0x19, "B", 7)
    put(copy, 0x4FF, "B", 0x80)
    put(copy, 0x518, "B", 8)
    second = 0x518 + 0x50
    put(copy, second, "B", 2)
    put(copy, second + 0x04, "2H", 300, 299)
    put(copy, second + 0x0D, "B", 20)
    put(copy, second + 0x20 + 8 * 4, "4B", 0x1A, 0, 0, 6)
    put(copy, second + 0x4C, "B", 9)
    put(copy, 0x1D78 + 85, "B", 0x53)
    put(copy, 0x1D78 + 107, "B", 0x01)
    put(copy, 0x1E02, "B", 2)
    put(copy, 0x1E10, "I", 215_999)
    put(copy, 0x1E14, "B", 2)
    put(copy, 0x1E18, "4H", 1, 2, 3, 4)
    put(copy, 0x2B4, "H", 0x508)
    put(copy, 0x2F4 + 3, "B", 0x06)
    put(copy, 0x509, "B", 0x02)
    put(copy, 0x1E17, "B", 4)
    put(copy, 0x1E40, "2I", 3, 6)
    put(copy, 0x1FE0, "h2B", 0x100, 1, 0x80)
    put(copy, 0x1FE4, "B", 0xAA)
    changed = bytearray(copy)
    put(changed, 0x2A0, "I", 99)
    return SuikodenSave.from_bytes(bytes(copy + changed))


def test_two_copies(save: SuikodenSave) -> None:
    assert [copy.money for copy in save.copies] == [123_456, 99]


def test_header_and_place(save: SuikodenSave) -> None:
    copy = save.copies[0]
    assert (copy.menu_level, copy.menu_play_time, copy.checksum) == (12, 216_000, 0xBEEF)
    assert (copy.area, copy.screen, copy.zone, copy.party_size) == (5, 2, 1, 3)
    character = SuikodenSave.Character
    assert copy.party_characters[:4] == [
        character.hero,
        character.gremio,
        character.cleo,
        character.none,
    ]
    assert copy.must_stay[0] == character.cleo


def test_castle_vault_and_flags(save: SuikodenSave) -> None:
    copy = save.copies[0]
    assert copy.castle_level == 3
    assert (copy.books_given, copy.paints_before, copy.paints_given) == (0x82, 0x3F, 0xFF)
    assert copy.vault[0x19 - 1] == 7
    assert (sum(copy.vault), len(copy.vault)) == (7, 179)
    assert copy.event_flags[-1] == 0x80


def test_character_records(save: SuikodenSave) -> None:
    hero, second = save.copies[0].characters[:2]
    assert hero.id == SuikodenSave.Character.hero
    assert (second.hp_max, second.hp, second.level) == (300, 299, 20)
    assert second.rune == SuikodenSave.Rune.shrike
    assert (second.items[8].item.value, second.items[8].quantity) == (0x1A, 6)
    assert (len(second.growth), len(second.rune_pieces)) == (6, 5)


def test_recruitment(save: SuikodenSave) -> None:
    recruitment = save.copies[0].recruitment
    fallen = recruitment[85]
    assert (fallen.is_recruited, fallen.is_gone, fallen.is_active) == (True, True, False)
    assert fallen.fell_in_battle == 5
    assert recruitment[107].is_active
    assert not recruitment[0].is_active


def test_settings_and_end(save: SuikodenSave) -> None:
    copy = save.copies[0]
    assert copy.menu_sound == SuikodenSave.MenuSound.animal
    assert copy.play_time == 215_999
    assert copy.message_speed == SuikodenSave.MessageSpeed.slow
    assert copy.card_game_times == [1, 2, 3, 4]
    assert copy.soul_eater_spells == 4
    assert copy.leftover_1fe4[0] == 0xAA


def test_sound_shops_and_temporary_flags(save: SuikodenSave) -> None:
    copy = save.copies[0]
    assert copy.last_script_sound == 0x508
    assert copy.shop_items[3] == 0x06
    assert copy.temporary_flags[5] == 0x02


def test_program_state(save: SuikodenSave) -> None:
    state = save.copies[0].program_state
    assert (state.running, state.program_number) == (3, 6)
    assert (state.fade_depth, state.fade_on, state.fade_brightness) == (0x100, 1, 0x80)
