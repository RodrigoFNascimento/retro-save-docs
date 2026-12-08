"""Tests for the Harvest Moon: Back to Nature save specs, on synthetic bytes only."""

from __future__ import annotations

import struct
from functools import reduce

import pytest
from kaitaistruct import ValidationNotEqualError

from retrosave.parsers.hmbtn_save import HmbtnSave
from retrosave.parsers.hmbtn_save_image import HmbtnSaveImage

Image = HmbtnSaveImage
SAVE_SIZE = 0x8000
IMAGE_SIZE = 251 * 127


def xor(data: bytes) -> int:
    return reduce(lambda a, b: a ^ b, data, 0)


def save_offset(image_offset: int) -> int:
    return 0x280 + 128 * (image_offset // 127) + image_offset % 127


def build_save(image: bytes) -> bytes:
    """Insert the checksums into a save image, the way the game writes a save."""
    assert len(image) == IMAGE_SIZE
    title = b"SC\x13\x04".ljust(0x80, b"\x00")
    icons = bytes(3 * 0x80)
    chunks = [image[n * 127 : (n + 1) * 127] for n in range(251)]
    data = b"".join(chunk + bytes([xor(chunk)]) for chunk in chunks)
    slot = bytearray(0x80)
    slot[0x38] = xor(bytes(chunk_sum for chunk_sum in data[127::128]))
    slot[0x7F] = xor(slot[:127])
    return title + icons + bytes(slot) + data


def put(image: bytearray, offset: int, fmt: str, *values: int) -> None:
    struct.pack_into("<" + fmt, image, offset, *values)


def encode_name(name: str) -> list[int]:
    codes = [ord(c) - ord("A") if c.isupper() else ord(c) - ord("a") + 0x20 for c in name]
    return codes + [0xFFFF] * (9 - len(codes))


def put_animal(image: bytearray, offset: int, kind: int, name: str, hearts: int) -> None:
    put(image, offset, "H", kind)
    put(image, offset + 4, "9H", *encode_name(name))
    put(image, offset + 0x16, "H", hearts)


@pytest.fixture
def image() -> bytearray:
    """A save image with one known value in each documented field."""
    image = bytearray(IMAGE_SIZE)
    # Clock and farm, from image offset 0x2320.
    put(image, 0x2350, "4H", 1, 3, 19, 5)
    put(image, 0x2398, "2H", 321, 54)
    put(image, 0x239E, "2H", 76, 98)
    for slot, item_id in enumerate([2, 13, 9, 20, 22]):
        put(image, 0x2522 + 6 * slot, "H", item_id)
    put(image, 0x2824, "21H", *range(300, 321))
    put(image, 0x285C, "IH", 24_680, 1_700)
    # Player, from image offset 0x3060.
    put(image, 0x30A0, "5H", 600, 1_200, 3_000, 4_800, 6_000)
    put(image, 0x30BC, "II", 1_000_000, 1_234)
    put(image, 0x3160, "3i", -1115, 0, -607)
    # Villagers, from image offset 0x1F34.
    for index, value in [(3, 65_000), (7, 55_000), (9, 45_000), (14, 35_000), (20, 25_000)]:
        put(image, 0x1F34 + 14 * index + 6, "H", value)
    # Animals, from image offset 0.
    put_animal(image, 0x0000, 0x109, "Joan", 100)
    put_animal(image, 0x00B4, 0x109, "Kate", 200)
    put_animal(image, 0x0708, 0x162, "Bess", 100)
    put_animal(image, 0x07C0, 0x165, "Dot", 200)
    put_animal(image, 0x16F8, 0x107, "Bob", 199)
    put_animal(image, 0x17E8, 0x15F, "Ace", 150)
    # Harvest sprites, from image offset 0x59C0.
    for n, value in enumerate([0, 25, 75, 100, 150, 200, 255]):
        image[0x59C0 + 0xF8 * n + 0x16] = value
    image[-1] = 0xC8
    return image


def test_save_offsets_follow_the_documented_formula():
    assert save_offset(0x30BC) == 0x339E  # money
    assert save_offset(0x2350) == 0x2617  # year
    assert save_offset(0x17E8) == 0x1A98  # horse
    assert save_offset(IMAGE_SIZE - 1) == 0x7FFE


def test_reads_the_chunks_and_checksums_of_a_save(image):
    raw = build_save(bytes(image))
    assert len(raw) == SAVE_SIZE
    save = HmbtnSave.from_bytes(raw)

    assert save.title.block_count == 4
    assert save.title.icon_frame_count == 3
    assert len(save.icons) == 3
    assert len(save.data_chunks) == 251
    assert save.slot_record.combined_checksum == raw[0x238]
    assert save.slot_record.checksum == raw[0x27F] == xor(raw[0x200:0x27F])
    for n, chunk in enumerate(save.data_chunks):
        assert chunk.checksum == raw[0x280 + 128 * n + 127] == xor(chunk.data)
    assert save.slot_record.combined_checksum == xor(
        bytes(c.checksum for c in save.data_chunks)
    )
    assert b"".join(c.data for c in save.data_chunks) == bytes(image)


def test_rejects_a_save_without_its_title_frame_id(image):
    raw = bytearray(build_save(bytes(image)))
    raw[0:2] = b"XX"
    with pytest.raises(ValidationNotEqualError):
        HmbtnSave.from_bytes(bytes(raw))


def test_money_sits_at_its_save_offset_after_joining_the_chunks(image):
    raw = build_save(bytes(image))
    assert struct.unpack_from("<I", raw, 0x339E)[0] == 1_000_000
    save = HmbtnSave.from_bytes(raw)
    joined = b"".join(c.data for c in save.data_chunks)
    assert Image.from_bytes(joined).player.money == 1_000_000


def test_reads_the_clock_and_farm_fields(image):
    farm = Image.from_bytes(bytes(image)).clock_and_farm
    assert farm.year == 1
    assert farm.season == Image.Season.winter
    assert farm.day == 19
    assert farm.weekday == Image.Weekday.friday
    assert (farm.lumber, farm.fodder, farm.fish_food, farm.chicken_feed) == (321, 54, 76, 98)
    assert farm.shipped == list(range(300, 321))
    assert (farm.earnings, farm.expenses) == (24_680, 1_700)


def test_reads_a_shipped_count_split_by_a_checksum(image):
    # The sixth count, tomato, straddles the checksum at save offset 0x2AFF.
    assert save_offset(0x2824 + 2 * 5) == 0x2AFE
    assert save_offset(0x2824 + 2 * 5 + 1) == 0x2B00
    save = HmbtnSave.from_bytes(build_save(bytes(image)))
    joined = b"".join(c.data for c in save.data_chunks)
    assert Image.from_bytes(joined).clock_and_farm.shipped[5] == 305


def test_reads_tool_kind_and_tier_from_the_item_id(image):
    toolbox = Image.from_bytes(bytes(image)).clock_and_farm.toolbox
    Kind, Tier = Image.ToolKind, Image.ToolTier
    assert [(t.tool_kind, t.tool_tier) for t in toolbox] == [
        (Kind.sickle, Tier.copper),
        (Kind.ax, Tier.silver),
        (Kind.hoe, Tier.gold),
        (Kind.hammer, Tier.mystrile),
        (Kind.watering_can, Tier.copper),
    ]


def test_leaves_tool_kind_unset_for_other_items(image):
    put(image, 0x2522, "H", 0)
    put(image, 0x2528, "H", 26)
    toolbox = Image.from_bytes(bytes(image)).clock_and_farm.toolbox
    for slot in toolbox[:2]:
        assert not slot.is_farm_tool
        assert slot.tool_kind is None and slot.tool_tier is None


def test_reads_the_player_fields(image):
    player = Image.from_bytes(bytes(image)).player
    assert player.tool_skill == [600, 1_200, 3_000, 4_800, 6_000]
    assert (player.money, player.medals) == (1_000_000, 1_234)
    assert player.position == [-1115, 0, -607]


def test_reads_the_girls_affection(image):
    villagers = Image.from_bytes(bytes(image)).villagers
    V = Image.VillagerIndex
    assert len(villagers) == 37
    assert [villagers[v.value].affection for v in V] == [65_000, 55_000, 45_000, 35_000, 25_000]


def set_flags(image: bytearray, *flags: int) -> None:
    for flag in flags:
        image[0x228C + flag // 8] |= 1 << (flag % 8)


def test_reads_the_event_flags(image):
    # Sunday, sunny, Spring, single, a dated event, the 1st, the first year,
    # and the affection flags of Karen and Elli.
    set_flags(image, 0x0B, 0x12, 0x17, 0x1B, 0x2B, 0x78, 0x96, 0xE0, 0xE2)
    flags = Image.from_bytes(bytes(image)).event_flags
    assert len(flags.words) == 37
    assert flags.weekday_mask == 0b1
    assert flags.weather_mask == 0b1
    assert flags.season_mask == 0b1
    assert flags.single and flags.dated_event_today and flags.first_year
    assert flags.day_mask == 0b1
    assert flags.girls_affection_mask == 0b101


def test_reads_the_last_day_flag_and_other_groups(image):
    # Saturday, rain, Winter, and the 30th, which is the last day flag.
    set_flags(image, 0x11, 0x13, 0x1A, 0x95, 0xE4)
    flags = Image.from_bytes(bytes(image)).event_flags
    assert flags.weekday_mask == 1 << 6
    assert flags.weather_mask == 1 << 1
    assert flags.season_mask == 1 << 3
    assert flags.day_mask == 1 << 29
    assert not flags.single and not flags.first_year
    assert flags.girls_affection_mask == 1 << 4


def test_reads_the_animal_records(image):
    animals = Image.from_bytes(bytes(image)).animals
    Kind = Image.AnimalKind
    assert len(animals.chickens) == 10 and len(animals.livestock) == 20
    rows = [
        (animals.chickens[0], Kind.chicken, "Joan", 100),
        (animals.chickens[1], Kind.chicken, "Kate", 200),
        (animals.livestock[0], Kind.cow, "Bess", 100),
        (animals.livestock[1], Kind.sheep, "Dot", 200),
        (animals.dog, Kind.dog, "Bob", 199),
        (animals.horse, Kind.horse, "Ace", 150),
    ]
    for record, kind, name, hearts in rows:
        assert record.kind == kind
        assert record.name == encode_name(name)
        assert record.hearts == hearts
    assert animals.chickens[2].kind == Kind.none


def test_keeps_an_unlisted_animal_kind_as_a_number(image):
    put(image, 0x0878, "H", 0x163)  # the third livestock record
    animals = Image.from_bytes(bytes(image)).animals
    assert animals.livestock[2].kind == 0x163


def test_reads_the_harvest_sprites_and_the_last_byte(image):
    parsed = Image.from_bytes(bytes(image))
    assert [s.hearts for s in parsed.harvest_sprites] == [0, 25, 75, 100, 150, 200, 255]
    assert parsed.last_byte == 0xC8
    assert parsed.padding == bytes(0x190C)
