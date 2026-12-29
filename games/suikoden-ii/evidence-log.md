# Evidence log: Suikoden II

This log records every experiment on this game's save. The spec and write-up cite entries by ID. For the entry format, see [Methodology](../../docs/methodology.md#evidence-log-format).

Add entries newest first, in this form:

```markdown
## E001: SHORT_TITLE

- **Date:** YYYY-MM-DD
- **Release:** RELEASE
- **Starting point:** SAVE_OR_SAVE_STATE
- **Change:** THE_SINGLE_CHANGE
- **Bytes changed:** OFFSETS_OLD_AND_NEW_VALUES
- **Conclusion:** WHAT_IT_SHOWS (status: STATUS)
```

## E006: Find the overlays' addresses and the state's base pointer

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** the disc's program files, and the RAM dump of E002.
- **Change:** none. A script compared the first word of every program file with the address that the file's own calls fit, and the main program's code was read for the way it reaches the state.
- **Bytes changed:** none. Results:
  - Every overlay starts with a pointer to its own header. In 282 files, the start address that the pointer fits is the one that the file's calls fit: 0x8010DC50 in 149, 0x8015DC50 in 128, and 0x80171C50 in 5. No file disagreed. The pointer also placed 146 files whose calls are too few to tell.
  - `130_SHOP`'s programs, and some of `140_HONP`'s, come in pairs with the same size, one for each of the first two addresses.
  - The main program reaches the state through a pointer at 0x8010D6D0, which holds 0x80061000 in the dump. The save's copy starts 0x80AE bytes after that. 0x8010BDE0 holds the same address.
  - The routine at 0x8007473C returns that address plus 0x886E plus 0x24 times its argument, which is the record of a character ID at save offset 0xA40 + 0x24 * ID.
  - With the pointers and the routines that return addresses, `find-code` finds 6,532 uses of the state in 264 of 843 files, 756 of them in the main program.
- **Conclusion:** `find-code` can search this game's files. A search result is a prediction to test in the game.

## E005: Load an edited character record

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` put three edited copies on one card, `e005-record`, and PCSX-Redux loaded them:
  1. The hero's record: 0xA6C `12 34 56 78`, 0xA70 `15 16 17 18 19 1A 1B`, 0xA77 `05`, 0xA78 `01 02 03 04`, and 0xA7C `02 03 02 01 07 02 07`.
  1. 0x20A `02`, 0x212 `02 03`, and 0x163D `02 03`.
  1. 0xA85 `11 22 33`, 0x163F `11 22 33`, 0x1C14 `01 00`, and eight bytes `11` from 0x1C1C.
- **Bytes changed:** the edits above. Results:
  - Save 1: the status page showed MP 1/2, 3/4, 5/6, and 7/8, STR 21, MAGIC 22, PROT 23, M DEF 24, TECH 25, SPEED 29, and LUCK 27, a weapon of level 5 with a Fire rune, and a Water rune on the right hand. The guide's rune IDs are 1 for Fire and 3 for Water. The page had no row for the head's or the left hand's rune at level 2, and had three rows at level 50 (E004). DEF rose from 22 to 33. SPEED held 26, so something in the edited equipment adds 3.
  - Save 2: the load menu showed "no name" as the area, and three party members. The convoy's two bytes showed nowhere in the load menu.
  - Save 3: the game stopped after it loaded the save. Which of its four edits did it wasn't tested.
- **Conclusion:** MP, the seven stats, the weapon's level, and two of the four runes are where the guide says (status: verified). 0x20A picks the area's name with 0x20B (status: verified). The head's and the left hand's runes, the equipment, and the convoy were edited but not seen (status: hypothesized).

## E004: Load seven edited saves

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` put seven copies of the save on one card, `e004-basic`, each with one group of edits. `load-card --from-list` loaded each in PCSX-Redux, and the game's menu and a dump of RAM were read:
  1. Money, 0x16CA, 123,456.
  1. The load menu's fields: 0x200 `3C 3D 3E`, 0x209 77, 0x20B `01`, 0x20C `50 1C 01 16`, and 9, 8, and 7 at 0x216, 0x218, and 0x21A.
  1. 0x1A12 `3E 3F 40`, 0x1C24 12, 0x1C26 34, and the hero's record: level 50, experience 123, HP 77, and maximum HP 88, at 0xA64, 0xA66, 0xA68, and 0xA6A.
  1. The place: 0x1C12 `01`, 0x1C16 `00`, 0x1C18 656, and 0x1C1A 528.
  1. Every byte from 0x225 to 0x27F, and from 0x21D0 to 0x3FFF, 0xFF.
  1. 0x1637 `01 50 1C 16 0B 02`, and 0x1FE8 `07`.
  1. 0x1680 `02 07 03 10`, and 0x16BC `01 02 03 04`.
- **Bytes changed:** the edits above, with nothing repaired. Results:
  - All seven saves loaded.
  - Save 1 showed 123,456 potch.
  - Save 2 showed BCD, 9:8:7, level 77, Mercenary Fortress, and the party Jowy, Gengen, BCD, and Tuta in the load menu. The others showed ABC, 0:44:10, level 2, and Ryube.
  - Save 3 showed DEF, level 50, 77/88 HP, and 123 experience.
  - Save 4 put the hero in the yard of the mercenaries' fort.
  - Save 5 loaded like the original. Its state in RAM differed from the save only in the three places below.
  - Save 6 showed six party members: the hero, Jowy, Gengen, Tuta, Georg, and Flik. In RAM, save offsets 0x164E to 0x1659 held three new addresses, one for each new member.
  - Save 7 showed 7 Mega Medicines, 2 Flaming Arrows, a Leather Hat, and a Feathered Hat in the bag, and Medicine, Mega Medicine, Antitoxin, and Throat Drops as special items. RAM held the bag in another order than the save, sorted by category.
  - In each of the saves 3 to 7, three places differed in RAM after loading: the seconds at 0x1C28, which count on; 0x1C35, which held the file's place in the list, from 0; and 0x1FA6, which held 44, the minutes in the load menu's fields.
  - In save 3, the numbers at 0x16CE, 0x16D0, and 0x16D2 went from 3, 42, and 42 to 0, 0, and 754. 12 hours and 34 minutes are 754 minutes.
- **Conclusion:** the save has no checksum. The fields that the game showed are what the guide says, and 0x225 to 0x27F and 0x21D0 to 0x3FFF aren't used (status: verified). 0x16CE to 0x16D3 hold times in minutes of play (status: hypothesized).

## E003: Read the save and load code, and compare RAM

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** the disc's programs, and `001-first-save` with the RAM dump taken while the game showed "Saving" (E002).
- **Change:** none. `130_SHOP/SAVE1.BIN`, which saves, `270_BOOT/BLOAD.BIN`, which loads, and `270_BOOT/G1LOAD.BIN` were disassembled, and the dump was compared with the save.
- **Bytes changed:** none by hand. Results:
  - The save code copies 0x1F50 bytes from RAM 0x800690AE to save offset 0x280, and the load code copies them back. No code that adds up or checks the bytes was found.
  - From 0x280 to 0x21CF, three bytes differ between the save and the dump: 0x1C28, the seconds, which count on; 0x1C35; and 0x1FA6. The code writes 0x1C35, 0x1FA4, and 0x1FA6 itself.
  - The code fills 0x200 to 0x224 from the state: the hero's name, his level, two place bytes, the party of 6 and the convoy of 2 from 0x1637, the play time from 0x1C24, and a 9-byte name. It writes nothing from 0x225 to 0x27F, which held leftover values in the first save.
  - It builds the title from the file's number, the level, and the play time. It has two sets of icons, and picks one by a check of five numbers, 0x30 and 0x4B to 0x4E, whose meaning wasn't read.
  - Loading copies 9-byte names from 0x1A12 into a table of names. In the first save, bytes that aren't 0 start at 0x1A24, 0x1A36, and 0x1A48, which fits a row of 9-byte names from 0x1A12.
  - The area files hold triggers and scripts, as Suikoden's do. Commands name a flag by a byte number and a mask. While the opening of the story was played, watched flags such as byte 0xA1 changed at 0x20A9 plus the number.
  - The place in RAM matched the game: 0x1C10 held 1 in the fort and in Ryube, and 12 on the world map; 0x1C12 picked the area file, 4 for `VB05.BIN` and 10 for `VB11.BIN`.
  - 0x1637 held `01 1C 16` when Gengen and Tuta had joined. The byte of the recruitment list for Tuta's ID, 0x16, was 1, and the one for Gengen's, 0x1C, was 0.
  - `G1LOAD.BIN` names the files `BASLUS-00292GENSOU00` to `07`.
- **Conclusion:** from 0x280 to 0x21CF, the save is an unchanged copy of RAM, and an address there is 0x80068E2E plus the save offset (status: verified, for one save).

## E002: Make the first save

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** a new game in PCSX-Redux, on a blank, formatted card. The hero was named ABC.
- **Change:** the game was played to the inn in Ryube, and saved there to the first file, with "Save data". RAM was dumped while the game wrote the card. Some walks were shortened by writing the hero's position in RAM, and several times a sound transfer that the emulator had lost was marked as done in the BIOS's event table. Neither touches the state that the game saves, apart from the position.
- **Bytes changed:** the card gained one save, copied as `001-first-save`. Results:
  - Its filename is `BASLUS-00958GS2-1`. It takes 2 blocks, 16,384 bytes. The second block isn't a copy of the first: from 0x21E4 on, every byte is 0.
  - The title reads SUIKODEN2, (1), LV2, and 0:44:10, in full-width characters.
  - 0x200 holds `3B 3C 3D`, ABC in the guide's letters, and the save menu showed level 2, Ryube, and 0:44:10, with ABC, Gengen, and Tuta in the party. The fields from 0x209 to 0x21B hold these values.
- **Conclusion:** one save takes two blocks, and the header holds what the menu shows (status: hypothesized).

## E001: Identify the disc

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** the disc image to be used in every experiment.
- **Change:** none. [`identify-disc`](../../docs/tooling.md#identify-a-disc-image) read the image, and its CRC-32 was then searched on [Redump](https://redump.info/).
- **Bytes changed:** none; this is an identification, not a pair. Results:
  - The image is 513,907,296 bytes: 218,498 raw sectors of 2,352 bytes, Mode 2.
  - CRC-32 `7fbe0579`, MD5 `d0e75f47e4b2451339a5f13ad821ca5d`, SHA-1 `123ad3a15b3f634afd2ba0144405f9d156417907`.
  - `SYSTEM.CNF` boots `cdrom:\SLUS_009.58;1`. The volume identifier is empty.
  - The search opened [disc 148](https://redump.info/disc/148), Suikoden II, USA. Its size and checksums match the image.
- **Conclusion:** the image is the North American release, as Redump disc 148 records it (status: verified).
