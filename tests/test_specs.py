"""Tests for the Kaitai Struct specs, on synthetic card images only."""

from __future__ import annotations

import shutil
import struct

import pytest
from kaitaistruct import ValidationNotEqualError

from retrosave import compile_specs
from retrosave.parsers.psx_memcard import PsxMemcard
from retrosave.psx_memcard import BLOCK_SIZE, FRAME_SIZE, read_card
from test_psx_memcard import _entry, _set_frame, add_save, blank_card

State = PsxMemcard.AllocationState
IconDisplay = PsxMemcard.IconDisplay


def parse(raw: bytearray) -> PsxMemcard:
    return PsxMemcard.from_bytes(bytes(raw))


def title_frame(icon_display: int, title: bytes, palette: list[int]) -> bytes:
    return (
        b"SC"
        + bytes([icon_display, 1])
        + title.ljust(64, b"\x00")
        + bytes(28)
        + struct.pack("<16H", *palette)
    )


def chain(card: PsxMemcard, first: int) -> list[int]:
    """Follow a save's blocks through the parsed directory."""
    blocks = [first]
    entry = card.directory[first - 1]
    while entry.has_next:
        blocks.append(entry.next_block)
        entry = card.directory[entry.next_block - 1]
    return blocks


def test_reads_a_blank_card():
    card = parse(blank_card())
    assert card.header.checksum == ord("M") ^ ord("C")
    assert [e.state for e in card.directory] == [State.free] * 15
    assert not any(b.is_used for b in card.broken_sectors)
    assert not any(hasattr(b, "title") for b in card.blocks)
    assert all(b.data == b"\xff" * BLOCK_SIZE for b in card.blocks)


def test_reads_a_save_directory_like_the_module():
    raw = blank_card()
    add_save(raw, "BASLUS-00000-TEST", [3, 7, 4, 5])
    add_save(raw, "OTHER", [1])
    card = parse(raw)

    first = card.directory[2]
    assert first.state == State.first
    assert first.save_size == 4 * BLOCK_SIZE
    assert first.filename == "BASLUS-00000-TEST"
    assert [card.directory[b - 1].state for b in (7, 4, 5)] == [
        State.middle,
        State.middle,
        State.last,
    ]
    assert card.directory[4].has_next is False
    assert card.directory[4].next_block is None

    module = read_card(bytes(raw))
    for save in module.saves:
        assert chain(card, save.blocks[0]) == save.blocks


def test_reads_the_title_and_icon_frames_of_a_first_block():
    raw = blank_card()
    add_save(raw, "ICON", [2, 6])
    start = 2 * BLOCK_SIZE
    palette = list(range(0x8000, 0x8010))
    frame = title_frame(0x12, "TEST".encode("shift_jis"), palette)
    raw[start : start + FRAME_SIZE] = frame
    card = parse(raw)

    block = card.blocks[1]
    assert block.number == 2
    assert block.is_first_block
    assert block.title.icon_display == IconDisplay.two_frames
    assert block.title.title.rstrip(b"\x00") == b"TEST"
    assert block.title.palette == palette
    assert len(block.icons) == 2
    assert len(block.data) == BLOCK_SIZE - 3 * FRAME_SIZE

    later = card.blocks[5]
    assert not later.is_first_block
    assert not hasattr(later, "title") and not hasattr(later, "icons")
    assert later.data == bytes([6]) * BLOCK_SIZE


def test_reads_no_icon_frames_for_an_unknown_display_value():
    raw = blank_card()
    add_save(raw, "ODD", [1])
    raw[BLOCK_SIZE : BLOCK_SIZE + FRAME_SIZE] = title_frame(0x14, b"", [0] * 16)
    block = parse(raw).blocks[0]
    assert block.title.icon_display == 0x14
    assert block.title.icon_frame_count == 0
    assert len(block.data) == BLOCK_SIZE - FRAME_SIZE


def test_reads_a_deleted_entry_and_a_broken_sector():
    raw = blank_card()
    add_save(raw, "GONE", [1])
    _set_frame(raw, 0, 1, _entry(0xA1, BLOCK_SIZE, None, "GONE"))
    _set_frame(raw, 0, 16, struct.pack("<I", 2 * 64 + 5))
    card = parse(raw)

    assert card.directory[0].state == State.deleted_first
    assert card.directory[0].filename == "GONE"
    assert not hasattr(card.blocks[0], "title")
    assert card.broken_sectors[0].is_used
    assert card.broken_sectors[0].sector == 2 * 64 + 5


def test_rejects_a_card_without_its_id():
    raw = blank_card()
    raw[0:2] = b"XX"
    with pytest.raises(ValidationNotEqualError):
        parse(raw)


def test_finds_specs_in_specs_and_game_folders(tmp_path):
    (tmp_path / "specs").mkdir()
    (tmp_path / "specs" / "card.ksy").write_text("")
    (tmp_path / "games" / "some-game").mkdir(parents=True)
    (tmp_path / "games" / "some-game" / "save.ksy").write_text("")
    (tmp_path / "games" / "some-game" / "notes.md").write_text("")

    found = compile_specs.find_specs(tmp_path)
    assert [p.relative_to(tmp_path).as_posix() for p in found] == [
        "specs/card.ksy",
        "games/some-game/save.ksy",
    ]


def test_check_reports_missing_stale_and_orphan_parsers(tmp_path):
    (tmp_path / "same.py").write_bytes(b"same\n")
    (tmp_path / "stale.py").write_bytes(b"old\n")
    (tmp_path / "orphan.py").write_bytes(b"x\n")
    fresh = {"same.py": b"same\n", "stale.py": b"new\n", "missing.py": b"m\n"}

    assert compile_specs.check(fresh, tmp_path) == [
        "stale.py: out of date",
        "missing.py: missing",
        "orphan.py: has no spec",
    ]


@pytest.mark.skipif(
    shutil.which(compile_specs.COMPILER) is None,
    reason="the Kaitai Struct compiler isn't on PATH",
)
def test_committed_parsers_match_the_specs(capsys):
    assert compile_specs.main(["--check"]) == 0, capsys.readouterr().out
