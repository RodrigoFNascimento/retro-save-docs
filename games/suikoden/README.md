# Suikoden

This folder documents the save layout of Suikoden for the PlayStation. The first save has been read. Its size, its two copies, its checksum, and its match with the game's memory are known, and the published offsets for money, the party, and the characters agree with the game's menus. Edited saves confirmed the checksum, the backup copy, money, the party, and most of the character record. The disc's event scripts give a list of 672 event flags, and the events that recruit each character. A story event, a chest, and a recruitment from that list ran in the game and changed the bytes it names. The castle vault's item counts, the party's items, the settings, and the play time are confirmed too. What each flag means is still open.

## Versions

Record the release each experiment uses. Two North American releases share the serial SLUS-00292, so the serial alone doesn't tell you which one you have.

| Release | Serial | Redump entry | Data track's CRC-32 | Used in experiments |
| --- | --- | --- | --- | --- |
| North America, Rev 1 | SLUS-00292 | [Disc 7712](https://redump.info/disc/7712) | `e0df06e0` | E001 to E016 |
| North America, first release | SLUS-00292 | [Disc 1234](https://redump.info/disc/1234) | `5cb74712` | None |

The disc image used in every experiment matches the Rev 1 entry exactly ([E001](evidence-log.md#e001-identify-the-disc)). It is one data track of 250,901 raw 2,352-byte sectors, 590,119,152 bytes in all, with these checksums:

- CRC-32: `e0df06e0`
- MD5: `0a5aaa5aaa7649b1cb48a900f1649c8c`
- SHA-1: `409453aaedfb6bb7d5bb8a228cce5f04b7c35ee0`

Redump dates the executable 1997-02-10 on Rev 1 and 1996-11-27 on the first release, so the two hold different builds. RAM addresses can differ between them. Whether the save layout differs is unknown.

To check which release you have, compute the same checksums over your image of the data track with [`identify-disc`](../../docs/tooling.md#identify-a-disc-image).

## Sources

Each source below is cited for what it provides. Nothing from a source counts as verified until this project's own experiments confirm it; see [Rules for claims](../../AGENTS.md#rules-for-claims). All were read on 2026-12-26.

### Published offsets

- [Save-editor.com thread on Suikoden](https://web.save-editor.com/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=1295), in Japanese, posted 2020-01-02. It gives memory card offsets for money, recruitment, 178 item bytes, and the main stats of 78 characters. It says that the save has a checksum, and links a tool that fixes it, but doesn't say how the checksum is computed. It doesn't name the release.
- [Suikoden-Bizhawk-HUD](https://github.com/ak505188/Suikoden-Bizhawk-HUD/tree/f1d93051ee6084a293b969781cf22e6edf0efa66), a speedrunning tool, read at commit `f1d9305`. `lib/Address.lua`, `lib/Characters/Addresses.lua`, and `lib/Characters/Utils.lua` give RAM addresses for the party, the location, 108 recruitment bytes, and the 0x50-byte record of 78 characters. The files read don't name the release.

### Releases

- [gs1-bugfixes](https://github.com/pyriell/gs1-bugfixes), read at commit `ea471ea`. Its readme says that the patches support only version 1.0 of the North American release, and that a rarer version 1.1 exists.

### Mechanics

These GameFAQs guides are found but not read yet. They should say which facts the save has to record:

- [Character Recruitment FAQ](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/13944) and [Recruitment Guide](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/57391)
- [Character Endings Guide](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/31959)
- [Special Item FAQ](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/4225)

The [GameFAQs cheats page](https://gamefaqs.gamespot.com/ps/198843-suikoden/cheats) lists no GameShark codes. One tip there says that Suikoden II can tell whether you took 100 potch from an armor stand in Gregminster castle, which suggests that the save holds a flag for that treasure.

### Not read

- The Data Crystal page for Suikoden refused an automated fetch.

## The save so far

The save is 2 blocks, 16,384 bytes, named `BASLUS-00292GENSOU00` for the first file. Its second block is a copy of its first ([E002](evidence-log.md#e002-isolate-the-first-save)), so the offsets below cover the first 0x2000 bytes.

| Save offset | Size | Contents | Status |
| --- | --- | --- | --- |
| 0x0 | 0x200 | Title and icon frames | Hypothesized |
| 0x200 | 8 | Hero's name, in the game's own character set, for the load menu only | Verified |
| 0x208 | 1 | Hero's level, for the load menu only | Verified |
| 0x209 | 1 | Copy of 0x286, which with 0x20A picks the place name in the load menu | Verified |
| 0x20A | 1 | Copy of 0x284, the area | Verified |
| 0x20C | 4 | Play time, in frames at 60 a second, for the load menu | Verified |
| 0x210 | 2 | Checksum | Verified |
| 0x212 | 0x72 | 0 in the one save seen | Unknown |
| 0x284 | 0x1D60 | Copy of RAM from 0x801B8000 | Verified |
| 0x1FE4 | 0x1C | Outside the checksum; mostly 0 | Unknown |

**Checksum.** Set the 2 bytes at 0x210 to 0, add up the bytes from 0x0 to 0x1FE3, and keep the low 16 bits ([E004](evidence-log.md#e004-find-the-checksum)). The game refuses a save with "Data damaged" when both copies fail the check. When only the first copy fails, it loads the second, as long as the second's sum matches the checksum stored in the first ([E004](evidence-log.md#e004-find-the-checksum), [E006](evidence-log.md#e006-load-edited-saves-to-test-the-checksum)). If you edit a save, change both copies and both checksums.

**RAM.** An address in the copied range is 0x801B7D7C plus the save offset ([E003](evidence-log.md#e003-match-ram-to-the-first-save)).

## Offsets to test

The Save-editor.com thread counts offsets from the start of a memory card image whose first block holds the save. Subtract 0x2000 to get a save offset. The HUD gives RAM addresses, which convert by the rule above.

The status "Verified" means that edited saves showed the new value in the game ([E006](evidence-log.md#e006-load-edited-saves-to-test-the-checksum), [E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location), [E009](evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size)).

| Field | Save offset | Size | Source | Status |
| --- | --- | --- | --- | --- |
| Area. Tested together with 0x286 | 0x284 | 1 | HUD | Verified |
| Screen within the area | 0x285 | 1 | HUD | Verified |
| World map zone. Tested together with 0x284 | 0x286 | 1 | HUD | Verified |
| Party size | 0x287 | 1 | HUD | Verified |
| Hero's position, two values. Edits tested the low bytes | 0x288, 0x28A | 2 bytes each | [E009](evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size) | Verified |
| Character IDs that the formation points to | 0x28C | 1 byte each | HUD | Verified |
| Party formation: indexes into the list at 0x28C, 0xFF for an empty place | 0x292 | 6 | HUD | Verified |
| Money. The menu shows its last seven digits | 0x2A0 | 4 | Thread | Verified |
| Party's items: how many, 7 at most | 0x2A4 | 1 | [E015](evidence-log.md#e015-find-the-partys-items-the-settings-and-the-display-bytes-at-the-end) | Verified |
| Party's items: their IDs | 0x2A5 to 0x2AB | 1 byte each | E015 | Verified |
| Castle level. Event triggers compare it ([E011](evidence-log.md#e011-list-every-flag-and-recruitment-from-the-discs-event-scripts)) | 0x2B8 | 1 | HUD | Hypothesized |
| Items in the castle's vault, one count for each of 178 kinds, at 0x314 plus the item's ID | 0x315 to 0x3C6 | 1 byte each | Thread, [E014](evidence-log.md#e014-open-the-castle-vault-with-known-item-counts) | Verified |
| Event flags. The scripts name 672 of them | 0x414 to 0x4FE at least | Bits | [E008](evidence-log.md#e008-compare-the-bytes-from-0x414-across-the-save-states), [E011](evidence-log.md#e011-list-every-flag-and-recruitment-from-the-discs-event-scripts), [E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment) | Verified for 0x414 bit 7, 0x439 bit 1, and 0x4BE bit 0; the rest hypothesized |
| More script bits. The scripts name four, in 0x504 and 0x509 | From 0x504, extent unknown | Bits | [E011](evidence-log.md#e011-list-every-flag-and-recruitment-from-the-discs-event-scripts) | Hypothesized |
| Character records | 0x518 to 0x1D77 | 78 records of 0x50 bytes | Both | See [Character record](#character-record) |
| Recruitment, bits for each of 108 characters. Bit 0: recruited. Bit 1: gone for good | 0x1D78 to 0x1DE3 | 1 byte each | Both, [E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment) | Verified for bits 0 and 1 |
| Hero's name | 0x1DF8 | 8 | [E004](evidence-log.md#e004-find-the-checksum) | Verified |
| Play time at the last save, in frames. The game counts on from it | 0x1E10 | 4 | HUD, [E013](evidence-log.md#e013-save-after-loading-an-edited-play-time) | Verified |
| Message speed: 1 normal, 2 slow, and by the menu's order 0 fast | 0x1E14 | 1 | E015 | Verified for 1 and 2 |
| Window: 0 transparent, 1 opaque | 0x1E15 | 1 | E015 | Verified |
| Sound: 0 stereo, 1 mono | 0x1E16 | 1 | E015 | Verified |
| Pointers and screen-fade state, which the copy of RAM carries along | 0x1E20 to 0x1FE3 | | E015 | Hypothesized |

These points need an experiment:

- **Recruitment's bits.** The thread gives 110 bytes and the HUD 108. The thread writes 1 for a recruited character, while a [Suikosource thread](https://suikosource.com/phpBB3/viewtopic.php?t=15354) about the HD Remaster gives 9 for recruited and 10 for dead. The game's code uses 108 bytes, and counts a character when bit 0 is set and bit 1 is clear ([E010](evidence-log.md#e010-find-the-code-that-changes-flags-and-recruitment)). Bit 1 marks a character who is gone for good ([E016](evidence-log.md#e016-run-the-event-where-a-character-is-gone-for-good)). What the other bits mean is open. Gremio, Pahn, and Cleo are in the party in the first save, and their bytes are still 0. In the game, recruiting three characters set their bytes from 0 to 1 ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)).
- **Area byte's bit 7.** An event left 0x83 in the area byte ([E016](evidence-log.md#e016-run-the-event-where-a-character-is-gone-for-good)). What the bit means is open.
- **Event flags.** Scripts on the disc set, clear, and test them by a byte number and a mask ([E010](evidence-log.md#e010-find-the-code-that-changes-flags-and-recruitment)). [`suikoden-events`](../../docs/tooling.md#list-what-suikodens-event-scripts-do) lists each flag with the events that use it. Every flag set in the first save and the save states is one that a script sets in the area they are in ([E011](evidence-log.md#e011-list-every-flag-and-recruitment-from-the-discs-event-scripts)). Three of them, tested in the game, did what the list says ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)). What each flag means still has to be described.

### Places

The byte at 0x286 picks a zone, and the byte at 0x284 an area in it. The number in an area file's name isn't the area byte. The game's table at RAM 0x8016F67C lists the files of each zone, in order from area 0. "-" marks an entry with no file:

| Zone | Area files, from area 0 |
| --- | --- |
| 0 | VA1, VA2, VA3, VA4, VA5, VA6, VA7, VA8, VA8, VAA, VA4B, VAAD |
| 1 | 0x00: VB1, VB2, VB3, VB4, VB5, VB6, VB7, VA6; 0x10: VB5CG, VB5C1, VB5C2, VB5C3, VB5C4, VB5CA, VB5CB, VB5CC; 0x18: VB5BG, VB5B1, VB5B2, VB5B3, VB5B4, VB5BA, VB5BB, -; 0x20: VB5AG, VB5A1, VB5A2, -, -, -, VB5AB, -; 0x28: VB7A, VB7D, VB8, VB9, VB5I0, VB5I2, VB5I3, VB5I4; 0x30: VB5G |
| 2 | VC1, VC2, VC3, VC4, VC5, VC6, VB6, VC1, VCD |
| 3 | VD1, VD2, VD3, VD5, VD6, VD7, VB4, VE4, VF1 |
| 4 | VE1, VE2, VE3, VE4, VE5, VE6 |
| 5 | VF1, VF2, VF3, VA9, VF4 |
| 6 | VG1, VG2, VG3, VG2 |
| 7 | VH1, VD7, VH2 |
| 8 | VI1, VI2 |
| 9 | VS2, VB2, VG1, VB8, VB5, VD2, VB7, then from 0x10 to 0x30 as zone 1, and 0x31: VS1 |
| 10 | VD4, VD4, VD3 |
| 11 | VAC, VZ2, VZ3, VZ5, VA6, VA7, VA8, VA8, VAD, VZ7, VZ8, VZ1, VZV |

Edited saves loaded VA1, VA7, VA6, VB8, VB9, and VB5A1 as the table says ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment), [E014](evidence-log.md#e014-open-the-castle-vault-with-known-item-counts)); the other entries come from the table alone.

### Character record

Offsets count from the start of the 0x50-byte record. The hero's is the first, at save offset 0x518. The first five records agree with the menus ([E005](evidence-log.md#e005-compare-the-first-save-with-the-menus-and-the-earlier-save-states)), and [E007](evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location) edited the hero's. ATK and ARM aren't stored in the record as far as is known: the game computes them.

| Offset | Field | Size | Source | Status |
| --- | --- | --- | --- | --- |
| 0x00 | Character ID | 1 | Both | Hypothesized |
| 0x04 | Maximum HP | 2 | Both | Verified |
| 0x06 | Current HP | 2 | Both | Verified |
| 0x09 to 0x0C | Magic uses, levels 1 to 4 | 1 byte each | Both | Verified |
| 0x0D | Level | 1 | Both | Verified |
| 0x0E | Experience | 2 | Both | Verified |
| 0x10 to 0x15 | Power, skill, defense, speed, magic, luck | 1 byte each | Both | Verified |
| 0x16 | Status | 1 | HUD | Hypothesized |
| 0x18 to 0x1E | Growth of the six stats, then of HP | 1 byte each | HUD | Hypothesized |
| 0x1F | Item count | 1 | HUD | Verified |
| 0x20 to 0x43 | Nine item slots: ID, an unknown byte, where it is worn, quantity | 4 bytes each | HUD | ID and quantity verified; the rest hypothesized |
| 0x44 | Weapon type | 1 | HUD | Verified |
| 0x45 | Weapon level | 1 | HUD | Verified |
| 0x46 | Rune piece type | 1 | HUD | Hypothesized |
| 0x47 to 0x4B | Fire, water, wind, thunder, and earth piece counts | 1 byte each | HUD | Hypothesized |
| 0x4C | Rune ID | 1 | HUD | Verified |
| 0x4D | Rune locked | 1 | HUD | Hypothesized |

The thread contradicts itself on the weapon: its general table puts the level at record offset 0x44, and its table for the hero at 0x45. The first save's levels are at 0x45, as the HUD says.

## Evidence

See [the evidence log](evidence-log.md).
