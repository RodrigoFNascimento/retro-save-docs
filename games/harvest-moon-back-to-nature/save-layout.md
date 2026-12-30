# Save layout: Harvest Moon: Back to Nature

Last updated: 2026-12-28. This page describes the layout of one Harvest Moon: Back to Nature save, from the North American release, SLUS-01115. The Japanese release, SLPS-02489, has the same fields at other offsets; see [Japanese release](#japanese-release). Other releases may differ, and none has been tested; see [Versions](README.md#versions).

Two Kaitai Struct specs in this folder describe the same layout for tools, and two more describe the [Japanese release's](#japanese-release):

- [`hmbtn_save.ksy`](hmbtn_save.ksy): the 32,768-byte save, its chunks, and its checksums.
- [`hmbtn_save_image.ksy`](hmbtn_save_image.ksy): the save image, the game data left when you remove the checksums, with every field on this page.

Each field has one of the statuses that [How fields are verified](../../README.md#how-fields-are-verified) defines, and cites the [evidence log](evidence-log.md) entries behind it. Most verified fields were changed in an edited save, and the game showed, kept, or rebuilt the new value. The names of the fields, and the fields still hypothesized, come from the [decompilation](README.md#decompilation) and fit the saves seen so far ([E023](evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far)). Treat them as leads, not facts. The spec gives every field; this page describes the main ones.

## Read a save

To read the fields of a save:

1. Extract the save from the memory card with [`extract-save`](../../docs/tooling-saves.md#extract-a-save-from-a-memory-card). Its filename is `BASLUS-01115-FARM0` for the first diary ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)).
1. Check the checksums, as [Checksum](#checksum) describes. The game refuses a save that fails them.
1. Join the 127 data bytes of each chunk from 5 to 255 to get the save image.
1. Read each field at its image offset.

To change a field, write it into the save image, put the image back into the chunks, and recompute the checksums.

## Save file

One save takes four memory card blocks, 32,768 bytes ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)). Save offsets on this page count from the start of the save's first block, its title frame, which starts with `SC`. The save is 256 chunks of 128 bytes:

| Chunks | Save offsets | What they hold | Status |
| --- | --- | --- | --- |
| 0 | 0x0000 to 0x007F | The title frame of the [memory card format](../../specs/psx_memcard.ksy): `SC`, then 0x13 for three icon frames, then 4, the number of blocks ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)). The title is "HARVEST MOON FILE", the diary's number, "Yr", the year counted from 1, and the season, in full-width characters, from the slot record's date ([E024](evidence-log.md#e024-read-the-title-frame-and-slot-record-of-every-save)). It doesn't change when you edit the date fields ([E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)). The game builds the whole frame again at each save, with the diary's own icon palette from the disc, and never reads it: a save with junk from byte 0x03 on listed and loaded, and the next save rebuilt it. The BIOS's memory card screen showed a save with byte 0x03 set to 1 as it showed one with 4 ([E070](evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)). | Verified |
| 1 to 3 | 0x0080 to 0x01FF | The three icon frames, which the game copies for the diary's number from archive member 16 of the disc, and never reads ([E070](evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)) | Verified |
| 4 | 0x0200 to 0x027F | The [slot record](#slot-record), which the diary list reads, and the combined checksum | Verified |
| 5 to 255 | 0x0280 to 0x7FFF | 127 bytes of the save image, then the chunk's checksum | Verified |

### Slot record

The diary list reads only the slot record. It shows the diary number, the year, season, and day, the farm's name, and the player's name from it. Loading takes the date from the save image instead, so the record and the image can disagree ([E025](evidence-log.md#e025-load-saves-with-an-edited-slot-record)). The game keeps a 0x3C-byte record for each slot, which it copies from the card when the save screen lists the diaries. When it saves, it fills the record's fields up to 0x37, copies the 0x3C bytes into a zeroed buffer, and writes the checksums:

| Save offset | Size | Field |
| --- | --- | --- |
| 0x200 | 8 | The date: year, season, day, and weekday, 2 bytes each, as in the clock. The list shows the year and day counted from 0 as ordinals, such as year 2, season 2, and day 14 as "15th of Fall 3rd Year" |
| 0x208 | 18 | The farm's name, coded as animal names are. The list shows it with "Farm" after it |
| 0x21A | 18 | The player's name |
| 0x22C | 8 | The save ID, a copy of image offset 0x225C, which the game writes when it saves. The animal exchange doesn't read it: it compares the image's copy ([State head](#state-head-and-unread-tables)) |
| 0x234 | 4 | 0x14. The game refuses to load a diary with any other value, as damaged: it refused 0x15 |
| 0x238 | 1 | The combined checksum |
| 0x239 | 3 | What the slot's record held here on the card when the save screen read it, and zero for a slot without a diary. Junk here survived a save over its diary ([E070](evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)) |
| 0x23C | 0x43 | Zero. The game doesn't read it ([E070](evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)) |
| 0x27F | 1 | The record's checksum. A slot whose record fails it counts as having no diary: with no other diary on the card, the game shows "No loadable diary" |

Status: verified for the checksums, the year, season, and day, the two names, and the tag, by loading edited records ([E025](evidence-log.md#e025-load-saves-with-an-edited-slot-record)), and for the save ID ([E049](evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited)). The weekday, the padding, and the zeros are verified: a record with junk in them listed and loaded, and the next save wrote the clock's weekday and zeros from 0x23C, and carried the padding over ([E070](evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)). Nothing reads the weekday. That a slot without a diary gets zeros at 0x239 to 0x23B stays hypothesized, from the decompilation and every save seen ([E024](evidence-log.md#e024-read-the-title-frame-and-slot-record-of-every-save)): such a slot has no record on the card, so no edit can put anything there.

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

The game builds the whole save in one RAM buffer and writes it to the card unchanged ([E001](evidence-log.md#e001-match-ram-to-the-first-save)). The buffer doesn't hold the game's live values: the game reuses it after saving, so read live values from their own RAM addresses, not from the buffer ([E003](evidence-log.md#e003-spend-200g-without-saving)).

The game fills the first 0x6378 bytes of the image, mostly by copying fixed regions of RAM, so a field's image offset is its RAM address minus the region's address, plus the region's image offset. The decompilation's save code gives the order and size of every copy. Each test value that [E014](evidence-log.md#e014-save-test-values-written-to-ram) wrote into these regions was saved where this predicts, and [E023](evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far) found the other regions in RAM byte for byte. Status: verified for the regions E023 compared; the fields inside them are confirmed one by one.

| Image offset | Save offset | RAM address | Size | Contents |
| --- | --- | --- | --- | --- |
| 0x0000 | 0x0280 | 0x800742EC | 0x1F34 | [Animals](#animals) |
| 0x1F34 | 0x21F2 | None | 0x206 | [Villager records](#villagers), 37 of 14 bytes |
| 0x213A | 0x23FC | None | 0x2 | Padding that the save code doesn't write |
| 0x213C | 0x23FE | 0x8004FD6C | 0xF0 | Run 16 of the estate's records: the eggs in the coop, 10 records of 0x18 bytes |
| 0x222C | 0x24F0 | 0x8004FF4C | 0x30 | The stamps, run 18: the shipping basket and the dog's ball |
| 0x225C | 0x2521 | 0x8006C838 | 0x18 | [The head of the game's state](#state-head-and-unread-tables): the save's ID, the frame count, and flags |
| 0x2274 | 0x2539 | 0x8006C858 | 0x18 | [The RAM addresses of six of the game's tables](#state-head-and-unread-tables) |
| 0x228C | 0x2551 | 0x8006C870 | 0x94 | [Event flags](#event-flags) |
| 0x2320 | 0x25E6 | 0x80070CC0 | 0xD40 | [Clock and farm](#clock-and-farm) |
| 0x3060 | 0x3341 | 0x80071A00 | 0x3FC | [Player](#player) |
| 0x345C | 0x3745 | 0x80071DFC | 0x2328 | [Field tiles](#field-and-greenhouse-tiles), 25 rows of 45 |
| 0x5784 | 0x5AB4 | 0x80074124 | 0x188 | [Greenhouse tiles](#field-and-greenhouse-tiles), 7 rows of 7 |
| 0x590C | 0x5C3F | 0x800742AC | 0x40 | Requests |
| 0x594C | 0x5C80 | 0x8007A5C4 | 0x74 | The table of the estate's record runs |
| 0x59C0 | 0x5CF4 | 0x8007A638 | 0x6C8 | [Harvest sprites](#harvest-sprites) |
| 0x6088 | 0x63CA | 0x8007AD00 | 0x4C | [Weather, options, and rival weddings](#weather-options-and-weddings) |
| 0x60D4 | 0x6417 | None | 0x12C | Padding that the save code doesn't write |
| 0x6200 | 0x6545 | 0x8007AE78 | 0x108 | Day counters |
| 0x6308 | 0x664F | 0x8007AF80 | 0x24 | The sky's tint |
| 0x632C | 0x6673 | 0x8007AFA4 | 0x34 | [Family](#family-and-ending) |
| 0x6360 | 0x66A8 | 0x8007AFD8 | 0x18 | [Ending](#family-and-ending) |
| 0x6378 | 0x66C0 | None | 0x190C | Past the end of the save type; not written |
| 0x7C84 | 0x7FFE | None | 0x1 | A random byte, written on every save |
The game doesn't write the padding at image offsets 0x213A, 0x60D4 to 0x61FF, and 0x6378 to 0x7C83: zero in every save seen. Behind 0x60D4 in RAM are the horse race bets and the minigame results, which the save leaves out. Image offset 0x225C is two copies of 0x18 bytes, from RAM 0x8006C838 and 0x8006C858; versions 1 and 2 of this page gave one copy from 0x8006C840, which E023 disproved. The last byte, at save offset 0x7FFE, is a random value from 0 to 255 that the game writes on each save and never reads, in the decompilation. A save with junk in every padding byte and 0x5A in the last byte loaded normally. After the load, none of the junk was anywhere in RAM, and the next save held zero padding and 0xCB in the last byte. Status: verified ([E023](evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far), [E037](evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)).

## Fields

Every value is little-endian and unsigned unless the table says otherwise. The RAM address is where the game keeps the field while it runs. From the clock to the requests, image offsets 0x2320 to 0x594B, it's the image offset plus 0x8006E9A0; take the other regions' addresses from the table above. Work it out from the image offset before you write to RAM, and read the region back: in E036, a clock written 4 bytes too early landed on the date.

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
| Medals | 0x30C0 | 0x33A2 | 4 | 0x80071A60 | Verified: the horse race's bets board shows the value, at most 99,999, and reads all 4 bytes. After a race, the game writes the total back as a signed 2-byte value, so 100,000 became −31,073 ([E077](evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release)) | [E036](evidence-log.md#e036-read-the-medals-the-shipped-value-and-the-past-ledgers-past-3-bytes), [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves) |
| This month's earnings | 0x285C | 0x2B2D | 4 | 0x800711FC | Verified, with all 4 bytes: the shipper raised it past 9,999,999, the most the earnings page shows | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields), [E035](evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes), [E036](evidence-log.md#e036-read-the-medals-the-shipped-value-and-the-past-ledgers-past-3-bytes) |
| This month's expenses | 0x2860 | 0x2B31 | 4 | 0x80071200 | Verified: rose by a chicken's price, and the earnings page shows it, 70,000 in full, and reads the top byte: 0x01000000 showed the page's cap | [E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags), [E035](evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes), [E017](evidence-log.md#e017-buy-a-chicken), [E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited) |
| Lumber | 0x2398 | 0x265F | 2 | 0x80070D38 | Verified | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Fodder | 0x239A | 0x2661 | 2 | 0x80070D3A | Verified | Same |
| Fish food | 0x239E | 0x2665 | 2 | 0x80070D3E | Verified | Same |
| Chicken feed | 0x23A0 | 0x2667 | 2 | 0x80070D40 | Verified | Same |

### Tools

| Field | Image offset | Save offset | Size | RAM address | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| Toolbox, first five slots | 0x2522, every 6 bytes | 0x27EC, 0x27F2, 0x27F8, 0x27FE, 0x2805 | 6 each | 0x80070EC2 | Verified for these slots. The decompilation gives the toolbox 64 slots, 8 boxes of 8 (hypothesized) | [E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades) |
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

Each girl's affection is 2 bytes. While her dialogue waits for a button, a heart at the lower right of the text box shows her level by its color: black below 5,000, purple from 5,000, blue from 20,000, green from 30,000, yellow from 40,000, orange from 50,000, and red from 60,000. Status: verified for all five girls ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)), and the exact thresholds verified on Popuri: each value below a threshold shows the lower color, and the threshold itself the higher ([E035](evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes)).

Each night that you don't talk to a girl, her affection can fall by 200, on a 1-in-10 roll in the decompilation (see [Decompilation](README.md#decompilation)). A girl you talked to that day, with flag bit 9 of her [villager record](#villager-record) set, doesn't lose any. Over eleven nights in the house, the four girls without the bit lost exactly 200 eight times in 44 nights, and the girl with it never lost any ([E073](evidence-log.md#e073-sleep-eleven-nights-without-talking-to-the-girls)). Status: verified.

Each villager's friendship is 2 bytes, at byte 4 of the record. On the 1st of Spring, villagers whose friendship reaches a threshold put a New Year letter in the mailbox, which stands left of the farmhouse door. The game chooses the letters after the night's changes, in which a villager you didn't talk to can lose 1 friendship. The save keeps the letters, so you can read the outcome from the next save's [message queues](#clock-and-farm) ([E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)):

| Villager | Index | Friendship: image offset | Letter at |
| --- | --- | --- | --- |
| Gray | 5 | 0x1F7E | 100 |
| Doctor | 8 | 0x1FA8 | 100 |
| Cliff | 11 | 0x1FD2 | 200 |
| Basil | 12 | 0x1FE0 | 150 |
| May | 16 | 0x2018 | 150 |
| Mayor Thomas | 17 | 0x2026 | 150, which changes his letter's text |
| Rick | 19 | 0x2042 | 100 |
| Duke | 21 | 0x205E | 150 |
| Ellen | 23 | 0x207A | 100 |
| Kai | 25 | 0x2096 | 100 |

Status: verified; each villager sent the letter at the threshold, and not one below it. In the decompilation, Saibara, index 4, sends one at 150 too; that's hypothesized, because his friendship fell to 149 overnight in both tests.

The decompilation names every index, from 0: an unnamed record, Jeff, Sasha, Karen, Saibara, Gray, Doug, Ann, the doctor, Elli, Pastor Carter, Cliff, Basil, Anna, Mary, Barley, May, Mayor Thomas, Lillia, Rick, Popuri, Duke, Manna, Ellen, Gotz, Kai, two unnamed records, Harris, Kano, the gourmet, Louis, Greg, an unnamed record, Stu, Won, and the player's child at 36. Status: verified for the five girls and the 10 villagers above; hypothesized for the others.

The game keeps 0x1D4-byte live records from RAM 0x80076220, in the same order, with the friendship at byte 2 and the affection at byte 4 ([E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)). The save keeps only six of their values.

### Animals

Each animal is an [animal record](#animal-record), in the animal region from image offset 0.

| Animal | Image offset | Save offset of the first record | Record size | Count | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| Chickens | 0x0000 | 0x0280 | 0xB4 | 10 | Verified for the first four records | [E017](evidence-log.md#e017-buy-a-chicken), [E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken), [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set) |
| Cows and sheep | 0x0708 | 0x0996 | 0xB8 | 20 | Verified for the first seven records | [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse), [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set) |
| Pond: 99 fish of 4 bytes, then a fed flag and 2 bytes of padding. See [Pond](#pond). | 0x1568 | 0x1813 | 0x190 | 1 | Verified for the first three fish, the fed flag, and the padding, which the game keeps | [E023](evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far), [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set), [E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited) |
| Dog | 0x16F8 | 0x19A6 | 0xF0 | 1 | Verified: its hearts value and training, and its kind and name ([E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited)) | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields), [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set) |
| Horse | 0x17E8 | 0x1A98 | 0xF0 | 1 | Verified | [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse), [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set) |
| Farm actions: the visitors and items the game places in the current area, such as the ranch's cows and sheep, a stray dog on the farm in the evening, which goes for the chicken or cow in its target, or a bug the farmer caught. When the farm starts, the game clears every slot without flag bit 17, which marks it held by the farmer; a saved stray dog was gone by the time the house showed, and one saved with the dog walk on stopped the load. A held slot keeps every byte, the fields that actions don't use included, through the load, the night, and the save. A stray dog leaves when its countdown, which starts at 0xFF, reaches 0. | 0x18D8 | 0x1B8A | 0xB0 | 6 | Verified | [E023](evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far), [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set), [E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited), [E053](evidence-log.md#e053-load-saves-with-a-birth-an-egg-and-harvest-sprites-at-work-and-run-a-stray-dogs-countdown-out), [E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set) |
| Extra chickens, which the save code clears: the game doesn't load them, and writes zero | 0x1CF8 | 0x1FB2 | 0xB4 | 3 | Verified | [E023](evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far), [E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited) |

The animal region ends at image offset 0x1F14 with four 4-byte farm mode slots, then a 2-byte spawn gate, five 2-byte move speeds, the pond's fish count at image offset 0x1F30, and a pending track. The game counts the fish into 0x1F30 each night (status: verified, [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)). In every save seen, the mode slots hold -1, the spawn gate and the pending track 0, and the move speeds 12, 18, 24, 30, and 36. The spawn gate is a place that an event sets: with it at 9, place 9 held two items 0x17A besides its usual 0x17B. The game plays the pending track once it can and sets it to 0: a saved 13 was 0 when the house showed. The game keeps the padding at image offset 0x16F6 (status: verified, [E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited)). It keeps the move speeds too. A harvest sprite at work on its job walks at twice the entry that its skill picks, one entry for each 52 points, and the speed sets how often it takes a step: with entry 4 at 100, a sprite watered 46 tiles where it watered 29 at 36. Walking to work doesn't use them. Mode slots 0 and 1 hold a coming birth in the barn: the newborn's livestock record, then the mother's. Slots 2 and 3 hold an egg in the incubator: the chick's chicken record, then the egg's kind. The morning after the birth or the hatching, the naming event builds the newborn in that record, and sets the slot to -1 once it has a name (status: verified, [E053](evidence-log.md#e053-load-saves-with-a-birth-an-egg-and-harvest-sprites-at-work-and-run-a-stray-dogs-countdown-out)).

The farm status screen counts each chicken, cow, and sheep by its record's kind, and lists each one with its name and hearts. It lists the horse on its first page only when the horse's kind isn't 0 ([E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken), [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)). It counts calves and young cows as cows, and lambs as sheep, and draws them with a smaller icon. A pregnant cow or sheep has a red heart on its icon. Each row ends with the birthday: a season icon, the day, and "Age" with the year. The day is the birthday's day value for chickens and cows, and that value plus 1 for sheep ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)).

Each night the game updates every animal record, as [Overnight updates](#overnight-updates) describes.

### Harvest sprites

The seven harvest sprites have records of 0xF8 bytes from image offset 0x59C0, save offset 0x5CF4, in the order Chef, Nappy, Timid, Hoggy, Staid, Bold, and Aqua. Byte 0x16 of each record is the sprite's hearts value: the "Help" page shows one heart for each 25. The first sprite's value is at image offset 0x59D6, save offset 0x5D0B, and RAM address 0x8007A64E. It's 2 bytes, as in the animal records: Chef at 300 showed 12 hearts. Status: verified ([E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields), [E035](evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes)).

The "Help" page also shows each sprite's name, from byte 4 as in the animal records, and its job: a sickle for bit 0 of the flags at byte 0xB8, harvesting, a watering can for bit 1, and an animal for bit 2, with the job days at byte 0xB4 as "5 Days left". A night of work took one day away from Nappy's watering and Hoggy's harvesting, and 2 from their hearts, from 50 to 48. Timid, with bits 2 and 5 set, kept 12 days and 50. Status: verified for the name, the job bits, and the job days ([E037](evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)). Every save so far held kind 0 in the sprites' records. The game writes 0x176 there as soon as a sprite shares the farmer's area, whatever the save held, and keeps any other value it loads until then. It doesn't read a sprite's birthday: with 0x7FFF in every sprite's kind and four birthday fields, the game ran through a day and a night, and the next save kept those values. Status: verified ([E038](evidence-log.md#e038-load-a-save-with-junk-in-the-harvest-sprites-kind-and-birthday)).

After the 0xAC-byte head that every animal record starts with, a sprite's record holds these fields, 2 bytes each but the last two. Offsets count from the start of the record ([E041](evidence-log.md#e041-load-a-save-with-the-harvest-sprites-other-fields-edited)):

| Offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0xAC | 2 | Number, 0 to 6: picks the sprite's spot at home and its row at work, Z 5800 less 200 per number. Chef given Nappy's number stood at Nappy's spot. | Verified |
| 0xAE | 2 | Harvest skill: each night with job bit 0 adds 1, up to 255 | Verified |
| 0xB0 | 2 | Water skill: each night with job bit 1 adds 1, up to 255; 300 became 255 | Verified |
| 0xB2 | 2 | Animal skill: each night with job bit 2 adds 1, up to 255 | Verified |
| 0xB4 | 2 | Job days | Verified ([E037](evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)) |
| 0xB6 | 2 | Carried item: an item ID, drawn over the sprite's head on the farm. The game clears an item with no farm picture, such as a sickle, and the night clears any item. | Verified |
| 0xB8 | 2 | Flags: bits 0 to 2 the job. Bit 5 makes the game skip the sprite, and the "Help" page draws a white figure on its job icon. The Japanese release sets it while the sprite is in a [PocketStation](#pocketstation-file) ([E076](evidence-log.md#e076-put-a-harvest-sprite-in-the-japanese-releases-pocketstation-file)). The game clears bit 11 on load, and the night clears bits 3, 4, 6, 8, and 9 and keeps 7 and 10. Bit 3 toggles with each talk. A gift that gets a line sets bit 4, which makes later gifts move the hearts by a smaller table, and bit 11 while the line shows. Bit 6 is set when the sprite starts a task, and bits 9 and 8 mark the animal job's trip to the barn. | Verified ([E054](evidence-log.md#e054-give-harvest-sprites-gifts-on-and-off-their-date-and-follow-a-sprite-on-the-animal-job)) but for bit 10, in the decompilation Chef's one-time reward, which a liked gift above 100 hearts didn't set, ; bit 7 is unused, and the game keeps it ([E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)) |
| 0xBA | 2 | Target animal: the livestock record that the animal job works on, or -1: Timid's was the cow's record while it milked her. Loaded and kept. | Verified ([E054](evidence-log.md#e054-give-harvest-sprites-gifts-on-and-off-their-date-and-follow-a-sprite-on-the-animal-job)) |
| 0xBC | 2 | Idle count: the game sets it to 1 while the farmer is away from the sprites' home | Verified |
| 0xBE | 6 | Saved task: a task number, step, and time, which the game copies into the head when the interrupt time reaches 300. The night sets the number to 0 when the job ends or there is none. | Verified |
| 0xC4 | 4 | A season and a day, 2 bytes each, the day counting from 0: a gift on that date moves the sprite's hearts five times as far, so a turnip gave 15 instead of 3 | Verified ([E054](evidence-log.md#e054-give-harvest-sprites-gifts-on-and-off-their-date-and-follow-a-sprite-on-the-animal-job)) |
| 0xC8 | 0x30 | The carried item's sprite state, which holds RAM addresses. The night sets its 4 bytes at 0x14 to 0. | Verified |

The game reads the number, the target animal, and the saved task number as indexes into its tables, so keep them in range when you edit a record.

### Farmer's position

Image offset 0x3160, save offset 0x3443, holds three signed 4-byte values: X, height, and Z. In live RAM, at 0x80071B00, they're the farmer's position ([E010](evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram), [E011](evidence-log.md#e011-save-under-pcsx-redux-steered-by-position)). The game saves after the night, so every save it makes holds where the farmer wakes: X −90, Z 541 in the first house. The game doesn't load it: after loading an edited X 300, Z −300, it moved the farmer to the house's wake spot within 1,200 frames, and that spot is X 791, Z 258 in the house at level 1. Status: verified ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E031](evidence-log.md#e031-load-a-larger-house-without-its-flag-and-fill-a-coop-feed-bin)).

The farmer's facing is at RAM address 0x80071A38, and the save at image offset 0x3098, save offset 0x3379, 2 bytes: 0 Down, 1 Left, 2 Up, and 3 Right ([E010](evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram)). The game loads it: an edited 2 held after the load. The night sets it to 0, so every save the game makes holds 0. Status: verified ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)).

### Event flags

The event flags are 0x94 bytes from image offset 0x228C, save offset 0x2551, and RAM address 0x8006C870: 37 little-endian words of 32 bits, one bit for each of 1,184 flags. Flag `n` is bit `n mod 8` of the byte at image offset `0x228C + n div 8`, so 1 sets it. The checksum at save offset 0x257F splits the block after flag 0x16F, so convert each flag's byte with the formula in [Save image](#save-image). The game loads every flag and saves it: a save that set all 533 flags without a row kept each of them through a day and a night. Status: verified for the block ([E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E049](evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited)); the flags below are checked one by one.

The game sets the date and weather flags at the start of each day, not when it loads a save. If you edit the date, the old flags stay until the next morning, so set the matching flags too ([E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far)). The decompilation's villager schedules test these flags, so stale flags may move people to another day's places; that's hypothesized.

The flags fall into four ranges: the state of the day and the farm, from 0x00 to 0xC8; the story flags, from 0xC9 to 0xFA; the events' done flags, from 0xFB to 0x2BD; and 0x2BE to 0x49F, which nothing uses. Every flag that the decompilation's code or the disc's event data names has a row below, and so does each range of spare flags, which nothing names. The [`event-flags`](../../docs/tooling-disc.md#list-what-the-disc-does-with-each-event-flag) script lists, for each flag, the event scripts that set or test it and the events' triggers that need it, and with `--events`, each event's trigger ([E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures)).

| Flags | Meaning | Status | Evidence |
| --- | --- | --- | --- |
| 0x00, 0x01, 0x06, 0x2D to 0x36, 0x77 | Spare: no code and no event data on the disc names them, and the game keeps them as they are | Verified | [E049](evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited), [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures) |
| 0x02, 0x03, 0x05 | A request is busy, an event is running, and a cue latch is reset, in the decompilation. Set while an event runs, 0x05 only outside the house, and cleared when it ends | Verified in RAM | [E034](evidence-log.md#e034-clear-and-set-the-done-flags-of-events), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x07, 0x09, 0x0A | An item landed in the shipping bin, for 48 frames (0x07), the scene at the bed (0x09), and the farmer is asleep (0x0A) | Verified in RAM | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x08 | The group watches the first sunrise: talking round it, after midnight on Winter 30, sets the flag, which clears before the morning | Verified in RAM | [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x04 | A cue latch is set, in the decompilation | Hypothesized: only a mode that no script uses sets it | [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x0B to 0x11 | Today's weekday, from Sunday: only `0x0B + weekday` is set | Verified | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x12 to 0x16 | Today's weather: only `0x12 + ` the weather value at image offset 0x6088 is set. The values are sun, rain, snow, storm, and blizzard. The screen showed the first three. With the last two, the farmer can't leave the house, and only the decompilation tells them apart | Verified; the names of the last two are hypothesized | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x17 to 0x1A | This season, from Spring: only `0x17 + season` is set | Verified | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x1B | The player isn't married. Set in every save seen; with it clear, the morning sets the family's date flags | Verified | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E048](evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday) |
| 0x1C to 0x20 | Married to Karen, Ann, Elli, Mary, or Popuri: the player's wedding sets the bride's flag and clears 0x1B | Verified | [E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x21 to 0x25 | A rival couple has married: Karen and Rick, Ann and Cliff, Elli and the doctor, Mary and Gray, Popuri and Kai | Verified | [E047](evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x26 to 0x2A | The same couples' wedding is today | Verified | [E047](evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x2B | Today has a dated event, and the day is sunny. The morning sets it on Spring 1, 8, 18, and 22, Summer 1, 7, 12, 20, and 24, Fall 3, 9, and 21, and Winter 10 and 24 | Verified | [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x2C | The player's wedding is today, in the decompilation | Hypothesized: nothing that the game runs reaches the code that sets it, and no wedding set it | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x37 | The blacksmith is working on an order, and his smithy is locked. The night that finds the order's timer at 0 clears it | Verified | [E078](evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release) |
| 0x38 | A building is under way: the build's timer counts down only while it's set, and the finished build clears it | Verified | [E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags) |
| 0x39 to 0x3E | The greenhouse is built (0x39), then the carpenter's upgrades in the order he offers them: the chicken coop, the house, the barn, the house again, and the greenhouse | Verified: each finished build sets the next flag with its level, and the greenhouse sets 0x39 and 0x3E | [E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags), [E060](evidence-log.md#e060-load-and-sleep-with-the-estate-flags-last-bits-and-the-notices-high-bytes-set), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x3F, 0x40 | It's past noon, set away from the farm, and past 6:00 PM, set on the farm | Verified in RAM | [E034](evidence-log.md#e034-clear-and-set-the-done-flags-of-events), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x41 | The player is married: the night updates the family only while it's set | Verified | [E048](evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday) |
| 0x42 to 0x44 | On the way out of the mine behind the waterfall (0x42) or on the lake's island (0x43), and on the way down a hole (0x44). Arriving clears them | Verified in RAM | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x45 | You put lumber in the fireplace of the house at level 2 in winter | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x47, 0x48 | The night's update is running (0x47), and the farmer sleeps with a diary entry (0x48) | Verified in RAM | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x4B, 0x4C | The wife's day: talked to today (0x4B), in the decompilation, and one that it doesn't name (0x4C). The scene on the morning of the 30th ignored day sets both, and the next morning clears them | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x4D | The wife has a request, on a morning with her affection at exactly 10,000 or 15,000, unless the day has a dated event. The morning also sets 0xAF | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x46, 0x49 | You press X at the house's kitchen counter with the wife behind it (0x46), and the farmer collapses, from fatigue 100 (0x49), which the game uses up in the same frame | Verified in RAM | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x4A | One that the decompilation doesn't name | Hypothesized: the game only clears it | [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x4E to 0x52 | The wife is pregnant, the couple has a child, and the child's three stages. The third starts at 120 days | Verified | [E048](evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x53 to 0x5A | Items fished up once: a power berry in the winter sea (0x53), the carp (0x54), the char (0x55), the catfish (0x56), the squid (0x57), the angler (0x58), the sea bream (0x59), and a recipe for fries in the spring sea (0x5A). The carp needs the other five fish, the char needs 0x5B to 0x5D, the squid 0x5E, and the bream 0x5F | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x5B to 0x5D | You cooked sashimi, grilled fish, or sushi and recorded the recipe | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x5E | You threw a small fish into the sea at the beach. The pond isn't involved, though the decompilation's name says so | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x5F | 200 fish were shipped | Verified | [E058](evidence-log.md#e058-ship-fish-grass-and-a-basket-at-the-shipping-bin-and-put-a-fish-in-the-pond) |
| 0x60 to 0x62 | Items dug up once in the mines: a recipe (0x60) and a power berry (0x62) on the lake's island, and a power berry behind the waterfall (0x61) | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x63 to 0x66 | Each opens another book on one of the library's shelves: 0x63 on shelf 1, 0x64 on shelf 0, 0x65 on shelf 2, and 0x66 on shelf 3. Entering the mine on the lake's island sets 0x63, reaching the fifth floor of the mine behind the waterfall sets 0x64, and Greg's visit, when the pond has 50 fish, sets 0x66 | Verified for the shelves and for what sets 0x63, 0x64, and 0x66. Nothing was found that sets 0x65 | [E078](evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x67 to 0x6F | A phone order is due: knife, frying pan, pot, mixer, whisk, rolling pin, oven, seasoning set, or a power berry (0x6F). The order at the inn's phone sets the flag, and the delivery at the farm clears it | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x70, 0x71 | The refrigerator (0x70) or the toolbox (0x71) was opened | Verified in RAM | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x73 | Yesterday was a storm: a night after weather 3 sets it | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x72, 0x74 | The wife is at home, set on entering the house at 22:00 or later (0x72), and Barley's dog and yours have met (0x74), which the decompilation calls the dog placed | Verified | [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x76 | The farmer has confessed at the church today. While it's set, the confessional box doesn't open. In the decompilation, the morning clears it | Verified | [E074](evidence-log.md#e074-litter-give-a-hated-gift-hit-a-chicken-and-confess-at-the-church) |
| 0x78 to 0x95 | Today's day of the season, from the 1st: only `0x78 + day` is set | Verified | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x96 | The first year. The game clears it when the year changes, not when you edit the year | Verified | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) |
| 0x97 | Today is the player's birthday. The morning sets it when the date matches the player's birthday | Verified | [E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited) |
| 0x98, 0x9A | Today is the wife's or the child's birthday. The child's is read from villager record 36 until the child is born | Verified | [E048](evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x99 | Today is the day the bride was chosen | Verified | [E048](evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday) |
| 0xA0 | The day's shipment is settled: set when it's collected at 17:00 and at night, and cleared in the morning | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x9D to 0x9F | The ending's night, just before the staff roll (0x9D), and the cat's messages at the inn (0x9E) and in section 184 (0x9F), each shown once | Verified, 0x9D in RAM | [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x9B, 0x9C | Two flags of the overlay that the decompilation calls swind | Hypothesized: only that debug screen sets them, and normal play doesn't reach it | [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0xA1, 0xA2 | The treasures picked up: the power berry of section 71, map 11, which only Winter's areas hold, and the coin of section 56, map 43. X at the treasure's zone sets the flag and gives the item once: you eat the berry as you pick it up, for 10 more stamina and maximum stamina, and the coin adds 10 G | Verified | [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures) |
| 0xA3 to 0xAC, 0xAE, 0xB1 to 0xC8 | Spare, as 0x00 above | Verified | [E049](evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited), [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures) |
| 0xAD, 0xAF, 0xB0 | The farmer woke late, until the morning's message shows (0xAD), the wife has a request, with 0x4D (0xAF), and an event is running outside the house (0xB0) | Verified | [E034](evidence-log.md#e034-clear-and-set-the-done-flags-of-events), [E035](evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0xC9 to 0xFA | Story flags: the event scripts set them, and an event's trigger can require one set and one clear. [Events](events.md#story-flags) says what each one records. 0xD2 to 0xD4, 0xDC, 0xE5, and 0xF6 are spare: nothing on the disc or in the code sets or tests them | Verified | [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags), [E084](evidence-log.md#e084-play-every-event-and-read-what-it-shows) |
| 0xE0 to 0xE4 | Karen's, Ann's, Elli's, Mary's, or Popuri's affection has passed 1,500. Each night the game sets the flag of each girl whose affection is more than 1,500: 1,501 sets it, and 1,500 doesn't | Verified for all five; the threshold was tested on Karen and Ann | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) |
| 0xE6 to 0xE8 | Set by talks: with Cliff on Fall 14 to 17 of the first year (0xE6), with Greg, who offers a fishing rod (0xE7), and with Kai at the inn in the second Summer, up to the 23rd (0xE8). For 0xE6 and 0xE8, only the first answer sets the flag | Verified | [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0xE9 to 0xF5, 0xF7 to 0xF9 | A villager gave you a recipe: a gift at friendship 100 or more, with house level 1 or more, sets the flag | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0xFB to 0x2BD | Done flags: event `n`, one of the game's 451, sets flag 0xFB + `n` when it starts. The game saves it, and a set flag stops the event's triggers from starting it again. A trigger entry with bit 15 of its flags starts its event without setting the flag, so the event can play every year. The disc's trigger tables hold entries for 313 events, and its data names 343 of the 451 flags. [Events](events.md) says when each event starts, what it shows, and what it changes | Verified for the events that [Events](events.md) marks played | [E034](evidence-log.md#e034-clear-and-set-the-done-flags-of-events), [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E084](evidence-log.md#e084-play-every-event-and-read-what-it-shows) |
| 0x10A, 0x10D, 0x10F, 0x112 | The done flags of events 15, 18, 20, and 23, which need Popuri's, Karen's, Mary's, or Elli's affection at 15,000 or more. Event 20 starts when the farmer leaves the house between 14:00 and 16:59, and Mary comes to the door | Verified | [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x115 to 0x119 | The done flags of events 26 to 30, which need Karen's, Ann's, Elli's, Popuri's, or Mary's affection at 5,000 or more, each in her own place and hours | Verified | [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x2A9 to 0x2B5 | Events 430 to 442, on Winter 14 and Winter 24, and event 438, after midnight on Winter 30. For a single farmer, the first two days' scenes need a girl's affection at 10,000 or more, and events 431 and 437 need a wife. The triggers are repeatable, so these flags stay clear | Verified | [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |
| 0x107 | Event 12's done flag, set in every save seen. Its trigger plays it anywhere on the 2nd of Spring of the first year | Verified | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E034](evidence-log.md#e034-clear-and-set-the-done-flags-of-events), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x1C1 | Event 198's done flag, set in every save made after the first night. One of its triggers plays it on leaving the house between 6:00 and 11:59 on the 3rd of Spring of the first year | Verified | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E034](evidence-log.md#e034-clear-and-set-the-done-flags-of-events), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x129, 0x22D | The done flags of event 46, which plays on Winter 30, and event 306, which plays on the morning that the year changes | Verified | [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500), [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x2BE to 0x49F | Spare, as 0x00 above. The scripts can name flags only up to 0x2EF, and the step that names any flag names none of these | Verified | [E049](evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited), [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures) |
| 0x11E, 0x143, 0x15F, 0x163, 0x164, 0x185, 0x186, 0x192, 0x19B | Done flags of events 35, 72, 100, 104, 105, 138, 139, 151, and 160, which the game's code tests by number | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them) |
| 0x10E, 0x122, 0x13D, 0x184 | Done flags of events 19, 39, 66, and 137, which the game's code tests by number | Verified | [E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them), [E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags) |

The decompilation names more flags, such as 0x02 and 0x03 for a request or an event that's running and 0x0A for sleeping. They describe the moment, and no save seen sets them: E003's RAM dump in a shop held 0x02 and 0x03 ([E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far)). The game records each heart event you've seen in its done flag. [Events](events.md) lists every event with its done flag; to check one, trigger it and read which done flag it sets in RAM, or set the flag in a save and see that the event doesn't play ([E034](evidence-log.md#e034-clear-and-set-the-done-flags-of-events), [E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures)). For each girl, a chain of five events shows her rival's courtship while her affection stays below a limit, each event needing the one before: events 31 to 35 for Popuri and Kai, 40 to 44 for Ann and Cliff, 47 to 51 for Karen and Rick, 55 to 59 for Elli and the Doctor, and 61 to 65 for Mary and Gray (verified, [E084](evidence-log.md#e084-play-every-event-and-read-what-it-shows)).

### Clock and farm

The region at image offset 0x2320 starts with twelve 4-byte values: the farm's step and sub-step, 2 and 2 in every save seen, then ten words that no code reads. The game doesn't load the step or the sub-step: a save with step 3 loaded and played with 2 in RAM, and the sub-step read 3 after every load. It loads the ten words and saves them unchanged ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)). The clock follows at 0x2350, save offset 0x2617: the date, then the hour, the minute, the hours and minutes since 6:00, an unused value, and the minutes since midnight, 2 bytes each. The game saves after the night, so every save it makes holds 6:00, with 0, 0, and 360 after the minute. The game loads the hour and the minute: an edited save at 16:30 loaded at "PM 4:30", the farmer said "I overslept...", and the shipper came at 5:00 PM ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)). It loads the counts after them as they are, and counts each on its own: a save at 6:00 with 7 hours, 33 minutes, and 1,100 minutes since midnight read 7, 41, and 1,108 at 6:08, and entering the farm set the evening flag, event flag 0x40, from the minutes since midnight. The night sets them to 0, 0, and 360, and leaves the unused value as it is ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)). Status: verified. The clock doesn't run while the farmer is indoors.

The estate, the decompilation's record of the farm, fills the rest, from image offset 0x2364, save offset 0x262B. Its main fields:

| Field | Image offset | Save offset | Size | Status |
| --- | --- | --- | --- | --- |
| Kitchen utensils, one bit each from bit 0: knife, frying pan, pot, mixer, whisk, rolling pin, oven, and seasoning set | 0x2364 | 0x262B | 1 | Verified; each bit, set or clear, let or kept a recipe that needs its utensil from being cooked ([E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count), [E056](evidence-log.md#e056-cook-from-records-that-name-each-utensil-bit-cook-a-dish-anew-against-its-record-and-give-wrapped-gifts)) |
| Animals that died, on the fifth row of the first farm status page's list. From 10, the ending asks the farmer to leave | 0x2365 | 0x262C | 1 | Verified ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E078](evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release)) |
| House level, 0 to 2: the game picks the house from it, and the farmer wakes at that house's spot | 0x2366 | 0x262D | 2 | Verified for 1, with and without event flag 0x3B ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store), [E031](evidence-log.md#e031-load-a-larger-house-without-its-flag-and-fill-a-coop-feed-bin)) |
| Barn and coop levels: 1 is the larger building, and the first status page adds 20% to its building score for each. In the barn, 2 is the Cheese Maker and 3 the Yarn Maker; in the coop, 2 is the Mayonnaise Maker | 0x2368 | 0x262F | 2 each | Verified for the score ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)), and for the makers ([E078](evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release)) |
| Greenhouse level: its crops grow only when it isn't 0 | 0x236C | 0x2633 | 2 | Verified: crops grew at 1 and not at 0 ([E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles), [E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags)) |
| The flower in the request box: X at the box with empty hands gives it back, and the night clears a flower out of its season | 0x236E | 0x2635 | 2 | Verified ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)) |
| The build's timer: while event flag 0x38, a build in progress, is set, each morning takes 1 from it, and below 0 the build finishes | 0x2370 | 0x2637 | 2 | Verified ([E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags)) |
| The blacksmith's order timer: 2 for a tool or an accessory and 4 for a maker when you place the order. Each night takes 1 from it, and the night that finds it at 0 clears event flag 0x37 | 0x2372 | 0x2639 | 2 | Verified ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited), [E083](evidence-log.md#e083-play-the-remaining-moments-on-the-japanese-release)) |
| The fish shipped, of every size: at 200 the game sets event flag 0x5F | 0x2374 | 0x263B | 2 | Verified ([E058](evidence-log.md#e058-ship-fish-grass-and-a-basket-at-the-shipping-bin-and-put-a-fish-in-the-pond)) |
| Today's lumber deliveries, which the night clears | 0x2376 | 0x263D | 2 | Verified ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)) |
| Farm name, coded as animal names, which the status pages show before "Farm" | 0x2378 | 0x263F | 18 | Verified ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)) |
| Estate flags: bits 2 to 7 each put a fish mark on the first status page; bits 8, 9, and 20 record that the blacksmith delivered the Cheese Maker, the Yarn Maker, and the Mayonnaise Maker, bit 10 the beehive, bit 13 the greenhouse, and bit 22 honey's bonus; the night sets bit 14 and clears bits 15, 17 to 19, and 26, and 12:00 on the farm sets bit 18 | 0x2390 | 0x2657 | 4 | Verified ([E061](evidence-log.md#e061-load-saves-with-each-fish-mark-bit-of-the-estate-flags-set-alone), [E060](evidence-log.md#e060-load-and-sleep-with-the-estate-flags-last-bits-and-the-notices-high-bytes-set), [E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited), [E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags)) |
| Notices seen: one bit for each notice the night has posted to the mailbox, so it posts each once | 0x2394 | 0x265B | 4 | Verified for bits 0 and 8 to 10; the high bytes are kept ([E060](evidence-log.md#e060-load-and-sleep-with-the-estate-flags-last-bits-and-the-notices-high-bytes-set), [E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags)) |
| The fish in the pond, which the game counts from the pond's table as a fish goes in | 0x239C | 0x2663 | 2 | Verified ([E058](evidence-log.md#e058-ship-fish-grass-and-a-basket-at-the-shipping-bin-and-put-a-fish-in-the-pond)) |
| Refrigerator, which its screen calls the icebox: 64 stored items | 0x23A2 | 0x2669 | 0x180 | Verified ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store)) |
| Toolbox: 64 stored items | 0x2522 | 0x27EC | 0x180 | Verified ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store)) |
| Cabinet: 64 stored items | 0x26A2 | 0x296F | 0x180 | Verified ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store)) |
| Four more shipped counts: fish of every size, then blue, red, and green grass. At 51 blue or green grass, the night posts a notice | 0x284E | 0x2B1F | 2 each | Verified ([E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags), [E058](evidence-log.md#e058-ship-fish-grass-and-a-basket-at-the-shipping-bin-and-put-a-fish-in-the-pond)) |
| Today's shipped value: the shipper adds it to the money and this month's earnings at 5:00 PM, and clears it | 0x2858 | 0x2B29 | 4 | Verified, with all 4 bytes ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E036](evidence-log.md#e036-read-the-medals-the-shipped-value-and-the-past-ledgers-past-3-bytes)) |
| The three seasons before this one, last first: earnings, then expenses, 4 bytes each. The earnings page labels each, such as "Hard worker" | 0x2864 | 0x2B35 | 8 each | Verified, with all 4 bytes of each ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E036](evidence-log.md#e036-read-the-medals-the-shipped-value-and-the-past-ledgers-past-3-bytes)) |
| Two queues of 20 messages: the mailbox's, then those still waiting. Each is a 2-byte message number, a 1-byte kind, 2 for a letter, and a 1-byte timer, and kind −1 marks a free entry. A letter's number picks its sender. A waiting message's timer counts the nights it waits; a message in the mailbox holds the day of the season it arrived, and the night removes it when that day comes round | 0x287C | 0x2B4D | 4 each | Verified ([E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds), [E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)) |
| Power berries eaten, which the first status page shows as red berries | 0x291C | 0x2BEE | 2 | Verified ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)) |
| Event bits: bits 4, 5, and 7 to 9 each record a power berry that you got from one source: bit 4 the medal exchange, which then lists 500 lumber, bit 5 the first win of the Summer swimming race, bit 7 Anna, for the flowers she takes, which 90 grown flowers start, bit 8 the Harvest Goddess, for an offering at her spring, and bit 9 the old cedar, for sparing it; nothing sets bit 2 | 0x291E | 0x2BF0 | 2 | Verified ([E066](evidence-log.md#e066-win-the-summer-swimming-race), [E065](evidence-log.md#e065-take-delivery-of-the-ordered-power-berry), [E064](evidence-log.md#e064-swing-the-ax-at-the-old-cedar), [E063](evidence-log.md#e063-make-offerings-at-the-goddesss-spring), [E062](evidence-log.md#e062-walk-out-of-the-house-at-noon-with-90-grown-flowers), [E059](evidence-log.md#e059-buy-the-power-fruit-at-the-horse-races-medal-exchange), [E060](evidence-log.md#e060-load-and-sleep-with-the-estate-flags-last-bits-and-the-notices-high-bytes-set)) |
| Shipping basket: a count, a count of each kind in the order of the shipped counts, and the value. Square with the basket at the bin adds them to the shipment and clears them | 0x2920 | 0x2BF2 | 0x38 | Verified ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited), [E058](evidence-log.md#e058-ship-fish-grass-and-a-basket-at-the-shipping-bin-and-put-a-fish-in-the-pond)) |
| Barn feed bins: the night feeds each cow or sheep in the barn from the first full bin, and then clears them | 0x2958 | 0x2C2B | 22 | Verified ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited), [E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags)) |
| Coop feed bins: each night, every chicken in the coop not fed that day eats from the first nonzero bin, and the night clears them | 0x296E | 0x2C41 | 10 | Verified ([E031](evidence-log.md#e031-load-a-larger-house-without-its-flag-and-fill-a-coop-feed-bin)) |
| 80 cooking records of 22 bytes. See [Cooking record](#cooking-record). | 0x2978 | 0x2C4B | 22 each | Verified ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)) |
| Status flags, such as which buildings you don't have yet. The game works bits 0 to 22 out from other fields on load, and keeps bits 24 to 31 | 0x3058 | 0x3339 | 4 | Verified ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)) |
| The rucksack's upgrade timer: each night takes 1 from it | 0x305C | 0x333D | 2 | Verified ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)) |
| The blacksmith's order: the ID of the tool, accessory, or maker that he works on, and 0 for none. While it's a tool, the "Level" page shows "Rebuilding" in the tool's row. An order costs 1,000 G to 3,000 G and an ore, or 20,000 G and adamantite for a maker. He hands it over when you talk to him in the smithy, and the order becomes 0 | 0x305E | 0x333F | 2 | Verified ([E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags), [E078](evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release)) |

The tables above give the lumber, fodder, feed, shipped counts, and this month's earnings and expenses. The spec gives every other field, and every byte of the region is verified ([E066](evidence-log.md#e066-win-the-summer-swimming-race)).

### Player

The player region, from image offset 0x3060, save offset 0x3341, holds the player's name, stamina, fatigue, the rucksack's level, the facing, the tool skill, a happiness value, the money, and the medals, then the player's birthday at 0x30DE, save offset 0x33C0. The held tool and item, the rucksack's 8 tool slots and 8 item slots, and the item shown follow as [stored items](#stored-item) from 0x30E4, save offset 0x33C6; every slot is verified at rucksack level 2, where R1 and R2 bring each tool and item out in turn ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store), [E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)). After the [position](#farmers-position) come the farmer's recent positions, two sprite states, and the player's wedding at 0x3320, save offset 0x3607. Status: verified for the fields in this table and the tables above; the spec gives the rest, with what the game does with each.

No screen shows stamina or fatigue, but the night reads them. The morning adds 7 stamina for each hour slept plus 50, at most 127 and up to the maximum, and takes 2 fatigue for each hour plus 5. Fatigue of 50 or more at bedtime makes the farmer oversleep: 74 added 240 minutes, and he woke at 10:00 ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)).

The game rebuilds the tool charge, the current action, the mode state, the mode, the previous facing and mode, the script steps, the shown item, the place, the velocity, the trails, their poses, and the body's animation block when it loads a save, and keeps the padding and the fields that the spec marks as kept ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited), [E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)).

Happiness and the sound sequence stay hypothesized, and the spec gives each reason: nothing in the game changes happiness, and only a new game reads the sound sequence ([E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)).

| Field | Image offset | Save offset | Size | Status |
| --- | --- | --- | --- | --- |
| Name, coded as animal names, which the first farm status page shows | 0x3060 | 0x3341 | 18 | Verified ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)) |
| Stamina, its maximum, and fatigue, which runs from 0 to 100. Each use of the watering can took 1 stamina and added 1 fatigue | 0x3072 | 0x3353 | 2 each | Verified ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)) |
| Idle frames: at 101 or more, the farmer lies down and sleeps where he stands, and a loaded 291 kept him lying down | 0x307A | 0x335B | 2 | Verified ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)) |
| Rucksack level, 0 to 2: 2 << level tool slots, and as many item slots | 0x307E | 0x335F | 2 | Verified ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store), [E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)) |
| Item slots, which the game sets with the level: R2 puts a carried item away only while slot item slots − 1 is empty | 0x3080 | 0x3361 | 2 | Verified ([E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)) |
| The villager and the animal talked to; the night sets them to −1 and 0 | 0x3082 | 0x3363 | 2 each | Verified ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)) |
| Script running: while it's 0, the game clears state flag bit 23, the scripted input. Loading a save sets it to 0 | 0x3086 | 0x3367 | 2 | Verified ([E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)) |
| The minutes of the day when the night ended, 360, and when the farmer went to bed. The night counts the hours slept from them | 0x308A | 0x336B | 2 each | Verified ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)) |
| A walk the game takes on its own while state flag bits 1 and 3 are set: the frames left, then the direction, 0 Up, 1 Right, 2 Down, and 3 Left | 0x308E | 0x336F | 2 each | Verified ([E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)) |
| Cow reins: while it's 1, X on a grown cow mounts it and the farmer rides it, and with 0 X pets the cow | 0x3094 | 0x3375 | 2 | Verified ([E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited), [E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)) |
| Latches: the game sets the stamina and fatigue bands from the loaded values, bit 3 stops fatigue and tool skill from rising, and the night clears them | 0x3096 | 0x3377 | 2 | Verified ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)) |
| [Facing](#farmers-position) | 0x3098 | 0x3379 | 2 | Verified ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)) |
| The address and kind of the record the farmer last picked up: the dog wrote 0x800759E4 and 0x2100 | 0x30B0 | 0x3392 | 4 each | Verified ([E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)) |
| The buttons a script holds and presses for the farmer, in place of the pad while state flag bit 23 is set | 0x30C4 | 0x33A6 | 4 each | Verified ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited), [E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)) |
| State flags: the game clears bits 18 and 23 on load, and keeps bits 16, 19, 24, and 31 | 0x30CC | 0x33AE | 4 | Verified ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited), [E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)) |
| Six [confession counts](#confession-counts), what the farmer can confess at the church | 0x30D0 | 0x33B2 | 2 each | Verified ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited), [E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited), [E074](evidence-log.md#e074-litter-give-a-hated-gift-hit-a-chicken-and-confess-at-the-church)) |
| The player's birthday: a season and a day counted from 0. On that morning the game sets event flag 0x97, and Popuri, at 40,000 affection, sent a letter | 0x30DE | 0x33C0 | 2 each | Verified ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)) |
| [Position](#farmers-position): X, height, and Z, 4 bytes each, then 4 bytes of padding | 0x3160 | 0x3443 | 16 | Verified: X and Z ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E031](evidence-log.md#e031-load-a-larger-house-without-its-flag-and-fill-a-coop-feed-bin)); the load puts the farmer on the ground whatever the saved height, and keeps the padding ([E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)) |
| The animation block that an event binds for the farmer: the game keeps it, and draws him from it while state flag bit 20 is set | 0x32F0 | 0x35D6 | 0x30 | Verified ([E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)) |
| The player's wedding: a date, the groom, 41 for the player, and the bride's villager index, as the [rival weddings](#weather-options-and-weddings) are laid out. On the first morning in the house on or after the date, while event flag 0x1B is set, the wedding plays at the church, and stamps the date, weekday included, with the day's | 0x3320 | 0x3607 | 12 | Verified ([E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)) |
| Five toy records: 4 bytes that the game keeps, then a toy's animation block, which the game rebuilds on load | 0x3330 | 0x3617 | 0x34 each | Verified ([E069](evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)) |

#### Confession counts

The church's confessional box opens from 13:00 to 15:59, in the decompilation. It lists the two highest of these counts, a third line that no count backs, and "Nothing". Confessing one takes 1 off its count, and each has its own effect ([E074](evidence-log.md#e074-litter-give-a-hated-gift-hit-a-chicken-and-confess-at-the-church)). Each count stops at 15, in the decompilation.

| Count | Image offset | Save offset | Listed as | What raises it | What confessing it does |
| --- | --- | --- | --- | --- | --- |
| 0 | 0x30D0 | 0x33B2 | Littered | An item thrown on the ground in the village's map, 19, which also takes 1 friendship from every villager | Every villager gains 1 friendship and 200 affection |
| 1 | 0x30D2 | 0x33B4 | Razzed villager | A gift that a villager hates, which also takes 9 of that villager's friendship | Every villager gains 1 friendship and 100 affection |
| 2 | 0x30D4 | 0x33B6 | Didn't feed animal | A night with estate flag bit 27 set ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)) | Every chicken, cow, and sheep gains 1 affection |
| 3 | 0x30D6 | 0x33B8 | Let animal die | An animal's funeral ([E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)) | Every villager gains 10 friendship and 500 affection |
| 4 | 0x30D8 | 0x33BA | Was mean to animal | A tool that hits an animal, tested with the hammer on a chicken | Every chicken, cow, and sheep gains 1 affection |
| 5 | 0x30DA | 0x33BC | Overslept | Nothing seen: a night that overslept until 10:00 left it at 8 ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)), because the game counts the hours past 8:00 while the clock still stands at 6:00 | Nothing |

### Field and greenhouse tiles

The field is 25 rows of 45 tiles of 8 bytes, row by row, from image offset 0x345C, save offset 0x3745. Tile (row r, column c) is at image offset 0x345C + 8 × (45r + c), and its centre is at X −4200 + 400c, Z 1400 − 400r, in the units of the farmer's position. Row 0 is the row nearest the farmhouse, and column 0 the one nearest the mailbox. The greenhouse is 7 rows of 7 tiles from image offset 0x5784, save offset 0x5AB4, with the centre of tile (0, 0) at X −1420, Z 1020 in the decompilation. Status: verified for the field's rows and columns, which the screen showed in place, and for the record; where each greenhouse tile is in the greenhouse is hypothesized ([E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).

| Byte | Size | Field | Status |
| --- | --- | --- | --- |
| 0 | 2 | What the tile holds: soil, as in the next field, the item ID of the seed of a crop growing there, or an object | Verified for the values below marked so |
| 2 | 2 | The ground: 0x167 untilled, 0x168 tilled, 0x169 watered, 0x16A sown, 0x16B watered and sown | Verified |
| 4 | 1 | A crop's growth stage, from 0 when sown | Verified |
| 5 | 1 | The days a crop has been watered at its stage | Verified |
| 6 | 2 | Growth flags: bit 15 skips one day's growth; the low 4 bits pick grown grass's look among its neighbours, and bits 4 to 14 change nothing drawn and stay overnight | Verified ([E037](evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)) |

Bytes 4 and 5 hold leftover values, such as 0x67 and 1, on tiles without a crop, and the game doesn't read them there.

The values a tile can hold, from the saves and the decompilation:

| Value | What the tile holds | Status |
| --- | --- | --- |
| 0x167, 0x168, 0x169 | Untilled, tilled, or watered soil; the ground holds the same | Verified for 0x168 and 0x169 |
| 0x22 to 0x35 | A crop, by its seed's item ID, such as 0x22 for turnips | Verified for all 20 ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)) |
| 0x36 | Grass, by the grass seeds' ID. At stage 3, a sickle gives 1 fodder and takes it back to stage 1 | Verified ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)) |
| 0x3A, 0x3E, 0x40 | A stone, a branch, or weeds | Verified: the screen shows them where the save puts them |
| 0x3B, 0x3C, 0x3D | The top-left tile of a big stone, a rock, or a stump, each 2 tiles by 2. A strong enough hammer, or ax for the stump, clears all four tiles from any of them, and a stump gives 6 lumber | Verified ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)) |
| 0x16C to 0x174 | The other three tiles of those, in threes: right, bottom-right, bottom-left. 0x16C to 0x16E belong to the big stone, 0x16F to 0x171 to the rock, and 0x172 to 0x174 to the stump | Verified ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)) |
| 0x3F, 0x175 | Lumber you can pick up, and lumber splintered by a night into rain, snow, a storm, or a blizzard, which you can't | Verified ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)) |

The screen draws a crop by its value and stage: a sown crop at stage 0 shows only seeds in the soil, a turnip at stage 1 a sprout, and a crop at its grown stage the ripe plant. A summer crop in spring shows no plant ([E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).

Each night, the game updates every field tile, and every greenhouse tile when the greenhouse level isn't 0 ([E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)):

- A crop whose season isn't today's withers to tilled soil, 0x168, with its stage, days, and flags cleared. In the decompilation, last season's crop past stage 0 drops to stage 1 instead, and grass grows in any season.
- Watered ground dries: 0x16B becomes 0x16A, and 0x169 becomes 0x168, in the value too when it held 0x169.
- A crop on watered ground below its grown stage counts a day, or clears bit 15 instead when it's set. When its days reach the crop's days for that stage, the stage moves on, the days go back to 0, and the ground becomes tilled soil, 0x168, so it needs watering again.
- An untilled tile can turn into weeds, value 0x40, at random: 1 in 128 a night in spring, in the decompilation. Each card of E029 grew 7.
- On a morning with rain, every tilled or sown field tile's ground becomes watered, 0x169 or 0x16B, and its value stays. The greenhouse stays dry.

When you pick a grown crop that regrows, its stage goes back to the crop's regrow stage and bit 15 is set, so the next watered night doesn't count: a picked cucumber went from stage 3 to stage 1 ([E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).

The decompilation's crop table, in `src/main/game/farm_tables.c`, gives each crop's season, grown stage, regrow stage, and days for each stage. E029 confirmed these:

| Crop | Seed ID | Stages tested | Result |
| --- | --- | --- | --- |
| Turnip | 0x22 | 0 and 1 | Each moves on after 2 watered days; stage 2 is grown |
| Potato | 0x23 | 0 | Moves on after 3 watered days |
| Cucumber | 0x24 | 3 | Grown; picking it leaves stage 1 |
| Strawberry | 0x25 | 3 | Grown |
| Cabbage | 0x26 | 2 | Moves on after 5 watered days; stage 3 is grown |
| Tomato | 0x27 | 1 | A summer crop: withers in spring |

### Weather, options, and weddings

Image offset 0x6088 holds today's weather and tomorrow's, 2 bytes each: 0 sunny and 1 rain, then snow, storm, and blizzard in the decompilation. The night moves tomorrow's weather to today's and rolls a new one, and a morning with rain waters the field ([E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)). Status: verified for 0 and 1 ([E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).

The settings of the Configuration page, in the bookshelf's menu, follow at image offset 0x608C, save offset 0x63CE, 2 bytes each. The page shows each loaded value, and the night keeps them ([E032](evidence-log.md#e032-load-a-save-with-the-options-a-wife-and-a-child-edited-and-test-the-day-counters)):

| Setting | Image offset | Save offset | Values | Status |
| --- | --- | --- | --- | --- |
| Move main character | 0x608C | 0x63CE | 0 to 2 for Type 1 to Type 3 | Verified for 0 and 2 |
| Vibration function | 0x608E | 0x63D0 | 1 on, 0 off | Verified |
| Sound | 0x6090 | 0x63D2 | 1 stereo, 0 mono | Verified |
| Show clock, which the decompilation calls the status latch | 0x6092 | 0x63D4 | 1 yes, 0 no | Verified |

Two unused 2-byte values follow, which the game keeps and doesn't read ([E047](evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm)). Five 12-byte weddings follow from 0x6098, save offset 0x63DA, one for each rival couple, in the order Karen and Rick, Ann and Cliff, Elli and the doctor, Mary and Gray, and Popuri and Kai: a date, then the groom's and the bride's villager indexes, -1 when unset. Every save seen leaves them unset, with year -1. The night holds a wedding once the new date reaches its year, season, and day, on the day itself or later; in the decompilation, Popuri and Kai's only on the day itself. It sets the couple's married flag, from 0x21, and their wedding-today flag, from 0x26, and flag bit 3 of the groom's and the bride's [villager records](#villager-record) ([E047](evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm)). It also stamps the wedding's date with the new day's, weekday included: a wedding set 3 days back, with weekday 0x77, was held on the next night and read "6 Fri", day 5 and weekday 5. Nothing reads the weekday ([E068](evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)). Status: verified.

### Day counters

Image offset 0x6200, save offset 0x6545, holds 128 day counters, then a second bank of 8 at 0x6280, save offset 0x65C6, 1 byte each. Each night adds 1 to every counter that isn't 0xFF, up to 120, and 0xFF stops a counter. Events start, read, and reset them, in the decompilation, and the second bank skips a night with a dated event, a waiting wedding offer, or a storm or blizzard: in a storm, the second bank kept its values while the first counted ([E047](evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm)). A new game starts nine of the first bank, in the decompilation, and those nine run in every save seen ([E032](evidence-log.md#e032-load-a-save-with-the-options-a-wife-and-a-child-edited-and-test-the-day-counters)). Status: verified for the count and the cap, on sunny nights; what each counter times is hypothesized. 128 day values follow at 0x6288, save offset 0x65CE, 1 byte each, which event scripts and triggers keep by index. Value 2 counts the traveling salesman's flower vase offers: as the farmer leaves the house at level 2 on a sunny day with 5,000 G, and first-bank counter 25 at 30 or more, event 287 offers the vase while value 2 is below 4. Its script adds 1 when you don't buy, and sets 4 when you do. With 3 the offer came, and with 4 it didn't ([E068](evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)). On the disc, other scripts read and write values 0, 1, 4, and 5 the same way, and in the decompilation, value 3 is the year of an invitation, plus 1. The values are 0 in every save seen, and markers came through a load and a night ([E047](evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm)). Status: verified.

### Family and ending

The family region, from image offset 0x632C, holds the wife's and the child's state: the name the wife calls the player, pregnancy and growth counters, which girl you married, and the child's name. The first farm status page shows the wife's name and portrait from the wife index, at image offset 0x6336, save offset 0x667D: -1 for none, or 0 to 4 for Karen, Ann, Elli, Mary, and Popuri. It shows the child's entry when the 4-byte value at 0x6340, save offset 0x6688, is 1, and the child's name from 0x6344, save offset 0x668C, coded as animal names. Status: verified for these ([E032](evidence-log.md#e032-load-a-save-with-the-options-a-wife-and-a-child-edited-and-test-the-day-counters)).

Each night while the player is married, which event flag 0x41 marks, the game updates the family ([E048](evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday)):

| Field | Image offset | Save offset | Size | Status |
| --- | --- | --- | --- | --- |
| Name the wife calls the player, which her lines insert: 0 his name, 1 "Honey", and 2 "Darling". Her line reads the stored value. Asked what she should call you, the answers "Dear", "Honey", and "Darling" set 0, 1, and 2 | 0x632C | 0x6673 | 2 | Verified ([E048](evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday), [E069](evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)) |
| Child's growth days: +1 a night while the couple has a child, and level 1 at 60 | 0x632E | 0x6675 | 2 | Verified |
| Pregnancy days: +1 a night while event flag 0x4E is set | 0x6330 | 0x6677 | 2 | Verified |
| Wife's requests: +1 a night while her affection is at most 15,000, which sets event flags 0x4D and 0xAF. At 1, the farmer wakes up without her, and on the morning of the next festival but Spring 8's she comes home, with affection 16,000 and requests 0 | 0x6332 | 0x6679 | 2 | Verified |
| Pregnancy ticks: +1 a night up to 30 while there's no child. The pregnancy can start only at 30 | 0x6334 | 0x667B | 2 | Verified |
| Wife's villager index, whose affection the night reads | 0x6338 | 0x6680 | 2 | Verified |
| Days the wife wasn't talked to: +1 a night, reset by event flag 0x4B | 0x633A | 0x6682 | 2 | Verified |
| Child's level, 0 to 2 | 0x633C | 0x6684 | 2 | Verified for 0 and 1 |
| Date the bride was chosen: the player's wedding copies the day's date into it, weekday included, and on its season and day the morning sets event flag 0x99 | 0x6356 | 0x669E | 8 | Verified ([E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)) |

The game keeps the family's two padding values, at 0x633E and 0x635E: 0x1212 and 0x3232 came through a load and a night, and were saved ([E069](evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)).

The ending region, from image offset 0x6360, save offset 0x66A8, holds the ending's route, nine offers, and the stages of the library's ten bookshelves. Every save seen leaves it 0. Until the ending, the route's 2 bytes are the offers' day stamp: when you turn on the TV on a Saturday in the house at level 1 or above, the game writes today's stamp, year × 120 + season × 30 + day, and advances the offers once. An accepted or paid offer is released, as 0 or 0xFF, and the next free one, from 0x6362, save offset 0x66AA, is offered ([E048](evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday)). On the morning of Spring 1 in year 3, event 347, the ending, writes the route over the stamp: the married bride's slot, 0 to 4, or a number from 10 to 16 for the first shortfall it finds, or 5 plus the favorite bride's slot. Its script then branches on the route. Married to Ann, the route read 1, and the mayor took the farmer to a gathering in the square. Single with few shipments, it read 13, and the mayor asked him to leave the village ([E069](evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)).

| Route | Ending | Status |
| --- | --- | --- |
| 0 to 4 | Married to Karen, Ann, Elli, Mary, or Popuri: a gathering in the square, and then a scene with the wife | Verified for 1, Ann |
| 5 to 9 | None of the shortfalls below: 5 plus the slot, in the same order, of the girl with the most affection. A gathering in the square | Verified for 7, Elli |
| 10 | 10 animals or more died | Verified |
| 12 | No villager but the girls has friendship of 50 | Verified |
| 13 | 10 shipped items or fewer | Verified |
| 14 | Less than 6% of the field planted. The field's tilled tiles count too | Verified |
| 15 | No girl has affection of 500 | Verified |
| 16 | The dog's affection is under 6 | Verified |

An unmarried farmer gets the first of routes 10 to 16 whose condition holds, and in each, the mayor gives that reason and asks him to leave the village. Nothing in the decompilation writes 11. The thresholds are the decompilation's; the experiments tried a value on each side of each one, not the exact limits ([E078](evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release)).

The decompilation calls the ten stages from 0x636C, save offset 0x66B4, the ending's tracks, but they belong to the library's ten bookshelves, tracks 0 to 4 upstairs and 5 to 9 on the ground floor. X at a shelf shows the text of its stored stage, and moves the stage on by the shelf's rule, which the spec gives. Shelf 9 also counts, in the two bytes at 0x6376, its reads while flag 0x13D or 0x143 is set, and while Mary's affection is at least 55,000. Shelves 0 to 3 open more books by event flags 0x63 to 0x66 and by 10 fish in the pond. Shelf 5 at stage 3 showed "Village Festivals - 3 -" and moved to 4 ([E069](evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)). Status: verified.

### Requests and the sky

The requests, at image offset 0x590C, save offset 0x5C3F, are a 4-byte state and five slots of 12 bytes: an event request's ID, -1 for a free slot, then five arguments. Every save seen holds five free slots and state 0. The game runs the first slot until its event's script ends, then frees it and moves the others up. A request's ID is 0, the event script request; its arguments are the event, the place, 1 to leave the event's done flag clear, and two values that the start clears. The state is the first request's step: 0 start, 1 run, 2 finish, and 3 load wait. A loaded request for event 287 in the house ran the salesman's offer, which only the farm's trigger otherwise starts, and set the done flag unless the third argument was 1. With state 3 the game ran the script without the start, and with 1 or 2 and a request queued, the load didn't finish in 5,000 frames; with the queue free, the game loaded and kept the state ([E068](evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)). The sky's tint, at image offset 0x6308, save offset 0x664F, is three 4-byte color values, three steps, the steps taken and to take, and an index into the weather's colors. The saves seen hold one of two colors. The game loads the requests and runs the first: a request with ID 0 whose second argument isn't the current place is dropped, and the next slot moves up. It rebuilds the sky's tint on load, from the first color of the weather's table ([E047](evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm)). Status: verified ([E047](evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm), [E068](evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)).

### State head and unread tables

The head of the game's state, at image offset 0x225C, save offset 0x2521, is six 4-byte values, and the game loads them all ([E033](evidence-log.md#e033-load-a-save-with-its-unread-tables-junked), [E049](evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited)):

| Image offset | Save offset | Size | Field | Status |
| --- | --- | --- | --- | --- |
| 0x225C | 0x2521 | 8 | The save ID: two words that the decompilation doesn't name. The game writes it here and to the [slot record](#slot-record). The animal exchange refuses a diary whose ID here matches the game's, as a diary of the same farm, and doesn't read the slot record's copy | Verified |
| 0x2264 | 0x2529 | 4 | The frame count, which counts on from the saved value | Verified |
| 0x2268 | 0x252D | 4 | The global flags, 0x00800000 in every save seen. The game clears bit 23, a scene change, when the farm starts, and kept bits 0 to 3, which the decompilation doesn't name, through a night | Verified |
| 0x226C | 0x2531 | 4 | The debug flags, 0x08000000 in every save seen. Bit 24 makes the clock run about 8 times as fast | Verified |
| 0x2270 | 0x2535 | 4 | The last caller: an address of the game's code, which the next traced sprite draw replaces | Verified |

An edited save ID showed in RAM and in the next save, in the image and the slot record. With it in play, the exchange refused a diary whose image held the same ID, although its slot record held another, and accepted one whose image held another ID, although its slot record matched. An edited frame count of 1,000,000 read 1,000,073 soon after the load. With debug bit 24 added, the clock ran 129 minutes in 600 frames on the farm, against 17 without it, as the decompilation's divisor of 8 predicts.

The game saves the RAM addresses of six tables at image offset 0x2274, save offset 0x2539, and the table of the estate's record runs at 0x594C, save offset 0x5C80, but their saved values don't matter. It doesn't load the first four addresses or the runs table: a save with them junked loaded and played normally, and the next save held the usual values ([E033](evidence-log.md#e033-load-a-save-with-its-unread-tables-junked)). It loads the last two, the request being run and the picture codes' table, but sets them again before it uses them: edited values read 0x800742B0 and 0x80054BC8 by the time the house showed ([E049](evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited)). The table's last 2 bytes, at image offset 0x59BE, are saved from RAM the same way: junk saved there read 0 in RAM, and the next save held 0 ([E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)). Status: verified.

The two runs of estate records at image offsets 0x213C, save offset 0x23FE, and 0x222C, save offset 0x24F0, are loaded into the records that the runs table's entries 16 and 18 point to. The first holds the eggs laid in the coop, one record for each chicken's slot: each night, a chicken fed the day before lays an egg in the record of its index, at the place and position where it stands. The second, which the decompilation calls the stamps, holds the shipping basket that the farmer sets down, then the ball that he throws for the dog. Each record is 0x18 bytes; offsets count from its start:

| Offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x00 | 2 | The place the item lies in, such as 4 for the coop. The game draws it only in that place's area | Verified |
| 0x02 | 2 | The item: 0x64 for the basket, 0x65 for the ball, and for a chicken's egg 0x122, a normal egg, below 100 affection, 0x123, a good egg, below 200, and from 200 0x124, an excellent egg, or 0xE8, a golden egg, if the chicken is a prize winner | Verified |
| 0x04 | 2 | Flags. Bit 0 shows the item, and picking it up clears the bit. Bits 1 to 4 let it show in Spring, Summer, Fall, and Winter. Bit 7 lets the farmer pick it up. Bit 8 makes the basket bounce after the farmer drops an item in, in the decompilation, and the game clears it soon after the load. No code tests bit 10, set in every record seen, and an egg without it acted as one with it | Verified |
| 0x06 | 2 | Unused: no code reads or writes it, and the game keeps it | Verified |
| 0x08 | 16 | The position: X, height, Z, and a pad | Verified |

Every save seen before E051 held the same records: no eggs, and the basket and the ball with bit 0 clear. With an egg, the basket, and the ball placed in the coop, all three showed there, and the egg went into the farmer's hands. An egg without the current season's bit, and the basket and the ball without bit 0, didn't show, and X didn't pick up an egg without bit 7. A chicken marked as fed yesterday laid an egg in its record overnight, of the kind its affection and prize give. The load and the save kept every record as it was, junk in byte 6 included ([E051](evidence-log.md#e051-load-saves-with-eggs-the-basket-and-the-ball-placed-in-the-coop)).

## Record layouts

### Animal record

Every animal record, harvest sprite, and farm action starts with the same 0xAC-byte head, the decompilation's actor record. Offsets count from the start of the record.

| Offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x00 | 2 | Kind; 0 for an empty record. See [Animal kinds](#animal-kinds). | Verified for chickens, cows, sheep, and the horse |
| 0x02 | 2 | A farm action's target: a stray dog's chicken or cow record | Verified ([E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited)) |
| 0x04 | 18 | Name: nine 2-byte character codes. See [Names](#names). | Verified for chickens, cows, sheep, and the horse |
| 0x16 | 2 | Hearts value: the farm status screens show one heart for each 25. | Verified: a chicken at 300 showed 12 hearts ([E035](evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes)). The decompilation keeps it from 0 to 255; that range is hypothesized |
| 0x18 | 2 | Wait timer: the game counts it down to 0 while the record walks. | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x1A | 2 | Birthday's year: the animal's age in years, which the lists show as "Age". It grows by 1 on the night that the new date reaches the birthday's season and day. | Verified for cows and sheep ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) |
| 0x1C | 2 | Birthday's season: the lists draw its icon, and the year grows only when it matches too | Verified ([E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited)) |
| 0x1E | 2 | Birthday's day, counted from 0 | Verified for chickens, cows, and sheep ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) |
| 0x20 | 2 | Birthday's weekday: loaded and saved unchanged | Verified ([E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited)) |
| 0x22 | 2 | Facing, 0 to 3 | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x24 | 2 | Action: the pose the record is shown in | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x26 | 2 | Task number: the index of the record's task handler in a table. The game reads it at once: a value past the table stopped the game. | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x28 | 2 | Task step | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x2A | 2 | Task time | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x2C | 2 | Interrupt time, which counts up each frame while the record runs | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x2E | 2 | For a walking animal, the frames since it chose its last step: the game counts it up and sets it back to 0 at the step's limit | Verified ([E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited), [E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited)) |
| 0x30 | 2 | Area: 1 the farm, 4 the coop, 5 the barn, 0x28 the harvest sprites' home | Verified ([E038](evidence-log.md#e038-load-a-save-with-junk-in-the-harvest-sprites-kind-and-birthday), [E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x32 | 2 | Unused: loaded and saved unchanged | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x34 | 4 | Flags. See [Animal flags](#animal-flags). | Verified for the bits that the table marks verified |
| 0x38 | 0x40 | Position, speed, destination, and target: each an X, a height, a Z, and a fourth value that the game loads and saves unchanged, 4 bytes each | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0x78 | 0x30 | Sprite state, which holds RAM addresses | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |
| 0xA8 | 4 | Cue: an id, -1 when idle, and a phase | Verified ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)) |

The kind's own fields follow the head, 2 bytes each:

| Offset | Chicken | Cow or sheep | Dog or horse |
| --- | --- | --- | --- |
| 0xAC | Grazing time: each hour on the farm outside Winter and out of the rain adds 1, and 5 marks the chicken fed today. The night sets it to 0 (verified, [E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited), [E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited)) | Graze count: each sunny hour on the farm outside Winter adds 1, and from 5 the night adds 1 affection, then sets it to 0 (verified, [E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited)). In the decompilation, 5 also marks the animal fed when a grown crop is near, which wasn't tested | Training: the dog's intelligence or the horse's stamina, 0 to 255 (verified, [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) |
| 0xAE | Days sick: 0 when healthy, and the night adds 1 to any other value (verified, [E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited)) | Days sick: 0 when healthy, and it grows by 1 each night (verified, [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) | 0x32 bytes of padding, which the game keeps as they are, then 0x10 bytes of sprite places: the game writes the dog's when it loads its sprite, and keeps the horse's (verified, [E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited)) |
| 0xB0 | Age in days: a chick below 10 and a chicken from 10. The decompilation names it a pregnancy. (verified, [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) | Growth days, which grow by 1 each night up to 31 (verified, [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) | |
| 0xB2 | Unused: loaded and saved unchanged (verified, [E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited)) | Pregnancy: 0 when not pregnant, then the days since the start. It grows by 1 each night, and at 21 goes back to 0 and sets flag bit 9 (verified, [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) | |
| 0xB4 | | Days since shearing, which grows by 1 each night while flag bit 4 is set, up to 7 in the decompilation; sheep only (verified, [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) | |
| 0xB6 | | The harvest sprite that tends it, or -1: a sprite on the animal job writes its number here only while the animal's action runs, which gives the milk to that sprite. The game set a saved 5 to -1 (verified, [E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited), [E053](evidence-log.md#e053-load-saves-with-a-birth-an-egg-and-harvest-sprites-at-work-and-run-a-stray-dogs-countdown-out)) | |

A chicken's age sets its kind: the game sets kind 0x10A below 10 days and 0x109 from 10, on load and each night, and lists the chick with a chick icon. In the decompilation, an age below 3 is an egg. A chick's hearts don't change at night. In the decompilation, a calf's or lamb's growth days set its kind in the same way when it's drawn on the farm: a calf below 14, a young cow below 28, and a lamb below 14. Status: verified for the chickens ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)); for the cows and sheep, see the next sentences. Outdoors, the game gave a cow at growth day 0 the calf's kind, 0x160, and a sheep at growth day 0 the lamb's, 0x164, or the calf's when its flags lacked bit 16 (status: verified for a calf and a lamb, [E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited), [E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)). The game does it in the barn too, and a cow at growth day 31 kept the cow's kind, 0x162 (status: verified, [E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)). The young cow's threshold, 28 days, wasn't tested (status: hypothesized).

The game loaded a cow, a sheep, and a horse whose records held only a kind, a name, and a hearts value, with every other byte 0 ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)).

#### Live state

Bytes 0x18 to 0x33 and 0x38 to 0xAB hold the record's live state, which the game copies from RAM. The game loads all of it as saved, and then treats each field in one of three ways ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)):

- **Used at once:** the task number. The game indexes a table of task handlers with it: 0x30 in a chicken's record and 0x31 in the dog's stopped the game as the house appeared after the load. Keep the saved value when you edit a record.
- **Rebuilt as the game runs:** the record's task code rewrites the facing, the action, the task step, the task time, the interrupt time, the speed, and the wait timer as the record moves, and the target when it walks: the horse's became a point 400 units from its position. An animal walks on from its loaded position, and the night moves it to a fixed spot: the chicken in the coop to X −760, Z −600, the dog to X −1800, Z 3100, a cow and a sheep in the barn to X 1980, and the horse to X 5000, Z 2700. A harvest sprite at home is back at its own spot and facing by the time the house shows. The game rebuilds the sprite block when it draws the record, and the cue when the record's task restarts.
- **Kept:** bytes 0x32, the destination, and each vector's fourth value. A record that doesn't walk keeps its wait timer and target, and one that isn't drawn keeps its sprite block and cue: a harvest sprite that stayed home all day saved a junk block and cue.

The save holds 0 in the 4 bytes at byte 0x8C of the chicken's, the cow's, the sheep's, and the horse's records, where RAM holds an address ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)).

### Animal flags

Byte 0x34 of every animal record holds 32 flags. The night's update reads and sets these ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)):

| Bit | Meaning | Status |
| --- | --- | --- |
| 0 | Fed today. Overnight, a fed cow or sheep gains 1 hearts value and sets bit 4; an unfed one loses 10, and an unfed chicken 20. The night clears the bit. | Verified for cows and sheep, and for an unfed chicken; a fed chicken's gain, 10 in the decompilation, wasn't tested |
| 1 | Talked to today. Overnight, a cow gains 3 and the horse 2; the decompilation gives a sheep 3 and the dog 2. The night clears the bit. | Verified for a cow and the horse |
| 2 | Overnight, the dog gains 2 hearts value; in the decompilation, one of the dog's action handlers sets the bit, and the dog shows a cue the first time. The night clears the bit, and a cow's or sheep's too | Verified for the dog ([E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)) |
| 3 | A cow or sheep gave its product today, which milking sets in the decompilation. The night clears the bit | Verified for the clearing ([E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)) |
| 4 | Fed yesterday. A sheep's days since shearing grow only while it's set. | Verified |
| 5 | Trained today. Overnight, the dog's or horse's training grows by 1 to 3, by its hearts, and it doesn't lose the night's 1 hearts value. The night clears the bit. | Verified for a step of 2 |
| 6 | Prize winner. A chicken of 200 hearts value or more lays a golden egg, 0xE8, instead of an excellent one | Verified for a chicken ([E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)) |
| 8 | Died. The morning holds a funeral at the graveyard that names the animal, and clears its record. The night set it for a chicken whose days sick reached 3 | Verified ([E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)) |
| 9 | A newborn waits to be named: set when a pregnancy ends | Verified |
| 13 | Walks to the farmer, in the decompilation. The night clears it for a cow or sheep | Verified for the clearing ([E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)) |
| 15 | Adult: set when the pony grows into a horse | Verified |
| 16 | A sheep: without it, the game updates a sheep's record as a cow's | Verified |
| 17 | Held by the farmer. A farm action with it survives the farm's start, and keeps every byte | Verified for farm actions ([E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)) |
| 19 | Died of old age, set with bit 8. The morning's death event doesn't find such an animal, as the decompilation's test of the bit against 1 predicts: no funeral, and the dead record stays | Verified ([E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)) |

The decompilation names other bits too, such as in an event (bit 10), a cue running (bit 11), contest entrant (bit 18), adult sprite (bit 23), and claimed (bit 25), which keeps a new animal out of an empty record; those stay hypothesized. Bits 11, 21, 23, and 27 appeared in records after the game ran, so the game also keeps bits that only matter while it runs.

### Overnight updates

Each night, the game updates the animal records as the decompilation's end-of-day code does. These changes were seen ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)):

- The flags change the hearts value and training, as [Animal flags](#animal-flags) lists.
- A cow's or sheep's days sick, growth days, pregnancy, and days since shearing grow, and a chicken's age.
- An animal's birthday year grows when the new day matches its birthday's season and day.
- The pony becomes a horse, kind 0x15F with flag bit 15, on a night on or after its birthday in a later year.
- The dog and the horse lose 5 hearts value when it rained and they're outside: the dog's record has area 1, the farm.
- A fed pond's fish each gain a day. A fish of 10 days or more becomes a medium fish, and of 20 days or more a large one. The night clears the pond's fed flag and counts the fish into image offset 0x1F30.

In the decompilation, the night also rolls sickness for animals with no hearts, death for animals sick for 3 days or more, and death by old age for chickens from age 3, sheep from 3, and cows from 8. These weren't tested. E071 saw a sickness death: Joan, 2 days sick on card copy 031, reached 3 overnight and died, with bit 8. Before a night test, check the animals' days sick, and set them to 0 unless the test needs them, so that a random death doesn't change the result ([E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)).

A saved kind doesn't survive the farm's start: the game remakes a cow's or sheep's kind from its growth days, so a saved cow with growth days 0 became a calf. To load a grown animal, set its growth days too ([E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)).

### Pond

The pond is 99 fish of 4 bytes from image offset 0x1568, then a 2-byte fed value at 0x16F4 and 2 bytes of padding. Each fish is an item ID, 0xA3 for a small fish, 0xA2 for a medium one, and 0xA1 for a large one, or 0 for none, and a 2-byte count of days. Bit 0 of the fed value is set when you feed the fish. Status: verified for the first three fish and the fed value ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)), and for the padding, which the game keeps: 0xA5 0x5A came through a load and a night ([E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited)). In the decompilation, a fish of 30 days goes back to 20 and may spawn small fish, fewer as the pond fills.

### Animal kinds

| Kind | Animal | Status |
| --- | --- | --- |
| 0x106 | Adult dog: a night into Fall of the first year makes it from 0x107 | Verified ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)) |
| 0x107 | Young dog | Verified ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse), [E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)) |
| 0x109 | Chicken | Verified ([E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken)) |
| 0x10A | Chick | Verified ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) |
| 0x15E | Pony | Verified ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) |
| 0x15F | Horse | Verified ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)) |
| 0x160 | Calf | Verified ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) |
| 0x161 | Young cow | Verified ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) |
| 0x162 | Cow | Verified ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)) |
| 0x163 | A cow, in the table that places the ranch's animals. The game never writes it in a record. In one, the status page counts it as a cow | Verified ([E085](evidence-log.md#e085-find-what-the-unnamed-story-flags-animal-kinds-and-item-ids-are-for)) |
| 0x164 | Lamb | Verified ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)) |
| 0x165 | Sheep | Verified ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)) |
| 0x166 | A sheep, as 0x163 is a cow | Verified ([E085](evidence-log.md#e085-find-what-the-unnamed-story-flags-animal-kinds-and-item-ids-are-for)) |

The farm status screen counts the calf, the young cow, and the cow as cows, and the lamb and the sheep as sheep ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)). It counts 0x163 and 0x166 with them. The two cows and two sheep that graze at the Yodel Ranch on a sunny day are farm actions with the ordinary kinds, 0x162 and 0x165, which the game gives them in place of 0x163 and 0x166 ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values), [E085](evidence-log.md#e085-find-what-the-unnamed-story-flags-animal-kinds-and-item-ids-are-for)).

### Names

A name is nine 2-byte character codes. Capital letters count from 0 for A, and small letters from 0x20 for a, so "Joan" is `09 00 2E 00 20 00 2D 00`. The code 0xFFFF ends the name and fills the rest. Status: verified for letters ([E017](evidence-log.md#e017-buy-a-chicken), [E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken)).

The name screen's letter grid gives the codes 0x00 to 0x1D, 0x20 to 0x3D, and 0x40 to 0x51, and its symbol grid 28 more, in the decompilation. The farm status page draws them as follows ([E035](evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes)):

| Codes | Characters |
| --- | --- |
| 0x40 to 0x49 | The digits 0 to 9 |
| 0x50, 0x51 | 't and 's, one character each |
| 0x62, 0x63, 0x64 | ?, !, and an ellipsis |
| 0x66, 0x67 | : and ; |
| 0x68, 0x69, 0x6A, 0x6B | +, −, (, and ) |
| 0x6C | A comma |
| 0x6D, 0x6E, 0x6F, 0x70 | ○, ×, △, and □ |
| 0x71 | / |
| 0x74, 0x76, 0x77 | ~, &, and ☆ |
| 0x80, 0x81 | A filled heart and an outlined heart |
| 0x82, 0x83, 0x84, 0x85, 0x86 | A three-pronged mark, a paw print, a horseshoe, a dark mark, and a fish |
| 0x8B | A small face |
| 0x8D, 0x8E | An apostrophe and a closing double quote |
| 0xFFD | A space, which the name screen's space key writes |
| 0x1A to 0x1D, 0x3A to 0x3D, 0x4A to 0x4F | Nothing: the page draws no mark |

Status: verified for these codes; the others are unknown.

### Villager record

| Offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x00 | 4 | Birthday: a season and a day counted from 0, 2 bytes each. Every save seen holds the birthdays that the decompilation's new game sets, such as Fall 15 for Karen, stored as 2 and 14 ([E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)). On a girl's birthday the day is sunny, whatever the forecast ([E046](evidence-log.md#e046-sleep-one-night-with-the-villagers-records-edited)). On a villager's birthday, a gift moves the villager's friendship five times as far: Barley's went up 15 instead of 3 ([E055](evidence-log.md#e055-give-barley-a-gift-on-and-off-his-birthday-and-load-villager-flag-bits-not-yet-tested)) | Verified for Popuri and Barley; every villager's talk script but those of records 0, 27, 30, and 33 checks it the same way |
| 0x04 | 2 | Friendship, 0 to 255 in the decompilation. In the first save, 50 for most villagers and 0 for the girls | Verified for the 10 villagers in [Villagers](#villagers) ([E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)) |
| 0x06 | 2 | Affection. The game loads and saves every villager's; markers in the other 32 records were kept through a night, and in the decompilation only the girls' changes | Verified ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves), [E046](evidence-log.md#e046-sleep-one-night-with-the-villagers-records-edited)) |
| 0x08 | 2 | Flags. The night adds 200 affection to a girl with bit 10 and 1 friendship to anyone else with it, may take 1 friendship from a villager with neither bit 9, talked to today, nor bit 10, and clears both bits. Bit 8 is set while the villager is in the farmer's area, bits 11 and 12 during a talk, and bit 10 when the villager takes a gift. The load clears bits 0, 1, 2, 4 to 7, and 13 to 15, and keeps bit 3 | Verified ([E046](evidence-log.md#e046-sleep-one-night-with-the-villagers-records-edited), [E055](evidence-log.md#e055-give-barley-a-gift-on-and-off-his-birthday-and-load-villager-flag-bits-not-yet-tested)) |
| 0x0A | 2 | Place flags. The load clears bits 12 and 13, and keeps bits 0 to 11, 14, and 15 | Verified ([E046](evidence-log.md#e046-sleep-one-night-with-the-villagers-records-edited), [E055](evidence-log.md#e055-give-barley-a-gift-on-and-off-his-birthday-and-load-villager-flag-bits-not-yet-tested)) |
| 0x0C | 2 | The step of the day's schedule. The game doesn't load it: an edited 2 read 0 | Verified ([E046](evidence-log.md#e046-sleep-one-night-with-the-villagers-records-edited)) |

### Stored item

The game keeps each item as a 6-byte record, in the toolbox, the refrigerator, the cabinet, the player's hands, and the rucksack ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store)):

| Byte | Size | Field | Status |
| --- | --- | --- | --- |
| 0x00 | 2 | Item ID, 0 for an empty slot | Verified |
| 0x02 | 2 | Modifier: a cooked dish's value, from its cooking record, and a farm tool's charge levels. Charging stops at 20 times the modifier, and each level tills one more tile with the hoe. Keep a tool's modifier at its upgrade level: every other value left the farmer stuck in the swing. For a gift, item 0xA4, the item inside, which a harvest sprite reacts to, plus 2 affection | Verified for a dish and the hoe ([E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)) and a gift ([E056](evidence-log.md#e056-cook-from-records-that-name-each-utensil-bit-cook-a-dish-anew-against-its-record-and-give-wrapped-gifts)) |
| 0x04 | 2 | Count: how many of a seed or crop the slot holds, up to 99, which the screen shows as "× 7", and the water in the watering can, which each use takes 1 from | Verified for a crop in the refrigerator ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store)) and the watering can ([E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)) |

The toolbox, the refrigerator, and the cabinet each hold 64 records. Their screens show 8 pages of 8 slots, in two rows of four, so slot `n` is on page `n div 8 + 1`. Next to each store, the screen shows the rucksack's slots: the tool slots next to the toolbox, and the item slots next to the refrigerator and the cabinet. The rucksack holds `2 << level` tools and items, from its level at image offset 0x307E. R1 swaps the held tool with the rucksack's tool slots, and R2 the held item with its item slots. Status: verified for the slots tested and rucksack level 0 ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store)).

The house has a refrigerator and a cabinet from level 1, the first extension. The game loaded that house when both the house level at image offset 0x2366 and event flag 0x3B were set to 1; it reads the level, because it loaded the house without the flag too ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store), [E031](evidence-log.md#e031-load-a-larger-house-without-its-flag-and-fill-a-coop-feed-bin)).

#### Item IDs

The spec's `item` enum names the 346 item IDs that the decompilation's `src/include/items.h` gives, from 0 to 0x17B, and `stored_item.item` reads a record's ID with it. These IDs showed their names on the store screens ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store)):

| ID | Item | ID | Item |
| --- | --- | --- | --- |
| 0x1A | Milker | 0x46 | Tomato |
| 0x1B | Clippers | 0x57 | Apple |
| 0x1C | Brush | 0x67 | Power Berry |
| 0x1D | Bell | 0x86 | Egg |
| 0x21 | Blue Feather | 0x8D | Milk L |
| 0x37 | Ocarina | 0xE1 | Cake |
| 0x38 | Fishing rod | | |

Status: verified for every ID from 1 to 0x13F, which the game explained with a text that fits the enum's name, except 0x109 and 0x10A, whose texts are empty ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)). From 0x140, an ID has no icon and most have no text. The same ID space names what lies on a field tile and the kinds of animals, and the values used there are verified in their own tables. The rest are for things that you can't put in a store:

| ID | What it is | Status |
| --- | --- | --- |
| 0x140, 0x141 | The Cheese Maker and the Yarn Maker, as orders at the smithy | Verified ([E078](evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release)) |
| 0x142 to 0x146 | Unused. The game's text calls 0x146 a cat | Hypothesized |
| 0x147 to 0x152 | A second set of the wild animals, with the same pictures: a rabbit, a squirrel, a fox, a monkey, a butterfly, a beetle, a stag beetle, a cicada, a dragonfly, a cricket, a grasshopper, and a ladybug | Hypothesized |
| 0x153, 0x155 | Unused: the code lists them among the insects, but nothing creates them | Hypothesized |
| 0x154 | A sparrow, which visits the farm in the early morning | Verified ([E085](evidence-log.md#e085-find-what-the-unnamed-story-flags-animal-kinds-and-item-ids-are-for)) |
| 0x156, 0x157 | A frog and a mole, which can turn up as you work a tile | Verified ([E085](evidence-log.md#e085-find-what-the-unnamed-story-flags-animal-kinds-and-item-ids-are-for)) |
| 0x158, 0x159 | A snake and a crab, by their pictures | Hypothesized |
| 0x15A, 0x15C | Unused | Hypothesized |
| 0x15B | The stray dog | Verified ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)) |
| 0x15D | A grown dog, by its picture | Hypothesized |
| 0x176 | A harvest sprite | Hypothesized |
| 0x177 | The supermarket's gift wrapping: it turns the item you carry into a gift, 0xA4, for 100 G | Verified ([E085](evidence-log.md#e085-find-what-the-unnamed-story-flags-animal-kinds-and-item-ids-are-for)) |
| 0x178, 0x179 | The magic red flower's plants, blue and red | Hypothesized |
| 0x17A, 0x17B | The puppies of Barley's dog, and the dog herself | Verified ([E085](evidence-log.md#e085-find-what-the-unnamed-story-flags-animal-kinds-and-item-ids-are-for)) |

Each farm tool has the item ID `1 + 5 × kind + tier`, so IDs 1 to 25 are the farm tools ([E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades)). Status: verified for the toolbox.

| Kind | Tool | Tier | Upgrade |
| --- | --- | --- | --- |
| 0 | Sickle | 0 | Basic |
| 1 | Hoe | 1 | Copper |
| 2 | Ax | 2 | Silver |
| 3 | Hammer | 3 | Gold |
| 4 | Watering can | 4 | Mystrile |

For example, ID 13 is `1 + 5 × 2 + 2`, the silver ax.

### Cooking record

The estate keeps 80 cooking records of 22 bytes, the recipes you've cooked, from image offset 0x2978. In the house at level 1, press X at the stove, facing Up from X −2550, Z 996, choose "Cook dish" and then "Follow a recipe". The list shows the records' dishes in four pages of 20, two columns of 10 each, so record 20 is first on page 2; Right past the second column turns the page. Triangle shows a record's utensils and ingredients, and X cooks it ([E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)):

| Byte | Size | Field | Status |
| --- | --- | --- | --- |
| 0x00 | 2 | The dish's item ID, 0 for a free record. The first status page counts the others as recipes ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)). | Verified |
| 0x02 | 2 | The dish's value: cooking the record puts the dish in the farmer's hands with this as its modifier. Cooking the dish anew compares the new value with it: higher or lower offers to rewrite the record, and equal keeps it | Verified |
| 0x04 | 2 | The utensils it needs, one bit each in the estate's utensil order; the page draws bit n's utensil in cell n + 1. Without an owned utensil it names, the dish can't be cooked. Bits 7 to 11, the decompilation's sugar, salt, vinegar, soy sauce, and miso, each draw and need the seasoning set, in cell 8. | Verified |
| 0x06 | 16 | Eight ingredients' item IDs, 0 for none. Cooking needs each in the rucksack or the refrigerator, and uses it up. | Verified |

Cooking a record whose dish was salad, value 77, put a salad with modifier 77 and count 1 in the farmer's hands, and took the turnip from the refrigerator. The next save kept the salad's modifier and the records. A record that needed the frying pan, which the farm didn't have, and a potato showed "Not enough ingredients…" with the pan, the turnip, and the potato marked ([E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)).

To cook a dish anew from a record, choose the record, then "Try a slight variation", press Start to go to the ingredients, Start again, and "Try cooking with this". A salad of the knife and a cucumber has value 20. Against a record of 5, the game said "Looks better than the one before, but…" and offered "Rewrite the recipe", which stored 20; against 999, "Looks worse than the one before, but…" with the same choice; and against 20, "It's done!", with the record kept ([E056](evidence-log.md#e056-cook-from-records-that-name-each-utensil-bit-cook-a-dish-anew-against-its-record-and-give-wrapped-gifts)).

## Japanese release

The Japanese release, SLPS-02489, saves the same fields in the same order, but its names are shorter, so most fields are at other offsets ([E075](evidence-log.md#e075-compare-the-japanese-releases-save-with-the-north-american-one)). Its two revisions, listed in [Versions](README.md#versions), share one layout, and the original edition loads a save that Rev 1 made. [`hmbtn_save_jp.ksy`](hmbtn_save_jp.ksy) describes its save and slot record, and [`hmbtn_save_jp_image.ksy`](hmbtn_save_jp_image.ksy) its save image. The North American specs don't read a Japanese save correctly.

These parts differ:

- **Names.** Each name is 7 values of 2 bytes, up to 6 characters and the 0xFFFF end mark, instead of 9. The image holds 51 names: one in each of the 13 chicken records, the 20 cow and sheep records, the dog, the horse, the 6 farm actions, and the 7 harvest sprites, and the farm's, the player's, and the child's. Each one moves everything after it up by 4 bytes, 0xCC bytes in all. A chicken's record takes 0xB0 bytes, a cow's or sheep's 0xB4, the dog's and the horse's 0xEC, a farm action 0xAC, and a harvest sprite's 0xF4.
- **Name codes.** The codes follow the kana table of the name entry screen; see [Japanese name codes](#japanese-name-codes). The same codes are letters in the North American release.
- **Filename.** `BISLPS-02489-FARM0` for the first diary.
- **Title.** "牧場物語　日記", the diary's number, the year, the season, and the day. The North American title leaves out the day.
- **Slot record.** It takes 0x34 bytes instead of 0x3C.
- **Birthdays on the status pages.** The lists show the birthday's day value plus 1 for every animal. The North American lists add the 1 only for sheep, so a chicken or cow with day 5 shows 6 in Japan and 5 in North America ([E077](evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release)).
- **Fish marks on the status pages.** Each mark has its own place, so bits 2 and 7 of the estate flags drew the first and the last of the six places. The North American page draws the marks that are set side by side ([E077](evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release)).
- **The shipping basket at night.** If the farmer owns the basket, estate flag bit 11, and it isn't set down anywhere, the night sets it down on the farm at X −5000, Z 2300. The North American night does so only if the basket is in the farmer's arms ([E077](evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release)).

| Save offset | Size | Field of the Japanese slot record |
| --- | --- | --- |
| 0x200 | 8 | The date |
| 0x208 | 14 | The farm's name |
| 0x216 | 14 | The player's name |
| 0x224 | 8 | The save ID |
| 0x22C | 4 | 0x14. The game refused 0x15 as damaged |
| 0x230 | 1 | The combined checksum |
| 0x231 | 0x4E | Zero in both saves made |
| 0x27F | 1 | The record's checksum |

The checksums work as [Checksum](#checksum) describes, except that the combined checksum is at 0x230. The game refused a save whose combined checksum was wrong.

The save image is split into chunks in the same way, and its regions are:

| Region | North American image offset | Japanese image offset | Japanese save offset | RAM address, Rev 1 | Japanese size |
| --- | --- | --- | --- | --- | --- |
| Animals | 0x0000 | 0x0000 | 0x0280 | 0x80075424 | 0x1E90 |
| Villager records | 0x1F34 | 0x1E90 | 0x214D | None | 0x206 |
| Padding | 0x213A | 0x2096 | 0x2357 | None | 0x2 |
| Run 16, the eggs | 0x213C | 0x2098 | 0x2359 | 0x80051C9C | 0xF0 |
| Run 18, the stamps | 0x222C | 0x2188 | 0x244B | 0x80051E7C | 0x30 |
| State head | 0x225C | 0x21B8 | 0x247B | 0x8006D978 | 0x18 |
| Table addresses | 0x2274 | 0x21D0 | 0x2494 | 0x8006D998 | 0x18 |
| Event flags | 0x228C | 0x21E8 | 0x24AC | 0x8006D9B0 | 0x94 |
| Clock and farm | 0x2320 | 0x227C | 0x2541 | 0x80071E00 | 0xD3C |
| Player | 0x3060 | 0x2FB8 | 0x3298 | 0x80072B3C | 0x3F8 |
| Field tiles | 0x345C | 0x33B0 | 0x3698 | 0x80072F34 | 0x2328 |
| Greenhouse tiles | 0x5784 | 0x56D8 | 0x5A07 | 0x8007525C | 0x188 |
| Requests | 0x590C | 0x5860 | 0x5B92 | 0x800753E4 | 0x40 |
| Runs table | 0x594C | 0x58A0 | 0x5BD2 | 0x8007B658 | 0x74 |
| Harvest sprites | 0x59C0 | 0x5914 | 0x5C47 | 0x8007B6CC | 0x6AC |
| Weather, options, and rival weddings | 0x6088 | 0x5FC0 | 0x6301 | 0x8007BD78 | 0x4C |
| Padding | 0x60D4 | 0x600C | 0x634D | None | 0x12C |
| Day counters | 0x6200 | 0x6138 | 0x647B | 0x8007BEF0 | 0x108 |
| The sky's tint | 0x6308 | 0x6240 | 0x6586 | 0x8007BFF8 | 0x24 |
| Family | 0x632C | 0x6264 | 0x65AA | 0x8007C01C | 0x30 |
| Ending | 0x6360 | 0x6294 | 0x65DA | 0x8007C04C | 0x18 |
| Not written | 0x6378 | 0x62AC | 0x65F2 | None | 0x19D8 |
| A random byte | 0x7C84 | 0x7C84 | 0x7FFE | None | 0x1 |

On the original edition, each RAM address is 0xDB0 lower, except for the runs: run 16 is at 0x80052204, and run 18 at 0x800523E4. The villagers' live records start at 0x800772B4 on Rev 1, 0x1D4 bytes each as in the North American release.

The bytes from image offset 0x62AC to 0x7C83 aren't used: the game loaded a save with junk in all of them, and the next save held zeros.

To find a field in a Japanese save, take its North American image offset and subtract 4 for each name that ends before it. For example, money is at 0x30BC in the North American image, after 43 of the names, so it's at 0x3010. Inside a record, a field after the name is 4 bytes closer to the record's start: a chicken's hearts are at byte 0x12 instead of 0x16.

Status: verified for the same fields as in the North American release. The edited saves of its experiments, converted to this layout, were loaded on Rev 1 and slept with. Every field was loaded, changed, and saved as on the North American release, but for random values and RAM addresses. The status pages, stores, kitchen, options, farm buildings, and horse race also showed and changed the same values ([E077](evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release)). The library's bookshelves, the blacksmith's order, Karen's question about what to call the player, and eight of the ending's 16 routes also acted the same ([E078](evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release)). So did the other brides' question, the ending's routes 0 and 2 to 9, the orders at the smithy, and the acts that set the event flags or show the tile and item values ([E083](evidence-log.md#e083-play-the-remaining-moments-on-the-japanese-release)).

The same three kinds of field stay hypothesized: the untested bits of the animals' and sprites' flags, the player's happiness value, and the sound sequence. [`hmbtn_save_jp_image.ksy`](hmbtn_save_jp_image.ksy) gives each field's status.

### Japanese name codes

The farm status pages draw the codes as follows ([E077](evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release)):

| Codes | Characters |
| --- | --- |
| 0 to 45 | The hiragana from あ to ん, in the usual order, with を at 44 |
| 46 to 70 | が to ど in the order of their rows, then ば to ぼ from 61 and ぱ to ぽ from 66 |
| 71 to 79 | ぁ, ぃ, ぅ, ぇ, ぉ, ゃ, ゅ, ょ, and っ |
| 80 to 125 | The katakana from ア to ン, in the same order |
| 126 to 150 | ガ to ド, バ to ボ, and パ to ポ, in the same order |
| 151 | ヴ |
| 152 to 160 | ァ, ィ, ゥ, ェ, ォ, ャ, ュ, ョ, and ッ |
| 161 to 186 | The capital letters A to Z |
| 187 to 196 | The digits 0 to 9 |
| 197 to 203 | 。, 、, ー, 「, 」, ?, and ! |
| 204 to 210 | …, ・, :, +, −, (, and ) |
| 211 to 215 | ○, ×, △, □, and / |
| 216 to 221 | ▼, ▲, a filled heart, an outlined heart, ~, and _ |
| 222 to 235 | More symbols, among them a paw print, a horseshoe, a fish, &, ★, ☆, arrows, and a crown |
| 236 to 241 | The digits 1 to 6 in boxes |
| 242 to 275, and probably on | Kanji, from 愛 and 悪: the game's text font goes on |
| 0xFFD | A space |

Status: verified for 0 to 275 and 0xFFD. A sprite's name with the code 0x7FFF hung the game.

### PocketStation file

The Japanese release can put one harvest sprite in a PocketStation, from the fifth row of the diary menu, コロボックルと遊ぶ, "play with the harvest sprites". It writes a second file, `BISLPSP02489-FARMP`, of 81,920 bytes in 10 blocks. The file is a PocketStation program that the disc holds whole, and the game fills in only the 0x80-byte record at file offset 0x580. Its values are 4 bytes each:

| Record offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x00 | 4 | Harvest practice, 0 to 15. The game writes 0 | Verified ([E087](evidence-log.md#e087-play-the-pocketstation-program-with-the-harvest-sprite)) |
| 0x04 | 4 | Energy, 0 to 15. The game writes 7 | Verified |
| 0x08 | 4 | Harvest skill | Verified |
| 0x0C | 4 | Water practice, 0 to 15. The game writes 0 | Verified |
| 0x10 | 4 | Water skill | Verified |
| 0x14 | 4 | Animal practice, 0 to 15. The game writes 0 | Verified |
| 0x18 | 4 | Animal skill | Verified |
| 0x1C | 4 | Unused: 0, which the program keeps | Verified |
| 0x20 | 4 | The sprite's number in the save's order, 0 to 6 | Verified for 0, 3, and 6 ([E081](evidence-log.md#e081-put-harvest-sprites-3-and-6-in-the-pocketstation-file)) |
| 0x24 | 0x20 | Farm name: up to 7 values, ending with 0xFFFF, 4 bytes each instead of 2 | Verified |
| 0x44 | 0x20 | Player's name, in the same form | Verified |
| 0x64 | 4 | Hearts value | Verified |
| 0x68 | 4 | State flags. The game writes 0 | Verified |
| 0x6C | 4 | Days without play, which never go back to 0 in the program. The game writes 0 | Verified |
| 0x70 | 4 | The number of the picture shown last. The game writes 0 | Verified |
| 0x74 | 8 | The save ID, from image offset 0x21B8 | Verified |
| 0x7C | 4 | The sum of the 31 values before it, which nothing checks. The game writes 0 | Verified |

On the PocketStation, the program shows the sprite and has three games: digging potatoes, watering, and milking. They raise the harvest, water, and animal skills:

- A win adds 1 to that game's practice, and a loss takes 1. A win that brings the practice to 15, or keeps it there, adds 10 to the skill, without a limit. The practice also sets how hard the game is.
- Each game costs 1 energy, except a won watering game whose practice stays below 15. A sprite without energy refuses to play. Each hour gives back 3 energy, or 2 after one day without play, 1 after two, and none after three.
- At midnight, the harvest and water practices fall by 2, and a day without play is counted. The animal practice falls only if the water practice was below 2. Watering doesn't count as play.
- In the hours from 7:00, 12:00, and 18:00, the first press of the button makes the sprite eat instead of opening the menu. The sprite sleeps from 21:00 or 22:00 until 6:00 or 7:00. A press at night makes it turn over, or sometimes wakes it, and then the menu opens.

The program writes the record when you choose EXIT or dock the PocketStation. It never changes the hearts, the names, the sprite's number, or the save ID.

These are the state flags at byte 0x68:

| Bit | Meaning |
| --- | --- |
| 20 | A press made the sleeping sprite turn over |
| 21, 22 | The sprite is getting up: 22 after a press in the hour from 6:00, and both by itself from 7:00 |
| 23 | The sprite is going to bed |
| 24 | A press woke the sprite at night |
| 25 | The sprite is asleep |
| 26 | This hour's energy was given |
| 27 | This midnight was counted |
| 28 | A potato or milking game was played today |
| 29, 30, 31 | The meals at 18:00, 12:00, and 7:00 were eaten |

Bits 0 to 19 are unused, and the program clears them.

While a sprite is away, bit 5 of its flags is set, at byte 0xB4 of its Japanese record. The game refuses to put in a sprite that has a job. To bring the sprite back, the game checks that the sprite's number, both names, and the save ID match, copies the three skills and the hearts into the save, without a limit on them, and deletes the file. You can also cancel, which clears bit 5 and leaves the sprite as it was before.

The file has no checksum that the game checks: an edited record came back as it was. The bytes after the program, from file offset 0xCA2C on the original edition and 0xCA30 on Rev 1, are leftover variables of the save program.

Status: verified on an ordinary card, with the game's check for a PocketStation bypassed ([E076](evidence-log.md#e076-put-a-harvest-sprite-in-the-japanese-releases-pocketstation-file)). What the program does was played in an emulator with the PocketStation's own BIOS, on both revisions, and a skill earned there came back into the game ([E087](evidence-log.md#e087-play-the-pocketstation-program-with-the-harvest-sprite)). It wasn't tried on a real PocketStation.

## Not documented yet

Every byte of the save image has a field in the spec, and 31,691 of its 31,877 bytes, 99.4 percent, are verified, and none is unknown. Each field still hypothesized gives in the spec the reason it wasn't settled, such as a state that takes too long to reach or a rule that only the disc's event scripts apply. These are still unknown:

- What the [event flags](#event-flags) 0x04, 0x2C, 0x4A, 0x65, 0x9B, and 0x9C mean. Nothing that normal play reaches was found to set them, so no experiment can show it.
- What some of the [item IDs](#item-ids) from 0x142 are for: no store, and no save seen, holds one.
- The European releases, SLES-02781 and its Rev 1, and the North American trade demo, SLUS-81115, which no experiment used. [Versions](README.md#versions) lists them.

## Changes

A new entry here is a correction that can break a tool built on an earlier copy of this page or its specs. The entries up to 2026-12-28 also list what was confirmed or added, under version numbers that the project no longer uses.

- **2026-12-28, still version 9:** describes the Japanese release's [PocketStation program](#pocketstation-file) and every value of its record: the practice in each game, the energy, the state flags, the days without play, the picture, and a sum ([E087](evidence-log.md#e087-play-the-pocketstation-program-with-the-harvest-sprite)).
- **2026-12-28, still version 9:** every event in [Events](events.md) has now played. A childbirth event's done flag without a named child stops the game on a family date, and the wife who left comes home on a festival morning, which sets her requests to 0 ([E086](evidence-log.md#e086-play-the-events-that-e084-only-read)).
- **2026-12-28, still version 9:** the story flags 0xD2 to 0xD4, 0xDC, 0xE5, and 0xF6 are spare. The kinds 0x163 and 0x166 are never written in a record. Lists the item IDs from 0x140, among them 0x177, the gift wrapping ([E085](evidence-log.md#e085-find-what-the-unnamed-story-flags-animal-kinds-and-item-ids-are-for)).
- **2026-12-28, still version 9:** describes every event and story flag in [Events](events.md), so the done flags 0xFB to 0x2BD have meanings. The rival courtships are verified, and the event bits record the power berries that events give ([E084](evidence-log.md#e084-play-every-event-and-read-what-it-shows)).
- **2026-12-28, still version 9:** confirms the remaining moments on the [Japanese release](#japanese-release), and adds the price and the time of the blacksmith's orders. Item 0x12A is fall seeds, which the North American text calls spring seeds ([E083](evidence-log.md#e083-play-the-remaining-moments-on-the-japanese-release)).
- **2026-12-28, still version 9:** verifies the [event flags](#event-flags) that were left, by the scenes that set them. Corrects 0x46, X at the kitchen counter, and 0x74, the visit of Barley's dog. Seven flags have nothing that sets them ([E082](evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags)).
- **2026-12-28, still version 9:** verifies the sprite's number in the Japanese release's [PocketStation file](#pocketstation-file) ([E081](evidence-log.md#e081-put-harvest-sprites-3-and-6-in-the-pocketstation-file)), and names the moments that weren't played on that release.
- **2026-12-28, still version 9:** verifies the values of the [field tiles](#field-and-greenhouse-tiles), the greenhouse tiles' positions, the dog's two [kinds](#animal-kinds), and the [item IDs](#item-ids) up to 0x13F ([E080](evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)).
- **2026-12-28, still version 9:** verifies most [event flags](#event-flags) by the acts that set them. Corrects three: 0x5E is a small fish thrown into the sea, not the pond, 0x70 and 0x71 are the opened refrigerator and toolbox, and 0x6F is the delivery of a power berry ([E079](evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them)).
- **Version 9, 2026-12-28:** corrects two fields on both releases. The order at 0x305E and its timer are the blacksmith's, not the carpenter's, and the count at 0x2365 is the animals that died, not discards. The spec renames `carpenter_order` to `blacksmith_order` and `discard_count` to `animals_died`. Estate flag bits 8, 9, and 20 are the makers that the blacksmith delivers, and event flag 0x37 is the closed smithy. Adds the rules of the ending's route, and confirms the bookshelves, the order, the wife's name for the player, and the ending on the [Japanese release](#japanese-release) ([E078](evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release)).
- **2026-12-28, still version 8:** verifies the fields of the [Japanese release](#japanese-release), and adds its [name codes](#japanese-name-codes) and three things that it does differently. Corrects the medals: a race writes them back as a signed 2-byte value on both releases ([E077](evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release)).
- **2026-12-27, still version 8:** adds the Japanese release's [PocketStation file](#pocketstation-file), and what sets bit 5 of a harvest sprite's flags ([E076](evidence-log.md#e076-put-a-harvest-sprite-in-the-japanese-releases-pocketstation-file)).
- **2026-12-27, still version 8:** adds the layout of the [Japanese release](#japanese-release), whose names are 4 bytes shorter and whose combined checksum is at 0x230 ([E075](evidence-log.md#e075-compare-the-japanese-releases-save-with-the-north-american-one)). Two specs describe it. The North American layout and its specs are unchanged.
- **Version 8, 2026-12-27:** corrects the player's six day counts: they are what the farmer can confess at the church, not scores that the ending ranks. The spec renames `day_counts` to `confession_counts`, and all six are verified, as is event flag 0x76, a confession made today ([E074](evidence-log.md#e074-litter-give-a-hated-gift-hit-a-chicken-and-confess-at-the-church)).
- **2026-12-12, still version 7:** confirms that a girl you didn't talk to can lose 200 affection overnight, and other villagers 1 friendship, on a roll ([E073](evidence-log.md#e073-sleep-eleven-nights-without-talking-to-the-girls)).
- **2026-12-12, still version 7:** adds two facts that only the game README gave before: the game writes the save from one RAM buffer that it reuses after saving ([E001](evidence-log.md#e001-match-ram-to-the-first-save), [E003](evidence-log.md#e003-spend-200g-without-saving)), and a girl's affection can fall by 200 overnight, which is hypothesized.
- **Version 7, 2026-12-12:** confirms the player's own wedding, the cow reins, the bride's selection date's year and weekday, the position's height and padding, and the runs table's padding ([E072](evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)). Confirms that the game keeps a farm action the farmer holds, and the animals' actor flag bits 2, 3, 6, 8, 13, 17, and 19 ([E071](evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)). Confirms the title frame, the icons, and the slot record's reserved bytes, which the game writes on each save and doesn't read ([E070](evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)). Confirms the wife's address mode, the toys' records, and the library's shelves, which the ending's stages track ([E069](evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)). Confirms the request state and the requests' arguments ([E068](evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)). Confirms the player's last hidden fields, among them the item slots, the automatic walk, and the mode, and what the load rebuilds ([E067](evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)). Confirms the event bits for the power fruit, the flower event, an offering at the goddess's spring, the spared cedar, and the swimming race's first win, and that the game never sets bit 2 ([E059](evidence-log.md#e059-buy-the-power-fruit-at-the-horse-races-medal-exchange), [E062](evidence-log.md#e062-walk-out-of-the-house-at-noon-with-90-grown-flowers), [E063](evidence-log.md#e063-make-offerings-at-the-goddesss-spring), [E064](evidence-log.md#e064-swing-the-ax-at-the-old-cedar), [E065](evidence-log.md#e065-take-delivery-of-the-ordered-power-berry), [E066](evidence-log.md#e066-win-the-summer-swimming-race)). Confirms the estate flags' fish marks, buildings, and last bits, and the notices' high bytes ([E060](evidence-log.md#e060-load-and-sleep-with-the-estate-flags-last-bits-and-the-notices-high-bytes-set), [E061](evidence-log.md#e061-load-saves-with-each-fish-mark-bit-of-the-estate-flags-set-alone)). Confirms the fish and grass shipped counts and the pond's fish count ([E058](evidence-log.md#e058-ship-fish-grass-and-a-basket-at-the-shipping-bin-and-put-a-fish-in-the-pond)), the build timer, the greenhouse's level, and the barn's feed bins ([E057](evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags)), and the cooking records' utensil bits ([E056](evidence-log.md#e056-cook-from-records-that-name-each-utensil-bit-cook-a-dish-anew-against-its-record-and-give-wrapped-gifts)). Confirms that the game reads the villagers' saved birthdays, and the villager flag bits that mark the farmer's area and a talk ([E055](evidence-log.md#e055-give-barley-a-gift-on-and-off-his-birthday-and-load-villager-flag-bits-not-yet-tested)). Confirms the harvest sprites' gift date and their talk and gift flags ([E054](evidence-log.md#e054-give-harvest-sprites-gifts-on-and-off-their-date-and-follow-a-sprite-on-the-animal-job)), the mode slots of a birth and a hatching, and the move speeds ([E053](evidence-log.md#e053-load-saves-with-a-birth-an-egg-and-harvest-sprites-at-work-and-run-a-stray-dogs-countdown-out)). Confirms grazing, an animal's walk timer, and the farm actions' slots ([E052](evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited)), the eggs, the basket, and the dog's ball in the estate's record runs ([E051](evidence-log.md#e051-load-saves-with-eggs-the-basket-and-the-ball-placed-in-the-coop)), and that an event's done flag records a heart event ([E050](evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures)). Every field still hypothesized gives in the spec the reason no experiment settled it. The save image spec counts 31,679 bytes verified, 198 hypothesized, and none unknown.
- **Version 6, 2026-12-10:** confirms the state head's fields, among them the save ID that the animal exchange reads, the table addresses that the game loads, and that the game keeps every event flag without a meaning ([E049](evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited)). Confirms the family's nightly counters, the wife's villager index, the bride's selection date, the ending's offers and their day stamp, and the family's event flags ([E048](evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday)). Confirms the rival weddings' dates and couples, the unused options, the second day counters' storm rule, the requests' IDs, and that the game rebuilds the sky's tint ([E047](evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm)). Confirms the villagers' affection, the schedule step, flag bits 9 and 10, and that a girl's birthday clears the weather ([E046](evidence-log.md#e046-sleep-one-night-with-the-villagers-records-edited)). Confirms the player's stamina, fatigue, idle frames, talk fields, bedtime and waking time, latches, state flags, birthday, and the third day count, and what the game rebuilds on load ([E045](evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)). Confirms the clock's counts, the entry words, the request box, the carpenter's order timer, the lumber deliveries, the rucksack timer, the message queues' kinds and timers, the estate's padding, and that the game rebuilds the status flags on load ([E044](evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)). Confirms the stored items' modifier and count, and the cooking records ([E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)). Confirms the harvest sprites' number, skills, carried item and its sprite, flags, target animal, idle count, and saved task ([E041](evidence-log.md#e041-load-a-save-with-the-harvest-sprites-other-fields-edited)). Confirms the birthday's season and weekday, the animals' area, the dog's kind and name, a chicken's days sick and byte 0xB2, and that the game doesn't load the extra chickens ([E040](evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited)). Confirms how the game treats the live state in the animal records' head: what it loads, rebuilds, and keeps ([E039](evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)). The save image spec counts 28,868 bytes verified, 2,985 hypothesized, and 24 unknown.
- **Version 5, 2026-12-09:** confirms how the game treats the harvest sprites' kind and birthday, so their records count by their own fields ([E038](evidence-log.md#e038-load-a-save-with-junk-in-the-harvest-sprites-kind-and-birthday)). The save image spec counts 18,913 bytes verified, 12,940 hypothesized, and 24 unknown.
- **Version 4, 2026-12-09:** confirms that the game ignores the padding and the last byte, what the growth flags' low 4 bits and bits 4 to 14 do, and the harvest sprites' names, job bits, and job days ([E037](evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)). The save image spec counts 18,717 bytes verified, 13,136 hypothesized, and 24 unknown.
- **Version 3, 2026-12-09:** describes every byte of the save, from experiments E023 to E036: the save image spec gives all 31,877 bytes of the image a field, 9,654 of them verified, 22,199 hypothesized, and 24 unknown. Confirms that the medals, today's shipped value, and the past seasons' ledgers are 4 bytes each ([E036](evidence-log.md#e036-read-the-medals-the-shipped-value-and-the-past-ledgers-past-3-bytes)). Confirms the sizes of the earnings, the expenses, and the hearts values, the exact affection thresholds, and the codes of digits and symbols in names ([E035](evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes)). Gives every event flag that the decompilation or a save names a row, and confirms that flags 0xFB to 0x2BD are the events' done flags ([E034](evidence-log.md#e034-clear-and-set-the-done-flags-of-events)). Confirms the four settings, the wife's and the child's entries on the status page, the day counters, and the frame count, and finds that the game doesn't load the table addresses at 0x2274 or the runs table ([E032](evidence-log.md#e032-load-a-save-with-the-options-a-wife-and-a-child-edited-and-test-the-day-counters), [E033](evidence-log.md#e033-load-a-save-with-its-unread-tables-junked)). Confirms the clock's hour and minute, nine estate fields, among them the farm's name, the past seasons' ledgers, the shipped value, and the coop's feed bins, and the player's name, rucksack level, and facing, and finds that the game doesn't load the saved position ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E031](evidence-log.md#e031-load-a-larger-house-without-its-flag-and-fill-a-coop-feed-bin)). The save image spec reads the player's position as `saved_position`. Confirms the field and greenhouse tiles, what a tile holds, crop growth, watering, rain, and harvesting, through one night on two cards and one harvest ([E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)). The save image spec renames the tile's `kind` to `stage` and `unused_5` to `days_watered`, reads the value and the ground as items, and names the field tile values 0x16C to 0x175. Confirms the animal records' flags, counters, and birthdays, the pond, the fish count, and the kinds of the chick, pony, calf, young cow, and lamb, through one night's update, and finds that the chicken's "pregnancy" is its age ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)). The save image spec renames it `age_days`. Confirms the villagers' friendship and 10 more villager indexes through the New Year letters, and the message queues ([E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)). Confirms the stored item record in every store, the 64 slots of the toolbox, refrigerator, and cabinet, and 13 item IDs, and names every item ID in the spec ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store)). Confirms what the diary list reads from the slot record, and when a load fails ([E025](evidence-log.md#e025-load-saves-with-an-edited-slot-record)). Describes the slot record, the title, and save offset 0x7FFE ([E024](evidence-log.md#e024-read-the-title-frame-and-slot-record-of-every-save)). Gives every byte of the save image a field, from the decompilation's save code, and checks the layout against the saves so far ([E023](evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far)). Corrects image offset 0x225C, which is two copies of RAM, not one. The save image spec renames and nests fields: for example, an animal's kind is `actor.kind`, and the date is under `clock_and_farm.clock`.
- **Version 2, 2026-12-08:** adds the [event flags](#event-flags), from experiments E021 and E022, and splits the save image's 0xC4-byte flags region into an unknown part and the event flags. The save image spec, `hmbtn_save_image.ksy`, reads them as `event_flags`.
- **Version 1, 2026-12-08:** the first version, covering the checksum and the basic fields, from experiments E001 to E020.
