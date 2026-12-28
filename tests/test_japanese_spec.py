"""Tests for the Japanese save specs of Harvest Moon: Back to Nature, on synthetic bytes."""

from __future__ import annotations

import struct

import pytest
import yaml

from retrosave.card_fields import RELEASES, fix_checksums, load_spec, put_image, read_image
from retrosave.japanese_spec import SOURCE, TARGET, DeriveError, derive
from retrosave.parsers.hmbtn_save_jp import HmbtnSaveJp
from retrosave.parsers.hmbtn_save_jp_image import HmbtnSaveJpImage

SPEC = """
meta: {id: test, title: Save (SLUS-01115), license: CC0-1.0, ks-version: '0.11', endian: le}
seq:
  - {id: pets, type: pet, size: 0x20, repeat: expr, repeat-expr: 2, -status: verified, doc: Pets.}
  - {id: padding, size: 8}
types:
  pet:
    seq:
      - {id: head, type: head, size: 0x18}
      - {id: age, type: u4}
      - {id: rest, size: 4}
  head:
    seq:
      - {id: kind, type: u2, enum: kinds}
      - {id: name, type: u2, repeat: expr, repeat-expr: 9}
      - {id: hearts, type: u4}
enums:
  kinds: {1: hen, 2: {id: cow, doc: A cow.}}
"""


def test_shortens_names_and_every_size_that_holds_them():
    spec = yaml.safe_load(derive(SPEC))
    pets, padding = spec["seq"]
    assert pets == {"id": "pets", "type": "pet", "size": 0x1C, "repeat": "expr", "repeat-expr": 2,
                    "-status": "verified"}  # the status stays, and the doc goes
    assert padding["size"] == 16  # the image keeps its size
    assert spec["types"]["pet"]["seq"][0]["size"] == 0x14
    assert spec["types"]["head"]["seq"][1]["repeat-expr"] == 7
    assert spec["enums"]["kinds"] == {1: "hen", 2: "cow"}


def test_stops_at_a_field_with_a_fixed_position():
    spec = yaml.safe_load(SPEC)
    spec["types"]["pet"]["instances"] = {"late": {"pos": 0x1C, "type": "u4"}}
    with pytest.raises(DeriveError):
        derive(yaml.safe_dump(spec))


def test_the_committed_spec_is_what_the_north_american_one_gives():
    assert TARGET.read_text(encoding="utf-8") == derive(SOURCE.read_text(encoding="utf-8")), "run japanese-spec"


@pytest.mark.parametrize("path, offset", [
    ("animals.chickens[1]", 0xB0), ("animals.dog.actor.hearts", 0x1692), ("villagers", 0x1E90),
    ("event_flags", 0x21E8), ("player", 0x2FB8), ("player.money", 0x3010), ("harvest_sprites", 0x5914),
    ("family", 0x6264), ("ending", 0x6294), ("padding", 0x62AC), ("last_byte", 0x7C84),
])
def test_fields_are_where_e075_found_them(path, offset):
    assert load_spec(TARGET).find(path).offset == offset


def test_parses_a_japanese_save():
    save = bytearray(0x8000)
    save[:4] = b"SC\x13\x04"
    save[0x200:0x208] = struct.pack("<4h", 1, 2, 3, 4)
    save[0x208:0x216] = struct.pack("<7H", 10, 11, 12, 13, 14, 15, 0xFFFF)
    save[0x216:0x224] = struct.pack("<7H", 20, *[0xFFFF] * 6)
    save[0x22C:0x230] = struct.pack("<I", 0x14)
    put_image(save, 0x3010, struct.pack("<I", 9999))
    fix_checksums(save, RELEASES["japan"])
    parsed = HmbtnSaveJp.from_bytes(bytes(save))
    record = parsed.slot_record
    assert record.date == [1, 2, 3, 4]
    assert record.farm_name[5:] == [15, 0xFFFF] and record.player_name[0] == 20
    assert record.tag == 0x14
    combined = 0
    for chunk in parsed.data_chunks:
        combined ^= chunk.checksum
    assert record.combined_checksum == combined != 0
    image = b"".join(chunk.data for chunk in parsed.data_chunks)
    assert image == read_image(save)
    assert HmbtnSaveJpImage.from_bytes(image).player.money == 9999
