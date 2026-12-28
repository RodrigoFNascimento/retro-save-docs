"""Tests for editing and showing save fields by name, on synthetic cards and a small synthetic spec."""

from __future__ import annotations

import pytest
from test_psx_memcard import add_save, blank_card

from retrosave.card_fields import (
    BLOCK_SIZE,
    RELEASES,
    Edit,
    FieldError,
    Spec,
    card_release,
    checksums_ok,
    diary_save,
    edit_card,
    format_value,
    get_image,
    image_size,
    load_spec,
    ram_address,
    save_offset,
    show,
)

SPEC = """
meta: {id: test, endian: le}
seq:
  - id: head
    type: u2
  - id: pets
    type: pet
    repeat: expr
    repeat-expr: 3
  - id: tail
    size: 4
  - id: rest
    size: 0x100
types:
  pet:
    seq:
      - id: kind
        type: u2
      - id: spot
        type: point
      - id: flags
        type: u4
  point:
    seq:
      - id: x
        type: s4
      - id: z
        type: s4
"""


def card_with_diaries(*diaries: int, file: str = "BASLUS-01115-FARM") -> bytearray:
    card = blank_card()
    for diary in diaries:
        first = 4 * diary - 3
        add_save(card, f"{file}{diary - 1}", list(range(first, first + 4)))
    return card


def test_save_offsets_skip_each_chunks_checksum():
    assert save_offset(0) == 0x280
    assert save_offset(126) == 0x2FE
    assert save_offset(127) == 0x300
    assert image_size() == 31877


def test_finds_fields_by_path():
    spec = Spec(SPEC)
    assert (spec.find("head").offset, spec.find("head").size) == (0, 2)
    field = spec.find("pets[2].spot.z")
    assert (field.offset, field.size, field.kind) == (2 + 2 * 14 + 6, 4, "s4")
    assert spec.find("pets").size == 42
    assert spec.find("tail").kind is None
    raw = spec.find("@0x2:3")
    assert (raw.offset, raw.size) == (2, 3)


@pytest.mark.parametrize("path, message", [
    ("legs", "no field 'legs'"),
    ("pets.kind", "give an index"),
    ("pets[3]", "0 to 2"),
    ("head[0]", "isn't repeated"),
    ("head.x", "no fields inside it"),
    ("@0x12f:2", "past the save image"),
])
def test_rejects_paths_that_name_no_field(path, message):
    with pytest.raises(FieldError, match=message):
        Spec(SPEC).find(path)


def test_lists_the_fields_inside_a_record():
    spec = Spec(SPEC)
    paths = [f.path for f in spec.leaves(spec.find("pets[1]"))]
    assert paths == ["pets[1].kind", "pets[1].spot.x", "pets[1].spot.z", "pets[1].flags"]
    assert len(spec.leaves(spec.find("pets"))) == 12


def test_formats_signed_and_unsigned_values():
    spec = Spec(SPEC)
    assert format_value(spec.find("pets[0].spot.x"), (-3800).to_bytes(4, "little", signed=True)) == \
        "-3800 (0xfffff128)"
    assert format_value(spec.find("head"), b"\x5b\x01") == "347 (0x15b)"
    assert format_value(spec.find("tail"), b"\x5a\xa5\x00\x01") == "5aa50001 (16819546)"


def test_edit_writes_fields_across_a_checksum_byte_and_fixes_every_checksum():
    spec = Spec(SPEC)
    card = card_with_diaries(1, 2)
    card[BLOCK_SIZE * 5 + 0x301] ^= 1  # a stale checksum in diary 2, the source
    lines = []
    edits = [Edit("set", "@0x7E:2", "x:abcd"), Edit("set", "pets[0].spot.x", "-3800"),
             Edit("set", "pets[0].flags", "0x4000"), Edit("or", "pets[0].flags", "0x50"),
             Edit("clear", "pets[0].flags", "0x4000")]
    edited = edit_card(spec, bytes(card), diary=1, source=2, edits=edits, out=lines.append)
    save = diary_save(edited, 1)
    assert save[0x2FE] == 0xAB and save[0x300] == 0xCD
    assert get_image(save, 4, 4) == (-3800).to_bytes(4, "little", signed=True)
    assert get_image(save, 12, 4) == (0x50).to_bytes(4, "little")
    assert checksums_ok(bytes(save))
    assert edited[BLOCK_SIZE * 5:BLOCK_SIZE * 9] == card[BLOCK_SIZE * 5:BLOCK_SIZE * 9]  # diary 2 untouched
    assert any("diary 2's checksums don't match" in line for line in lines)
    assert lines[1].startswith("@0x7E:2: image 0x007e, save 0x02fe,") and lines[1].endswith("-> abcd")


@pytest.mark.parametrize("edit, message", [
    (Edit("set", "head", "70000"), "doesn't fit"),
    (Edit("set", "tail", "x:00"), "1 bytes given for a 4-byte field"),
    (Edit("set", "pets[0].spot", "1"), "give x:"),
    (Edit("or", "pets[0]", "1"), "needs a number field"),
    (Edit("set", "head", "lots"), "isn't a number"),
])
def test_edit_rejects_values_that_dont_fit(edit, message):
    with pytest.raises(FieldError, match=message):
        edit_card(Spec(SPEC), bytes(card_with_diaries(1)), 1, 1, [edit], out=lambda line: None)


def test_edit_needs_the_diary_on_the_card():
    with pytest.raises(FieldError, match="diary 2"):
        edit_card(Spec(SPEC), bytes(card_with_diaries(1)), 2, 1, [Edit("set", "head", "1")], out=lambda line: None)


def test_shows_fields_from_a_reader():
    lines = []
    show(Spec(SPEC), ["pets[0].spot"], lambda offset, size: bytes(range(offset, offset + size)), out=lines.append)
    assert lines == ["pets[0].spot.x @0x0004: 117835012 (0x7060504)",
                     "pets[0].spot.z @0x0008: 185207048 (0xb0a0908)"]


def test_harvest_moons_ram_regions_follow_the_spec():
    spec = load_spec()
    assert ram_address(spec.find("animals.chickens[1].actor.flags").offset, 4) == 0x800742EC + 0xE8
    assert ram_address(spec.find("player.held[1].item_id").offset, 2) == 0x80071A00 + 0x30EA - 0x3060
    with pytest.raises(FieldError, match="isn't in a region"):
        ram_address(0x213A, 2)


def test_harvest_moons_villagers_come_from_their_live_records():
    spec = load_spec()
    expected = {"birthday[1]": 0x26, "friendship": 2, "affection": 4, "flags": 0x1E, "place_flags": 0x20, "step": 0x22}
    for name, live in expected.items():
        field = spec.find(f"villagers[36].{name}")
        assert ram_address(field.offset, field.size) == 0x80076220 + 0x1D4 * 36 + live
    assert ram_address(spec.find("villagers[3].affection").offset, 2) == 0x800767A0  # Karen's, from E012
    for field in spec.leaves(spec.find("villagers")):
        ram_address(field.offset, field.size)
    with pytest.raises(FieldError, match="two fields of a villager"):
        ram_address(0x1F34 + 2, 4)


def test_edits_a_japanese_save_with_its_own_offsets_and_checksums():
    japan = RELEASES["japan"]
    card = bytes(card_with_diaries(1, 2, file="BISLPS-02489-FARM"))
    assert card_release(card, 2).file == japan.file
    spec = load_spec(japan.spec)
    edits = [Edit("set", "player.money", "123456"), Edit("set", "animals.chickens[1].actor.hearts", "7")]
    edited = edit_card(spec, card, diary=1, source=2, edits=edits, out=lambda line: None, release=japan)
    save = diary_save(edited, 1, japan)
    assert get_image(save, 0x3010, 4) == (123456).to_bytes(4, "little")
    assert get_image(save, 0xB0 + 0x12, 2) == b"\x07\x00"
    assert checksums_ok(save, japan)
    assert not checksums_ok(save)  # the North American combined checksum is elsewhere


def test_tells_the_releases_apart_by_filename():
    assert card_release(bytes(card_with_diaries(1)), 1) is RELEASES["north-america"]
    both = card_with_diaries(1)
    add_save(both, "BISLPS-02489-FARM0", [5, 6, 7, 8])
    with pytest.raises(FieldError, match="more than one release"):
        card_release(bytes(both), 1)


@pytest.mark.parametrize("name", RELEASES)
def test_each_releases_ram_regions_cover_its_specs_fields(name):
    release = RELEASES[name]
    spec = load_spec(release.spec)
    unsaved = ("pad_213a", "pad_60d4", "padding", "last_byte")
    ids = [attr["id"] for attr in spec.root["seq"]]
    for part in ids:
        field = spec.find(part)
        if part in unsaved:
            with pytest.raises(FieldError, match="isn't in a region"):
                ram_address(field.offset, field.size, release)
        else:
            for leaf in spec.leaves(field):
                ram_address(leaf.offset, leaf.size, release)


def test_japanese_revisions_keep_the_state_at_a_fixed_distance():
    first, rev1 = RELEASES["japan"], RELEASES["japan-rev1"]
    money = load_spec(first.spec).find("player.money")
    assert ram_address(money.offset, 4, rev1) == 0x80072B94
    assert ram_address(money.offset, 4, first) == 0x80071DE4
