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

## E042: Test the limits that only the code showed

- **Date:** 2027-01-02
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** limits and lists that earlier entries took from the code, or tested with one value only: the must-stay list (E018), the seventh party item (E015), the count for the castle's level (E032), and the prizes of the castle's games (E026, E036).
- **Change:** each was run at its edge, in the event that uses it. Money, leads, and best times were written in RAM while the game was open. Card `e038-a1` holds the saves for the castle's level, and cards `e026-c1`, `e026-k1`, and `e030-i1` start the three games.
- **Bytes changed:** results:
  - **The must-stay list.** In E018's event, choosing Cleo, who was on the list at 0x2AC, or the hero did nothing. Pahn and Gremio, who weren't on it, got the choice to leave, and left.
  - **Party items.** The routine at 0x800CA50C adds an item, for script command 0x4C. Called again and again from 5 items, it stopped at 7, and the bytes from 0x2AC stayed 0xFF.
  - **Castle level.** With flag 0x423 bit 1 set, one recruit more brought the count to 24, and the level stayed 1. With 0x6C and 0x6D set as well, 26 bytes in all, it stayed 1. With a count of 25, it went to 2.
  - **Coin game, 0x4B6 bit 6.** A win that ended 5,000 potch ahead set it, in 2 of 2 cases, and so did 5,099 and 5,100. Wins that ended 4,999 ahead left it off, in three runs.
  - **Dice game, 0x4D6 bit 1.** Leads of 4,999 left it off, in 2 of 2 cases. A lead of 5,000 set it, and so did leads of 5,999 to 7,000, in 8 of 8 cases.
  - **Card game, 0x4B7 bit 6.** Each of the four tables, for 5, 7, 10, and 15 pairs, was finished in less than its best time. Each set the flag, and wrote the new time to its own place at 0x1E18 only.
- **Conclusion:** the list, the limit of 7, the count without 0x6C and 0x6D, and the three prizes work as described (status: verified).

## E041: Test the condition bits, and what clears them

- **Date:** 2027-01-02
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** save `fight` of card `e028-a1` (E028). E028 tried bits 0 to 3 of the conditions, at 0x16 of a record.
- **Change:** each of bits 4 to 15 was written in RAM, alone, in the records of all five characters, and then in some of them. The menu was opened, the party walked, and a fight was fought. Then bits 0 and 1, and 1 HP, were written in the records of five party members and of character 0x23, who wasn't in the party, before a night at an inn, and before the event `VAD:9:8`.
- **Bytes changed:** results:
  - **Outside fights.** The menu showed nothing for bits 4 to 15, and walking didn't change them.
  - **Bits 4 and 7 to 15.** The fights went as usual, and the bits were clear afterward.
  - **Bit 5.** With it on all five, the fight was lost at once, and the game was over.
  - **Bit 6.** With it on all five, nobody acted, and the fight didn't end.
  - **Some characters only.** Those with bit 5 or bit 6 knelt at the start. The others won the fight, those who knelt still gained levels, and the bits were clear afterward.
  - **Rest.** A night at the inn set the conditions of the five party members from 3 to 0, and their HP to the maximum. Character 0x23 kept 3 and 1 HP. `VAD:9:8`, whose script has command 0x48, cleared the party's conditions too. Recruiting a character doesn't: three recruits kept 3.
- **Conclusion:** bits 5 and 6 keep a character from acting in a fight, and bits 4 and 7 to 15 do nothing (status: verified). Inns and script command 0x48 clear the conditions of the party only (status: verified). The line that the other bits do nothing was wrong for bits 5 and 6.

## E040: Put item 0xB3 in the vault

- **Date:** 2027-01-02
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** the event of E016, where the items of a character who is gone for good go to the vault, and a save in front of the vault. The layout called 0x3C7 unused, and the item list ended at 0xB2, but the castle's shops sell an item 0xB3 (E036).
- **Change:** the character held items 0x5A, 0xB2, and 0xB3 when the event ran. At the vault, the hero left an item 0xB3 there, with 0x3C7 at 3. Then the vault was opened with only 0x3C7 set, and with 0x3C6 at 2 and 0x3C7 at 1.
- **Bytes changed:**
  - **The event.** 0x36E, 0x3C6, and 0x3C7: 0 → 1 each.
  - **Leaving the item.** 0x3C7: 3 → 4.
  - **Taking items.** With only 0x3C7 set, the vault counted as empty. With both set, the list had only item 0xB2, and taking one changed 0x3C6 from 2 to 1.
- **Conclusion:** 0x3C7 is the vault's count of item 0xB3, and the vault never offers that item (status: verified). Every byte of the unused block after it, from 0x3C8, stays as E032 found it.

## E039: Read the names of the characters, items, runes, and weapons

- **Date:** 2027-01-02
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** RAM dump `001-first-save` for the tables of names, and save 5 of card `e028-a1` (E028) for the menu.
- **Change:** the lists of the spec were compared with the game's tables. Then each weapon type, weapon level, and rune was written in the hero's record, at 0x44, 0x45, and 0x4C, and the Strength screen was opened: all 79 types at levels 1, 5, 9, 12, and 16, ten of them at every level from 1 to 16, and runes 1 to 33.
- **Bytes changed:** none of the save's. Results:
  - **Characters.** The table at 0x80170588 and its index at 0x80170094 have a name for each ID from 0x00 to 0x6D except 0x08, the hero. All 109 match the list.
  - **Items.** The table at 0x80167658 has names for 0x01 to 0xB3. The 178 names of the list match, apart from punctuation. 0xB3 was missing from it: it's a second "Mathiu's letter".
  - **Runes.** The table at 0x8016A0E0 has 33 names. The screen showed the same ones.
  - **Weapons.** The table at 0x80165890 leads to 79 records of 0x58 bytes, with three names each. The byte at 0x54 of a record is a class, 1 to 10. Within a class, every type had the same attack, and was on the same one of its three names, at those five levels. All 237 names showed as the table has them. One type of each class was read at all 16 levels, and the second and the third name start at levels 5 and 12 for class 1, 7 and 13 for 2, 9 and 14 for 3, 5 and 11 for 4, 5 and 12 for 5, 8 and 16 for 6, 7 and 11 for 7, 4 and 10 for 8, 6 and 13 for 9, and 5 and 12 for 10.
- **Conclusion:** the lists of [characters, items, runes, and weapon types](save-layout.md#codes) are the game's own (status: verified). For the 69 types that weren't read at every level, the levels where the names start come from their class.

## E038: Measure every growth value at every level

- **Date:** 2027-01-02
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** save `fight` of card `e028-a1` (E028), on the world map, with the poison cleared and a fight started. RAM dump `001-first-save` for the code.
- **Change:** before each fight, the random seed and the five characters' level, experience, HP, six stats, and six growth bytes were written in RAM. Then the party won the fight on Free Will. A fight takes 1,000 experience for each level until less than that is left, so one fight gave up to 40 levels. 94 fights covered the growth values 0 to 14, from level 1 to 17, 18, or 19, from 19 to 59, and from 59 to 99, and single levels up to 14, 15, 19, 20, 59, 60, 79, and 80. 16 more covered 14 and 15, with lower stats.
- **Bytes changed:** the averages were written down first, from the routine at 0x800E9CC4 and its tables at 0x8016BEC8, for the stats, and 0x8016BE08, for HP:
  - **Averages.** Each gain is a table value divided by 256, plus a random part, rounded down. The random part is below 1 for a stat, and below 2 for HP. For each growth value and range, 530 to 1,200 stat gains and 87 to 200 HP gains agreed with the averages, and every total was within its limits, apart from the two cases below. For example, growth 4 gave 2.53, 1.70, and 0.54 a level, where the table says 2.52, 1.70, and 0.56.
  - **Limits.** The level reached picks the column. With growth 8, a stat rose by 4 or 5 on reaching level 19, by 2 or 3 on reaching 20 and 59, and by 1 on reaching 60. With 9 and 10, the first column ends at level 14 instead: growth 9 gave 6 or 7 on reaching 14, and 1 or 2 on reaching 15. HP always changes at 20 and 60.
  - **Growth 14.** The first prediction was wrong for the stats from 19 to 59: it said 0.55 a level, and the game gave 0.38. The prediction had missed the instruction after a branch, which sets the limit to 60. The 16 later fights agree with the corrected one: 0.37 up to level 59, 0.55 from 60 to 79, and 10.0 from 80.
  - **Caps.** A stat stops at 255: growth 14 took stats from 100 to 255 between levels 59 and 99, and growth 8 took them from 250 to 255. The level stops at 99, and the experience left over is lost.
  - **Growth 15.** It reads past the end of the tables, and the gains were those of the bytes that follow, 2.78, 2.36, and 1.9 for a stat.
  - **Values in the save.** In the card's save, the records of characters 0x02 and 0x23 have 13 and 9 for power. All other growth bytes are 0 to 8.
- **Conclusion:** the table of growth gains is right for 0 to 8, and has rows up to 14 (status: verified). The write-up's line that the first save has only values from 0 to 8 was wrong.

## E037: Run the roulette's event without its prize

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`. E036 ran `VB3:28:5` only with item 0x50 in the hero's pack, so nothing showed that 0x440 bit 0 stays off without it.
- **Change:** card `e030-r1` holds three saves in screen 28 of `VB3`, with 0x440 bit 0 clear. They differ only in the hero's first item slot, at 0x538, and its count, at 0x537. The first has item 0x50, the second has item 0x4F, and the third has no item. Then, with the third still running, the slot was written in RAM: first item 0x4F, then item 0x50. On card `e030-s1`, the third save alone, the same two items were written into the first slot of character 0x02, who is in the party, at 0x588, with the count at 0x587.
- **Bytes changed:** 0x440 bit 0 went on in the first save. It stayed off in the second and the third. In the running game, it stayed off for 3 seconds after 0x4F was written, and was on 3 seconds after 0x50 was. Character 0x02's slot gave the same two results.
- **Conclusion:** `VB3:28:5` sets 0x440 bit 0 only when the party carries item 0x50 (status: verified). The carrier can be the hero or another member.

## E036: Search again for what the first searches missed

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001), and the first release for the scripts
- **Starting point:** card copy `004-first-save`, all program files on the disc, and four flags that scripts test and nothing was found to set: 0x421 bit 4, 0x4D6 bit 1, 0x4D7 bit 1, and 0x4FE bit 0.
- **Change:** the search of E032, E033, and E035 followed only code that loads the pointer to the state just before it uses it. The new one traces each base register back, over the whole routine, to the pointer or to the address 0x801B8000 itself, which the area files build as a constant. It covers 346 program files. `suikoden-events` was corrected to read the whole table of screens. Then the uses that turned up ran in the game, on the cards `e030-h1`, `e030-i1`, `e030-n1`, `e030-n2`, `e030-o1`, `e030-u1`, and `e030-u2`.
- **Bytes changed:** results:
  - **The search.** 77 program files reach the state, not 20. Of the bytes called unused, only 0x30C to 0x313 have a use, with 0x2F4. No code reaches the others, except the copies between the save and RAM. The flags that the programs use are all on the list.
  - **0x2F4 to 0x313.** The bits are a list of 256 items, not 192. The castle's shops read them, in code of 12 area files: `VB5A1`, `VB5A2`, `VB5B1` to `VB5B3`, `VB5C1` to `VB5C4`, `VB5CG`, `VS1`, and `VAD`. With the bits of items 0x04, 0x19, 0x33, 0x39, 0x9B, 0xA0, and 0xB3 set, the item shop, `VB5A1:0:13`, offered 0x19, 0x39, 0x9B, 0xA0, and 0xB3, and the equipment shop, `VB5B1:0:16`, offered 0x04 and 0x33. With no bit set, each offered only item 0x01, and its bit went on. With the bit of 0xC8, an ID that no item has, the item shop froze the game. The items end at 0xB3, so no shop sets a bit past 0x30A.
  - **The screens.** The table of screens in `VB3` has an empty entry in the middle, and `suikoden-events` stopped there. It missed 21 entries, with 56 events. The other area files have no such gap. The disc has 4,770 event records, and 4,769 decode. The scripts name 682 flags, not 672. 145 of them belong to objects, 136 with an item. Both releases have the same events, apart from the three that E027 found.
  - **The missed events.** Nine chests, `VB3:12:4`, `VB3:13:5` to `VB3:13:7`, `VB3:17:2`, and `VB3:20:4` to `VB3:20:7`, set 0x4C1 bits 1 to 7 and 0x4C2 bits 0 and 1. `VB3:30:1`, where the party takes Kirinji, set 0x421 bit 4. `VB3:13:8` recruited character 0x55, and `VB3:20:8` recruited 0x27 and set 0x421 bit 3. With item 0x50 in the hero's pack, `VB3:28:5` set 0x440 bit 0. The item is the roulette's best prize, and `VB3:28:2` gives it only while the bit is clear.
  - **0x43F bit 6.** Three of the missed events run command 0x42 with 0x19. `VB3:20:8` took the bit from 0 to 1.
  - **0x4D6 bit 1.** The dice game's program, in `VB2` and `VB5B1`, sets it when the hero is ahead by 5,000 potch or more, compared with the money at 0x2A0. A win of 2,000 with 5,002 at hand and 0 at 0x2A0 set it. A win of 1,000 with the money unchanged at 0x2A0 didn't. With the bit set, `VB2:6:13` ran, where character 0x58 joins. With it clear, `VB2:6:14` ran instead.
  - **0x4FE bit 0.** With it set, `VB5C4:0:19` ran and cleared it. No script or program sets it.
  - **0x4D7 bit 1.** `VD1:1:2` ran with it clear, and not with it set. No script or program sets it.
  - **Leftover scripts.** `VA8`, `VB3`, and `VAD` hold scripts and conditions that no event points to. They name 0x4BF bit 4, 0x423 bit 0, and 0x430 bits 1 to 6, so the game never uses these bits.
- **Conclusion:** 699 flags are used, and the other 1,189 aren't (status: verified). 0x2F4 to 0x313 are the items that the castle's shops can offer (status: verified). Of the bytes that E032 called unused, 0x298 to 0x29D, 0x29F, 0x2B3, 0x2B6, 0x2BC to 0x2F3, 0x314, and those from 0x3C7 on still are (status: verified). This replaces what E032, E033, and E035 say about 0x2F4 to 0x313 and the count of flags.

## E035: Load every place, and the last untested values

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, the disc image, and the table of places in the write-up.
- **Change:** each of the table's 110 rows went into a save, with the zone and area in the state and in the load menu's copy, seven saves to a card. The load menu was opened on each card. The 42 rows that no event of E022 to E025 had loaded were loaded, and the first 2,048 bytes of RAM at 0x80010000 were compared with the area's file. Other saves held the values that the write-up said weren't tried. The cards are `e030-p1` to `e030-p17`, `e030-q1`, `e030-q2`, and `e030-y1`.
- **Bytes changed:** results:
- **Places.** For each of the 42 rows, the 2,048 bytes in RAM equaled the file that the table names. The two rows with `VB7` then froze, zone 1 area 0x06 and zone 9 area 0x06, with the first save's story state. In zone 9, areas 0x10, 0x15, 0x22, and 0x2A loaded the files of the same areas in zone 1.
  - **Names.** The program has two lists of names, at 0x80046164 and 0x800465C0, each a table of zones that leads to a table of areas. The first has the full names, and they match all 110 rows. The load menu shows the names of the second, such as "HQ", "Toran", and "Tigerwolf". For the areas without a name, it says "Data may be bad or load failed", or, for three of them, `VB7D`, `VI1`, and `VI2`, shows only the play time. The saves of all of them that were tried loaded.
  - **Position.** With 0x0118 at 0x288, and with 0x0120 at 0x28A, the hero stood at the same place as with 0x0018 and 0x0020. After 01 was written into both high bytes in RAM, a save at the inn held 00 there. The code reads the position as one byte and stores two.
  - **0x1E14.** With 0, the setup menu showed Fast.
  - **0x1E17.** With 3, rune 1 on the hero, and one use of each level, the rune menu listed three spells.
  - **0x2F4.** With all 192 bits set, the item shop of `VD1:2:3` offered its usual items and sold one. Breakpoints on the block logged only the routine that sets a bit, at 0x800D1C68. A search of every program file for code that reaches 0x2F4 found no other, and for 0x2B4 only code that writes it. A save at the inn kept every bit. E036 found code that reads the bits, in the castle's shops.
  - **0x440 bit 2.** With the bit set, walking out of the inn ran the call at 0x80131974, which plays sound 0x549, and cleared the bit. With it clear, the call didn't run. The routine that it calls, at 0x800C3104, is the one that plays the door's sound.
- **Conclusion:** the table of places is right in every row, and the values above are verified.

## E034: Test the values that no experiment had tried

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, and the nine `WAR_*.BIN` programs.
- **Change:** each save put the party next to what uses the value. Items, money, and rune pieces were then written into RAM, and the menus were used as a player would. The cards are `e030-v1`, `e030-wa1`, `e030-wb1`, and `e030-z1`. For the army battles, the variable that says what the battle does next was set in RAM to the step where a character falls, so that one fell in each battle. The game's own code then wrote the recruitment byte.
- **Bytes changed:** results:
  - **Books.** Hugo got volumes 1, 4, and 6, then 3, 4, and 7, then 5, 6, and 7, each time from none. 0x2B9 became 0x29, 0x4C, and 0x70. So volume N sets bit N - 1.
  - **Paints.** Ivanov got the red, green, and black paints, then the yellow and green, then the white and black. 0x2BB became 0x29, 0x0C, and 0x30. So the paints from item 0x63 on set the bits from 0 on.
  - **Windows.** With all four Window setting items, the menu lists five windows and eight colors. Each one was chosen: 0x1E00 became 0 to 4, and 0x1E01 became 0 to 7.
  - **Sounds.** The menu lists five sounds, not four: Normal, Voice, Animal, Wind, and Percussion. Each one was chosen: 0x1E02 became 0 to 4, in that order. The write-up had 3 as Percussion, and missed Wind.
  - **Rune pieces.** From `03 00 00 08 00 00` at 0x46, a wind piece gave `03 00 00 09 00 00`. With 9 there, the smith refused another. A thunder piece, after the warning, gave `04 00 00 00 01 00`.
  - **Money.** At 999,990, selling a ring for 4,250 left 999,999. At 999,998, winning a fight left 999,999.
  - **Shop.** `VD1:2:2` is a talk that asks for castle level 2, not the shop. The shop is `VD1:2:3`. It opened, and set the bits of items 0x04, 0x05, 0x11, 0x12, 0x1D, 0x32, and 0x33. The menu listed seven.
  - **Army battles.** The nine battles started with 0 to 8 at 0x1E44, in the order of E017. When a character fell, their byte went from 0x01 to 0x02, 0x12, 0x22, 0x32, 0x42, 0x52, 0x62, 0x72, and 0x82. So the number goes into bits 4 to 7, and battle 0 leaves them at 0.
  - **Bits 2 and 3.** No program sets bits 2 and 3 of a recruitment byte: joining sets bit 0, leaving flips bit 0, dying sets bit 1, and the battle's number goes from bit 4 up. With both bits set in the bytes of 22 recruited characters, three more joined and the castle rose to level 2, as with 0x01 in E018. With 21, it stayed at level 1. A save made at the inn with the bits set in all 110 bytes kept them.
  - **0x1E38.** It points to a record of the region, and the word at 8 in it to a list of enemy groups: how many there are, then a pointer to each. With all nine pointers replaced by the second, the fifth, and the eighth, the fights had the enemies of that group, whatever 0x1E44 said.
  - **0x1E40.** It was 4 in the nine army battles, and in the window and sound menus. When the party lost a fight, it became 0x63, and 0x1E44 became 10, the game over. When a duel ended with bit 1 set in the hero's recruitment byte, it became 5, also with 10. The program's main loop has no other values, apart from -1, which the code stores when the player gives up. The save made at the inn right after loading held 0, and the first save, made after walking in, holds 2.
- **Conclusion:** every value above is verified. The menu sound's list was wrong, and is corrected.

## E033: Test the flags that no script or program names

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, all 516 files on the disc, and the list of event flags.
- **Change:** the disc's programs were searched for code that reads or writes the bytes from 0x414 to 0x4FF. Then saves with every unlisted bit set were loaded, and E032's 21 events, a fight, and the vault ran on them. For the bits that code reaches, saves were loaded with only that bit changed, and the events that switch it ran. The cards are `e030-ev1` to `e030-ev3` and `e030-f1`.
- **Bytes changed:** results:
  - **0x43A.** Script command 0x42 switches all eight bits, not only bit 7. The events took each bit from 0 to 1, and saves with the bit set showed what it does:

    | Bit | Set by | What it does |
    | --- | --- | --- |
    | 0 | `VB2:0:24` | A white mist covers the screen |
    | 1 | `VA7:0:5` | The Escape talisman works. Without the bit, it "doesn't respond" |
    | 2 | `VE1:1:9` | The main menu doesn't open |
    | 3 | `VA1:17:1` | The next area starts without its music, and the bit goes off |
    | 4 | `VB5C4:0:19` | The game stores the hero's position at 0x288, and the bit goes off a frame later |
    | 5 | `VF3:1:7` | The next door plays sound 0x547 instead of 0x506, and the bit goes off |
    | 6 | `VAD:9:24` | The screen shakes |
    | 7 | `VAD:8:3` | The screen turns red |

  - **0x43F bit 6.** It turns random fights off. On Mt. Seifu, a fight started after 32 moves with the bit clear, and none started in 81 moves with it set.
  - **0x440 bit 2.** The next area plays sound 0x549 when the bit is set, and clears it. E026 saw the bit go on and off, and E035 the call that plays the sound.
  - **0x41D bit 6.** The game never sets it, but it reads it. With the bit clear, `VA3:1:25` ran. With it set, that event didn't run, and `VA3:2:6` ran in screen 2 and cleared it.
  - **The other 1,199 bits.** No program and no script reaches them. With all of them set, 19 of the 21 events ran as E023 had recorded on its first try. The other two, `VB5C1:1:6` and `VD2:1:2`, stopped where E023's first try stopped too, because of the side that the hero came from and the choice made. A save made at the inn, on the card `e030-z1`, held every one of these bits.
- **Conclusion:** every bit of the block is known. 689 bits are used, and the other 1,199 are unused: the game carries them from one save to the next (status: verified). Correction: E036 found ten more that scripts use, so 699 are used and 1,189 aren't.

## E032: Test the blocks that no code was found to use

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, the nine RAM dumps, and all 516 files on the disc.
- **Change:** every file was searched for code that loads the pointer to the state and then reaches one of these bytes, including loops that run past a neighboring field. Then the saves of E031 were loaded with junk in 0x298 to 0x29D, 0x29F, 0x2B3, 0x2B6, 0x2BC to 0x2F3, 0x30C to 0x314, 0x3C7 to 0x413, 0x500 to 0x503, 0x1DE6 to 0x1DF7, and 0x1E03 to 0x1E07. The same breakpoints watched them. For the bytes that code reaches, the events that change them ran.
- **Bytes changed:** results:
  - **0x29E.** It holds the number of a character who walks behind the hero, or 0xFF. Script command 0x1D sets it, and 0x1E sets it to 0xFF. `VAA:2:22` took it from FF to 6E, and `VAA:1:48` back to FF. They are the only events with these commands. Between them, Teo shows the hero around the palace. With 2 written there, Gremio stood behind the hero in town and followed. It is FF in all nine dumps.
  - **0x1DE4 and 0x1DE5.** These are the recruitment bytes of characters 0x6C and 0x6D. The routine that makes a character join, at 0x80139F54, sets bit 0 for any number, and `VA3:1:6` took 0x1DE5 from 0 to 1. No script makes 0x6C join. The routines that count the recruited characters stop at 0x6B.
  - **0x314.** The vault counts item ID there, plus the ID, so this byte would be for item 0, which no item has. The vault's menu didn't list it with junk in it.
  - **The others.** Only the copies between the save and RAM touched them, at 0x80012FCC and 0x80129CD8. The game played normally: the inn, the menus, the fight, the shops, the vault, the army battle, and 21 events that E023 had run, with the same results as there. The save made at the inn held every junk byte.
- **Conclusion:** 0x29E is the companion, and the recruitment bytes are 110 (status: verified). The other bytes are unused: the game carries them from one save to the next (status: verified). Corrections: 0x30C to 0x313 belong to the shops' bits ([E036](#e036-search-again-for-what-the-first-searches-missed)), and 0x3C7 to the vault ([E040](#e040-put-item-0xb3-in-the-vault)).

## E031: Test the last bytes of the character record

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, the program in the dump `001-first-save`, and the disc image.
- **Change:** bytes 0x08, 0x1E, and 0x4E of all 78 records were set to junk: 5A, A5, and 3C C3. The other bytes without a known use got junk too (E032). The saves were loaded in PCSX-Redux next to an inn, a fight, a rune shop, an appraiser, an item shop, the castle vault, and an army battle. Lua breakpoints logged each instruction that read or wrote one of these bytes. The cards are `e030-b1`, `e030-c1`, and `e030-wa1`.
- **Bytes changed:** results:
  - **0x08.** A night at the inn set it to 0 for the five party members, and nobody else. The routine at 0x800CA60C writes a 0 there, and then the uses of levels 1 to 4 at 0x09 to 0x0C. An event where a character joins ran the same routine for that character. Nothing read the byte.
  - **0x1E and 0x4E.** Nothing read or wrote them except the copies between the save and RAM. The menus for items, strength, runes, formation, equipment, and setup were opened, and the party won a fight in which all five gained three levels. The rune shop, the appraiser, the item shop, and the vault worked as usual.
  - **Army battle.** All 107 characters other than the hero were recruited. Battle 3, `SCA2`, was played with the junk and won. The breakpoints logged nothing.
  - **Save.** The save made at the inn held the junk at 0x1E and 0x4E of all 78 records, and at 0x08 of everyone outside the party.
- **Conclusion:** 0x08 belongs to the magic uses, as the place of a level 0 that doesn't exist, and the game only writes 0 to it. 0x1E and 0x4E to 0x4F are unused: the game carries them from one save to the next (status: verified).

## E030: Find the second byte of an item slot

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, the nine RAM dumps, and the program in the dump `001-first-save`.
- **Change:** the byte was compared in the dumps first. Then a save with junk in the second byte of all 702 slots, and in the other unknown bytes, was loaded in PCSX-Redux next to an unedited one, and the item menu was opened in both. Lua breakpoints logged each instruction that read or wrote an unknown byte. Last, from the unedited save, only the byte of one slot was changed in RAM. The card is `e030-a1`.
- **Bytes changed:** results:
  - **Dumps.** The byte is 0 in every slot of the 78 records, in all nine dumps.
  - **Junk.** The menu listed the hero's five items without a name. Only the quantity of the last one, 6, showed. In the unedited save, it listed Bandanna, Tunic, Gloves, Boots, and Medicine 6.
  - **Reads.** Each read of the byte by the menu's list was a 2-byte load (`lhu`) from the slot's first byte, such as at 0x800D450C and 0x800CB6F8. The number picks the item's record in the table at RAM 0x80167658.
  - **One slot.** The hero's Medicine went from `19 00 00 06` to `19 5E 00 06`, and lost its name, while the other four items kept theirs. Handed over to Gremio, it arrived as `19 5E 00 06`: the code at 0x800CA3D4 copies the 4 bytes of a slot together. It didn't join Gremio's own Medicine, `19 00 00 06`. With 01 as the second byte, which makes item 0x101, the game stopped when the menu opened.
- **Conclusion:** the item ID takes 2 bytes, low byte first, and the unknown byte is its high byte (status: verified). It is always 0, because no item has an ID above 0xFF.

## E029: Test the smaller blocks

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, RAM dump `001-first-save`, and the event scripts of E011.
- **Change:** the code that writes and reads each block was read first, to predict each result. Edited saves were then loaded in PCSX-Redux, and RAM was read after each step. The cards are `e029-*`. Bytes were also written straight into RAM, where a step says so. At last, a card was opened in the memory card screen of BIOS SCPH-101, without a disc.
- **Bytes changed:** results:
  - **Loading.** Six saves had junk in one group of bytes each. Loading rebuilt these: the pointers at 0x1E20 to 0x1E37, 0x1E48, and 0x1E4C, 0x1E3C and 0x1E40, which went to 0, and 0x1E50 to 0x1FE3, except padding bytes in the squares. These kept the edited value: 0x2B3 to 0x2B7, 0x500 to 0x517, 0x1E17, 0x1E38, and 0x1E44. So a save from the other release, whose 0x1E48 and 0x1E4C point elsewhere, gets this release's pointers.
  - **The program's state.** From a save with 9 at 0x1E44 and junk at 0x1E38, the hero walked out to the world map: 0x1E3C and 0x1E40 went from 0 and 0 to 2 and 1. When a fight began, they went to 1 and 3, 0x1E38 to 0x80096650, and 0x1E44 to 6. A second save got the same pointer, and 9.
  - **The fade.** In a room, 1 was written at 0x1FE2, and 0x80, 0x40, and 0x10 at 0x1FE3. The three color bytes of the first square followed, and the screen's mean brightness went from 91.8 to 88.4, 82.1, and 77.6. With 0 at 0x1FE2, it was 91.7 again. Leaving the room set 0x1FE0 to 0x100 and 0x1FE2 to 1, and took 0x1FE3 from 0x80 down to 0.
  - **0x2B4.** Script command 0x41 takes a number from the table at RAM 0x80171C2C, plays that sound, and stores the number here. Three events did: `VA1:3:1` stored 0x508, `VA1:0:1` 0x14, and `VA1:0:3` 0x42C, as the table says for their commands. `VA1:3:8` and `VA1:7:7` show text without this command, and an edited 0x1234 stayed. No code was found that reads 0x2B4. The code that stops the sound stores 0xFFFF, which wasn't seen.
  - **Temporary flags.** `VA1:3:8` took 0x509 from 0 to 1, `VA1:7:7` from 0 to 2, `VC6:4:4` 0x504 from 0 to 1, and `VC6:4:5` from 0 to 2. Saves with 0xFF from 0x500 to 0x517 kept them until the hero left the screen, and then 0x504 to 0x517 were 0, and 0x500 to 0x503 still 0xFF. The code clears these 20 bytes when a new screen starts.
  - **Shops.** 14 shops were tried, each from a save with no bit set, and 13 opened: in `VA1`, `VA3`, `VA5`, `VB1`, `VB2`, `VB6`, `VC2`, `VC4` (two), `VD2`, `VD3`, `VE1`, and `VG1`. Each time, the bits on were exactly the items in the shop's list in RAM, with IDs from 0x02 to 0xA3. The shop of `VD1:2:2` didn't open in the 40 presses given. Only command 0x43 with 2, the item shops, runs this code.
  - **0x1E17.** Loading copies it into the record of rune 1, Soul Eater, at RAM 0x8016A180, and saving copies it back. With 0, 1, 2, and 4 here, and rune 1 on the hero, the rune menu listed no spell, one, two, and four. Script command 0x42 with 0x0F adds 1 in the rune's record. Four events have it: `VA3:1:39`, `VB7D:1:3`, `VD5:1:0`, and `VF4:0:0`. The last two ran, and each took the record from 1 to 2, while 0x1E17 in RAM stayed 1 until a save.
  - **Leftovers.** The code that saves writes 0x200 to 0x20A, 0x20C to 0x280, and 0x284 to 0x1FE3, into memory that it doesn't clear first. With the save menu open, 0x5A was written in RAM at 0x20B, 0x77 from 0x212 to 0x283, and A0 to BB from 0x1FE4. The save on the card then had 0x5A at 0x20B, 0 from 0x212 to 0x280, 77 77 77 at 0x281, and A0 to BB at 0x1FE4, in both copies. The checksum counted 0x20B and 0x281 to 0x283.
  - **Title and icons.** That save's hero had level 37, and its title came out as SUIKODEN LV37 where the old one had LV1. The code copies the palette and the icons from the program, so they're the same in each save. In the BIOS, a save with an edited title, palette, and icons showed "TEST TITLE", and its icon went through the three edited frames, in red, green, and blue.
- **Conclusion:** all these blocks are described (status: verified). 0x20B, 0x281 to 0x283, and 0x1FE4 to 0x1FFF mean nothing: they hold whatever the memory held before, which explains the 9 of E027. Also open: what the pointer at 0x1E38 leads to is read from the code, as the enemies of the region, and so are the values of 0x1E40 above 3 (status: hypothesized).
- **Corrections:** E012 said that 0x2B4 changes whenever text shows, but only the sound command changes it. E027 said that RAM held the same bytes as the first release's file. That comparison ended at 0x1DE3, and the pointers after it do change.

## E028: Test the rest of the character record

- **Date:** 2026-12-27
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, and RAM dump `001-first-save` for the code.
- **Change:** the code that reads and writes a character's record was listed from the dump. Edited saves then tested each field in PCSX-Redux. The cards are `e028-*`:

  | Save | Edits |
  | --- | --- |
  | `menu` | 0x16 set to 1, 2, 4, 8, and 0x10 in the first five records, and the place of the hero's Bandanna from 0x01 to 0x81 |
  | `ids` | The ID of the second record from `02 00 00 00` to `02 01 00 00`, and that of the sixth from 0x23 to 0x02 |
  | `shield` | A sixth item for the hero, `43 00 03 00`, and 0x16 set to 0x0F, 0x0E, and 8 in the first three records |
  | `w` | On the world map: HP 999, and 0x16 set to 1, 2, 4, 8, and 0x0E in the first five records |
  | `VA1:8:2`, a rune shop | Rune 3 in the first four records, with 0x4D set to 1, 0, 2, and 0x80 |
  | `VA3:6:2`, a blacksmith | `02 00 03 00 00 00` from 0x46 for the hero, `01 09 00 00 00 00` for Gremio, and rune pieces among their items |
  | `fight` | On the world map: level 1, experience 999, and the growth bytes that the table below lists |

- **Bytes changed:** results:
  - **ID.** The routine at 0x8013875C finds a record by comparing its first 4 bytes, as one number, with the character's ID. In `ids`, Gremio, character 2, showed 26 of 26 HP, which is the sixth record's, instead of 22 of 22. So the game passed over the second record, whose second byte wasn't 0.
  - **Conditions.** The menu showed a skull for 1, one balloon for 2, two balloons for 4, and nothing for 8 or 0x10. With 0x0F, it showed the skull and the two balloons, and with 0x0E, the two balloons. In a fight, the characters with 2 and 4 each held a balloon, and those with 8 and 0x0E weren't there. After a fight, the code at 0x800DE234 writes the conditions back with only bits 0 to 3.
  - **Poison.** On the world map, the hero's HP fell from 999 to 203 to 4 and stayed there, until the condition went from 1 to 0. The code at 0x801264E4 explains it: from time to time as the party walks, it clears the condition with 1 chance in 16, and otherwise takes a fifth of the maximum HP, if more than that is left. A fifth of 999 is 199, and 203 and 4 are what's left after four and five times.
  - **Items worn.** With 0x81, the equipment screen offered only the Bandanna. With 0x01, it offered "Not" too, and choosing it set the byte to 0. Place 3 showed as the shield. The screen names the five places Helmet, Armor, Shield, Other1, and Other2.
  - **Rune.** The shop answered "Can't be returned" for 0x4D at 1 and at 2. With 0, it took the rune off: 0x4C went from 3 to 0, and item 0x3F, Water crystal, joined Gremio's items. 0x80 wasn't tried.
  - **Rune pieces.** The blacksmith showed "Water rune piece 3" for the hero and "Fire rune piece 9" for Gremio. Adding a water piece changed 0x48 from 3 to 4. Adding an earth piece to 3 water pieces, after a warning that they'd be lost, changed the six bytes from `02 00 03 00 00 00` to `05 00 00 00 00 01`. By the code, a weapon takes 9 pieces at most.
  - **Growth.** The same fight was won 14 times with different random seeds, and each character gained one level each time. The gains follow the first six bytes, one for each stat. HP follows the first byte too, the one for power, and not the seventh:

    | Character | Growth bytes | HP gained | Stats gained |
    | --- | --- | --- | --- |
    | Hero | `08 08 08 08 08 08 00` | 13 to 15 | 4 or 5 in all six |
    | Gremio | `00 00 00 00 00 00 08` | 3 to 5 | 0 or 1 in all six |
    | Pahn | `00 00 00 00 00 00 00` | 3 to 5 | 0 or 1 in all six |
    | Cleo | `08 00 00 00 00 00 00` | 13 or 14 | 4 or 5 in power, 0 or 1 in the others |
    | Ted | `00 00 00 00 08 00 08` | 3 to 5 | 4 or 5 in magic, 0 or 1 in the others |

    The routine at 0x800E9CC4 raises the level. It reads 0x18 to 0x1D, and never 0x1E. Each byte picks a row in a table of average gains, and the level a column: up to 19, up to 59, or higher. Rows 9, 10, and 14 have other limits. HP has a table of its own.
  - **Driving the menus.** SQUARE opens the menu. Script command 0x43 opens a shop, by its first byte: 3 is a blacksmith, 4 a rune shop, and 5 an appraiser.
- **Conclusion:** the ID takes 4 bytes. 0x16 holds the conditions: bit 0 is poison, and bits 1, 2, and 3 are one, two, and three balloons, where the third takes the character out of the fight. 0x18 to 0x1D are the growth of the six stats, and 0x18 is also that of HP. An item's bit 7 at the place means that it can't be taken off. 0x46 to 0x4B are the rune pieces, and 0x4D locks the rune (status: verified; the pieces for wind and thunder weren't tried, but follow the same code). The HUD's seventh growth byte, 0x1E, has no effect on a level gained, and no code was found that reads it, so its meaning is unknown.

## E027: Compare the first release

- **Date:** 2026-12-26
- **Release:** North America, first release, against Rev 1. The first release's image is one data track of 250,908 sectors, 590,135,616 bytes, with CRC-32 `5cb74712`, MD5 `c10448fdabcce4dd8efccd5b6d369fa6`, and SHA-1 `266be2ffcabffb83431cc8b68694e43adada48d8`. The CRC-32 matches [disc 1234](https://redump.info/disc/1234).
- **Starting point:** both disc images, and card copy `004-first-save`, which Rev 1 wrote.
- **Change:** the files of the two discs were compared, and the scripts of their 86 area files, leaving out addresses. The card was then loaded on both releases in PCSX-Redux, the two RAM dumps were searched for code that reads or writes the state, and the game was saved over the same file at the inn on each. At last, the first release's save was loaded on Rev 1. The cards are `e027-*`.
- **Bytes changed:** results:
  - **Files.** Both discs hold the same 516 files, and 82 of them differ: the main program, the area files, and other programs.
  - **Scripts.** Both hold 4,713 events, with the same conditions, commands, and arguments. They set the same flags and recruit the same 108 characters. Only three events differ, in the range of positions that starts them: two in `VB5` and one in `VE2`.
  - **Loading.** Both releases put the save at RAM 0x801B8000, and the same four bytes then differ from the file: 0x28D, 0x290, 0x293, and 0x296, in the party's lists.
  - **Code.** The main program uses the state through its pointer 676 times on both, with the same instructions and the same 62 offsets. 16 other programs do so 177 times, the same on both too. The pointer is at RAM 0x80181B18 on the first release, and 0x8017DB24 on Rev 1. The script pointer is at 0x801806D8 there, and 0x8017AF84 on Rev 1.
  - **Saving.** The first release's save has the same two blocks, with a second copy equal to the first, and its checksum, 0xBD63, is what [the same sum](save-layout.md#checksum) gives. The two saves differ in the play time at 0x20C and 0x1E10, the checksum, the pointers from 0x1E48 to 0x1E4E, byte 0x20B, which is 9 instead of 0, and the bytes from 0x1FE4 on, which the checksum leaves out.
  - **Each other's saves.** Rev 1 loaded the first release's save, and RAM then held the same bytes as the file.
  - **Screen.** The heading above the list of saves sits higher on the first release, so `load-card`'s check of that screen needs its own reference picture there.
- **Conclusion:** the first release's save has the same layout as Rev 1's, and each release loads the other's saves (status: verified for the bytes of this save; for the fields and flags it doesn't use, from the same scripts and the same uses in the code). The search by pointer misses code that builds the address in another way. What sets 0x20B isn't known.

## E026: See the program's own flags go on

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, RAM dump `001-first-save`, and the flags that a program sets, not a script: 12 in the list, and those that E017 found in the code.
- **Change:** the code of script command 0x42, of the world map, and of the programs `COIN` and `KARUTA` was read, to learn when each flag goes on. Then each was made to happen in PCSX-Redux from an edited save, and the flags were read in RAM. The cards are `e026-*`. Scripts walked the hero and played the two games with the pad only. They read the right cup and the cards from RAM.
- **Bytes changed:** results:

  | Flag | What was done | In RAM |
  | --- | --- | --- |
  | 0x42B bits 0 to 7 | `VC3` screen 21: stepped on the left plate (`VC3:21:5`) and the right one (`VC3:21:10`) in the order left, right, right, left, left, left, right, right | 0x42B: 01, 03, 07, 0F, 1F, 3F, 7F, FF |
  | 0x438 bits 0 to 3 | Opened the window menu (`VB5CA:3:5`) with items 0x5F to 0x62 | 0x438: 00 → 0F, and the four items gone |
  | 0x438 bits 4 to 7 | Opened the sound menu (`VB5CA:3:4`) with items 0x5B to 0x5E | 0x438: 00 → F0, and the four items gone |
  | 0x43A bit 7 | Loaded a save in the range of `VS1:1:3`, `VS1:2:9`, and `VAD:8:3` | 0x43A: 00 → 80, each time |
  | 0x43F bit 6 | Took the boat from `VD4:0:6` to the world map with the bit set | 0x43F: 40 → 00 |
  | 0x440 bit 2 | Ran `VB5B1:5:0`, and went on until the area changed | 0x440: 00 → 04, then 00 in the new area |
  | 0x4B6 bit 6 | Took the challenge of `VE1:0:42`, bet 10,000, and found the coin | 0x4B6: 20 → 60, with a gain of 10,000 |
  | 0x4B7 bit 6 | Took the challenge of `VG1:5:9`, and cleared the easiest table in 823 frames | 0x4B7: 20 → 60, and 0x1E18 from 900 to 823 |
  | 0x4D5 bit 6 | Steered the boat to the whirlpool in zone 10, at 0x42, 0x5A | 0x4D5: 00 → 40, one position away |

  - **Command 0x42.** Its byte picks one of 29 actions from a table at RAM 0x800C1AC0. 0x14 to 0x18 change 0x43A bits 3 to 7, 0x19 would switch 0x43F bit 6, and 0x1B switches 0x440 bit 2. No script on the disc has 0x19.
  - **The plates.** `VC3:21:5` runs command 0x42 with 0x09, and `VC3:21:10` with 0x0A. The program compares each step with eight bytes at RAM 0x801719C0, and counts the steps outside the save. A fourth step on the right plate, where the list asks for the left, took 0x42B from 07 to 00, and the count to 0. With all eight on, `VC3:21:15` ran and set 0x42A bit 2.
  - **The games.** The coin game sets its flag when 0x4B6 bit 5 is set, bit 7 is clear, and the gain since the game began is 5,000 or more. The card game does with bits 5 and 7 of 0x4B7, and a time under the one kept for that table. The other three tables run the same code, and weren't played.
  - **The whirlpool.** The code asks for zone 10, 0x4D5 bit 2 clear, and a tile from 0x132 to 0x139. In zone 9, a similar tile shows a message and sets no flag, from the code (status: hypothesized).
- **Conclusion:** the program sets these flags when the table says (status: verified). What 0x43F bit 6 is for isn't known: nothing on the disc was found to set it.

## E025: Walk to the events that were left

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, RAM dump `e014-item-menu`, and the 26 flags of event scripts still hypothesized after E024.
- **Change:** the code that numbers a screen's people, draws its map, and answers a press of X was read in the dump. With it, [`run-events`](../../docs/tooling-events.md#run-suikodens-events) walks the hero to a person after an event places them, and goes through chains of events. Each event ran from an edited save. The cards are `e025-*`. For `VB2:0:33`, the last steps were pressed by hand, because the animal walks about.
- **Bytes changed:** the flag went on in each of these runs:

  | Flag | Event | What the run needed |
  | --- | --- | --- |
  | 0x419 bit 3 | `VA1:1:8` | `VA1:1:32` before it |
  | 0x419 bit 4 | `VA1:1:25` | `VA1:1:32` and `VA1:1:8` before it |
  | 0x41B bit 3 | `VA2:0:32` | |
  | 0x41C bits 4 and 5 | `VA8:10:11`, `VA8:10:12` | `VA8:10:5` before each |
  | 0x41C bit 6 | `VA8:10:6` | `VA8:10:3`, `5`, `11`, and `12` before it, the second answer, and characters 0x08, 0x6D, 0x02, 0x01, and 0x23 as the party |
  | 0x41D bit 2 | `VA5:1:6` | `VA5:1:13` before it |
  | 0x41D bit 3 | `VA5:1:3` | `VA5:1:2`, `13`, and `6` before it |
  | 0x41F bits 2 and 3 | `VB1:5:15` | The second answer. The first sets bit 2 only |
  | 0x420 bit 2 | `VB2:6:2` | Less money than another event of the screen asks for |
  | 0x420 bits 6 and 7 | `VB5G:1:0`, `VB5G:1:1` | |
  | 0x421 bit 6 | `VB3:2:7` | The second answer |
  | 0x423 bit 2 | `VB5AG:0:9` | |
  | 0x42C bit 5 | `VA3:1:38` | |
  | 0x436 bit 0 | `VB7D:0:1` | The second answer, and a duel won with raised stats |
  | 0x436 bit 1 | `VB7D:0:1` | The second answer, and a duel lost |
  | 0x43F bit 5 | `VB2:0:33` | A press next to the animal: 0x43F went from 0x00 to 0x20 |
  | 0x4B5 bit 6 | `VD3:0:17` | A random draw of 1 in 3 |
  | 0x4DA bit 1 | `VB4:0:1` | The hero alone, and the second answer |
  | 0x4E7 bit 3 | `VI1:0:5` | `VI1:0:4` before it |
  | 0x4E9 bit 3 | `VI2:0:1` | The second answer. The game froze after the flag went on |
  | 0x4FD bit 2 | `VAD:9:17` | The hero at 19, 35, near the people who act |

  - **0x4FD bit 7.** `VB5C4:0:25` sets it, and `VB5C4:0:26` clears it. No read of RAM caught it on. But `VB5C4:0:26` needs it on to start, and it ran to its end from a save that had it off. Character 0x15 left the party, as the first event's script says.
  - **0x41D bit 6.** `VA3:1:25` prepares the screen. The game runs such a script in one go while the byte at RAM 0x8017A180 isn't 0. Command 0x30 sets that byte, and 0x31 clears it. The script's command 0x31 comes before the one that sets the flag, so the game leaves it there: the script pointer stayed at RAM 0x800399E6, and the flag stayed off.
  - **`VB5` screen 1.** The disc has no map for screens 1 to 8 of `VB5`: their map pointers are 0. The game reads the missing map, and the emulator stops on the bad address, at RAM 0x800C374C. `VB5G`, zone 1 and area 0x30, holds the same two events on a screen that has a map. The list named the `VB5` copies.
  - **Other names in the list.** The list named `VA2:0:28`, `VA3:1:20`, `VB5AG:0:4`, and the events `VB7D:0:3` and `VB7D:0:5` for flags that these runs saw another event set. The first three name the same flags, and weren't run. For the duel, no script sets the flag: the duel's program does, after `VB7D:0:1`.
  - **People's numbers.** This corrects E023 and E024. A record with bit 0 or bit 8 of its flags set has a person of its own when the word at 0x0C of the record isn't 0. When that word is 0, the record shares the person of the record before. The position doesn't matter. The old rule, a position other than 0, 0, gave 12 records the wrong person.
  - **People on the screen.** The word at RAM 0x8017DAA0 points to a list of 0x18 bytes for each person: position across at byte 0, down at byte 1, and direction at byte 4, with 0 for down, 1 for up, 2 for left, and 3 for right. The hero's is at RAM 0x8017BD74.
  - **Walls.** The word at RAM 0x8017AAE4 points to the map: width and height in blocks of 2 by 2 positions, then at 0x14 a pointer to each block's number, and at 0x30 a pointer to four bits for each number, which say what quarters are blocked. The hero takes 2 by 2 positions. Four frames of a held direction move the hero by one.
  - **A press of X.** It acts on a person one position above the hero, or two positions below, left, or right, and up to one position off to the side.
  - **Script pointer.** After a script ends, the word at RAM 0x8017AF84 can stay on the byte after its last command, where another event often starts. So the events that E023 and E024 took for stuck there may have ended.
  - **Random draws.** Condition 0x15 draws from the BIOS's random numbers. Their seed is at RAM 0x80009010, and a save state restores it, so the draw repeats until the seed is written.
- **Conclusion:** the 25 flags that [Event flags](event-flags.md) marks as verified with this entry are set by the events that it names (status: verified; for 0x4FD bit 7, from the event that needs it). The game's scripts never set 0x41D bit 6 on this release (status: verified for the run seen, and from the code). `VB5`'s missing maps are verified on the disc. The rule for people's numbers and the layouts in RAM are verified by the walks that used them.

## E024: Trace the events that failed

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, RAM dump `e014-item-menu`, and the events that E023 left: 41 that didn't set every flag, 13 that couldn't be set up, and 56 chests that it counted without a check.
- **Change:** the scripts of the events were compared with the people on their screens, and the code of three trigger conditions and of commands 0x2E and 0x33 was read in the dump. Then `run-events` got the rules below, and ran the events again. The cards are `e024-*`. Some needed an event that leads to them, the second answer, or an edit that picks a branch.
- **Bytes changed:** results:

  | Events | Tried | Every flag now seen | Still open |
  | --- | --- | --- | --- |
  | Failed in E023 | 41 | 27 | 14 |
  | Couldn't be set up in E023 | 13 | 4 | 9 |
  | Chests that E023 didn't check | 56 | 56 | 0 |

  - **Chests.** The scripts of these 56 don't name a flag. Each chest's own list says that it shows while its flag is clear, and that flag went on when the chest was opened. What sets it wasn't traced.
  - **People who aren't there.** Command 0x33 stays on the same command while the byte at RAM 0x801716B9 isn't 0, which fits a wait for everyone to finish walking. In most of the events that were stuck or froze, a person whom the script moves wasn't shown, because the conditions of their record didn't hold. With those conditions true, `VB5A2:0:3`, `VB5A2:0:6`, `VB5C4:8:7`, and `VE6:0:22` no longer froze, and six others went on past the wait.
  - **The party.** `VA3:2:8` and `VA1:0:42` use the party lined up by the event before them, and set their flags when started from it. `VI2:0:1` froze with a party of five, and ran with the hero alone. `VE2:1:0` froze with the hero alone, and ran with characters 0x01 and 0x23 beside him, who act in it. `VB5CG:0:2` recruits its two characters with character 0x20 in the party, and not without.
  - **Conditions.** From the code, 0x0D asks for money of 100 times its byte or more, 0x17 for a party member who carries the item its byte names, and 0x18 looks for the same item, with a test of whether it's worn. 0x03 tests the pad's word at RAM 0x8017BE4C against 0x41, as condition 0x05 does first, so it asks for a press without a person or a spot. One event with 0x03, one with 0x0D, and two with 0x17 ran when these held.
  - **Condition 4.** It tests the word at RAM 0x8017BDCC against the masks 0x1000, 0x2000, 0x4000, and 0x8000, which are up, right, down, and left on the pad. So it asks which direction is held, not which way the hero faces, as E023 had it.
  - **Labels.** Command 0x2E looks for its label byte by byte, and doesn't step over the arguments of commands. In `VG1:0:43`, the second answer lands inside the arguments of a command 0x03, which then read as "set 0x443 bits 0, 2, and 3". The game does the same: those flags went on. They look like an accident of the script.
  - **Branches.** `VE3:5:0`, `VE3:5:2`, and `VE3:5:3` set one of two sets of flags, by a flag that they test, and each set was seen in its own run. `VD1:0:0` sets its second flag when the hero has 10 potch, and not with 5,000 or 500,000.
  - **A flag that doesn't last.** `VB5C4:0:24` sets 0x4FD bit 6, and `VB5C4:0:27` clears it. No read of RAM caught it on. But `VB5C4:0:27` needs it on to start, and it started from a save that had it off.
  - **Still open.** `VB5` screen 1 freezes while it loads, so `VB5:1:0` and `VB5:1:1` can't run. For eight people, no position was found, because the events that place them end before the hero can walk there. The rest are stuck or didn't start, for reasons not traced. E025 settles all of these.
  - **Not checked.** The recruitments of `VC6:14:4`, `VD1:1:0`, `VD6:0:0`, and `VE6:0:22` weren't seen, though their flags were.
- **Conclusion:** the 89 flags that [Event flags](event-flags.md) marks with this entry are set by the events that it names (status: verified; for 0x4FD bit 6, from the event that needs it). Conditions 0x03, 0x0D, and 0x17 do what the code says (status: verified for the bytes tested). 0x18 is hypothesized.

## E023: Run 555 events with run-events

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, and the 568 events that set a flag still hypothesized after E022.
- **Change:** [`run-events`](../../docs/tooling-events.md#run-suikodens-events) built a save for each event, as E022 did, and took the flags and recruitments expected from the script before the run. It loaded each save in PCSX-Redux, paged through the event, and compared the flags from 0x414 to 0x4FF and the recruitment bytes with the save. The cards are `e023-*`. 13 events couldn't be set up: for 10 of them, no position was found for the person to talk to, and 3 have a condition that isn't understood. Events that failed were run again after each fix below, up to three times with the first answer to each question and once with the second. The results are the best of each event's runs.
- **Bytes changed:** results:

  | How the event starts | Events | All expected flags set | Some | None | Didn't start | Game stopped |
  | --- | --- | --- | --- | --- | --- | --- |
  | A press at a chest or another object | 79 | 79 | 0 | 0 | 0 | 0 |
  | A press next to a person or a spot | 110 | 97 | 5 | 2 | 6 | 0 |
  | By itself | 308 | 280 | 6 | 12 | 2 | 8 |
  | Total | 497 | 456 | 11 | 14 | 8 | 8 |

  - **Correction.** This entry first counted 555 events, with 514 that set every flag. For 56 chests and two events that start a duel, the script expected no flag, so it counted them as passed without a check. The table leaves them out. No flag was marked verified because of them. E024 tests the chests.

  - **Recruitment.** 27 of the 456 events recruit someone. In each, bit 0 of the recruitment byte of everyone the script names went on, for 41 characters in all.
  - **Other flags.** 81 of the 456 set other flags too. Bits of 0x43A and 0x42B went on, which script command 0x42 changes (E017). Every other extra flag is one that another event of the same area sets.
  - **`VA1:1:19`.** The event that never started in E022 has a trigger that overlaps an exit's. From a position outside the exit's range, 0x415 bit 6 went on. The script that ran was that of `VA1:1:21`, another trigger for the same scene.
  - **Script pointer.** The word at RAM 0x8017AF84 is the address of the script command that runs next, and 0 when none runs. It followed each event's commands as listed from the disc.
  - **Condition 4.** It asks which way the hero faces: 0 for up, 1 for right, and 2 for down. Events with each of these started when the hero turned that way, and not when they turned another way. 3 for left follows from the order (status: hypothesized). E024 corrects this: the game tests the direction held on the pad.
  - **Several events for one person.** Records with position 0, 0 belong to the person of the record before. For a position of 0xFE, command 0x07 in another event places the person. Standing where these rules say started the events. E025 corrects the first rule.
- **Conclusion:** the 502 flags that [Event flags](event-flags.md) marks with this entry are set by the events that it names (status: verified). The runs don't test what a flag means beyond that, or what tests it. The events that failed don't contradict the list: in those looked at, the game waited for someone who wasn't there, or the script took another branch. E024 traces them.

## E022: Run 30 events and compare their flags

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, and the events that `suikoden-events` lists.
- **Change:** a script picked every event that starts by position, tests only flags and the position, sets at least one flag still hypothesized, and has at most 70 commands, no change of area, no choice, and no change to the party. 30 events fit. For each, a save was placed in the middle of the trigger, with the trigger's flags set or cleared, and up to 7 saves were packed on a card (`e022-events1` to `e022-events5`). The flags that the event's script sets were written down before the run. Each event was then paged through with X, until its flags were set or 25 to 30 seconds had passed, and the bytes from 0x414 to 0x513 were compared with the save.
- **Bytes changed:** results:
  - **First run.** 19 events were reached. 14 set all the flags expected. Four didn't within the time: `VB5AG:0:5`, `VB3:7:5`, `VB6:0:7`, and `VA1:1:19`. The game froze in `VH1:6:6`, and the run stopped there.
  - **Party.** Script command 0x3B lists the characters who act in an event. The three misses other than `VA1:1:19`, and the freeze, needed someone who wasn't in the party. On cards `e022-party1` to `e022-party3`, the party matched the event's list, and all four set their flags.
  - **All runs.** 29 of the 30 events set the flags expected. `VA1:1:19`, where Ted joins, never started, with Ted in the party or without him, and why isn't known.
  - **Other flags.** Two more bits went on: 0x419 bit 7 with `VA1:5:2`, and 0x41A bit 7 with `VA3:1:26`. `VA1:5:1` and `VA3:1:23`, on the same screens, set them, and ran first. When the run stopped, 0x43A bit 2 was on in `VF3:0:0` and `VF2:0:0`, and bit 1 in `VA7:0:2`: script command 0x42 switches bits of that byte (E017). No flag went off.
- **Conclusion:** the flags that these events set are the ones their scripts name (status: verified, for the 32 flags that [Event flags](event-flags.md) marks with this entry). What each one means still comes from reading the event. That 29 of 30 agree supports the rest of the list, which stays hypothesized.

## E021: Trace the area byte's bit 7 and the play time's reset, and run a battle

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, RAM dump `e014-item-menu`, and the disc image.
- **Change:** the handler of script command 0x03 was read in the dump, and a write breakpoint on the play time, at RAM 0x801B9B8C, logged the code that wrote it. Then these cards were built and loaded in PCSX-Redux, with the expected values written down first:

  | Card | Edits |
  | --- | --- |
  | `e021-go1` to `e021-go4` | E016's event, with castle level 1, 2, 3, and 4 |
  | `e021-level44`, `e021-level45`, `e021-level89`, `e021-level90` | E012's recruitment of three characters, with 41, 42, 86, and 87 others recruited, and castle level 2, 2, 3, and 3 |
  | `e021-name` | E018's window menu, with 0x1E00 and 0x1E01 set to 3, and 0x1E10 to 442,879, 0x6C1FF |
  | `e021-pack`, save `castle` | Castle level 4, Qlon recruited, 0x1E08 set to "Fort", 0x1E00 set to 3, next to Qlon |
  | `e021-cards0`, `e021-cards1` | Castle level 4 and Georges recruited, next to him. The second also has flag 0x4B7 bit 6 set, and 600, 1,200, 1,800, and 2,400 at 0x1E18. `e021-pack` holds the same save as `cards1` |
  | `e021-battles`, saves `teo1` and `sca2` | All 107 characters other than the hero recruited, at the triggers of `VB5C4:0:96` and `VB5B3:0:51` |

- **Bytes changed:** results:
  - **Area byte.** When command 0x03's first byte is 0xFD, the game adds the script's area to a number from a table at 0x801716D8, picked by the castle's level: 0x20 for level 1, 0x18 for level 2, and 0x10 for levels 3 and 4. For level 0 it reads entry 255, past the table's end, which holds 0x80. E016's card had castle level 0, and its event asks for area 3, which gives 0x83. With levels 1 to 4, the event left 0x23, 0x1B, 0x13, and 0x13 at 0x284, as expected.
  - **Play time.** The breakpoint stopped at 0x800C4F10. That routine writes 0 to 0x1E00 and to 0x1E10, the bytes after the 8-byte names at 0x1DF8 and 0x1E08. The game calls it for code 6 in a text, which prints one of the two names: 0 for the first, and 1 for the second. In `e021-name`, Window's first line says the hero's name, and 0x1E00 went from 3 to 0, and 0x1E10 from 0xFF to 0. The other bytes of the play time stayed, so E018 and E020 saw only its lowest byte go to 0.
  - **Castle's name.** Qlon said "This is Fort Castle", and the same two bytes went to 0. Of the texts that the scripts show, 694 print the hero's name, and 22 the castle's.
  - **Castle level.** With 44 recruited after the event, 0x2B8 stayed 2, and with 45 it went to 3. With 89 it stayed 3, and with 90 it went to 4.
  - **Card game.** In `e021-cards0`, starting the game wrote 900, 1,500, 2,400, and 3,300 to 0x1E18. In `e021-cards1`, the times stayed, and the menu showed the records 10"00, 20"00, 30"00, and 40"00 for 5, 7, 10, and 15 matches. No game was won, so a new record wasn't seen.
  - **Battles.** In battle 3, `SCA2`, one character fell after repeated charges. Their recruitment byte, 0x1DB6, went from 0x01 to 0x32: bit 0 clear, bit 1 set, and 3 in bits 4 to 7. Their item went to the vault, at 0x31E. 0x1E44 held 3. Battles 2 and 4, `SCA1` and `TEO1`, ended by script before anyone fell.
- **Conclusion:** bit 7 of the area byte has no meaning of its own: it came from an edited save with castle level 0. The 8 bytes at 0x1E08 are the castle's name, 0x1E18 holds the card game's four best times, the castle's level rises at 45 and 90 recruited, and bits 4 to 7 of a recruitment byte are the battle where the character fell (status: verified, the last for battle 3). A text that says either name resets the window type and the play time's lowest byte in RAM, which the next save then keeps (status: verified in RAM; no save was made after it).

## E020: Read the castle's programs and the trigger conditions

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** the disc image, RAM dump `e014-item-menu`, and card copy `004-first-save`.
- **Change:** every `.BIN` file was searched again, now also for code that writes the state's address, 0x801B8000, to a pointer of its own and reads the save through it. E017's search missed that code. The handlers of the trigger conditions were read in the dump. Four cards then tested what the search found. Each places the party in zone 1, area 0x13, screen 0, with castle level 4 and Hugo and Ivanov recruited:

  | Card | Edits |
  | --- | --- |
  | `e020-books` | Old Book Vol. 2 and Vol. 8 in the hero's slots, next to Hugo |
  | `e020-paint` | Blue paint and Pink paint in the hero's slots, next to Ivanov |
  | `e020-last-paint` | 0x2BB set to 0x3F, and Pink paint in the hero's slot, next to Ivanov |
  | `e020-all-paints` | All seven paints in the hero's slots, next to Ivanov |

- **Bytes changed:** results:
  - **Books.** Talking to Hugo took both books and changed 0x2B9 from 0 to 0x82, bits 1 and 7. The shelf then showed two books.
  - **Paints.** Talking to Ivanov took both paints and changed 0x2BB from 0 to 0x42, bits 1 and 6.
  - **The last paint.** With 0x3F there, Pink paint changed 0x2BB to 0xFF and 0x2BA from 0 to 0x3F, and set flag 0x441 bit 2, for which E019 found no setter. In the code, the program copies 0x2BB to 0x2BA when it starts, and sets bit 7 of 0x2BB and the flag when bits 0 to 6 are all set. With all seven paints at once, 0x2BB went from 0 to 0xFF.
  - **Conditions.** From the code: 0x13 asks for a character at a level or above, 0x14 for a castle level or above, and 0x16 for a number of active characters or more. 0x15 is a random draw: it holds 1 time in N + 1, for its byte N.
  - **Duels.** The three duel programs, such as `PAN_TEO`, hold the same code, which sets flag 0x436 bit 0 or 1 by who wins. In one case it also clears bit 0 of Pahn's recruitment byte and sets bits 1 and 6. Bit 6 alone is a 4 in bits 4 to 7, the number of the army battle `TEO1` around the duel, which fits E017's reading.
- **Conclusion:** 0x2B9 holds the old books given to Hugo, a bit for each volume from bit 0, and 0x2BB the paints given to Ivanov, a bit for each from item 0x63 at bit 0, with bit 7 for all seven (status: verified for the bits tested; the others follow from the item order, hypothesized). 0x2BA holds the paints as they were when the painting program last started (status: verified). E017 was wrong to say that nothing uses these bytes. The conditions and the duels are hypothesized, from reading code.

## E019: Describe the event flags

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** the disc image, and the list of flags from E011, extended in E017.
- **Change:** none. For each flag, one event that sets it was read: its trigger, its commands, and its text, which `suikoden-events --scripts --text` prints. The descriptions are in this project's own words. AI agents wrote them from the events, and a check found four that share six words in a row with the game's text, all names or plain phrases. A sample of about 40 was read, not all of them.
- **Bytes changed:** none. Results:
  - 672 flags: 387 are described from an event's text, 136 are objects such as chests, with their items from the script, 132 are described from the event's place and trigger only, 12 are set by the program, and 5 have no setter that this project found.
  - The 36 flags from 0x43B bit 0 to 0x43F bit 4, except 0x43C bit 2, are one for each place, in the order of the area files. An event on one of the place's first screens sets each, often the one that takes the party out to the world map, and no script tests them. They read as a list of the places that the party has been to.
  - Script command 0x4C with 3 gives money: a byte, plus 100 times the next, plus 10,000 times the last.
- **Conclusion:** [Event flags](event-flags.md) lists what each flag records (status: hypothesized, apart from the flags that E012 and E018 ran). To verify one, run its event as E012 does.

## E018: Test the castle level, the must-stay list, the shop's bits, and the menu choices

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, and the predictions of E017.
- **Change:** each card holds the save edited in place with `build-card`. It was loaded in PCSX-Redux, and RAM was compared after each step with `probe-save`:

  | Card | Edits |
  | --- | --- |
  | `e017-level25` | E012's recruitment of three characters, with 22 others recruited, castle level 1, and flag 0x423 bit 1 set |
  | `e017-level24` | The same with 21 others |
  | `e017-level25-noflag` | As the first, with flag 0x423 bit 1 clear |
  | `e018-rock0`, `e018-rock1`, `e018-rock3` | The vault's room of E014, with Rock's recruitment byte, 0x1DCD, set to 0, 1, and 3 |
  | `e018-party` | Zone 1, area 2, screen 5, position 0x18, 0x0C, six members, flags 0x421 bit 7 and 0x422 bit 0 set, and character 1, Cleo, at 0x2AC |
  | `e017-world` | Area 0, screen 0, position 0x64, 0x69, just inside Gregminster's gate |
  | `e018-shop` | Area 0, screen 6, position 0x0B, 0x13, at the counter |
  | `e018-window0`, `e018-window1`, `e017-window` | 0x1E00 set to 3; 0x1E01 set to 3; and 0x1E00, 0x1E01, and 0x1E02 set to 2, 1, and 2 |
  | `e018-window-menu`, `e018-sound-menu` | Zone 1, area 0x15, screen 3, with Window and Melodye recruited, and item 0x60 or 0x5C in the hero's sixth slot |

- **Bytes changed:** results:
  - **Castle level.** With 25 recruited after the event, 0x2B8 went from 1 to 2. With 24, or without the flag, it stayed 1.
  - **Visibility.** Rock stood in the room only with 1 in his byte. With 0 the room itself wasn't drawn either, and with 3 the room was there and empty. His record's list asks for a character who is recruited and not gone, and not in the party. In E012, the control's empty room fits its lists too: they ask for flag 0x439 bit 1 to be clear.
  - **Must-stay list.** The event asks you to take someone out of a full party. The hero and Cleo showed in blue. Gremio was then taken out, and the event added the new member, character 0x1E: 0x2AD went from 0xFF to 0x1E, his recruitment byte, 0x1D96, from 0 to 1, and his place at 0x28D from 0xFF to 0x1E. Flags 0x422 bits 1, 6, and 7 went on, as the script says. Picking a blue name wasn't tried.
  - **World map.** Walking out of the gate changed 0x2B2 from 0 to 1.
  - **Shop.** Opening the shop's menu changed 0x2F7 from 0 to 6, the bits of items 0x19, Medicine, and 0x1A, Antitoxin. The list of wares wasn't opened.
  - **Window.** 0x1E00 changed the window's frame and pattern, and 0x1E01 its color. In the castle, Window's menu took item 0x60, Window setting 1, and set flag 0x438 bit 1. Choosing the second frame and the second color, then Quit, changed 0x1E00 from 0 to 2 and 0x1E01 from 0 to 1. The menu shows eight colors.
  - **Sound.** Melodye's menu took item 0x5C, Sound setting 1, and set flag 0x438 bit 5. Choosing "Animal" changed 0x1E02 from 0 to 2.
- **Conclusion:** these are verified: 0x2AC as the list of characters who must stay in the party, 0x2B2 as whether the party is on the world map, 0x2B8 as the castle's level, the bits from 0x2F4 for the two items tested, 0x1E00 as the window's type, 0x1E01 as its color, and 0x1E02 as the menu's sound. The level's other steps, at 45 and 90 recruited, and what reads the shop's bits, weren't tested (status: hypothesized).

## E017: Read the visibility lists, the army battles, and the other fields in the code

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** the disc image, and RAM dumps `001-first-save` and `e014-item-menu`.
- **Change:** none. Every `.BIN` file on the disc, and the main program in the dumps, was searched for instructions that use the state's pointer at 0x8017DB24, or the state's own address, and the offsets were listed.
- **Bytes changed:** none. Results:
  - **Visibility lists.** An event record without the object bits can point at a list of conditions with its word at 0x0C, in the format of a trigger. 1,612 records do, and every list decodes. They test 211 flags, and whether a character is recruited, gone, or in the party. They name no flag and no character that E011 didn't have. The record's byte at 0x06 is the number of the character or figure that it shows. [`suikoden-events`](../../docs/tooling-events.md#list-what-suikodens-event-scripts-do) now reads them. Counting them, 45 flags are set and never tested by a script.
  - **Army battles.** The nine files `WAR_*.BIN` start at 0x80010000. Each reads bit 0 of all 108 recruitment bytes, through a table of character numbers, to decide who can fight. When a character falls, it calls the routine at 0x80133184 of E016, with the number at 0x1E44. That routine puts the number in bits 4 to 7 of the recruitment byte, besides setting bit 1. No code was found that reads those bits. One battle action adds 2,000 potch, up to 999,999. At the end, all but one write the place where the party goes next. None uses an event flag.
  - **0x1E44.** Script command 0x47 with 0xFF writes this number and starts another program: 0 to 8 are the army battles, in the order `KUWA`, `GARA`, `SCA1`, `SCA2`, `TEO1`, `TEO2`, `KITA`, `SHAS`, `LAST`. 9 is `DRAGON0` and 10 `GAMEOVER`. The numbers above that are other programs, such as the castle's games and menus.
  - **0x2AC to 0x2B1.** Up to six character numbers, with 0xFF for an empty place. Script command 0x4A with 0 adds one, and any other first byte removes one. The party screen treats these characters, and character 8, the hero, apart from the others.
  - **0x2B2.** The world map's start sets it to 1, and an area's start to 0. The item menu tests it.
  - **0x2B8.** Recruiting someone, or adding someone to the party, counts the recruitment bytes with bit 0 or bit 1. The level goes from 1 to 2 at 25, if flag 0x423 bit 1 is set, from 2 to 3 at 45, and from 3 to 4 at 90.
  - **0x2B9.** This search found no use of it. That was a mistake: [E020](#e020-read-the-castles-programs-and-the-trigger-conditions) shows that the castle's library and painting programs use 0x2B9 to 0x2BB.
  - **0x2F4 on.** Opening a shop sets a bit for each item that the shop sells: bit number = the item's ID, in 4-byte words, which is the same as byte ID div 8 and bit ID mod 8. For IDs up to 178, the bits reach 0x30A. No code was found that reads them.
  - **0x1E00 to 0x1E02.** The castle's programs `WIN_SEL` and `MEL_SEL` write them. **0x1E18 to 0x1E1F** hold four 2-byte times of the card game `KARUTA`, which starts them at 900, 1,500, 2,400, and 3,300 while flag 0x4B7 bit 6 is clear. **0x1E17** gets a byte from the save menu just before the copy to the card; it was 0 in the one file seen.
  - **Flags in the program.** `WIN_SEL` sets 0x438 bits 0 to 3 when the party carries items 0x5F to 0x62, and `MEL_SEL` bits 4 to 7 for items 0x5B to 0x5E. The coin game sets 0x4B6 bit 6 at 5,000 potch won. Script command 0x42 switches bits in 0x43A, 0x43F, and 0x440, and steps through 0x42B.
- **Conclusion:** no other file changes recruitment or flags in a way that the scripts don't show, apart from the uses above (status: hypothesized, from reading code; E018 tests it). A search by pointer can miss code that builds the address in another way. The search found no use of 0x2B3, 0x2B6, 0x2B7, 0x2BC to 0x2F3, 0x30C to 0x314, and 0x3C7 to 0x413.

## E016: Run the event where a character is gone for good

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, with Pahn, character 6, in the party. His record holds three items: 0x0A, 0x02, and 0x20. The code at 0x80133184 clears bit 0 of a recruitment byte, sets bit 1, and moves the character's items. Script command 0x20 calls it when its first argument is 0xFE, which happens in two events: `VB7D:0:5` for Pahn and `VD5:1:0` for Gremio.
- **Change:** card `e016-dies`: zone 1, area 0x29, screen 0, position 0x17, 0x17, flags 0x435 bit 7 and 0x436 bit 1 set, and Pahn's recruitment byte 0x1D7E set to 1. It was loaded in PCSX-Redux, and the event `VB7D:0:5` was paged through with [`probe-save`](../../docs/tooling-emulator.md#watch-the-save-in-ram).
- **Bytes changed:** in one step, at the end of the event: 0x1D7E from 1 to 2. The vault's counts 0x316, 0x31E, and 0x334, for items 0x02, 0x0A, and 0x20, from 0 to 1. Pahn's item count, 0x5D7, from 3 to 0. Party size from 5 to 4, and his entry in the list at 0x28C from 6 to 0xFF. The event also moved the party: 0x284 went from 0x29 to 0x83.
- **Conclusion:** bit 1 of a recruitment byte marks a character who is gone for good, and their items go to the vault (status: verified for Pahn). Script command 0x45 with 0xFF only flips bit 0, for characters who leave for a time, and recruiting a character whose bit 1 is set clears the byte before it sets bit 0; both come from the code at 0x801396E0 (status: hypothesized). What bit 7 of the area byte means isn't known.

## E015: Find the party's items, the settings, and the display bytes at the end

- **Date:** 2026-12-26
- **Release:** North America, Rev 1 (identified in E001)
- **Starting point:** card copy `004-first-save`, and a RAM dump of PCSX-Redux with the item menu open.
- **Change:** the dump was searched for every instruction that uses the state's pointer, at 0x8017DB24, and the offsets were listed. Two cards were then built with [`build-card`](../../docs/tooling-saves.md#build-a-card-of-edited-saves), and loaded in PCSX-Redux: `e015-party-items`, with `07 8E 90 91 92 93 95 96` from 0x2A4, and `e015-setup`, with `02 01 01` from 0x1E14.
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
- **Change:** each card holds the save edited in place with `build-card`, and was loaded in PCSX-Redux with [`load-card`](../../docs/tooling-emulator.md#load-a-card-into-pcsx-redux). RAM from 0x801B8000 was compared with the card after each press:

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
- **Change:** none. The handlers of the script commands were read in the dump, and [`suikoden-events`](../../docs/tooling-events.md#list-what-suikodens-event-scripts-do) was written from them.
- **Bytes changed:** none. Results:
  - **Commands.** E010's two tables are parts of one, at 0x80171718, of 82 entries. A command byte is an index into it. 0x09 sets flags and 0x29 clears them, each with a byte number and a mask; 0x16 sets bits from save offset 0x504; 0x45 recruits a character by number; 0x1F and 0x20 add a character to the party and remove one; 0x49 gives an item; and 0xFD ends a script. Command 0x3D runs a function in the area file. Those functions ran in a CPU emulator to count the script bytes that each reads.
  - **Area files.** An area's file is loaded at 0x80010000. Its first word points at a header, whose third word points at a table of screens, 0x10 bytes each: the address of the screen's events, and their count. An event is 0x18 bytes. Its word at 0x10 points at a trigger, a list of conditions that ends with 6, and its word at 0x14 at a script. Conditions test flags, recruitment, the party, items, money, and a random number. Condition 0x14 compares the byte at save offset 0x2B8, the castle level that the HUD names.
  - **Decoding.** 86 area files hold 4,714 event records. 4,713 decode to their end with only known commands, and the other one has zeros for its trigger and script. In three places, a jump lands inside another command's arguments, and their results may be wrong.
  - **Flags.** The scripts and triggers name 672 flags, in 101 bytes from 0x414 to 0x4FE. 136 belong to objects such as chests, 128 of them with an item. 48 are set and never tested by a trigger or a script. Four more bits, in 0x504 and 0x509, are set by command 0x16.
  - **Recruitment.** Characters 0x00 to 0x6B, 108 of them, have a recruiting command. File `VAAD` recruits all 108 in one script, which may be a test. 104 are recruited elsewhere too. Numbers 0x6C and 0x6D only join and leave the party.
  - **Check against the saves.** The eight RAM dumps hold up to 12 set flags. All of them are flags that a script sets. Every bit that turned on between two states is set by an event of area `VA1`, the area that every state is in. For example, 0x414 bit 7, new in state 002, is set only by event 2 of screen 2, where that state stands.
- **Conclusion:** the list of flags comes from the disc, and the saves agree with it. What each flag means isn't described yet, and no event was run to test one (status: hypothesized). The conditions that hide or show a screen's people weren't read, nor were the files of the army battles, which may change recruitment by themselves. Three files of folder `15_AREA.Z`, `VZ7`, `VZ8`, and `VZV`, have a header with no maps, and weren't read either. Correction: the script missed 56 events of `VB3`, with ten more flags ([E036](#e036-search-again-for-what-the-first-searches-missed)).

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
- **Change:** none. [`identify-disc`](../../docs/tooling-disc.md#identify-a-disc-image) read the image, and its CRC-32 was then searched on [Redump](https://redump.info/), which has moved there from redump.org.
- **Bytes changed:** none; this is an identification, not a pair. Results:
  - The image is 590,119,152 bytes: 250,901 raw sectors of 2,352 bytes, Mode 2.
  - CRC-32 `e0df06e0`, MD5 `0a5aaa5aaa7649b1cb48a900f1649c8c`, SHA-1 `409453aaedfb6bb7d5bb8a228cce5f04b7c35ee0`.
  - `SYSTEM.CNF` boots `cdrom:\SLUS_002.92;1`. The volume identifier is empty.
  - The search opened [disc 7712](https://redump.info/disc/7712), Suikoden (Rev 1), USA, serial SLUS-00292, one track. Its size, sector count, CRC-32, MD5, and SHA-1 all match the image.
  - A search for the serial lists one other disc, [disc 1234](https://redump.info/disc/1234), the first release. It has 250,908 sectors and CRC-32 `5cb74712`, so it doesn't match.
- **Conclusion:** the image is the North American Rev 1 release, as Redump disc 7712 records it (status: verified).
