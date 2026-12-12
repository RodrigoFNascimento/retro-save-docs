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


def test_reads_the_slot_record(image):
    raw = bytearray(build_save(bytes(image)))
    struct.pack_into("<4h", raw, 0x200, 1, 3, 19, 5)
    struct.pack_into("<9H", raw, 0x208, *encode_name("Sunny"))
    struct.pack_into("<9H", raw, 0x21A, *encode_name("Pat"))
    raw[0x22C:0x234] = bytes(range(1, 9))
    struct.pack_into("<I", raw, 0x234, 0x14)
    slot = HmbtnSave.from_bytes(bytes(raw)).slot_record
    assert slot.date == [1, 3, 19, 5]
    assert slot.farm_name == encode_name("Sunny")
    assert slot.player_name == encode_name("Pat")
    assert slot.save_id == bytes(range(1, 9))
    assert slot.tag == 0x14
    assert slot.pad_39 == bytes(3)
    assert slot.pad_3c == bytes(0x43)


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
    clock, estate = farm.clock, farm.estate
    assert clock.year == 1
    assert clock.season == Image.Season.winter
    assert clock.day == 19
    assert clock.weekday == Image.Weekday.friday
    assert (estate.lumber, estate.fodder, estate.fish_food, estate.chicken_feed) == (321, 54, 76, 98)
    assert estate.shipped == list(range(300, 321))
    assert (estate.earnings, estate.expenses) == (24_680, 1_700)
    assert len(estate.icebox) == len(estate.toolbox) == len(estate.cabinet) == 64
    assert len(estate.recipes) == 80


def test_reads_a_shipped_count_split_by_a_checksum(image):
    # The sixth count, tomato, straddles the checksum at save offset 0x2AFF.
    assert save_offset(0x2824 + 2 * 5) == 0x2AFE
    assert save_offset(0x2824 + 2 * 5 + 1) == 0x2B00
    save = HmbtnSave.from_bytes(build_save(bytes(image)))
    joined = b"".join(c.data for c in save.data_chunks)
    assert Image.from_bytes(joined).clock_and_farm.estate.shipped[5] == 305


def test_reads_tool_kind_and_tier_from_the_item_id(image):
    toolbox = Image.from_bytes(bytes(image)).clock_and_farm.estate.toolbox
    Kind, Tier = Image.ToolKind, Image.ToolTier
    assert [(t.tool_kind, t.tool_tier) for t in toolbox[:5]] == [
        (Kind.sickle, Tier.copper),
        (Kind.ax, Tier.silver),
        (Kind.hoe, Tier.gold),
        (Kind.hammer, Tier.mystrile),
        (Kind.watering_can, Tier.copper),
    ]


def test_leaves_tool_kind_unset_for_other_items(image):
    put(image, 0x2522, "H", 0)
    put(image, 0x2528, "H", 26)
    toolbox = Image.from_bytes(bytes(image)).clock_and_farm.estate.toolbox
    for slot in toolbox[:2]:
        assert not slot.is_farm_tool
        assert slot.tool_kind is None and slot.tool_tier is None


def test_names_stored_items_in_every_store(image):
    put(image, 0x23A2 + 6 * 63, "Hhh", 0xE1, 0, 1)  # icebox slot 63: cake
    put(image, 0x26A2 + 6 * 9, "Hhh", 0x67, 0, 1)  # cabinet slot 9: power berry
    put(image, 0x3120, "Hhh", 0x46, 0, 7)  # rucksack item slot 0: seven tomatoes
    parsed = Image.from_bytes(bytes(image))
    estate, player = parsed.clock_and_farm.estate, parsed.player
    Item = Image.Item
    assert estate.icebox[63].item == Item.cake
    assert estate.cabinet[9].item == Item.power_berry
    assert (player.items[0].item, player.items[0].count) == (Item.tomato, 7)
    assert estate.toolbox[0].item == Item.copper_sickle


def test_reads_the_player_fields(image):
    player = Image.from_bytes(bytes(image)).player
    assert player.tool_skill == [600, 1_200, 3_000, 4_800, 6_000]
    assert (player.money, player.medals) == (1_000_000, 1_234)
    position = player.position
    assert (position.x, position.y, position.z) == (-1115, 0, -607)


def test_reads_the_girls_affection(image):
    villagers = Image.from_bytes(bytes(image)).villagers
    V = Image.VillagerIndex
    girls = [V.karen, V.ann, V.elli, V.mary, V.popuri]
    assert len(villagers) == 37
    assert [villagers[v.value].affection for v in girls] == [65_000, 55_000, 45_000, 35_000, 25_000]
    assert V(36) == V.child


def test_reads_friendship_and_the_letters_it_sends(image):
    put(image, 0x1F34 + 14 * 17 + 4, "H", 150)  # Mayor Thomas
    put(image, 0x1F34 + 14 * 25 + 4, "H", 100)  # Kai
    put(image, 0x287C, "hbb", 23, 2, 0)  # the mailbox: the Mayor's letter
    put(image, 0x287C + 4 * 20, "hbb", 12, 2, 4)  # waiting four days: Kai's
    for entry in [*range(1, 20), *range(21, 40)]:
        put(image, 0x287C + 4 * entry, "hbb", 0, -1, 0)
    parsed = Image.from_bytes(bytes(image))
    V = Image.VillagerIndex
    assert parsed.villagers[V.mayor_thomas.value].friendship == 150
    assert parsed.villagers[V.kai.value].friendship == 100
    queues = parsed.clock_and_farm.estate.message_queues
    letters = [(m.message, m.kind, m.timer) for m in queues if m.kind != -1]
    assert letters == [(23, 2, 0), (12, 2, 4)]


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
        assert record.actor.kind == kind
        assert record.actor.name == encode_name(name)
        assert record.actor.hearts == hearts
    assert animals.chickens[2].actor.kind == Kind.none
    assert len(animals.field_actions) == 6 and len(animals.extra_chickens) == 3
    assert len(animals.pond.fish) == 99


def test_keeps_an_unlisted_animal_kind_as_a_number(image):
    put(image, 0x0878, "H", 0x167)  # the third livestock record
    animals = Image.from_bytes(bytes(image)).animals
    assert animals.livestock[2].actor.kind == 0x167
    assert not isinstance(animals.livestock[2].actor.kind, Image.AnimalKind)


def test_reads_the_counters_that_each_night_updates(image):
    Kind = Image.AnimalKind
    put(image, 0x0168, "H", 0x10A)  # the third chicken: a chick
    put(image, 0x0168 + 0xB0, "H", 6)  # its age in days
    calf = 0x0708 + 2 * 0xB8
    put(image, calf, "H", 0x160)
    put(image, calf + 0x1A, "4h", 1, 0, 4, 0)  # born on the 5th of Spring, a year ago
    put(image, calf + 0x34, "I", 0x10010)  # fed yesterday, and a sheep's bit
    put(image, calf + 0xAE, "4H", 2, 14, 6, 3)  # sick, growth, pregnancy, shearing
    put(image, 0x17E8 + 0xAC, "h", 52)  # the horse's training
    put(image, 0x1568, "2H", 0xA2, 10)  # the first fish: medium, 10 days
    put(image, 0x16F4, "H", 1)  # the pond is fed
    put(image, 0x1F30, "h", 1)  # one fish
    animals = Image.from_bytes(bytes(image)).animals
    chick = animals.chickens[2]
    assert chick.actor.kind == Kind.chick and chick.age_days == 6
    cow = animals.livestock[2]
    assert cow.actor.kind == Kind.calf
    assert (cow.actor.birthday.year, cow.actor.birthday.season, cow.actor.birthday.day) == (1, 0, 4)
    assert cow.actor.flags == 0x10010
    assert (cow.days_sick, cow.growth_days, cow.pregnancy, cow.days_since_shearing) == (2, 14, 6, 3)
    assert animals.horse.training == 52
    assert (animals.pond.fish[0].item, animals.pond.fish[0].days) == (0xA2, 10)
    assert animals.pond.fed == 1 and animals.fish_count == 1


def test_reads_the_regions_after_the_player(image):
    put(image, 0x345C, "2H", 0x16C, 2)  # the first field tile
    put(image, 0x345C + 8 * (45 + 5), "2H2BH", 0x24, 0x168, 1, 2, 0x8000)  # row 1, column 5
    put(image, 0x5784 + 8 * 48, "2H", 0x22, 0x16A)  # the last greenhouse tile
    put(image, 0x6088, "2h", 1, 0)  # rain today, sun tomorrow
    put(image, 0x6098 + 8, "2h", 19, 3)  # Karen marries Rick
    put(image, 0x594C + 4 * 16, "I", 0x8004FD6C)
    parsed = Image.from_bytes(bytes(image))
    assert len(parsed.field_tiles) == 25 * 45 and len(parsed.greenhouse_tiles) == 49
    assert (parsed.field_tiles[0].value, parsed.field_tiles[0].ground) == (0x16C, 2)
    Item = Image.Item
    crop = parsed.field_tiles[50]
    assert (crop.value, crop.ground) == (Item.cucumber_seeds, Item.tilled_soil)
    assert (crop.stage, crop.days_watered, crop.growth_flags) == (1, 2, 0x8000)
    assert parsed.greenhouse_tiles[48].ground == Item.sown_soil
    assert (parsed.world.weather, parsed.world.weather_tomorrow) == (1, 0)
    wedding = parsed.world.rival_weddings[0]
    assert (wedding.groom, wedding.bride) == (19, 3)
    assert parsed.runs.records[16] == 0x8004FD6C
    assert len(parsed.estate_run_16) == 10 and len(parsed.stamps) == 2
    assert parsed.pad_60d4 == bytes(0x12C)


def test_reads_the_harvest_sprites_and_the_last_byte(image):
    parsed = Image.from_bytes(bytes(image))
    assert [s.actor.hearts for s in parsed.harvest_sprites] == [0, 25, 75, 100, 150, 200, 255]
    assert parsed.last_byte == 0xC8
    assert parsed.padding == bytes(0x190C)


def test_reads_the_estate_and_player_fields_shown_on_screen(image):
    put(image, 0x2358, "2h", 16, 30)  # 4:30 PM
    put(image, 0x2365, "B", 7)  # the discard count
    put(image, 0x2368, "2H", 1, 1)  # the barn and coop levels
    put(image, 0x2858, "i", 1234)  # the shipped value
    put(image, 0x2864, "2i", 6000, 1000)  # last season's earnings and expenses
    put(image, 0x291C, "h", 3)  # power berries
    put(image, 0x296E + 9, "B", 1)  # the last coop feed bin
    put(image, 0x2978 + 22 * 79, "H", 3)  # the last recipe record
    put(image, 0x307E, "h", 1)  # the rucksack level
    put(image, 0x3098, "H", 2)  # facing Up
    put(image, 0x3160, "3i", 300, 0, -300)  # the position
    parsed = Image.from_bytes(bytes(image))
    clock, estate, player = parsed.clock_and_farm.clock, parsed.clock_and_farm.estate, parsed.player
    assert (clock.hour, clock.minute) == (16, 30)
    assert (estate.discard_count, estate.barn_level, estate.coop_level) == (7, 1, 1)
    assert estate.shipped_value == 1234 and estate.power_berries == 3
    assert (estate.past_ledgers[0].earnings, estate.past_ledgers[0].expenses) == (6000, 1000)
    assert estate.coop_feed_bins[9] == 1 and estate.recipes[79].id == 3
    assert (player.rucksack_level, player.facing) == (1, 2)
    assert (player.position.x, player.position.z) == (300, -300)


def test_reads_the_settings_family_and_day_counters(image):
    put(image, 0x608C, "4h", 2, 0, 0, 0)  # Type 3, vibration off, mono, no clock
    put(image, 0x6336, "2h", 0, 3)  # Karen as the wife
    put(image, 0x6340, "i", 1)  # the child is named
    put(image, 0x6344, "2H", 25, 0x39)  # the child's name, "Zz"
    put(image, 0x6206, "B", 120)  # day counter 6 at its cap
    put(image, 0x6280, "B", 5)  # the second bank's first counter
    put(image, 0x2264, "I", 1000000)  # the frame count
    parsed = Image.from_bytes(bytes(image))
    options, family = parsed.world.options, parsed.family
    assert (options.message_type, options.vibration, options.stereo, options.status_latch) == (2, 0, 0, 0)
    assert (family.wife_index, family.wife_villager, family.child_named) == (0, 3, 1)
    assert family.child_name[:2] == [25, 0x39]
    assert (parsed.days.counters[6], parsed.days.counters_2[0]) == (120, 5)
    assert parsed.state_head.frame_count == 1000000


def test_reads_an_events_done_flag(image):
    put(image, 0x228C + 0x103 // 8, "B", 1 << (0x103 % 8))  # event 8's done flag
    words = Image.from_bytes(bytes(image)).event_flags.words
    assert words[0x103 // 32] >> (0x103 % 32) & 1 == 1


def test_reads_values_past_two_bytes(image):
    put(image, 0x285C, "2i", 100000, 70000)  # this month's earnings and expenses
    put(image, 0x16, "h", 300)  # the first chicken's hearts
    parsed = Image.from_bytes(bytes(image))
    estate = parsed.clock_and_farm.estate
    assert (estate.earnings, estate.expenses) == (100000, 70000)
    assert parsed.animals.chickens[0].actor.hearts == 300


def test_reads_values_past_three_bytes(image):
    put(image, 0x2858, "i", 0x01011170)  # today's shipped value
    put(image, 0x2864, "2i", 0x01000000, 0)  # last season's earnings and expenses
    put(image, 0x30C0, "i", 0x01000000)  # the medals
    parsed = Image.from_bytes(bytes(image))
    estate = parsed.clock_and_farm.estate
    assert estate.shipped_value == 16_847_216
    assert estate.past_ledgers[0].earnings == 0x01000000
    assert parsed.player.medals == 0x01000000


def test_reads_the_sprites_jobs_and_the_grass_flags(image):
    put(image, 0x59C0 + 0xF8 + 0xB4, "H", 5)  # Nappy's job days
    put(image, 0x59C0 + 0xF8 + 0xB8, "H", 0x02)  # Nappy's job: watering
    put(image, 0x345C + 8 * 45 + 6, "H", 0x7FF3)  # row 1, column 0: grass look 3
    parsed = Image.from_bytes(bytes(image))
    nappy = parsed.harvest_sprites[1]
    assert (nappy.job_days, nappy.flags & 0x7) == (5, 0x02)
    assert parsed.field_tiles[45].growth_flags & 0xF == 3


def test_reads_a_sprites_kind_and_birthday(image):
    put(image, 0x59C0, "H", 0x176)  # Chef's kind
    put(image, 0x59C0 + 0x1A, "4h", 0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF)  # Chef's birthday
    chef = Image.from_bytes(bytes(image)).harvest_sprites[0].actor
    assert chef.kind == 0x176
    assert (chef.birthday.year, chef.birthday.day) == (0x7FFF, 0x7FFF)


def test_reads_an_animals_live_state(image):
    dog = 0x16F8
    put(image, dog + 0x18, "h", 257)  # wait timer
    put(image, dog + 0x22, "Hh", 2, 13)  # facing, then the action
    put(image, dog + 0x26, "h", 13)  # task number
    put(image, dog + 0x38, "4i", -1010, 0, 1010, 0x5A5A0001)  # position
    put(image, dog + 0x58, "4i", -2001, 0, 2001, 0x5A5A0201)  # destination
    put(image, dog + 0xA8, "2h", -1, 0)  # cue
    actor = Image.from_bytes(bytes(image)).animals.dog.actor
    assert (actor.wait_timer, actor.facing, actor.action, actor.task_no) == (257, 2, 13, 13)
    assert (actor.position.x, actor.position.z, actor.position.pad) == (-1010, 1010, 0x5A5A0001)
    assert (actor.destination.x, actor.destination.z) == (-2001, 2001)
    assert (actor.cue.id, actor.cue.phase) == (-1, 0)


def test_reads_the_birthday_season_and_the_extra_chickens(image):
    put(image, 0x1A, "4h", 1, 1, 5, 0x7FFF)  # Joan's birthday: summer, day 5
    put(image, 0x1CF8, "H", 0x109)  # the first extra chicken's kind
    parsed = Image.from_bytes(bytes(image))
    birthday = parsed.animals.chickens[0].actor.birthday
    assert (birthday.season, birthday.day, birthday.weekday) == (1, 5, 0x7FFF)
    extra = parsed.animals.extra_chickens
    assert len(extra) == 3 and extra[0][:2] == b"\x09\x01" and len(extra[0]) == 0xB4


def test_reads_a_harvest_sprites_work_fields(image):
    staid = 0x59C0 + 0xF8 * 4
    put(image, staid + 0xAC, "9H", 4, 10, 255, 77, 3, 0x41, 0x480, 3, 1)
    put(image, staid + 0xBE, "3H", 0, 1, 5)
    put(image, staid + 0xC4, "2H", 0, 14)
    sprite = Image.from_bytes(bytes(image)).harvest_sprites[4]
    assert sprite.number == 4
    assert (sprite.harvest_skill, sprite.water_skill, sprite.animal_skill) == (10, 255, 77)
    assert (sprite.job_days, sprite.item, sprite.flags) == (3, Image.Item.turnip, 0x480)
    assert (sprite.target_animal, sprite.idle_count, sprite.saved_task) == (3, 1, [0, 1, 5])
    assert sprite.pair_c4 == bytes.fromhex("00000e00") and len(sprite.item_sprite) == 0x30


def test_reads_a_cooking_record_and_a_dishs_modifier(image):
    put(image, 0x2978 + 22 * 20, "Hhh8H", 0xB1, 9, 0x04, 0x42, 0, 0, 0, 0, 0, 0, 0)  # stew
    put(image, 0x3120, "Hhh", 0xB3, 77, 1)  # a salad in rucksack item slot 0
    parsed = Image.from_bytes(bytes(image))
    stew = parsed.clock_and_farm.estate.recipes[20]
    assert (stew.id, stew.value, stew.options) == (Image.Item.stew, 9, 0x04)
    assert stew.values == [0x42, 0, 0, 0, 0, 0, 0, 0]
    salad = parsed.player.items[0]
    assert (salad.item, salad.modifier, salad.count) == (Image.Item.salad, 77, 1)
