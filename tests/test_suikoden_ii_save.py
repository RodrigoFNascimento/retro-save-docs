"""Tests for the Suikoden II spec, on synthetic bytes only."""

from __future__ import annotations

import struct

from retrosave.parsers.suikoden_ii_save import SuikodenIiSave


def test_fields_are_at_their_offsets():
    data = bytearray(0x4000)
    struct.pack_into("<3H", data, 0x216, 9, 8, 7)
    struct.pack_into("<I", data, 0x16CA, 123_456)
    struct.pack_into("<2H", data, 0x1C18, 656, 528)
    data[0x1680:0x1682] = bytes([2, 7])
    data[0x1637:0x163D] = bytes([1, 0x50, 0x1C, 0x16, 0x0B, 2])
    data[0x1FE3 + 0x16 - 1] = 1
    data[0x20A9 + 0xA1] = 0xFF
    save = SuikodenIiSave.from_bytes(bytes(data))
    assert (save.menu_hours, save.menu_minutes, save.menu_seconds) == (9, 8, 7)
    assert save.money == 123_456
    assert (save.position_x, save.position_y) == (656, 528)
    assert (save.bag[0].item_id, save.bag[0].kind) == (2, 7)
    assert save.party == [1, 0x50, 0x1C, 0x16, 0x0B, 2]
    assert save.recruitment[0x16 - 1] == 1
    assert save.event_flags[0xA1] == 0xFF


def test_character_records():
    data = bytearray(0x4000)
    record = 0xA40 + 0x24 * 0x50
    struct.pack_into("<4H", data, record, 50, 123, 77, 88)
    data[record + 8 : record + 12] = bytes([0x12, 0x34, 0x56, 0x78])
    data[record + 0x13 : record + 0x18] = bytes([5, 1, 2, 3, 4])
    character = SuikodenIiSave.from_bytes(bytes(data)).characters[0x50 - 1]
    assert (character.level, character.exp, character.hp, character.max_hp) == (50, 123, 77, 88)
    assert character.mp == [0x12, 0x34, 0x56, 0x78]
    assert (character.weapon_level, character.right_rune) == (5, 3)
    data[record + 0x1B : record + 0x24] = bytes([2, 7, 0x3C, 0x10, 0x46, 0x10, 0, 0x34, 0x12])
    character = SuikodenIiSave.from_bytes(bytes(data)).characters[0x50 - 1]
    assert [(item.item_id, item.kind) for item in character.items] == [(2, 7), (0x3C, 0x10), (0x46, 0x10)]
    assert character.defeats == 0x1234


def test_place_settings_and_names():
    data = bytearray(0x4000)
    data[0x1C10:0x1C24] = bytes([3, 1, 5, 4, 0, 0, 2, 1, 136, 0, 16, 1, 1, 0, 1, 0, 57, 0, 35, 0])
    data[0x1C2A:0x1C35] = bytes(range(1, 12))
    struct.pack_into("<I", data, 0x1AC6, 280)
    data[0x1A5D] = 0x3B
    data[0x1A96] = 0x3C
    data[0x1A83] = 0x3D
    data[0x1FE3] = 7
    save = SuikodenIiSave.from_bytes(bytes(data))
    assert (save.zone, save.area, save.screen, save.area_slot) == (3, 5, 2, 1)
    assert (save.escape_zone, save.escape_area, save.escape_screen) == (1, 4, 1)
    assert (save.escape_blocked, save.escape_x, save.escape_y) == (1, 57, 35)
    assert (save.message_speed, save.window_frame, save.window_color, save.window_opaque) == (1, 2, 4, 5)
    assert (save.sound_set, save.mono, save.music_volume, save.effect_volume, save.card_slot) == (6, 7, 8, 9, 10)
    assert save.message_number == 280
    assert save.long_names[5].letters[0] == 0x3D
    assert (save.long_names[3].letters[0], save.mcdohl_name[0], save.recruitment[0]) == (0x3B, 0x3C, 7)


def test_castle():
    data = bytearray(0x4000)
    data[0x1B4F:0x1B51] = bytes([2, 0x17])
    data[0x1BC7:0x1BC9] = bytes([3, 0x40])
    data[0x1BE8] = 2
    data[0x1C0A:0x1C10] = bytes([1, 2, 0x84, 0x21, 0xE4, 1])
    data[0x2067] = 0x80
    save = SuikodenIiSave.from_bytes(bytes(data))
    assert (save.storehouse[0].item_id, save.storehouse[0].kind) == (2, 0x17)
    assert (save.bath_items[0].item_id, save.bath_items[0].kind) == (3, 0x40)
    assert (save.bath_style, save.books, save.statue_plans) == (2, 0x201, [0x84, 0x21])
    assert (save.statue_parts, save.statue_built, save.town_flags[5]) == (0xE4, 1, 0x80)
