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

## E013: Open the castle's programs from edited saves

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made saves that start in the headquarters. Area 30 (0x1C12), with `area_slot` 1 and the position 264, 322, starts below Barbara, who keeps the storehouse. Area 31, with `area_slot` 0, starts at 384, 394 below Luc and the stone tablet, or at 560, 746 below Viki. The bytes at 0x1FE3 to 0x205C held one value for all characters, `06` where nothing else is said. In RAM, Barbara's or Viki's entry in the table of programs at 0x800EB590 was replaced for some runs, so that talking to them opened another program.
- **Bytes changed:** the edits above, and these. Results:
  - Recruitment, in area 30: Barbara stood there with `06` and `02`, and not with `00`, `01`, `04`, `0C`, or `14`.
  - Recruitment, on the stone tablet: `06` showed the names, and `02` showed the stars without names. `07`, `0E`, `16`, `26`, and `46` looked like `06`. With `86`, names and stars were dark, and Boris stood in Ridley's place. One star, Tenman, showed no name for any value.
  - Storehouse: 60 different items at 0x1B4F showed as six pages of ten in "Withdraw". Two items that were deposited moved from the bag to the list, and the program sorted it.
  - Bath: items `0340 0140 0240 0440 0540 0640 0740 0840` at 0x1BC7 showed as eight vases and urns, four on each side. 0x1BE8 0, 1, 2, and 3 showed four baths: barrels, wood, marble, and one with plants. In the code, bit 0x08 is set once the byte at 0x1BEA reaches 21, and makes a fifth bath available. 0x1BEA counts up to 255.
  - Library: 0x1C0A as a 16-bit number showed one book for each of its low 12 bits. Bit 0 is the Antique List, bit 1 Seeker of Sindar, and bit 9 the Vegetable List. The code sets bit N - 1 when the bag holds the Old Book, volume N.
  - Guardian Deity: with 0x1C0C and 0x1C0D `01 02`, the only plan for the head was Dragon. With `84 21`, it was Turtle, in the third row. In the code, the four plans for the head are the low half of 0x1C0C, those for the body its high half, and those for the legs and the tail the halves of 0x1C0D. The program sets bit 2 of the head's, body's, and tail's each time it opens. When the statue is built, it writes the four choices to 0x1C0E, two bits each from the top, and 1 to 0x1C0F.
  - Teleport: Viki's list held "Army Post Remains", with the first save's bytes. With `80` in all bytes from 0x2062 on, it held the towns, and with `40` in all, none. The program set 0x40 in 12 of the bytes. The code that enters an area sets 0x80 in the byte at 0x2062 plus byte 1 of the area's record in the main program's table. In the first save, the bytes for 0, 3, and 5 were set: Tenzan Pass, the Mercenary Fortress, and Ryube.
  - 0x1BD7 to 0x1BE6 is read by the routine that counts items everywhere. No program was found that shows or fills it.
- **Conclusion:** bit 0x02 puts a character in the castle, 0x04 puts the name on the tablet, and 0x80 marks the character as dead (status: verified). The storehouse, the bath's items and style, the books, the plans, and the places that Viki lists are at these offsets (status: verified). What was only read in code is hypothesized.

## E012: Show every name and letter in a message

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` put another name in each name slot, on the card `e012-names`: `Hero` at 0x1A12, `Other` at 0x1A1B, `Mac` at 0x1A96, `Castle` at 0x1A9F, `Old` at 0x1AA8, `Army` at 0x1AB1, and, 19 bytes apart from 0x1A24, `La`, `Lb`, `Lcabcdefghijklmn`, `Ld`, `Le`, and `Lf`. In RAM, the innkeeper's message in Ryube was then replaced with one that holds the text code 05 and each number from 00 to 0D, and with messages that hold every byte from 0x10 to 0xFF. The programs that enter names were read, and every readable message on the disc was searched for the codes.
- **Bytes changed:** the edits above. Results:
  - The message showed, for 05 00 to 05 02, `Hero`, `Castle`, and `Army`; for 05 03, 210; for 05 04 to 05 09, `La` to `Lf` in the order of their addresses, with all 16 letters of the third; for 05 0A to 05 0D, `Mac`, `Old`, `H`, and `Other`.
  - The letters and signs are those in [Names](save-layout.md#names).
  - `VB03`, `VB14`, `VE01`, `VE10`, `VE13`, `VE16`, and `VK24` hold a window that enters a name of up to 8 letters into 0x1A1B, 0x1AB1, 0x1A24, 0x1A37, or 0x1A9F. After the name at 0x1A24, it sets bit 0x01 of 0x2197 when the name is the hero's own. After 0x1A37, it sets bit 0x02 for `Beth`, 0x04 for `Nanami`, and 0x08 for any other name. After 0x1AB1, it sets 0x02 for `Orange`, and 0x04 for any other.
  - `VE01`, `VE10`, `VE13`, and `VE16` copy the first 19 bytes of one of three ready names, which start with a quotation mark, to 0x1A4A: `Bluto`, `Blue Thunder`, or `Sturtheim Reinbach III`.
  - `VE10` and `VE13` have a second window that enters three names one after another, at 0x1A5D, 0x1A70, and 0x1A83.
  - In readable messages, 05 04 and 05 05 stand where people in Greenhill call the hero and Nanami, and 05 0B where the castle gets the name of Suikoden's castle. No readable message uses 05 07 to 05 09, or 05 0D.
- **Conclusion:** the save holds the names at these places, and messages show them (status: verified). `unknown_1a70`, as the spec called it, is two more names of 19 bytes. What the game asks for at 0x1A1B and from 0x1A5D wasn't seen.

## E011: Win a battle

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` put the hero in North Sparrow Pass, with zone 1, area 7, and screen 1, at level 50, with 999 HP and every stat at 200. The party of three walked until six KillerBees attacked, and won in two rounds of "Auto". The state in RAM was compared from before and after.
- **Bytes changed:** the edits above. After the battle, apart from the play time:
  - The hero's experience rose by 5, Gengen's by 150, and Tuta's by 333, as the screen showed. Gengen's and Tuta's HP fell to the values on the screen. Money rose by 75.
  - 0xA86, at 0x22 of the hero's record, rose from 2 to 4. 0xE52, the same place in Gengen's, rose from 0 to 1. Tuta's stayed.
  - A copy of the save at the pass's exit, screen 0, walked out onto the world map. There, 0x1C10 held 12, 0x1C12 held 1, and 0x1C1C held 2.
- **Conclusion:** the number at 0x22 rises when a character defeats enemies (status: hypothesized). Three of the six enemies counted for nobody, and why isn't known.

## E010: Load junk in the frames, window sets, and save in the game

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` put seven edited copies on one card, `e009-header`. The first six were loaded, and the second was then saved in the game at the inn. The seventh's load menu wasn't read:
  1. `A5` in every byte from 0x0 to 0x1FF, and at 0x214 and 0x215. 0x212 and 0x163D `31 33`.
  1. 0x20C and 0x1637 `01 52 50 16`, a party with the guide's ID of Suikoden's hero. 0x21C `3E 3F 40 00`, DEF, and 0x1A96 `3F 40 41 00`, EFG. 0x2012, and 0x202D to 0x2030, `07`: the recruitment of the IDs 0x30 and 0x4B to 0x4E.
  1. 0x1C2B `03`, and 0x1C2A `02`.
  1. 0x1C2D `03`.
  1. 0x1C2C, 0x1C33, and 0x1C34 `05`, and 0x1C2F `03`.
  1. 0x1C2E `01`, and 0x1C2B `01`.
  1. 0x20C `01 02 03 04 05 0B`.
- **Bytes changed:** the edits above. Results:
  - Save 1 showed the same fields in the load menu as the original, and loaded. After loading, RAM held a new address at 0x165A, for the first of the two in the convoy, and 0 at 0x165E.
  - In save 2, the load menu showed DEF as the second party member, and the game's menu showed EFG.
  - Saves 3 and 6 showed other window frames, each its own, and save 6 a window that isn't transparent. Save 4 showed green windows with the usual frame. Save 5 looked like the original, and the state in RAM kept its edits.
  - At the inn, four people cost 280 potch. The new save, on the card in slot 2, had other icons and another palette than the original's. 0x1AC6 held 280 instead of 210. 0x1C33 went from 0 to 1. 0x1FA6 held 44, as after loading. The number at 0x1F50 went from 1 to 2.
- **Conclusion:** the game ignores the title frame, the icons, and 0x214 when it loads. It writes the second set of icons when those five characters are recruited. 0x21C is the name in the load menu, and 0x1A96 the name in the game. 0x1C2B, 0x1C2D, and 0x1C2E pick how windows look (status: verified). 0x1C33 is the card slot of the last save (status: hypothesized).

## E009: Load two places, escape from a cave, and change the settings

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` put seven edited copies on one card, `e008-place`:
  1. Zone 3, area 5, screen 0, and position 136 and 272, with two Escape Talismans in the bag.
  1. The same, with 0x1C1E `01`.
  1. Zone 1, area 10, screen 0, and 0x1C1C `01`.
  1. The same as 3, with 0x1C1C `00`.
  1. Six party members. Its settings were changed in the game's menu.
  1. The original's place.
  1. The original's place, with 0x214 `11 22`.
  Each also had its own pair at 0x20A and 0x20B: 3/5, 10/0, 9/1, 2/1, 0/9, 6/2, and 5/4.
- **Bytes changed:** the edits above. Results:
  - The load menu named the areas Cave of the Wind, Headquarters, L'Renouille, Muse, Tenzan Pass, Crom, and Banner. The load program's own table gives the same names for those pairs.
  - Save 1 put the hero in the Cave of the Wind. On arrival, the state from 0x1C11 to 0x1C23 held zone 3, area 5, screen 0, and 20 and 23. Using a talisman moved the hero to 160 and 184, which is 8 times 20 and 23.
  - With 1, 4, 1, 57, and 35 written over those five fields in RAM, a talisman took the hero to zone 1, area 4, screen 1, at 456 and 280: the inn in Ryube.
  - In save 2, the menu didn't let the player use the talisman.
  - Save 3 loaded area 10's file. Save 4 stopped the game.
  - In save 5, each setting changed one byte: the message speed from "Normal" to "Fast" 0x1C2A from 1 to 0; the window to "Not Transparent" 0x1C2E to 1; "Mono" 0x1C30 to 1; and the volumes of the music and the sound effects, one and two steps lower, 0x1C31 from 7 to 6 and 0x1C32 from 7 to 5.
- **Conclusion:** the zone, the area, and the screen take one byte each, and the byte after each of them, with 0x1C20 and 0x1C22, is the place where an escape leads. Bit 0 of 0x1C1E forbids escapes. The five settings are where they changed (status: verified).

## E008: Load the rest of a character record, and split E005's edits

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` put seven edited copies on one card, `e007-record`:
  1. The hero's level 50, 0xA78 `01 05 03 07`, 0xA7C `08 10 28`, and 0xA7F `02 07 3C 10 46 10`.
  1. 0xA85 `11`, 0x163F `11 22 33`, and 0x1C14 `11 22`.
  1. 0x1C1C `01`.
  1. 0x1C1C `03`.
  1. 0xA86 `22 33`, and seven bytes `11` from 0x1C1D.
  1. The escape fields of E009, in an area that doesn't use them.
  1. 0x1C1C `11`.
- **Bytes changed:** the edits above. Results:
  - Save 1: the Rune page showed Wind on the head, Water on the right hand, and Earth on the left. The Equipment page showed Silver Hat, Brass Armor, Kite Shield, 7 Mega Medicines, Necklace, and Gold Emblem. These are the guide's names for the IDs.
  - Saves 2, 5, and 6 loaded like the original, and RAM kept their edits.
  - Saves 3, 4, and 7 stopped the game with a CPU exception.
  - The main program holds a table with 16 bytes for each zone and area. For all 233 area files, byte 2 of the entry is 0 when the file is for 0x8010DC50 and 1 when it's for 0x8015DC50 (E006). The code copies that byte to 0x1C1C when the place changes. Ryube's file is for 0x8010DC50.
- **Conclusion:** the runes, the equipment, and the three items are where the guide says. 0x1C1C is the address slot of the area's file, and its value stopped the game in E005. 0xA85, 0x163F to 0x1641, 0x1C14, 0x1C15, and 0x1C1D aren't used (status: verified).

## E007: Read the code that uses the open blocks

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** the disc's program files, and the RAM dump of E002.
- **Change:** none. `find-code` listed the uses of every open block, and the routines behind some of them were read.
- **Bytes changed:** none. Results:
  - `recruitment`: one routine, at 0x80072844, tests and sets its bits. Joining sets 0x04 and 0x02 and clears 0x08. Leaving sets 0x08 and 0x10 and clears 0x04 and 0x02. One operation sets 0x20 and 0x10 and clears 0x02, and another undoes it. One sets 0x80 and 0x10 and clears 0x02. One sets only 0x01. When ID 0x31, 0x32, or 0x48 joins, the routine also stores the ID at 0x1F9A, or at 0x1F9B when 0x1F9A is taken.
  - The same routine uses 0x1636 as one bit for each of the 8 party and convoy places.
  - `SAVE1.BIN` picks the second set of icons when bit 0x04 is set for the IDs 0x30 and 0x4B to 0x4E.
  - The text code replaces codes in messages with the names at 0x1A12, 0x1A1B, 0x1A96, 0x1A9F, 0x1AA8, and 0x1AB1, with one of the names 19 bytes apart at 0x1A24, 0x1A37, 0x1A4A, and 0x1A5D, and with the number at 0x1AC6. Another code shows only the first letter of the hero's name.
  - The load code copies the hours and minutes of the load menu's fields to 0x1FA4 and 0x1FA6.
  - The battle's program adds 1 to the number at 0x22 of a character's record, up to 65,534, for enemies whose own record names that character.
  - Scripts compare the numbers at 0x1F44 + 4 * N with a time in hours, minutes, and seconds.
  - The rest of the uses, by the program that has them: 0x29A and 0x2AA in the army battles and `TEAMCHG`; 0x1ACA to 0x1AF1 in castle areas; 0x1B04 to 0x1B4E in `MEYASU` and `TANTEI`; 0x1BC7 in many programs, as a second list of items after the storehouse; 0x1BE8 to 0x1BEB in `FURO`; 0x1BEC to 0x1BF7 in `REST`; 0x1BF8 to 0x1C05 in six areas; 0x1C05 and 0x1FC8 in `FISHING`; 0x1C0A in `BOOK`; 0x1C0C to 0x1C0F in `SHUGO`; 0x1F6C to 0x1F71 in castle areas and `TANTEI`; 0x1FA8 in `MEYASU`; and 0x1FD8 to 0x1FDB in `MOGURA`.
- **Conclusion:** these are predictions for the experiments that follow (status: hypothesized).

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
