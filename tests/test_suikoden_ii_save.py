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
