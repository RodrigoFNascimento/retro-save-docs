# Save layout: Harvest Moon: Back to Nature

Version 2, 2026-12-08. This page describes the layout of one Harvest Moon: Back to Nature save, from the North American release, SLUS-01115. Other releases may differ, and none has been tested; see [Versions](README.md#versions).

Two Kaitai Struct specs in this folder describe the same layout for tools:

- [`hmbtn_save.ksy`](hmbtn_save.ksy): the 32,768-byte save, its chunks, and its checksums.
- [`hmbtn_save_image.ksy`](hmbtn_save_image.ksy): the save image, the game data left when you remove the checksums, with every field on this page.

Each field has one of the statuses that [How fields are verified](../../README.md#how-fields-are-verified) defines, and cites the [evidence log](evidence-log.md) entries behind it. Most verified fields were changed in an edited save, and the game showed the new value. Treat hypothesized fields as leads, not facts.

## Read a save

To read the fields of a save:

1. Extract the save from the memory card with [`extract-save`](../../docs/tooling.md#extract-a-save-from-a-memory-card). Its filename is `BASLUS-01115-FARM0` for the first diary ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)).
1. Check the checksums, as [Checksum](#checksum) describes. The game refuses a save that fails them.
1. Join the 127 data bytes of each chunk from 5 to 255 to get the save image.
1. Read each field at its image offset.

To change a field, write it into the save image, put the image back into the chunks, and recompute the checksums.

## Save file

One save takes four memory card blocks, 32,768 bytes ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)). Save offsets on this page count from the start of the save's first block, its title frame, which starts with `SC`. The save is 256 chunks of 128 bytes:

| Chunks | Save offsets | What they hold | Status |
| --- | --- | --- | --- |
| 0 | 0x0000 to 0x007F | The title frame of the [memory card format](../../specs/psx_memcard.ksy): `SC`, then 0x13 for three icon frames, then 4, the number of blocks ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)). The title names the year and season when the game saved. It doesn't change when you edit the date fields ([E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)). | Verified for the bytes shown; byte 0x03's meaning is hypothesized |
| 1 to 3 | 0x0080 to 0x01FF | The three icon frames | Verified |
| 4 | 0x0200 to 0x027F | The slot record, which holds the combined checksum | Verified for the checksums; its other bytes are unknown |
| 5 to 255 | 0x0280 to 0x7FFF | 127 bytes of the save image, then the chunk's checksum | Verified |

## Checksum

The game checks these bytes when it loads a save, and refuses a save that fails them with a message that the diary is damaged ([E008](evidence-log.md#e008-find-the-checksum-on-the-card-copies), [E009](evidence-log.md#e009-load-edited-saves-to-test-the-checksum)). Status: verified.

- **Chunk checksums.** For each chunk from 4 to 255, the chunk's last byte is the XOR of its first 127 bytes. Chunks 0 to 3 have no game checksum.
- **Combined checksum.** Save offset 0x238, in the slot record, holds the XOR of the checksums of chunks 5 to 255. The slot record's own checksum, at 0x27F, covers it.

After you edit a save, recompute them in this order: the checksums of chunks 5 to 255, then the combined checksum at 0x238, then the slot record's checksum at 0x27F.

## Save image

The save image is the 127 data bytes of each chunk from 5 to 255, joined in order: 251 × 127 = 31,877 bytes ([E012](evidence-log.md#e012-map-the-save-to-the-games-memory)). Image offset `i` is at save offset:

```
0x280 + 128 * (i div 127) + (i mod 127)
```

A field's image offset is fixed, but its save offset isn't regular: records that repeat every 0xB4 bytes in the image don't repeat every 0xB4 bytes in the save, and a checksum byte can split a field. The hammer's item ID in the toolbox ([E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades)) and the tomato's shipped count are split this way. Work in image offsets, and convert at the end.

The game fills the first 0x6378 bytes of the image, mostly by copying fixed regions of RAM, so a field's image offset is its RAM address minus the region's address, plus the region's image offset. Each test value that [E014](evidence-log.md#e014-save-test-values-written-to-ram) wrote into these regions was saved where this predicts. Status: hypothesized for the order and sizes of the regions; the fields below are confirmed one by one.

| Image offset | Save offset | RAM address | Size | Contents |
| --- | --- | --- | --- | --- |
| 0x0000 | 0x0280 | 0x800742EC | 0x1F34 | Animals |
| 0x1F34 | 0x21F2 | None | 0x206 | Villager records, 37 of 14 bytes |
| 0x213A | 0x23FC | None | 0x2 | Zero in every save seen; unknown |
| 0x213C | 0x23FE | 0x8004FD6C | 0xF0 | Unknown |
| 0x222C | 0x24F0 | 0x8004FF4C | 0x30 | Unknown |
| 0x225C | 0x2521 | 0x8006C840 | 0x30 | Part of the region that the decompilation calls flags; unknown |
| 0x228C | 0x2551 | 0x8006C870 | 0x94 | [Event flags](#event-flags) |
| 0x2320 | 0x25E6 | 0x80070CC0 | 0xD40 | Clock and farm |
| 0x3060 | 0x3341 | 0x80071A00 | 0x3FC | Player |
| 0x345C | 0x3745 | 0x80071DFC | 0x2328 | Field tiles, in the decompilation; unknown |
| 0x5784 | 0x5AB4 | 0x80074124 | 0x188 | Unknown |
| 0x590C | 0x5C3F | 0x800742AC | 0x40 | Requests, in the decompilation; unknown |
| 0x594C | 0x5C80 | 0x8007A5C4 | 0x74 | Unknown |
| 0x59C0 | 0x5CF4 | 0x8007A638 | 0x6C8 | Harvest sprites |
| 0x6088 | 0x63CA | 0x8007AD00 | 0x178 | Weather, options, and rival weddings, in the decompilation; unknown |
| 0x6200 | 0x6545 | 0x8007AE78 | 0x108 | Days, in the decompilation; unknown |
| 0x6308 | 0x664F | 0x8007AF80 | 0x24 | Unknown |
| 0x632C | 0x6673 | 0x8007AFA4 | 0x34 | Family, in the decompilation; unknown |
| 0x6360 | 0x66A8 | 0x8007AFD8 | 0x18 | Ending, in the decompilation; unknown |
| 0x6378 | 0x66C0 | None | 0x190C | Zero in every complete save seen; unknown |
| 0x7C84 | 0x7FFE | None | 0x1 | Changed in every new save of [E004](evidence-log.md#e004-save-again-from-the-same-save-state) and [E005](evidence-log.md#e005-spend-200g-then-save); unknown |

## Fields

Every value is little-endian and unsigned unless the table says otherwise. The RAM address is where the game keeps the field while it runs.

### Date

| Field | Image offset | Save offset | Size | RAM address | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| Year, counted from 0 | 0x2350 | 0x2617 | 2 | 0x80070CF0 | Verified | [E013](evidence-log.md#e013-find-the-date), [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Season: 0 Spring, 1 Summer, 2 Fall, 3 Winter | 0x2352 | 0x2619 | 2 | 0x80070CF2 | Verified | Same |
| Day of the season, counted from 0 | 0x2354 | 0x261B | 2 | 0x80070CF4 | Verified | Same |
| Weekday, 0 for Sunday | 0x2356 | 0x261D | 2 | 0x80070CF6 | Verified | [E013](evidence-log.md#e013-find-the-date), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |

When the game saves with "Make diary entry and then sleep", it sleeps first, so the save holds the next day ([E014](evidence-log.md#e014-save-test-values-written-to-ram)).

### Money and the farm

| Field | Image offset | Save offset | Size | RAM address | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| Money | 0x30BC | 0x339E | 4 | 0x80071A5C | Verified; the farm status screen shows at most 9,999,999 | [E009](evidence-log.md#e009-load-edited-saves-to-test-the-checksum), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Medals | 0x30C0 | 0x33A2 | 4 | 0x80071A60 | Verified: the horse race shows the value. The values tested fit in 2 bytes, so the size is hypothesized | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves) |
| This month's earnings | 0x285C | 0x2B2D | 4 | 0x800711FC | Verified. The values tested fit in 2 bytes, so the size is hypothesized | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| This month's expenses | 0x2860 | 0x2B31 | 2 or more | 0x80071200 | Hypothesized; rose by a chicken's price | [E017](evidence-log.md#e017-buy-a-chicken) |
| Lumber | 0x2398 | 0x265F | 2 | 0x80070D38 | Verified | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Fodder | 0x239A | 0x2661 | 2 | 0x80070D3A | Verified | Same |
| Fish food | 0x239E | 0x2665 | 2 | 0x80070D3E | Verified | Same |
| Chicken feed | 0x23A0 | 0x2667 | 2 | 0x80070D40 | Verified | Same |

### Tools

| Field | Image offset | Save offset | Size | RAM address | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| Toolbox, first five slots | 0x2522, every 6 bytes | 0x27EC, 0x27F2, 0x27F8, 0x27FE, 0x2805 | 6 each | 0x80070EC2 | Verified for these slots; how many slots the toolbox has is unknown | [E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades) |
| Tool skill: sickle, hoe, ax, hammer, watering can | 0x30A0, every 2 bytes | 0x3382 to 0x338A | 2 each | 0x80071A40 | Verified; the "Level" page shows 6,000 as 100% | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |

A tool's upgrade level isn't a field of its own: it's part of the tool's item ID ([E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades)). See [Stored item](#stored-item).

### Shipped items

The 21 shipped counts are 2 bytes each, from image offset 0x2824, save offset 0x2AF4, and RAM address 0x800711C4. Count `k` is at image offset `0x2824 + 2 * k`. Status: verified ([E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)).

They're in the order the "Amount shipped" page shows them, reading across each row: turnip, potato, cucumber, strawberry, cabbage, tomato, corn, onion, pumpkin, pineapple, eggplant, carrot, sweet potato, spinach, green pepper, egg, milk, wool, mayonnaise, cheese, and yarn. The names come from the page's icons and are hypothesized. The checksum at save offset 0x2AFF splits the tomato's count between 0x2AFE and 0x2B00.

### Villagers

The 37 villager records start at image offset 0x1F34, save offset 0x21F2. Record `n` starts at image offset `0x1F34 + 14 * n`, where `n` is the villager's index ([E012](evidence-log.md#e012-map-the-save-to-the-games-memory)). See [Villager record](#villager-record).

| Girl | Index | Affection: image offset | Save offset | RAM address |
| --- | --- | --- | --- | --- |
| Karen | 3 | 0x1F64 | 0x2223 | 0x800767A0 |
| Ann | 7 | 0x1F9C | 0x225B | 0x80076EF0 |
| Elli | 9 | 0x1FB8 | 0x2277 | 0x80077298 |
| Mary | 14 | 0x1FFE | 0x22BE | 0x80077BBC |
| Popuri | 20 | 0x2052 | 0x2313 | 0x800786B4 |

Each girl's affection is 2 bytes. While her dialogue waits for a button, a heart at the lower right of the text box shows her level by its color: black below 5,000, purple from 5,000, blue from 20,000, green from 30,000, yellow from 40,000, orange from 50,000, and red from 60,000. Status: verified for all five girls; the exact thresholds are hypothesized, because no value near one was tested ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).

The other villagers' indexes are unknown.

### Animals

Each animal is an [animal record](#animal-record), in the animal region from image offset 0.

| Animal | Image offset | Save offset of the first record | Record size | Count | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| Chickens | 0x0000 | 0x0280 | 0xB4 | 10 | Verified for the first two records | [E017](evidence-log.md#e017-buy-a-chicken), [E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken) |
| Cows and sheep | 0x0708 | 0x0996 | 0xB8 | 20 | Verified for the first two records | [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse) |
| Pond, in the decompilation | 0x1568 | 0x1813 | 0x190 | 1 | Unknown | |
| Dog | 0x16F8 | 0x19A6 | 0xF0 | 1 | Verified for its hearts value | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Horse | 0x17E8 | 0x1A98 | 0xF0 | 1 | Verified | [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse) |

Image offsets 0x18D8 to 0x1F33, the rest of the animal region, are unknown.

The farm status screen counts each chicken, cow, and sheep by its record's kind, and lists each one with its name and hearts. It lists the horse on its first page only when the horse's kind isn't 0 ([E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken), [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)).

### Harvest sprites

The seven harvest sprites have records of 0xF8 bytes from image offset 0x59C0, save offset 0x5CF4, in the order Chef, Nappy, Timid, Hoggy, Staid, Bold, and Aqua. Byte 0x16 of each record is the sprite's hearts value: the "Help" page shows one heart for each 25. The first sprite's value is at image offset 0x59D6, save offset 0x5D0B, and RAM address 0x8007A64E. Status: verified for values up to 255; its size, 1 byte, is hypothesized ([E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)).

### Farmer's position

Image offset 0x3160, save offset 0x3443, holds three signed 4-byte values: X, height, and Z. In live RAM, at 0x80071B00, they're the farmer's position (status: verified in live RAM). Every save seen holds the position the farmer has after loading, so what the game saves there is hypothesized ([E010](evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram), [E011](evidence-log.md#e011-save-under-pcsx-redux-steered-by-position)).

The farmer's facing is 1 byte at RAM address 0x80071A38: 0 Down, 1 Left, 2 Up, and 3 Right (status: verified in live RAM). Where the save keeps it is unknown.

### Event flags

The event flags are 0x94 bytes from image offset 0x228C, save offset 0x2551, and RAM address 0x8006C870: 37 little-endian words of 32 bits, one bit for each of 1,184 flags. Flag `n` is bit `n mod 8` of the byte at image offset `0x228C + n div 8`, so 1 sets it. The checksum at save offset 0x257F splits the block after flag 0x16F, so convert each flag's byte with the formula in [Save image](#save-image). Status: hypothesized for the block, from the decompilation and the save mapping; the flags below are checked one by one ([E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far)).

The game sets the date and weather flags at the start of each day, not when it loads a save. If you edit the date, the old flags stay until the next morning, so set the matching flags too ([E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far)). The decompilation's villager schedules test these flags, so stale flags may move people to another day's places; that's hypothesized.

| Flags | Meaning | Status | Evidence |
| --- | --- | --- | --- |
| 0x0B to 0x11 | Today's weekday, from Sunday: only `0x0B + weekday` is set | Verified for Sunday, Tuesday, Wednesday, Thursday, and Saturday | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) |
| 0x12 to 0x16 | Today's weather: only `0x12 + ` the weather value at image offset 0x6088 is set. The decompilation names the values sunny, rain, snow, storm, and blizzard | Verified for values 0 and 1; the names are hypothesized | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far) |
| 0x17 to 0x1A | This season, from Spring: only `0x17 + season` is set | Verified for Spring, Fall, and Winter | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) |
| 0x1B | The player isn't married, in the decompilation | Hypothesized; set in every save seen | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far) |
| 0x1C to 0x20 | Married to Karen, Ann, Elli, Mary, or Popuri, in the decompilation | Hypothesized | |
| 0x21 to 0x25 | A rival couple has married: Karen and Rick, Ann and Cliff, Elli and the doctor, Mary and Gray, Popuri and Kai, in the decompilation | Hypothesized | |
| 0x26 to 0x2A | The same couples' wedding is today, in the decompilation | Hypothesized | |
| 0x2B | Today has a dated event, in the decompilation | Hypothesized; set on the 1st of Spring | [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) |
| 0x39 to 0x3E | The greenhouse is built (0x39), then the carpenter's upgrades in the order he offers them: the chicken coop, the house, the barn, the house again, and the greenhouse, in the decompilation | Hypothesized | |
| 0x41 | The player is married, in the decompilation | Hypothesized | |
| 0x4E to 0x52 | The wife is pregnant, the couple has a child, and the child's three stages, in the decompilation | Hypothesized | |
| 0x53 to 0x5A | Items fished up, among them a power berry (0x53) and a catfish (0x56), in the decompilation | Hypothesized | |
| 0x5B to 0x5D | Sashimi, grilled fish, and sushi cooked, in the decompilation | Hypothesized | |
| 0x63 | The mine visited, in the decompilation | Hypothesized | |
| 0x67 to 0x6E | A kitchen utensil is due: knife, frying pan, pot, mixer, whisk, rolling pin, oven, and seasoning set, in the decompilation | Hypothesized | |
| 0x78 to 0x95 | Today's day of the season, from the 1st: only `0x78 + day` is set | Verified for the 1st, 3rd, 4th, 5th, 11th, and 21st | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) |
| 0x96 | The first year. The game clears it when the year changes, not when you edit the year | Verified | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) |
| 0x97, 0x98, 0x9A | Today is the player's, the wife's, or the child's birthday, in the decompilation | Hypothesized | |
| 0xE0 to 0xE4 | Karen's, Ann's, Elli's, Mary's, or Popuri's affection has passed 1,500. Each night the game sets the flag of each girl whose affection is more than 1,500: 1,501 sets it, and 1,500 doesn't | Verified for all five; the threshold was tested on Karen and Ann | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) |
| 0x107 | Set in every save seen | Unknown | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far) |
| 0x1C1 | Set in every save made after the first night | Unknown | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far) |
| 0x129, 0x22D | Set in RAM after a save loads or a night passes, and kept in a save made later that day | Unknown | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) |

The decompilation names more flags, such as 0x02 and 0x03 for a request or an event that's running and 0x0A for sleeping. They describe the moment, and no save seen sets them: E003's RAM dump in a shop held 0x02 and 0x03 ([E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far)). Where the game records the heart events you've seen isn't known: the decompilation names no flag for them.

## Record layouts

### Animal record

The animal records start with the shared actor record that the decompilation describes. Offsets count from the start of the record.

| Offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x00 | 2 | Kind; 0 for an empty record. See [Animal kinds](#animal-kinds). | Verified for chickens, cows, sheep, and the horse |
| 0x02 | 2 | Unknown | Unknown |
| 0x04 | 18 | Name: nine 2-byte character codes. See [Names](#names). | Verified for chickens, cows, sheep, and the horse |
| 0x16 | 2 | Hearts value: the farm status screens show one heart for each 25. | Verified for values up to 255; the high byte is hypothesized |
| 0x18 | The rest | The 6 bytes from 0x1A may be a date, and later bytes may be a position ([E017](evidence-log.md#e017-buy-a-chicken), [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)). | Unknown |

The game loaded a cow, a sheep, and a horse whose records held only a kind, a name, and a hearts value, with every other byte 0 ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)).

### Animal kinds

| Kind | Animal | Status |
| --- | --- | --- |
| 0x107 | Dog | Hypothesized: the dog's record holds it ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)) |
| 0x109 | Chicken | Verified ([E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken)) |
| 0x15E | Pony | Hypothesized, from the decompilation |
| 0x15F | Horse | Verified ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)) |
| 0x160 | Calf | Hypothesized, from the decompilation |
| 0x161 | Young cow | Hypothesized, from the decompilation |
| 0x162 | Cow | Verified ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)) |
| 0x164 | Lamb | Hypothesized, from the decompilation |
| 0x165 | Sheep | Verified ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)) |

The decompilation's farm status screen counts kinds 0x160 to 0x163 as cattle; what 0x163 is is unknown.

### Names

A name is nine 2-byte character codes. Capital letters count from 0 for A, and small letters from 0x20 for a, so "Joan" is `09 00 2E 00 20 00 2D 00`. The code 0xFFFF ends the name and fills the rest. Status: verified for letters ([E017](evidence-log.md#e017-buy-a-chicken), [E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken)); the codes of other characters are unknown.

### Villager record

| Offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x00 | 4 | Two 2-byte values that the decompilation calls the birthday; they fit a season and a day counted from 0 | Unknown |
| 0x04 | 2 | Friendship, in the decompilation | Unknown |
| 0x06 | 2 | Affection | Verified for Karen, Ann, Elli, Mary, and Popuri ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)) |
| 0x08 | 6 | Three more 2-byte values, in the decompilation | Unknown |

### Stored item

The toolbox keeps each item as a 6-byte record that starts with its 2-byte item ID, 0 for an empty slot. The other 4 bytes are unknown. The decompilation uses the same record for the rucksack, boxes, and fridge, which aren't located yet.

Each farm tool has the item ID `1 + 5 × kind + tier`, so IDs 1 to 25 are the farm tools ([E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades)). Status: verified for the toolbox.

| Kind | Tool | Tier | Upgrade |
| --- | --- | --- | --- |
| 0 | Sickle | 0 | Basic |
| 1 | Hoe | 1 | Copper |
| 2 | Ax | 2 | Silver |
| 3 | Hammer | 3 | Gold |
| 4 | Watering can | 4 | Mystrile |

For example, ID 13 is `1 + 5 × 2 + 2`, the silver ax.

## Not documented yet

These parts of the save aren't documented yet. [The roadmap](../../docs/roadmap.md#harvest-moon-back-to-nature-complete-map) plans the work to document them:

- Most event flags, among them the heart events seen. [Event flags](#event-flags) lists the flags found so far.
- The rucksack, the storage boxes, the fridge, and power berries.
- The villagers other than the five girls, and the other values in each villager record.
- The field tiles, the weather, the family, and the other regions marked unknown.
- Other releases of the game.

## Changes

- **Version 2, 2026-12-08:** adds the [event flags](#event-flags), from experiments E021 and E022, and splits the save image's 0xC4-byte flags region into an unknown part and the event flags. The save image spec, `hmbtn_save_image.ksy`, reads them as `event_flags`.
- **Version 1, 2026-12-08:** the first version, covering the checksum and the basic fields, from experiments E001 to E020.
