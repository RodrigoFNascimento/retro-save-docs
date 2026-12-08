"""Tests for reading and extracting saves, on synthetic card images only."""

from __future__ import annotations

import struct

import pytest

from retrosave.extract_save import main
from retrosave.psx_memcard import (
    BLOCK_SIZE,
    CARD_SIZE,
    FRAME_SIZE,
    CardError,
    frame_checksum,
    read_card,
)


def _set_frame(card: bytearray, block: int, frame: int, body: bytes) -> None:
    """Write a frame's first 127 bytes and its XOR checksum."""
    body = body.ljust(FRAME_SIZE - 1, b"\x00")
    full = body + bytes([frame_checksum(body + b"\x00")])
    start = block * BLOCK_SIZE + frame * FRAME_SIZE
    card[start : start + FRAME_SIZE] = full


def _entry(state: int, size: int = 0, next_block: int | None = None, name: str = "") -> bytes:
    pointer = 0xFFFF if next_block is None else next_block - 1
    return struct.pack("<IIH", state, size, pointer) + name.encode("ascii").ljust(21, b"\x00")


def blank_card() -> bytearray:
    """A freshly formatted card: header, free entries, empty broken list."""
    card = bytearray(b"\xff" * CARD_SIZE)
    _set_frame(card, 0, 0, b"MC")
    for block in range(1, 16):
        _set_frame(card, 0, block, _entry(0xA0))
    for n in range(20):
        _set_frame(card, 0, 16 + n, struct.pack("<I", 0xFFFFFFFF))
    return card


def add_save(card: bytearray, name: str, blocks: list[int]) -> None:
    """Allocate a save across these blocks, in order, and fill each block with a marker."""
    for i, block in enumerate(blocks):
        nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        if i == 0:
            state = 0x51
            entry = _entry(state, len(blocks) * BLOCK_SIZE, nxt, name)
        else:
            state = 0x53 if nxt is None else 0x52
            entry = _entry(state, 0, nxt)
        _set_frame(card, 0, block, entry)
        card[block * BLOCK_SIZE : (block + 1) * BLOCK_SIZE] = bytes([block]) * BLOCK_SIZE
    card[blocks[0] * BLOCK_SIZE : blocks[0] * BLOCK_SIZE + 2] = b"SC"


def test_blank_card_has_no_saves():
    card = read_card(bytes(blank_card()))
    assert card.saves == []
    assert card.warnings == []


def test_extracts_a_multi_block_save_in_chain_order():
    raw = blank_card()
    add_save(raw, "BASLUS-00000-TEST", [3, 7, 4, 5])
    card = read_card(bytes(raw))

    save = card.find_save()
    assert save.filename == "BASLUS-00000-TEST"
    assert save.blocks == [3, 7, 4, 5]
    data = card.save_bytes(save)
    assert len(data) == 4 * BLOCK_SIZE
    assert data[:2] == b"SC"
    assert data[BLOCK_SIZE] == 7
    assert data[2 * BLOCK_SIZE] == 4
    assert data[-1] == 5
    assert card.warnings == []


def test_picks_a_save_by_name():
    raw = blank_card()
    add_save(raw, "FIRST", [1])
    add_save(raw, "SECOND", [2, 3])
    card = read_card(bytes(raw))

    with pytest.raises(CardError, match="2 saves"):
        card.find_save()
    assert card.find_save("SECOND").blocks == [2, 3]
    with pytest.raises(CardError, match="no save named"):
        card.find_save("THIRD")


def test_ignores_deleted_saves():
    raw = blank_card()
    add_save(raw, "GONE", [1])
    _set_frame(raw, 0, 1, _entry(0xA1, BLOCK_SIZE, None, "GONE"))
    assert read_card(bytes(raw)).saves == []


def test_rejects_wrong_size_and_missing_id():
    with pytest.raises(CardError, match="bytes"):
        read_card(b"\x00" * 100)
    raw = blank_card()
    raw[0:2] = b"XX"
    with pytest.raises(CardError, match="MC"):
        read_card(bytes(raw))


def test_rejects_a_chain_that_loops():
    raw = blank_card()
    add_save(raw, "LOOP", [1, 2])
    _set_frame(raw, 0, 2, _entry(0x52, 0, 1))
    with pytest.raises(CardError, match="loops"):
        read_card(bytes(raw))


def test_rejects_a_chain_into_a_free_block():
    raw = blank_card()
    add_save(raw, "BROKEN", [1])
    _set_frame(raw, 0, 1, _entry(0x51, 2 * BLOCK_SIZE, 2, "BROKEN"))
    with pytest.raises(CardError, match="not a middle or last block"):
        read_card(bytes(raw))


def test_warns_on_bad_checksum_and_size_mismatch():
    raw = blank_card()
    add_save(raw, "ODD", [1, 2])
    _set_frame(raw, 0, 1, _entry(0x51, 3 * BLOCK_SIZE, 2, "ODD"))
    raw[1 * FRAME_SIZE + FRAME_SIZE - 1] ^= 0xFF
    card = read_card(bytes(raw))
    assert card.find_save().blocks == [1, 2]
    assert any("checksum" in w for w in card.warnings)
    assert any("size" in w for w in card.warnings)


def test_uses_spare_data_for_a_broken_sector():
    raw = blank_card()
    add_save(raw, "SPARE", [2])
    sector = 2 * 64 + 5
    _set_frame(raw, 0, 16, struct.pack("<I", sector))
    spare_start = 36 * FRAME_SIZE
    raw[spare_start : spare_start + FRAME_SIZE] = b"\xab" * FRAME_SIZE
    card = read_card(bytes(raw))
    data = card.save_bytes(card.find_save())
    assert data[5 * FRAME_SIZE : 6 * FRAME_SIZE] == b"\xab" * FRAME_SIZE
    assert any("broken" in w for w in card.warnings)


def test_command_line_writes_the_save(tmp_path, capsys):
    raw = blank_card()
    add_save(raw, "CLI", [4, 6])
    card_path = tmp_path / "card.mcd"
    card_path.write_bytes(bytes(raw))
    out = tmp_path / "save.bin"

    assert main([str(card_path), "--list"]) == 0
    assert "CLI\t2 blocks" in capsys.readouterr().out

    assert main([str(card_path), "-o", str(out)]) == 0
    assert out.read_bytes()[BLOCK_SIZE] == 6

    assert main([str(card_path), "-o", str(out)]) == 1
    assert "exists" in capsys.readouterr().err
    assert main([str(card_path), "-o", str(out), "--force"]) == 0
