"""Tests for watching memory cards, on synthetic bytes only."""

from __future__ import annotations

import io

from retrosave.psx_memcard import CARD_SIZE
from retrosave.watch_cards import LOG_NAME, CardCopier, clean_label, next_number


def _card(fill: int) -> bytes:
    return bytes([fill]) * CARD_SIZE


def test_clean_label():
    assert clean_label("Shipped one turnip!") == "shipped-one-turnip"
    assert clean_label("  E002: second write ") == "e002-second-write"
    assert clean_label("  !! ") == ""


def test_next_number(tmp_path):
    assert next_number(tmp_path) == 1
    (tmp_path / "001-first.mcd").write_bytes(b"")
    (tmp_path / "007-later.bin").write_bytes(b"")
    (tmp_path / "notes.txt").write_bytes(b"")
    assert next_number(tmp_path) == 8


def test_copies_each_change_with_the_current_label(tmp_path):
    source = tmp_path / "memcards" / "GAME_1.mcd"
    source.parent.mkdir()
    dest = tmp_path / "cards"
    copier = CardCopier(dest, "first save", out=io.StringIO())

    source.write_bytes(_card(0xFF))
    first = copier.copy_if_changed(source)
    assert first.name == "001-first-save.mcd"
    assert first.read_bytes() == _card(0xFF)

    data = bytearray(_card(0xFF))
    data[0x8B00:0x8B04] = b"\x00\x00\x00\x00"
    source.write_bytes(bytes(data))
    second = copier.copy_if_changed(source)
    assert second.name == "002-first-save.mcd"
    assert second.read_bytes() == bytes(data)

    copier.set_label("Shipped one turnip")
    data[0x10] = 1
    source.write_bytes(bytes(data))
    assert copier.copy_if_changed(source).name == "003-shipped-one-turnip.mcd"

    log = (dest / LOG_NAME).read_text(encoding="ascii").splitlines()
    assert log[0].split("\t")[0] == "time"
    assert [line.split("\t")[1] for line in log[1:]] == [
        "001-first-save.mcd",
        "002-first-save.mcd",
        "003-shipped-one-turnip.mcd",
    ]
    assert log[1].endswith("no earlier copy")
    assert log[2].endswith("4 bytes")
    assert log[3].endswith("1 bytes")


def test_unchanged_card_is_not_copied(tmp_path):
    source = tmp_path / "GAME_1.mcd"
    source.write_bytes(_card(0))
    dest = tmp_path / "cards"
    copier = CardCopier(dest, out=io.StringIO())
    copier.remember(source)
    assert copier.copy_if_changed(source) is None
    assert not dest.exists()


def test_numbers_continue_after_existing_copies(tmp_path):
    dest = tmp_path / "cards"
    dest.mkdir()
    (dest / "005-earlier.mcd").write_bytes(b"")
    source = tmp_path / "GAME_1.mcd"
    source.write_bytes(_card(1))
    copier = CardCopier(dest, out=io.StringIO())
    assert copier.copy_if_changed(source).name == "006-unlabeled.mcd"


def test_empty_label_keeps_the_current_one(tmp_path):
    copier = CardCopier(tmp_path, "start", out=io.StringIO())
    assert copier.set_label(" ?? ") is None
    assert copier.label == "start"


def test_card_check_frame_alone_makes_no_copy(tmp_path):
    source = tmp_path / "GAME_1.mcd"
    dest = tmp_path / "cards"
    copier = CardCopier(dest, "save", out=io.StringIO())
    data = bytearray(_card(0xFF))
    source.write_bytes(bytes(data))
    assert copier.copy_if_changed(source) is not None

    data[0x1F80:0x2000] = bytes(0x80)
    source.write_bytes(bytes(data))
    assert copier.copy_if_changed(source) is None

    # The bytes on each side of the frame still count as a change.
    data[0x1F7F] = 0
    source.write_bytes(bytes(data))
    assert copier.copy_if_changed(source).name == "002-save.mcd"
    data[0x2000] = 0
    source.write_bytes(bytes(data))
    copy = copier.copy_if_changed(source)
    assert copy.name == "003-save.mcd"
    assert copy.read_bytes() == bytes(data)
