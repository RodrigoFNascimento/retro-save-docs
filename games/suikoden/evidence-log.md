# Evidence log: Suikoden

This log records every experiment on this game's save. The spec and write-up cite entries by ID. For the entry format, see [Methodology](../../docs/methodology.md#evidence-log-format).

Add entries newest first, in this form:

```markdown
## E001: SHORT_TITLE

- **Date:** YYYY-MM-DD
- **Release:** RELEASE
- **Starting point:** SAVE_OR_SAVE_STATE
- **Change:** CHANGE_MADE
- **Bytes changed:** OFFSET: OLD_VALUE → NEW_VALUE
- **Conclusion:** CONCLUSION (status: verified | hypothesized | unknown)
```

Replace the following placeholders:

- `SHORT_TITLE`: a few words naming the experiment, such as "Spend 100 potch".
- `RELEASE`: the release used, as listed in the game's README.
- `SAVE_OR_SAVE_STATE`: the labeled save or save state the experiment started from.
- `CHANGE_MADE`: the single change made in the game, or the bytes edited.
- `OFFSET`, `OLD_VALUE`, `NEW_VALUE`: one line for each changed byte or range, in hexadecimal.
- `CONCLUSION`: what the change shows, and the status it supports.

## E016: Run the event where a character is gone for good

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, with Pahn, character 6, in the party. His record holds three items: 0x0A, 0x02, and 0x20. The code at 0x80133184 clears bit 0 of a recruitment byte, sets bit 1, and moves the character's items. Script command 0x20 calls it when its first argument is 0xFE, which happens in two events: `VB7D:0:5` for Pahn and `VD5:1:0` for Gremio.
- **Change:** card `e016-dies`: zone 1, area 0x29, screen 0, position 0x17, 0x17, flags 0x435 bit 7 and 0x436 bit 1 set, and Pahn's recruitment byte 0x1D7E set to 1. It was loaded in PCSX-Redux, and the event `VB7D:0:5` was paged through with [`probe-save`](../../docs/tooling.md#watch-the-save-in-ram).
- **Bytes changed:** in one step, at the end of the event: 0x1D7E from 1 to 2. The vault's counts 0x316, 0x31E, and 0x334, for items 0x02, 0x0A, and 0x20, from 0 to 1. Pahn's item count, 0x5D7, from 3 to 0. Party size from 5 to 4, and his entry in the list at 0x28C from 6 to 0xFF. The event also moved the party: 0x284 went from 0x29 to 0x83.
- **Conclusion:** bit 1 of a recruitment byte marks a character who is gone for good, and their items go to the vault (status: verified for Pahn). Script command 0x45 with 0xFF only flips bit 0, for characters who leave for a time, and recruiting a character whose bit 1 is set clears the byte before it sets bit 0; both come from the code at 0x801396E0 (status: hypothesized). What bit 7 of the area byte means isn't known.

## E015: Find the party's items, the settings, and the display bytes at the end

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, and a RAM dump of PCSX-Redux with the item menu open.
- **Change:** the dump was searched for every instruction that uses the state's pointer, at 0x8017DB24, and the offsets were listed. Two cards were then built with [`build-card`](../../docs/tooling.md#build-a-card-of-edited-saves), and loaded in PCSX-Redux: `e015-party-items`, with `07 8E 90 91 92 93 95 96` from 0x2A4, and `e015-setup`, with `02 01 01` from 0x1E14.
- **Bytes changed:** results:
  - **Party items.** The item menu's "Party item" list, empty in the original, showed seven names: Killer, Spark, Hazy, Gale, Sunbeam, Fortune, and Prosperity crystal. The code at 0x800CA510 adds an ID at 0x2A5 plus the count, only while the count is below 7, and the code at 0x800CA560 removes one and moves the later ones up.
  - **Settings.** The setup menu showed Slow, Opaque, and Mono, where the original shows Normal, Transparent, and Stereo. Choosing Normal in the menu changed 0x1E14 from 2 to 1. Fast wasn't loaded; by the order of the menu, it is 0.
  - **Display bytes.** 0x1E54 to 0x1F6E hold a brightness that went from 0x04 to 0x40 when the menu opened, and 0x80 while the room showed, in steps of 0x28 bytes. The code near 0x800CA118 writes them from 0x1FE3, only when 0x1FE2 isn't 0. 0x1E20 to 0x1E4F hold RAM addresses in the first save, such as `00 A0 19 80`.
- **Conclusion:** the party's items are a count at 0x2A4 and up to seven IDs from 0x2A5. 0x1E14, 0x1E15, and 0x1E16 are the message speed, window, and sound settings (status: verified). The bytes from 0x1E20 to 0x1FE3 are pointers and screen-fade state that the copy of RAM carries along. 0x1FE2 says whether a fade is running, which explains the one byte that differed in E003 (status: hypothesized, from the code and from watching RAM).

## E014: Open the castle vault with known item counts

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`. The disc's file `AZUKARI.BIN` holds the text of a vault's menu, and its code reads the byte at save offset 0x314 plus an item's ID.
- **Change:** card `e014-vault`: area 0x21 of zone 1, screen 0, position 0x2D, 0x30, castle level 1, 0x1DCD, the recruitment byte of character 0x55, set to 1, and the 178 item bytes set to 1 to 9 in turn. It was loaded in PCSX-Redux, and RAM was compared after each press.
- **Bytes changed:** results:
  - Character 0x55, Rock, stood in the castle and opened the vault. Its "Withdraw" list had 36 pages of 5 items, which fits 178. Pages 1 to 3 showed 15 items in ID order, with the counts written: Bandanna 1, Headband 2, Pointed hat 3, and so on.
  - Withdrawing Bandanna: 0x315 from 1 to 0, the hero's item count from 5 to 6, and ID 1 in his sixth slot. Withdrawing Headband did the same with 0x316, from 2 to 1.
  - Dropping the hero's Medicine, a slot with quantity 6: 0x32D from 7 to 8, and his item count from 5 to 4.
- **Conclusion:** 0x315 to 0x3C6 count the items in the castle's vault, by ID (status: verified). A stack of six Medicine counts as one. Pages 4 to 36 weren't read. Character 0x55 stood there with a recruitment byte of 1.

## E013: Save after loading an edited play time

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`.
- **Change:** card `e013-time`: the header's play time at 0x20C set to 5:07, 1,105,200 frames, and 0x1E10 to 2:03, 442,800 frames. It was loaded in PCSX-Redux, and the game was saved over it at the inn's desk.
- **Bytes changed:** the save menu showed 5:07 before the save and 2:03 after it. In the new save, 0x20C and 0x1E10 both hold 445,189, which is 2,389 frames more than the edited 0x1E10. The checksum changed, and the second copy equals the first. Also changed, by the load alone: 0x28D, 0x290, 0x293, and 0x296, from `08 6C 06 01 02 FF 00 04 02 03 01 FF` at 0x28C to `08 02 06 01 6C FF 00 01 02 03 04 FF`, which name the same five characters in the same order. 0x1E3C and 0x1E40 went from 2 to 0, and 0x1FF4 to 0x1FF7 from `02 02 02 16` to 0.
- **Conclusion:** 0x1E10 is the play time that the game counts on from. A save writes it to 0x1E10 and to the header (status: verified). When it loads a save, the game sorts the list of characters at 0x28C.

## E012: Run a story event, a chest, and a recruitment

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, and three events from the list of E011, chosen because the trigger's conditions fit in an edited save.
- **Change:** each card holds the save edited in place with `build-card`, and was loaded in PCSX-Redux with [`load-card`](../../docs/tooling.md#load-a-card-into-pcsx-redux). RAM from 0x801B8000 was compared with the card after each press:

  | Card | Event | Edits |
  | --- | --- | --- |
  | `e012-a-story` | `VA1:2:2` | Screen 2, position 0x13, 0x21, flag 0x414 bit 7 cleared |
  | `e012-b-chest` | `VA7:1:2` | Area 6, screen 1, position 0x34, 0x0E |
  | `e012-c4-recruit` | `VB8:1:1` | Zone 1, area 0x2A, screen 1, position 0x17, 0x17, flags 0x439 bit 2 and 0x441 bit 5 set |
  | `e012-d-control` | `VB8:1:1` | As above, with flag 0x439 bit 1 set too |

- **Bytes changed:** apart from the sorted list of characters (E013), and 0x2B4 and 0x2B5, which change whenever text shows:
  - **Story:** the event started by itself. 0x414 went from 0x78 to 0xF8, and Ted joined: party size 5 to 6, and the sixth place filled. He was in the party already, and the game didn't stop a second one. The event didn't start again.
  - **Chest:** facing up from two units below it, one press showed "Boots acquired!". 0x4BE went from 0 to 1, the hero's item count from 5 to 6, and his sixth slot got item 0x1C.
  - **Recruitment:** the event started by itself, and announced that three characters join. 0x439 went from 0x04 to 0x06. The recruitment bytes of characters 0x0B, 0x29, and 0x2B, at 0x1D83, 0x1DA1, and 0x1DA3, went from 0 to 1, and their records rose to levels 40, 36, and 37. The event's command 0x4B names 0x27, 0x23, and 0x24 for them. Each record started at level 1, so the command adds that many levels.
  - **Control:** the room was empty, no event started, and nothing changed.
- **Areas:** the first three recruitment cards loaded other places, because the area byte isn't the number in the file's name. The game's table at 0x8016F67C points at a list of area files for each of 12 zones; the README gives it. `VB8` is area 0x2A of zone 1.
- **Conclusion:** the flags at 0x414 bit 7, 0x439 bit 1, and 0x4BE bit 0 do what the scripts say, the triggers test them as `suikoden-events` lists them, and recruiting a character sets bit 0 of their byte (status: verified for these). The rest of the list comes from the same commands, but wasn't run (status: hypothesized).

## E011: List every flag and recruitment from the disc's event scripts

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** the disc image, RAM dump `001-first-save`, and the RAM of save states 001 to 007.
- **Change:** none. The handlers of the script commands were read in the dump, and [`suikoden-events`](../../docs/tooling.md#list-what-suikodens-event-scripts-do) was written from them.
- **Bytes changed:** none. Results:
  - **Commands.** E010's two tables are parts of one, at 0x80171718, of 82 entries. A command byte is an index into it. 0x09 sets flags and 0x29 clears them, each with a byte number and a mask; 0x16 sets bits from save offset 0x504; 0x45 recruits a character by number; 0x1F and 0x20 add a character to the party and remove one; 0x49 gives an item; and 0xFD ends a script. Command 0x3D runs a function in the area file. Those functions ran in a CPU emulator to count the script bytes that each reads.
  - **Area files.** An area's file is loaded at 0x80010000. Its first word points at a header, whose third word points at a table of screens, 0x10 bytes each: the address of the screen's events, and their count. An event is 0x18 bytes. Its word at 0x10 points at a trigger, a list of conditions that ends with 6, and its word at 0x14 at a script. Conditions test flags, recruitment, the party, items, money, and a random number. Condition 0x14 compares the byte at save offset 0x2B8, the castle level that the HUD names.
  - **Decoding.** 86 area files hold 4,714 event records. 4,713 decode to their end with only known commands, and the other one has zeros for its trigger and script. In three places, a jump lands inside another command's arguments, and their results may be wrong.
  - **Flags.** The scripts and triggers name 672 flags, in 101 bytes from 0x414 to 0x4FE. 136 belong to objects such as chests, 128 of them with an item. 48 are set and never tested by a trigger or a script. Four more bits, in 0x504 and 0x509, are set by command 0x16.
  - **Recruitment.** Characters 0x00 to 0x6B, 108 of them, have a recruiting command. File `VAAD` recruits all 108 in one script, which may be a test. 104 are recruited elsewhere too. Numbers 0x6C and 0x6D only join and leave the party.
  - **Check against the saves.** The eight RAM dumps hold up to 12 set flags. All of them are flags that a script sets. Every bit that turned on between two states is set by an event of area `VA1`, the area that every state is in. For example, 0x414 bit 7, new in state 002, is set only by event 2 of screen 2, where that state stands.
- **Conclusion:** the list of flags comes from the disc, and the saves agree with it. What each flag means isn't described yet, and no event was run to test one (status: hypothesized). The conditions that hide or show a screen's people weren't read, nor were the files of the army battles, which may change recruitment by themselves. Three files of folder `15_AREA.Z`, `VZ7`, `VZ8`, and `VZV`, have a header with no maps, and weren't read either.

## E010: Find the code that changes flags and recruitment

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** RAM dump `001-first-save`, and the disc image.
- **Change:** none. The dump was searched for instructions that use the state's pointer with the offsets of the flags, 0x190 from RAM 0x801B8000, and of the recruitment bytes, 0x1AF4 from it.
- **Bytes changed:** none. Results:
  - **Flags.** The code at 0x8013CB74 reads two bytes from a script, a byte number and a mask, and clears those bits in the byte at save offset 0x414 plus the byte number. The code from 0x8013CBBC reads the same byte range. Code at 0x8013BB28 sets bits by the same kind of pair, and code near 0x8013733C tests a flag.
  - **Commands.** The addresses of these handlers sit in two tables, of 35 entries at 0x80171728 and 41 at 0x801717BC. (E011 shows that these are parts of one table.) The current script's position was 0x8004DD62, and the 32 bytes there are on the disc, uncompressed, at sector 50,598.
  - **Recruitment.** Two routines, at 0x800C4F14 and 0x801395AC, count the bytes from 0x1D78 that have bit 0 set and bit 1 clear, over 0x6C, 108, bytes. Handlers in both tables, at 0x80139E94 and 0x801396E0, write these bytes.
  - **Item bytes.** The routine near 0x80133230 flips bit 0 and sets bit 1 of a character's recruitment byte, then goes through that character's items and, for those that pass a check, adds 1 to the byte at save offset 0x314 plus the item's ID.
- **Conclusion:** the story's flags are named in scripts that can be read from the disc. Recruitment is 108 bytes of bits, not a single value: a character counts when bit 0 is set and bit 1 isn't, which fits the 9 for recruited and 10 for dead that the remaster uses. The routine near 0x80133230 looks like the one for a character who leaves or dies, and the 178 item bytes would then be a store that takes their items. All of this comes from reading code, and no run has tested it (status: hypothesized).

## E009: Load edited saves to test the item list, the place, and money's size

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, saved at an inn's desk on screen 3 of area 0, at position 0x18, 0x20.
- **Change:** three edited copies of the save, with both copies and both checksums changed, were added to the card beside the original. The card is `030-item-list-test`. Each was loaded in a game started from the disc.
- **Bytes changed:** by header level:
  - **21:** the 178 item bytes from 0x315, each set to a count from 1 to 9. The item menu's "Party item" list was empty.
  - **22:** the header's 0x209 from 0 to 9 and 0x20A from 0 to 4. The load menu showed Toran instead of Gregmin. The save still loaded in the inn. The position at 0x288 and 0x28A was set to 0x17 and 0x2C, with the screen left at 3: the hero stood by the inn's door instead of at the desk. Money was set to 23,456,789, or `15 EC 65 01`, and the menu showed 3456789. The hero's record offset 0x44 went from 1 to 2: his weapon became an Axe, level 1, and his ATK went from 18 to 22.
  - **23:** 0x285 from 3 to 2, with the position left alone. The hero stood in the room that save 14 of E007 showed, but farther right.
- **Conclusion:** 0x285 is the screen, and 0x288 and 0x28A are the position. The header's 0x209 and 0x20A choose the place name in the load menu, and don't move the hero. Money is 4 bytes, because the menu showed the last seven digits of the whole value. Record offset 0x44 is the weapon type. The 178 item bytes aren't the "Party item" list; what they are stays open (status: verified, except for the item bytes).

## E008: Compare the bytes from 0x414 across the save states

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** save states `001-no-party` to `007-before-first-save`, made in story order.
- **Change:** none by editing. The RAM of each state was read at the addresses that E003 gives.
- **Bytes changed:** at save offsets 0x410 to 0x437, only these:
  - 0x414 and 0x415: `78 02` in state 001, `F8 03` in 002, `F8 13` in 003, `F8 33` in 004 to 006, and `F8 73` in 007. The save holds `F8 73`. Each change only sets bits.
  - 0x428: 0 in states 001 and 002, `04` from state 003.
  - 0x437: 0 in states 001 and 002, `10` from state 003.
- **Conclusion:** bits here are set as the story goes on, and none was cleared, which is how event flags behave. Which event sets each bit isn't known (status: hypothesized).

## E007: Load edited saves to test the hero, the party, and the location

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`.
- **Change:** five edited copies of the save, with both copies and both checksums changed, were added to the card beside the original. The card is `015-basic-fields-test`. Each was loaded in a game started from the disc, and screenshots of the menus were compared with the values written.
- **Bytes changed:** by header level:
  - **11:** the header's name was set to Zed and the name at 0x1DF8 to Rob, and the header's play time to 5:07 and 0x1E10 to 2:03. Money was set to 765,432. In the hero's record: HP 123 of 321, magic uses 4, 3, 2, and 1, level 12, experience 345, the six stats 41 to 46 in order, weapon level 7, and rune 3. The item count went from 5 to 6, Medicine's quantity from 6 to 3, and a sixth slot got item 0x1A with quantity 2. The menus showed Rob and every one of these values: Water Rune, Medicine 3, and Antitoxin 2. The weapon's name changed from Wolf Fang Staff to Dragon Fang Staff. ATK became 73 and ARM 51, although neither was written. The load menu listed the save as Zed, with a play time of 5:07, so it reads both from the header.
  - **12:** party size 3 and formation `00 01 02 FF FF FF`. The menu showed Bob, Ted, and Pahn, in that order.
  - **13:** 0x28D from 0x6C, Ted, to 0x23. Viktor stood in Ted's place, with 26 of 26 HP, as in his record.
  - **14:** 0x285 from 3 to 2, and 0x288 to 0x28B set to `13 00 21 00`, the values in state `002-party-member-1-joined`. The hero stood in another room, not at the inn's desk.
  - **15:** area 4, screen 0, and world map zone 9, which the HUD lists as Toran Castle, with castle level 1, recruitment bytes 0x1D78 to 0x1DE3 all 1, and item bytes 0x315 to 0x3C6 all 5. The hero stood with two others at a waterside entrance blocked by a boulder. The screen was pale, and the game froze there. Nothing about recruitment or the item bytes could be read.
- **Conclusion:** the fields changed in saves 11 to 13 are where the published offsets put them. ATK and ARM changed although no byte was written for them, so the game computes them. 0x284 to 0x28B set the hero's place; save 14 changed the screen and the position together, so their separate parts aren't settled. Recruitment, the 178 item bytes, and the castle level stay untested (status: verified, for the hero's fields and the party).

## E006: Load edited saves to test the checksum

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, with 1,350 potch and the hero at level 1.
- **Change:** three edited copies of the save were added to the card as `BASLUS-00292GENSOU01` to `03`, beside the original. The card is `005-checksum-test`. Each copy got its own level in the header, at 0x208, to tell them apart in the load menu, and new money at 0x2A0. The game was started from the disc, without a save state, and each save was loaded in turn.
- **Bytes changed:** in each edited save, against the original:

  | Header level | Money, first copy | Money, second copy | Stored checksum | What the game did |
  | --- | --- | --- | --- | --- |
  | 1 (the original) | 1,350 | 1,350 | Correct | Loaded, 1350 potch |
  | 2 | 1,111 | 1,111 | Correct in both copies | Loaded, 1111 potch |
  | 3 | 2,222 | 2,222 | Left at the original's 0xBCA4, wrong in both copies | Refused: "Data damaged (press button)" |
  | 4 | 9,999 | 3,333 | The second copy's sum, stored in both copies | Loaded, 3333 potch |

  The load menu listed levels 1, 2, 3, and 4. In the game, the hero was at level 1 in every save that loaded.
- **Conclusion:** the game checks the sum that E004 describes, and refuses a save when both copies fail it. When only the first copy fails, it loads the second. The bytes at 0x2A0 are the money. The level at 0x208 is only for the load menu; it doesn't set the hero's level (status: verified).

## E005: Compare the first save with the menus and the earlier save states

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** save states `001-no-party` to `007-before-first-save`, screenshots of the menus just before the save, and card copy `004-first-save`.
- **Change:** none by editing. Between the states, characters joined and left, and money fell from 1,500 to 1,350. RAM was taken out of each state and read at the addresses that E003 gives.
- **Bytes changed:** the fields below, at save offsets:
  - Money, 0x2A0: `DC 05 00 00` (1,500) in states 001 to 006 → `46 05 00 00` (1,350) in state 007 and in the save. The menu shows 1350.
  - Party size, 0x287: 1, 2, 2, 2, 3, 4, 5 in the seven states. The save holds 5, and the menu shows five members.
  - 0x28C holds `08 6C 06 01 02 FF` in every state, whoever is in the party. By the HUD's character IDs, that is the hero, Ted, Pahn, Cleo, and Gremio.
  - 0x292 holds `00 04 FF FF FF FF` with no party and `00 04 02 03 01 FF` in the save. Read as indexes into the list at 0x28C, the save's bytes give the hero, Gremio, Pahn, Cleo, and Ted, the order that the menu shows.
  - Character records: the first five, from 0x518, match the menus for the hero, Gremio, Pahn, Cleo, and Ted. HP, magic uses, level, experience, the six stats, the weapon level, and the worn items all agree. Ted's weapon level, 3, is at record offset 0x45.
  - Item slots: the hero's five are `01 00 01 00`, `0A 00 02 00`, `20 00 04 00`, `1C 00 05 00`, and `19 00 00 06`: Bandanna, Tunic, Gloves, Boots, and Medicine 6. The third byte is the slot where the item is worn, 1 for the helmet, 2 for armor, and 4 and 5 for the two others, and 0 when it isn't worn.
  - Item IDs: each of the nine kinds of item seen has the ID that its place in the Save-editor.com thread's list gives, which is the item's save offset in that list less 0x314.
  - Recruitment, from 0x1D78: 0x70 bytes, all 0 in every state and in the save, although four others are in the party.
- **Conclusion:** the published offsets fit this release for money, the party, and the character records. The weapon fields follow the HUD and the thread's table for the hero, not the thread's general table. Being in the party doesn't set a recruitment byte at this point in the story. An edited save must confirm each field (status: hypothesized).

## E004: Find the checksum

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** the save of card copy `004-first-save`, and RAM dump `001-first-save`.
- **Change:** none. The code that writes save offset 0x210 was found in the dump, at 0x80129CA8, and the code that checks it at 0x8012C370. The sum they describe was then computed over the save.
- **Bytes changed:** none. Results:
  - The 2 bytes at 0x210 are `A4 BC`. With those 2 bytes set to 0, the sum of the bytes from 0x0 to 0x1FE3, modulo 0x10000, is 0xBCA4. The second copy, from 0x2000, gives the same.
  - The sum over all 0x2000 bytes is 0xBCC0, so the last 0x1C bytes aren't covered.
  - The code that checks a save computes the same sum over the first copy. When it doesn't match, the code computes the sum over the second copy and compares it with the first copy's stored checksum.
- **Conclusion:** the checksum is a 16-bit little-endian sum of the unsigned bytes 0x0 to 0x1FE3, with the checksum's own bytes counted as 0. The formula reproduces the one save seen so far. Loading edited saves must confirm that the game refuses a wrong one, and when it uses the second copy (status: hypothesized).

## E003: Match RAM to the first save

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** the game paused on "Saved (Press button)", after the save of E002.
- **Change:** none. RAM was read through DuckStation's GDB server as `001-first-save.bin`, and compared with the save at a distance of 0x1B7D7C.
- **Bytes changed:** from save offset 0x284 to 0x1FE3, one byte differs, at 0x1FE2. The save's code copies 0x1D60 bytes from RAM 0x801B8000 to save offset 0x284, which is exactly that range. The header before it, 0x200 to 0x211, isn't in RAM at that distance.
- **Conclusion:** the save holds an unchanged copy of the 0x1D60 bytes of RAM from 0x801B8000. An address in that range is 0x801B7D7C plus the save offset, as the published offsets suggested. Why 0x1FE2 differs is open (status: verified, for one save).

## E002: Isolate the first save

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** save state `007-before-first-save`, at an inn in Gregminster, on a card with no saves.
- **Change:** the game was saved to a new file. `watch-cards` copied the card as `004-first-save`. The three copies before it hold no save; they differ only in 12 bytes from card offset 0x1F80, outside the save blocks.
- **Bytes changed:** the card gained one save. Results:
  - The save's filename is `BASLUS-00292GENSOU00`. It takes 2 blocks, 16,384 bytes.
  - The second block is a copy of the first: no byte differs between save offsets 0x0 to 0x1FFF and 0x2000 to 0x3FFF.
  - The title is in full-width characters and reads SUIKODEN, then LV1.
  - After the title and icon frames, a header starts at 0x200. `2C 1F 12` is "Bob", the hero's name, in the character map that Suikoden-Bizhawk-HUD lists. 0x208 holds 1, the hero's level. 0x20C holds 39,790, which is 11 minutes and 3 seconds at 60 frames a second; the game showed 0:11.
- **Conclusion:** the save is 0x2000 bytes, stored twice. The header holds what the save menu shows: the name, the level, the place, and the play time (status: hypothesized).

## E001: Identify the disc

- **Date:** 2026-12-26
- **Release:** North America, Rev 1, SLUS-00292 (see the README)
- **Starting point:** the disc image to be used in every experiment.
- **Change:** none. [`identify-disc`](../../docs/tooling.md#identify-a-disc-image) read the image, and its CRC-32 was then searched on [Redump](https://redump.info/), which has moved there from redump.org.
- **Bytes changed:** none; this is an identification, not a pair. Results:
  - The image is 590,119,152 bytes: 250,901 raw sectors of 2,352 bytes, Mode 2.
  - CRC-32 `e0df06e0`, MD5 `0a5aaa5aaa7649b1cb48a900f1649c8c`, SHA-1 `409453aaedfb6bb7d5bb8a228cce5f04b7c35ee0`.
  - `SYSTEM.CNF` boots `cdrom:\SLUS_002.92;1`. The volume identifier is empty.
  - The search opened [disc 7712](https://redump.info/disc/7712), Suikoden (Rev 1), USA, serial SLUS-00292, one track. Its size, sector count, CRC-32, MD5, and SHA-1 all match the image.
  - A search for the serial lists one other disc, [disc 1234](https://redump.info/disc/1234), the first release. It has 250,908 sectors and CRC-32 `5cb74712`, so it doesn't match.
- **Conclusion:** the image is the North American Rev 1 release, as Redump disc 7712 records it (status: verified).
