# Save layout: Suikoden

Last updated: 2027-01-02. This page describes the layout of one Suikoden save, from the North American release, Rev 1, SLUS-00292. The first North American release has the same serial and the same layout ([E027](evidence-log.md#e027-compare-the-first-release)); see [Versions](README.md#versions).

The Kaitai Struct spec [`suikoden_save.ksy`](suikoden_save.ksy) describes the same layout for tools. It counts every byte of the save as verified, as [`spec-coverage`](../../docs/tooling.md) shows.

Each field has one of the statuses that [How fields are verified](../../README.md#how-fields-are-verified) defines, and cites the [evidence log](evidence-log.md) entries behind it. "Verified" means that the game showed or used an edited value, or changed the byte as predicted. Numbers of more than one byte are little-endian. This page and the event flags give away the story.

## Read a save

To read the fields of a save:

1. Extract the save from the memory card with [`extract-save`](../../docs/tooling-saves.md#extract-a-save-from-a-memory-card). Its filename is `BASLUS-00292GENSOU00` for the first file ([E002](evidence-log.md#e002-isolate-the-first-save)).
1. Check the [checksum](#checksum) of the first 0x2000 bytes. If it fails, use the second 0x2000 bytes.
1. Read each field at its save offset.

To change a field, change it in both copies, and write the new checksum into both.

## Save file

One save takes two memory card blocks, 16,384 bytes. The second block is a copy of the first ([E002](evidence-log.md#e002-isolate-the-first-save)), so the offsets on this page count from the start of either.

| Save offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x0 | 0x80 | Title frame of the [memory card format](../../specs/psx_memcard.ksy). The title reads SUIKODEN and the hero's level | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks)) |
| 0x80 | 0x180 | Three icon frames, the same in each save | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks)) |
| 0x200 | 0x14 | [Load menu fields](#load-menu-fields) | See the section |
| 0x212 | 0x6F | Always 0: the game clears it in each save | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks)) |
| 0x281 | 3 | [Leftover memory](#leftover-memory) | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks)) |
| 0x284 | 0x1D60 | Copy of RAM from 0x801B8000 ([E003](evidence-log.md#e003-match-ram-to-the-first-save)): the game's state, and every field below | Verified |
| 0x1FE4 | 0x1C | [Leftover memory](#leftover-memory), outside the checksum | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks)) |

An address in the copied range is 0x801B7D7C plus the save offset.

### Load menu fields

The load menu reads these copies, and loading takes the values from the state instead ([E006](evidence-log.md#e006-load-edited-saves-to-test-the-checksum), [E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location), [E009](evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size)):

| Save offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x200 | 8 | The hero's name, coded as [Names](#names) says | Verified |
| 0x208 | 1 | The hero's level | Verified |
| 0x209 | 1 | The zone, a copy of 0x286 | Verified |
| 0x20A | 1 | The area, a copy of 0x284. With the zone, it picks the [place name](#places) | Verified |
| 0x20B | 1 | [Leftover memory](#leftover-memory) | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks)) |
| 0x20C | 4 | The play time, in frames at 60 a second | Verified |
| 0x210 | 2 | The [checksum](#checksum) | Verified |

### Leftover memory

The game builds a save in memory that it doesn't clear first, and never writes 0x20B, 0x281 to 0x283, or 0x1FE4 to 0x1FFF. These bytes hold whatever that memory held before, and mean nothing ([E029](evidence-log.md#e029-test-the-smaller-blocks)). The checksum counts them, except those from 0x1FE4 on.

## Checksum

Set the 2 bytes at 0x210 to 0, add up the bytes from 0x0 to 0x1FE3, and keep the low 16 bits ([E004](evidence-log.md#e004-find-the-checksum)). Status: verified ([E006](evidence-log.md#e006-load-edited-saves-to-test-the-checksum)).

The game loads the first copy when it passes. When it fails, the game loads the second copy, as long as that copy's sum matches the checksum stored in the first. When both fail, it refuses the save with "Data damaged".

## Fields

### Place and party

| Save offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x284 | 1 | Area within the zone; see [Places](#places) | Verified ([E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location), [E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)) |
| 0x285 | 1 | Screen within the area | Verified ([E009](evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size)) |
| 0x286 | 1 | Zone of the world map, 0 to 11 | Verified ([E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location), [E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)) |
| 0x287 | 1 | Party size, with the hero | Verified ([E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location)) |
| 0x288 | 2 | Hero's position from left to right. The game writes 0 in the high byte, and ignores it when it loads | Verified ([E009](evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size), [E035](evidence-log.md#e035-load-every-place-and-the-last-untested-values)) |
| 0x28A | 2 | Hero's position from top to bottom. The game writes 0 in the high byte, and ignores it when it loads | Verified ([E009](evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size), [E035](evidence-log.md#e035-load-every-place-and-the-last-untested-values)) |
| 0x28C | 6 | [Character IDs](#characters) that the formation points to, 0xFF for an empty place. The game sorts the list when it loads | Verified ([E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location), [E013](evidence-log.md#e013-save-after-loading-an-edited-play-time)) |
| 0x292 | 6 | Formation: for each place, an index into the list at 0x28C, or 0xFF for nobody | Verified ([E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location)) |
| 0x298 | 6 | Unused | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |
| 0x29E | 1 | [Character](#characters) who walks behind the hero, 0xFF for nobody. Scripts set only 0x6E, during the visit to the palace | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |
| 0x29F | 1 | Unused | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |
| 0x2AC | 6 | Characters who can't be taken out of the party for now, 0xFF for an empty place | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices)) |
| 0x2B2 | 1 | 1 on the world map, 0 in an area | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices)) |
| 0x2B3 | 1 | Unused | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |
| 0x2B4 | 2 | Number of the last sound or music that a script played. No program reads it | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks)) |
| 0x2B6 | 2 | Unused | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |

"Unused" means that no program on the disc reads or writes the bytes, and that the game carries whatever they hold from one save to the next.

### Money, items, and the castle

| Save offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x2A0 | 4 | Money, in potch. The menu shows its last seven digits, and the game caps it at 999,999 where it adds to it | Verified ([E006](evidence-log.md#e006-load-edited-saves-to-test-the-checksum), [E009](evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size)), [E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried) |
| 0x2A4 | 1 | How many shared party items there are, 7 at most | Verified ([E015](evidence-log.md#e015-find-the-partys-items-the-settings-and-the-display-bytes-at-the-end)) |
| 0x2A5 | 7 | IDs of the shared party items | Verified ([E015](evidence-log.md#e015-find-the-partys-items-the-settings-and-the-display-bytes-at-the-end)) |
| 0x2B8 | 1 | Castle level: 0 without a castle, up to 4. Recruiting raises it to 2 at 25 characters, if flag 0x423 bit 1 is set, to 3 at 45, and to 4 at 90 | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices), [E021](evidence-log.md#e021-trace-the-area-bytes-bit-7-and-the-play-times-reset-and-run-a-battle)) |
| 0x2B9 | 1 | Old books given to the library, bit 0 for Vol. 1 to bit 7 for Vol. 8 | Verified ([E020](evidence-log.md#e020-read-the-castles-programs-and-the-trigger-conditions), [E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)) |
| 0x2BA | 1 | 0x2BB as it was when the painting program last started | Verified ([E020](evidence-log.md#e020-read-the-castles-programs-and-the-trigger-conditions)) |
| 0x2BB | 1 | Paints given to the painter: bits 0 to 6 for red, blue, yellow, green, white, black, and pink, and bit 7 for all seven | Verified ([E020](evidence-log.md#e020-read-the-castles-programs-and-the-trigger-conditions), [E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)) |
| 0x2BC | 0x38 | Unused | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |
| 0x2F4 | 0x20 | Items that the castle's shops can offer: item ID's byte is ID div 8, and its bit ID mod 8. Opening any item shop sets the bits of what it sells. Never set the bit of an ID that no item has: the castle's shop then freezes the game | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices), [E029](evidence-log.md#e029-test-the-smaller-blocks), [E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x314 | 1 | Unused. The vault would count item 0 here, which doesn't exist | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |
| 0x315 | 0xB2 | Castle vault: how many of each item it holds, 1 byte each, at 0x314 plus the item's ID | Verified ([E014](evidence-log.md#e014-open-the-castle-vault-with-known-item-counts)) |
| 0x3C7 | 0x4D | Unused | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |

The spec's `item` enumeration lists the item IDs.

### Event flags

Each flag is one bit. [Event flags](event-flags.md) lists the 699 that the game uses, 682 of them named by the disc's scripts, with what each records and its status. The other 1,189 bits are unused ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names), [E011](evidence-log.md#e011-list-every-flag-and-recruitment-from-the-discs-event-scripts), [E019](evidence-log.md#e019-describe-the-event-flags)).

| Save offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x414 | 0xEC | Event flags: the story, talks, and treasures | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events), [E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)) |
| 0x500 | 4 | Unused | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |
| 0x504 | 0x14 | [Temporary flags](#temporary-flags) | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks)) |

#### Temporary flags

The game sets the 20 bytes from 0x504 to 0 each time the hero enters another screen, so they last only while you stay on one. Scripts use four of the bits ([E029](evidence-log.md#e029-test-the-smaller-blocks)):

| Bit | Set by |
| --- | --- |
| 0x504 bit 0 | `VC6:4:4` |
| 0x504 bit 1 | `VC6:4:5` |
| 0x509 bit 0 | Four talks at the inn: `VA1:3:8`, `VA1:3:10`, `VA1:3:11`, and `VA1:3:14`. `VA1:3:12` asks for it |
| 0x509 bit 1 | `VA1:7:7`. `VA1:7:6` asks for it |

### Character records

78 records of 0x50 bytes run from 0x518 to 0x1D77. The hero's is the first. Find any other by its ID. Offsets count from the start of the record. ATK and ARM aren't stored: the game computes them. The edits of [E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location) tested the hero's record, and [E005](evidence-log.md#e005-compare-the-first-save-with-the-menus-and-the-earlier-save-states) compared the first five with the menus. [E028](evidence-log.md#e028-test-the-rest-of-the-character-record) tested the fields that E007 left.

| Record offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x00 | 4 | [Character ID](#characters). The game compares all 4 bytes, so the last three must stay 0 | Verified ([E028](evidence-log.md#e028-test-the-rest-of-the-character-record)) |
| 0x04 | 2 | Maximum HP | Verified |
| 0x06 | 2 | Current HP | Verified |
| 0x08 | 1 | 0. The game writes it before the magic uses, as if there were a level 0, and never reads it | Verified ([E031](evidence-log.md#e031-test-the-last-bytes-of-the-character-record)) |
| 0x09 | 4 | Magic uses left, levels 1 to 4, 1 byte each | Verified |
| 0x0D | 1 | Level | Verified |
| 0x0E | 2 | Experience toward the next level | Verified |
| 0x10 | 6 | Power, skill, defense, speed, magic, and luck, 1 byte each | Verified |
| 0x16 | 2 | Conditions: bit 0 is poison, and bits 1, 2, and 3 are one, two, and three balloons. A character with the third balloon is missing from fights. The other bits do nothing that was seen | Verified ([E028](evidence-log.md#e028-test-the-rest-of-the-character-record)) |
| 0x18 | 6 | [Growth](#growth) of the six stats, in the same order, 1 byte each. The first one, for power, sets the growth of HP too | Verified ([E028](evidence-log.md#e028-test-the-rest-of-the-character-record)) |
| 0x1E | 1 | Unused, although the HUD calls it the growth of HP | Verified ([E028](evidence-log.md#e028-test-the-rest-of-the-character-record), [E031](evidence-log.md#e031-test-the-last-bytes-of-the-character-record)) |
| 0x1F | 1 | How many item slots are in use | Verified ([E014](evidence-log.md#e014-open-the-castle-vault-with-known-item-counts)) |
| 0x20 | 0x24 | Nine item slots of 4 bytes: item ID (2 bytes, the second always 0), where it's worn, and quantity. The place is 0 when it isn't worn, 1 for the helmet, 2 for armor, 3 for the shield, and 4 and 5 for the two others. Bit 7 of the place means that the item can't be taken off | Verified ([E028](evidence-log.md#e028-test-the-rest-of-the-character-record), [E030](evidence-log.md#e030-find-the-second-byte-of-an-item-slot)) |
| 0x44 | 1 | Weapon type | Verified ([E009](evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size)) |
| 0x45 | 1 | Weapon level | Verified |
| 0x46 | 1 | Kind of rune piece on the weapon: 0 none, 1 fire, 2 water, 3 wind, 4 thunder, 5 earth | Verified ([E028](evidence-log.md#e028-test-the-rest-of-the-character-record), [E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)) |
| 0x47 | 5 | How many fire, water, wind, thunder, and earth pieces it has, 1 byte each. A weapon holds one kind, and up to 9 pieces | Verified ([E028](evidence-log.md#e028-test-the-rest-of-the-character-record), [E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)) |
| 0x4C | 1 | Rune ID | Verified |
| 0x4D | 1 | Whether the rune is locked: a rune shop takes the rune off only at 0 | Verified ([E028](evidence-log.md#e028-test-the-rest-of-the-character-record)) |
| 0x4E | 2 | Unused | Verified ([E031](evidence-log.md#e031-test-the-last-bytes-of-the-character-record)) |

#### Growth

A growth byte picks how much a stat rises with each level. The game has values from 0 to 14, and the first save uses 0 to 9 and 13. This table gives the average gain for each of them, as measured in fights ([E038](evidence-log.md#e038-measure-every-growth-value-at-every-level)). The level reached picks the column. HP uses the byte for power, with a table of its own:

| Growth | Stat, up to level 19 | Level 20 to 59 | Level 60 and up | HP, up to level 19 | Level 20 to 59 | Level 60 and up | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.9 | 0.7 | 0.4 | 3.8 | 6.2 | 4.3 | Verified |
| 1 | 1.3 | 0.9 | 0.5 | 5.0 | 6.9 | 4.3 | Verified |
| 2 | 1.7 | 1.1 | 0.6 | 6.1 | 7.8 | 4.9 | Verified |
| 3 | 2.1 | 1.4 | 0.6 | 7.6 | 8.5 | 5.1 | Verified |
| 4 | 2.5 | 1.7 | 0.6 | 8.4 | 9.5 | 4.9 | Verified |
| 5 | 2.9 | 1.9 | 0.6 | 9.2 | 10.8 | 4.9 | Verified |
| 6 | 3.3 | 2.2 | 0.7 | 10.7 | 11.5 | 4.9 | Verified |
| 7 | 3.8 | 2.4 | 0.8 | 12.2 | 12.2 | 5.1 | Verified |
| 8 | 4.4 | 2.6 | 1.0 | 13.7 | 13.5 | 5.4 | Verified |
| 9 | 6.6 up to level 14, then 1.6 | 1.6 | 0.8 | 20.2 | 5.5 | 5.6 | Verified |
| 10 | 4.1 up to level 14, then 1.4 | 1.4 | 0.6 | 10.9 | 5.0 | 4.3 | Verified |
| 11 | 2.8 | 2.4 | 1.9 | 8.0 | 10.2 | 9.5 | Verified |
| 12 | 2.1 | 1.9 | 1.8 | 4.7 | 8.2 | 8.7 | Verified |
| 13 | 2.5 | 0.5 | 2.7 | 8.4 | 9.5 | 4.9 | Verified |
| 14 | 0.4 | 0.4 | 0.5 up to level 79, then 10.0 | 4.0 | 6.3 | 17.6 | Verified |

A single gain of a stat is the average rounded down or up, and a gain of HP is within 1 of its average. A stat stops at 255, and the level at 99. Don't write a growth above 14: the game reads past the end of its tables.

### Recruitment

One byte for each character runs from 0x1D78 to 0x1DE5, at 0x1D78 plus the [character ID](#characters):

| Bits | Meaning | Status |
| --- | --- | --- |
| 0 | The character was recruited | Verified ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)) |
| 1 | The character is gone for good | Verified ([E016](evidence-log.md#e016-run-the-event-where-a-character-is-gone-for-good)) |
| 2 and 3 | Unused | Verified ([E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)) |
| 4 to 7 | Number of the [army battle](#army-battles) where the character fell. Battle 0 leaves them at 0 | Verified ([E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried), [E021](evidence-log.md#e021-trace-the-area-bytes-bit-7-and-the-play-times-reset-and-run-a-battle)) |

The game counts a character as present when bit 0 is set and bit 1 is clear ([E010](evidence-log.md#e010-find-the-code-that-changes-flags-and-recruitment)). It counts only characters 0x00 to 0x6B, and not Ted and Odessa, 0x6C and 0x6D ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)). The companions who are with the hero from the start still have 0 here in the first save.

### Settings and times

| Save offset | Size | Field | Status |
| --- | --- | --- | --- |
| 0x1DE6 | 0x12 | Unused | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |
| 0x1DF8 | 8 | Hero's name, coded as [Names](#names) says | Verified ([E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location)) |
| 0x1E00 | 1 | Window type, 0 to 4 | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices), [E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)) |
| 0x1E01 | 1 | Window color, 0 to 7 | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices), [E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)) |
| 0x1E02 | 1 | Menu sound: 0 normal, 1 voice, 2 animal, 3 wind, 4 percussion | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices), [E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)) |
| 0x1E03 | 5 | Unused | Verified ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)) |
| 0x1E08 | 8 | Castle's name, coded as [Names](#names) says | Verified ([E021](evidence-log.md#e021-trace-the-area-bytes-bit-7-and-the-play-times-reset-and-run-a-battle)) |
| 0x1E10 | 4 | Play time at the last save, in frames at 60 a second. The game counts on from it | Verified ([E013](evidence-log.md#e013-save-after-loading-an-edited-play-time)) |
| 0x1E14 | 1 | Message speed: 0 fast, 1 normal, 2 slow | Verified ([E015](evidence-log.md#e015-find-the-partys-items-the-settings-and-the-display-bytes-at-the-end), [E035](evidence-log.md#e035-load-every-place-and-the-last-untested-values)) |
| 0x1E15 | 1 | Window: 0 transparent, 1 opaque | Verified ([E015](evidence-log.md#e015-find-the-partys-items-the-settings-and-the-display-bytes-at-the-end)) |
| 0x1E16 | 1 | Sound: 0 stereo, 1 mono | Verified ([E015](evidence-log.md#e015-find-the-partys-items-the-settings-and-the-display-bytes-at-the-end)) |
| 0x1E17 | 1 | How many spells of the Soul Eater rune are unlocked, 0 to 4. The game updates it only when it saves | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks), [E035](evidence-log.md#e035-load-every-place-and-the-last-untested-values)) |
| 0x1E18 | 8 | Four best times of the card game, for 5, 7, 10, and 15 pairs, in frames at 60 a second, 2 bytes each. The game sets them to 15, 25, 40, and 55 seconds while flag 0x4B7 bit 6 is clear | Verified ([E021](evidence-log.md#e021-trace-the-area-bytes-bit-7-and-the-play-times-reset-and-run-a-battle)) |
| 0x1E20 | 0x1C4 | [State of the program](#state-of-the-program), which the copy of RAM carries along | Verified ([E029](evidence-log.md#e029-test-the-smaller-blocks)) |

When the game shows a text that says the hero's or the castle's name, it first ends both 8-byte names with a 0 in the byte after them. Those bytes hold other fields: the window type at 0x1E00, and the lowest byte of the play time at 0x1E10. So such a text sets the window type to 0, and takes up to 255 frames, about 4 seconds, off the play time ([E021](evidence-log.md#e021-trace-the-area-bytes-bit-7-and-the-play-times-reset-and-run-a-battle)). 694 of the texts that the scripts show say the hero's name, so 0 at 0x1E00 doesn't tell you that the player never changed the window.

### State of the program

These bytes aren't progress: they're what the program was doing when you saved ([E029](evidence-log.md#e029-test-the-smaller-blocks)). Loading rebuilds all of them except 0x1E38 and 0x1E44, so edits to the others have no effect.

| Save offset | Size | Field | After loading |
| --- | --- | --- | --- |
| 0x1E20 | 0x18 | Six pointers to the party members' working memory, 0x5000 bytes apart | Rebuilt |
| 0x1E38 | 4 | Pointer to the region's list of enemy groups, which the last fight used ([E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)) | Kept |
| 0x1E3C | 4 | Where the party came from, coded as 0x1E40 is | 0 |
| 0x1E40 | 4 | What runs now: 1 the world map, 2 an area, 3 a fight, 4 another program, such as an army battle or a menu, and 5 or 0x63 the game over ([E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)). A save made where you loaded holds 0, and one made after a change of area holds 2 | 0 |
| 0x1E44 | 4 | Number of the last group of enemies, [army battle](#army-battles), or other program ([E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried), [E017](evidence-log.md#e017-read-the-visibility-lists-the-army-battles-and-the-other-fields-in-the-code)) | Kept |
| 0x1E48 | 4 | Pointer to the program's table of routines, which the area files call. It differs between the releases | Rebuilt |
| 0x1E4C | 4 | Pointer to the list of running tasks. It differs between the releases | Rebuilt |
| 0x1E50 | 0x190 | Two sets of five squares, 0x28 bytes each, that the game draws over the screen to fade it | Rebuilt, except padding |
| 0x1FE0 | 2 | Depth at which the squares are drawn | 0 |
| 0x1FE2 | 1 | 1 while the squares are drawn | 0 |
| 0x1FE3 | 1 | Brightness of the fade, 0x80 for full | 0 |

## Codes

### Names

A name is up to 7 characters and a 0. 0x10 is a space, 0x11 to 0x2A are "a" to "z", and 0x2B to 0x44 are "A" to "Z" ([E002](evidence-log.md#e002-isolate-the-first-save), [E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location)).

### Characters

The names come from the [HUD](README.md#published-offsets)'s character list, spelled as the game spells them. IDs up to 0x6D have a recruitment byte.

| ID | Character | ID | Character | ID | Character |
| --- | --- | --- | --- | --- | --- |
| 0x00 | Eileen | 0x25 | Warren | 0x4A | Kreutz |
| 0x01 | Cleo | 0x26 | Yam Koo | 0x4B | Stallion |
| 0x02 | Gremio | 0x27 | Juppo | 0x4C | Meg |
| 0x03 | Camille | 0x28 | Kessler | 0x4D | Joshua |
| 0x04 | Kirkis | 0x29 | Leonardo | 0x4E | Ledon |
| 0x05 | Mose | 0x2A | Griffith | 0x4F | Taggart |
| 0x06 | Pahn | 0x2B | Kanak | 0x50 | Gon |
| 0x07 | Liukan | 0x2C | Giovanni | 0x51 | Kirke |
| 0x08 | Hero | 0x2D | Kimberly | 0x52 | Max |
| 0x09 | Sylvina | 0x2E | Marie | 0x53 | Sancho |
| 0x0A | Sonya Shulen | 0x2F | Lorelai | 0x54 | Georges |
| 0x0B | Anji | 0x30 | Alen | 0x55 | Rock |
| 0x0C | Varkas | 0x31 | Grenseal | 0x56 | Melodye |
| 0x0D | Ronnie Bell | 0x32 | Vincent de Boule | 0x57 | Window |
| 0x0E | Kuromimi | 0x33 | Rubi | 0x58 | Gaspar |
| 0x0F | Krin | 0x34 | Morgan | 0x59 | Onil |
| 0x10 | Kasim Hazil | 0x35 | Clive | 0x5A | Zen |
| 0x11 | Flik | 0x36 | Sarah | 0x5B | Kai |
| 0x12 | Fukien | 0x37 | Fuma | 0x5C | Sergei |
| 0x13 | Futch | 0x38 | Lotte | 0x5D | Hugo |
| 0x14 | Gen | 0x39 | Esmeralda | 0x5E | Ivanov |
| 0x15 | Humphrey | 0x3A | Templeton | 0x5F | Sansuke |
| 0x16 | Kage | 0x3B | Hellion | 0x60 | Jabba |
| 0x17 | Kasumi | 0x3C | Apple | 0x61 | Viki |
| 0x18 | Kun To | 0x3D | Mina | 0x62 | Qlon |
| 0x19 | Kwanda Rosman | 0x3E | Sheena | 0x63 | Jeane |
| 0x1A | Luc | 0x3F | Hix | 0x64 | Kasios |
| 0x1B | Mathiu | 0x40 | Crowley | 0x65 | Antonio |
| 0x1C | Milich Oppenheimer | 0x41 | Fu Su Lu | 0x66 | Lester |
| 0x1D | Milia | 0x42 | Eikei | 0x67 | Marco |
| 0x1E | Lepant | 0x43 | Kamandol | 0x68 | Chapman |
| 0x1F | Sydonia | 0x44 | Quincy | 0x69 | Chandler |
| 0x20 | Tai Ho | 0x45 | Meese | 0x6A | Leon Silverberg |
| 0x21 | Tengaar | 0x46 | Maas | 0x6B | Pesmerga |
| 0x22 | Tesla | 0x47 | Mace | 0x6C | Ted |
| 0x23 | Viktor | 0x48 | Moose | 0x6D | Odessa |
| 0x24 | Valeria | 0x49 | Blackman |  |  |

### Army battles

| Number | Program | Number | Program | Number | Program |
| --- | --- | --- | --- | --- | --- |
| 0 | `WAR_KUWA` | 3 | `WAR_SCA2` | 6 | `WAR_KITA` |
| 1 | `WAR_GARA` | 4 | `WAR_TEO1` | 7 | `WAR_SHAS` |
| 2 | `WAR_SCA1` | 5 | `WAR_TEO2` | 8 | `WAR_LAST` |

In 0x1E44, 9 is `DRAGON0` and 10 the game over, and higher numbers are other programs, such as the castle's games and menus ([E017](evidence-log.md#e017-read-the-visibility-lists-the-army-battles-and-the-other-fields-in-the-code), [E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)).

### Places

The byte at 0x286 picks the zone, and the byte at 0x284 the area. The files and names come from the game's tables ([E009](evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size), [E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)). The number in a file's name isn't the area byte. Edited saves loaded VA1, VA7, VA6, VB8, VB9, and VB5A1 as the table says ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment), [E014](evidence-log.md#e014-open-the-castle-vault-with-known-item-counts)). Saves and events loaded all the others too ([E035](evidence-log.md#e035-load-every-place-and-the-last-untested-values)). The names are the program's full ones. The load menu shows shorter forms, such as "HQ" for Headquarters and "Toran" for the Castle of Toran. "None" marks an area without a name: for most of these, the load menu says that the data may be bad, though the save loads ([E035](evidence-log.md#e035-load-every-place-and-the-last-untested-values)).

| Zone | Area | File | Name |
| --- | --- | --- | --- |
| 0 | 0x00 | `VA1` | Gregminster |
| 0 | 0x01 | `VA2` | Rockland |
| 0 | 0x02 | `VA3` | Lenankamp |
| 0 | 0x03 | `VA4` | Magician's Island |
| 0 | 0x04 | `VA5` | Sarady |
| 0 | 0x05 | `VA6` | Kwaba |
| 0 | 0x06 | `VA7` | Mt. Seifu |
| 0 | 0x07 | `VA8` | Mt. Tigerwolf |
| 0 | 0x08 | `VA8` | Mt. Tigerwolf |
| 0 | 0x09 | `VAA` | Gregminster |
| 0 | 0x0A | `VA4B` | None |
| 0 | 0x0B | `VAAD` | None |
| 1 | 0x00 | `VB1` | Seika |
| 1 | 0x01 | `VB2` | Kaku |
| 1 | 0x02 | `VB3` | Kouan |
| 1 | 0x03 | `VB4` | Garan |
| 1 | 0x04 | `VB5` | Castle of Toran |
| 1 | 0x05 | `VB6` | Great Forest |
| 1 | 0x06 | `VB7` | Castle of Toran |
| 1 | 0x07 | `VA6` | Kwaba |
| 1 | 0x10 | `VB5CG` | Headquarters |
| 1 | 0x11 | `VB5C1` | Headquarters |
| 1 | 0x12 | `VB5C2` | Headquarters |
| 1 | 0x13 | `VB5C3` | Headquarters |
| 1 | 0x14 | `VB5C4` | Headquarters |
| 1 | 0x15 | `VB5CA` | Headquarters |
| 1 | 0x16 | `VB5CB` | Headquarters |
| 1 | 0x17 | `VB5CC` | Headquarters |
| 1 | 0x18 | `VB5BG` | Headquarters |
| 1 | 0x19 | `VB5B1` | Headquarters |
| 1 | 0x1A | `VB5B2` | Headquarters |
| 1 | 0x1B | `VB5B3` | Headquarters |
| 1 | 0x1C | `VB5B4` | Headquarters |
| 1 | 0x1D | `VB5BA` | Headquarters |
| 1 | 0x1E | `VB5BB` | Headquarters |
| 1 | 0x20 | `VB5AG` | Headquarters |
| 1 | 0x21 | `VB5A1` | Headquarters |
| 1 | 0x22 | `VB5A2` | Headquarters |
| 1 | 0x26 | `VB5AB` | Headquarters |
| 1 | 0x28 | `VB7A` | Castle of Toran |
| 1 | 0x29 | `VB7D` | None |
| 1 | 0x2A | `VB8` | Pirates' Fortress |
| 1 | 0x2B | `VB9` | None |
| 1 | 0x2C | `VB5I0` | None |
| 1 | 0x2D | `VB5I2` | None |
| 1 | 0x2E | `VB5I3` | None |
| 1 | 0x2F | `VB5I4` | None |
| 1 | 0x30 | `VB5G` | None |
| 2 | 0x00 | `VC1` | Dwarf Trail |
| 2 | 0x01 | `VC2` | Village of the Dwarves |
| 2 | 0x02 | `VC3` | Dwarves' vault |
| 2 | 0x03 | `VC4` | Village of the Elves |
| 2 | 0x04 | `VC5` | Burnt village of the Elves |
| 2 | 0x05 | `VC6` | Pannu Yakuta |
| 2 | 0x06 | `VB6` | Great Forest |
| 2 | 0x07 | `VC1` | Dwarf Trail |
| 2 | 0x08 | `VCD` | Antei |
| 3 | 0x00 | `VD1` | Antei |
| 3 | 0x01 | `VD2` | Teien |
| 3 | 0x02 | `VD3` | Rikon |
| 3 | 0x03 | `VD5` | Soniere |
| 3 | 0x04 | `VD6` | Scarleticia |
| 3 | 0x05 | `VD7` | Northern Checkpoint |
| 3 | 0x06 | `VB4` | Garan |
| 3 | 0x07 | `VE4` | Lorimar |
| 3 | 0x08 | `VF1` | Dragon's Den |
| 4 | 0x00 | `VE1` | Warriors' Village |
| 4 | 0x01 | `VE2` | Qlon |
| 4 | 0x02 | `VE3` | Neclord's Castle |
| 4 | 0x03 | `VE4` | Lorimar |
| 4 | 0x04 | `VE5` | Qlon |
| 4 | 0x05 | `VE6` | Neclord's Castle |
| 5 | 0x00 | `VF1` | Dragon's Den |
| 5 | 0x01 | `VF2` | Seek Valley |
| 5 | 0x02 | `VF3` | Dragon Knights' Fortress |
| 5 | 0x03 | `VA9` | Flying Garden |
| 5 | 0x04 | `VF4` | None |
| 6 | 0x00 | `VG1` | Kirov |
| 6 | 0x01 | `VG2` | Kalekka |
| 6 | 0x02 | `VG3` | Secret factory |
| 6 | 0x03 | `VG2` | Kalekka |
| 7 | 0x00 | `VH1` | Moravia |
| 7 | 0x01 | `VD7` | Northern Checkpoint |
| 7 | 0x02 | `VH2` | Maneuvers Site |
| 8 | 0x00 | `VI1` | None |
| 8 | 0x01 | `VI2` | None |
| 9 | 0x00 | `VS2` | Shasarazade |
| 9 | 0x01 | `VB2` | Kaku |
| 9 | 0x02 | `VG1` | Kirov |
| 9 | 0x03 | `VB8` | Pirates' Fortress |
| 9 | 0x04 | `VB5` | Castle of Toran |
| 9 | 0x05 | `VD2` | Teien |
| 9 | 0x06 | `VB7` | Castle of Toran |
| 9 | 0x31 | `VS1` | Shasarazade |
| 10 | 0x00 | `VD4` | Liukan's hermitage |
| 10 | 0x01 | `VD4` | Liukan's hermitage |
| 10 | 0x02 | `VD3` | Rikon |
| 11 | 0x00 | `VAC` | Gregminster |
| 11 | 0x01 | `VZ2` | Rockland |
| 11 | 0x02 | `VZ3` | Lenankamp |
| 11 | 0x03 | `VZ5` | Sarady |
| 11 | 0x04 | `VA6` | Kwaba |
| 11 | 0x05 | `VA7` | Mt. Seifu |
| 11 | 0x06 | `VA8` | Mt. Tigerwolf |
| 11 | 0x07 | `VA8` | Mt. Tigerwolf |
| 11 | 0x08 | `VAD` | Gregminster |
| 11 | 0x09 | `VZ7` | None |
| 11 | 0x0A | `VZ8` | None |
| 11 | 0x0B | `VZ1` | None |
| 11 | 0x0C | `VZV` | None |

In zone 9, areas 0x10 to 0x30 are the same as in zone 1.

The headquarters have one set of areas for each castle level: 0x20 to 0x26 for level 1, 0x18 to 0x1E for level 2, and 0x10 to 0x17 for levels 3 and 4. A script that sends the party there adds the area's number within the set to the first area of the current level's set ([E021](evidence-log.md#e021-trace-the-area-bytes-bit-7-and-the-play-times-reset-and-run-a-battle)). At level 0, the game reads past the end of its table, and an edited save can end up in an area that doesn't exist.

## Changes

A new entry here is a correction that can break a tool built on an earlier copy of this page or its specs. The entries up to 2026-12-27 also list what was confirmed or added, under version numbers that the project no longer uses.

- **Version 6, 2026-12-27.** Every byte is verified. An item ID takes 2 bytes, 0x29E is the character who walks behind the hero, and the recruitment bytes are 110. The castle's shops offer the items at 0x2F4, a list of 0x20 bytes. The program uses eight more event flags, and the scripts ten. The menu sounds are five, with wind as 3 and percussion as 4: earlier versions had 3 as percussion. The army battles have a table, and the bytes and bits that no program uses are marked as unused.
- **Version 5, 2026-12-27.** The title and icons, the last sound at 0x2B4, the shops' bits, the temporary flags, and the state of the program are verified. 0x1E17 counts the Soul Eater's spells, and 0x20B, 0x281, and 0x1FE4 are leftover memory.
- **Version 4, 2026-12-27.** The rest of the character record is verified: the ID, the conditions, the growth, the items that can't be taken off, the rune pieces, and the locked rune. HP grows by the byte for power.
- **Version 3, 2026-12-26.** Every event flag of the list was tested, 0x438 is verified in full, and the first North American release has the same layout.
- **Version 2, 2026-12-26.** The castle's name at 0x1E08, and the text that resets the window type and the play time. The castle's levels, the card game's times, and the battle's number are verified, and the table of places is back.
- **Version 1, 2026-12-26.** The first version.
