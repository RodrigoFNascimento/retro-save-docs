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

## E035: Find what sets the rest of the event flags, and run the programs

- **Date:** 2026-12-30
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002), the 41 flags that nothing was found to set, the 40 flags that programs set and no run had, and the three flags that E034 left. For the battles of `VD07`, the card of E028 too, which starts their scenes.
- **Change:**
  - The world map's files, `WA` to `WK`, were read as area files. They have the same format, and `suikoden-ii-events` now reads them, except `WF`, which has another format and which nothing loads. The commands that load an area were read from the table at 0x800ECBB0, and listed for every area, world map, and program.
  - Every file of the disc was searched for code that writes a flag byte, in two independent ways, with the flags whose program was known as the control.
  - Each event that starts a program ran from an edited save. Writes to RAM ended the battles, the duels, and the army battles, and set the winnings of the dice games.
- **Bytes changed:** results:

  | Flags | What sets them | What the run needed |
  | --- | --- | --- |
  | 28 new flags at 0x20DC to 0x20E0, and 0x20BE bit 2, 0x214E bit 7, 0x214F bit 0, and 0x217D bit 1 | The scripts of the world map, most when the party enters a place | Nothing. Only 0x20DF bit 6 (`WD:0:25`) was started by hand. |
  | 0x2180 bit 3 | `EB_VE02`, when its battle is won | Someone put on the screen |
  | 0x212A bit 5 | A routine that `VK26:0:13` calls | At least 108 characters recruited |
  | 0x20FE bit 4 | `SEI`, when its battle is won. Losing it sets bit 3. | The enemy's HP lowered |
  | 0x20F6 and 0x20F7, bits 0 to 6 | `HWINDOW` and `HSOUND`, from `VK14:0:45` and `VK14:0:48`. Eight of these bits weren't on the page. | The seven sets in the bag |
  | 0x20EC bit 7, 0x20FF bit 6, 0x213B bit 1, 0x213D bit 4, 0x2144 bit 2, 0x20EF bit 2, 0x214D bit 4 | `VF05:0:46`, `VD14:0:0`, `VD06:10:25`, `VK29:0:63`, `VD01:0:26`, `VH10:5:12`, `VB08:4:7` | A party and items, but no help |
  | 0x20EA bit 5, 0x2146 bit 2 | `VF07:2:5`, `VD02:0:52` | Someone put on the screen |
  | 0x20C2 bits 2, 5, and 6, and 0x20FD bit 0 | The duels of `VA24:0:4`, `VA24:0:15`, and `VD02:0:31` | The HP of a side lowered to lose, and a branch chosen in `VD02:0:31` |
  | 0x20B5 bit 7, 0x2152 bit 6, 0x2153 bit 1, 0x2120 bit 5 | Army battles 3, 1, 2, and 8 | Their end written to RAM |
  | 0x20B8 bit 7, 0x2184 bit 5 | The dice games of `VC23:0:3` and `VH02:1:42` | The winnings written to RAM |
  | 0x2184 bit 6 | The same game, when the hero has less than 100 potch | Nothing |
  | 0x2109 bits 5 to 7, 0x210A bit 0 | `LUC1` and `LUC2` | The leaders below, and the enemy's or the party's HP lowered |
  | 0x2164 bit 4 | `VE08:3:10` | The script moved past the fade at which the game stopped |

  Other results:
  - The battles of `VD07` stopped the game in E034 because the save had no leaders for the two extra fighting groups. The first scene reads them from 0x800622DD. With leaders and members there, both battles play to the end, and all four flags of their results went on. These runs also used the interpreter. The first scene needs them before it starts.
  - `LUC2` sets 0x210A bit 0 only when the enemy is beaten while its HP is a third of the full or more. Otherwise it sets 0x2109 bit 7.
  - The dynamic recompiler of the emulator hides reads from bad addresses, and the console then goes blank with all registers 0. With the interpreter, the same crash shows the address of the instruction in `epc`.
  - `IPRG_A3` sets 0x20C2 bit 3 instead of bit 2 when the duel is lost after three rounds or more in which the hero made the same choice. The scene that follows asks why the hero didn't fight, so the choice is to defend. This comes from the code and the text only.
  - The main program sets 0x2140 bit 7 at 0x80090C34, back on the world map with 0x218F bit 2 set. The maps' scripts clear it. This comes from the code only.
  - The control found 39 of the 45 flags whose program was known. The same search found nothing for the other 32 flags, and no other script command writes a flag than 09, 0A, 61, and 62.
  - The world maps load 54 areas. `1F` with mode 0 or 1 loads an area, and 56, 0D, 23, and 2A name one too. Nine of the 233 areas have no loader: `VB20`, `VB21`, `VE11`, `VE12`, `VE17`, `VH17`, `VJ06`, `VJ12`, and `VK28`. This corrects E034, which counted 50, because it read neither the maps nor the other commands. `VH13` to `VH16` load only each other.
  - `VJ18` and `VJ20` to `VJ24` are loaded only from each other. Nothing else on the disc leads there.
  - These stayed off, and their rows keep the status that the code gives them: 0x20C2 bit 3, 0x20FD bit 1, 0x20B9 bit 7, 0x2121 bit 5, 0x20EE bits 1 to 5, 0x2147 bit 4, 0x2144 bit 5, 0x213E bit 1, 0x2100 bit 5, 0x218E bit 6, 0x2140 bit 7, 0x216E bit 3, and 0x210A bit 2. Where their runs stopped:
    - Army battles 5 and 9 didn't end by the writes that ended the others.
    - The scene of the dances waits at command 36 for a file that never loads. `ODORIKO` sets a flag after a dance with no missed step and a small enough error, which matches what the scene's text asks for.
    - `VG03:0:31` gets through its battle with the interpreter, but not into the branch with the flag.
    - `VD07:0:23` starts after the second battle, and then waits for a scene that doesn't end.
    - `VD16:0:42` ran, but its dice game never opened. The puzzle of `VD06:11:2` ran, and its flag stayed off.
- **Conclusion:** the scripts and programs of the table set those flags (status: verified, for those that [Event flags](event-flags.md) marks so). Nothing on the disc sets the other 32, and nothing leads to `VJ18` or `VJ20` to `VJ24` (status: verified, by two searches with controls for the flags, and by a search that found the loaders of the other areas).

## E034: Run the last scenes that scripts set flags in

- **Date:** 2026-12-30
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002), and the 27 flags that E033 left hypothesized although scripts set them.
- **Change:** each flag's event ran again from an edited save, as in E033, with a screenshot wherever it stood still, to find what the scene lacked. The runs then changed only that. The handlers of the commands at which scenes stood still were read from the table at 0x800ECBB0, one word for each command. Every `.BIN` file of the disc was searched for the script command that loads the areas `VJ18` to `VJ24`.
- **Bytes changed:** 24 of the 27 flags went on. 17 did without help:

  | Flags | Event | What the scene needed |
  | --- | --- | --- |
  | 0x2162 bit 6, 0x2125 bit 4, 0x216B bit 5, 0x20F9 bit 4, 0x2158 bit 1, 0x2157 bit 1 | `VE03:0:11`, `VK22:0:25`, `VG13:0:14`, `VD17:0:58`, `VE07:1:32`, `VE07:1:22` | A party of the hero alone. Command 27 waits until every follower has walked back to the hero, which never ends for one who has no sprite on the screen. |
  | 0x20B8 bit 2, 0x2147 bit 1, 0x216C bit 1 | `VC06:1:17`, `VD05:0:43`, `VG13:0:25` | A start some tiles from the trigger, so that an exit on the same spot didn't fire, or a file had time to load. |
  | 0x20C9 bit 0, 0x20BF bit 1 | `VI12:1:17`, `VC27:0:2` | Both of these. |
  | 0x20E6 bit 3 | `VF07:4:6` | Both, and the last answer. |
  | 0x2128 bit 5, 0x215E bit 2 | `VK10:0:402`, `VH06:0:31` | The hero alone, and the last answer. |
  | 0x20AF bit 2 | `VC04:1:38` | Every other flag off. |
  | 0x217F bit 0 | `VH11:0:85` | Triangle, to leave the shop that the script opens. |
  | 0x20BF bit 0 | `VC25:0:1` | Six members, and an answer in each of the two menus that choose the party. |

  Seven went on with help:
  - 0x20AE bit 0 (`VA06:1:31`), after someone was shown, and 0x2144 bit 7 (`VD01:1:64`), after steps past commands that stood still.
  - 0x210A bit 1 (`VD07:0:17`), after the members of the two other fighting groups were written to 0x800622DD.
  - 0x2186 bits 0, 2, and 3, and 0x2188 bit 7 (`VJ18:5:3`, `VJ21:4:3`, `VJ22:4:3`, and `VJ24:4:12`), after the entry of the battle module that the scene loads was replaced with that of another one.

  Three stayed off: 0x216E bit 3 (`VG03:0:31`), 0x2164 bit 4 (`VE08:3:10`), and 0x210A bit 2 (`VD07:0:23`). Each failed at the battle in its scene: the game stopped in the first two, and the third never got there. Six members, the hero alone, other flags, and the fighting groups in RAM didn't help.

  Other results:
  - Scenes of `VJ21` to `VJ24` ask for battle modules 0x44 to 0x47 of a list at 0x800EB6D4 that ends at 0x42, so the game tries to read a file that isn't there, again and again.
  - The scripts that load the areas `VJ18` and `VJ20` to `VJ24` are all in those same areas. That doesn't show that they can't be reached: no script loads 50 areas of the disc, and towns that the story visits are among them. How the world map loads an area wasn't read.
  - 0x2128 bit 0, which E033 had set with help, went on without it.
- **Conclusion:** the events set the 24 flags (status: verified, seven of them with help). The battles of `VJ21` to `VJ24` can't load on this disc (status: verified). These areas and `VJ18` may be a dungeon that was left out of the game (status: hypothesized).

## E033: Read the branches of the scripts, and run the events again

- **Date:** 2026-12-30
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002), the disc's area files and programs, and the flags that E030 left hypothesized or verified with help.
- **Change:**
  - `suikoden-ii-events` stopped at the first end of each script. The branches of a script follow that end, so it now reads them too: 10,006 more commands, in 633 events. It also reads the triggers that test where a person stands. Only two triggers can't be read, `VB18:0:75` and `VB18:0:76`.
  - `run-suikoden-ii-events` ran 644 events on up to 12 emulator copies at once. The edited saves held the items and the times that a trigger asks for, and the script answered the questions. Writes to RAM showed people who were missing, left the enemies of long battles with 1 HP, and made a script take the branch that sets the flag.
  - For the flags that only programs set, and those that nothing sets, an event that tests the flag ran with it on and off, twice.
  - The code of every program was searched for writes that the first search missed: those with a computed mask, and those that two branches share.
- **Bytes changed:** the flags at 0x20A9 to 0x21CB. Results:
  - The branches set 119 flags that E030 had no setter for. Scripts set 1,420 flags in all.
  - 247 events set all their flags from their own trigger. 131 did after someone was put on the screen, 17 in a chosen branch, 72 after a step past a command that stood still, and 30 when started by hand. 92 set some of their flags in any one run, most because their branches set different ones. 55 set none, and the game stopped in 13 of them.
  - Of the 198 flags that E030 verified with help, 110 went on without it. With E030, 1,120 of the flags that scripts set went on without help and 273 with it. 27 stay hypothesized.
  - 22 of the 41 flags that nothing sets, and 29 of the 45 that only programs set, decided whether an event ran, both times. 5 more of the 45 were set by the import in E021.
  - `ODORIKO` sets the flags at 0x20EE bits 1 to 5, one for each dance, `HWINDOW` and `HSOUND` set 0x20F6 bit 0 and 0x20F7 bit 0, and `VF05`, `IPRG_D`, `LUC1`, `VD01`, and `IPRG_D2` set one each. These come from the code only.
  - The byte at 0x21A8 holds no flags of the story. Codes in the text of a message set and clear its bits, and scripts wait for them with command 51, set and clear them with 4F and 50, and test them with conditions 13 and 14. This corrects E030, which found no script that names them.
- **Conclusion:** the setters in [Event flags](event-flags.md) are what the scripts do in the game (status: verified, for the flags that the page marks so). 0x21A8 carries signals between the messages and the scripts.

## E032: Test the last three bits of the characters' flags in battle

- **Date:** 2026-12-30
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002), on the mountain path of `VB08`, with six members: the hero, Gengen, Tuta, Flik or Futch, Viktor, and Viki.
- **Change:** a save state was kept at the first menu of a random battle. From it, a write to RAM changed one bit in `character_flags` for some or all of the six, and the party fought with Auto.
  - 0x40 of the first byte: an enemy's record has a number at 0xB0 that says how it picks its target, and the chance of that at 0xB1. In the code of the round, which a battle loads after the menu, only number 4 reads the bit. A write to the jump table at 0x8002B650 gave every enemy that way. The six had level 5 and 999 HP. Nine rounds ran with the bit on everyone but Gengen, and eight with it on no one.
  - 0x80 of the first byte, and 0x80 of the second: rounds ran with the bit on all six and without it, twice each, in two battles. The list of the round's actions, from the pointer at 0x80197B98 in RAM, was read each time.
  - A search of every file of the disc for code that reads the second byte.
- **Bytes changed:** the edits above. Results:
  - With 0x40 on everyone but Gengen, Gengen lost 59 of the 65 HP that the party lost. Without it, the losses fell on all six: 14 of 61 on Gengen. The rounds that hit others began before the write to the jump table.
  - Each action holds a number at byte 4 that the code picks from the range of the attacker's weapon. Without 0x80 in the first byte, the numbers of the party's attacks were 2, 0, and 3 in one battle, and 2, 0, 3, and 2 in the other. With it, they were 3, 0, and 0, and 3, 0, 0, and 0, as the code gives for the longest range. The enemies' numbers didn't change. No difference in the damage or the targets showed, and what the number changes on the screen wasn't found.
  - 0x80 in the second byte changed nothing in the list. 34 places in the code read the second byte, and all of them keep only 0x0F or 0x60 of it. In the first save, the bit is on for the IDs from 84 to 124, and for no one else.
- **Conclusion:** 0x40 of the first byte keeps large men from being picked by the enemies that choose their target this way, and 0x80 gives an attack the longest range when the code picks its number (status: verified). 0x80 of the second byte marks those who don't fight, and nothing was found to read it.

## E031: Put unappraised items in the bag

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` wrote 11 items to 0x1680: `02 10`, `01 40`, `02 40`, and `01 20`, each of them again with 8 added to the category, such as `02 90`, and `06 00`, `01 80`, and `06 90`. The menu's item page was then opened.
- **Bytes changed:** the edits above. The page listed Flaming Arrows, Leather Hat, a Fire rune, Failure Urn, and Octopus Urn by name. It showed the antiques with 8 added as "? vase", and the others with 8 added as "? ornament". Opening the page sorted the bag, with the unappraised items last.
- **Conclusion:** 8 added to the category marks an item that hasn't been appraised (status: verified).

## E030: Read the event scripts and run the events

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002), the disc's 233 area files, and the code of the main program that runs their scripts.
- **Change:**
  - `suikoden-ii-events` read every area file: 21,618 events, whose scripts and triggers name 1,504 pairs of a flag byte and a mask. Only 31 triggers couldn't be read.
  - A scratch script ran 1,117 events that set flags. For each, it loaded a save state, wrote a whole edited save to RAM, put the hero where the trigger asks, and pressed the buttons through the scene. The edits set the flags that the trigger needs and cleared the ones that the script sets.
  - When a script waited for someone who wasn't there, the script was stepped past that command by a write to RAM, but never past one that sets a flag. When the trigger didn't hold, a write to RAM started the event.
  - For 145 flags that triggers test and nothing sets, an event that tests the flag ran twice, the second time with only that flag changed. When it ran only the first time, the pair was repeated.
  - All 766 bits that no script and no program names were set, before six scenes that ran with and without them.
- **Bytes changed:** the flags at 0x20A9 to 0x21CB. Results:
  - Scripts set a flag with command 09 and clear it with 0A, by the number of the byte and a mask. Byte N is at 0x20A9 + N. Commands 61 and 62 do the same for a second list, at 0x21B1 + N, most of them for chests. Clearing with the mask FE writes 0 to the byte.
  - 638 events set all their flags from their own trigger, and 21 set some of them. 181 more set theirs with the help described above. 277 didn't get to their flags, some because the game stopped: the test save lacked something that the scene needs. Between them, they set 761 flags unaided and 198 more with help. 327 other flags that scripts set stay hypothesized.
  - Of the flags that nothing sets, 95 decided whether their event ran, both times. For the others, most of the events run while the area loads, and no difference showed.
  - 757 of the 766 unnamed bits kept their junk, and the scenes were the same. The other nine are in 0x21A7 and 0x21A8, and went back to 0. The code that shows messages sets and clears bits there itself.
  - The bytes at 0x21A9 to 0x21B0 and at 0x21CC to 0x21CF kept junk in E022, and no script or program names them.
  - The scripts give items with the same two bytes as the bag. The names of what they give show the kinds: 0 is medicine and other goods, 1 armor, 2 runes, 3 plants and animals for the farm, 4 antiques, 5 books, plans, and sets, and 6 dishes.
- **Conclusion:** `event_flags` and `chest_flags` hold one flag in each bit (status: verified). [Event flags](event-flags.md) gives the meaning and the status of each.

## E029: Arrange the army's units

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made saves with these values, and with all characters recruited:
  - In front of the map in Apple's room, `VK07` event 3:188, which opens the screen that arranges the units, `TEAMCHG`. The 28 bytes at 0x2AA were `00 02 01`, then 25 others, or the same with 0 and 1 swapped, or all `FF`.
  - Before the army battles that events 0:46 of `VB02` and 0:1 of `VJ14` start, with several values at 0x29A.
- **Bytes changed:** the edits above. Results:
  - With `00 02 01`, the screen listed Shu and Tai Ho in the hero's unit, and Klaus and Yam Koo in Viktor's. With 0 and 1 swapped, the two pairs had changed places. Apple was in the third unit, Ridley's, both times. The values stayed.
  - With all `FF`, the screen gave everyone a unit when it opened, and wrote it: `00 02 04 00 09`, and so on. One byte stayed at `FF`.
  - The battle of `VJ14` did the same. It filled the empty bytes with units, partly different ones each time, from 0 to 16, and kept units that the save had. In the code, a number from 16 on becomes -1 when it is read.
  - The battle of `VB02`, the first one, kept the bytes as they were. Its units were the same with all of them.
  - The first 16 bytes, at 0x29A, were 0 in the first save, and nothing changed them. What they are for wasn't found; the leaders of the units, such as Viktor, may own them.
  - The script command 2A starts an army battle, and its first argument is the number of the program, `WAR_01` to `WAR_15`.
- **Conclusion:** `war_units` holds the unit of each person in army battles (status: verified).

## E028: Fight the three battles that share one enemy's HP

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made saves on screen 0 of `VD07`, with the flags of event 0:4, which leads to the first battle, or of event 0:17, which leads to the second. The second had 1,234 or 2,345 at 0x1FA2. All characters had level 60 and 999 HP. An earlier scene lets the player pick three groups. The first two are in RAM at 0x800622DD, outside the save, so a write to RAM put three characters in each while the save loaded.
- **Bytes changed:** the edits above. Results:
  - Without the two groups, the game stopped in the middle of both scenes. With them, both battles started.
  - In the second battle, Luca's HP was at 0x80145DA6 in RAM: 1,234 in one run, and 2,345 in the other, before the first attack.
  - The battle ended soon. In two runs that started with 2,345, 0x1FA2 changed to 2,145 and 2,126 at its end. In the runs that started with 1,234, it stayed at 1,234.
  - The first battle left 0x1FA2 at 0 while it lasted. It didn't end within the run. In the code, `LUC1` writes the HP at its end, and `LUC3` reads it for the third battle, as `LUC2` does.
- **Conclusion:** `enemy_hp` keeps the enemy's HP from one of these battles to the next (status: verified).

## E027: Test what the guides count: trade profit, and the hours of Clive's quest

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** the event scripts were searched for what the [guides](README.md#mechanics) count. `build-card` then made these saves:
  - In front of the trading post of E018, with its prices and goods. One good was bought for 1,000. Then a write to RAM changed its average price at 0x1C70 to 100, and the good was sold.
  - In front of Gordon in `VF03`, event 13:18, with 49,999 and with 50,000 at 0x1F68, and the flags that the event needs.
  - In front of event 0:37 of `VJ17`, part of Clive's quest, with 19:58, 20:01, and 23:00 as the play time, and the flags that the event needs.
- **Bytes changed:** the edits above. Results:
  - Buying left 0x1F68 at 0. Selling changed it from 0 to 900, the profit. In the code of `KOUEKI1`, it stays between 0 and 65,535. A loss is subtracted.
  - With 49,999, Gordon spoke of what was missing and opened his trading post. With 50,000, he praised the hero's business sense, and his son took the shop over. The event compares timer 9 with 13:53:19, which is 49,999 seconds. So the trade profit has the place of a timer's seconds.
  - At 19:58, bit 7 of 0x2102 stayed 0. At 20:01 and 23:00, it became 1. The number at 0x1AC6 became 1 and 19: one for each 10 minutes over the limit.
  - Code only: the same routine runs in `VH02` with 11 hours, in `VE02` with 13, in `VI01` with 14, and in `VD19` with 15. Every event of the quest needs bit 7 of 0x2102 to be 0.
- **Conclusion:** the seconds of timer 9, at 0x1F68, hold the profit from trade (status: verified). Bit 7 of 0x2102 ends Clive's quest, which is lost when the play time passes the limit of its next place (status: verified for the last place).

## E026: Run away, set the party and the money aside, and open the last two name windows

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made these saves:
  - Before a battle in North Sparrow Pass: 3 and 99 at 0x1F93, to choose "Run". Also 0, `02`, and `5A` at 0x1F9D, to win. Before those rounds, a write to RAM changed what the KillerBee drops to `02 30`, `04 30`, `01 30`, or `08 30`, with the highest chance.
  - In front of the race with Stallion in `VE01`, event 1:29: 10, 50, and 255 at 0x1F93.
  - In front of event 0:16 of `VH01`, with 54,321 potch and 7 at 0x1F96, and with 100 potch and 54,321 there. For the second, a write to RAM changed the argument in the script from 0 to 1, which other events use.
  - In front of event 0:64 of `VB02`, with a party of three, the IDs 5 and 6 in the convoy, and `A5` in the 8 bytes at 0x1ABB.
  - At the mole game, with `00 00`, `2A 05`, and `3F 00` at 0x1FDA. The first three modes were played, and writes to RAM set each game's result to won.
  - In `VE13`, where writes to RAM changed the script of event 0:11 to run the routines that open the name windows. The party had three members, then five.
- **Bytes changed:** the edits above. Results:
  - 0x1F93 went from 3 to 4 after running away, and stayed at 99. In the race, the number at 0x1AC6 became 40 with 10, which is what is missing from 50. With 50 and 255, it stayed. Six areas read the count.
  - The drop `02 30` came once, and set 0x02 at 0x1F9D. With this bit set, it never came. `08 30` set 0x80. The others didn't come in these battles. In the code, only drops of kind 3, the farm's seeds and animals, have a bit: 0x01 shifted left by the ID less 1.
  - The money went to 0x1F96, and 0 remained. The other argument gave 54,421 potch and left 0 at 0x1F96.
  - The party became the hero alone, and 0x1ABB held `01 1C 16 00 00 00 05 06`, the party and the convoy.
  - A won game of moles added 1 to the 2 bits of its mode: `01 00`, `04 00`, and `10 00` from 0, and `2B 05` and `2E 05` from `2A 05`. With `3F 00`, nothing changed.
  - The script command 1E runs a routine of the area, with a list of arguments. No script on the disc uses it for the window that writes 0x1A1B, or for the one with three names.
  - Opened anyway, the first window had no title. It wrote `AA` to 0x1A1B. The second opened only with four or more members. Its message was a row of wrong letters, as if left in Japanese. It wrote `L` to 0x1A5D.
- **Conclusion:** `escapes`, `seeds_found`, `saved_money`, `saved_party`, `mole_prizes`, and `other_name` work as described (status: verified). The game doesn't ask for `other_name` or for the last three of `long_names`: their windows are left over. The spec called the first two `battle_result` and `food_found`, and E020 describes them so.
- **Not tested:** `enemy_hp`. Two attempts to start the second battle of `VD07` from its script failed.

## E025: Test the convoy, the music, and the rumors

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made these saves:
  - The IDs 5 and 6 at 0x163D, at Leona's party page, and in front of Viki with six members in the party. There, a write to RAM opened the save menu, and the game saved to a new file.
  - 0x1A0C at 0 and 1, in front of Viki, whose list was opened and left. While the list was open, 5, 9, or 255 was written to 0x1C38 in RAM.
  - 5, 6, 0, and 255 at 0x1C38, to be loaded.
  - In front of an item shop, with 453 minutes of play: writes to RAM opened the rumor program `UWASA2` in place of the shop's, and gave it person 3, the lowest kind of price, and a limit of 139 minutes. The record of person 3, at 0x19CC, was empty, `02 00 C2 01`, `02 00 01 00`, or `00 A5 01 00`.
  - `A5` in all 36 bytes at 0xA40, through a battle, the status and equipment pages, the save menu, and the party page.
- **Bytes changed:** the edits above. Results:
  - Convoy: Leona's list left out the IDs 5 and 6, which it offers otherwise. In the file that the game saved, 0x212 held `05 06`, after the six members at 0x20C.
  - Pointers: after loading, 0x1642 held one address for each filled place of the party and the convoy, 0xA000 apart, and 0 for the empty ones. The places kept their addresses, whoever filled them.
  - Music: loading a save always put 255 at 0x1C38. With 1 at 0x1A0C, leaving the list made 0x1A0C 0, and started a song. It was song 5 or 9 with these numbers at 0x1C38, and the area's own song with 255. With 0 at 0x1A0C, the song wasn't started again.
  - Rumors: the message window stayed empty, so the shop's screen may lack the texts. The program chose the event at 0x16CE, which was 0 or 13 by then, for the empty record and for the one that was 452 minutes old. The record became the event's number, the same second byte, and `C5 01`, 453. With `02 00 C2 01`, 3 minutes old, it chose event 2 again and kept the record.
  - In all 233 area files, no script opens the rumor program. The command that opens shops, 0x60, never has its number.
  - The 36 bytes at 0xA40 kept the junk.
- **Conclusion:** `convoy`, `menu_convoy`, `party_pointers`, `restart_music`, `music`, `told_event`, and `told_at` work as described. The record at 0xA40 and the second byte of a rumor aren't used (status: verified). The rumors are a feature that this release doesn't reach.

## E024: Test the characters' flags, their temper in battle, and the count of defeats

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002), with the hero, Gengen, and Tuta in the party.
- **Change:** `watch-code` logged every read of the hero's two flag bytes at 0x2C8 and the byte at 0x3E9 through the equipment page and a battle. Code that a battle loads read both, which the search of E020 had missed. That code was read in RAM. Then `build-card` made these saves:
  - Temper: `13`, `23`, and `53` in the byte 0x11 of the fixed data of the three, with 999 HP. They only defended, and the gauges in RAM were read. The code's table predicts 15 more for each hit with 1 and 2 in the high half, and nothing with 5. Then the gauges were set to 99.
  - Stun: `11`, `15`, and `13`, with the routine that gives ailments patched in RAM to give ailment 9.
  - Size: `65` in the second flag byte of Gengen, or of Tuta, at Leona's party page.
  - Kind: Gengen, Tuta, or the hero with a low half of 0, 1, 4, or 6 in the second flag byte, in the bath.
  - `A0` in the second flag byte of Flik and Viktor at the party page, and `A4` in the first one of Gengen, in the back row of a battle.
  - Six battles in which strong characters won with normal attacks, to count defeats.
- **Bytes changed:** the edits above. Results:
  - Temper: the gauge rose by exactly 15 at each hit for those with 1 and 2, and stayed 0 with 5. At 100, a red blaze stood around the characters with 1, and never around the one with 5. In the code, the high half also picks how fast the anger cools, and the value under which it ends.
  - Stun: the three got the ailment with 0x1000 in their state. One turn later, the numbers of turns left were 0, 4, and 2, one less than the low halves. A character with it sits down under a "!?". In the code, 0 makes the character immune.
  - Size: the row after the edited character was empty. So 0x60 takes two places in the party. In the first save, 0x60 belongs to Abizboah, Feather, Sigfried, and Rulodia.
  - Kind: with 0, the character was in the right half of the bath, and with 1 or 4 in the left. The one with 6 wasn't there. In the first save, men have 0, women 1, Vincent and Simone 2, boys 3, girls 4, kobolds 5, animals 6, and Chaco and Sid, who have wings, 7.
  - `A0` and `A4` changed nothing. 0x80 in the second byte belongs to those who don't fight, and 0x80 in the first one to Chaco and Sid. 0x40 in the first byte belongs to 17 large men, such as Viktor and Humphrey, and battle code leaves them out when it picks someone at random.
  - Defeats: the numbers at 0x22 of the three records rose by 5, 6, 4, 5, 4, and 6 together, against 5, 6, 4, 5, 5, and 6 enemies. `watch-code` found the code that adds: after the battle, `BP0_AFT` takes the member that each enemy's record names, and skips an enemy without one. It stops at 65,534.
- **Conclusion:** the byte 0x11 is the character's `temper`. The low half and the bits 0x60 of the second byte of `character_flags` hold the kind and the size. `defeats` counts the enemies that the character defeated (status: verified). An enemy that names no member counts for no one, as in E011. What the other bits of `character_flags` do is known from the code only.

## E023: Test the growth, the rune affinity, and the item limits of the characters

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made these saves for the hero, ID 1, whose fixed data starts at 0x3D8:
  - Growth: level 2, 30,000 experience, 50 in every attribute, and 100 maximum HP. The first four bytes were `71 71 71 71`, `77 11 77 11`, `77 77 11 11`, or `11 11 11 17`. Each save won one battle, which gave 30 levels at once.
  - Affinity: in front of a rune shop, with 28 runes in the bag, all of 0x3E0 to 0x3E3 was 0 but for one half byte. The shop greys out the name of whoever can't bear the chosen rune.
  - Single runes: the same, with one bit set in 0x3DC to 0x3DF. The code reads these four bytes as bits, and a table in the game's data gives the rune of each. Written before the test: bits 1 to 4 are for runes 11, 13, 14, and 18, and bits 5 to 20 for runes 39 to 54.
  - Limits: the hero wore something in every place, and had runes in all three slots. 0x3E4 was `00`, or one of its bits. The rune shop and the equipment page were opened.
- **Bytes changed:** the edits above. Results:
  - Attributes with 7 rose by 89 to 103 in 30 levels, and those with 1 by 29 to 38. The order is STR, MAGIC, PROT, M DEF, TECH, SPEED, LUCK, and HP. HP rose by 366 with 7, and by 173 to 187 with 1.
  - The eight half bytes at 0x3E0, from the high half of the first byte, opened the runes 1 and 2 (Fire, Rage), 3 and 4 (Water, Flowing), 5 and 6 (Wind, Cyclone), 7 and 8 (Earth, Mother Earth), 9 and 10 (Lightning, Thunder), 12 (Resurrection), 16 (Darkness), and 17 (Blue Gate).
  - The bits 2, 3, 5, 8, and 20 opened exactly the runes 13, 14, 39, 42, and 54. The bits 1 and 4 opened 11 and 18 only when the character's affinity wasn't 0 either.
  - With 0x01, 0x02, and 0x04 at 0x3E4, the helmet, the armor, and the shield were grey, and couldn't be taken off. With 0x08, 0x10, and 0x20, the runes of the head, the right hand, and the left hand were. With 0x40, 0x80, and 0xC0, so were the first one, two, and three of the other things.
- **Conclusion:** `growth`, `special_runes`, `rune_affinity`, and `item_limits` work as described (status: verified). Every byte of `special_runes` was 0 in the first save. No code was found that reads `unknown_11`.

## E022: Fill the gaps with junk, and test the sound, the card slot, and the town list

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002). The scripts of every program and area file were searched for code that uses each gap, and none was found.
- **Change:** `build-card` edited these saves. A write to RAM opened programs of the castle from the hall.
  - Gaps: `A5` in all 167 bytes of the 25 gaps between known fields, and in 0x1A0D to 0x1A11. A second save had the same edits but no junk.
  - 0x1FA4: the load menu's hours at 0x216 were 5, 300, and 999, and the save's own hours 7.
  - 0x1C2F: 0, 1, 2, and 7, with `7F` or `01` at 0x20F7, in the program that picks the sound of the menus.
  - 0x1C33: 0 and 1, in the save menu.
  - 0x2062 on: `80` in 48 bytes, then `C0` from the seventeenth byte on, then `40` in the first 16.
  - 0x1A0C: 1 and 2.
- **Bytes changed:**
  - The gaps kept the junk after the party page, the library, the suggestion box, the restaurant, the telescope, the bath, Viki's list, the mole game, the fishing game, and a won battle. The screens were the same as without junk. The game saved it to the card unchanged. The storehouse and the army page didn't open this way, with junk or without. A new game has `01` at 0x1AFA and 0x1AFD, and nothing changed those.
  - 0x1FA4 held 5, 300, and 999 after loading.
  - The program showed one elf for the first sound, and one more for each bit of 0x20F7. The one on the block was red for 0, blue for 1, purple for 2, and white for 7. Another one was chosen and the program left: 0x1C2F went from 7 to 6.
  - The save menu opened on slot 2 with 1 at 0x1C33, and on slot 1 with 0. Choosing the other slot wrote 0 and 1.
  - Viki's list left out each town whose byte had 0x40, even with 0x80. Its code lists the numbers from 0 to 0x2A. It sets 0x40 itself for 0x03 to 0x06, 0x08, 0x0F, 0x18, 0x21, and 0x26, and for 0x1E and 0x28 until an event flag is set. The list has Ryube, Toto, and the places near them under other numbers. Scripts set 0x40 for groups of towns and clear it later.
  - The code that enters an area accepts town numbers up to 0x46, and no area has one from 0x30 to 0x46.
  - 0x1A0C kept 1 and 2 after loading, so entering an area doesn't clear it.
  - In the battle, against six enemies, the number at 0x22 of the record rose by 3 for the hero and by 2 for Tuta.
- **Conclusion:** the gaps are unused, and `loaded_hours`, `sound_set`, `card_slot`, and bit 0x40 of `town_flags` work as described (status: verified). 0x1610 is where the record of character ID 84 would be, who doesn't exist. When 0x1A0C matters, and why `defeats` misses some enemies, isn't known.

## E021: Import a save of Suikoden into a new game

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958, with a save of Suikoden, North America, Rev 1.
- **Starting point:** Suikoden's `004-first-save` and a new game of Suikoden II. The code of `270_BOOT/G1LOAD.BIN` was read first, to predict each result.
- **Change:** `build-card` edited the Suikoden save: `01` at 0x42D, for the event where Viktor and Flik join near the end, `03` at 0x1D7A and 0x1D7E, for Gremio and Pahn, who are recruited and gone for good, `01` at 0x1DB6, for Sheena, `08` at 0x443, and `BBB` as the castle's name. That save has 6 recruited characters. In a first import, Suikoden's hero had one letter, and in a second, the six letters `AAAAAA`. The new game's hero had the same name each time. A third new game declined the import.
- **Bytes changed:**
  - 0x213F went to 0x37 with the first save, as predicted, and to 0x3F with the second.
  - 0x1F92 went to 6, the number of recruited characters.
  - The name at 0x1A96 became `AAAAAA`, and the first letters of the one at 0x1AA8 `BBB`. The game writes only the letters that the name has: with one letter, the rest of `McDohl` stayed.
  - Next to the game without an import, the records of 16 characters had higher levels, with other HP, MP, and attributes: IDs 2, 3, 5 to 9, 10, 12 to 14, 41, 53, 67, 73, and 82. In the code, a level above 50 in Suikoden adds to the level here, and a sharper weapon and some runes carry over.
  - In the code, bit 0 of 0x213F needs Sheena's bit for recruited, bit 2 Gremio's for gone, bit 4 Pahn's for gone, bit 5 the flag at 0x443 bit 3, and bit 3 that the first 8 letters of both heroes' names are the same. Bit 1 stands for the import itself. The code skips all of it for a save where 0x42D bit 0 is clear.
- **Conclusion:** `imported_recruits` and the six flags at 0x213F work as described (status: verified). The flags in the scripts that test 0x213F bit 2 are in Gregminster, where Gremio is met or not.

## E020: Edit the characters' fixed data, and read the last small uses

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** the bytes from 0x2C8 to 0x9AD were found unchanged in `280_GAME/ALL.BIN`, and the main program's code that reads them was followed. `build-card` then made saves with other values for the hero, ID 1:
  - `01 01 01` or `64 64 64` in place of `28 01 19` at 0x3E6. The status screen was opened.
  - `00`, `02`, or `FF` in place of `0A` at 0x3E5, in front of the armor shop of E018.
  - `10`, `23`, or `00` in place of `13` at 0x3E9, `FF` at 0x3E4, and other values at 0x2C8 and 0x2C9. The status screen was opened.
  - Six stones that raise attributes in the bag. One was used on the hero.
- **Bytes changed:** the edits above. Results:
  - The game kept the edited bytes after loading. So the table is part of the save, and a save can change it.
  - The hero has level 2. With `28 01 19`, only the right hand's rune slot was open. With `01 01 01`, all three were open, and with `64 64 64`, none. So these are the levels that open the slots of the head, the right hand, and the left hand.
  - With `00` at 0x3E5, the hero couldn't wear a piece of head gear. With `02` and `0A`, he could, and with `FF`, he couldn't. In the code, the low 2 bits hold the helmets' type, the next 3 the armor's, and bit 0x20 the shields'.
  - The other edits changed nothing on the screen.
  - The Stone of Magic raised the hero's magic by 1, and 0x9C1 went from 1 to 2. In the code, this signed byte for each character ID is added to an attribute for one kind of equipment, and one of the scripts' conditions compares it with a number.
  - Code only: the eight half bytes from the start of a character's 18 bytes are read by the number of an attribute when a level is gained. The half bytes from 0x08 are read by the kind of a rune, and 0 keeps the character from bearing it. The byte 0x0C has bits that allow some items.
  - Code only: `TEAMCHG` and the army battles use a signed byte for each commander from 0x29A, with the unit that the commander is in, or -1 or -2. Values from 16 on are changed to -1.
  - Code only: 17 areas copy the eight IDs of the party to 0x1ABB before the player picks another party. Five areas put the party's money at 0x1F96 and give it back later, up to 999,999. The program `LUC1` writes an enemy's HP to 0x1FA2, and `LUC2` starts with it. `BP0_AFT` has one bit at 0x1F9D for each food that a battle can give once. Four battle programs write 0x1F93, which areas compare with a number. The main program plays the music with the number at 0x1C38 in place of the area's, unless it is 255.
- **Conclusion:** `head_level`, `right_level`, `left_level`, `armor_types`, and `friendship` work as described (status: verified). The meanings from code only have the status hypothesized.

## E019: Set the party's ailments

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made saves that start beside Viki, as in E013. One has `01 02 04` at 0x1662 for the three members, one `08 10 20`, and one `40 80 03`. All have 20 in each member's number at 0x1668, and 20 at 0x1674, or 600.
- **Bytes changed:** the edits above. Results:
  - The menu showed one balloon for 0x01, two balloons for 0x02, and a skull for 0x04. It showed nothing for the other bits.
  - The numbers at 0x1674 fell by 1 each second, and the hero gained 3 of 34 HP within 5 seconds. At 0, bit 0x08 became 0. In the code, the bath sets the bit with 600 or 900 seconds, and members gain HP every 5 seconds.
  - While the hero walked for 120 frames, the numbers at 0x1668 fell from 20 to 2, and each member lost 3 HP. In the code, reaching 0 clears bit 0x04, and leaving the party clears all three values.
- **Conclusion:** `ailments`, `poison_steps`, and `healing_seconds` work as described (status: verified).

## E018: Buy rare finds, trade, and set the running event

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** the code of the shops' programs in `130_SHOP` was read first: `DOUGUYA1`, `MONSYOY1`, `KOUEKI1`, and `UWASA1`. A script opens a shop with its number, which picks the record. `build-card` then made saves that start in front of a shop's counter, with 7 hours and 33 minutes of play, 453 minutes in all, which was written as the time in the records.
  - Item shop 17, in area 11 of zone 8: `C5 01 01 02 03 04` or `C5 01 FF 00 05 00` at 0x173A.
  - Armor shop 7, in area 2 of zone 5: `C5 01 01 02 03 04` at 0x17C4.
  - Rune shop 2, in area 16 of zone 3: `C5 01 05 06 07 08` at 0x17FA.
  - Trading post 7, in area 1 of zone 8: the numbers 1 to 24 at 0x190C, the prices 1,000, 1,100, and so on from 0x1DF2, and 2,000 and more from 0x1C3A. Others have an old time in the record, 1,200 for each price, and 0, 6, or 8 at 0x16CE.
- **Bytes changed:** the edits above. Results:
  - "Rare Finds" in the item shop listed four items, with 1 remaining for the first. Buying it changed its byte to `FF`. In the other save, only the third item was listed, with 5 remaining. The armor shop had 1 remaining, and the rune shop 5, as set.
  - The trading post showed exactly the prices and numbers that were set, in its own order of goods. After one good with ID 0x1B was bought for 1,000, 0x1C70 held 1,000, and the numbers of the goods that the party didn't have became 0. The shop shows this number as "Average price".
  - With the old time, the post changed its goods and prices. The first good cost 4,267 without an event, 4,268 with event 6, and 10,660 with event 8, 2.5 times as much. The program's table has one row for each event, with the good, a change of its number, and its price in tenths. Event 8's row has the ID 0x1B and 25, as predicted.
  - While the trading post was open, its record and prices in the save stayed. In the item shop's code, the numbers and the time are written when the party leaves.
  - The main program checks for a new event in towns after more than 5 minutes of play, which 0x16D2 times. An event has a chance and a length in minutes, and starts at the time in 0x16D0.
  - `UWASA1` tells a rumor of the event at 0x16CE, or a wrong one, and keeps the event's number and the time at 0x19C0 + 4 * N for the person N. No run opened it.
- **Conclusion:** `item_shops`, `armor_shops`, `rune_shops`, `trading_posts`, `average_prices`, `trade_prices`, `event_number`, `event_start`, and `event_check` work as described (status: verified). This replaces the reading of `minute_marks`. `rumors` is read from code only (status: hypothesized).

## E017: Open the restaurant, the suggestion box, the detective, and the two games

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made saves with `06` for all characters and 4 at 0x1ACA, 7 hours and 33 minutes of play. The programs were opened as in E013, from Viki or Barbara, the restaurant by talking to Hai Yo (area 5, screen 2, at 344, 300), the detective by talking to Richmond, and the farm by talking to Yuzu (area 18, at 360, 372). The bytes were compared in RAM before and after.
  - Restaurant: `01 08 0F 0B 1C 24 00` at 0x1BEC, 5 hours and 20 minutes at 0x1BF4. Other saves had `01` to `0C` in the 12 bytes from 0x1BFD, with `00`, `05`, or `7F` at 0x1F9C, and nothing, `09`, or all bits set from 0x1BF8.
  - Farm: the items 5 and 7 of kind 3 in the bag.
  - Suggestion box: 7 hours at 0x1B04, and 23 or 24 minutes at 0x1B06, with 0x1FA8 to 0x1FC6 all `00`, `55`, or `FF`.
  - Detective: a first investigation, one with character 2 at 0x1B4D and 601 seconds on timer 11, and one with 400 seconds.
  - Fishing: `05 10 06 20 07 30 08 40 0A 01 0B 02 0C 03 0D 04` at 0x1FC8.
  - Mole game: a record of 291 at 0x1FD8, and one of -20, with `09 01` or `09 0B` at 0x1FDA.
- **Bytes changed:** the edits above. Results:
  - Restaurant: the menu listed six dishes in the order of the bytes. In the code, a dish's byte is 6 times the recipe, plus the seasoning, plus 1, and 0 is an empty place. Opening the restaurant wrote the current time to 0x1BF4 and 0x1BF6. "Make menu" showed the 12 bytes as the numbers of the 12 ingredients, in order, with 10 to 12 cut to their last digit. The seasonings matched the bits: 0x05 gave "No spice" and Salt, and 0x7F gave those, Sugar, Soy Sauce, Mayonnaise, and Red Pepper. With all recipe bits set, the first page had seven dishes. With no bits, it had the dishes 0, 3, 5, and 6, and 0x1BF8 became `69 42`, which are the bits 0, 3, 5, 6, 9, and 14. In the code, the 24 bits from 0x1BF8 also stand for the items 0x2B to 0x42 of kind 5, and the 16 bits from 0x1BFB for the items 0x38 to 0x47 of kind 0.
  - Farm: both items left the bag, 0x1C01 and 0x1C03 went from 0 to 1, 0x1AEF got bit 0x10, and 0x1AF0 got bit 0x04. In the code, items 1 to 4 count in the four bytes from 0x1BFD, and items 5 to 8 in the next four. The bits from 0x1AEE pick the plants and animals to show, 3 bits for each kind but the seventh, which has 4.
  - Suggestion box: with 23 minutes, opening it brought a letter and wrote the current time, and with 24 it did neither, so letters come after 10 minutes. One letter came for the character with ID 0x36, whose two bits went from 1 to 2. With all bits set, no letter came, and the time stayed. In the code, a character's bits count the letters that came, up to three.
  - Detective: a case costs money, writes the character's ID to 0x1B4D, sets 0x08 in the character's 4 bits, and starts timer 11. With 400 seconds, Richmond wasn't there. The scripts of his area compare the timer with 10 minutes. With 601, he gave the result for character 2, 0x1B4D became 0, and the character's 4 bits went from 0 to 1. The low three bits count the results that the player knows.
  - Fishing: the list of records showed 5, 6, 7, 8, 10, 11, 12, and 13 as the numbers caught, for salmon, whitefish, squid, stonefish, shellfish, blowfish, boot, and shrimp. The weights were 0.80, 1.60, 2.40, 3.20, 0.05, 0.10, 0.15, and 0.20, which are the second bytes times 0.05. In the code, a caught salmon, shellfish, shrimp, or whitefish that is kept adds to one of the four bytes from 0x1C05, up to 3.
  - Mole game: "Ultimate Mode" showed "BEST 291". With -20 and `09 01`, a score of 1 was a new record, gave a prize, and changed 0x1FD8 to 1. The bytes at 0x1FDA became `09 02`, as predicted. With `09 0B`, there was no prize, and they stayed. In the code, the high byte counts the prizes of this mode, and the low byte has 2 bits for each of the other three, which weren't played.
- **Conclusion:** `restaurant_menu`, `restaurant_hour`, `restaurant_minute`, `recipes`, `ingredients`, `seasonings`, `farm_shown`, `letters_hour`, `letters_minute`, `letters_sent`, `investigations`, `case_character`, `fish_records`, and `mole_record` work as described (status: verified). `mole_prizes` counts prizes (status: hypothesized).

## E016: Raise the castle's level, and let its people move

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made saves that start at the door of the castle's hall, in area 31 at 560, 746, where a routine runs when the hero enters. They have 31, 32, 63, 74, or 101 characters with `06`, levels 0 to 3 at 0x1ACA, and the flags that the code reads: 0x215F bit 0x01, 0x2138 bit 0x02, and 0x2164 bit 0x40. Other saves changed the time at 0x1ACC and 0x1ACE.
- **Bytes changed:** the edits above. Results:
  - Level 0 became 1 always. Level 1 became 2 with 32 characters and the first flag, and stayed 1 with 31 or without the flag. Level 2 became 3 with the second flag, for which the code wants 63 characters, and level 3 became 4 with the third, for which it wants 101. The code counts characters with 0x04, but not the IDs 0x4A to 0x54 and 0x7A.
  - With 33 minutes of play, 27 at 0x1ACC made the routine write the current time and new values to the bytes from 0x1AD0, and 28 didn't. Another hour at 0x1ACE made it do so too. The new values differ on each run. Scripts test and set the bits from 0x1AD0 to pick the place where each person stands. 0x1AD5 keeps the previous value of 0x1AD0.
  - The main program counts 20 timers from 0x1F42, each with a 2-byte switch and 2 bytes of seconds. Timer 11, the detective's, counted up in the game. Scripts start, stop, and compare the timers.
- **Conclusion:** `castle_level`, `people_minute`, `people_hour`, `people_places`, and `timers` work as described (status: verified).

## E015: Take baths, build the statue, and load the unused items

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** `build-card` made saves with `06` for all characters. Four of them start below Tetsu, in area 5 at 464, 664, with 4 at 0x1ACA and with 5, 20, 21, or 255 at 0x1BEA. Talking to Tetsu and taking the bath was compared in RAM. One save with `ff ff` at 0x1C0C starts below Viki, as in E013, and her program was replaced with the one that builds the Guardian Deity, `SHUGO.BIN`. The head's third plan was chosen, the body's second, the legs' fourth, and the tail's first. Two more saves hold the eight items `0501 0711 092B 0B31 0D41 0F51 1161 1352` at 0x1BC7 or at 0x1BD7, and were only loaded.
- **Bytes changed:** the edits above. Results:
  - Bath: 0x1BEA went from 5 to 6, from 20 to 21, and from 21 to 22, and stayed at 255. 0x1BE8 went from 0 to 8 for 21 and 255, and stayed 0 for 5 and 20. With 0 at 0x1ACA, "Remodel Bath" was dark. With 4, it listed four baths. The code counts a bath only when the list has four or more: it takes the number from 0x1ACA, or 5 when bit 0x08 is set.
  - Guardian Deity: the predicted `9C 01` appeared at 0x1C0E. 0x213D went from 0 to 0x10, too.
  - The unused items: when an area starts, its program fills a table in RAM with the data of every item that the save holds. The table has 176 records of 78 bytes from 0x800622F0, each with the item's kind and ID first. With the eight items at 0x1BC7 or at 0x1BD7, the same eight records appeared: kind 0, ID 0x05, to kind 5, ID 0x13. So this reading isn't a count, as E013 calls it.
  - The main program's routines for adding, removing, and describing items take a number for the place: 13 is the bath's, and none is for 0x1BD7. No code was found that writes there.
- **Conclusion:** `bath_count`, `bath_style`, `statue_parts`, and `statue_built` work as described (status: verified). `other_items` has the bag's format, with the ID in the first byte and the kind in the high half of the second (status: verified), and nothing in the game fills it (status: hypothesized).

## E014: Test the recruitment bits, and let characters join the party

- **Date:** 2026-12-29
- **Release:** North America, SLUS-00958
- **Starting point:** `001-first-save` (E002).
- **Change:** the main program's recruitment routine, at 0x80072844, was read, and all event scripts were searched for its use. `build-card` then made saves that start in the headquarters:
  - One starts below Leona, in area 7, screen 1, at 1016, 300, with 0x40 at 0x2119, which her script asks for. The bytes from 0x1FE3 on were: 07 for the hero, 04 for ID 2, 06 for 3, 0E for 4, 05 for 5, 14 for 6, 24 for 7, 02 for 8, 44 for 9, 84 for 10, 01 for 11, 07 for 12 and 18, and 0 for the rest. The routine's code predicts a list with 2, 3, 4, 5, 9, 10, 12, and 18.
  - A copy has 0x02 at 0x1636.
  - Some start below the detective, in area 3 at 544, 246, with 0x01 at 0x212F and 2 at 0x1ACA, and with 0 or 1 for some IDs.
  - Three start below the stone tablet, as in E013, with `00 00`, `48 31`, or `32 48` at 0x1F9A.
- **Bytes changed:** the edits above. Results:
  - Leona's list held exactly the predicted eight. When ID 2 was chosen, the party's empty place got it.
  - With 0x02 at 0x1636, the second member couldn't be taken out ("Don't remove"), and the third could.
  - The detective's second list, of characters who haven't joined, showed names, and question marks for some with 0. In the code, 29 characters are hidden until bit 0x01 is set, and the others never.
  - On the tablet, Tenman had no name with 0 at 0x1F9A, Sigfried's with 0x48, and Feather's with 0x32. Tentai had no name with 0 at 0x1F9B, Abizboah's with 0x31, and Sigfried's with 0x48.
  - In the routine, joining sets 0x04 and 0x02 and clears 0x08. The first of the characters 0x31, 0x32, and 0x48 to join is written to 0x1F9A, and the next to 0x1F9B. Leaving sets 0x08 and 0x10, and clears 0x04 and 0x02. Death sets 0x80 and 0x10, and clears 0x02 and 0x20. Absence sets 0x20 and 0x10, and clears 0x02, and the return undoes it. Another operation sets 0x10 and 0x02 for a member who stays in the castle but can't join the party, and one more clears 0x10.
  - Scripts set 0x01 in 235 places, mostly together with joining.
- **Conclusion:** a character can join the party when 0x04 is set and 0x10 and 0x20 are clear. 0x01, 0x02, 0x08, 0x40, and 0x80 don't matter for that. 0x01 marks a character whose name the player knows. 0x1F9A and 0x1F9B hold the characters of the stars Tenman and Tentai, and each bit of 0x1636 locks a member of the party (status: verified). What sets the bits was read in the code (status: hypothesized).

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
- **Change:** none. [`identify-disc`](../../docs/tooling-disc.md#identify-a-disc-image) read the image, and its CRC-32 was then searched on [Redump](https://redump.info/).
- **Bytes changed:** none; this is an identification, not a pair. Results:
  - The image is 513,907,296 bytes: 218,498 raw sectors of 2,352 bytes, Mode 2.
  - CRC-32 `7fbe0579`, MD5 `d0e75f47e4b2451339a5f13ad821ca5d`, SHA-1 `123ad3a15b3f634afd2ba0144405f9d156417907`.
  - `SYSTEM.CNF` boots `cdrom:\SLUS_009.58;1`. The volume identifier is empty.
  - The search opened [disc 148](https://redump.info/disc/148), Suikoden II, USA. Its size and checksums match the image.
- **Conclusion:** the image is the North American release, as Redump disc 148 records it (status: verified).
