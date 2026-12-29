# Save layout: Suikoden II

Version 1, 2026-12-29. This page describes the layout of one Suikoden II save, from the North American release, SLUS-00958. No other release has been tested; see [Versions](README.md#versions).

The Kaitai Struct spec [`suikoden_ii_save.ksy`](suikoden_ii_save.ksy) describes the same layout for tools. It counts 59.6% of the save's bytes as verified, as [`spec-coverage`](../../docs/tooling.md) shows. Most of those are the 7,728 unused bytes at the end: between 0x280 and 0x21CF, where the game keeps its state, much is still open.

Each field has one of the statuses that [How fields are verified](../../README.md#how-fields-are-verified) defines, and cites the [evidence log](evidence-log.md) entries behind it. A field without an entry comes from the [save hacking guide](README.md#published-offsets) only. Numbers of more than one byte are little-endian.

## Read a save

To read or change a save:

1. Extract the save from the memory card with [`extract-save`](../../docs/tooling.md#extract-a-save-from-a-memory-card). Its filename is `BASLUS-00958GS2-1` for the first file, and the last character runs to `F` for the fifteenth ([E002](evidence-log.md#e002-make-the-first-save), [E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)).
1. Read each field at its save offset.
1. To change a field, write the new value. The save has no checksum and no second copy ([E004](evidence-log.md#e004-load-seven-edited-saves)).

## Save file

One save takes two memory card blocks, 16,384 bytes ([E002](evidence-log.md#e002-make-the-first-save)). From 0x280 to 0x21CF it is an unchanged copy of RAM from 0x800690AE ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)), so an address in that range is 0x80068E2E plus the save offset.

The load menu reads the fields from 0x200 to 0x224. Loading takes the values from the state instead, so change both ([E004](evidence-log.md#e004-load-seven-edited-saves)).

| Save offset | Size | Field | Meaning | Status |
| --- | --- | --- | --- | --- |
| 0x0 | 0x80 | `title_frame` | The title frame of the memory card format: "SC", 0x13 for three icon frames, and 2 for the block count. The title reads SUIKODEN2, the file's number, the hero's level, and the play time, in full-width characters. The palette is at 0x60 ([E002](evidence-log.md#e002-make-the-first-save), [E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x80 | 0x180 | `icons` | Three icon frames. The code has a second set for some saves ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x200 | 0x9 | `menu_name` | The hero's name in the load menu only, coded as `hero_name` is ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x209 | 0x1 | `menu_level` | The hero's level in the load menu only ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x20a | 0x1 | `menu_zone` | A copy of `zone`. With `menu_area`, it picks the area's name in the load menu ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x20b | 0x1 | `menu_area` | A copy of `area` ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x20c | 0x6 | `menu_party` | The characters in the load menu, 0 for an empty place ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x212 | 0x2 | `menu_convoy` | A copy of `convoy`. The load menu doesn't show it ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x214 | 0x2 | `unknown_214` | 0 in the first save. | Unknown |
| 0x216 | 0x2 | `menu_hours` | The play time in the load menu ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x218 | 0x2 | `menu_minutes` | See `menu_hours` ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x21a | 0x2 | `menu_seconds` | See `menu_hours` ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x21c | 0x9 | `menu_mcdohl_name` | A copy of the name of Suikoden's hero ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x225 | 0x5b | `leftover_225` | Means nothing: the game never writes it, so it holds what the memory held before ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x280 | 0x7e4 | `unknown_280` | The first bytes of the copy of RAM. Most of it holds tables that look like fixed data ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Unknown |
| 0xa64 | 0xbac | `characters` | The record of each character ID from 1 ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E004](evidence-log.md#e004-load-seven-edited-saves), [E005](evidence-log.md#e005-load-an-edited-character-record)). | See the section |
| 0x1610 | 0x27 | `unknown_1610` | Partly nonzero from the first save on. | Unknown |
| 0x1637 | 0x6 | `party` | The character IDs in the party, 0 for an empty place ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x163d | 0x2 | `convoy` | The character IDs in the convoy ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x163f | 0x3 | `unknown_163f` | 0 in the first save. | Unknown |
| 0x1642 | 0x18 | `party_pointers` | A RAM address for each party member. The game set the addresses again after a save was loaded ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Hypothesized |
| 0x165a | 0x26 | `unknown_165a` | 0 in the first save. | Unknown |
| 0x1680 | 0x3c | `bag` | The party's items. The game sorts them ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x16bc | 0xa | `special_items` | The IDs of the special items, 0 for none ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x16c6 | 0x4 | `unknown_16c6` | 0 in the first save. | Unknown |
| 0x16ca | 0x4 | `money` | Money, in potch ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x16ce | 0x6 | `minute_marks` | Three times in minutes of play. Loading a save with a later play time set the third to that time ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Hypothesized |
| 0x16d4 | 0x33e | `unknown_16d4` | 0 in the first save. | Unknown |
| 0x1a12 | 0x9 | `hero_name` | The hero's name ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1a1b | 0x36 | `names` | More 9-byte names. The guide says that three are the names used in Greenhill ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x1a51 | 0x45 | `unknown_1a51` | Partly nonzero in the first save. | Unknown |
| 0x1a96 | 0x9 | `mcdohl_name` | The name of Suikoden's hero ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x1a9f | 0x9 | `castle_name` | The name of the castle. | Hypothesized |
| 0x1aa8 | 0x9 | `old_castle_name` | The name of the castle in Suikoden. | Hypothesized |
| 0x1ab1 | 0x9 | `army_name` | The name of the army. | Hypothesized |
| 0x1aba | 0x95 | `unknown_1aba` | Partly nonzero in the first save. | Unknown |
| 0x1b4f | 0x78 | `storehouse` | The items in the castle's storehouse. | Hypothesized |
| 0x1bc7 | 0x49 | `unknown_1bc7` | 0 in the first save. | Unknown |
| 0x1c10 | 0x2 | `zone` | The zone. The world map is 12 ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x1c12 | 0x2 | `area` | The area within the zone ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c14 | 0x2 | `unknown_1c14` | 0 in the first save. | Unknown |
| 0x1c16 | 0x2 | `screen` | The screen within the area ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c18 | 0x2 | `position_x` | The hero's position from left to right, in pixels ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c1a | 0x2 | `position_y` | The hero's position from top to bottom, in pixels ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c1c | 0x8 | `unknown_1c1c` | 0 in the first save, and 1 at 0x1C1C after some changes of area. | Unknown |
| 0x1c24 | 0x2 | `hours` | The play time ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c26 | 0x2 | `minutes` | See `hours` ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c28 | 0x2 | `seconds` | See `hours` ([E002](evidence-log.md#e002-make-the-first-save), [E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Verified |
| 0x1c2a | 0xb | `unknown_1c2a` | Partly nonzero in the first save. | Unknown |
| 0x1c35 | 0x1 | `file_index` | The game sets it to the place of the loaded file in the list, from 0 ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c36 | 0x36e | `unknown_1c36` | Partly nonzero in the first save. | Unknown |
| 0x1fa4 | 0x4 | `unknown_1fa4` | Two numbers that the game writes when it saves and loads ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Unknown |
| 0x1fa8 | 0x3b | `unknown_1fa8` | 0 in the first save. | Unknown |
| 0x1fe3 | 0x7a | `recruitment` | One byte for each character ID from 1 ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x205d | 0x4c | `unknown_205d` | Partly nonzero in the first save. | Unknown |
| 0x20a9 | 0x127 | `event_flags` | Flag byte N of the scripts is at 0x20A9 + N ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Hypothesized |
| 0x21d0 | 0x1e30 | `leftover_21d0` | Means nothing: the game wrote no state here, and ignored other values ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |

## Character records

The record of the character with ID N is at 0xA40 + 0x24 * N. IDs run from 1, the hero, to 83. The [guide](README.md#published-offsets) lists them. The experiments met 0x01 the hero, 0x02 Flik, 0x0B Georg, 0x16 Tuta, 0x1C Gengen, and 0x50 Jowy ([E004](evidence-log.md#e004-load-seven-edited-saves)).

| Offset in the record | Size | Field | Meaning | Status |
| --- | --- | --- | --- | --- |
| 0x0 | 0x2 | `level` | Level ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x2 | 0x2 | `exp` | Experience ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x4 | 0x2 | `hp` | HP ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x6 | 0x2 | `max_hp` | Maximum HP ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x8 | 0x4 | `mp` | MP of each level, 1 to 4: what is left in the high 4 bits, and the maximum in the low 4 ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0xc | 0x1 | `strength` | STR ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0xd | 0x1 | `magic` | MAGIC ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0xe | 0x1 | `protection` | PROT ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0xf | 0x1 | `magic_defense` | M DEF ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x10 | 0x1 | `technique` | TECH ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x11 | 0x1 | `speed` | SPEED. The status page showed 29 for 26, with the edited equipment ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x12 | 0x1 | `luck` | LUCK ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x13 | 0x1 | `weapon_level` | The weapon's level ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x14 | 0x1 | `weapon_rune` | The ID of the weapon's rune ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x15 | 0x1 | `head_rune` | The ID of the head's rune. The status page didn't show it at level 2 ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Hypothesized |
| 0x16 | 0x1 | `right_rune` | The ID of the right hand's rune ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x17 | 0x1 | `left_rune` | See `head_rune`. | Hypothesized |
| 0x18 | 0x1 | `helmet` | The ID of the helmet. | Hypothesized |
| 0x19 | 0x1 | `armor` | The ID of the armor. | Hypothesized |
| 0x1a | 0x1 | `shield` | The ID of the shield. | Hypothesized |
| 0x1b | 0x6 | `items` | What the character carries or wears in the three free places. | Hypothesized |
| 0x21 | 0x3 | `unknown_21` | Differs between characters, and not 0 in most. | Unknown |

## Items

An item takes two bytes: its ID, then a byte whose high 4 bits pick the category. The low 4 bits hold the quantity of medicine and other items that stack. `02 07` is 7 Mega Medicines, and `02 10` is a Leather Hat ([E004](evidence-log.md#e004-load-seven-edited-saves)). The guide says that 8 added to the category marks an item that hasn't been appraised.

A special item takes one byte, an ID of category 0.

## Names

A name takes 9 bytes, one for each letter, and 0 ends it. 0x3B to 0x40 are A to F ([E002](evidence-log.md#e002-make-the-first-save), [E004](evidence-log.md#e004-load-seven-edited-saves)). The guide lists the rest of the letters.

## Recruitment and event flags

`recruitment` holds one byte for each character ID, from ID 1 at 0x1FE3. In the first save, the hero's is 0x07 and Tuta's 0x01, while Gengen, who was in the party too, has 0 ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). The guide lists 00, 01, 06, 07, 94, and 95.

The game's scripts number the event flags by byte and mask. Byte N is at 0x20A9 + N ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). What each flag records isn't documented yet.
