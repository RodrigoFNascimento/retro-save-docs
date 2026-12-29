"""Tests for building cards of edited saves, on synthetic cards only."""

from __future__ import annotations

import struct

import pytest

from retrosave.build_card import apply_edits, build, main, suikoden_checksum
from retrosave.psx_memcard import BLOCK_COUNT, BLOCK_SIZE, CardError, read_card
from test_psx_memcard import add_save, blank_card

NAME = "BASLUS-00000TEST00"


def _card() -> bytes:
    card = blank_card()
    add_save(card, NAME, [1, 2])
    return bytes(card)


def test_edits_write_bytes_numbers_and_bits():
    save = bytearray(16)
    save[4] = 0x81
    apply_edits(save, "0x0=0102 2=u16:0x304 4-0x80 4+0x02 8=u32:1111", 16)
    assert save[:5] == bytes([1, 2, 4, 3, 0x03])
    assert struct.unpack_from("<I", save, 8)[0] == 1111


@pytest.mark.parametrize("edit", ["0x1", "0=zz", "0=u64:1", "0+0x100", "16+1", "15=0000", "0=u8:300"])
def test_bad_edits_are_refused(edit):
    with pytest.raises(ValueError):
        apply_edits(bytearray(32), edit, 16)


def test_in_place_edits_both_copies_and_repairs_the_checksum():
    base = _card()
    card = read_card(build(base, "suikoden", "0x285=77", []))
    data = card.save_bytes(card.find_save(NAME))
    assert data[0x285] == 0x77
    assert data[:BLOCK_SIZE] == data[BLOCK_SIZE:]
    plain = bytearray(data[:0x1FE4])
    plain[0x210:0x212] = b"\0\0"
    assert struct.unpack_from("<H", data, 0x210)[0] == sum(plain) & 0xFFFF == suikoden_checksum(data)


def test_added_saves_keep_the_original_and_get_their_own_names():
    base = _card()
    out = build(base, "suikoden", None, ["0x285=11", "0x285=22"])
    card = read_card(out)
    assert not card.warnings
    assert [s.filename for s in card.saves] == [NAME, NAME[:-2] + "01", NAME[:-2] + "02"]
    assert out[BLOCK_SIZE : 3 * BLOCK_SIZE] == base[BLOCK_SIZE : 3 * BLOCK_SIZE]
    assert [card.save_bytes(s)[0x285] for s in card.saves[1:]] == [0x11, 0x22]


def test_suikoden_ii_saves_change_only_where_edited():
    card = blank_card()
    add_save(card, "BASLUS-00000GS2-1", [1, 2])
    base = bytes(card)
    out = read_card(build(base, "suikoden-ii", None, ["0x285=11", "0x3FFF=22"]))
    assert [s.filename[-3:] for s in out.saves] == ["2-1", "2-2", "2-3"]
    original = read_card(base).save_bytes(out.saves[0])
    for save, offset in zip(out.saves[1:], (0x285, 0x3FFF)):
        data = out.save_bytes(save)
        assert [n for n in range(len(data)) if data[n] != original[n]] == [offset]


def test_a_name_without_a_number_is_refused():
    card = blank_card()
    add_save(card, "BASLUS-00000TEST", [1, 2])
    with pytest.raises(CardError, match="number"):
        build(bytes(card), "suikoden", None, ["0x285=11"])


def test_a_full_card_is_refused():
    with pytest.raises(CardError, match="no room"):
        build(_card(), "suikoden", None, ["0x285=11"] * (BLOCK_COUNT // 2))


def test_main_never_overwrites_the_base_card(tmp_path, capsys):
    base = tmp_path / "base.mcd"
    base.write_bytes(_card())
    arguments = [str(base), "--game", "suikoden", "--in-place", "0x285=11", "-o"]
    assert main([*arguments, str(base), "--force"]) == 1
    assert base.read_bytes() == _card()
    out = tmp_path / "out.mcd"
    assert main([*arguments, str(out)]) == 0
    assert main([*arguments, str(out)]) == 1
    assert "--force" in capsys.readouterr().err
