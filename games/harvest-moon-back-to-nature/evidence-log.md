# Evidence log: Harvest Moon: Back to Nature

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

- `SHORT_TITLE`: a few words naming the experiment, such as "Ship one turnip".
- `RELEASE`: the release used, as listed in the game's README.
- `SAVE_OR_SAVE_STATE`: the labeled save or save state the experiment started from.
- `CHANGE_MADE`: the single change made in the game, or the bytes edited.
- `OFFSET`, `OLD_VALUE`, `NEW_VALUE`: one line for each changed byte or range, in hexadecimal.
- `CONCLUSION`: what the change shows, and the status it supports.

## E087: Play the PocketStation program with the harvest sprite

- **Date:** 2026-12-28
- **Release:** Japan, SLPS-02489, Rev 1 (CRC-32 `7cc9fb3e`) and the original edition (Rev 0 below, CRC-32 `cd28eebb`), both identified in E075
- **Starting point:** card copy `075-e076-jp-rev1-sprite-in-pocketstation-file`, with Rev 1's program and the record as the game wrote it: 7 at byte 0x04 and 0 in the other unknown values. A second card has Rev 0's program, from member 19 of its `A_FILE.BIN`, with the same record.
- **Method:** the program ran in a scratch PocketStation emulator, built on the CPU emulator `unicorn` from the [psx-spx PocketStation chapter](https://github.com/psx-spx/psx-spx.github.io/blob/0d531d3248b4aa85cbc990ee8a3e3a5331df6c81/docs/pocketstation.md), read verbatim on 2026-12-28. It ran the PocketStation's own BIOS, version 061 (CRC-32 `5fb47dd8`, the checksum in MAME's PocketStation driver), and one run used version 110 (CRC-32 `09881f33`). The BIOS's own calls started the file, and only button presses played it. Reading the program's code came first, and gave a prediction for each value.
- **Change:** each run started from its own card, with some values of the record edited and the clock set, and ended with the program's EXIT, which writes the record to the flash memory. The runs won and lost each of the three games, passed the hour and midnight, left the device alone, and pressed the button at each hour of the day.
- **Results:**
  - The program shows the sprite, and the button opens a menu: a status page, and three games, digging potatoes (イモほり), watering (水まき), and milking (ちちしぼり). The status page has one bar for each skill, with a step at 50, 100, 150, 200, and 250.
  - The program copies the record to its RAM when it starts, and writes it back only when you exit, or when the device is docked. Each exit changed the 0x80 bytes of the record and nothing else on the card.

  | Act | Practice in that game (0x00, 0x0C, or 0x14) | Energy (0x04) | Skill (0x08, 0x10, or 0x18) |
  | --- | --- | --- | --- |
  | Win a potato or milking game | +1, up to 15 | −1 | None |
  | Win a watering game | +1, up to 15 | None | None |
  | Win any game that brings the practice to 15, or keeps it there | 15 | −1 | +10 |
  | Lose any game | −1 | −1 | None |

  - The skills have no limit in the program: a water skill of 255 went to 265, and an animal skill of 250 to 260.
  - With 0 energy, the sprite refuses to play. The energy picks the sprite's picture: 0 and 1, 2 to 4, 5 to 10, 11 to 13, and 14 and 15 each show another.
  - On the hour, the energy grew by 3, 2, or 1 with 0, 1, or 2 at byte 0x6C, up to 15, and stayed the same with 3 or 4 there.
  - Left alone for two minutes, the program turns the screen off, and the energy went from 1 to 15 within seconds. The program adds energy each time that the clock's interrupt wakes it. A device may take longer than the emulator, and midnight changed nothing while the screen was off.
  - At midnight, 1 was added to byte 0x6C, unless a potato or milking game had been played since the last midnight. A won watering game didn't count. The harvest practice and the water practice fell by 2, down to 0. The animal practice fell only when the water practice was below 2: it stayed 9 beside a water practice of 9, and fell to 7 beside 1. Nothing in the program sets byte 0x6C back to 0.
  - Each bit of byte 0x68 in the write-up's table was seen set by the act that the table gives. A 0xFFFF in its low bytes was cleared.
  - In hours 7, 12, and 18, the first press made the sprite eat, and a press after the meal opened the menu. In hour 21, a press sent it to bed, and from hour 22 it went by itself. In hour 6, a press woke it, and in hour 7 it woke by itself.
  - Of 13 presses while it slept, at 1:20 with the clock's seconds from 0 to 36, 10 made it turn over and sleep on (bit 20, picture 0x15), and 3 woke it for the night (bit 24, picture 9). A second press then opened the menu only where it was awake.
  - Byte 0x70 held the number of the picture shown, and byte 0x7C the sum of the 31 values before it, in every record written. The program never reads the sum.
  - A 0x55 in byte 0x1C stayed, and the program's code never uses that byte except in the sum.
  - Rev 0's program gave the same values in the seven scenarios run on it, and a won potato game gave the same record with either BIOS.
  - Sprite 3's file from E081, `e081-3-jp`, was played once with the harvest practice set to 14. Its harvest skill went from 23 to 33. The resulting card, `e087-3-played-jp`, went into the game on Rev 1, in PCSX-Redux as in E081, and sprite 3 came back with 33, 43, 63, and hearts 103.
- **Bytes changed:** in the record, a won potato game from the game's own values: 0x00: 0 → 1. 0x04: 7 → 6. 0x68: 0 → 0x10000000. 0x70: 0 → 2. 0x7C: 0 → 0xEF6DB71A.
- **Conclusion:** the three values before the skills are the practice in each game, byte 0x04 is the sprite's energy, 0x68 the state flags, 0x6C the days without play, 0x70 the picture, and 0x7C a sum (status: verified on both revisions). Byte 0x1C is unused (status: verified). The program changes no name, sprite number, hearts, or save ID, so only the three skills come back changed. The rate at which energy returns with the screen off isn't measured on a device.

## E086: Play the events that E084 only read

- **Date:** 2026-12-28
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the emulator, card, scripts, and message log of E084. In the decompilation, `event_var_compare`, `clock_date_index`, and `player_receive_item`.
- **Change:** all in RAM. Each event was started by its own trigger, and only counted when the running request was the event's own:
  - 210 to 229: the marriage was set as in E084, and the farmer slept a night in the house of level 2. The date of the bride's choice, her birthday, the child's, or the farmer's was set to today, and the three others to another day, with day counter 22 at 5 and the hour at 12. The farmer left the house, came back through the front door, talked to the wife at the table, and gave the right answer.
  - For the child's birthday, the child had a name, level 1, and 70 days, and the done flag of that wife's childbirth event, 235 to 239, was set. For the others, those five flags were clear. As a control, the flags were left set without a child.
  - 38 and 450: day counter 27 at 0 for 38, so that the festival's invitation, event 421, stayed away, and no horse for 450, as with one it's event 410. 139: story flag 0xD1 set. 123 and 124: day counter 12 at 31 and 30, and each sprite at 200 hearts, before entering the hut. 167: the farmer walked from the street into Gotz's yard in snow, and toward him.
  - 172: the flag bit 8, died, in a chicken's record, and a night. 303: the wife's requests at 3, her affection at 9,000, and a night into Spring 18, a festival. As a control, the same values and a night into Spring 11, which isn't a festival.
  - 358, 365, 372, 386, and 400: X beside the Doctor, Barley, Manna, the child, and Won, with empty hands.
  - Then events 98, 151, 306, and 307, requested with a turnip in hand, and 207, requested with Popuri as the wife.
- **Bytes changed:** only in RAM.
- **Results:**
  - All 35 played and showed their own messages. With them, every event that has a scene has played, except scripts 273 and 274, which hold the same 47 steps, whose request stops the game, and which nothing starts.
  - Each wife asked what day it is. With her childbirth event's flag clear, the question had three answers, and with it set, a fourth, the child's birthday. With the flag set and no child, the game stopped as it wrote the child's name into the answer, at 0x8001953C, in every run that recorded the address, with Karen, Ann, and Popuri as the wife. That was the stop of E084, whose set-up had set the done flag of every event.
  - 303: the wife came home on the festival morning. Her affection became 16,000, and her requests went from 3 to 0. The farmer held item 0xE2 for a moment, and then nothing. On Spring 11 it didn't start: in the code, its condition is a day in the list of 14 festival days, other than Spring 8.
  - After 98, 151, 306, and 307, the farmer kept item 0x87, 0x98, 0xE2, or 0xD1 in his hand, in the turnip's place. In 207, he ate item 0x99: it left his hand, and his stamina went from 50 to 52. In the code, the same step with pose 2 or 3 makes him eat or drink the item.
  - In the code, the comparison returns 1 when its rule fails, so rule 0 passes to the first branch at "at least" and rule 4 at "equal". Reading each script's comparisons again that way changed one row, 170: it also needs Kai's friendship below 200.
- **Conclusion:** the rows of [Events](events.md) for these events are right for the answers given, with the correction above for 303 (status: verified). The correction for 170 and, outside 207 and 303, the items eaten come from the code (status: hypothesized). A game that holds a childbirth event's done flag needs a named child, or the wife's question on a family date stops the game (status: verified).

## E085: Find what the unnamed story flags, animal kinds, and item IDs are for

- **Date:** 2026-12-28
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the emulator, card, and decompilation of E084. In the decompilation, the calls that read or write an event flag whose number is computed, the farm action code, the item table in `farm_tables.c`, and the shop code in `shop_dialogues.c`.
- **Change:** all in RAM:
  - Item 0x17B, the first record of the table that places an area's visitors, moved to a spot beside Barley's door, and its item changed to 0x17A, with the spawn gate at 9, 0x153, 0x155, 0x159, 0x162, 0x163, and 0x166. As controls, 0x108 and the butterfly 0x112. The farmer entered Barley's house, place 9.
  - The same record, moved to the farm, place 1, near where the farmer enters, with 0x147, 0x153 to 0x159, 0x15B, 0x15D, 0x176, and the butterfly. Then on the mountain, place 14, with 0x153, 0x155, 0x159, 0x15B, and as controls the butterfly and the insect 0x114, which the table places there.
  - Kind 0x163, then 0x166, and as a control 0x162, in the first cow and sheep record, then the status pages and a night. Then the same with 0x163 and 0x162, and into the barn, place 5.
  - At the supermarket's counter, in front of the object 0x177, X with a turnip, 0x46, carried overhead (player state flag bit 28), with a wrapped gift, 0xA4, with a tool, 0x26, and with empty hands.
- **Bytes changed:** only in RAM.
- **Results:**
  - Story flags: the computed flag numbers cover the couples, the weekdays, the dates, the weather, the utensils, the treasures, the coop, and the done flags. None of them reaches 0xD2 to 0xD4, 0xDC, 0xE5, or 0xF6, no other code names one, and E050 found none in the disc's scripts and triggers.
  - Kinds: in the decompilation, 0x163 and 0x166 stand only in the table that places the ranch's animals, and the farm action that it makes gets 0x162 or 0x165 in their place. In the game, a visitor 0x163 became an action of kind 0x162, drawn as a cow, and 0x166 one of kind 0x165.
  - In a record, the status page counted 0x163 as one cow, and 0x166 as a second sheep. Both kinds were still there after a night. Entering the barn turned 0x163 into 0x160, a calf, as it did the control 0x162.
  - 0x177 is a sheet of paper with a pink ribbon on the counter. With the turnip, the clerk's offer took 100 G, and the farmer held a wrapped box: item 0xA4 with the modifier 0x46. With the gift, the tool, or empty hands, each got its own refusal and nothing changed.
  - 0x17B drew a grown brown dog, and 0x17A a smaller, lighter one. 0x153, 0x155, and 0x159 left the screen black there, on the farm, and on the mountain. So did the butterfly and 0x114, which the game shows in normal play, so for them the test shows nothing.
  - On the farm, 0x154 drew a small brown bird, 0x156 a green frog, and 0x157 a mole in its hole. For 0x147, 0x158, 0x15D, and 0x176, the game made no farm action.
  - Of the others, the item table gives 0x147 to 0x152, 0x158, 0x159, and 0x15D the pictures of the wild animals and the dog that lower IDs name. The code makes a farm action of 0x154 on the farm in the early morning, and of 0x156 or 0x157 on a 1-in-50 roll as the farmer works a tile. Its lists name 0x153, 0x155, and 0x159, but nothing creates them, and nothing uses 0x142 to 0x146, 0x15A, or 0x15C.
- **Conclusion:** the six story flags are spare: nothing sets or tests them (status: verified, as far as the code and the disc's data go). 0x163 and 0x166 are how the visitor table names a cow and a sheep at the ranch, and the game never writes them in a record, though it takes them there (status: verified). 0x177 is the supermarket's gift wrapping, 0x17B Barley's dog, 0x17A her puppies, 0x154 a sparrow, 0x156 a frog, and 0x157 a mole (status: verified). The other IDs are a second set of the wild animals (status: hypothesized, from their pictures).

## E084: Play every event and read what it shows

- **Date:** 2026-12-28
- **Release:** North America, SLUS-01115 (identified in E006). The Japanese release holds the same scripts (E083).
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, in copies that ran at 16 times real speed with the BIOS SCPH101, and the edited card `e057-d-day` of E057. The disc's event scripts, triggers, and messages, read with `disc-data` and `event-flags`, and the decompilation's `farm_init.c`, which holds the triggers' extra conditions, read in the clone that E075 cites.
- **Change:** each event was started once, all in RAM. Where its trigger could be met, the date, the weather, the affection, the counters, and the flags that it asks for were written, the done flags of all other events were set, and the farmer walked into its area. Where that didn't start it, or it has no trigger, an event request for it was written into the first slot. X and Up then paged through the scene, for up to 60 seconds, so that each question got its first answer. The scenes that stood waiting were started again, and the farmer was put beside each person in them and pressed X, or walked out by an exit. For events 210 to 229, the bride's flag, 0x41, the wedding fields, and house level 2 were written first, and the farmer slept a night. A Lua handler logged each message that the game showed, by channel and number, and each change of the event flags.
- **Bytes changed:** only in RAM.
- **Results:**
  - Of the 451 numbers, 13 have no script, and 79 have a script of two steps that ends at once. The 79 showed nothing.
  - Of the 359 others, 324 ran: 315 showed their messages, and 274 set their done flag. The events whose triggers are repeatable left it clear.
  - Not seen, and so read from the script only: 38, 123, 124, 139, 167, 172, 210 to 229, 303, 358, 365, 372, 386, 400, 450. Scripts 273 to 275 aren't events: their bytes repeat a part of another script.
  - Events 210 to 229 are the wives' meals on a family date. Requested with the wife at home, four of them, 211, 212, 213, and 214, showed her first line, and then the game stopped, so they count as read from the script. The cause wasn't found.
  - The story flags changed as the scripts say, such as 0xC9 in event 35 and 0xDB in event 67, on the answers given.
  - Five couples' chains, events 31 to 35, 40 to 44, 47 to 51, 55 to 59, and 61 to 65, show the rival's courtship: Kai's of Popuri, Cliff's of Ann, Rick's of Karen, the Doctor's of Elli, and Gray's of Mary. The last events of four of the chains store the wedding's date, in the scripts.
  - Script 301 is the collapse at fatigue 100, which the code starts, and an ax stroke at the cedar after its talk. Nothing was found that starts scripts 13, 135, 146, 202, 269 to 275, or 281, which repeat other events in an earlier form.
- **Conclusion:** [Events](events.md) describes each event, and with it what each done flag and story flag records (status: verified for the events marked played, for the answers given; the other branches and the events marked read come from the scripts). An event's text was read to describe it, and none of it is copied.

## E083: Play the remaining moments on the Japanese release

- **Date:** 2026-12-28
- **Release:** Japan, Rev 1, SLPS-02489 (compared with its Redump entry in E075). The smithy, the other brides' weddings, the ending's routes 0 and 2 to 9, and the wife's evening ran on North America, SLUS-01115 (identified in E006), with the same scripts. The other acts are compared with the results of E079, E080, and E082.
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, in copies that ran at 16 times real speed with the BIOS SCPH101, and the edited cards `e079-a-sunny` and `e079-b-kitchen` of E079, `e078-r7` of E078, `e069-e-ending-ann` of E069, and `e057-d-day` of E057, converted to the Japanese layout. The decompilation's `menu/shop_dialogues.c` and `event/milestones.c`, read in the clone that E075 cites.
- **Change:** as in E079, E080, and E082, conditions were written into RAM, the act was played, and a Lua handler logged each change of the flags once a frame. Each act was repeated with one condition missing. The discs' event scripts, triggers, sections, and exits were also compared.
- **Bytes changed:** only in RAM.
- **Results for the discs:** the archive member that holds the event scripts is identical, byte for byte. Both discs have 439 scripts, 313 events with triggers, and 255 sections, and no trigger, flag, section, or exit differs.
- **Results for the brides:** the night before a wedding set 0x1D for Ann, 0x1E for Elli, 0x1F for Mary, and 0x20 for Popuri, with 0x41 and the wife's index, 1 to 4. A wedding dated a day later set none. Each bride asked what to call the player, and her three answers stored 0, 1, and 2, which stayed after the scene.
- **Results for the ending:** routes 0 and 2 to 9 each went as set up on both releases: from the gathering in the square up the mountain, to the house, where 0x9D was set and cleared 260 to 280 frames later, and then the staff roll.
- **Results for orders at the smithy,** the same on both releases. Each order set 0x37:

  | Order | Needs | Price | Order's value | Timer |
  | --- | --- | --- | --- | --- |
  | A better hoe, sickle, or ax, with the tool equipped and the ore in the hands | Copper, silver, or gold ore | 1,000 G, 2,000 G, or 3,000 G | 0x07, 0x03, or 0x0E | 2 |
  | "Girl's present" | Orichalcum | 1,000 G | 0xF8 or 0xF9: the accessory differed between runs | 2 |
  | Mayonnaise, Cheese, or Yarn Maker | Adamantite | 20,000 G | 0x13F, 0x140, or 0x141 | 4 |

  - With the hoe's skill at 5,999 instead of 6,000, with 999 G, or with the ore given as a present, no order was placed. Without the orichalcum or adamantite, or with 500 G for a maker, none either.
  - The menu offered the Mayonnaise Maker with coop level 1 and estate flag bit 20 clear, the Cheese Maker with bit 20 set and barn level 1, and the Yarn Maker with bit 8 set too. A change of these fields showed only after the farmer entered the smithy again, or bought something.
- **Results for the acts of E079, E080, and E082:** each flag and each control came out as on the North American release:
  - All 85 nights compared set the same flags and changed the same fields. Only in fall and summer did the season's flag also clear and set again within the night.
  - The catches, dishes, deliveries, digs, mine floors, stairs, treasures, and fireplace.
  - The events and story flags, the recipes of 16 villagers, both cats' messages, the wife's scenes, and the visits of Winter 14 and Winter 24. On the morning of Winter 14, the wife's present was item 0xF3, chocolate.
  - The strikes on big stones, rocks, and stumps, the crops, the grass, the loose lumber's weather, the dog's kinds, the ranch, and the greenhouse's tiles.
  - The item IDs 1 to 0x13F, whose texts name the same items. One name differs: 0x12A is 秋の種, "Fall seeds", where the North American text says "Spring seeds". From 0x140, the same IDs have a text.
- **Tries that failed first:** the farmer stood too far from villager 2, the cat at the inn, and Harris in event 179, and beside a gravestone with Carter, so X did something else. Standing beside them, each act went as expected. At the same distance from villager 2, the North American release failed too.
- **Conclusion:** the moments that E077 and E078 left out act on the Japanese release as on the North American one, so its fields and event flags have the same meanings (status: verified). The North American name of item 0x12A is a mistake of the translation: its description lists fall crops on both.

## E082: Play the scenes that set the other event flags

- **Date:** 2026-12-28
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** as in E079: PCSX-Redux 33635.20261208.1.x64, in copies at 16 times real speed, and the edited card `e079-a-sunny`. For the staff roll, the edited cards `e078-r10` of E078 and `e069-e-ending-ann` of E069. The disc's event scripts and triggers, the decompilation in the clone that E075 cites, and the machine code in RAM.
- **Change:** as in E079, conditions were written into RAM, the act was played, and a Lua handler logged each change of the flags once a frame. Most scenes started from their own triggers, by walking into the area. To talk with someone in a scene, the farmer was put beside them. The done flags of all other events were set first, so that no other scene got in the way. Each act was repeated with one condition missing.
- **Bytes changed:** only in RAM.
- **Results for the wife:**
  - The night before a wedding set 0x1D for Ann, 0x1E for Elli, 0x1F for Mary, and 0x20 for Popuri, cleared 0x1B, and set 0x41 and the wife's index, 1 to 4. A wedding dated a day later set none. The bride's question about the player's name followed.
  - The morning that brought the ignored days to 30 played events 250 to 254, one for each wife. Each set 0x4B and 0x4C and put the days back to 0. With the days brought to 29, nothing.
  - Entering the house at level 2 at 22:00 set 0x72. At 21:30, no.
  - X at the counter of the house's kitchen, with the wife behind it, set 0x46. With her elsewhere, no. She was put there in RAM.
  - On the morning of Winter 14, event 431 played: the wife put a present in the sleeping farmer's rucksack. It didn't play on the 15th, or for a single farmer. On Winter 24 at 18:00, event 437 started in the house, with a cake and drinks laid out. With a request of the wife's pending, it didn't. Both triggers are repeatable, and their done flags stayed clear.
- **Results for the day and the farm:**
  - 0x49 is set and cleared in one frame, so the log missed it in E079. With the function that consumes it, at 0x800DE46C, made to return at once, a farmer with fatigue 100 came to the clinic, and 0x49 stayed set. So did scripts 281 and 301. With fatigue 0 and no script, it stayed clear. Setting 0x49 by hand made the farmer sleep until 12:00 the next day.
  - 0x74 was set at the end of event 112, in which Barley's dog and the farmer's meet, after the first answer. The event needs Spring or Summer, a grown dog, and the dog's hearts at 200 or more. With a young dog, it didn't start. The decompilation calls it the dog placed.
  - Event 438 started by itself after midnight on Winter 30, on arriving at section 60. Talking round the group there set 0x08, which cleared 2,402 frames later, and the next morning came. On Winter 29, it didn't start.
  - 0x66 was set after the talk with Greg, villager 32, in event 177, which starts with 50 fish in the pond. With 49, it didn't start.
  - X at the cat in the inn, section 204, set 0x9E, and X at the cat in section 184 set 0x9F, each with a message. A second X showed nothing. In section 184, Karen stands in front of the cat, and she was moved in RAM.
  - 0x9D was set in the ending's script, as the farmer went to sleep, and cleared 190 to 260 frames later, before the staff roll. Ordinary nights didn't set it.
- **Results for the story flags:**

  | Flag | What set it | What didn't |
  | --- | --- | --- |
  | 0xCA | A talk with Ellen, villager 23, in Winter, with 0x167 clear and day counter 17 at 40 | The same in Spring, or with 0x167 set. With the counter at 5, the talk set 0x167 instead |
  | 0xCC | The third cucumber, item 0x43, thrown into the lake of section 68, event 197 | The first two, or three turnips |
  | 0xCE | Event 198, on Spring 3 of the first year, after the talk with Won, villager 35 | |
  | 0xCF | The seventh delivery of 3 eggs at the inn, event 154 | The sixth. With 2 eggs, the event didn't start |
  | 0xD1 | Event 137, on Fall 14 to 17, after the talk with Rick. It needs his friendship at 80 and 5 free places for chickens | It didn't start at 79, or with 2 chickens |
  | 0xD5 | Event 180, after the talk with Manna, villager 22 | It didn't start with 0xD0 clear |
  | 0xD8 | Event 282, after the talks with Harris and Won, villagers 28 and 35 | It didn't start with 0xCE clear |
  | 0xD9 | Event 288, on Spring 15: the first answer to the mayor, that you deliver the notices | |
  | 0xDA | Event 9, with either answer | It didn't start with 0xDA set |
  | 0xE6 | A talk with Cliff on Fall 15 of the first year, with 0x187 set: the first answer | The second answer, Fall 13, or 0x187 clear |
  | 0xE7 | The first talk with Greg while a tool place is free: he offers the fishing rod, and either answer sets the flag. A rod already in the toolbox places didn't matter | All 8 tool places full |
  | 0xE8 | A talk with Kai at the inn in the second Summer, on the 5th and the 23rd: the first answer | The second answer, or the first Summer |

- **Results for the recipes:** a gift at friendship 100 and house level 1 set 0xEA with Saibara, 0xED with Carter, 0xEF with Barley, 0xF1 with Manna, 0xF4 with Kai, 0xF5 with villager 26, and 0xF9 with Greg. The gift was item 0xA1, and 0x87 for Barley. At house level 0, and without a gift, none was set. At friendship 99, none was set for Barley, Kai, villager 26, and Greg; the others were tried only at 100 and 101.
- **Results for the done flags:**
  - 0x10E: event 19, with a grown moondrop flower in the field. Without one, no. 0x184: event 137, as above.
  - 0x119: event 30, with Mary's affection at 5,000, on coming to section 160 from place 0x14. At 4,999, no.
  - 0x122: event 39, on the day of Popuri's wedding with Kai, with 0x11E set and 0xC9 clear. With 0x11E clear, no.
  - 0x13D: event 66, on the day of Mary's wedding with Gray, with his friendship at 200. At 199, no.
  - Events 430, 439, 440, 441, and 442, on Winter 14, and events 432 to 436, on Winter 24, started with the girl's affection at 10,000, and didn't at 9,999. All these done flags stayed clear, because the triggers are repeatable.
- **Results for the flags that nothing sets:** the setter, `event_flag_set`, is at 0x8001AF70, and the farm's machine code in RAM calls it from 181 places. The scripts of all 450 events were read too.
  - 0x04 is set only in one mode of the script step that the decompilation calls presentation cues, and no script uses that mode.
  - 0x2C is set only in the function at 0x800C12DC. No call and no pointer in RAM reaches it.
  - 0x4A is only cleared, and 0x65 only read. 0xF6 has no setter.
  - 0x9B and 0x9C are set only in the overlay that the decompilation calls swind, a debug screen that only the debug menu opens.
- **Conclusion:** the acts above set their flags (status: verified on the North American release). Flags 0x04, 0x2C, 0x4A, 0x65, 0x9B, 0x9C, and 0xF6 stay hypothesized: no code that normal play reaches was found to set them, so no act can show what they mean. The search covers the farm's code and scripts, and the overlays only as the decompilation gives them.

## E081: Put harvest sprites 3 and 6 in the PocketStation file

- **Date:** 2026-12-28
- **Release:** Japan, SLPS-02489, Rev 1 (CRC-32 `7cc9fb3e`, identified in E075)
- **Starting point:** the edited card `e057-d-day` of E057, converted to the Japanese layout as in E077, in PCSX-Redux 33635.20261208.1.x64 at 16 times real speed, with the BIOS SCPH101, no PocketStation BIOS, and the game's PocketStation check bypassed as in E076.
- **Change:** in RAM, each of the seven sprites got its own values: harvest skill 20, water skill 40, animal skill 60, and hearts 100, each plus the sprite's number. Then sprite 0, 3, or 6 was put in, each on its own card. The card with sprite 3 is `e081-3-jp`. In `e081-3-as-6-jp`, byte 0x20 of the record in its file was changed from 3 to 6. To bring a sprite back, every sprite's skills were first set to 1 and its hearts to 50, and bit 5 was set in the flags of the sprite to choose.
- **Bytes changed:** in the file, at record offset 0x20: 3 → 6 on the second card.
- **Results:**

  | Sprite put in | Byte 0x20 | Skills at 0x08, 0x10, and 0x18 | Hearts at 0x64 |
  | --- | --- | --- | --- |
  | 0, the control | 0 | 20, 40, 60 | 100 |
  | 3 | 3 | 23, 43, 63 | 103 |
  | 6 | 6 | 26, 46, 66 | 106 |

  - In all three, byte 0x04 was 7 and the other unknown values were 0. Bit 5 was set only in the chosen sprite's flags.
  - From `e081-3-jp`, sprite 3 came back with 23, 43, 63, and 103. The other six kept 1, 1, 1, and 50.
  - From `e081-3-as-6-jp`, sprite 3 was refused, with the message that the data in slot 1 isn't the chosen sprite's. Sprite 6 came back from the same file, with 23, 43, 63, and 103.
- **Conclusion:** byte 0x20 of the record is the sprite's number in the save's order, and it alone tells the game which sprite the file holds (status: verified on Rev 1). The 7 at byte 0x04 doesn't depend on the sprite, and stays unknown.

## E080: Strike, pick, and explain the tile and item values

- **Date:** 2026-12-28
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, in copies that ran at 16 times real speed with the BIOS SCPH101, and the cards `e079-a-sunny` and `e079-b-kitchen` of E079. The decompilation's `field/field.c`, read in the clone that E075 cites, clears a big stone, a rock, or a stump from any of its four tiles, and clears a different square of neighbors for each value.
- **Change:** all in RAM, on a loaded card, with the done flags of all events set:
  - A part of the field was cleared to 0x167, and test values were written there. For each of 0x3B to 0x3D and 0x16C to 0x174, the value was put alone in the middle of a ring of 8 weeds, and then struck with a mystrile tool charged to the full, so that the weeds that disappear show which neighbors belong to it. The controls were the wrong tool, the weakest tool, a stone, and weeds in the middle.
  - Loose lumber, a stone, and a branch were picked up by hand and struck with the ax. Each crop value, 0x22 to 0x35, was picked at each stage from 0 up. Grass was cut with the basic sickle at stages 0 to 3, and with a hoe.
  - 320 tiles of 0x3F and 20 of 0x175 lay on the field for two nights, once for each weather of the first morning. The game chose the second morning's weather, which wasn't recorded.
  - The dog's kind was set to 0x107 before five nights, and the farmer went to the Yodel Ranch, place 8, with weather 0 and with weather 1.
  - The greenhouse's 49 tiles were filled with grown turnips, except four with other crops and one unripe, and seven were picked from the tile's expected centre.
  - Each item ID from 0 to 0x17E was put in the cabinet's first slot, and explained with Triangle.
- **Bytes changed:** none in the cards. The values above, in RAM.
- **Results:**
  - Big stones, rocks, and stumps were drawn whole where the four values lay as the saves place them. The right tool cleared four tiles, and the wrong or the weak tool none:

    | Value struck | Its place in the square | Tool |
    | --- | --- | --- |
    | 0x3B, 0x3C, 0x3D | Top left: the tiles to the right, below, and between them went too | Hammer for the first two, ax for the third |
    | 0x16C, 0x16F, 0x172 | Top right | The same, in the same order |
    | 0x16D, 0x170, 0x173 | Bottom right | The same |
    | 0x16E, 0x171, 0x174 | Bottom left | The same |

    Each stump gave 6 lumber, from any of its four tiles. A stone cleared its own tile only, and weeds none.
  - Lumber, 0x3F, came up in the farmer's hands as item 0x3F. It lay as a whole log, and 0x175 as a splintered one, which couldn't be picked up. The ax cut neither. A branch gave 1 lumber.
  - After a night into weather 0, all 320 logs were whole. A night into rain, weather 1, splintered 12, into a storm 14, into snow 22, and into a blizzard 17. The second nights splintered between 0 and 24 more. None turned back.
  - All 20 crops came up at the grown stage and at none before it, each as the item its seed names, 0x41 to 0x4F, 0x51 to 0x53, 0x55, and 0x85. The grown stage is 2 for 0x22, 0x23, and 0x2D to 0x2F, 3 for 0x24 to 0x26, 0x29, 0x2A, 0x2C, 0x31, and 0x32, and 4 for the others. The crops that stayed went back to stage 1 (0x24, 0x25, and 0x2E), 2 (0x2C), or 3 (0x27, 0x28, 0x2B, and 0x30).
  - Grass was drawn light green when young and dark green from stage 2. The sickle took grass at stage 3 back to stage 1, and added 1 fodder. At stages 0 to 2 it did nothing, and it cleared weeds without fodder. The hoe turned grass at stages 0 and 1 into tilled soil, and did nothing at 2 and 3. No stage could be picked by hand.
  - A dog of kind 0x107 became 0x106 overnight into Fall 1 and into Fall 12 of the first year. It stayed 0x107 into Summer 1, into Summer 30, and into Fall 1 of the second year. The game drew the first as a puppy and the second as a grown dog.
  - At the ranch in weather 0, two cows and two sheep stood by the river, and the four farm actions that hold them had the kinds 0x162 and 0x165, those of the player's own animals. In rain, there were none.
  - In the greenhouse, tiles (0, 0), (0, 6), (6, 0), (6, 6), (3, 3), and (2, 5) each gave the crop written to it from X −1420 + 400 × column, Z 1020 − 400 × row, and only that tile changed. The unripe tile (1, 2) gave nothing.
  - The game explained every ID from 1 to 0x13F with a text that fits the enum's name, except 0x109 and 0x10A, whose texts are empty, as they hold the animal's name. For 0x106 and 0x107, it showed the dog's name. Some texts say more than the enum: 0xEC is a fish bone, 0xE9 an empty can, 0x63 and 0xEA recipes for ketchup and fries, 0x127 a bottle with a message, and 0x12D a text about the gods and a map. 0xA4, `gift`, says that the function can't be used yet. 0x12A says "Spring seeds", as 0x128 does, but lists eggplant, a fall crop.
  - From 0x140, an ID has no icon, the slot looks empty, and Triangle explains almost none of them. 0x146 is a cat, 0x14D a stag beetle, 0x154 a sparrow, 0x15B the stray dog, 0x162 an adult cow, 0x169 watered cultivated land, and 0x170 a rock.
- **Conclusion:** the values of every field tile, the crops' grown and regrow stages, the greenhouse tiles' positions, both kinds of the dog, and the item IDs 1 to 0x13F are as the write-up lists them (status: verified). No act put 0x163 or 0x166 in a record: the animals at the ranch are ordinary cows and sheep (those two kinds stay hypothesized).

## E079: Set the event flags by the acts that set them

- **Date:** 2026-12-28
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, in copies that ran at 16 times real speed with the BIOS SCPH101, and the edited card `e057-d-day` of E057. Two cards were made from it: `e079-a-sunny`, on "5 Thu" of Spring with today's and tomorrow's weather 0, and flag 0x12 set instead of 0x13, and `e079-b-kitchen`, the same with house level 1 and every kitchen utensil. The disc's event scripts and triggers, as [`event-flags`](../../docs/tooling-disc.md#list-what-the-disc-does-with-each-event-flag) lists them, and the decompilation's names for the flags, read in the clone that E075 cites.
- **Change:** each test started from the loaded card. A Lua handler logged each change of the 1,184 flags on the frame that it happened. The test then wrote its conditions into RAM, such as the date, a friendship value, or a tool in the farmer's hands, and played the act: a night, a catch, a dish, a delivery, or a visit. Each act that set a flag was repeated with one condition missing, or with the flag already set. In particular:
  - 40 nights or more, for the date, the weather, the weddings, the buildings, and the family.
  - For a catch or a find in the mine, the weights of the place's table in RAM were set so that the entry under test came up. The char's own spot wasn't reached, so its entry was put in the lake cave's table.
  - Events were started by meeting their triggers, or, where that failed, by writing a request for the event. The second way shows what the event sets, not what starts it.
- **Bytes changed:** in the cards, the fields above and the checksums. Everything else was written to RAM.
- **Results for the night:**
  - The night set 0x03 at the bed, 0x0A while the farmer slept, 0x47 during the night's update, and 0xA0 when it settled the shipment. The morning cleared 0x0A and 0xA0. Flag 0x09 was set and cleared within the scene at the bed. "Make diary entry and then sleep" also set 0x48, which was clear again when the save screen showed. Sleeping without an entry didn't set it.
  - All 7 weekdays, 4 seasons, and 30 days set their own flag. Tomorrow's weather 2, 3, and 4 gave 0x14, 0x15, and 0x16 in the morning. Weather 2 drew snow. With 3 and 4, the farmer couldn't leave the house.
  - 0x73 was set by a night after a day of weather 3, and by no other.
  - 0x2B was set on 14 mornings, and today's weather was then 0: Spring 1, 8, 18, and 22, Summer 1, 7, 12, 20, and 24, Fall 3, 9, and 21, and Winter 10 and 24. The same days of other seasons left it clear, and so did Winter 30.
  - Each of the five rival couples, alone and up to four at once, set its flags at 0x21 and 0x26 on its wedding's date. A date one day later set none. No wedding set 0x2C.
  - A finished build set the next flag and its level: with 0x3A set, 0x3B and house level 1; with 0x3B, 0x3C and barn level 1; with 0x3C, 0x3D and house level 2; with 0x3D, 0x39, 0x3E, and greenhouse level 1. With the build's timer at 1, nothing.
  - Affection of exactly 10,000 or 15,000 with the wife set 0x4D and 0xAF, and added 1 to her requests; 15,001 and 20,000 didn't, nor did the threshold on a morning with a dated event. The morning cleared 0x4B and 0x4C, but not 0x4A. 0x98 was set on the wife's birthday, and not when it was a day later. A child's growth from 119 to 120 days cleared 0x51 and set 0x52; from 118, it didn't.
  - After fatigue 100, the farmer collapsed and woke at 12:00. That morning set 0xAD, and cleared it as its message showed. Nights that ended at 6:00 didn't. Flag 0x49 wasn't set.
- **Results for the day:**
  - 0x07 was set as a turnip or a fish landed in the shipping bin, and cleared 48 frames later. One thrown elsewhere didn't set it. At 17:00 on the farm, 0xA0 was set as the shipment was collected, and at 18:00, 0x40. 0x3F was set at noon at the beach, and not on the farm.
  - 0x71 was set by opening the toolbox, and 0x70 by opening the refrigerator. The cabinet set neither.
  - 0x45 was set by putting lumber, item 0x3F or 0x13D, in the fireplace of the house at level 2 in winter, which also raised the count of lumber deliveries from 0 to 1. A turnip didn't, nor did lumber in spring.
  - Entering the mine on the lake's island set 0x63. Reaching the fifth floor of the mine behind the waterfall, place 0x48, set 0x64; the floors before and after it didn't. A hole in the floor set 0x44, which cleared on arrival. The ladder out set 0x43 in the lake's mine and 0x42 in the waterfall's, and both cleared on arrival outside.
  - Digging set 0x60 with a recipe, item 0x63, and 0x62 with a power berry in the lake's mine, and 0x61 with a power berry in the waterfall's. With its flag set, each gave nothing. A coin set no flag.
  - Fishing set the flags in this table. With its flag set, each entry gave nothing. The six fish also set the bit of the estate flags that their mark on the status page reads:

    | Flag | Catch | Condition seen |
    | --- | --- | --- |
    | 0x53 | Power berry | The sea, in winter |
    | 0x54 | Carp, estate bit 2 | The mountain lake, with 0x55 to 0x59 all set. With any one clear, no |
    | 0x55 | Char, estate bit 3 | 0x5B to 0x5D all set. With any one clear, no |
    | 0x56 | Catfish, estate bit 4 | The lake cave |
    | 0x57 | Squid, estate bit 5 | The sea in summer, with 0x5E set. With it clear, no |
    | 0x58 | Angler, estate bit 6 | The sea at 7:00. At 8:00, no |
    | 0x59 | Sea bream, estate bit 7 | The sea, with 0x5F set. With it clear, no |
    | 0x5A | A recipe for fries | The sea, in spring |

  - 0x5E was set by throwing a small fish into the sea at the beach, place 0x2C. A medium fish, a large fish, and a turnip didn't set it, and neither did a small fish in the mountain lake. The decompilation's name, which speaks of the pond, misled the earlier table.
  - Cooking a dish through "Try a slight variation" and rewriting its recipe set 0x5B for sashimi, 0x5C for grilled fish, and 0x5D for sushi. A salad set none, and cooking the same sashimi again from the recipe set none.
  - The inn's phone, on a Saturday, with one of the ending's offers 0 to 8 accepted, state 2, sold that offer's item, set its flag from 0x67 to 0x6F, and made the state 3. The prices were 3,000 G, 2,500, 2,000, 2,500, 1,000, 1,500, 5,000, 5,000, and 5,000, and 10 for the call. With 0 G, with state 1, and on a Thursday, nothing was sold.
  - Leaving the house at 8:00 with one of 0x67 to 0x6E set started events 290 to 297, which added that utensil's bit, 0x1 to 0x80, and cleared the flag. With 0x6F set, event 298 gave a power berry. With none set, no delivery came.
- **Results for the events:**
  - Every event that ran set 0x02 and 0x03, and events outside the house 0x05 and 0xB0, and cleared them at its end.
  - These events started from their triggers and set their done flags: 8, 12, 15, 18, 20, 23, 26 to 29, 35, 46, 100, 104, 105, 128, 138 to 140, 160, 164, 170, 179, 198, 282, and 306. Event 46 came on Winter 30, and 306 on the morning that the year changed. Events 9, 19, 288, 430, and 442 ran from their triggers and left their done flags clear. The trigger of event 137 was met, but event 140 played in its place.
  - These were started by request, and set their done flags too: 11, 30, 67 to 72, 148, 151, 154, 180, 197, 279, 289, and 438. Event 146 couldn't be started.
  - These story flags were set: 0xC9 by event 35, 0xCB by 128, 0xCD by 140, 0xD0 by 179, 0xD6 by 268, 0xD7 by 279, 0xDB by 67 and 68, 0xDD by 70, 0xDE by 71, 0xDF by 72, and 0xFA by 69. Event 289 cleared 0xD9. All of them agree with the scripts.
  - A gift to a villager at home, with friendship 100 and house level 1, gave a recipe and set its flag: 0xE9 for villager 2, 0xEB for 6, 0xEC for 8, 0xEE for 12, 0xF0 for 18, 0xF2 for 23, 0xF3 for 24, 0xF7 for 28, and 0xF8 for 31. For villagers 6 and 23, Sasha's friendship counted instead of their own. With friendship 99, with house level 0, with the flag set, or without a gift, no recipe came.
- **Not reached:** ordinary talk didn't set 0x46, and no villager stood at a counter in the tries. The recipes of villagers 4, 10, 15, 22, 25, 26, and 32 weren't given in the tries. No code was found that sets 0x65, and no caller of the code that sets 0x2C.
- **Conclusion:** the flags named under "Results" mean what the act that sets them shows (status: verified, on the North American release). Flag 0x5E records a small fish thrown into the sea, not the pond, 0x70 and 0x71 the opened refrigerator and toolbox, and 0x45 lumber put in the fireplace. The flags that no act set stay hypothesized, each with its reason in the write-up.

## E078: Play the bookshelves, the blacksmith's order, the wife's question, and the ending on the Japanese release

- **Date:** 2026-12-28
- **Release:** Japan, SLPS-02489, Rev 1 (CRC-32 `7cc9fb3e`, identified in E075), and North America, SLUS-01115 (identified in E006), for comparison
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, in copies that ran at 16 times real speed with the BIOS SCPH101, and the edited cards of E057, E069, and E071, each converted to the Japanese layout as in E077. The decompilation's `event/event_commands.c`, `event/milestones.c`, `event/cue_history.c`, `menu/photo_album.c`, `menu/shop_dialogues.c`, and `animals/animals.c`, read in the clone that E075 cites. In these:
  - The ending's route is the married bride's slot, or else the first of these that holds: 10 for a "discard count" of 10 or more, 12 when no villager but the girls reaches friendship 50, 13 for 10 shipped items or fewer, 14 for less than 6% of the field without weeds, stones, wood, or bare soil, 15 when no girl reaches affection 500, and 16 for a dog's affection under 6. Otherwise, it's 5 plus the slot of the girl with the most affection.
  - The "discard count" goes up by 1 for each animal record with the flag for a dead animal, when the game clears it.
  - The shelves' rules also read event flags 0x63 to 0x66, 0x13D, and 0x143, and whether the pond holds 10 fish.
  - Event flag 0x37 is set with the order's timer, and only the schedule of villager 4, Saibara, reads it. The event data on the disc doesn't name it.
- **Change:** on both releases, the same steps, with the same values written:
  - The wife's name for the player: `e069-a-address`, with each of the three answers to Karen's question. After an answer, a script also wrote another value to the address mode in RAM before her next line.
  - The library: `e069-c-library`, with one read at each of the ten shelves. Then a script wrote each stage in turn to each shelf's byte in RAM and read the shelf, 63 reads, with shelf 6 in all four seasons. Then 26 more reads with event flag 0x63, 0x64, 0x65, 0x66, 0x13D, or 0x143 set, 9 or 10 fish in the pond, and Mary's affection at 0, 54,999, 55,000, or 60,000.
  - The order: `e057-d-day`, whose order at image offset 0x305E is 0x07, the copper hoe. The "Level" page was read with that order and with ten others in RAM. The day was set to Friday, and the farmer talked to Saibara in the smithy with the orders 0, 0x02, 0x07, 0x0D, 0x13, 0x19, 0xF7, 0xF8, 0xF9, 0x13F, 0x140, and 0x141, and with event flag 0x37 and the order timer both set and clear.
  - Four cards from `e057-d-day` on "6 Fri": `e078-a-order-waiting`, flag 0x37 set and the order timer 2, and `e078-b-order-ready`, both clear, to walk to the smithy at 12:30. `e078-e-order-2`, `e078-c-order-1`, and `e078-d-order-0`, flag 0x37 set and the timer 2, 1, and 0, to sleep one night.
  - The ending: `e069-d-ending` and `e069-e-ending-ann`, then six cards from the first: `e078-r10`, discard count 10; `e078-r12`, every villager's friendship below 50; `e078-r14`, one villager's friendship 100 and 40 items shipped; `e078-r15`, also 131 tilled tiles; `e078-r16`, also Elli's affection 900 and the dog's 2; and `e078-r7`, the same with the dog's 100. On each, the farmer slept without a diary entry on the last night of year 2.
  - The dead chicken: `e071-c-died`, and X through the event that follows the load.
- **Bytes changed:** in each card, the fields above and the checksums.
- **Results:** every stored value was the same on both releases in every step below.
  - The three answers set the address mode to 0, 1, and 2, and the mode was the same the next morning. The North American answers are "Dear", "Honey", and "Darling". The Japanese ones are 呼びすて, his name without a title, あなた, and ダーリン. Karen's next line used the name of the stored mode, also when the script had changed it after the answer: the player's name for 0, "Honey" or あなた for 1, and "Darling" or ダーリン for 2.
  - The first ten reads moved the stages from 0, 2, 1, 2, 1, 3, 3, 4, 2, and 1 to 1, 1, 1, 1, 2, 4, 3, 5, 3, and 5, as in E069. In all 89 later reads, both releases showed the same book and stored the same stage:

    | Shelf | New stage |
    | --- | --- |
    | 0, 1, 2 | 1. With flag 0x64, 0x63, or 0x65 set, in that order of shelves, 1 became 2, and 2 became 1 |
    | 3 | 1. With 10 fish in the pond, 1 became 2, and 2 became 1; with 9 fish, it stayed 1. With flag 0x66 set, 1 became 2, then 3, 4, 5, and 3 again |
    | 4, 5, 7, 8 | The next one, up to 2, 5, 7, and 3, and then 1 |
    | 6 | In Spring and Fall, unchanged, but 0 became 1. In Summer and Winter, 1 became 3, 3 became 4, and 2 and 4 became 1 |
    | 9 | With neither flag and Mary's affection at 0 or 54,999, 1 became 2, and 2 became 1. With flag 0x13D set and the first visit count 0, 3 and a count of 1; with a count of 2 and flag 0x13D or 0x143 set, 3 became 4, and 4 became 3. With Mary's affection at 55,000 and the second visit count below 2, 5; with a count of 2, 5 became 6, and 6 became 5 |

  - The "Level" page showed "Rebuilding", かいぞう中, in the row of the ordered tool: the sickle for 0x02, the hoe for 0x07 and 0x08, the ax for 0x0D, the hammer for 0x13, and the watering can for 0x19. The orders 0, 0x1A, and 0x13F showed it nowhere.
  - Saibara, the blacksmith, handed the order over, and the order became 0. A tool's order put that tool in the farmer's hands. For 0xF7, 0xF8, and 0xF9, he said that the accessory was finished, and the farmer held it up. For 0x13F, he named the Mayonnaise Maker, マヨネーズメーカー: the coop level became 2, and estate flag bit 20 was set. For 0x140, the Cheese Maker, the barn level became 2, and bit 8 was set. For 0x141, the Yarn Maker, the barn level became 3, and bit 9 was set. With the order 0, he opened his shop's menu.
  - Flag 0x37 and the timer made no difference to that talk. But with the flag set in the save, the smithy's door was locked, "It is locked....", カギがかかっている…, on a Friday at 12:30, and Saibara's record held no position. With it clear, the door opened, and he walked about in the smithy.
  - After the night, the timers 2, 1, and 0 read 1, 0, and 0. The flag stayed set for the first two, and was clear for the third. The order stayed 0x07.
  - The endings wrote the expected routes. In the routes that ask the farmer to leave, the mayor gives the reason: animals that weren't cared for in route 10, bad terms with the villagers in 12, too few goods to sell in 13, fields that weren't tended in 14, girls who don't like the farmer in 15, and a pet that wasn't cared for in 16. In routes 7 and 1, he takes the farmer to a gathering in the square. Married to Ann, route 1, she then takes the farmer up the mountain. Route 7 was followed to the square only.
  - After the dead chicken's event, its record was empty, and the "discard count" and the fourth confession count, "let animal die", had both gone from 0 to 1.
- **Conclusion:** the address mode, the bookshelves' stages and visits, the order, its timer, and the ending's route act on the Japanese release as on the North American one (status: verified on Rev 1, for Karen's question, the shelves' rules in the table, the orders tried, and routes 1, 7, 10, and 12 to 16). The order at 0x305E is the blacksmith's, not the carpenter's, on both releases, and event flag 0x37 says that he is working on it: while it's set, his shop stays closed. Estate flag bits 20, 8, and 9 record that the Mayonnaise Maker, the Cheese Maker, and the Yarn Maker were delivered, not the builds that the decompilation names, which corrects the conclusion of E060 (status: verified). The "discard count" counts the animals that died, and 10 of them bring the ending's route 10 (status: verified). The other brides' questions, routes 0, 2 to 6, 8, 9, and the rest of route 7, and placing an order at the smithy weren't played on the Japanese release (status: not tested).

## E077: Replay the edited saves on the Japanese release

- **Date:** 2026-12-27 and 2026-12-28
- **Release:** Japan, SLPS-02489, Rev 1 (CRC-32 `7cc9fb3e`, identified in E075), and North America, SLUS-01115 (identified in E006), for comparison
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, in copies that ran at 16 times real speed with the BIOS SCPH101, and the 153 edited cards kept from E015 to E074. The decompilation's `src/overlay/11_GF_FARM/estate.c`, `menu/status_pages.c`, `menu/shop_dialogues.h`, and `event/event_commands.c`, read in the clone that E075 cites. In these, the North American lists add 1 to the birthday's day for sheep only, the marks for the estate flags are drawn side by side, `estate_basket_check` runs at night and tests that the held item is the basket, and the race's medal total is a signed 2-byte value.
- **Change:** a script converted each card's Diary 1 to the Japanese layout, as in E075, with the state's table addresses and the runs table of a Japanese save. Each card was loaded on both releases, and RAM was read. Then the farmer was put at the diary, 1234 was written to the BIOS's random seed at RAM 0x80009010, and he slept with "Make diary entry and then sleep". The script compared every field of the two RAM images and of the two new saves, by its name in the spec. The other cards:
  - Six cards with markers in the fields that no edited card had set: the animals' and sprites' heights and unused values, the modifiers and counts of stored items, the player's hidden fields, the villagers' fields, and the paddings.
  - Twelve of the cards again on both releases, with the seed 4321, to tell random fields from differences.
  - Four cards that merge earlier edits, each with its own value in the farm's counts, for the status pages and a tour of the day. The tour used the toolbox, refrigerator, cabinet, stove, options, silver hoe, watering can, mailbox, feed bins, coop, barn, and stable.
  - Japanese cards with the name codes 0 to 275 and 0xFFD in the names of the chickens, cows, and harvest sprites, and one card for each of 0x1FF, 0x200, 0x3FF, 0xFFC, 0xFFE, 0xFFF, 0x7FFF, 0x8000, and 0xFFFE in a sprite's name.
  - Two cards with estate flag bit 11 set, one with the basket, item 0x64, in the farmer's arms, and one with his arms empty.
  - The North American save made after the night of `e048-d-ending-house1`, a Saturday, loaded on the Japanese release, where the TV was turned on.
  - E058's card `e058-m-medals`, "18 Wed" with 100,000 medals, taken to the horse race.
  - One Japanese card with junk from image offset 0x62AC to 0x7C84.
- **Bytes changed:** in each card, the fields above and the checksums.
- **Results:**
  - Of the 153 cards, 151 loaded on both releases, as did the 6 marker cards, and 140 of those 157 saved after the night on both. The rest held states that stop the farmer from sleeping, such as a dead farmer or a wedding, or didn't reach the diary's menu in the script. The other two, `e039-a-live-markers` and `e039-c-animal-scalars`, stopped the North American game at this speed, and didn't open the menu on the Japanese one, so they weren't compared.
  - After the load, and after the night, every field had the same value on both releases on every card, except the ones below.
  - These fields differed on some cards. With the second seed, they also differed between two runs of one release: the animals' and sprites' current actions, timers, and places, the item shown, which is the color of the umbrella, the chickens' sick days, the villagers' friendship and affection, new weeds on the field, and tomorrow's weather. The frame count differs in every run.
  - On single cards, the clock, the farmer's mode, or a held item differed where one release was a few frames ahead, such as when an event had already started.
  - These fields always differed: the RAM addresses, which are the sprites, the state's table addresses, the runs table, and the player's toys, and the trail of the farmer's last steps, which the game builds again on each load.
  - With `e044-a-estate`, both seeds gave a difference in run 18, the stamps. In that card, estate flag bit 11 says that the farmer owns the basket, the basket's record isn't enabled, and his arms are empty: the edit had put item 0x64 in the tool's place. The Japanese night put the basket at location 1, X −5000, Z 2300, and set its bit 0. The North American night left it. The two basket cards agreed: with the basket in his arms, both releases set it down there, and with his arms empty, only the Japanese one did. The Japanese routine is the same as `estate_basket_check` but for the test of the held item, which it doesn't have.
  - The status pages showed the same values on both releases, with two differences. For chickens and cows with birthday day 5, the lists showed 5 on the North American release and 6 on the Japanese one, and both showed 6 for sheep. With bits 2 and 7 of the estate flags set, the North American page drew two fish side by side, and the Japanese one drew them in the first and the last of six places.
  - On the tour, every step left the same values in RAM on both releases, but for a minute or two on the clock. Among them, the hoe and the watering can changed stamina, fatigue, and tool skill, cooking a salad took the turnip from the refrigerator, and the four options were set.
  - Each name code from 0 to 275 drew one character, and 0xFFD a space. Of the nine codes above 275, only 0x7FFF stopped the game; the others loaded, and what they draw wasn't recorded.
  - At the race, both releases' boards showed 100,000 medals, then 99,999. After the first race, RAM held −31,073 on both, which is 99,999 cut to a signed 2-byte value, and the second race's board showed it.
  - On the Japanese release, turning on the TV on the Saturday set the ending's route to 5 and the offers to 0, 1, 0, 3, and five 0s, as in E048's card D. The bookshelves and the visits stayed.
  - The junk after 0x62AC didn't come back: the next save held zeros there and 0xAA in the last byte, which had been 0xA5.
  - The two releases' item tables in RAM, compared row by row, hold the same numbers and prices. Only the flags of item 0x148 differ, 0x0001 and 0x0110. The crop table, the tile rules, and the picture grids are the same.
- **Conclusion:** the Japanese release loads, changes, and saves each field of the save image as the North American one does (status: verified on Rev 1). The fields that E067, E071, and E045 left open stay as they were there: `flags`, `happiness`, and `sound_sequence` (status: hypothesized). The Japanese release differs in the day it shows for the birthdays of chickens and cows, the places of the fish marks, and when the night sets the basket down (status: verified). Its name codes are those in the write-up (status: verified for 0 to 275 and 0xFFD). On both releases, a race cuts more than 32,767 medals to a signed 2-byte value, which corrects E036's conclusion that nothing changes the stored value (status: verified for 100,000 medals). For fields that act in moments that weren't played on the Japanese release, such as the library's bookshelves, a carpenter's order, and the ending, only the load and the save were seen there. The code that uses them is the same but for offsets, texts, and the compiler's choices, where it was compared. Rev 0 wasn't replayed.

## E076: Put a harvest sprite in the Japanese release's PocketStation file

- **Date:** 2026-12-27
- **Release:** Japan, SLPS-02489, Rev 1 (CRC-32 `7cc9fb3e`) and the original edition (Rev 0 below, CRC-32 `cd28eebb`), both identified in E075.
- **Starting point:** member 19 of each revision's `A_FILE.BIN`, the save program, and card copy `073-e075-jp-rev1-first-save` in PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with the BIOS SCPH101 and no PocketStation BIOS. The [psx-spx PocketStation chapter](https://github.com/psx-spx/psx-spx.github.io/blob/0d531d3248b4aa85cbc990ee8a3e3a5331df6c81/docs/pocketstation.md) describes the header of a PocketStation program, read verbatim on 2026-12-27.
- **Change:**
  - In the diary menu, the fifth row, コロボックルと遊ぶ, was chosen with an ordinary card in slot 1, and then the first sprite, Chef.
  - The same was then done with the game's PocketStation check bypassed: its first two instructions in RAM, at 0x801408C0 on Rev 1 and 0x80142B54 on Rev 0, were replaced by a return of 1, the value for a PocketStation. The game then wrote its file to the ordinary card. Rev 1's card is card copy `075-e076-jp-rev1-sprite-in-pocketstation-file`.
  - Two cards were made from that copy, with bit 5 set in Chef's flags in Diary 1, and loaded on Rev 1 with the same bypass. In the file of `e076-a-jp`, the record at 0x580 holds 300, 22, and 33 at bytes 0x08, 0x10, and 0x18, 200 at byte 0x64, and 5 in each of the zero values at 0x0C, 0x14, 0x1C, 0x68, 0x6C, and 0x70. `e076-b-jp` has the first four edits, and 0x11111111 at byte 0x74.
  - In a save state at the sprite list, Chef's job bit 0 was set in RAM, with 5 job days.
- **Bytes changed:** in Rev 1's RAM, putting Chef in changed the flags at 0x8007B780 from 0 to 0x20. In the file, the values under "Change".
- **Results:**
  - The save program contains the file whole: 81,920 bytes from member offset 0xEB34 on Rev 1 and 0xEDE8 on Rev 0. It starts with a title frame, "SC", 3 icon frames, 10 blocks, and the title 牧場物語　コロボックルと遊ぶ. Bytes 0x50 to 0x5F are a PocketStation header by psx-spx: 3 file viewer icon frames, the identifier `MCX0`, 1 entry in the program's icon list, and the entry point 0x02000600, which is file offset 0x600.
  - Before byte 0xCA2C, the two revisions' files differ in 6,257 bytes, the first of them between 0x8180 and 0x81FF.
  - The row opened a list of the seven sprites with their hearts and jobs, and asked for one to put in the PocketStation or bring back, saying that a sprite can only return to the same farm. With the ordinary card, choosing Chef gave a message that neither slot has a PocketStation, and the list came back.
  - With the bypass, both revisions wrote `BISLPSP02489-FARMP`, 81,920 bytes in 10 blocks. Up to 0xCA2C, it differs from the disc's program only in the 0x80-byte record at 0x580, all zero on the disc. The record was the same on both revisions: 7 at byte 0x04, the farm's and the player's names at 0x24 and 0x44, the hearts 50 at 0x64, and at 0x74 the 8 bytes of the save ID. From 0xCA2C on Rev 0 and 0xCA30 on Rev 1, the file holds the save program's own variables, which follow its copy of the PocketStation program in RAM.
  - Chef's row then showed the white figure that bit 5 draws, and choosing Chef offered to bring the sprite back or to cancel.
  - Bringing Chef back from `e076-a-jp` warned that the file is deleted, and asked. After that, RAM held harvest skill 300, water skill 22, animal skill 33, hearts 200, which the list showed as 8 hearts, and flags 0, and the card's directory marked the file's 10 blocks as deleted. The 5s went nowhere: the routine reads only the four values.
  - `e076-b-jp` was refused, with a message that the data in slot 1 isn't the chosen sprite's. Nothing changed. The routine compares the sprite's number, both names, and the 8 bytes of the save ID.
  - Cancelling cleared bit 5 without reading the card, and left the hearts and skills as they were, after a warning that the sprite in the PocketStation can't come back.
  - With a job, Chef was refused: a sprite that has a job can't go in.
  - In Rev 1's code, putting a sprite in also sets its job days to 0 and clears its job bits.
  - The North American save program, member 15, also names the file, and its texts hold the PocketStation messages in English, but it has no routine that clears bit 5 as the Japanese one does, and no `MCX0` mark was found in its archive members below 700,000 bytes. In the decompilation's `src/overlay/11_GF_FARM/menu/house.c`, read in the clone that E075 cites, the menu to sleep and to read the diary has four options.
- **Conclusion:** `BISLPSP02489-FARMP` is a PocketStation program that plays with one harvest sprite, and the diary menu's fifth row copies it from the disc with the sprite's skills, hearts, and farm in the record at 0x580 (status: verified on both revisions). The sprite's flag bit 5 marks it as away in the PocketStation, and bringing it back loads the three skills and the hearts, and deletes the file (status: verified on Rev 1). What the program changes on a PocketStation, what the 7 at byte 0x04 means, and whether the program uses the record's zero values is unknown: running it needs a PocketStation BIOS. The bypass replaces only the game's check for the device, so what a real PocketStation adds to the exchange wasn't seen either.

## E075: Compare the Japanese release's save with the North American one

- **Date:** 2026-12-27
- **Release:** Japan, SLPS-02489, the original edition (Rev 0 below, CRC-32 `cd28eebb`, [Redump disc 27060](https://redump.info/disc/27060)) and Rev 1 (CRC-32 `7cc9fb3e`, [Redump disc 27755](https://redump.info/disc/27755)), compared with North America, SLUS-01115 (identified in E006). The size, sector count, CRC-32, MD5, and SHA-1 of both Japanese images match their Redump entries.
- **Starting point:** the three disc images, and the decompilation's `src/overlay/15_saveload/saveload.c` and `src/include/actor.h`, read verbatim in a clone at the commit cited in the README. Then PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with the BIOS SCPH101 and an empty card.
- **Change:**
  - From the discs: the save program is member 19 of the Japanese `A_FILE.BIN`, and member 15 of the North American one. A script ran each release's own routines that fill the slot record, pack the save, insert and write the checksums, check them, and unpack the save, in the CPU emulator Unicorn, on RAM where every word was different, and matched the output with the RAM it came from. Another script aligned the routines of the farm, title, and save programs of SLUS-01115 and Rev 1 that have the same instructions, and compared the addresses they use in the saved regions.
  - In the game: a new game on Rev 1, with names of 6 characters for the player and the farm, saved to Diary 1 as card copy `073-e075-jp-rev1-first-save`. Card `e075-a-jp` holds that save with money 123,456 and new names in Diary 1, the North American save of card copy `010-bought-chicken-saved` converted to the Japanese layout in Diary 2, and Diary 1 with the tag 0x15 in Diary 3. It was loaded on Rev 1. Card `e075-b-jp` has a wrong combined checksum in Diary 1, with the slot record's checksum recomputed, and the edited save in Diary 3. It was loaded on Rev 0, which then saved over Diary 1, as card copy `074-e075-jp-rev0-saved`.
  - The conversion drops the last two values of each of the 51 names in the image, moves up what follows, and keeps the Japanese save's own tables of RAM addresses, `table_pointers` and `runs`.
- **Bytes changed:** none in a pair. The converted save differs from the North American one as the conversion says, and in its checksums.
- **Results:**
  - Predicted from the code, the same for both Japanese revisions: names of 7 values instead of 9, a used image of 0x62AC bytes instead of 0x6378, a slot record of 0x34 bytes instead of 0x3C with the combined checksum at 0x230, and the same chunks and XOR checksums. The regions of Rev 0 are at RAM addresses 0xDB0 below Rev 1's, except the two runs that the save code reaches through the runs table.
  - For SLUS-01115, the same run gave the region table that the write-up already had.
  - Of 492 pairs of an address and its shift from the aligned routines, 486 fit the 51 shorter names. The other 6 use the start of the game's state plus 0x8000 as a base, which falls inside the animals by chance.
  - The name entry stopped at 6 characters. The save on the card is `BISLPS-02489-FARM0`, 32,768 bytes, and passes the checksums with the combined one at 0x230. Every region was at the predicted offset, equal to RAM read after the save, except for the live values in the animals, the state head, the clock, and the player that go on changing. The padding was zero.
  - The title frame of the first save reads "牧場物語　日記１　　１年目春の月　３日": the diary's number, the year, the season, and the day.
  - Rev 1 listed all three diaries of `e075-a-jp`. Diary 1 showed 123,456G and the names written, and RAM held them. Diary 2 showed the 5th of Spring, 3,500G, one chicken with its name and birthday, two hearts for each harvest sprite, and expenses of 1,700G, as the North American save holds. Diary 3 was refused, with a message that the diary is broken.
  - Rev 0 refused Diary 1 of `e075-b-jp` with the same message, and loaded Diary 3, a save that Rev 1 had made, with the same money and names. The save it then made passes the checksums, and its regions match Rev 0's RAM addresses in the same way. Read with the Japanese spec, 9,667 of its 9,739 fields held what RAM held after the save, among them all 37 villagers' records and both runs. The other 72 are live state, such as the farmer's trail, the dog's task, and the frame count.
  - The name codes follow the kana table on the entry screen: 0 to 4 are あ to お, 5 to 8 か to け, 10 to 15 さ to た, and 20 to 22 な to ぬ. The letters of the North American save's names showed as kana.
  - Archive member 12, which holds the event scripts, is the same file on Rev 1 and SLUS-01115. On Rev 0, 7,873 of its bytes differ.
  - The Japanese save program also names a file `BISLPSP02489-FARMP`, and its diary menu has a fifth row, to play with the harvest sprites, which weren't tried.
- **Conclusion:** the Japanese release's save has the same fields in the same order as the North American one, and differs in the length of its names, which moves every field after the first name. Its checksums work the same way, with the combined checksum at 0x230. Both revisions use one layout, and Rev 0 loads a save of Rev 1 (status: verified for the regions, the slot record's fields, the checksums, and the fields the screens showed). That every other field keeps its meaning is hypothesized, from the code that the releases share. Inside the event flag block, the flags mean the same on Rev 1 as far as the event scripts set them, since the scripts are the same file (status: hypothesized).

## E074: Litter, give a hated gift, hit a chicken, and confess at the church

- **Date:** 2026-12-27
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. The card starts from card `e052-d-gate` of E052: "6 Fri" of Spring at 9:50, sunny, with day counts 1, 0, 2, 0, 0, and 0. The decompilation's `src/overlay/11_GF_FARM/menu/photo_album.c`, `people/player.c`, `people/villager.c`, `event/event_commands.c`, `event/event_rules.c`, `world/clock_events.c`, `farm_main.c`, and `picture_cells.c`, read verbatim in a clone at the commit cited in the README, and the disc's event scripts and areas, read with `disc-data`. In these:
  - The screen that ranks the six counts, which the decompilation names a result screen in a photo sequence, starts at a door zone with event 0x20. Only the church, sections 196 to 199, has such zones, and the texts of its rows are littered, razzed villager, didn't feed animal, let animal die, was mean to animal, and overslept. It lists the two highest counts and one of 19 other lines, picked at random. A choice takes 1 off its count and, for each row, adds friendship and affection to every villager, 1 and 200, 1 and 100, or 10 and 500 for rows 1, 2, and 4, or 1 affection to every chicken, cow, and sheep for rows 3 and 5. Row 6 adds nothing.
  - The door opens from 13:00 to 15:59, and not while event flag 0x76 is set, which the end of a confession sets and the morning clears.
  - A thrown item that lands on neither a field tile nor anything that takes it, while the area's map is 19, adds 1 to the first count and takes 1 friendship and 1 affection from every villager, not below 0.
  - Event command 22 adds 1 to the second count. 42 scripts run it: 41 of those from 351 to 400, and 424. In the two gift scripts read, 379 and 400, it follows the worst reaction to a gift, which takes 9 friendship.
  - A tool that hits a chicken, a cow, a sheep, or the horse adds 1 to the fifth count.
  - The morning's step adds the hours past 8:00 to the sixth. It runs when the clock stands at 6:00.
- **Change:** `card-fields edit` built card `e074-a-counts`: the six counts 0, 0, 0, 0, 5, and 3; the hammer, 0x10, in the hands; item 0x5B, which the item table marks as hated by 33 villagers, in the hands and in item slots 0 and 1; and Joan, chicken 0, on the farm, place 1, at X -3800, Z 4000. Diary 1 was loaded. The farmer threw an item beside his house, hit Joan with the hammer, walked to the town, area 0x20, and threw an item there, and walked on to the church, area 0xC4, where an event with Ann played. He left the church and came back in at 13:30. A script wrote his position 250 units from Cliff, villager 11, and pressed X to give him the item. For the confessions, a script loaded one save state from before that gift, wrote the farmer's position at the box's door, X -1325, Z 2264, opened it, and made one choice. Two runs used the counts as they stood, and four had other counts written to RAM first. The game wasn't saved.
- **Bytes changed:** Diary 1 differs from its starting point in the fields above and the checksums.
- **Results:**
  - In the house, the counts read 0, 0, 0, 0, 5, and 3, as loaded. The throw on the farm changed none. The hammer's hit on Joan took the fifth from 5 to 6.
  - The throw in the town took the first from 0 to 1, and every villager with friendship above 0 lost exactly 1. From a save state in the church, a throw there took it from 1 to 2.
  - Cliff's friendship went from 48 to 39, and the second count from 0 to 1.
  - At the box: "Tell me what you have done." With counts 1, 0, 0, 0, 6, and 3, the list read "Was mean to animal", "Overslept", "Left diary blank", and "Nothing". The first choice took the fifth from 6 to 5, and the chickens and livestock read gained 1 affection. The second took the sixth from 3 to 2, and nothing else read changed.
  - With 4, 1, 0, 0, 0, and 0, the list read "Littered" and "Razzed villager". The first took the first count to 3, and every villager gained 1 friendship and 200 affection. The second took the second count to 0, for 1 friendship and 100 affection.
  - With 0, 0, 4, 1, 0, and 0, it read "Didn't feed animal" and "Let animal die". The first took the third count to 3, and the animals gained 1 affection. The second took the fourth to 0, and every villager gained 10 friendship and 500 affection.
  - Event flag 0x76 was clear during a confession and set after it, and the door then showed "Confessional box...". From one state there, the box refused again with the flag set, and took another confession with the flag cleared in RAM.
- **Conclusion:** the six counts are what the farmer can confess at the church, not the ending's scores, as the write-up said before. The game loads them, lists the two highest, and takes 1 off the one confessed, with the effects above (status: verified). Littering in the village's map raises the first, a hated gift the second, and a tool's hit on an animal the fifth (status: verified for a chicken and the hammer). E045's night overslept until 10:00 with the sixth count at 8, and left it at 8, which agrees with the code: oversleeping doesn't raise it (status: verified). Event flag 0x76 means that the farmer has confessed today (status: verified); that the morning clears it is the decompilation's.

## E073: Sleep eleven nights without talking to the girls

- **Date:** 2026-12-12
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. The card starts from Diary 2 of card copy `031-e040-a-animals-overnight`, "6 Fri" of Spring, year 0, at 6:00, in the house, where every villager's flags are 0 and the five girls' affection and friendship are 0. The decompilation's `src/overlay/11_GF_FARM/people/villager.c`, `people/villager.h`, `event/event_commands.c`, and `src/main/graphics/screen_fade.c`, read verbatim at the commit cited in the README. In these:
  - Each night, `family_flags_update` goes through villagers 0 to 36. A villager with neither flag bit 9, talked to today, nor bit 10 set takes a roll, `rand_range(10) == 0`; on a hit, a girl loses 200 affection, and anyone else loses 1 friendship. Kai, Kano, the gourmet, Louis, Greg, and Won, villagers 25 and 29 to 32 and 35, take no roll. The night then clears bits 9 and 10.
  - `rand_range` steps one shared seed, a linear congruential generator, and nothing resets the seed outside the demo and input replays.
  - The live villager records start at RAM 0x80076220, 0x1D4 bytes each, with the friendship at byte 2, the affection at byte 4, and the flags at byte 0x1E.
  - `event_cmd_apply_var_table` applies one change to every villager from 1 to 36 but 27 and 33: to a girl's affection, and to everyone else's friendship.
- **Change:** `card-fields edit` built card `e073-a-affection`, from Diary 2 into Diary 1, with the affection of Karen, Ann, Elli, Mary, and Popuri set to 10,000, 11,000, 12,000, 13,000, and 14,000, and Karen's flags to 0x200, bit 9, as the control. `load-card` loaded it. Before each night, a script in `local/` read every villager's live record, wrote bit 9 into Karen's flags in RAM, and ran `save-diary 1`, which made the diary entry and slept; it read the records again in the morning, and kept the card as card copies `071-e073-night-01-saved` to `081-e073-night-11-saved`. The farmer stayed in the house and talked to no one. On the morning after night 3, "9 Mon", an event at the graveyard showed "We are all here today to pray", and `redux-control close:40 --close-settle 600` paged through it until the farmer was back in the house. On the morning after night 11, an event took the farmer out of the house again, and the run stopped there.
- **Bytes changed:** Diary 1 differs from its card copy's Diary 2 in the five girls' affection, Karen's flags, and the checksums.
- **Results:**
  - Before every night, the four other girls' flags had neither bit 9 nor bit 10, and Karen's held bit 9. After every night, Karen's held neither.
  - Karen's affection never changed overnight. The other girls lost exactly 200 eight times in 44 nights: Popuri on nights 3 and 4, Ann on nights 5 and 9, Mary on nights 5 and 8, and Elli on nights 9 and 10. No girl's affection changed overnight by any other amount, and no girl's friendship changed.
  - Of the 286 nights that the other villagers who take a roll spent with both bits clear, 29 lost exactly 1 friendship, and none changed by any other amount. Villagers 25, 29 to 32, and 35 never changed.
  - Card copy 081's Diary 1 held the same affection as RAM: 9,000, 9,600, 10,600, 11,600, and 12,600.
  - Between night 3's morning and night 4, through the graveyard event, every girl lost 1,000 affection, Karen included, and every other villager from 1 to 36 but 27 and 33 lost 20 friendship; villager 0 lost none.
- **Conclusion:** each night, a girl whose flags have neither bit 9 nor bit 10 can lose 200 affection, and other villagers 1 friendship, on a roll; one talked to that day doesn't lose any (status: verified). 37 losses in 330 such nights, 11.2 percent, fit the decompilation's 1 in 10: 8 or more losses in the girls' 44 nights has about a 7 percent chance at 1 in 10. The control is weak on its own: 11 nights without a loss have about a 31 percent chance even without the bit, so the bit's effect rests on the code with this support. The graveyard event's change to every villager but 27 and 33 matches `event_cmd_apply_var_table`; what in the event made it, and whether paging through it answered a choice, is unknown.

## E072: Hold the player's wedding, ride a cow, and load junk in the position and the runs table

- **Date:** 2026-12-12
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at real speed. Cards W and J start from Diary 1 of card copy `010-bought-chicken-saved`, "5 Thu" of Spring, year 0, at 6:00, in the house, with the player's wedding unset (date -1, -1, -1, groom and bride -1), event flag 0x1B set and 0x122 clear, the selection date 0, 0, 0, 0, the farmer at X -90, height 0, Z 541, and the runs table's last 2 bytes, image offset 0x59BE, zero. Card R starts from Diary 1 of card copy `060-e057-a-night-saved`, the same morning, in the rain, with livestock record 0 kind 0x162 in the barn, growth days 0, and the cow reins 0. The decompilation's `src/overlay/11_GF_FARM/event/event_commands.c`, `farm_init.c`, `farm_main.c`, `world/clock_events.c`, `people/family.c`, `people/player.c`, `people/player.h`, `people/harvest_sprites.c`, `people/harvest_sprites.h`, `menu/status_pages.c`, and `animals/livestock.c`, read verbatim at the commit cited in the README. In these:
  - Events 162 to 166, the player's weddings to Popuri, Ann, Karen, Elli, and Mary, have triggers in the house's sections, 80 to 91, on trigger mode 8 and conditions 50 to 54, as `event-flags --events` lists them. Each condition holds when the wedding record's bride is that girl and `wedding_offer_state(-1)` returns yes: the groom isn't -1, today's date is allowed, event flag 0x1B is set and 0x122 clear, and the record's date has come. The game posts mode 8 when the farm starts in the house, as a load does, and each morning.
  - `wedding_hold(-1)` calls `family_set_bride`, which sets the wife's index and villager and copies the clock's whole date, year and weekday included, into the selection date. Then it stamps the wedding's date with the clock's date, sets the bride's married flag, 0x1C for Karen, clears 0x1B, and sets 0x41.
  - With `cowReins` set, X on a farm target with bit 1, a cow, mounts it and sets player state flag bits 7 and 8, riding a cow and riding; without it, X does the cow's usual action. A cow's kind follows its growth days: below the young and adult thresholds, the game makes it a calf or a young cow.
  - No code reads or writes bit 7 of a harvest sprite's flags: the `HelperFlag` enum names bits 3 to 6 and 8 to 11, and no mask in the code covers bit 7.
- **Change:** `card-fields edit` built three cards, from Diary 1 into Diary 1:
  - `e072-w-wedding`: the player's wedding at year 0, season 0, day 2, weekday 0x77, groom 41, the player, and bride 3, Karen; the selection date's year 0x7777 and weekday 0x5555.
  - `e072-j-junk`: the farmer's height -50 and the position's padding 0x5AA5A55A; the runs table's last 2 bytes 0xA5 0x5A.
  - `e072-r-reins`: the cow reins 1; livestock record 0 with growth days 31, harvest sprite number -1, place area 1, the farm, at X -3800, Z 4400; the weather sunny, value 0, with event flag 0x12 set and 0x13 clear.

  `load-card` loaded each card, and `card-fields show ram` read the fields when a room or an event showed. With card W, X was pressed 40 times through the event, and `save-diary 2` saved, kept as card copy `069-e072-w-wedding-saved`. With card J, `save-diary 2` saved, kept as card copy `070-e072-j-junk-saved`. With card R, the farmer walked out; a villager's gift event played, and R2 put the gift away. A script walked him 330 units to the cow's right, turned him left, and pressed X, then pressed X again to get off, wrote 0 to the cow reins in RAM, and pressed X on the cow four more times. An earlier card R, without the growth days and in the barn, was loaded first.
- **Bytes changed:** each card's Diary 1 differs from its card copy's in the fields above and the checksums. Results:
  - Card W: in the house, RAM held the wedding and the selection date as saved, and the morning went to the church, where the wedding played. After it, the next morning, "6 Fri", showed in the house. RAM then held the wedding's date as year 0, season 0, day 4, weekday 4, groom 41, bride 3; the selection date 0, 0, 4, 4; the wife's index 0 and villager 3; flags 0x1C and 0x41 set and 0x1B clear. Card copy 069's Diary 2 held the same.
  - Card J: in the house, the height read 0, the padding 0x5AA5A55A, and the runs table's last 2 bytes 0. Card copy 070's Diary 2 held the same.
  - Earlier card R: once the farm had started, livestock record 0 read kind 0x160, a calf, and record 1, a sheep of kind 0x165 on the card, read 0x164, a lamb; both had growth days 0.
  - Card R: on the farm, livestock record 0 read kind 0x162 at X -3800, Z 4262, and walked off. X beside it, with the reins at 1, put the farmer on the cow's back, with state flags 0x4000184, bits 7 and 8 set, and he rode it. X got him off, and the bits were clear. With the reins at 0, X beside the cow showed the farmer's line petting Bess, and he stayed on foot.
- **Conclusion:** the player's wedding record starts the wedding at the church on the first morning in the house on or after its date, while flag 0x1B is set; the wedding stamps the record's date, weekday included, with the day's, and copies the whole date into the selection date (status: verified). With the cow reins set, X on a grown cow mounts it; without them, X pets it (status: verified). The load puts the farmer on the ground, so the saved height doesn't matter, and it keeps the position's padding (status: verified). The runs table's last 2 bytes come from RAM, like the rest of the table, which the game doesn't load: junk saved there was zero in RAM and in the next save (status: verified). Bit 7 of a harvest sprite's flags is unused: no code reads or writes it, and E041 saw the load and the night keep it (status: verified).

## E071: Load saves with a held farm action and with animal flag bits set

- **Date:** 2026-12-12
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at real speed. Every card starts from Diary 2 of card copy `031-e040-a-animals-overnight`, "6 Fri" of Spring, year 0, at 6:00, with the weather set to sunny as in E052: Joan, chicken 0, and Kk, chicken 1, in the coop with flags 0x4000, Joan 2 days sick; a calf, livestock 0, with flags 0x200000; the adult dog with flags 0xC000 and affection 1; no eggs in the coop's item records. E040 had set every byte of the six farm actions from its offset, 0x40 to 0x7E, with the kind and task set to 0, and its night left three of them in Diary 2, slots 0, 1, and 4, whose flags 0x74737271, 0x67666564, and 0x407E7D7C have bit 17 set, and zero in slots 2, 3, and 5, whose flags 0x5A595857, 0x4D4C4B4A, and 0x7271706F don't. The decompilation's `src/include/actor.h`, `src/overlay/11_GF_FARM/animals/animals.c`, `chicken.c`, `livestock.c`, `dog.c`, `farm_init.c`, `event/event_commands.c`, and `src/main/text/text.c`, read verbatim at the commit cited in the README. In these:
  - When the farm starts, `farm_actions_clear(0)` clears every farm action without bit 17, `ACTOR_FLAG_HELD`. Putting a held item down hands its slot to `farm_place_held`, which clears bit 17 and gives a caught bug, such as the cricket 0x118, its task.
  - Overnight, a chicken marked fed yesterday, bit 4, lays an egg by its affection, and from 200 a golden egg, 0xE8, when bit 6, `ACTOR_FLAG_PRIZE_WINNER`, is set. A chicken sick for 3 days or more can die, which sets bit 8, `ACTOR_FLAG_DIED`; dying of age sets bits 8 and 19, `ACTOR_FLAG_DIED_OF_AGE`.
  - Overnight, the dog gains 2 affection with bit 2 set, and the night clears bits 1, 2, and 5. The night clears a cow's or sheep's bits 0, 1, 2, 3, `ACTOR_FLAG_COW_CUE_TODAY`, which milking sets, and 13, `ACTOR_FLAG_APPROACHING_PLAYER`.
  - The morning's death event tests `farm_kind_selected(7, 3)`. For a dead record it takes `diedOfAge = flags & ACTOR_FLAG_DIED_OF_AGE` and matches kind 1 when `diedOfAge == 1` and kind 2 when `diedOfAge == 0`. `farm_clear_flagged_items` then clears every record with bit 8.
- **Change:** a short Python script built four cards from card copy 031's Diary 2 and recomputed every checksum:
  - `e071-a-cricket`: farm action 0 set to a cricket, kind 0x118, with flags 0x20000, area 1, countdown 0xFF, and junk in the fields that actions don't use: bytes 0x41 to 0x52 in the name, hearts 0x3344, the wait timer 0x0555, the birthday 5, 2, 17, 3, 0x7777 at byte 0x32, and 0x5A 0xA5 in the padding at 0xAE. The farmer's second hand record, image offset 0x30EA, set to item 0x118, modifier 0, count 1.
  - `e071-b-night`: the dog's flag bit 2 set and bits 1 and 5 clear, with affection 100. The calf's bits 3 and 13 set. Joan's bit 4 set and bit 6 clear, Kk's bits 4 and 6 set, both with affection 220.
  - `e071-c-died`: Joan's bit 8 set.
  - `e071-d-old-age`: Joan's bits 8 and 19 set.

  `load-card` loaded each card from Diary 1, and a script read the animals' region in RAM from 0x800742EC once a room showed. With cards A and B, `save-diary 2` slept and saved to Diary 2, kept as card copies `067-e071-a-cricket-saved` and `068-e071-b-night-saved`. With card A, the farmer then walked out onto the farm and pressed X. With cards C and D, a script pressed X every 100 frames 14 times and took a screenshot after each; with card D, the farmer then walked out onto the farm.
- **Bytes changed:** each card's Diary 1 differs from Diary 2 of card copy 031 in the fields above, the weather value and its flags, and the checksums. Results:
  - Card copy 031: slots 1 and 4 of Diary 2 equal Diary 1's in all 0xB0 bytes, and so does slot 0. In RAM after card A's load, slots 1 and 4 still equal them in all 0xB0 bytes.
  - Card A: in the house, farm action 0 held all its bytes as saved, and the hand record held 0x118. The farmer didn't show a cricket. Card copy 067's Diary 2 held farm action 0 and slots 1 and 4 byte for byte as loaded, and the hand record 0x118. On the farm the next morning, action 0 was unchanged; X emptied the hand record and set all 0xB0 bytes of action 0 to zero, and no cricket showed. Slots 1 and 4 kept their junk.
  - Card B: card copy 068's Diary 2 held egg record 0 with item 0x124, an excellent egg, and egg record 1 with 0xE8, a golden egg, both in place 4. Kk's flags were 0x4040, bit 6 kept; Joan's were 0x4100, with bit 8 set and bit 19 clear, her days sick 3. Both had affection 200. The calf's flags were 0x200000, bits 3 and 13 clear. The dog's affection was 102, and its flags 0xC800, bit 2 clear and bit 11 set.
  - Card C: the morning began at the graveyard at 7:00. The pastor named "Joan's" soul, and the poultry farm's owner told the farmer she had believed he would take good care of it. After the event, chicken record 0 was zero.
  - Card D: the house showed at 6:00, with no event through the 14 presses, and on the farm a villager brought a gift. Chicken record 0 kept kind 0x109 and flags 0x84100 throughout.
- **Conclusion:** the game keeps a farm action with bit 17, which marks it held by the farmer, through the load, the farm's start, the night, and the save, every byte included, kind 0 too, and clears every one without it. The fields that actions don't use, such as the name, the hearts, the birthday, byte 0x32, and the padding at 0xAE, are kept as they are while the slot is held (status: verified). X on the farm with a held cricket emptied the hands and cleared its slot (status: verified). Bit 6 makes a chicken of 200 affection or more lay a golden egg (status: verified). Bit 8 marks a dead animal: the morning holds a funeral that names it and clears its record, and the night set it for a chicken whose days sick reached 3 (status: verified, for one roll). With bit 19 too, the death event doesn't find the animal, as the decompilation's `diedOfAge == 1` test predicts: no funeral, and the dead record stays (status: verified). The night adds 2 to the dog's affection with bit 2 and clears it, and clears a calf's bits 3 and 13 (status: verified).

## E070: Load a save with junk in its title frame, icons, and slot record, and save over it

- **Date:** 2026-12-12
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at real speed, with the BIOS `SCPH101.BIN`. Card copy `010-bought-chicken-saved`, whose one save is Diary 1 at "5 Thu" of Spring in the first year, with title frame bytes `SC`, 0x13, and 4, the title "HARVEST MOON FILE1 Yr 1 Spring" in full-width characters, and a slot record with weekday 4 and zeros from save offset 0x239 to 0x27E. The decompilation's `src/overlay/15_saveload/saveload.c` and `saveload.h`, read verbatim at the commit cited in the README, and the disc's archive member 16, read with the archive reader of `event-flags`.
- **Change:**
  - A short Python script compared the icon frames, save offsets 0x80 to 0x1FF, and the title frame's palette, 0x60 to 0x7F, of every save on the 64 card copies with archive member 16. The decompilation reads its first 0x900 bytes and takes diary n's three frames at offsets 0x000, 0x0C0, and 0x180, plus 0x240 for each diary after the first, each frame 0x40 bytes into its image, and the palette 0x14 bytes into the first frame's image.
  - The script built card `e070-a-junk` from card copy 010: bytes that depend on the save offset, `(offset × 0x3B + 0x5A) & 0xFF`, never 0, from save offset 0x03 to 0x1FF, which are byte 0x03, the title, the reserved bytes, the palette, and the three icon frames; the weekday 0x5A5A at 0x206; and the same junk from 0x239 to 0x27E, with the record's checksum at 0x27F recomputed. `load-card` loaded it from Diary 1. A script searched RAM in the house for 16-byte runs of the junk. `route go pick_menu` walked the farmer to the diary, and he slept with "Make diary entry and then sleep" and saved over Diary 1, kept as card copy `066-e070-a-junk-saved`.
  - The script built card `e070-b-blocks-1` from card copy 010, with only byte 0x03 of the title frame set to 1. PCSX-Redux started without a disc, with `e070-b-blocks-1` in slot 1 and an unchanged copy of card copy 010 in slot 2, and X opened the BIOS's memory card screen.
- **Bytes changed:** card A differs from card copy 010 in 580 bytes, all from save offset 0x03 to 0x27F. Card B differs in 1 byte, save offset 0x03. Results:
  - In the decompilation, the save builds the title frame from scratch each time: `SC`, 0x13, 4 as `SAVE_FILE_BLOCKS`, the title from the slot record's date, zeros in the reserved bytes, the palette and three frames of the diary's own icons from archive member 16, and nothing else. Nothing in the game reads the title frame or the icon frames back. The slot record in RAM, `SaveSlotRecord`, is 0x3C bytes: the fields up to 0x37, then 4 padding bytes. When the save screen lists the diaries, the game copies each slot's 0x3C bytes from the card into its record for that slot. The save then writes the clock's date, the names, the save ID, and the tag into the record, and copies all 0x3C bytes into a buffer it has zeroed. The combined checksum then takes byte 0x38. The title code copies the weekday into a local value that it never uses, and nothing else reads it.
  - Of the 118 saves on the card copies, 58 Diary 1 saves held Diary 1's palette and frames from archive member 16, and 54 Diary 2 saves held Diary 2's. The other 6, in card copies 054 to 059, were Diary 1 files that the scripts of E052, E053, and E055 had copied from a Diary 2 save, title "HARVEST MOON FILE2" included, and they held Diary 2's icons. Diary 1's and Diary 2's frames differ in 117 of each frame's 128 bytes. Every save held 0x13 and 4 at bytes 0x02 and 0x03.
  - Card A: the diary list showed Diary 1 as "5th of Spring 1st Year", with the farm's and the player's names, as for card copy 010. The diary loaded, a room showed at frame 5,116, and the date read Spring, day index 4, weekday 4. No 16-byte run of the junk was anywhere in RAM. The game slept and saved over Diary 1 after "OK to overwrite this diary?", and woke on "6 Fri".
  - Card copy 066's Diary 1: bytes 0x00 to 0x03 read `53 43 13 04`, the title "HARVEST MOON FILE1 Yr 1 Spring" with zeros after it, zeros from 0x44 to 0x5F, and the palette and all three frames equal to Diary 1's in archive member 16. The record's date read year 0, season 0, day 5, weekday 5. Save offsets 0x239 to 0x23B still held the junk, `7D B8 F3`, and 0x23C to 0x27E were zero.
  - Card B: the BIOS's memory card screen showed each slot's save as the same four animated icons, in the same places, and nothing told the two apart.
- **Conclusion:** the game writes `SC`, 0x13, and 4 at title frame bytes 0x00 to 0x03, builds the title from the slot record's date, which is the clock's date when it saves, writes zeros to the reserved bytes, and copies the diary number's own palette and three icon frames from archive member 16. It reads none of them back: the game listed and loaded a save with junk there, and its next save replaced every junk byte (status: verified). The BIOS's memory card screen showed a save with byte 0x03 set to 1 as it showed one with 4 (status: verified for that screen and that BIOS). The slot record's weekday is the clock's weekday when the game saves, and nothing reads it (status: verified). Save offsets 0x239 to 0x23B hold whatever that slot's record held there when the save screen read the card, because the game's record is 0x3C bytes, and 0x23C to 0x27E are zero (status: verified). A save to a slot that had no diary gets zeros at 0x239 to 0x23B in every save seen, as the decompilation's reset of the records gives (status: hypothesized; no experiment has put junk in a slot's record without a diary, because the game reads no record from such a slot).

## E069: Choose the wife's name for the player, read the library's shelves, load toy markers, and reach the ending

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring, year 0, at 6:00, single, in the house at level 0. In it, the address mode, the family's padding, and the ending's fields are 0, every villager's friendship is at most 50, villagers 18 and 22 at 50, and few items have been shipped. The decompilation's `src/main/text/text.c`, `src/main/game/farm_state.h`, `src/overlay/11_GF_FARM/people/family.h`, `family.c`, `people/player.c`, `people/player.h`, `farm_init.c`, `farm_main.c`, `farm_frame.c`, `menu/photo_album.c`, `world/scene.h`, `event/event_commands.c`, and `event/event_commands.h`, read verbatim in a clone at the commit cited in the README. In these:
  - Text insert 15 shows the player's name, "Honey", or "Darling" for address mode 0, 1, or 2. Scripts 80 to 84, one for each bride, set the mode to the answer's number less 1.
  - Loading the farm binds each toy record's animation block anew; nothing writes the 4 bytes before it.
  - X at a zone of kind 35, in place 0x15, shows the text of that zone's track at its stage and moves the stage on by the track's rule. The disc's area data holds ten such zones in sections 160 to 163, map 19, place 0x15, one for each track: tracks 0 to 4 upstairs and 5 to 9 on the ground floor, in the same boxes.
  - Event 347 starts as the farmer wakes in the house on Spring 1 of year 3. Its script first writes the ending's route: the married bride's slot, 0 to 4, or else 10 for 10 discards, 12 when no villager's friendship reaches 50, 13 for fewer than 11 shipments, 14 for a bare field, 15 with no sweetheart, 16 for an unloved dog, or 5 plus the favorite bride's slot. Then it reads the route back and branches on it.
- **Change:** a short Python script edited these cards and recomputed every checksum:
  - `e069-a-address`: the address mode 2, and request slot 0 ID 0 with arguments 80, 2, and 1, for event 80, Karen's question.
  - `e069-b-toys`: bytes counting up from 0x10, past 0xFF to 0x13, through the five toy records, image offsets 0x3330 to 0x3433, and the family's padding 0x1212 at 0x633E and 0x3232 at 0x635E.
  - `e069-c-library`: the track stages 0, 2, 1, 2, 1, 3, 3, 4, 2, and 1, the visits 0 and 1, Mary's affection 55,000, and the clock at 13:00.
  - `e069-d-ending`: year 2, Winter, day 29, the last night of year 2, and the route 0x1234.
  - `e069-e-ending-ann`: card D's edits, with flag 0x1B, single, cleared, and flags 0x1D, married to Ann, and 0x41, married, set.

  Each card was loaded from Diary 1, and RAM was read once a room showed. With card A, a save state was taken at Karen's question, and each answer was chosen from it. With card B, the farmer slept with "Make diary entry and then sleep" and saved to Diary 2, kept as card copy `065-e069-b-toys-overnight`. With card C, `route go` walked the farmer through areas 0x0, 0x20, and 0x24 to the library, area 0xA0, where event 10, Mary's welcome, started and ran while he walked about. A save state was taken after he talked to her. The walk to the shelves was blocked, so a script wrote the farmer's position at each shelf, X −1629, −1800, −1600, −1073, and −69, Z −978, 85, 1008, 1700, and 1700, with height 0 on the ground floor and −1440 upstairs. X was pressed once, then again until the text box closed. With cards D and E, the farmer slept with "Sleep without making diary entry", and X advanced the morning's text. The game wasn't saved, except with card B.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the fields above and the checksums.
- **Results:**
  - Card A: the address mode 2 in the house. Karen asked "What do you want to be called?" with "Dear", "Honey", and "Darling". After "Dear", the mode read 0, and her next line began with the player's name; after "Honey", 1, and "Honey". A first try at "Darling" read 1 and showed "Honey"; with the presses made separately, "Darling" read 2, and the line began with "Darling".
  - Card B, in the house: each toy record's first 4 bytes held the markers, and its other 0x30 bytes the same values as in card copy 010, with addresses from 0x8009A3F8. The family's padding read 0x1212 and 0x3232. Diary 2 held the same toy records and padding.
  - Card C: each shelf showed a book. Shelf 5, at stage 3, showed "Village Festivals - 3 -", and shelf 8, at stage 2, "Creatures of the Mountain - 2 -". After one read each, the stages read 1, 1, 1, 1, 2, 4, 3, 5, 3, and 5, and the visits 0 and 2. Flags 0x63, 0x64, and 0x65 were clear.
  - Card D: on Spring 1 of year 3, event 347 ran in front of the house, and the route read 13. The mayor said that the farmer had hardly had any crops to sell, and that the village had decided to ask him to leave.
  - Card E: event 347 ran, and the route read 1. The mayor asked the farmer to come with him, and everybody had gathered in the square.
- **Conclusion:** the address mode picks the name that the wife's lines insert: 0 the player's name, 1 "Honey", and 2 "Darling" (status: verified). The game rebuilds each toy's animation block on load, and keeps the 4 bytes before it and the family's padding (status: verified). The ten "track" stages are the library's bookshelves: each read shows the text of the stored stage, and moves the stage on by the decompilation's rule for that shelf; shelf 9's second count rises while Mary's affection is at least 55,000 (status: verified). Event 347, on Spring 1 of year 3, writes the ending's route over the TV's day stamp, from the marriage and the farm, and its script branches on it (status: verified).

## E068: Load event requests in each state, test day value 2 at the salesman's offer, and hold a past wedding

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring, year 0, at 6:00, in the rain, in the house at level 0, with 3,500 G. In it, the requests' state is 0 and every slot free, day value 2 is 0, first-bank counter 25 is 31 on loading, and every rival wedding is unset. The decompilation's `src/main/game/farm_state.h`, `src/overlay/11_GF_FARM/event/event_request.c`, `event_script.c`, `event_script.h`, `event_commands.c`, `farm_main.c`, `farm_init.c`, `field/field.c`, `estate.c`, `world/clock.c`, `world/clock.h`, `world/clock_events.c`, `people/family.h`, and `people/family.c`, read verbatim in a clone at the commit cited in the README. In these:
  - The request state is the first request's step: 0 start, 1 run, 2 finish, and 3 load wait. The handler table that a request's ID indexes has one entry, which runs that step. The start sets the done flag of the event that the first argument names, unless the third argument is 1, and clears the second, fourth, and fifth arguments. Then it reads the script and moves to run, or to load wait while the script is read in the background. The finish moves to 0 and frees the slot. Loading the farm in the house runs the first request.
  - A trigger queues its event with the current place as the second argument, and with 1 as the third for a repeatable entry.
  - Event 287's trigger, as the farmer leaves the house, needs sunny weather, first-bank counter 25 at 30 or more, the house at level 2, 5,000 G, and day value 2 below 4. On the disc, its script sets day value 2 to 4, and takes 5,000 G, or sets counter 25 to 0 and adds 1 to day value 2. Scripts 148, 154, 182, and 353 to 404 read or write day values 4, 0, 1, and 5 with the same steps, and the code writes value 3 when it gives an invitation.
  - The night holds a rival wedding whose date is today or past, Popuri and Kai's only on the day itself, stamps its date with the new day's, weekday included, and sets the couple's married and wedding-today flags. Nothing reads a wedding's weekday.
- **Change:** a short Python script edited these cards and recomputed every checksum. The request cards put event 287 for the house in slot 0, ID 0 with arguments 287, 2, the third argument given, 0x3333, and 0x4444, and day value 2 at 0x10.
  - `e068-a-req0`: request state 0, third argument 1.
  - `e068-b-req0-done`: request state 0, third argument 0.
  - `e068-c-req2`, `e068-d-req3`, and `e068-e-req1`: request state 2, 3, and 1, third argument 0.
  - `e068-i-state2-free` and `e068-j-state1-free`: request state 2 and 1, with every slot free.
  - `e068-f-value3` and `e068-g-value4`: today's weather 0, the house level 2, 6,000 G, counter 25 at 30, and day value 2 at 3 and at 4.
  - `e068-h-wedding`: Karen and Rick's wedding at year 0, season 0, day 2, weekday 0x77, groom 19, Rick, and bride 3, Karen.

  Each card was loaded from Diary 1, and RAM was read once a room or an event showed. With cards F and G, a script wrote the farmer's position next to the house's door, X 3000 and Z 800, because the walk to the door was blocked in the larger house, and Right took him out. With card H, the farmer slept with "Make diary entry and then sleep" and saved to Diary 2, kept as card copy `064-e068-h-wedding-overnight`.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the fields above and the checksums.
- **Results:**
  - Card A, in the house: the traveling salesman stood in the dark beside the farmer and said "You have a wonderful house. I brought something special for you…", then offered a flower vase for 5,000 G. While he talked, the request state read 1, and slot 0 read ID 0, with arguments 287, 0, 1, 0, and 0; flag 0x21A, event 287's done flag, was clear. "Buy" was chosen with 3,500 G: the money read 0, and day value 2 read 4. The state read 0, slot 0 was free, and flag 0x21A stayed clear.
  - Card B: the same event, with flag 0x21A set as it began. "Don't buy" was chosen: day value 2 read 0x11, counter 25 read 0, and the money stayed 3,500.
  - Card C: "Now Loading" for more than 5,000 frames, with the state 2 and slot 0 as loaded, markers included.
  - Card D: the salesman's offer, with the state 1, slot 0's arguments 287, 2, 0, 0x3333, and 0x4444, and flag 0x21A clear. After "Don't buy", day value 2 read 0x11, the state 0, slot 0 was free, and flag 0x21A was still clear.
  - Card E: "Now Loading" for more than 5,000 frames, with the state 1 and slot 0 as loaded.
  - Cards I and J: the house showed after the usual load, with the state 2 and 1 as loaded and every slot free.
  - Card F: as the farmer stepped out, the salesman's offer started, with the state 1 and slot 0's arguments 287, 0, and 1. "Buy" was chosen: the money went from 6,000 to 1,000, day value 2 read 4, and counter 25 stayed 30.
  - Card G: the farmer stepped out at 6:00, and no event started by 6:10, with day value 2 at 4 and the money 6,000.
  - Card H, in the house: the wedding as loaded, and flags 0x21 and 0x26 clear. After the night, "6 Fri", day 5 and weekday 5, the wedding read year 0, season 0, day 5, and weekday 5, with groom 19 and bride 3, and flags 0x21 and 0x26 were set. Diary 2 held the same wedding and a free request queue with state 0.
- **Conclusion:** the request state is the first request's step, which the game loads and resumes: 0 starts the request's event, 3 reads its script and runs it without the start, and 1 or 2 with a request queued keeps the load from finishing (status: verified). A request's first argument is the event whose script runs, the second the place, and a third of 1 keeps the start from setting the event's done flag; the start clears the second, fourth, and fifth (status: verified). Day value 2 counts the salesman's vase offers: event 287 plays only while it's below 4, and its script adds 1 on a refusal and sets 4 on a purchase (status: verified); the scripts read the other day values the same way. The night holds a rival wedding once its date has come or passed, and stamps the wedding's date, weekday included, with the new day's (status: verified).

## E067: Load saves with the player's last hidden fields edited

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, the save that E045 started from, "5 Thu" of Spring at 6:00, rucksack level 0; one card started from card copy `031-e040-a-animals-overnight`. The decompilation's `src/overlay/11_GF_FARM/people/player.c` and `player.h`, `farm_init.c`, `farm_main.c`, `picture_cells.c`, `world/clock_events.c`, `animals/animals.c`, `people/villager.c`, `event/event_commands.c`, `event/event_request.c`, `event/event_script.c`, `src/main/graphics/anim.h`, `src/include/actor.h`, and `src/overlay/27_GF_TITLE/title.c`, read verbatim in a clone at the commit cited in the README. In these, loading the farm clears the script steps and the velocity; the player's frame takes its buttons from the script's held and pressed buttons while state flag bit 23 is set, and the request step clears that bit while script running is 0; a walk the game takes on its own runs while state flag bits 1 and 3 are set, for countdown frames, holding the D-pad button that facing index picks; R2 puts a carried item away only while item slot item_slots - 1 is empty; picking up a record writes its address and kind to target and target flags; the farmer is drawn from the second animation block unless state flag bit 20 is set, and then from the first; and an event command clears the records of animals marked dead, adding 1 to the fourth day count for each. Only a new game and the debug window write happiness, and only a new game's name entry reads the sound sequence.
- **Change:** a short Python script edited these cards and recomputed every checksum. Offsets count from the player region, image offset 0x3060.
  - `e067-a-rebuild`: mode state 100, cow reins 1, script steps 0x80012340, target 0x80012350, target flags 0x5555, and velocity 111, 222, and 333.
  - `e067-b-slots`: rucksack level 1, item slots 2, and item slots 0 to 2 a tomato, 0x46, an egg, 0x86, and an apple, 0x57.
  - `e067-c-script`: script running 1, script held 0x2000, Right, and state flags 0x4800004, adding bit 23.
  - `e067-d-walk`: countdown 60, facing index 3, and state flags 0x400000E, adding bits 1 and 3.
  - `e067-e-dead`: Joan the chicken's actor flags 0x4900, adding bit 8, which the decompilation names died, and the six day counts 0.
  - `e067-f-mode`: mode 0x2C, which the decompilation names falling asleep.
  - `e067-g-sprites`: the second animation block, player bytes 0x260 to 0x28F, set to 0xA0 to 0xCF, and the first, bytes 0x290 to 0x2BF, to 0x50 to 0x7F.
  - `e067-h-sprites-dead`: cards G and E together.
  - `e067-i-level2`: rucksack level 2, item slots 8, tool slots 0 to 7 the sickle, hoe, ax, hammer, watering can, milker, clippers, and brush, and item slots 0 to 7 a turnip, a potato, a cucumber, a strawberry, a tomato, corn, an onion, and a pumpkin, 0x41 to 0x44 and 0x46 to 0x49.
  - `e067-j-collapse`: stamina 1 and the watering can, with 3 water, in the hands.
  - `e067-k-reins`: card copy 031 with cow reins 1.

  Each card was loaded from Diary 1, and RAM was read once a room showed. Save states taken there let one load feed several tests, with values written to RAM through the web server for the controls, as each result says. The game wasn't saved.
- **Bytes changed:** each card's Diary 1 differs from its card copy in the fields above and the checksums.
- **Results:**
  - Card A, in the house: mode state −2, script steps 0, and velocity 0, 0, and 0; cow reins 1, target 0x80012350, and target flags 0x5555 as loaded. Outside, X facing the dog lifted it: the held item became 0x107, the target 0x800759E4, the dog's record, and the target flags 0x2100. A second X put the dog down.
  - Card B, in the house: rucksack level 1, item slots 2, and the three items as loaded. R2 put the tomato in the farmer's arms and left the egg and the apple in slots 0 and 1. Two more presses of R2 changed nothing, with slots 2 and 3 empty. From a state taken before the first R2, a write set item slots to 4: the first R2 again took the tomato, the second put it in slot 2, after the egg and the apple, and the third took the egg.
  - Card C, in the house: script running 0, state flags 0x4000004, and script held 0x2000. From a state there, a write set script running to 1 and state flag bit 23: the farmer walked Right on his own, and reads 30 frames apart found X 7085, 14752, 22419, and 30701, from −90. From the same state, bit 23 written alone read clear at once, and X stayed −90. With script held 0 and script pressed 0x800, Start, and both written, the screen showed the farm status screen's background 60 frames later, where Start pressed on the pad from the same state showed the farm status screen.
  - Card D, as the house showed: X −2509, from −90, facing 1, Left, countdown 0, and state flags 0x4000004. From a state there, a write of countdown 30 and state flag bits 1 and 3 with facing index 0, 1, 2, or 3, and 60 frames later he stood at Z 1730, X −1320, Z −648, and X −3698: 1,189 units Up, Right, Down, and Left from X −2509, Z 541, facing 2, 3, 0, and 1.
  - Card E: the game loaded into a funeral at a graveyard, "We are all here today to pray". The seventh press of X found Joan's record cleared, kind 0, and the fourth day count 1; the other counts stayed 0.
  - Card F, in the house: mode 1 and previous mode 1, mode state −2; the farmer stood.
  - Card G, in the house: the second block held RAM addresses from 0x8012DE20 to 0x80136988, as card copy 010 does, in place of the markers; the first block held the markers 0x50 to 0x7F, and the farmer was drawn as usual. Outside, after the area changed, both blocks read the same.
  - Card H: the funeral ran with state flag bit 20 clear, and the first block held the markers throughout. From a state taken after it, a write set bit 20: the emulator stopped counting frames, and `redux-control` waited out its 30-second limit. With card G loaded anew, a write copied the second block over the first and set bit 20: the game ran on, and drew the farmer as a garbled image in his place.
  - Card I, in the house: nine presses of R1 put tools 0x01, 0x06, 0x0B, 0x10, 0x15, 0x1A, 0x1B, 0x1C, and 0x01 in the hand. R2 alternately put an item in the farmer's arms and put it away, and the items in his arms were 0x41, 0x42, 0x43, 0x44, 0x46, 0x47, 0x48, and 0x49, then 0x41 again. With the sickle and then the hammer in hand, Square at Joan's recorded position, in the barn, area 0x60, and in area 0x5C, another of the farm's buildings, hit nothing, and the fifth day count stayed 0; Joan's place read location 6, and the farmer's 3. To reach the coop's door, a write moved the farmer to X 4573, Z 3100, after a walk stopped blocked.
  - Card J, outside: two presses of Square, facing Down, took stamina from 1 to 0; three more presses, through 8:10, didn't make the farmer collapse.
  - Card K: cow reins 1 as loaded. In the barn, area 0x60, the first two livestock records in RAM held a calf, 0x160, and a lamb, 0x164, at position 0, 0, and the farmer reached no cow. X on a cow wasn't tested.
- **Conclusion:** the game rebuilds the mode state, the mode, the script steps, the velocity, and the second animation block on load, and clears script running and state flag bit 23 (status: verified). It loads the item slots, and puts a carried item away only while slot item_slots − 1 is empty (status: verified). It loads the countdown and the facing index, and walks the farmer on his own for countdown frames in the direction the index picks, 0 Up, 1 Right, 2 Down, and 3 Left, while state flag bits 1 and 3 are set (status: verified). While bit 23 is set and script running is 1, the script's held and pressed buttons drive the farmer; with script running 0, the game clears bit 23 (status: verified). Picking up the dog writes its record's address and flags 0x2100 to the target and target flags, which the game otherwise loads and keeps (status: verified). The game keeps the first animation block, and draws the farmer from it while state flag bit 20 is set (status: verified). Every tool and item slot of the rucksack works at level 2 (status: verified). The fourth day count counts animals that died, as the funeral clears them (status: verified). The cow reins, happiness, the sound sequence, and the first, second, fifth, and sixth day counts stay hypothesized: the ride and the tool hit weren't reached, nothing in the game changes happiness, only a new game reads the sound sequence, and no test reached the other counts' triggers.

## E066: Win the Summer swimming race

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. The decompilation's `event/event_commands.c`, `event/event_script.h`, `farm_main.c`, `src/main/game/farm_state.h`, and `src/overlay/25_GF_MG5/mg5.c` and `mg5.h`, read verbatim at the commit cited in the README. A scratch script that reuses `event-flags`'s functions read the disc's event scripts. Event 414 starts on entering area 0x39, the beach in Summer, on the 1st of Summer from 10:00 to 17:59. Its script runs the swimming race after the farmer talks to villager 17, Mayor Thomas, and queues event 448. Script 448 first tests the race's result. On a win, it runs event command 6, the event bits, to test bit 5, 0x20: with the bit clear, it shows message 0x4D5 and sets the bit; with it set, it shows the same message and adds 100 to variable 5, the lumber. On a loss, it skips both.
- **Change:** a short Python script built card `e066-summer` from card copy 031's Diary 1, set to "2 Thu" of Summer, day 1, at 10:00, with the event bits 0, and recomputed every checksum. The card was loaded from Diary 1, and `route go` walked the farmer through areas 0x1, 0x21, 0x25, 0x29, 0x2D, and 0x35 to the beach, after a write set the clock back to 10:00. Event 414 didn't start on entering the beach, here or in a first try with a card that slept into the same day, because both were on the 2nd of Summer; see the last result. A write to the first request slot at 0x800742B0 queued event 414 as the game's own queue command does, with kind 0, event 414, and place 44. A write moved the farmer beside Mayor Thomas, and X talked to him. In the first try, the farmer lost the race. In this card's run, the race's six racer records were found at 0x800BFE54, 0x78 bytes each, and a save state was taken 200 frames into the race, with the rivals far ahead. For three runs, the state was loaded, a write moved the farmer's racer to track position 3600, near the finish at 3680, and a scratch script swam him over the line with X, as rival 5 finished. X advanced the text, and RAM was read after the event. The game wasn't saved.
- **Bytes changed:** the card's Diary 1 differs from card copy 031's in the date, the clock, and the checksums. In RAM, the runs wrote the request slot, the clock, the farmer's position, the racer's track position, and, for the last run, the event bits.
- **Results:**
  - Talking to Mayor Thomas started the festival's text, which explained the race, then the race.
  - After the lost race, the event bits stayed 0.
  - After a won race with the event bits at 0, Mayor Thomas congratulated the farmer and gave a prize, and the event bits became 0x20. A second run from the same state gave the same bits, and the lumber stayed 0.
  - After a won race with the event bits set to 0x20 beforehand, the bits stayed 0x20, and the lumber rose from 0 to 100.
  - Later the same day, from a save state taken in area 0x35 at 10:00 on the walk, `event-flags --why 414` on the beach failed only the day test: the trigger's window starts on the 1st of Summer, day index 0, and the card was on the 2nd. With the date written back to the 1st in that state, entering the beach queued event 414 by itself, in the first request slot.
- **Conclusion:** event bit 5, 0x20, records the first win of the Summer swimming race. A later win finds it set and pays 100 lumber instead of the first prize (status: verified). Script 448, which E060 found in no trigger table, is queued by event 414's script.

## E065: Take delivery of the ordered power berry

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. The decompilation's `event/event_commands.c` and `event_commands.h`, `menu/shop_dialogues.c`, `farm_init.c`, and `src/main/game/event_flags.h`, read verbatim at the commit cited in the README. In these, buying ending offer 0 to 8 sets event flag 0x67 plus the offer, and offer 8 is the power berry, 0x67. Event command 7 with argument 0 to 7 gives a utensil and clears its flag; with argument 8, it sets event bit 2, 0x04, and clears flag 0x6F. Nothing else in the code sets bit 2. A scratch script that reuses `event-flags`'s functions read the disc's event scripts: scripts 290 to 297 run command 7 with arguments 0 to 7, and no script runs it with 8. Event 298 starts on leaving the house, from 6:00 to 11:59, Tuesday to Friday, while flag 0x6F is set, and its script runs command 6, the event bits, with argument 0.
- **Change:** a short Python script built card `e065-offer9` from card copy 031's Diary 1, "5 Thu" of Spring at 6:00, with flag 0x6F set, and recomputed every checksum. In the card, the event bits and the power berries eaten are 0. The card was loaded from Diary 1, `route go exit_0x0` walked the farmer out of the house, and X advanced the text. RAM was read after the event. The game wasn't saved.
- **Bytes changed:** the card's Diary 1 differs from card copy 031's in flag 0x6F and the checksums.
- **Results:**
  - As the farmer came out, a delivery man said that the power berry the farmer ordered had come, and that he had delivered it.
  - Afterwards the power berries eaten were 1, event 298's done flag 0x225 was set, flag 0x6F stayed set, and the event bits stayed 0.
- **Conclusion:** the ninth offer's delivery doesn't set event bit 2, and no script on the disc runs the command that would; the game never sets bit 2 (status: verified for the delivery; the bit is unused in this release).

## E064: Swing the ax at the old cedar

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with E062's card `e062-f89` loaded from Diary 1: "5 Thu" of Spring, the event bits 0. The decompilation's `estate.c`, `field/field.h`, `people/player.h`, and `event/event_commands.c`, read verbatim at the commit cited in the README. In these, an ax's hit on an estate record of item 0x174 sets the gift-pending status and trigger mode 5, instead of clearing the record. Event 279's trigger, in sections 64 to 67 and 231, wants mode 5 from 11:00 to 4:59. Its script, read with its branch targets, tests script variable 0x107, event flag 0xD7, for 0 and sets it; shows a message with a choice; on the first answer brings Gotz, villager 24, who waits until the farmer leaves the area; and on the second shows one message and sets event bit 9, 0x200.
- **Change:** `route go` walked the farmer to area 0x48, and the user walked him on through area 0x44 to area 0x40, `route zones`' scene 0x40. A search of RAM found one estate record of item 0x174, at 0x8004FD24: location 14, the area's, flags 0x41F, at X −7653, Z 5600. A script wrote the farmer's position, X −7653, height −280, Z 5850, facing Down, and the mystrile ax, 0x0F, as the held tool, with modifier 4, its tier, and pressed Square. The first try, with modifier 0, left the farmer stuck in the ax's swing, player mode 0x1B, with player flag bit 29 set; writing the mode 1 and clearing the bit freed him. Between the two runs, the farmer left for area 0x44 and came back, and event flag 0xD7 was cleared in RAM. The game wasn't saved.
- **Bytes changed:** none on the card; the edits were in RAM.
- **Results:**
  - First run: the screen faded to white, and the cedar asked whether the farmer was cutting it down, said it had stood there for 100 years, and offered "Cut down" and "Don't cut down". With "Cut down", Gotz walked up and told the farmer not to cut the cedar. Flag 0xD7 was set and the event bits stayed 0. A second swing while Gotz stood there brought only his "Go away now!".
  - Second run, after leaving the area: the same lines and choice. With "Don't cut down", the cedar thanked the farmer, and the event bits became 0x200. A line about the solitary cedar tree followed. The record of item 0x174 stayed as it was.
- **Conclusion:** event bit 9, 0x200, records that the farmer spared the old cedar in area 0x40 when it spoke (status: verified for bit 9). Cutting it down instead brings Gotz and leaves the bit clear.

## E063: Make offerings at the goddess's spring

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with E062's card `e062-f89` loaded from Diary 1: "5 Thu" of Spring, the event bits 0. The decompilation's `event/event_script.h`, `event/event_commands.c`, `people/player.c`, `picture_cells.c`, and `main/game/farm_tables.c`, read verbatim at the commit cited in the README. In these, trigger mode 4 fires when a thrown item lands in a gift target zone, zone kind 44, and the item is one that the villager named by the trigger's value likes best, reaction 0; an item that the table gives no throw target, such as the blue feather, isn't thrown. Event 182's trigger, in sections 72 to 75, wants villager 33, from 6:00 to 20:59 on a sunny day. Its script, read with its branch targets by a scratch script that reuses `event-flags`'s functions, compares villager variable 42's second value, the second of the 128 day values at image offset 0x6288, with 0, 5, 20, and 10: at 0 it shows a message and sets the value to 1, and at 5 it shows another message and sets event bit 8, 0x100.
- **Change:** `route go exit_0x48` walked the farmer from the farm to area 0x48, which `route zones` showed holds a gift target zone at X −11000 to −10555, Z 9100 to 9764. The user walked him to the area's west end. The following was written in RAM: the clock, set back to 12:00 when it passed 19:00, and today's weather, which was rain, set to sunny, value 0 at 0x8007AD00 and event flag 0x12 for 0x13; the farmer's position, X −10777, height −1892, Z 9300 or nearby, and his facing; and an item in rucksack item slot 0, which R2 took into his hands and X threw. Villager 33's reaction to each item was computed from the game's item table and reaction codes, at the addresses that the state's table pointers held. The game wasn't saved.
- **Bytes changed:** none on the card; the edits were in RAM.
- **Results:**
  - The blue feather, item 0x21, in the hands, wasn't thrown: X did nothing. The game's tables give villager 33's reaction 0 to the turnip, 0x41, and the turnip was thrown.
  - With today's weather rain, no turnip started anything.
  - With the weather sunny and the day value 0, a turnip thrown from inside the zone brought the Harvest Goddess, who greeted the farmer by name and thanked him for the offering. Afterwards the day value was 2 and the event bits 0.
  - With the day value written as 5, the fifth throw after it, facing left, brought the goddess; afterwards the day value was 6 and the event bits 0x100. With the bit cleared and the value set to 5 again, the tenth throw, facing left, did the same.
  - Most throws, in each direction, started nothing. Each of the three that brought the goddess faced left, right after a throw facing up (2) or facing 3.
- **Conclusion:** event bit 8, 0x100, records an offering at the goddess's spring made when the second day value is 5 (status: verified for bit 8). The second day value counts the offerings that bring the goddess (status: hypothesized; it went 0 to 2 and 5 to 6). The goddess's message at the fifth offering wasn't read, and why most throws start nothing is unknown.

## E062: Walk out of the house at noon with 90 grown flowers

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. The decompilation's `farm_init.c`, `field/field.c`, `picture_cells.c`, and `src/main/game/farm_tables.c`, read verbatim at the commit cited in the README. In these, event condition 37 holds when the field and the greenhouse together hold at least 90 grown flower tiles: tiles whose value is the moondrop's, the pink cat's, either magic red plant's, or the toy flower's seed ID, at that crop's grown stage. The moondrop, 0x31, is a spring crop, grown at stage 3. E059's scan and E060's trigger tables give event 127 to this condition, on entering the farm from the house from 12:00 to 14:59, and its script, script 127, sets event bit 7, 0x80, after a choice.
- **Change:** a short Python script built two cards from card copy 031's Diary 1, "5 Thu" of Spring, with the event bits 0, event 127's done flag 0x17A clear, and the greenhouse not built. It set the clock to 12:10 and recomputed every checksum. Card `e062-f90` holds 90 field tiles of moondrops at stage 3, rows 5 and 6, on tilled ground; card `e062-f89` holds 89. Each card was loaded from Diary 1, and `route go exit_0x0` walked the farmer out of the house. On card `e062-f90`, X advanced the text and chose the first answer. RAM was read after each. The game wasn't saved.
- **Bytes changed:** each card's Diary 1 differs from card copy 031's in the field tiles named, the clock, and the checksums.
- **Results:**
  - `e062-f90`: as the farmer came out, a villager stood on the farm and the screen dimmed. She spoke of the many flowers and asked to take some, and the game offered "Give her all she wants" and "Give her just one". After the first answer, she thanked the farmer and said she would give him something. The event bits became 0x80, flag 0x17A was set, and 40 of the 90 moondrops were left.
  - `e062-f89`: the farmer came out, and nothing happened through 12:27. The event bits stayed 0, flag 0x17A clear, and the 89 moondrops in place.
- **Conclusion:** event bit 7, 0x80, records that the flower event ran and the farmer let the villager take flowers; 90 grown flowers start it, and 89 don't (status: verified for bit 7). The second answer wasn't tested.

## E061: Load saves with each fish mark bit of the estate flags set alone

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. The decompilation's `menu/status_pages.c` and `estate.h`, read verbatim at the commit cited in the README. In these, the first farm status page draws one mark at the bottom for each of estate flag bits 2 to 7 that is set, left to right, each with its own picture; `estate.h` names the bits after six catch items. E030 tested bits 2 and 7 together.
- **Change:** a short Python script built five cards from card copy 031's Diary 1, "5 Thu" of Spring, whose estate flags are 0x08004000, with bits 2 to 7 clear, and recomputed every checksum: `e061-b3`, `e061-b4`, `e061-b5`, and `e061-b6`, each with one of bits 3 to 6 set, and `e061-all`, with bits 2 to 7 set. Each card was loaded from Diary 1, and Start opened the first farm status page in the house. The game wasn't saved.
- **Bytes changed:** each card's Diary 1 differs from card copy 031's in the estate flags and the checksums.
- **Results:**
  - RAM after each load held the edited bits, with bit 16 set as in E044.
  - `e061-b3` to `e061-b6`: the page showed one fish mark at the bottom, below the hearts' row, in the first place, and each card's mark was a different picture.
  - `e061-all`: the page showed six fish marks side by side, each a different picture.
- **Conclusion:** each of estate flag bits 2 to 7 puts its own fish mark on the first farm status page (status: verified). Which catch each mark stands for, as the decompilation names them, is hypothesized.

## E060: Load and sleep with the estate flags' last bits and the notices' high bytes set

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. The decompilation's `estate.h`, `event/milestones.c`, `estate.c`, `picture_cells.c`, `farm_init.c`, `event/event_commands.c`, and `menu/shop_dialogues.c`, read verbatim at the commit cited in the README, and a search of the whole clone. In these:
  - At load, the game rebuilds the status flags: with the coop's level above 0 and estate flag bit 20, the coop built, clear, it sets status bit 16, the coop order; with the barn's and coop's levels above 0 and bit 20 set, it sets status bit 15, the barn order, while bit 8, the barn upgraded, is clear, and status bit 17, the full-barn order, while bit 8 is set and bit 9, the barn full, is clear. It sets status bit 8 when a villager's affection is over 50,000, unless estate flag bit 21 is set; buying the blue feather sets bit 21.
  - Bit 10 enables the beehive on the farm, and bit 22 adds 10 G to honey's price, item 0x97. Bit 13 is the greenhouse, which a build sets. Bit 25 is set by an event command and keeps one event's condition from passing. Nothing names bits 0, 12, and 28 to 31.
  - The notices use bits 0 to 13 only.
  - Of the event bits, the code reads only bit 4, at the medal exchange (E059). E059's scan of the disc's scripts found the scripts that set bits 5, 7, 8, and 9; only script 448 tests one, bit 5. The disc's trigger tables start event 127 on entering the farm from the house from 12:00 to 14:59 once 90 flower tiles grow, and events 182 and 279 from modes 4 and 5; they name no event that runs script 448.
- **Change:** a short Python script built six cards from card copy 031's Diary 1, "5 Thu" of Spring, with the estate flags 0x08004000, bits 14 and 27, and recomputed every checksum:
  - `e060-l1` to `e060-l4`: the barn's and coop's levels 1 and villager record 20's affection 60,000, with the estate flag bits set as the results list. Each was loaded from Diary 1, and RAM was read in the house.
  - `e060-h-hive`: bit 10 set. It was loaded, and `route go honey` walked the farmer to the honey zone by the farm's tree.
  - `e060-n-night`: bits 0, 12, 25, and 28 to 31 set, event flags 0x38 and 0x3A to 0x3D set, and the stamp timer 0. The farmer slept, and the game saved to Diary 2.
  - `e060-t-notices`: the notices' high bytes 0xFFFF, with the low bytes 0. The farmer slept, and the game saved to Diary 2.
  - With E057's card `e057-a-night` loaded, the farmer walked to the honey zone and pressed X, then stood at the shipping bin and shipped honey from the rucksack, once with bit 22 clear and once after setting it in RAM.
- **Bytes changed:** each card's Diary 1 differs from card copy 031's in the fields named and the checksums.
- **Results:**
  - `e060-l1`, bits 8, 9, 20, and 21 clear: status bit 16 set, bits 15 and 17 clear, and status bit 8 set.
  - `e060-l2`, bits 20 and 21 set: status bit 15 set, bits 16 and 17 clear, and status bit 8 clear.
  - `e060-l3`, bits 20 and 8 set: status bit 17 set, bits 15 and 16 clear, and status bit 8 set.
  - `e060-l4`, bits 20, 8, and 9 set: status bits 15 to 17 clear, and status bit 8 set.
  - With bit 10 clear, the tree by the honey zone had nothing on it, and X there gave nothing. With bit 10 set, a beehive hung on the tree.
  - Honey shipped for 50 G with bit 22 clear and for 60 G with it set: today's shipped value went 0, 50, 110.
  - `e060-n-night`: Diary 2 held the estate flags 0xFA007001, with bits 0, 12, 25, and 28 to 31 kept and bit 13 set, the greenhouse's level 1, and event flags 0x39 to 0x3E set and 0x38 clear.
  - `e060-t-notices`: Diary 2 held the notices 0xFFFF0700. The night kept the high bytes and set bits 8 to 10, as in E057.
- **Conclusion:** estate flag bit 20 records the coop built, bit 8 the barn upgraded, and bit 9 the barn full; the load opens the carpenter's orders from them. Bit 21 stops the affection status bit, bit 10 puts the beehive on the farm, bit 22 adds 10 G to honey, and the greenhouse's build sets bit 13. The night keeps bits 0, 12, 25, and 28 to 31 (status: verified). The notices' high bytes are kept through a night (status: verified). Event bits 2, 7, 8, and 9 are written and never read, and bit 5 is read by one script that no trigger table names; those stay hypothesized.

## E059: Buy the power fruit at the horse race's medal exchange

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. The decompilation's `src/overlay/11_GF_FARM/menu/shop_dialogues.c` and `event/event_commands.c`, read verbatim at the commit cited in the README. In these, the medal exchange's first row is the power fruit while event bit 4, 0x10, is clear, and empty while it's set; its second row is 500 lumber while the bit is set, and empty while it's clear. Buying the power fruit sets the bit. Elsewhere, event command 6 sets or tests event bits for the event scripts, and the code sets bit 2, 0x04, when a utensil offer comes due. A scratch script that reuses `event-flags`'s functions read the disc's event scripts: command 6 runs as step type 81, and scripts 127, 182, 279, and 448 set bits 0x80, 0x100, 0x200, and 0x20, and script 448 also tests bit 0x20. Script 298's step names no bit.
- **Change:** a short Python script built card `e058-m-medals` from E035's card `e035-b-medals`, "18 Wed" of Spring, the horse race's day, with 100,000 medals and the event bits 0. It set the clock to 11:20 and recomputed every checksum. The card was loaded from Diary 1. The user walked the farmer to Rose Square and opened the medal exchange: "Exchange medals for a gift" from the seller at the counter, with the farmer at X −1945, Z 2335, facing Up. A script then bought the first row, closed the seller's lines, and opened the exchange again. RAM was read after each step. The game wasn't saved.
- **Bytes changed:** the card's Diary 1 differs from Diary 1 of card `e035-b-medals` in the clock and the checksums.
- **Results:**
  - The first list showed "Power fruit" for 1001 medals in the first row, then the bracelet, the necklace, the earrings, Turbojolt XL, Bodigizer XL, the truffle, and mystrile. No row showed lumber. The event bits in RAM were 0.
  - After "Is this OK?" and "Yes", the seller said "Here you go.". The event bits became 0x10, the medals 98,999, and the power berries eaten 1; the item 0x67 showed in the farmer's hands, and then they were empty.
  - The second list showed "500 lumber" for 97 medals in the first row, and the same seven rows after it, with no power fruit.
- **Conclusion:** event bit 4, 0x10, records that the power fruit was bought from the medal exchange, and replaces it there with 500 lumber (status: verified for bit 4). The disc's scripts use bits 5, 7, 8, and 9, and the code bit 2; those weren't tested.

## E058: Ship fish, grass, and a basket at the shipping bin, and put a fish in the pond

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with card `e057-a-night` of E057 loaded from Diary 1: "5 Thu" of Spring, the rucksack at level 0, empty hands, the shipment total, the four extra shipped counts, the basket, and the pond's fish count 0, 100 turnips shipped, and estate flag bit 11, the basket, clear. The decompilation's `src/overlay/11_GF_FARM/estate.c`, `people/player.c` and `player.h`, `field/pond.c`, and `src/include/items.h`, read verbatim at the commit cited in the README. In these:
  - R2 swaps the item in the hands with the rucksack's item slots, and then the farmer carries the item. X with a carried item throws it; one that lands on the shipping bin is shipped.
  - Shipping an item adds its price to today's shipped value and 1 to its shipped count; a large, medium, or small fish, items 0xA1 to 0xA3, adds to the fish count and to the shipment total, and the total's reaching 200 sets event flag 0x5F. Blue, red, and green grass, items 0x5D to 0x5F, have the next three counts.
  - A fish thrown into the pond takes a free slot of the pond's table, and the game sets the pond's fish count to the fish in the table.
  - With estate flag bit 11 set, Square with the basket, item 0x64, in the hands at the bin adds the basket's counts to the shipped counts and its value to today's shipped value, and clears its count, counts, and value.
- **Change:** the user walked the farmer to the shipping bin, south of the farmhouse, and he stood at X −5038, Z 1818, facing Down. A script then did each step in RAM and with the pad:
  - Wrote an item into rucksack item slot 0, at RAM 0x80071AC0, and pressed R2, then X: a large fish, then a medium fish after writing 199 into the shipment total, then blue grass, red grass, green grass, and a small fish.
  - Wrote 50 into the pond's fish count, took a small fish out with R2, walked to the pond, zone 15, facing Down, and pressed X.
  - Back at the bin, set estate flag bit 11, took the basket out with R2, wrote the basket's count and its turnip count as 2 and its value as 120, and pressed X, then Square.

  RAM was read before and after each press.
- **Bytes changed:** none in the card; every change was in RAM.
- **Results:**

  | Shipped | Shipment total | Fish, blue, red, and green grass counts | Today's shipped value | Event flag 0x5F |
  | --- | --- | --- | --- | --- |
  | Before | 0 | 0, 0, 0, 0 | 0 | 0 |
  | Large fish | 1 | 1, 0, 0, 0 | 200 | 0 |
  | Medium fish, the total written as 199 | 200 | 2, 0, 0, 0 | 320 | 1 |
  | Blue grass | 200 | 2, 1, 0, 0 | 420 | 1 |
  | Red grass | 200 | 2, 1, 1, 0 | 520 | 1 |
  | Green grass | 200 | 2, 1, 1, 1 | 620 | 1 |
  | Small fish | 201 | 3, 1, 1, 1 | 670 | 1 |

  - After each R2, the hands held the item, and the farmer held it up; after each X at the bin, the hands were empty.
  - At the pond, X threw the small fish in, and the pond's fish count went from 50 to 1.
  - With the basket in the hands, X at the bin did nothing. Square shipped it: the turnips shipped went from 100 to 102 and today's value from 670 to 790, and the basket's count, turnip count, and value became 0. The farmer kept the basket.
- **Conclusion:** the shipment total counts the fish shipped, of every size, and not grass, and reaching 200 sets event flag 0x5F (status: verified). The four extra shipped counts are fish, blue grass, red grass, and green grass, in that order (status: verified). The pond's fish count is the number of fish in the pond's table, which the game sets as a fish goes in (status: verified). The basket's count, its counts in the order of the shipped counts, and its value are what shipping the basket adds to the shipment and clears (status: verified).

## E057: Sleep with a build due, a notice due, the greenhouse at 0, and the barn's bins, and load a carpenter order and the estate flags

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with Diary 1 of card copy `031-e040-a-animals-overnight`: "5 Thu" of Spring at 6:00. Its cow, 0x162, and its sheep, 0x165, are in the barn, area 5, with flags 0 and 0x10000. The house, barn, coop, and greenhouse levels are 0, the barn's feed bins and the notices seen are 0, event flags 0x38 to 0x3E are clear, and the estate flags are 0x08004000, bits 14 and 27. The decompilation's `src/overlay/11_GF_FARM/event/milestones.c`, `estate.c` and `estate.h`, `field/field.c`, `field/pond.c`, `animals/livestock.c`, `world/clock_events.c` and `scene.c`, `menu/status_pages.c`, and `src/main/game/event_flags.h`, read verbatim at the commit cited in the README. In these:
  - The morning after a night, while event flag 0x38, a build in progress, is set, the game takes 1 from the stamp timer. When it goes below 0, the game clears flag 0x38 and sets the first of flags 0x3A to 0x3E that is clear: 0x3A sets the coop level to 1.
  - The night grows the greenhouse's tiles only when its level isn't 0.
  - The night feeds each cow or sheep in the barn that isn't fed today from the first full barn feed bin, which it empties; a fed animal gets flag bit 4, fed yesterday. Then the night empties every bin.
  - Each night, a notice not yet seen goes to the mailbox when its condition holds, and sets its bit in the notices seen: bit 0 for message 56, once turnips, potatoes, cucumbers, and cabbages have each shipped 100 times in Spring; bits 6 and 7 for messages 62 and 63, once blue grass or green grass, shipped counts 22 and 24, have each shipped 51 times; and bits 8 to 10 for messages 64 to 66, for a farm with cows or sheep and without the brush, the milker, or the clippers.
  - The night sets estate flag bit 14 and clears bits 15 to 19 and 26. Entering the farm clears bit 14, and the clock reaching 12:00 on the farm sets bit 18.
  - A carpenter order of a tool's ID, from 1 to 0x19, makes the "Level" page show that tool as being rebuilt.
- **Change:** a short Python script built six cards from that diary and recomputed every checksum:
  - `e057-a-night`: event flag 0x38 set, the stamp timer at image offset 0x2370 set to 0, the notices seen to 0, the shipped counts of turnips, potatoes, cucumbers, and cabbages to 100, the greenhouse level 0, greenhouse tile 0 turnip seeds, 0x22, on watered ground 0x16B at stage 0 with 1 day, as in E029, and barn feed bin 0 set to 1.
  - `e057-b-night`: card A with the stamp timer at 1, the notices seen at 0x1, the greenhouse level at 1, and every bin 0.
  - `e057-c-flags`: estate flags 0x0C0E8000, bits 15, 17, 18, 19, 26, and 27 set and bit 14 clear.
  - `e057-d-day`: the carpenter order at image offset 0x305E set to 0x07, the copper hoe, this month's expenses to 0x00FFFFF0, and the clock to 11:50.
  - `e057-e-grass`: the four shipped counts at image offset 0x284E set to 0, 51, 0, and 51, and this month's expenses to 0x01000000.
  - `e057-s-horse`: a large fish, 0xA1, as the carried item.

  Cards A, B, C, and E were loaded from Diary 1; the farmer slept with "Make diary entry and then sleep", and the game saved to Diary 2. The cards were kept as card copies `060-e057-a-night-saved`, `061-e057-b-night-saved`, `062-e057-c-flags-saved`, and `063-e057-e-grass-saved`. On card E, before the night, the earnings page was read. Card D was loaded, its status pages were turned to the "Level" page, and the farmer walked out onto the farm past 12:00 while a script read RAM; there he went to the fish food bin and the pond. Card S was loaded, and the farmer walked out onto the farm.
- **Bytes changed:** each card's Diary 1 differs from Diary 1 of card copy 031 in the fields above and the checksums.
- **Results:**

  | Field | Card A, Diary 2 | Card B, Diary 2 |
  | --- | --- | --- |
  | Event flags 0x38 and 0x3A | 0x38 clear, 0x3A set | 0x38 set, 0x3A clear |
  | Coop level | 1 | 0 |
  | Stamp timer | 0 | 0, from 1 |
  | Greenhouse tile 0 | Unchanged: 0x22, 0x16B, stage 0, 1 day | 0x22, 0x168, stage 1, 0 days, as at level 1 in E029 |
  | Barn feed bins | All 0 | All 0 |
  | Cow's flags | 0x10, bit 4 set | 0 |
  | Sheep's flags | 0x10000, unchanged | 0x10000, unchanged |
  | Notices seen | 0x701 | 0x701, from 0x1 |
  | Mailbox | Messages 56, 64, 65, and 66, each kind 2, day 5 | Messages 64, 65, and 66 |

  - Card C: RAM after the load held estate flags 0x0C0F8000, with bit 16 set too. Diary 2 held 0x08004000: bits 15, 17, 18, 19, and 26 clear, bit 14 set, and bit 27 kept.
  - Card D: the "Level" page showed "Rebuilding" in the hoe's row, where the other four tools showed 0%. The estate flags in RAM were 0x08014000 after the load, and 0x08050000 on the farm at 12:03: bit 14 clear and bit 18 set. On card S, they went from 0x08014000 to 0x08010000 as he walked out at 6:00. With the expenses at 0x00FFFFF0, the earnings page showed "- 9999999G".
  - Card E: with the expenses at 0x01000000, the earnings page showed "- 9999999G" too. Diary 2's mailbox held messages 62, 63, 64, 65, and 66; cards A and B, with blue and green grass at 0, held neither 62 nor 63. The shipped counts and the expenses were kept.
  - The farmer couldn't ship. On card S, the horse's record holds kind 0x15F, but its position stayed 0 in RAM on the farm, so no item could be thrown to it. On card D, at the fish food bin, zone 13, and the pond, zone 15, X did nothing with a small fish, 0xA3, written into the carried item; RAM's pond fish count, written as 50, stayed 50.
- **Conclusion:** the stamp timer counts down the nights of a build while event flag 0x38 is set, and the build finishes when it goes below 0 (status: verified). The greenhouse's crops grow only when its level isn't 0 (status: verified). The night feeds an animal in the barn from the first full bin and empties it, and the cow fed that way gets flag bit 4 (status: verified). The notices seen keep each notice to one posting: bit 0 held back message 56, and bits 0 and 8 to 10 were set as their messages were posted (status: verified for those bits). Shipped counts 22 and 24 are blue and green grass, which the night reads (status: verified); counts 21 and 23, fish and red grass, weren't tested. The carpenter order names the tool being rebuilt (status: verified). The earnings page reads all 4 bytes of the expenses (status: verified). Estate flag bits 14, 15, and 17 to 19 and 26 change as the decompilation describes (status: verified for those bits). The shipment total, the pond's fish count, the event bits, and the basket weren't tested, because the farmer didn't ship or throw an item.

## E056: Cook from records that name each utensil bit, cook a dish anew against its record, and give wrapped gifts

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. The kitchen cards start, as E042's did, from card copy `010-bought-chicken-saved`: "5 Thu" of Spring at 6:00, with the house level and the utensils at 0 and every cooking record zero. The gift test uses card `e054-i-gifts` of E054, where Nappy, without flag bit 4, and Timid, with it, have affection 100, and neither is on its date. The decompilation's `src/overlay/11_GF_FARM/menu/house.c` and `house.h`, `src/main/game/farm_tables.h` and `cooking_recipes.c`, and `people/harvest_sprites.c`, read verbatim at the commit cited in the README. In these:
  - A record can be cooked when each of its 12 option bits that is set names an owned utensil; bits 7 to 11 are sugar, salt, vinegar, soy sauce, and miso, and each of them asks for the seasoning set, utensil bit 7.
  - Cooking anew finds the first recipe the chosen utensils and ingredients make, with its value, and the record that holds the same dish. A value equal to the record's ends the menu; a lower one asks to rewrite the record as worse, and a higher one as better. A rewrite stores the new value, options, and ingredients. The salad recipe made with the knife and a cucumber has value 20.
  - When a harvest sprite is given a gift, item 0xA4, it reacts to the gift's modifier as the item, and its affection rises by 2 first.
- **Change:** a short Python script built five cards and recomputed every checksum. Each has house level 1 and the refrigerator's slot 0 holding 20 of an ingredient.
  - `e056-n1-tools`: utensils 0x49, the knife, the mixer, and the oven; records 0 to 5 are salads, item 0xB3, with values 10 to 15, a turnip, 0x41, as the only ingredient, and options 0x08, 0x10, 0x20, 0x40, 0x80, and 0x100, bits 3 to 8. 20 turnips in the refrigerator.
  - `e056-n2-seasonings`: utensils 0x81, the knife and the seasoning set; records 0 to 5 are the same salads with options 0x80, 0x100, 0x200, 0x400, 0x800, and 0x08, bits 7 to 11 and 3.
  - `e056-p5`, `e056-p20`, and `e056-p999`: utensils 0x01, the knife; record 0 a salad with value 5, 20, or 999, options 0x01, and a cucumber, 0x43. 20 cucumbers in the refrigerator.

  Each card was loaded from Diary 1, and a script wrote the farmer's position to X −2550, Z 996, facing Up, at the stove. On cards N1 and N2, X opened each record from "Follow a recipe". On the P cards, the farmer chose record 0, then "Try a slight variation", kept the knife and the cucumber, and cooked them with "Try cooking with this"; RAM was read after the result. On card `e054-i-gifts`, the farmer walked out onto the farm, and the gift script from E054 wrote into his carried item a gift, 0xA4, with modifier 0x41, a turnip, and gave it to Nappy; then one with modifier 0x40, weeds, to Timid.
- **Bytes changed:** each card's Diary 1 differs from its starting point in the fields above and the checksums.
- **Results:**
  - Card N1: the record with bit 3 showed the mixer in the first row's fourth cell and offered "Make it". The records with bits 4 and 5 showed the whisk and the rolling pin in the second row's first and second cells, and "Not enough ingredients…". The record with bit 6 showed the oven in the third cell of the second row and offered "Make it". The records with bits 7 and 8 showed the seasoning set in the second row's fourth cell, and "Not enough ingredients…".
  - Card N2: the records with bits 7, 8, 9, 10, and 11 each showed the seasoning set in that cell and offered "Make it". The record with bit 3 showed the mixer and "Not enough ingredients…".
  - Card P5: the salad put a salad, modifier 20, in the farmer's hands, and the game said "Looks better than the one before, but…", then offered "Rewrite the recipe" and "Leave the recipe unchanged.". With "Rewrite the recipe", record 0 became (0xB3, 20, 0x01, 0x43): the value rose from 5 to 20.
  - Card P999: the same salad, modifier 20, got "Looks worse than the one before, but…" and the same choice. With "Leave the recipe unchanged.", record 0 kept its value of 999.
  - Card P20: the same salad, modifier 20, got "It's done!" and no choice, and record 0 stayed at 20.
  - Nappy, given the gift that held a turnip: affection 100 to 105, with a line, and its flags from 0x42 to 0x852. In E054, a plain turnip took it from 100 to 103. The gift left the farmer's hands when the line closed.
  - Timid, given the gift that held weeds: the first try, with the sprite beside the farmer, did nothing. On the second, affection went from 100 to 93, and its flags from 0x54 to 0x854. In E054, plain weeds took it from 100 to 91.
- **Conclusion:** each of the cooking records' option bits 3 to 6 names the utensil of the same bit, and bits 7 to 11 each ask for the seasoning set, which the record's page draws in the eighth cell (status: verified). Each utensil bit acted as the estate's utensils name it: the mixer and the oven owned, the whisk, the rolling pin, and the seasoning set not, and then the seasoning set owned and the mixer not (status: verified). Cooking anew compares the new dish's value with its record's: higher asks to rewrite as better, lower as worse, and equal says "It's done!" and keeps the record (status: verified). A gift's modifier is the item inside: a sprite reacts to it as to that item, plus 2 affection (status: verified).

## E055: Give Barley a gift on and off his birthday, and load villager flag bits not yet tested

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. Cards J and K start from card `e052-d-gate` of E052: "6 Fri" of Spring, with the date's day stored as 5, at 9:50, sunny. In it, Barley, villager 15, has birthday (0, 16) and friendship 49. Card L starts from Diary 2 of card copy `031-e040-a-animals-overnight`, the same morning at 6:00, where every villager's flags and place flags are 0. The decompilation's `src/overlay/11_GF_FARM/event/event_commands.c`, `event_script.c`, `event_script.h`, `people/villager.h`, and `people/villager.c`, read verbatim at the commit cited in the README, and the event scripts in the disc's archive, read with a script built on `event-flags`. In these:
  - Step type 94 of an event script returns 1 when today is the birthday of the villager its command names, read from the villager's live record.
  - Event scripts 351 to 386 hold such steps. Script 350 + n checks villager n's birthday, for villagers 1 to 26, 28, 29, 31, 32, 34, and 36; scripts 380 and 383 check Karen's instead, and 385 Ann's. Scripts 387 to 400 check Ann's, Elli's, Mary's, Popuri's, and Won's, villager 35. Nothing checks records 0, 27, 30, and 33.
  - In Barley's script, 365, the step after a gift checks his birthday and then sets a value with the operand 5, before his friendship is changed.
  - The villager flags name bit 0 an event pending, bit 1 an event started, bit 3 a wedding role, bit 8 on the map, bit 11 present, bit 12 in an event, and bit 15 just reset; bit 13 has no name. No code reads place flag bits 0 to 11.
- **Change:** a short Python script built three cards and recomputed every checksum:
  - `e054-k-barley`: a turnip, item 0x41, as the carried item.
  - `e054-j-barley-bday`: card K with Barley's birthday set to (0, 5), today.
  - `e054-l-flags`: Barley's flags set to 0xA000, bits 13 and 15, and his place flags to 0x0FF0, bits 4 to 11; Basil's, villager 12, flags to 0x3; Duke's, villager 21, to 0x8; and Kai's, villager 25, place flags to 0x0FF0.

  Cards J and K were loaded from Diary 1. The farmer walked to the ranch, area 0x1C, and into Barley's house, place 9. A script wrote the farmer's position 250 units from Barley, facing him, and pressed X; RAM was read after each press of the lines that followed. Card L was loaded, RAM was read when the house showed, and the farmer made a diary entry in Diary 2, which ran the night before the save, kept as card copy `059-e055-l-flags-saved`.
- **Bytes changed:** each card's Diary 1 differs from its starting point in the fields above and the checksums.
- **Results:**
  - Card K: in RAM, Barley's flags were 0 while the farmer was on the farm and 0x4180 in his house, bits 7, 8, and 14. When the farmer pressed X, they became 0x5B80, adding bits 9, 11, and 12. Barley took the turnip, his friendship went from 49 to 52, and his flags read 0x4784, then 0x4780, with bit 10 set.
  - Card J: RAM held Barley's birthday as (0, 5). Given the turnip, he said "A birthday present? So that's why May gathered flowers…", and his friendship went from 49 to 64.
  - Card L, in the house: Basil's flags were 0 and Barley's 0, so bits 0, 1, 13, and 15 were gone. Duke's flags held 0x8, and Barley's and Kai's place flags 0x0FF0. Diary 2 held the same values.
- **Conclusion:** the game reads a villager's saved birthday: on Barley's, a gift moved his friendship five times as far, 15 instead of 3, and he spoke of his birthday (status: verified). On the disc, every villager's talk script but those of records 0, 27, 30, and 33 checks the birthday the same way. Villager flag bit 8 is set while the villager is in the farmer's area, bits 11 and 12 while the farmer talks with him, and bit 10 when he takes a gift. The load clears bits 0, 1, 13, and 15 and keeps bit 3, which the night keeps too (status: verified). Place flag bits 4 to 11 are kept through a load and a night, and no code reads them (status: verified).

## E054: Give harvest sprites gifts on and off their date, and follow a sprite on the animal job

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with Diary 2 of card copy `032-e041-a-sprites-overnight`: "6 Fri" of Spring at 6:00, with the date's day stored as 5. Chef, Nappy, and Timid are on the harvest, water, and animal jobs, with flags 0x1, 0x2, and 0x4, and dates at byte 0xC4 of (2, 13), (3, 21), and (1, 15). The house level is 0. The decompilation's `src/overlay/11_GF_FARM/people/harvest_sprites.c` and `harvest_sprites.h`, read verbatim at the commit cited in the README. In these:
  - A gift moves a sprite's affection by a table amount for the item: 9, 3, 1, -3, or -9, or with flag bit 4 set, 3, 1, 0, -3, or -9. It moves it five times as far when the date at byte 0xC4 is today's season and day.
  - A gift that gets a line sets flag bits 4 and 11. Bit 11 waits for the text window to close, and each talk toggles bit 3.
  - Chef, number 0, gets a one-time reward line and flag bit 10 from a liked gift once its affection is over 100 and the house level isn't 0.
  - On the animal job, the target animal is the livestock record that the sprite works on, and bits 8 and 9 mark steps of its trip to the barn. Bit 6 is set when the sprite starts a job or a task.
- **Change:** a short Python script built card `e054-i-gifts` and recomputed every checksum: Chef's, Nappy's, and Timid's affection set to 100, Chef's date set to (0, 5), today, Timid's flag bit 4 set, and a turnip, item 0x41, as the carried item.

  The card was loaded from Diary 1, and the farmer walked out onto the farm. For each gift, a script waited until the sprite stood, wrote the farmer's position 200 to 300 units from it, facing it, wrote a turnip into his carried item, and pressed X; RAM was read before and after, and the line was pressed through. For the later gifts, the script also set Chef's affection in RAM, its date to (3, 21), and the house level to 1. Then card `e053-h36` from E053 was loaded, and a script logged every change of Timid's task, area, flags, target animal, and item for 120 seconds from before the farmer walked out.
- **Bytes changed:** the card's Diary 1 differs from Diary 2 of card copy 032 in the fields above and the checksums.
- **Results:**
  - Nappy, with no bit 4 and not on its date: affection 100 to 103, and a line. Its flags went from 0x42 to 0x852, and to 0x5A once the line closed; its actor flags gained bit 1, talked to today.
  - Chef, on its date: affection 100 to 115, and a line. Its flags went from 0x41 to 0x851, then 0x59.
  - Timid, with bit 4: the first try, the farmer picked up weeds, item 0x40, and gave them, and affection went from 100 to 91. With a turnip, it went from 91 to 92, and the flags from 0x5C to 0x85C, then 0x54.
  - Nappy's second turnip, with bit 4 now set: affection 103 to 104, and its flags from 0x5A to 0x85A, then 0x52.
  - Chef, on its date, given a branch, item 0x3E, which the farmer had picked up: affection 115 to 70.
  - Chef with the house level at 1 in RAM: given a turnip at affection 110, it went to 115 on its date and to 111 off it, with the line "Wow, thank you!". Its flags became 0x859 both times, and bit 10 stayed clear.
  - Timid at work: flag bit 9 was set from when it left the farm for the barn, area 5, until it reached it. There its target animal was 0, the cow's record, while it milked, and its item became 0x8C; afterward the target was -1. Back on the farm, its flags held bits 9 and 8 for a moment, and bit 6 was set as it started its next task.
- **Conclusion:** the date at byte 0xC4 makes a gift on that season and day move the sprite's affection five times as far, liked or not (status: verified). Flag bit 3 toggles with each talk, a gift with a line sets bit 4, and bit 4 makes later gifts move affection by the smaller table; bit 11 is set while the line shows (status: verified). The target animal holds the livestock record that a sprite on the animal job works on (status: verified). Bits 6, 8, and 9 behaved as the decompilation describes for a job and a trip to the barn (status: verified for that behavior). Bit 10, the one-time reward, wasn't set by a liked gift to Chef above 100 with the house level at 1, so it stays hypothesized, and bit 7 wasn't tested.

## E053: Load saves with a birth, an egg, and harvest sprites at work, and run a stray dog's countdown out

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. Cards F and G start from Diary 2 of card copy `031-e040-a-animals-overnight`, "6 Fri" of Spring at 6:00, which holds Joan and Kk, chickens 0 and 1, in the coop; Bess, a calf, livestock 0, and Dot, a lamb, livestock 1, in the barn; every mode slot -1; and chicken record 2 and livestock record 2 empty. Card H starts from Diary 2 of card copy `032-e041-a-sprites-overnight`, the same morning in the rain, with Chef, Nappy, and Timid on the harvest, water, and animal jobs, each skill 255, and no cow or sheep. The decompilation's `src/overlay/11_GF_FARM/animals/animals.c`, `livestock.c`, `chicken.c`, `animal_actions.c`, `animal_actions.h`, `src/include/actor.h`, `src/overlay/11_GF_FARM/event/event_commands.c`, `people/harvest_sprites.c`, and `src/main/text/text.c`, read verbatim at the commit cited in the README. In these:
  - A cow or sheep that becomes pregnant claims a free livestock record, actor flag bit 25, and fills mode slot 0, or slot 1 once the barn is upgraded, with that record's index as the value and its own index as the animal. An egg put in the incubator claims a free chicken record and fills slot 2, or slot 3 once the coop is upgraded, with that record's index and the egg's kind: 0 for an ordinary egg, 1 for a golden egg, and 2 for the egg it calls Popuri's.
  - The night adds 1 to the age of a claimed chicken record, and the age sets its kind: from 3, a chick. It adds 1 to a pregnancy, and at 21 sets it to 0 and sets the mother's flag bit 9, a newborn waiting for a name.
  - The naming event builds the newborn in the slot's value record beside the mother, as a calf, or as a lamb when the mother's flags hold bit 16, and the chick at the incubator, with flag bit 30 when the egg's kind is 2. The text names the mother by the slot's animal. Once the names are entered, it clears bit 9, the claim, and the slots.
  - The walker that moves animals and sprites picks a new step each time its counter, the place's first value, reaches 720 or 1080 frames divided by its speed, which alternate every 150 frames. A harvest sprite at work on the harvest, water, or animal job walks at twice the move speed that its skill picks, one entry for each 52 points, and at 24 otherwise.
  - Milking, a sprite on the animal job writes its number into the cow's tending sprite and runs the cow's action, which gives the milk to that sprite and sets the field back to -1.
  - A stray dog leaves before 7:00, or when its countdown is 0, which the dog's and the farmer's actions lower.
- **Change:** a short Python script edited the cards and recomputed every checksum:
  - `e053-f-births`: Bess's pregnancy 20. Livestock record 2 empty with flag bit 25. Chicken record 2 empty with flag bit 25 and age 2. Mode slots 0 and 2 set to (2, 0), and slots 1 and 3 kept at -1.
  - `e053-g-lamb`: as card F, but with Dot's pregnancy 20 instead of Bess's, slot 0 set to (2, 1), and slot 2 to (2, 2).
  - `e053-h36`: from card copy 032, the weather sunny, with flag 0x12 set and 0x13 clear. 194 untilled field tiles in rows 4 to 12 set to sown turnips, value 0x22, ground 0x16A, stage 0, and nine more in row 6. Livestock record 0 set to Bess's record from card copy 031, as an adult cow: kind 0x162, flags 0x208010, adult and fed yesterday, affection 150, growth days 31, and tending sprite -1.
  - `e053-h100`: card H36 with move speed 4, which a skill of 208 or more picks, set to 100.

  Cards F and G were loaded from Diary 1, and the farmer made a diary entry in Diary 2, which ran the night before the save. RAM was read once the next morning showed, and on card F through the events that followed. On cards H36 and H100, a script read RAM as often as it could for 150 seconds from before the farmer walked out onto the farm. Then card `e052-c-strays` from E052 was loaded, the farmer walked out, and a script wrote 0 into the countdown of the stray dog in farm action 0 as soon as it was seeking.
- **Bytes changed:** each card's Diary 1 differs from Diary 2 of its card copy in the fields above and the checksums.
- **Results:**
  - Card F, Diary 2, kept as card copy `057-e053-f-births-saved`: the slots held (2, 0) and (2, 0) as saved. Chicken record 2 had kind 0x10A, age 3, flags 0x2000800, and place 4. Bess's pregnancy was 0 and her flags 0x200200.
  - Card F, the morning: the screen read "The birth should be today". In RAM, livestock record 2 held a calf, kind 0x160, 200 units from Bess, with the name's first word 0xFFFF, and chicken record 2 a chick at X −1600, Z −1100. The barn showed "Bess had her baby. It needs a name" and a name entry, and then the coop showed "The egg hatched." with a name entry. With "A" entered for both, both records held 0x0000 0xFFFF as their name, the mode slots were all -1, and Bess's flags 0x4000.
  - Card G, Diary 2, kept as card copy `058-e053-g-lamb-saved`: Dot's pregnancy was 0 and her flags 0x10200, and chicken record 2 a chick. The morning: livestock record 2 held a lamb, kind 0x164, with flags 0x10000, and the chick had flags 0x40200000. The barn showed "Dot had her b…".
  - Cards H36 and H100: Nappy reached the field in task 9, the water job, and Timid the barn, area 5, in task 10. With move speed 4 at 36, Nappy's place's first value peaked at 16 in task 9, and 29 of the 203 dry sown tiles were watered in the 150 seconds; with 100, it peaked at 6, and 46 were watered. With both cards, the first value peaked at 44 to 46 while the sprites walked in tasks 7 and 11.
  - On both H cards, Timid's item became 0x8C, milk, in the barn, and in the same read the cow's flags gained bit 3, milked today. The cow's tending sprite read -1 in every read.
  - The stray dog: in task 20 with countdown 255, it was given countdown 0 at 18:26; by 18:39 it was in task 19, and at 19:18 farm action 0 was empty. In E052, a stray dog that kept countdown 255 was still in the slot at night.
- **Conclusion:** mode slots 0 and 1 hold a coming newborn's record and its mother's record, and slots 2 and 3 a hatching chick's record and the egg's kind; the morning's naming event reads them and sets them to -1 (status: verified). The move speeds set how often a sprite at work takes a step, through the walker's step counter (status: verified). A cow's tending sprite holds the sprite's number only while the cow's action runs, which gives the milk to that sprite (status: verified). A stray dog with countdown 0 leaves (status: verified).

## E052: Load saves with grazing, a stray dog, the spawn gate, and the region's tail edited

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed. Most cards start from Diary 2 of card copy `031-e040-a-animals-overnight`, "6 Fri" of Spring, year 0, at 6:00, in the rain: Joan, chicken 0, and Kk, chicken 1, in the coop, place 4, with flags 0x4000 and affection 0; a calf, livestock 0, and a lamb, livestock 1, in the barn, place 5; the adult dog, and a horse of kind 0x15F with place 0. Every farm action is zero, the mode slots hold -1, the spawn gate 0, the move speeds 12, 18, 24, 30, and 36, and the pending track 0. Card E starts from Diary 2 of card copy `032-e041-a-sprites-overnight`, the same morning, with Chef, Nappy, and Timid at work on the farm with skills of 255. The decompilation's `src/overlay/11_GF_FARM/animals/animals.h`, `animals.c`, `animal_actions.c`, `animal_actions.h`, `chicken.c`, `livestock.c`, `livestock.h`, `dog.c`, `dog.h`, `src/include/actor.h`, `src/overlay/11_GF_FARM/people/harvest_sprites.c`, `farm_main.c`, `world/clock_events.c`, and `world/scene.h`, read verbatim at the commit cited in the README. In these:
  - Each hour, a chicken on the farm, place 1, outside Winter and in weather other than rain adds 1 to its grazing time, and 5 or more marks it fed today. Each hour, a cow or sheep on the farm on a sunny day adds 1 to its graze count, and the night adds 1 affection to one whose count is 5 or more.
  - A walking animal counts the place's first value up each frame, and sets it back to 0 when it reaches its limit.
  - When the farm starts, the game clears every farm action that the farmer doesn't hold, flag bit 17, except, while the dog walk is on, estate flag bit 24, a stray dog. Then it places the area's visitors in free slots, with countdown 0xFF.
  - From 18:00 to 22:59, with estate flag bit 23 and without the dog walk, a stray dog comes to the farm. It picks a cow or a chicken on the farm, keeps its record's index in the target index, and walks to it.
  - Entering place 9, the game places item 0x17B, and two items 0x17A while the spawn gate is 9. An event sets the gate.
  - The animals' code plays the pending track once the CD and the menu are idle, and sets it to 0.
  - A harvest sprite at work at a crop walks at twice the move speed that its skill picks. While a sprite tends a cow or sheep, the animal's record holds the sprite's number, and the game sets it back to -1 afterward.
  - Loading the dog's sprite writes its two sprite places; no code writes the horse's.
- **Change:** a short Python script edited the cards and recomputed every checksum:
  - `e052-a-animals`: the clock at 9:50, with 3 hours and 50 minutes since 6:00 and 590 minutes since midnight. The weather sunny, value 0, with flag 0x12 set and 0x13 clear. Joan on the farm, place 1, at X −3800, Z 4000, with grazing time 4. Kk's grazing time 4, and her place's first value 1000. The calf's graze count 5 and the lamb's 0, both with affection 100. The padding at image offset 0x16F6 set to 0xA5 0x5A. Farm action 0 set to a stray dog, kind 0x15B, on the farm at X −3200, Z 4400, in task 18, with countdown 0xFF, and the other five slots to zero with the name's first word 0xFFFF. The spawn gate 9, the move speeds 40, 46, 52, 58, and 64, and the pending track 13.
  - `e052-b1-stray`: the clock, the weather, Joan, and the stray dog as in card A, with estate flag bit 24 set.
  - `e052-b3-walk`: estate flag bit 24 set.
  - `e052-b2-pets`: the dog's and the horse's bytes 0xAE to 0xDF set to 0xA0 to 0xD1, and their sprite places, bytes 0xE0 to 0xEF, to 0xC0 to 0xCF.
  - `e052-c-strays`: the clock at 18:05, the weather sunny, Joan on the farm as in card A, and estate flag bit 23 set and bit 24 clear.
  - `e052-d-gate`: the clock at 9:50, the weather sunny, and the spawn gate 9.
  - `e052-e-speeds`: from card copy 032, move speed 4, which a skill of 208 or more picks, set to 100.

  Each card was loaded from Diary 1, and RAM was read when the house showed. With cards A, C, and D, the farmer walked out onto the farm, where a villager brought a gift, and RAM was read again; with card A, after 10:00 too. With cards A, C, and B2, he made a diary entry in Diary 2, which ran the night before the save. The save of card C was loaded again as card `e052-c2-reload`. With card D, he walked to the ranch, area 0x1C, and into place 9, area 0x88. There, a script set the gate in RAM to 0, and he went out and back in. With card E, he walked out, and a script read the sprites' positions 12 times; then it wrote 36 into move speed 4 in RAM and read them 10 more times, and 100 again.
- **Bytes changed:** each card's Diary 1 differs from Diary 2 of its card copy in the fields above and the checksums.
- **Results:**
  - Card A, in the house: the fields held the edited values, but the pending track was 0, and all six farm actions were zero, the stray dog and the name words included. Out on the farm, Kk's place's first value was 62, and it went on to 145, 17, 40, and 116; Joan's stayed 0x7FFF. At 10:18, Joan's grazing time was 5 and her flags 0x4001, fed today; Kk's grazing time stayed 4.
  - Card A, Diary 2: Joan's affection was 10 and her flags 0x4010, fed yesterday; Kk's affection stayed 0. The calf's affection was 91 and the lamb's 90, and both graze counts 0. The padding held 0xA5 0x5A, the spawn gate 9, and the move speeds 40, 46, 52, 58, and 64; the pending track 0.
  - Cards B1 and B: the house never showed, and "Now Loading" stayed on screen; RAM held the stray dog in slot 0. Card B3 loaded normally.
  - Card B2: in the house, both pets' bytes 0xAE to 0xDF held their junk. The dog's sprite places held 0, 493, 960, and 384, then 16, 493, 992, and 384, and the horse's their junk. Diary 2 held the same.
  - Card C: at 18:36, farm action 0 held a stray dog, kind 0x15B, in task 20, with target index 0, its affection field 1, which marks a chicken, and countdown 0xFF. Its destination was Joan's position, X −3800, Z 4000, and it walked toward her; it was drawn as a brown dog. Diary 2 held the stray dog in slot 0, with flags 0x4800, and Joan's flags 0x110: fed yesterday, and bit 8, which the decompilation calls died. The estate flags had lost bit 23. Card C2: the farm actions were zero when the house showed, and the day began with a funeral at the graveyard.
  - Card D: at the ranch, the farm actions held two cows, kind 0x162, and two sheep, kind 0x165, in area 8. In place 9, they held item 0x17B and two items 0x17A. With the gate at 0, place 9 held item 0x17B alone.
  - Card E: between samples, each sprite walking to work moved about 670 units, with move speed 4 at 100, at 36, and at 100 again.
- **Conclusion:** a chicken's grazing time counts its hours of grazing, and 5 makes it fed (status: verified). A cow's or sheep's graze count gives 1 affection overnight from 5, and the night sets both counts to 0 (status: verified). The place's first value of a walking animal counts frames until it chooses its next step (status: verified). The game clears a saved farm action unless the farmer holds it, and fills the slots with the area's visitors; a stray dog's target index names the chicken or cow it goes for (status: verified). A saved stray dog with the dog walk on stops the load (status: verified). The spawn gate set to 9 adds the two items 0x17A to place 9 (status: verified). The game plays and clears the pending track at once (status: verified). The padding at 0x16F6, the pets' bytes 0xAE to 0xDF, and the horse's sprite places are kept as they are, and the game writes the dog's sprite places when it loads its sprite (status: verified). The game keeps the move speeds, but walking to work doesn't use them; the work at a crop, which reads them, and a sprite tending a cow weren't reached (status: hypothesized).

## E051: Load saves with eggs, the basket, and the ball placed in the coop

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring, year 0, at 6:00, with one chicken, record 0, in the coop, place 4, at affection 0 and actor flags 0x4800. In it, as in every card copy saved so far, the 10 records at image offset 0x213C hold place 0, item 0, flags 0x049E, byte 6 zero, and position 0, and the 2 records at 0x222C hold the same with items 0x64 and 0x65, the basket and the dog's ball. The decompilation's `src/main/game/farm_tables.c`, `farm_tables.h`, `src/overlay/11_GF_FARM/estate.c`, `estate.h`, `farm_probe.c`, `farm_init.c`, `animals/chicken.c`, `people/player.c`, and `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README. In these:
  - The save copies the 10 records of run 16 and the 2 of run 18 whole, and the load copies them back.
  - Each night, a chicken fed the day before lays an egg: the game writes its egg in run 16's record of the same index, with the chicken's place and position, and sets bit 0. The egg is item 0x122 below 100 affection, 0x123 below 200, 0x124 from 200, and 0xE8 for a prize winner.
  - The game draws a record's item where the record's place is the area's, while bit 0 and the season's bit are set: bits 1 to 4 for Spring to Winter. Picking the item up needs bit 7 as well, and clears bit 0.
  - Record 0 of run 18 is the basket that the farmer sets down, and record 1 the ball that he throws for the dog. Bit 8 makes the basket bounce.
  - No code reads or writes byte 6 of a record.
- **Change:** a short Python script edited seven cards and recomputed every checksum:
  - `e051-a-records`: byte 6 of the 12 records set to 0xA500 to 0xA50B. Record 0 of run 16 set to place 4, item 0x122, flags 0x049F, at X −760, Z −900; the basket to place 4, flags 0x049F, at X −560; and the ball to place 4, flags 0x049F, at X −960, at the same Z.
  - `e051-b-bits`: run 16's record 1 set to place 4, item 0x122, flags 0x049D, without the Spring bit, at X −760, and record 2 to flags 0x041F, without bit 7, at X −560, both at Z −900. The basket and the ball at place 4 with flags 0x049E, bit 0 clear. Chicken 0's actor flags set to 0x4810, fed yesterday.
  - `e051-c-winter`, `e051-d-summer`, and `e051-e-fall`: the season set to 3, 1, or 2, with the season flags to match. Run 16's record 1 at X −760 with flags 0x0491, 0x0485, or 0x0489, which show the egg in that season only, and record 2 at X −560 with 0x0483, Spring only. In the Winter card, record 3 at X −360 with flags 0x0091, without bit 10. Chicken 0 fed yesterday, at affection 150, at 250, or, in the Fall card, at 0 and with bit 6, a prize winner.
  - `e051-f-prize`: chicken 0 at affection 250, fed yesterday and a prize winner, actor flags 0x4850.
  - `e051-g-bounce`: the basket at place 4 with flags 0x059F, bit 8 set.

  Each card was loaded from Diary 1. With cards A to E and G, the farmer walked out to the farm. The coop's door is behind the barn on the straight path, so a script wrote his position in RAM into the door's zone, and X took him in. There, with cards A to C, he faced an egg and pressed X. Back in the house, with cards A to F, he made a diary entry in Diary 2, which ran the night before the save.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the records above, the season and chicken 0's affection and flags in cards B to F, and the checksums.
- **Results:**
  - Card A: when the house showed, RAM at 0x8004FD6C and 0x8004FF4C held the 12 records as edited, byte 6 included. The coop showed, from left to right, a pink ball, an egg, and the basket. X at the egg put the egg in the farmer's hands and changed the record's flags to 0x049E. The save, made at 6:00 of "6 Fri", held the 12 records as RAM had them: byte 6's values, the egg's record with flags 0x049E, and the basket and the ball with 0x049F. They were the same in RAM when the next day started.
  - Card B: the coop showed one egg, at X −560, and no egg at X −760, no basket, and no ball. X at the egg did nothing, and its flags stayed 0x041F. In the save, run 16's record 0 held place 4, item 0x122, flags 0x049F, at X −935, Z −1860, where the chicken had stood, and chicken 0's flags were 0x4800 again. Records 1 and 2 and the basket and the ball were as loaded.
  - Cards C to E: in each season, the coop showed the egg at X −760 and not the Spring egg at X −560. In Winter, it also showed the egg without bit 10, and X put it in the farmer's hands and changed its flags to 0x0090. In the saves, run 16's record 0 held item 0x123, a good egg, at affection 150, item 0x124, an excellent egg, at 250, and item 0x122 for the prize winner at affection 0, each with flags 0x049F.
  - Card F: the save's record 0 held item 0xE8, a golden egg, with flags 0x049F.
  - Card G: when the house showed, the basket's flags in RAM were 0x049F: bit 8 was clear.
- **Conclusion:** run 16 holds the eggs laid in the coop, one record for each chicken's slot, and run 18 the basket and the dog's ball. A record's place, item, flags, and position are what the game draws and picks up, and the load and the save keep them as they are (status: verified). In the flags, bit 0 shows the item, bits 1 to 4 let it show in Spring, Summer, Fall, and Winter, and bit 7 lets the farmer pick it up; bit 10 changes nothing that was seen, and the game clears bit 8, the basket's bounce, soon after the load (status: verified). A chicken fed the day before lays a normal egg below 100 affection, a good egg below 200, and from 200 an excellent egg, or a golden egg if it's a prize winner (status: verified). Byte 6 means nothing: no code reads it, the junk changed nothing, and the game kept it (status: verified).

## E050: Read every flag that the disc's event data names, and test a heart event and the treasures

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the disc image of E006, and PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring, year 0, at 6:00, in the rain, in the house at level 0. In it, Mary's affection is 0, the money 3,500, the stamina and its maximum 100, and the event flags set are 0x0F, 0x13, 0x17, 0x1B, 0x7C, 0x96, 0x107, and 0x1C1. The decompilation's `src/overlay/11_GF_FARM/event/event_script.c`, `event_script.h`, `event_commands.c`, `event_rules.c`, `cue_history.c`, `src/overlay/11_GF_FARM/farm_load.c`, `farm_main.c`, `farm_init.c`, `farm_probe.c`, `world/scene.h`, `people/player.c`, `src/overlay/common/farm_section_table.h`, `src/overlay/30_GF_swind/swind.c`, `src/main/cd/afile.c`, `afile.h`, and `src/main/game/event_flags.c`, read verbatim at the commit cited in the README. In these:
  - An event's script is a block in archive member 12 of `A_FILE.BIN`, and its steps are 16 bytes each. Step type 66 sets or tests the flag its x field names; the variable steps name flag n as variable 0x30 + n, up to flag 0x2EF; step type 50 starts another event.
  - Each of the farm's 255 sections has a table of trigger entries of 0x24 bytes. An entry starts its event when its conditions hold: the place, the time, the weather, a villager's affection or friendship, up to three events' done flags set and three clear, and a story flag set and one clear. It skips an event whose done flag is set. An entry with bit 15 of its flags starts the event without setting the done flag. Mode 2 entries fire when the farmer enters an area, and their place is the area he came from.
  - A zone of kind 48, a treasure, gives its item once: X sets flag 0xA1 plus the zone's story value, and gives nothing while the flag is set.
  - The villagers' schedules test flags in tables in `cue_history.c`. The code's other flags are names, or computed from named bases: the date's, the weather's, the weddings', the buildings', the utensils' from 0x67, and the treasures' from 0xA1. Only the debug window in `swind.c` sets any flag by its number.
- **Change:** a new script, `event-flags` ([Tooling](../../docs/tooling-disc.md#list-what-the-disc-does-with-each-event-flag)), read the disc's 439 scripts, the 255 sections' trigger tables, and their treasure zones, and listed every flag they name. A short Python script edited three cards and recomputed every checksum:
  - `e050-a-mary`: Mary's affection, villager 14, 15,000, and the clock at 14:00, with 8 hours and 0 minutes since 6:00 and 840 minutes since midnight.
  - `e050-b-mary-done`: card A's edits, with flag 0x10F, event 20's done flag, set.
  - `e050-c-winter`: the season 3, Winter, with flag 0x17 cleared and 0x1A set, and the clock at 10:00.

  Each card was loaded from Diary 1. With cards A and B, the farmer walked out of the house to the farm, and RAM was read there; with card A, he then went back in and out again. With card B, he walked through four areas to section 56, map 43, and the script `route` walked him to its treasure zone, where X was pressed twice. With card C, he walked to section 71, map 11, whose zones hold a treasure only in Winter. He couldn't walk to its zone, so a script wrote his position in RAM to X −11750, height −1544, and Z 9768, the zone's height, facing left, and X was pressed, twice. No card was saved.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the fields above and the checksums.
- **Results:**
  - The scan: of the 1,184 flags, the disc's data names 392. It names none of the 482 flags from 0x2BE to 0x49F, and of the 51 flags below 0xFB that the event flag table had no row for, only 0xA1 and 0xA2: the treasure zones of section 71, item 0x67, a power berry, and of section 56, item 0x66, a coin. The trigger tables hold entries for 313 events. Scripts and triggers name 44 of the 50 story flags, 0xC9 to 0xFA: scripts set them, and triggers require them set or clear.
  - Card A: as the farmer left the house at 14:07, flag 0x10F and the event's flags 0x02, 0x03, 0x05, and 0xB0 were set, and Mary stood at the door. The event ended at 15:30 with 0x10F still set. Entering the house and leaving again at 15:50 started nothing.
  - Card B: flag 0x10F was set when the house showed. Leaving the house at 14:07 started nothing, and Mary didn't come. On the way to section 56, event 8 played at the Poultry Farm and set flag 0x103, as in E034. At the treasure zone, X set flag 0xA2, and the money rose from 3,500 to 3,510. X again changed nothing.
  - Card C: at the treasure zone, X set flag 0xA1, and the stamina and its maximum rose from 100 to 110; the farmer's hands stayed empty. X again changed nothing.
- **Conclusion:** event 20, Mary's visit when her affection reaches 15,000, sets its done flag, 0x10F, and a set 0x10F keeps it from playing (status: verified). So the save records a heart event that you've seen in its event's done flag: from the trigger tables, events 26 to 30 need Karen's, Ann's, Elli's, Popuri's, or Mary's affection at 5,000, and events 15, 18, 20, and 23 Popuri's, Karen's, Mary's, or Elli's at 15,000; the Winter 14 and Winter 24 events, 430 to 442, need 10,000 and set no done flag (status: verified for event 20; hypothesized for the others). Flag 0xA1 records the power berry of section 71, which you eat as you pick it up, for 10 more stamina, and 0xA2 the coin of section 56, worth 10 G (status: verified). No code and no data on the disc names flags 0x00, 0x01, 0x06, 0x2D to 0x36, 0x77, 0xA3 to 0xAC, 0xAE, 0xB1 to 0xC8, or 0x2BE to 0x49F; with E049, which showed that the game keeps them, they're spare flags that mean nothing (status: verified). The scan reads the data, not the scripts' text, so what each event shows on screen isn't recorded here.

## E049: Load saves with the state head, the table addresses, and the unnamed flags edited

- **Date:** 2026-12-10
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring, year 0, at 6:00, in the house at level 0. In it, the state head at image offset 0x225C holds the save ID 0x87C4D386, 0x7DDCCC01, the frame count, the global flags 0x00800000, the debug flags 0x08000000, and the last caller 0x800CFF48; the last two table addresses, at image offset 0x2284, are 0x800742B0 and 0x80054BC8; and the event flags set are 0x0F, 0x13, 0x17, 0x1B, 0x7C, 0x96, 0x107, and 0x1C1. The decompilation's `src/overlay/15_saveload/saveload.c`, `src/main/game/farm_state.h`, `farm_tables.c`, `src/main/graphics/anim.c`, `src/overlay/11_GF_FARM/world/clock.c`, `farm_init.c`, `farm_main.c`, `farm_frame.c`, and `event/event_request.c`, read verbatim at the commit cited in the README. In these, the load restores all six words of the state head, the last two table addresses, and the event flags. Entering the farm clears global flag bit 23 and sets the picture codes' address; each frame's request step sets the request address to request slot 0; each traced sprite draw writes its caller's address to the last caller; debug flag bit 24 makes a game minute last 1/8 of its frames, plus 1; and the animal exchange refuses a diary whose image's first 8 bytes at offset 0x225C match the game's save ID.
- **Change:** a short Python script edited four cards and recomputed every checksum:
  - `e049-a-head`: the save ID 0x11111111, 0x22222222, the global flags 0x0080000F, with bits 0 to 3 added, the debug flags 0x09000000, with bit 24 added, the last caller 0x33333333, and the request and picture codes' addresses 0x44444444 and 0x55555555. The slot record keeps the old save ID.
  - `e049-b-high-flags`: every flag from 0x2BE to 0x49F set, 482 flags.
  - `e049-c-low-flags`: the 51 flags below 0xFB that the event flag table has no row for set: 0x00, 0x01, 0x06, 0x2D to 0x36, 0x77, 0xA1 to 0xAC, 0xAE, and 0xB1 to 0xC8.
  - `e049-d-exchange`: card copy `045-e049-a-head-overnight`, with Diary 2's image ID set to 0x33333333, 0x44444444 and its slot record's ID left at 0x11111111, 0x22222222.

  Cards A, B, and C were each loaded from Diary 1. A script read the state head, the table addresses, the clock, and the event flags from RAM in the house, on the farm, and at the diary. With cards A and C, the clock was read 600 frames apart on the farm. The farmer went back into the house, slept with "Make diary entry and then sleep", and saved to Diary 2, kept as card copies `045-e049-a-head-overnight`, `046-e049-b-high-flags-overnight`, and `047-e049-c-low-flags-overnight`. On card A's next morning, and on card D loaded from Diary 1, the farmer chose "Exchange animals" at the diary and picked a diary on the same card.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the fields above and the checksums.
- **Results:**
  - Card A, in the house: the save ID 0x11111111, 0x22222222, the global flags 0x0000000F, the debug flags 0x09000000, and the last caller 0x33333333; the request and picture codes' addresses read their usual 0x800742B0 and 0x80054BC8. With the diary menu open, the last caller read 0x800C37D8.
  - On the farm, the clock advanced 129 minutes in 600 frames with card A, and 17 minutes with card C. The global flags read 0x4010000F with card A, and 0x40000000 with card C.
  - Card A's Diary 2 holds the save ID 0x11111111, 0x22222222 at image offset 0x225C and in the slot record, the global flags 0x0080000F, the debug flags 0x09000000, the last caller 0x800C37D8, and the usual table addresses.
  - The animal exchange, with card A in play, refused both its Diary 1 and its Diary 2 with "Cannot exchange with diary from same farm". Diary 1's slot record held the old ID, and its image the new one. With card D in play, it accepted Diary 2, whose image ID differs from the game's and whose slot record's ID matches it, and showed that diary's animal list. No animal was traded, and the emulator was closed without saving.
  - Card B: all 482 flags were set in RAM in the house, on the farm, and at the diary, and Diary 2 holds all of them. No other flag changed except the date's and flag 0x03, which was set while the diary was open.
  - Card C: the same for all 51 flags.
- **Conclusion:** the game loads the save ID, keeps it, and writes it to the image and the slot record when it saves. The animal exchange compares a diary's image ID with the game's, not the slot record's (status: verified). It loads the global flags and clears bit 23 when the farm starts, keeps bits 0 to 3, and sets and clears the clock's bits while it runs (status: verified). It loads the debug flags: with bit 24 set, the clock ran about 8 times as fast, as the decompilation says (status: verified). It loads the last caller and the request and picture codes' addresses, but replaces them before they're used, so their saved values don't matter (status: verified). It loads every event flag from 0x2BE to 0x49F and the 51 low flags without a row, keeps them through the day and the night, and saves them, so the 0x94 bytes are a block of flags that the game keeps as they are (status: verified). What each of these flags means stays unknown: the decompilation names none of them, and the event scripts on the disc might test them.

## E048: Sleep one night as a married farmer, and watch TV on Saturday

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring, year 0, at 6:00, in the house at level 0. In it, event flag 0x1B, single, is set and 0x41, married, clear; the family's fields are 0 but the wife index, -1; the ending's are 0; and Karen's and Ann's affection is 0. The decompilation's `src/overlay/11_GF_FARM/people/family.c`, `world/clock.c`, `world/clock_events.c`, `event/messages.c`, `menu/shop_dialogues.c`, `event/event_commands.c`, and `src/main/game/farm_state.h`, read verbatim at the commit cited in the README. In these, each night while flag 0x41 is set, the game counts the days the wife wasn't talked to, the pregnancy's ticks and days, the wife's requests while her affection is at most 15,000, and the child's growth and level; the morning sets flag 0x99 on the selection date's season and day, and flag 0x9A on villager 36's birthday while there's no child, unless flag 0x1B is set; and turning on the TV on a Saturday, outside the four scenes of the house at level 0, stamps the date into the ending's route and advances its offers once.
- **Change:** a short Python script edited four cards and recomputed every checksum. Each clears flag 0x1B and sets flag 0x41:
  - `e048-a-child`: flags 0x4F, child, and 0x50, child level 0; the family's fields 2, 59, 0, 1, 12, 0, 3, 7, and 0, from the address mode to the child's level; the selection date year 0, season 0, day 5, weekday 5; and Karen's affection 10,000.
  - `e048-b-pregnant`: flag 0x4E, pregnant; the family's fields 1, 59, 4, 1, 30, 1, 7, 0, and 0; the selection date season 1, day 5; Ann's affection 20,000; and villager 36's birthday season 0, day 5.
  - `e048-c-ending`: the family's fields 0, 0, 0, 0, 12, 0, 3, 0, and 0; the selection date season 0, day 5; Karen's affection 65,000; the weekday 5, Friday; the ending's route 0x1234, offers 2, 0, 0, 3, and five 0s, its pad byte 0xAB, its track stages 1 to 10, and its visits 2 and 1.
  - `e048-d-ending-house1`: card C's edits, with the house level 1 and event flag 0x3B set.

  Each card was loaded from Diary 1, and RAM was read once the house showed. The farmer walked to the diary, slept with "Make diary entry and then sleep", and saved to Diary 2, kept as card copies `041-e048-a-child-overnight`, `042-e048-b-pregnant-overnight`, `043-e048-c-ending-overnight`, and `044-e048-d-ending-overnight`. With cards C and D, the farmer then turned on the TV, at the house's `message_machine` zone; with card C, he also went through its four channels.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the fields above and the checksums.
- **Results:**
  - Every card, in the house: the family's and the ending's fields as written.
  - Card A's morning, "6 Fri", in RAM and Diary 2: the growth days 60, the child's level 1, the wife's requests 2, the ignored days 8, the pregnancy ticks still 12; flags 0x50 clear, and 0x51, 0x4D, 0xAF, and 0x99 set.
  - Card B's morning: the pregnancy days 5, the ignored days 1, the wife's requests still 1, the ticks still 30, the growth days still 59; flag 0x9A set and 0x99 clear.
  - Card C's morning, "6 Sat": the ticks 13, the ignored days 1; flag 0x4E clear; the ending's fields as loaded. After the TV's four channels, the ending's fields were unchanged, in scene 0x50.
  - Card D, in scene 0x54: the ending's fields as loaded in the morning. Once the TV was turned on, the route read 5, and the offers 0, 1, 0, 3, and five 0s; the tracks, the pad byte, and the visits were unchanged.
- **Conclusion:** the night updates the family only while flag 0x41 is set, as the decompilation says: the growth days, the child's level, the pregnancy days and ticks, the wife's requests, and the ignored days count by its rules, and the night reads the wife's affection through the wife's villager index (status: verified). The morning sets flag 0x99 on the selection date's season and day, and 0x9A on villager 36's birthday (status: verified). The TV's Saturday step stamps the date into the ending's route and advances the offers, and only outside the house at level 0 (status: verified). The address mode, the ending's tracks, its pad byte, and its visits were only kept, and the ending's own use of the route wasn't tested (status: hypothesized).

## E047: Sleep one night with a rival wedding, a stale request, and a storm

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring, year 0, at 6:00, in the rain, with tomorrow's weather 1. In it, the requests' state is 0 and every slot free; the unused options are 0; every rival wedding has year -1 and groom and bride -1; the second bank of day counters is all 0xFF; the day values are 0; and the sky's tint holds 245760, 184320, 30720, steps 0, steps to take 1, and index 0. The decompilation's `src/main/game/farm_state.h`, `src/overlay/11_GF_FARM/event/event_request.c`, `event/event_commands.c`, `world/clock.c`, `world/clock.h`, `world/weather.c`, `world/weather.h`, `world/clock_events.c`, `farm_init.c`, `menu/options_menu.h`, and `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README. In these, the game runs the first request each frame and drops one with ID 0 whose second argument isn't the current place; the load resets the sky's tint to the first row of the weather's table; the morning sets a rival couple's married and wedding-today flags, and event flag 0x2C, when the date matches their wedding, and holding the wedding sets flag bit 3 of the groom's and bride's records; the night skips the second counter bank when the day's weather is 3 or 4; and no code reads the two unused options.
- **Change:** a short Python script edited two cards and recomputed every checksum:
  - `e047-a-world`: request slot 0 ID 0 with arguments 0x11, 0x7E, 0x13, 0x14, and 0x15; slot 1 free, with arguments 0x21 to 0x25; the unused options 0x1234 and 0x5678; Karen and Rick's wedding year 0, season 0, day 5, weekday 5, groom 19, Rick, and bride 3, Karen; day values 64 to 127 set to their index; and the sky's tint 0x111111, 0x222222, 0x333333, steps 4, 5, and 6, steps taken 7, steps to take 8, and index 2.
  - `e047-b-storm`: tomorrow's weather 3, a storm, and the second counter bank 10, 20, 30, 40, 50, 60, 70, and 0xFF.

  Each card was loaded from Diary 1, and RAM was read once the house showed. The farmer walked to the diary, slept with "Make diary entry and then sleep", and saved to Diary 2, kept as card copies `039-e047-a-world-overnight` and `040-e047-b-storm-overnight`.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the fields above and the checksums.
- **Results:**
  - Card A, in the house: request slot 0 free with arguments 0x21 to 0x25, and every other slot free with zero arguments; the unused options, the wedding, and the day values as loaded; the sky's tint 245760, 184320, 30720, and every other field 0.
  - Card A's morning, "6 Fri", in RAM and Diary 2: event flags 0x21 and 0x26 set, and 0x2C clear; Karen's and Rick's villager flags 0x8; the wedding, the unused options, the requests, and the day values as in the house; today's weather 1, rain; the sky's tint as in the house, with steps to take 1.
  - Card B's morning: today's weather 3; the first bank's running counters 4, 33, and 34 read 5, 34, and 35; the second bank still 10, 20, 30, 40, 50, 60, 70, and 0xFF.
- **Conclusion:** the game holds a rival wedding on the morning its year, season, and day match, sets the couple's married and wedding-today flags, and marks the groom's and the bride's records by their indexes (status: verified). Event flag 0x2C stayed clear and the rain stayed, so the decompilation's wedding-day flag and its sunny weather weren't seen. The game loads the request queue and drops a request with ID 0 for another place (status: verified). It rebuilds the sky's tint on load (status: verified). The second counter bank skips a stormy night (status: verified). The game keeps the unused options without reading them (status: verified). The day values were kept, but what reads them wasn't tested; the requests' state, their other arguments, and the weddings' weekday weren't tested (status: hypothesized).

## E046: Sleep one night with the villagers' records edited

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with a copy of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring at 6:00, in the rain, with tomorrow's weather 1, rain. In it, every villager's flags, place flags, and step are 0, every affection is 0, the friendships are 48 to 50 but the girls' 0, and Popuri's birthday is Summer 3, stored as 1 and 2. The decompilation's `src/overlay/11_GF_FARM/people/villager.c` and `villager.h`, `world/weather.c`, `world/clock_events.c`, `farm_main.c`, and `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README. In these, the load copies the six values of each record into the live records; when an area loads, the game clears flag bits 0, 1, 6, 8, and 14 and place flag bits 12 and 13 of every villager; the night adds 200 affection to a girl with flag bit 10 and 1 friendship to anyone else with it, takes 200 or 1 from a villager with neither bit 9 nor bit 10 on a roll of 1 in 10, except six villagers, and clears bits 9 and 10; and the morning makes the day sunny on the birthday of Karen, Ann, Elli, Mary, or Popuri.
- **Change:** a short Python script edited card `e046-a-villagers` and recomputed every checksum: Popuri's birthday Spring 6, stored as 0 and 5, tomorrow's date; Karen's affection 1,000 and flags 0x400, bit 10; Gray's friendship 100 and flags 0x400; flags 0x200, bit 9, on villagers 1, 2, 4, 6, 8, and 10 to 18; affection 0x1100 plus the index on every villager but the five girls; and Barley, index 15, birthday Spring 6, flags 0x42F4, place flags 0xF00F, and step 2. The card was loaded from Diary 1, and RAM was read once the house showed. The farmer walked to the diary, a state was saved, and he slept with "Make diary entry and then sleep" and saved to Diary 2, kept as card copy `038-e046-a-villagers-overnight`. From the state, a script wrote Popuri's birthday back as 1 and 2, and he slept and saved to Diary 3.
- **Bytes changed:** the card's Diary 1 differs from `010-bought-chicken-saved` in the fields above and the checksums.
- **Results:**
  - After the load, RAM held every edited value as loaded, but Barley's flags read 0x0200, his place flags 0xC00F, and his step 0.
  - The morning of "6 Fri", in RAM and Diary 2: today's weather 0, the screen bright with the sun's icon; Karen's affection 1,200 and Gray's friendship 101; every flag 0; Barley's place flags 0xC00F and birthday Spring 6; every affection marker as loaded; and friendship 1 lower for villagers 22 and 36, both without bit 9, and unchanged for every villager with bit 9.
  - The control morning: today's weather 1, the room dark with the rain's icon; Karen and Gray as on Diary 2; no friendship lower.
- **Conclusion:** the game loads a villager's birthday, and Popuri's birthday made the day sunny when rain was forecast (status: verified for Popuri). The game loads and saves every villager's affection, and kept the 32 markers through a night (status: verified). The night adds 200 affection to a girl with flag bit 10 and 1 friendship to anyone else with it, a villager with neither bit 9 nor bit 10 can lose 1 friendship, and the night clears both bits (status: verified). On load the game clears flag bits 2, 4 to 7, and 14 and place flag bits 12 and 13, and keeps place flag bits 0 to 3, 14, and 15 (status: verified for those bits). The game doesn't load the schedule step (status: verified). The other flag and place flag bits, and the other villagers' birthdays, weren't tested (status: hypothesized).

## E045: Load saves with the player's hidden fields edited

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring at 6:00, in the rain. In it, the player holds stamina 100 of 100, fatigue 0, idle frames 0, talk villager −1, woke at 360, slept at 695, latches 0, state flags 0x4000004, day counts 1, 0, 1, 0, 0, 0, the birthday Winter 10, stored as 3 and 9, place 0 and 2, cue −1 and 0, zero padding, and empty hands; estate flag bit 27 is set; Popuri's affection is 0. The decompilation's `src/overlay/11_GF_FARM/people/player.c` and `player.h`, `picture_cells.c`, `farm_init.c`, `farm_main.c`, `world/clock.c`, `world/clock_events.c`, `estate.c`, `estate.h`, `animals/animals.c`, `people/villager.c`, `menu/photo_album.c`, `event/cue.c`, `event/cue.h`, `event/event_commands.c`, `src/overlay/27_GF_TITLE/title.c`, and `src/overlay/30_GF_swind/swind.c`, read verbatim at the commit cited in the README. In these, a farmer idle for 101 frames lies down and sleeps; fatigue of 50, 70, and 80 or more at bedtime adds 120, 240, and 360 minutes of sleep; the morning adds 7 stamina for each hour slept plus 50, at most 127, up to the maximum, takes 2 fatigue for each hour plus 5, clears the latches and some state flags, sets woke at, and sets event flag 0x97 when the date matches the birthday; on that day, a girl at 40,000 affection or more sends a letter; latch bit 3 stops fatigue and tool skill from rising; and loading the farm clears the current action, the chick toy, and the trails.
- **Change:** a short Python script edited five cards and recomputed every checksum:
  - `e045-a-player`: stamina 40, maximum 200, fatigue 75; tool charge 7, idle frames 291; talk villager 5, talk animal 3; current action 0x77, woke at 0x1111, slept at 0x2222, countdown 0x33, chick toy 1; target flags 0x5555, happiness 0x1234; day counts 3 to 8; the birthday Spring 6, stored as 0 and 5, tomorrow's date; the padding at player bytes 0x4A, 0x82, 0xF6, and 0x11C set to 0xA1 0xA2, 0xB1 0xB2, 0xC1 to 0xC6, and 0xD1 to 0xD4; and Popuri's affection 40,000.
  - `e045-b-trail`: every point of the trail and the slow trail set to markers, such as X 1000, Z 2000, and fourth word 0x7000 for the first; each pose's facing 0x30 to 0x39; place 0x7FFF and 0x7FFE; and the shown item 0x1C with modifier 0x55 and count 9. A first build also set the cue to icon 0x4444 and phase 0x55.
  - `e045-c-flags`: facing index 1; latches 0x8, bit 3; previous facing 2, previous mode 0x31; script held 0x1000, script pressed 0x2000; state flags 0x850D0004, adding bits 16, 18, 19, 24, and 31; and the sound sequence 0x55 0x66.
  - `e045-d-cue`: the cue alone, icon 0x4444 and phase 0x55.
  - `e045-e-can`: card C with the basic watering can, 0x15, with count 3, in the hands.

  Each card was loaded from Diary 1, and RAM was read once the house showed. On card A, a script wrote 0 to the idle frames, the farmer walked to the diary, slept with "Make diary entry and then sleep", and saved to Diary 2, kept as card copy `036-e045-a-player-overnight`. On card E, a state was saved in the house; from it, the farmer walked out of the door, and pressed Square twice facing Down; from a state saved there, a script wrote 0 to the latches and he pressed Square twice more; and from the house state, he slept and saved to Diary 2, kept as card copy `037-e045-e-can-overnight`.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the fields above and the checksums.
- **Results:**
  - Card A, in the house: the farmer lay asleep on the floor, mode 0x2D after 0x54, with state flags 0x20401004, idle frames 291, and latches 0x4800. Stamina, the maximum, the talk fields, woke at, slept at, the countdown, target flags, happiness, the day counts, the birthday, and the padding held as loaded; fatigue read 74, and the tool charge, the current action, and the chick toy read 0. The trail, the slow trail, and the poses read the position. A press of Triangle or X stood him up, mode 0x54, and he lay down again; holding Up didn't move him. After the script wrote 0 to the idle frames, he stood up and walked.
  - Card A's morning: the screen showed "6 Fri", AM 10:00, and "I overslept...". RAM and Diary 2 held stamina 167, fatigue 21, woke at 360, slept at 360, talk villager −1, talk animal 0, latches 0, day counts 3, 4, 6, 6, 7, 8, and the countdown, target flags, happiness, birthday, and padding as loaded. Event flag 0x97 was set, and wasn't before the night. The mailbox held letter 41, kind 2, timer 5.
  - The first build of card B stayed on "Now Loading" for more than 7,000 frames, with the cue as loaded in RAM. Card D did the same for more than 7,800 frames, with the cue still 0x4444 and 0x55.
  - Card B, in the house: place 0 and 2, the shown item 0x11B with modifier 0 and count 1, every trail and slow trail point the position with fourth word 0, and the poses' facings 0 and 1. Other loads showed the shown item as 0x11C, 0x11D, and 0x11E.
  - Card C, in the house: latches 0x8, facing index 1, the script buttons, and the sound sequence as loaded; previous facing 0, previous mode 1; state flags 0x85090004.
  - Card E, outside at X −4464, Z 4032: with latch bit 3 set, each Square took 1 stamina and 1 water, and fatigue and the can's skill stayed 0. With the latches 0, each Square took 1 stamina and 1 water, added 1 fatigue, and added 40 to the can's skill.
  - Card E's morning, "6 Fri" at 6:00: latches 0; facing index 1, the script buttons, the sound sequence, and state flags 0x85090004 as loaded; day counts 1, 0, 2, 0, 0, 0; woke at 360 and slept at 360.
- **Conclusion:** the game loads stamina, its maximum, and fatigue, and the night changes them as the decompilation says: 24 hours of sleep added 127 stamina and took 53 fatigue, and fatigue 74 overslept 240 minutes (status: verified). Each use of the watering can takes 1 stamina and adds 1 fatigue, and latch bit 3 stops fatigue and skill from rising (status: verified for the watering can). The game loads the idle frames, and 101 or more put the farmer to sleep where he stands (status: verified). The game loads the latches and sets the stamina and fatigue bands from the loaded values, and the night clears them; it loads the talk fields, woke at, and slept at, and the night resets them (status: verified). The game rebuilds the tool charge, the current action, the chick toy, the previous facing and mode, the shown item, the place, the trails, and the poses on load, and clears state flag bit 18 (status: verified). On the morning of the player's birthday, the game sets event flag 0x97, and Popuri at 40,000 sent letter 41 (status: verified). The night adds 1 to the third day count while estate flag bit 27 is set (status: verified). The game loads the cue, and icon 0x4444 keeps the load from finishing (status: verified). The game keeps the padding, the countdown, the facing index, target flags, happiness, the script buttons, the sound sequence, the other day counts, and state flag bits 16, 19, 24, and 31 through a load and a night (status: verified that it keeps them; their meanings hypothesized). The item slots, the mode, the mode state, the script fields, the cow reins, the velocity, and the sprites weren't edited (status: hypothesized).

## E044: Load a save with the clock and estate's other fields edited

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at 4 times real speed, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring at 6:00, in the rain. In it, the entry words are 2, 2, and zeros; the clock's counts after the minute are 0, 0, 0, and 360; the estate's counters, timers, padding, notices, event bits, basket, and barn feed bins are 0; every message entry is free; the estate flags are 0x8004000, the status flags 0x7C4260, the house level and the rucksack level 0, and the hands empty. The decompilation's `src/main/game/farm_state.h`, `src/overlay/11_GF_FARM/estate.c` and `estate.h`, `event/milestones.c`, `world/clock.c`, `clock.h`, and `clock_events.c`, `farm_main.c`, `farm_init.c`, `people/player.c`, `menu/shop_dialogues.h`, and `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README. In these, the load copies every field of the region into RAM; the farm runs the handler that the step picks; the clock adds 1 to the minute, the elapsed minutes, and the minutes since midnight together; the night takes 1 from the order and rucksack timers, counts down the build timer only while a build is in progress, clears an out-of-season flower request, the lumber deliveries, and every feed bin, and moves the message queues; and each time the farm starts, the game works the status flags' bits 0 to 22 out from other fields.
- **Change:** a short Python script edited two cards and recomputed every checksum:
  - `e044-a-estate`: entry sub-step 0x55 and the ten words 0x11110000 to 0x11110009; elapsed hours 7, elapsed minutes 33, the unused value 0x1234, and 1,100 minutes since midnight, with the clock left at 6:00; the request 0x52, the pink cat flower; build timer 5, order timer 3, fish shipped 199, lumber deliveries 7; the padding at image offsets 0x238A, 0x2822, and 0x2856 set to 0xA1 to 0xA6, 0xB1 0xB2, and 0xC1 0xC2; estate flag bits 1, the vase, and 11, the basket, added; notices 0x40000000; the four shipped counts after the first 21 set to 3, 4, 5, and 6; mailbox entries 7, 8, 9, and 13 with kinds 2, 2, 2, and −1 and timers 9, 4, 5, and 0; waiting entries 10, 11, and 12 with kinds 2, 2, and 5 and timers 2, 1, and 1; event bits 0x10; the basket 3 items, 2 turnips and 1 potato, worth 500; all 22 barn feed bins 1; status flags 0xFF00FF00; rucksack timer 5 and carpenter order 0x123; and the basket, 0x64, in the hands.
  - `e044-b-entry`: card copy 010 with entry step 3, the handler that does nothing.

  Card A was loaded from Diary 1, RAM was read once the house showed, and a state was saved. From that state: a script emptied the hands in RAM, and the farmer pressed X at the house's request box; then, from the state again, he walked out onto the farm and pressed X with the basket; and from the state a third time, he went to the diary, slept with "Make diary entry and then sleep", and saved to Diary 2, kept as card copy `035-e044-a-estate-overnight`. Card B was loaded from Diary 1, RAM was read, and the farmer walked; it wasn't saved.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the fields above and the checksums.
- **Results:**
  - Card A, in the house: RAM held entry step 2 and sub-step 3, and every other edited value as loaded, but the estate flags read 0x8014802, with bit 16 set, and the status flags 0xFF7C4240.
  - X at the request box, facing Right from X −473, Z 108, with empty hands: the farmer held up a pink flower, and the request read 0.
  - On the farm, 8 game minutes after the door: the clock read 6:08, with 7 hours, 41 minutes, and 1,108 minutes since midnight, and the screen's clock showed 6:00 at the door. Event flag 0x40 was set on the farm and not in the house; flag 0x3F was set in neither.
  - X with the basket in the hands, pressed twice facing Down at X −4464, Z 3294, south of the house, left it in the hands and the basket's fields as loaded; after the first press, `steer` stopped as blocked at once.
  - Diary 2, "6 Fri", day 5 of season 0: entry words 2, 2, and the ten markers; the clock's counts 0, 0, 0x1234, and 360; the request 0, build timer 5, order timer 2, fish shipped 199, lumber deliveries 0; the three padding markers; estate flags 0x8004802; notices 0x40000000; the four shipped counts 3, 4, 5, and 6; the mailbox 7, 8, 11, and 12, with kinds 2, 2, 2, and 5 and timers 9, 4, 5, and 5, then free entries; the waiting queue 10, kind 2, timer 1, then free entries; event bits 0x10; the basket as loaded; every barn feed bin 0; status flags 0xFF7C4240; rucksack timer 4; carpenter order 0x123.
  - Card B, in the house: RAM held entry step 2 and sub-step 3, and the farmer walked to X −500 at once.
- **Conclusion:** the game doesn't load the entry step or sub-step, and loads the ten entry words and saves them unchanged (status: verified). It loads the elapsed hours and minutes and the minutes since midnight as they are, counts each on its own, reads the minutes since midnight when the farmer enters the farm, and the night resets them; it keeps the unused value (status: verified). The request box gives back the stored flower and clears it, and the night clears a flower out of its season; the night takes 1 from the order and rucksack timers and clears the lumber deliveries and the barn's feed bins; the estate's padding is kept (status: verified). A waiting message's timer counts nights, and moves it with its kind to the mailbox at 0; a mailbox message's timer is the day of the season it arrived, and the night removes it when the day matches (status: verified). The game rebuilds the status flags' bits 0 to 22 on load and keeps bits 24 to 31 (status: verified). The build timer, the carpenter order, the fish count, the four extra shipped counts, the notices, the event bits, and the basket were only kept through a night, and the barn's feeding wasn't tested (status: hypothesized). With an edited basket in his hands, the farmer stopped answering the D-pad on the farm.

## E043: Read the area's trigger zones from RAM and walk recorded routes

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, at real speed, with save state 1, taken on 2026-12-09 in the house at level 1: "5 Thu" of Spring, 6:00, the farmer at X 791, Z 258, facing Down (0). The decompilation's `src/overlay/11_GF_FARM/world/scene.h`, `scene.c`, `doors.c`, `farm_probe.c`, `people/player.c`, and `src/main/game/farm_state.h`, read verbatim at the commit cited in the README. In these, the game copies the head of each area's file into one 0xBDC-byte block of RAM when the farmer enters the area: the place and scene, fifty zones of 0x2C bytes, each with flags, a kind, a facing, and a box on the X/Z plane, then the camera's clamp and the area's moving models. A pointer that follows the block always points back at it. Pressing X looks for a zone with flag 0x4000 around a point 224 units ahead of the farmer, and most kinds also need the zone's facing; walking looks for a zone without flags 0x4000, 0x2000, and 0x0008 around the farmer himself, and such a zone with flag 0x1000 also needs X and its facing.
- **Change:** no edit. A script searched a RAM snapshot for a 4-byte value that points back 0xBEC bytes before itself. Then the new `route` script listed the zones of the house and the farm, walked the farmer to zones, and recorded and walked routes; scripted `steer` walks stood in for a person. Presses of 1 to 8 frames on the D-pad tested how the farmer turns.
- **Bytes changed:** none.
- **Results:**
  - The search found one block, at 0x8009F78C. Its head read map 0, location 2, scene 0x54, which the decompilation names the house at level 1 in Spring. On the farm, the same address read map 0, location 1, scene 8, and its pointer still pointed back.
  - The house held 10 zones. `route go cooking_menu` stopped the farmer at X −2302, Z 1015, facing Up, and X showed "Preparing to cook", then "Cook dish" and "Do not cook". `route go pick_menu` stopped him at X −2746, Z −531, facing Left, and X opened the diary's menu, "Sleep without making diary entry" first. E042's diary spot, X −2735, Z −603, lies where the zone's box puts the farmer.
  - The house's zone 0, kind 0, no flags, box X 3240 to 3363: walking in moved the farmer to the farm at X −4464, Z 4032, the zone's entry point, before the scene changed to 8.
  - The farm's zone 0, kind 0x50, flags 0x9000, facing Left: walking in stopped the farmer at the door, at X −4628, inside the box. Holding Left for 120 frames didn't open it; X did, and put him in the house at X 3035, Z −842, the zone's entry point. Kinds 0x60, 0x70, and 0x48 of the other exits are the decompilation's scene numbers of the barn, the coop, and a mine.
  - A press of 1 frame left the facing as it was, twice. Presses of 2 and 3 frames turned the farmer without a step, and presses of 4 frames or more moved him 41 units.
  - A walk to a waypoint that stopped 14 units off the recorded line was blocked at X 744 by furniture that the recorded walk had passed. A sidestep of one step passed it.
  - `route record` turned a scripted walk from the door to the diary into 14 waypoints and a final step to zone 1, and `route walk` walked it again: X then opened the diary. A recorded walk out of the house and back in stored each door as a step into its exit zone, and walking it went out and back in. The routes `house1-door-to-diary` and `house1-diary-to-farm` in `routes.yaml` each walked end to end.
- **Conclusion:** the current area's block is at 0x8009F78C, in the house and on the farm (status: verified). Its zones' boxes, the facing that X needs, and the 224-unit reach ahead of the farmer are as the decompilation reads them, for the stove and the diary; an exit zone's entry point is where the farmer appears in the next area; and a door with flag 0x1000 opens on X from inside its box, while one without it opens on walking in (status: verified for the zones tested). The other zone kinds' names are the decompilation's, and the camera clamp and the marker zones weren't tested (status: hypothesized). The block holds no walls or furniture, so a route needs waypoints around them.

## E042: Cook from edited records and use tools with an edited modifier and count

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring at 6:00, in the rain. In it, the house level and the utensils are 0, every cooking record is zero, the hands, the rucksack, and the refrigerator are empty, and the basic tools hold modifier 0 and count 0. The decompilation's `src/overlay/11_GF_FARM/menu/house.c` and `house.h`, `estate.h`, `menu/item_storage.c`, `people/player.c` and `player.h`, `src/include/items.h`, and `src/main/game/cooking_recipes.c`, read verbatim at the commit cited in the README. In these, a cooking record is a dish ID, a value, option bits for its utensils, and eight ingredient IDs; cooking from a record puts the dish in the hands with the record's value as its modifier; a held tool charges up to 20 times its modifier, and the charge level picks how many tiles the hoe tills and the swing's animation, from the tool's ID less the modifier plus the level; and the watering can's water is its count.
- **Change:** a short Python script edited two cards and recomputed every checksum:
  - `e042-a-kitchen`: house level 1; utensils 0x05, the knife and the pot; cooking record 0 salad, 0xB3, value 77, options 0x01, ingredients a turnip, 0x41; record 1 pickled turnips, 0xB8, value 5, options 0x02, a turnip and a potato, 0x42; record 20 stew, 0xB1, value 9, options 0x04, a potato. Refrigerator slot 0 a turnip, count 1. The held tool the basic hoe, 0x06, with modifier 2; rucksack tool slot 0 the watering can, 0x15, with count 3. Field rows 0 to 3, columns 0 to 11, untilled soil.
  - `e042-b-silver-hoe`: card A with the silver hoe, 0x08, as the held tool, with modifier 2.

  Each card was loaded from Diary 1. On card A, the farmer cooked from the records at the stove, stowed the dish with R2, went outside, and held Square for 70 frames north of the field, facing Down. Card B was loaded four times: the farmer cooked the salad again, and outside he held Square for 60 or 90 frames with modifier 2, or, after a script wrote the modifier in RAM, for 90 frames with 0 and for 90 and 50 frames with 1. On the fourth load he swapped in the watering can with R1 and pressed Square four times. On a fifth load, the user walked the farmer to the diary, by the bed at X −2735, Z −603, facing Left; the farmer cooked the salad again, stowed it, slept with "Make diary entry and then sleep", and saved to Diary 2, kept as card copy `034-e042-b-silver-hoe-overnight`.
- **Results:**
  - Pressing X at the stove, facing Up from X −2550, Z 996 or X −1950, Z 996, showed "Preparing to cook", then "Cook dish" and "Follow a recipe". The list showed "Salad" and "Pickled turnips"; Right twice showed "Stew" first on the next page. Triangle on Salad showed the knife in the first utensil cell and a turnip; on Pickled turnips the frying pan in the second cell, a turnip, and a potato; on Stew the pot in the third cell and a potato.
  - X on Salad offered "Make it"; it showed "It's done!", the hands held 0xB3 with modifier 77 and count 1, and refrigerator slot 0 was empty. R2 moved the salad to rucksack item slot 0 with modifier 77. X on Pickled turnips showed "Not enough ingredients…" with the frying pan, the turnip, and the potato framed.
  - The basic hoe with modifier 2 reached tool charge 35 and stayed raised: the player's mode stayed 0x19, the hoe's swing, and no tile changed, through 900 frames.
  - The silver hoe with modifier 2 tilled row 0 and 1 of column 2 after 60 frames, and rows 0 to 2 after 90 frames; the rain made each tile watered, 0x169. With modifier 1 written in RAM, the charge stopped at 20, and with 0 at 1; each time the hoe stayed raised in mode 0x19, and no tile changed.
  - R1 put the watering can in the hands with count 3, and the silver hoe in the rucksack with modifier 2. Each Square took 1 from the count: 2, 1, 0, then 0 again.
  - Diary 2 of card copy 034, "6 Fri", day 5 of season 0: cooking records 0, 1, and 20 as loaded; refrigerator slot 0 empty; the held tool the silver hoe with modifier 2, rucksack tool slot 0 the watering can with count 3, and rucksack item slot 0 the salad, 0xB3, with modifier 77 and count 1.
  - No card copy holds an upgraded tool, and every saved basic tool has modifier 0.
- **Conclusion:** a cooking record holds the dish's ID, its value, the utensils it needs by bit, and its eight ingredients, and the game lists the records in pages of 20 (status: verified; option bits 3 to 11 hypothesized). Cooking a record gives the dish its value as the stored item's modifier, and needs and uses up its ingredients; the save keeps the records and the dish's modifier (status: verified). A held farm tool's modifier caps its charge at 20 per level, and each level tills one more tile (status: verified); a modifier other than the tool's upgrade level leaves the farmer stuck in the swing. The watering can's count is its water, one per use (status: verified). A gift's modifier and how cooking anew compares a dish's value weren't tested.

## E041: Load a save with the harvest sprites' other fields edited

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring at 6:00. In it, the seven harvest sprites are at home, area 0x28, each with its number 0 to 6 at byte 0xAC, skills, job days, item, and flags 0, target animal -1, idle count 1, saved task 0, and a zero item sprite block; bytes 0xC4 to 0xC7 hold a season and a day, such as 2 and 13 for Chef. The decompilation's `src/overlay/11_GF_FARM/people/harvest_sprites.c` and `harvest_sprites.h`, `menu/status_pages.c`, `src/include/actor.h`, and `src/main/graphics/anim.h`, read verbatim at the commit cited in the README. In these, the number indexes the sprites' spots and lines; each night a set job bit adds 1 to its skill, up to 255, and the night clears the item, the item sprite's file address at byte 0x14 of its block, and flag bits 3, 4, 6, 8, and 9, and sets the saved task number to 0 when the job ends; flag bit 5 makes the game skip the sprite, and the "Help" page draws an icon for it; the idle count is set to 1 while the farmer isn't in the sprites' home; and the interrupt timer's task copies a nonzero saved task back into the head.
- **Change:** a short Python script edited two cards and recomputed every checksum:
  - `e041-a-sprites`: Chef: number 1, skills 254, 100, and 30, the harvest job, and 3 job days. Nappy: number 0, water skill 300, the water job, and 3 days. Timid: animal skill 254, the animal job, and 3 days. Hoggy: flags 0xFF9, every bit from 3 to 11 with the harvest job, 3 days, harvest skill 10, idle count 0x1234, and position X 111, Z 222. Staid: item 0x41, a turnip, target animal 3, idle count 0x1234, and the item sprite block set to the 2-byte values 0x5400 to 0x5417, so that no 4-byte word is a RAM address. Bold: saved task 1, 1, 5, interrupt time 299, animal skill 77 with no job, and item 1, a sickle. Aqua: item 0x41.
  - `e041-b-flags`: Staid's flags 0xFD8, every bit from 3 to 11 but bit 5.

  Each card was loaded from Diary 1. RAM was read once the house showed, and the "Help" page was read. On card A, the farmer walked outside and RAM was read again; then a script wrote area 1 into Aqua's and Bold's records in RAM, which brought them onto the farm beside him. On both cards he slept with "Make diary entry and then sleep" and saved to Diary 2, kept as card copies `032-e041-a-sprites-overnight` and `033-e041-b-flags-overnight`.
- **Results:**
  - Card A, in the house: Chef stood at X −404, Z −802, facing 3, and Nappy at X −937, Z −64, facing 1, each at the other's spot in card copy 010. Hoggy stood at X 111, Z 222 with idle count 0x1234; Staid's idle count was 1. Every other edited value was as loaded.
  - The "Help" page showed Chef with a sickle, Nappy with a watering can, Timid with an animal icon, and Hoggy with a sickle under a white figure, each "3 Days left", and Staid, Bold, and Aqua "Free". On card B, every sprite was "Free", with no figure, and Staid's flags were 0x7D8 once the house showed.
  - Card A, outside: Bold's task number, step, and time were 1, 1, and 9, its action 13, and its interrupt time 5; the other sprites at home had task number 0. Hoggy's interrupt time stayed 299. On the farm, Aqua's kind became 0x176 and its item sprite block held RAM addresses, and it was drawn holding a turnip over its head. Bold's item became 0 at once, and it was drawn holding nothing.
  - Card A, Diary 2: Chef's skills were 255, 100, and 30, Nappy's water skill 255, and Timid's animal skill 255; each had 2 job days and 48 hearts, and stood on the farm at X −3300, Chef at Z 5600, Nappy at Z 5800, and Timid at Z 5400. Hoggy's record held every loaded value: flags 0xFF9, 3 days, skill 10, 50 hearts, idle count 0x1234, and X 111, Z 222. Staid's item was 0 and its target animal 3; its item sprite block held its junk but 0 in bytes 0x14 to 0x17. Bold's saved task was 0, 1, 5, and its animal skill 77. Aqua's item was 0, and its item sprite block held RAM addresses but 0 in bytes 0x14 to 0x17.
  - Card B, Diary 2: Staid's flags were 0x480.
- **Conclusion:** byte 0xAC is the sprite's number, which picks its spot at home and its row at work (status: verified). Bytes 0xAE, 0xB0, and 0xB2 are the harvest, water, and animal skills: each night with job bit 0, 1, or 2 adds 1 to its own skill, up to 255 (status: verified). Byte 0xB6 is the item the sprite carries, which the game draws on the farm, clears when it has no farm picture, and clears each night (status: verified). Flag bit 5 makes the game skip the sprite, and the "Help" page marks it; the game clears bit 11 on load, and the night clears bits 3, 4, 6, 8, and 9 (status: verified). The game loads the target animal and keeps it (status: verified). It sets the idle count to 1 while the farmer is away from the sprites' home (status: verified). It copies the saved task into the head when the interrupt time comes due, and the night sets its task number to 0 (status: verified). It binds the item sprite block when it draws a carried item, and the night sets the block's file address to 0 (status: verified). Bytes 0xC4 to 0xC7 weren't tested.

## E040: Load a save with the animals' other fields edited

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with a copy of E019's edited card `e019-cow-sheep-horse` in slot 1: "5 Thu" of Spring at 6:00 in the rain, Joan the chicken born on day 3 of season 0, the dog Bob, kind 0x107, and a cow, Bess, and a sheep whose records hold only a kind, a name, and a hearts value. The farm actions and the extra chickens hold zero. The decompilation's `src/overlay/11_GF_FARM/animals/animals.c`, `chicken.c`, `dog.c`, and `livestock.c`, and `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README. In these, the night ages an animal when its birthday's day and season match the new date, adds 1 to a nonzero days-sick count, and sets the chickens' grazing time and the cows' graze count to 0; the dog's sprite code sets the adult flags, bits 15 and 23, for any kind but 0x107; and the save code clears the extra chickens.
- **Change:** a short Python script edited card `e040-a-animals` and recomputed every checksum:
  - Joan: birthday season 1, day 5, weekday 0x7FFF; days sick at byte 0xAE 1; grazing time at byte 0xAC 7; byte 0xB2 0x5A5A; the place's first value, at byte 0x2E, 0x7FFF.
  - Chicken record 1: a copy of Joan's record named "Kk", born on day 5 of season 0, with weekday 0x7FFF.
  - Bess: area 5, birthday season 1, day 5, weekday 0x7FFF, graze count 9, and the tending sprite at byte 0xB6 5. The sheep: area 5, flags 0x10000, birthday season 0, day 5, weekday 0x7FFF, and tending sprite -1.
  - The dog: kind 0x106 and the name "Zyx".
  - Every farm action and extra chicken: each byte set from its offset, 0x40 to 0x7E, then the kind and the task number set to 0.

  The card was loaded from Diary 1. RAM was read once the house showed, and the farm status pages were read. The farmer walked outside, RAM was read again, and he slept with "Make diary entry and then sleep" and saved to Diary 2, kept as card copy `031-e040-a-animals-overnight`. The night went to "6 Fri", day 5 of season 0.
- **Results:**
  - In the house, the dog's flags were 0x80C800, from 0x4800. Farm actions 2, 3, and 5 were zero, and 0, 1, and 4 held their junk. Each extra chicken held kind 0x109, no name, and no junk.
  - The first status page listed "Zyx" under the farm's animals. The chicken list showed Joan's birthday with a blue-framed season icon and Kk's with a pink-framed one, each "/ 5 Age 1", and the cow list Bess's with Joan's icon.
  - Outside, Bess's tending sprite was -1, and her kind 0x160, a calf; the sheep's kind was 0x164, a lamb. Kk's first place value went from 110 to 28, 31, and 14 as she walked; Joan's stayed 0x7FFF.
  - Diary 2: Kk's and the sheep's years grew to 2; Joan's and Bess's stayed 1. Every weekday held 0x7FFF. Joan's days sick were 2, her grazing time 0, and byte 0xB2 0x5A5A. Bess's graze count was 0. The dog kept kind 0x106 and "Zyx". The extra chickens were zero, and farm actions 0, 1, and 4 still held their junk.
- **Conclusion:** the birthday's season picks the list's icon and, with the day, the night the animal ages (status: verified). The game keeps the weekday and byte 0xB2 of a chicken record without reading them, and adds 1 to a nonzero days-sick count each night (status: verified). The dog's kind 0x106 is the adult dog, and its name is the one the status page lists (status: verified). The game doesn't load the extra chickens, and the save writes zero there (status: verified). It clears a farm action slot only when it uses it; a free slot keeps what the save held (status: verified for free slots). The night sets the grazing time and the graze count to 0, the game resets an unused tending sprite to -1, and a lamb's kind, like a calf's, follows its growth days; what the grazing counts and the tending do while the game runs wasn't tested.

## E039: Load saves with markers in the animals' and harvest sprites' live state

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` and of E019's edited card `e019-cow-sheep-horse` in slot 1, "5 Thu" of Spring at 6:00. In card copy 010, Joan the chicken is in area 4, the coop, the dog in area 1, the farm, and the seven harvest sprites in area 0x28, their home; E019's cow, sheep, and horse records hold only a kind, a name, and a hearts value, with area 0. The decompilation's `src/include/actor.h`, `src/overlay/11_GF_FARM/animals/animals.c`, `chicken.c`, `dog.c`, `horse.c`, and `livestock.c`, and `people/harvest_sprites.c`, read verbatim at the commit cited in the README. In these, each kind of record picks its task handler from a table of 14 to 21 entries by its task number at byte 0x26, its interrupt time at byte 0x2C counts up each frame, and the sprite block at byte 0x78 is bound to the record's sprite file when its scene loads.
- **Change:** a short Python script edited cards from those two and recomputed every checksum. It numbered the records n: Joan 0, the dog 1, the sprites 2 to 8, and the cow, the sheep, and the horse 9 to 11.
  - `e039-a-live-markers`: in Joan's, the dog's, and the sprites' records, the wait timer at byte 0x18 set to 0x100 + n, the facing at 0x22 turned by 2, the action at 0x24 to 0x20 + n, the task number at 0x26 to 0x30 + n, the task step at 0x28 to 0x40 + n, the task time at 0x2A to 0x50 + n, the interrupt time at 0x2C to 0x60 + n, and bytes 0x32 to 0x5A00 + n. The position at 0x38 set to X −1000 − 10n, height 0, Z 1000 + 10n; the speed at 0x48 to 3, 0, 5; the destination at 0x58 to −2000 − n, 0, 2000 + n; and the target at 0x68 to −3000 − n, 0, 3000 + n. Each vector's fourth value set to 0x5A5A0000 + n, plus 0x100, 0x200, or 0x300 for the speed, the destination, and the target.
  - `e039-c-animal-scalars`, `e039-d-animal-vectors`, `e039-e-sprite-scalars`, and `e039-f-sprite-vectors`: card A's values for bytes 0x18 to 0x33, or for the four vectors, in Joan's and the dog's records, or in the sprites'.
  - `e039-g-live-markers`: card A, with every task number left as saved.
  - `e039-b-sprite-junk`: in the same records, the 0x30-byte sprite block set to the 2-byte values 0x5000 + 0x100n + k for k from 0 to 23, so that no 4-byte word is a RAM address, and the cue at 0xA8 to 0x70 + n and 0x7100 + n.
  - `e039-h-livestock-markers`: E019's card with the cow's and the sheep's areas set to 5, the barn in the decompilation, the horse's to 1, and card G's values in all three records.

  Each card was loaded from Diary 1. RAM was read once the house showed, about 1,300 frames after the load, and again after the farmer walked outside. On cards B, G, and H, he slept with "Make diary entry and then sleep" and saved to Diary 2, kept as card copies `029-e039-b-sprite-junk-overnight`, `028-e039-g-live-markers-overnight`, and `030-e039-h-livestock-markers-overnight`. Then, in the game that card B's save left running, a script wrote area 1 into Chef's record in RAM, and then Chef's position, X −4300, Z 3750, next to the farmer.
- **Results:**
  - On every card, RAM held every edited value right after the load.
  - Cards A and C stopped on "Now Loading": the game's frame count stayed at 95,559, and the emulator stopped counting frames, about 1,000 frames after the load. Cards B and D to H, and an unedited copy of card copy 010, reached the house. Card A was tried three times.
  - In the house, on card G, Joan's and the dog's action, task step, task time, and interrupt time had changed, and the interrupt times went on counting up; the horse's did too on card H. The cow's and the sheep's held their values until the farmer was outside. Every sprite stood at its saved position and facing from card copy 010, whatever the card held, and kept the rest of its values until the farmer was outside; then its action and speed became 0, and its task step, task time, and interrupt time changed.
  - Outside, the dog walked from its loaded position, X −1010, Z 1010, and the cow and the sheep from theirs. The cow's and the horse's wait timers counted down to 0; the dog's, the sheep's, and the sprites' kept their values. The horse's target became X −1110, Z 710, 400 units from its position. The game set the cow's and the sheep's kind to 0x160, a calf: both records hold growth days 0, and the sheep's flags lack bit 16.
  - Diary 2 of card G: the night moved Joan to X −760, Z −600 and the dog to X −1800, Z 3100, and rewrote Joan's facing, action, task values, interrupt time, and speed, −6, 0, 0, and her wait timer to 249. The sprites held their saved positions and facings, task step and time 0, and new interrupt times. Diary 2 of card H: the cow at X 1980, Z −1268, the sheep at X 1980, Z −668, and the horse at X 5000, Z 2700, with speed 0, 0, −12.
  - In both diaries, every record kept its markers in bytes 0x32, the destination, and the fourth value of every vector. The target kept its marker in every record but the horse's.
  - Card B: by the time the house showed, the dog's sprite block held RAM addresses again and Joan's and the dog's cues were −1 and 0. Outside, the cow's, the sheep's, and the horse's sprite blocks on card H held RAM addresses, from blocks of zero. Joan's junk block lasted the day, and Diary 2 holds the block of card copy 010. The sprites' junk blocks and cues lasted the day and the night, and Diary 2 holds them. Once Chef had area 1, its kind became 0x176, its sprite block held RAM addresses, and it was drawn next to the farmer, with no cue drawn. Its cue kept id 0x72, and the phase counted down from 0x7102.
  - Diary 2 holds 0 in the 4 bytes at byte 0x8C of Joan's, the cow's, the sheep's, and the horse's records, not the RAM address that they held outside.
- **Conclusion:** the game loads every field of the actor head as saved (status: verified). It reads the task number at once, as the index of a table: 0x30 and 0x31 in a chicken's and the dog's records stopped the game, and the sprites' 0x32 to 0x38 didn't while they stayed home. The record's task code rewrites the action, the task step, the task time, the interrupt time, the speed, the facing, and the wait timer as the record moves. The game puts a sprite at home back at its own spot and facing. The night moves every animal to a fixed spot. The game rebuilds the sprite block when it draws the record and the cue when the task restarts, and keeps a loaded block or cue until then. Bytes 0x32, the destination, and the vectors' fourth values are loaded and saved unchanged; the target is rewritten only when the record walks (status: verified for the chicken, a cow, a sheep, the dog, the horse, and the harvest sprites). A cow at growth day 0 gets the calf's kind outdoors, and so does a sheep without flag bit 16 (status: verified).

## E038: Load a save with junk in the harvest sprites' kind and birthday

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with a copy of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring at 6:00. Its seven sprite records hold kind 0, birthday 0, 0, 1, 1, and area 0x28. The decompilation's `src/overlay/11_GF_FARM/people/harvest_sprites.c` and `world/scene.h`, read verbatim at the commit cited in the README, and a code search of the repository for `actor.date`. In these, area 0x28 is the sprites' home; each frame, a sprite in the farmer's area gets kind 0x176, `ITEM_HARVEST_SPRITE`; the sprite's start sets its birthday to the day's date; and only the animals' code and a debug menu for the dog and the horse read an actor's birthday.
- **Change:** a short Python script set every sprite's kind, at byte 0, and its four birthday fields, at byte 0x1A, to 0x7FFF on card `e037-c-sprite-junk`, and recomputed every checksum. The card was loaded from Diary 1. The farmer walked outside, and a script wrote area 1, the farm, into Chef's record in RAM at 0x8007A668, then wrote 0x28 back about 120 frames later. The farmer slept and saved to Diary 2. The card was kept as card copy `027-e037-c-sprite-junk-overnight`.
- **Results:**
  - After the load, RAM held 0x7FFF in every sprite's kind and birthday. Outside, Chef's kind still held 0x7FFF until its area was set to 1, and 0x176 right after.
  - The game ran through the day and the night as usual. Diary 2 holds kind 0x176 for Chef, and 0x7FFF for the other kinds and every birthday field.
- **Conclusion:** the game writes a sprite's kind, 0x176, while the sprite shares the farmer's area, and keeps a loaded kind until then; it doesn't read a sprite's birthday (status: verified).

## E037: Load saves with junk padding, edited harvest sprites, and grass shapes

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1, "5 Thu" of Spring at 6:00. The decompilation's `src/overlay/11_GF_FARM/people/harvest_sprites.c` and `harvest_sprites.h`, `field/field.c` and `field.h`, and `menu/status_pages.c`, read verbatim at the commit cited in the README. In these, the "Help" page draws each sprite's name, hearts, job icon from flag bits 0 to 2, and job days; a grown grass tile, value 0x36, draws one of 8 looks picked by the low 4 bits of its growth flags; and the code tests only those bits and bit 15.
- **Change:** a short Python script edited two cards and recomputed every checksum:
  - `e037-padding-sprites`: every padding byte, at image offsets 0x213A, 0x60D4 to 0x61FF, and 0x6378 to 0x7C83, set to a nonzero value from its offset, and the last byte to 0x5A. Chef's name set to "Zyx", Nappy's flags at byte 0xB8 to 0x02 with job days at byte 0xB4 of 5, Timid's to 0x24 with 12, and Hoggy's to 0x01 with 3.
  - `e037-b-grass`: field row 1, columns 0 to 11, set to grown grass, value 0x36 on ground 0x167 at stage 3, with growth flags 0 to 7, then 0x7FF0, 0x7FF1, 0x0FF2, and 0x00F3.

  Each card was loaded from Diary 1. On card A, RAM was searched for the junk, the "Help" page was read, and the farmer slept and saved to Diary 2. On card B, the farmer looked at row 1 from X −2455, Z 342. Then a script wrote all 12 tiles' growth flags in RAM, first 0 and then 0x7FF0, and each time the farmer went into the house and back to the same spot, so the field was drawn again. Then he slept and saved to Diary 2. The cards were kept as card copies `025-e037-padding-sprites-overnight` and `026-e037-b-grass-overnight`.
- **Results:**
  - Card A loaded with no damage message. After the load, no 16-byte run of the junk was anywhere in RAM. Diary 2 holds zero in all 6,714 padding bytes, and 0xCB in the last byte.
  - The "Help" page showed "Zyx", then Nappy with a watering can and "5 Days left", Timid with an animal icon and "12 Days left", and Hoggy with a sickle and "3 Days left". In Diary 2, Nappy's and Hoggy's days were 4 and 2, and their hearts 48, from 50. Timid's were 12 and 50.
  - Every sprite record in card A's saves holds kind 0.
  - With the flags as built, the grass tiles joined their neighbours in several shapes. With all flags 0, each tile drew as a separate rounded square. With all flags 0x7FF0, the view matched the one with 0. Diary 2 holds 0x7FF0 in all 12 tiles, which stayed grass at stage 3.
- **Conclusion:** the game ignores the padding and the last byte on load, and writes zero padding and a new last byte on save (status: verified). The low 4 bits of a tile's growth flags pick grown grass's look; bits 4 to 14 change nothing drawn, and the night keeps them (status: verified). The sprites' name, job bits 0 to 2, and job days are what the "Help" page shows, and a night of work counts the days down (status: verified). The sprites' kind and birthday stay hypothesized.

## E036: Read the medals, the shipped value, and the past ledgers past 3 bytes

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of E035's edited card `e035-b-medals`, "18 Wed" of Spring with 100,000 medals, and of E030's `e030-status`, at 4:30 PM on "5 Thu". The decompilation's `src/overlay/17_GF_MG1/mg1.c` and `src/overlay/11_GF_FARM/menu/status_pages.c`, read verbatim at the commit cited in the README. In these, the race's bets board draws the medals from the player record, and the earnings page draws this month's accounts capped at 9,999,999 and labels each past season from its earnings and expenses, against 2,000 and 5,000.
- **Change:** no card was edited. A script wrote test values into RAM through `ReduxClient.write_ram` while each screen was open:
  - On the medals card, the farmer walked to Rose Square at 8:30 AM, where the Mayor said to come back later and walked him out. He waited outside until 11:20 AM, went back in, went round the square's north side, and talked to the seller at the counter, standing at about X −2458, Z 2324 facing Up. The race began. While its bets board showed, the medals at RAM address 0x80071A60 were set to 70,000, then 0x01000000, then 65,536. After the races, at 5:30 PM, a script meant to set the clock to 16:50 wrote it at 0x80070CF4, 4 bytes before the hour, over the date; that run's later readings aren't used.
  - On E030's card, after the load, the money at 0x80071A5C was set to 0, the shipped value at 0x800711F8 to 0x01011170 (16,847,216), and the three past seasons at 0x80071204 to earnings 0x01000000 with expenses 0, earnings 65,536 with expenses 0, and earnings 3,000 with expenses 0x01000000. The earnings page was read. The farmer walked outside and waited until after 5:00 PM.

  The game wasn't saved.
- **Results:**
  - The bets board showed "You have 99999 medals" while RAM held 100,000, then 70,000, 99,999 for 0x01000000, and 65,536.
  - The earnings page labeled the three past seasons "Hard worker", "Hard worker", and "Spend too much!". Under a 3-byte read the first would have had no label; under a 2-byte read the second would have had none, and under a 3-byte read the third would have read "Hard worker".
  - At 5:00 PM the shipper said "Wow, you've got a lot here today." RAM then held money 9,999,999, the shipped value 0, and this month's earnings 16,847,216. The earnings page showed "+ 9999999G".
- **Conclusion:** the game reads all 4 bytes of the medals, the shipped value, this month's earnings, and the past seasons' earnings and expenses (status: verified). The bets board shows at most 99,999 medals and the earnings page at most 9,999,999, but neither caps the stored value.

## E035: Test the sizes, the affection thresholds, and the name codes

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` and of E020's and E034's edited cards in slot 1. The decompilation's `src/main/ui/name_entry.c`, `src/main/text/text.h`, `src/overlay/11_GF_FARM/menu/status_pages.c`, and `src/overlay/11_GF_FARM/people/player.h`, read verbatim at the commit cited in the README. In these, the name screen's letter grid gives codes from 0x00, 0x20, and 0x40, its symbol grid 28 codes, and its space key 0xFFD; the status pages draw a hearts value divided by 25; and the medals are a signed 4-byte value.
- **Change:** a short Python script edited three cards and recomputed every checksum:
  - `e035-sizes`: this month's earnings at image offset 0x285C set to 100,000 and expenses to 70,000, Joan's hearts, at image offset 0x16, and Chef's, at 0x59D6, to 300 each as 2-byte values, and the child named, as in E032.
  - `e035-b-medals`: E020's card A, "18 Wed", with the medals at image offset 0x30C0 set to 100,000.
  - Card C was E034's `e034-c-event-8-done`, at 10:00 AM on "5 Thu".

  Card A was loaded from Diary 1 and the farm status pages were read. Then a script wrote three names at a time into RAM, the farm's name at 0x80070D18, the player's at 0x80071A00, and the child's at 0x8007AFBC, and the first status page was read after each. On card B, the farmer walked to Rose Square for the horse race. On card C, he walked into the Poultry Farm's house, where Popuri stood at X 1390, Z −1024, and talked to her facing Up 12 times, with her affection, at RAM address 0x800786B4, written before each talk. The game wasn't saved.
- **Results:**
  - The earnings page showed "+ 100000G" and "- 70000G". The chicken page showed Joan with 12 hearts, and the "Help" page showed Chef with 12 hearts, against 2 for the other sprites.
  - The names showed codes 0x40 to 0x49 as the digits 0 to 9, and drew the symbols that the save layout's Names section lists. Codes 0x1A to 0x1D, 0x3A to 0x3D, and 0x4A to 0x4F drew nothing.
  - Popuri's heart was black at 4,999 and purple at 5,000, purple at 19,999 and blue at 20,000, blue at 29,999 and green at 30,000, green at 39,999 and yellow at 40,000, yellow at 49,999 and orange at 50,000, and orange at 59,999 and red at 60,000. Talking didn't change her affection.
  - On card B, RAM held 100,000 medals after the load. At Rose Square, an event ran, with flags 0x03, 0x05, and 0xB0 set, and the farmer, among the crowd and the fences, didn't reach the Mayor's counter, so the medals weren't shown.
- **Conclusion:** the game reads at least 3 bytes of the earnings and expenses, and both bytes of a hearts value (status: verified). The affection thresholds are exactly 5,000, 20,000, 30,000, 40,000, 50,000, and 60,000 (status: verified on Popuri). The codes listed are the name characters shown (status: verified). The medals' size stays hypothesized. Flag 0xB0 is set during more than one event.

## E034: Clear and set the done flags of events

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1: "5 Thu" of Spring in the first year, 6:00 AM, rain, and event flags 0x107 and 0x1C1 set besides the date and weather flags. The decompilation's `src/main/game/event_flags.h`, and `src/overlay/11_GF_FARM/event/event_script.c` and `event_script.h`, read verbatim at the commit cited in the README. In these, the game has 451 event scripts, and starting event `n` sets flag 0xFB + `n`, its done flag, unless the request says not to. The trigger table that says where and when each event plays is data on the disc, not code, so the decompilation doesn't say which event is which.
- **Change:** a short Python script edited three cards and recomputed every checksum:
  - `e034-done-flags`: flags 0x107 and 0x1C1 cleared.
  - `e034-b-ten-am`: the clock set to 10:00 AM, with 4 hours since 6:00 and 600 minutes since midnight, today's and tomorrow's weather to sunny, and the weather flags to match.
  - `e034-c-event-8-done`: as card B, with flag 0x103 set.

  A script read the 0x94 bytes of the flags from RAM address 0x8006C870 at each step. Card A was loaded from Diary 1, the farmer went outdoors and back, slept with "Make diary entry and then sleep", and the game saved to Diary 2, kept as card copy `024-e034-done-flags-overnight`. On cards B and C, loaded from Diary 1, the farmer left the farm by its north edge, at X −3562, walked right along the road, and entered the Poultry Farm at X −2610, Z 4040. On card C, flag 0x103 was then cleared in RAM, and the farmer left the Poultry Farm and entered it again.
- **Results:**
  - Card A: neither flag came back after the load, outdoors, or after the night, and both diaries hold them clear. No event played. The night changed only the weekday and day flags.
  - Card B: entering the Poultry Farm at about 11:20 AM played an event in which Popuri says "Oh. I hate you Rick!!". While it ran, RAM held flags 0x02, 0x03, 0x05, 0xB0, and 0x103 set. After it, 0x103 and 0x02 stayed set, and 0x03, 0x05, and 0xB0 were clear. At noon, flag 0x3F was set.
  - Card C: entering the Poultry Farm at 12:10 PM played no event, and nobody stood where Popuri had. After 0x103 was cleared in RAM, entering again at 12:20 PM played the same event, and set 0x103 again.
- **Conclusion:** flags 0xFB to 0x2BD are the done flags of the game's 451 events: event `n` sets flag 0xFB + `n` when it starts, the game saves it, and a set done flag stops the event from playing again. Status: verified for event 8, the Poultry Farm event of Popuri and Rick, flag 0x103. Flags 0x107 and 0x1C1 are the done flags of events 12 and 198, which played before the first saves were made, and 0x129 and 0x22D, which E021 saw set after a load or a night, are those of events 46 and 306; which events these are is unknown. Flags 0x02, 0x03, and 0x05 are set while an event runs, and 0x3F from noon (status: verified in RAM).

## E033: Load a save with its unread tables junked

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with a copy of card copy `010-bought-chicken-saved` in slot 1: the frame count 95,546, the four table addresses at image offset 0x2274 0x8004B1A4, 0x80049B1C, 0x8004AFBC, and 0x8004B044, and the runs table at image offset 0x594C as in every save seen. The decompilation's `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README. In it, the save code writes the frame count, the four table addresses, and the runs table, and the load code restores the frame count but not the other two.
- **Change:** a short Python script set the frame count at image offset 0x2264 to 1,000,000, the four table addresses to 0x11111111, 0x22222222, 0x33333333, and 0x44444444, and the runs table's 0x74 bytes to 0, and recomputed every checksum: card `e033-unread`. The save was loaded from Diary 1, RAM was read, the farmer slept with "Make diary entry and then sleep", and the game saved to Diary 2, kept as card copy `023-e033-unread-overnight`.
- **Results:**
  - The farm loaded and played normally. Soon after the load, RAM address 0x8006C840 held 1,000,073, and the runs table's first entry, at RAM address 0x8007A5C4, held 0x8004ED04, its usual value, not 0.
  - Diary 2 holds the frame count 1,001,406, the four usual table addresses, and the runs table exactly as in `010-bought-chicken-saved`.
- **Conclusion:** the game loads the frame count and counts on from it (status: verified). It saves the four table addresses and the runs table but doesn't load them, so their values in a save don't matter to the game (status: verified).

## E032: Load a save with the options, a wife, and a child edited, and test the day counters

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1: the options at image offset 0x608C 0, 1, 1, and 1, the wife index -1, no child, and nine running day counters, each counter before them 0xFF. The decompilation's `src/overlay/11_GF_FARM/menu/options_menu.c`, `people/family.c` and `family.h`, `event/event_request.c`, `menu/status_pages.c`, and `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README. In these, the Configuration page dims every setting but the current one, the first farm status page shows the wife's name and portrait from the wife index and the child's name when the child is named, and each night adds 1 to every day counter that isn't 0xFF, up to 120.
- **Change:** a short Python script edited two cards and recomputed every checksum:
  - `e032-options-family`: the options set to 2, 0, 0, and 0, the wife index at image offset 0x6336 to 0 and the wife's villager index to 3, Karen, and, at 0x6340, the child named flag to 1 and the child's name to "Zz".
  - `e032-b-counters`: day counter 6, image offset 0x6206, set to 120, counter 12, 0x620C, to 119, the first counter of the second bank, 0x6280, to 5, and today's and tomorrow's weather to sunny.

  Each card was loaded from Diary 1. On card A, the first farm status page was read, and the farmer opened the menu of the bookshelf at X −860, Z 1135, facing Up, and its Configuration page, and closed it without a change. On each card, the farmer slept with "Make diary entry and then sleep", and the game saved to Diary 2, kept as card copies `021-e032-options-family-overnight` and `022-e032-b-counters-overnight`.
- **Results:**
  - Card A: the status page listed "Karen" with her portrait under the player, and "Zz" below her. The Configuration page showed "Type 3", "OFF", "Mono", and, for "Show clock", "No" undimmed. RAM from address 0x8007AD04 held 2, 0, 0, and 0. Diary 2 holds the same options and family values.
  - Card A's night added 1 to each of the nine running counters and left the others at 0xFF.
  - Card B's Diary 2 holds counter 6 at 120, counter 12 at 120, and the second bank's first counter at 6.
- **Conclusion:** the four settings are, in order, "Move main character", 0 to 2 for Type 1 to Type 3, the vibration, stereo or mono, and "Show clock", which the decompilation calls the status latch. The game loads them, and the night keeps them (status: verified). The wife index picks the wife the status page shows, and the child's named flag and name give the child's entry (status: verified). Each night adds 1 to every day counter that isn't 0xFF, up to 120, in both banks on a sunny day (status: verified).

## E031: Load a larger house without its flag, and fill a coop feed bin

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1: "5 Thu" of Spring in the first year, house level 0, event flag 0x3B clear, the kitchen utensils 0, every feed bin 0, and Joan, a chicken in the coop, with hearts 0. The decompilation's `src/overlay/11_GF_FARM/menu/house.c`, `animals/chicken.c` and `livestock.c`, and `estate.c`, read verbatim at the commit cited in the README. In these, the house's scene is picked from the house level, the cooking screen shows the owned utensils, and each night every chicken in the coop that wasn't fed that day eats from the first nonzero coop feed bin.
- **Change:** a short Python script edited two cards and recomputed every checksum:
  - `e031-house-bins`: the house level at image offset 0x2366 set to 1, leaving flag 0x3B clear, the utensils at 0x2364 set to 0x55, Joan's hearts to 100, and coop feed bin 9, image offset 0x2977, to 1.
  - `e031-b-bin`: only Joan's hearts at 100 and coop feed bin 9 at 1.

  Card A was loaded from Diary 1, and the farmer pressed X facing Up at points along the kitchen's wall from X −1505 to −726, at Z 996; he couldn't pass X −1505. Card B was loaded from Diary 1, the farmer slept with "Make diary entry and then sleep", and the game saved to Diary 2, kept as card copy `020-e031-b-bin-overnight`.
- **Bytes changed:** compared with `010-bought-chicken-saved`, `compare-saves` counts 9 bytes in 9 runs for card A, and 6 for card B's Diary 1: the edits and the checksums. Card B's two diaries differ in 476 bytes in 98 runs. Results:
  - Card A loaded into the larger house, with a dining table, a kitchen, and a refrigerator, and the farmer at X 791, Z 258. X at X −1300 and −1505 opened the refrigerator, whose screen showed the rucksack's 2 item slots. Nothing else along the wall answered X, so the cooking screen, and the utensils, weren't seen.
  - Card B's Diary 2 holds Joan's hearts at 110 and her flags with bit 4, fed yesterday, set, and every coop feed bin 0.
- **Conclusion:** the game picks the house from the house level, whatever event flag 0x3B holds, and puts the farmer at that house's wake spot (status: verified for level 1). A coop feed bin holds feed when it isn't 0: the night fed Joan from bin 9, the last, adding 10 to her hearts and setting bit 4 as the decompilation's chicken code does, and cleared the bins (status: verified). The utensils stay hypothesized.

## E030: Load a save with the status pages' fields, the clock, and the position edited

- **Date:** 2026-12-09
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1: "5 Thu" of Spring in the first year at 6:00, 3,500G, this month's expenses 1,700, the farmer at X −90, Z 541 facing 0, and every other field below 0. Every save the game made so far holds 6:00 and this position. The decompilation's `src/overlay/11_GF_FARM/menu/status_pages.c`, `estate.c` and `estate.h`, `people/player.h` and `villager.c`, `world/clock.c` and `clock_events.c`, and `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README. In these, the first farm status page shows the farm's and the player's names, the power berries, a score from the building levels, the count of recipe records, the discard count, and a mark for each of six estate flags; the earnings page labels four seasons; the shipper pays the shipped value at 5:00 PM; and the load copies the clock and the player region as they are.
- **Change:** a short Python script edited one card, `e030-status`, and recomputed every checksum:
  - The clock at image offset 0x2358 set to 16:30, with 10 hours and 30 minutes since 6:00 and 990 minutes since midnight.
  - The estate: the discard count at 0x2365 to 7, the barn's and the coop's levels to 1, the farm's name to "Asdf", estate flag bits 2 and 7, the shipped value at 0x2858 to 1,234, the three past seasons at 0x2864 to earnings 6,000, 3,000, and 100 with expenses 1,000, 6,000, and 3,000, the power berries at 0x291C to 3, and the IDs of recipe records 0, 9, and 79 to 1, 2, and 3.
  - The player: the name to "Qwer", the rucksack level at 0x307E to 1, the facing at 0x3098 to 2, and the position at 0x3160 to X 300, Z −300.

  The card was loaded from Diary 1. The farm status pages were read with Start and Right, and the toolbox at the chest with X. The farmer walked outside and waited until after 5:00 PM, went back in, slept with "Make diary entry and then sleep", and the game saved to Diary 2. The card was kept as card copy `019-e030-status-overnight`.
- **Bytes changed:** compared with `010-bought-chicken-saved`, `compare-saves` counts 67 bytes in 42 runs for Diary 1. The two diaries differ in 528 bytes in 124 runs. Results:
  - About 900 frames after the load, RAM held the edited position, X 300, Z −300; 300 frames later, the farmer stood at X −90, Z 541. RAM held the facing 2, and the clock 16:30. The clock showed "PM 4:30", and the farmer said "I overslept...". The clock didn't move while the farmer was indoors.
  - The first farm status page showed "Asdf Farm" as its title, "Qwer", three red berries, 40% beside the house, "3P" beside the book, 7 on the fifth row of its list, and two fish marks at the bottom.
  - The earnings page showed this month's accounts as + 0G and − 1700G, and four rows: under the spring icon "Try harder!", then under winter "Hard worker", under fall "Spend too much!", and under summer "Play too much!?". These are the labels that `status_pages.c` picks for each row's earnings and expenses, against 2,000 and 5,000.
  - The toolbox screen showed 4 empty tool slots beside the held tool, where E026 saw 2 at rucksack level 0.
  - At 5:00 PM the shipper said "I'll take the produce that's in the bin." Then RAM held money 4,734, the shipped value 0, and this month's earnings 1,234.
  - Diary 2 holds the next day, 6:00 with 0 hours and minutes since 6:00 and 360 minutes since midnight, the facing 0, the position X −90, Z 541, money 4,734, earnings 1,234, the shipped value 0, and `slept_at` 1,062, from 695. Every other edited field holds the edited value.
- **Conclusion:** the game loads and shows these fields (status: verified): the hour and minute; the discard count; the barn's and the coop's levels, which add 20% each to the page's building score; the farm's name; estate flag bits 2 and 7, which each add a mark; the shipped value, which the shipper adds to the money and the earnings at 5:00 PM; this month's expenses and the three past seasons, the last first; the power berries; the recipe records' IDs, over all 80 records; the player's name; the rucksack level, at 2 << level tool slots; and the facing. The game doesn't keep the saved position: it moves the farmer to the house's wake spot after a load, and the night writes the wake spot and facing 0 into every save it makes (status: verified). Which of the clock's three counts after the minute the game reads, and what `slept_at` counts, stay hypothesized.

## E029: Sleep one night on a field of test tiles

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1: "5 Thu" of Spring in the first year, with today's and tomorrow's weather 1 and the greenhouse level 0. Its field holds untilled soil, stones, branches, weeds, and 2-by-2 stones, rocks, and stumps, and no crop. The decompilation's `src/overlay/11_GF_FARM/field/field.c`, `field.h`, `greenhouse.c`, and `greenhouse.h`, `world/clock_events.c` and `weather.c`, `src/include/items.h`, and `src/main/game/farm_tables.c` and `farm_tables.h`, read verbatim at the commit cited in the README. In these, each night the game grows, dries, and withers the field's crops from the tile's value, ground, and the bytes after them, with no random part except weeds on untilled, tilled, and watered tiles, and the next morning's rain waters the field.
- **Change:** a short Python script wrote 8-byte tiles, value, ground, stage, days, and flags, into field row 1, columns 0 to 11, and greenhouse tiles 0, 8, and 48, set the greenhouse level at image offset 0x236C to 1 and today's weather to 0, and recomputed every checksum. Two cards differ only in tomorrow's weather: `e029-a-sunny` sets it to 0, and `e029-b-rain` to 1. The tiles, with the ground 0x16B, watered and sown, unless given:
  - Columns 0 to 4, turnip seeds, 0x22: stage 0 with 1 day; stage 0 with 0 days; stage 0 with 1 day on ground 0x16A, sown and dry; stage 1 with 1 day; and stage 0 with 0 days and flag bit 15.
  - Column 5 cucumber seeds, 0x24, stage 3 on ground 0x168, tilled. Column 6 tomato seeds, 0x27, stage 1. Column 7 tilled soil, 0x168 in both fields, and column 8 watered soil, 0x169. Column 9 potato seeds, 0x23, stage 0 with 2 days. Column 10 cabbage seeds, 0x26, stage 2 with 4 days. Column 11 strawberry seeds, 0x25, stage 3 on ground 0x168.
  - Greenhouse tiles 0, 8, and 48: turnip seeds as in columns 0, 1, and 2.

  Each card was loaded from Diary 1. The farmer walked out of the farmhouse to X −2209 above column 5, at Z 1285 on card A and 1326 on card B, faced Down, and picked the cucumber with X. He put it away with R2, went back in, slept with "Make diary entry and then sleep", and the game saved to Diary 2. The cards were kept as card copies `017-e029-a-overnight` and `018-e029-b-overnight`. On card A, screenshots of row 1 were taken from X −3398 and −1799, Z 1777, before the cucumber was picked.
- **Bytes changed:** compared with `010-bought-chicken-saved`, `compare-saves` counts 66 bytes in 37 runs for card A's Diary 1, and the two cards' Diary 1 saves differ in 4 bytes: tomorrow's weather and three checksums. Their Diary 2 saves differ in 138 bytes in 105 runs. Results:
  - After each load, RAM held the 15 tiles as written, at 0x80071DFC + 8 × tile for the field and 0x80074124 + 8 × tile for the greenhouse.
  - On screen, row 1 ran in a line from the farmhouse's corner of the field, in column order: soil with seeds for columns 0 to 2 and 4, a sprout for column 3, a cucumber vine for column 5, soil with seeds for column 6, plain tilled soil and darker watered soil for columns 7 and 8, soil with seeds for column 9, a cabbage head for column 10, and a strawberry plant with red berries for column 11. Rows 0 and 2 showed stones, weeds, and branches where the save holds 0x3A, 0x40, and 0x3E.
  - Picking the cucumber put item 0x43, a cucumber, in the farmer's hands, and left column 5 at stage 3 → 1 with flag bit 15 set, its value and ground unchanged. A first X, from Z 1367, did nothing.
  - Both games woke on "6 Fri". Each Diary 2 holds, for the test tiles, as value, ground, stage, days, and flags:

    | Tile | Card A, sunny | Card B, rain |
    | --- | --- | --- |
    | Column 0 | 0x22, 0x168, 1, 0, 0 | 0x22, 0x169, 1, 0, 0 |
    | Column 1 | 0x22, 0x16A, 0, 1, 0 | 0x22, 0x16B, 0, 1, 0 |
    | Column 2 | 0x22, 0x16A, 0, 1, 0, unchanged | 0x22, 0x16B, 0, 1, 0 |
    | Column 3 | 0x22, 0x168, 2, 0, 0 | 0x22, 0x169, 2, 0, 0 |
    | Column 4 | 0x22, 0x16A, 0, 0, 0 | 0x22, 0x16B, 0, 0, 0 |
    | Column 5 | 0x24, 0x168, 1, 0, 0x8000 | 0x24, 0x169, 1, 0, 0x8000 |
    | Column 6 | 0x168, 0x168, 0, 0, 0 | 0x168, 0x169, 0, 0, 0 |
    | Column 7 | 0x168, 0x168, unchanged | 0x168, 0x169 |
    | Column 8 | 0x168, 0x168 | 0x168, 0x169 |
    | Column 9 | 0x23, 0x168, 1, 0, 0 | 0x23, 0x169, 1, 0, 0 |
    | Column 10 | 0x26, 0x168, 3, 0, 0 | 0x26, 0x169, 3, 0, 0 |
    | Column 11 | 0x25, 0x168, 3, 0, 0, unchanged | 0x25, 0x169, 3, 0, 0 |
    | Greenhouse 0 | 0x22, 0x168, 1, 0, 0 | The same |
    | Greenhouse 8 | 0x22, 0x16A, 0, 1, 0 | The same |
    | Greenhouse 48 | 0x22, 0x16A, 0, 1, 0, unchanged | The same |

  - Card A's weather became 0 today and 0 tomorrow; card B's 1 today and 0 tomorrow. On each card, 7 other field tiles changed, each from untilled soil, 0x167, to weeds, 0x40, with the ground 0x167, at different tiles on the two cards. No other greenhouse tile changed.
  - Every value in the table is the one that the decompilation's night code gives, with the crops' days from its crop table, followed on card B by the rain's watering.
- **Conclusion:** the field and greenhouse tiles are 8-byte records, and the game reads and updates each of their fields (status: verified, for the tiles and values tested):
  - Bytes 0 and 1 are what the tile holds: a crop as its seed's item ID, or soil as 0x168 or 0x169, which the night dries. Byte 2 is the ground, 0x168 to 0x16B, which the night dries and the rain waters. Byte 4 is the crop's stage, and byte 5 its days watered at that stage, which the decompilation's type names unused. Bit 15 of the flags at byte 6 skips one day, and a picked crop that regrows sets it.
  - A crop on watered ground counts a day, and moves on a stage with its days back at 0 and its ground tilled once it has the crop table's days for the stage: 2 for a turnip's stages 0 and 1, 3 for a potato's stage 0, and 5 for a cabbage's stage 2. A tomato, a summer crop, withers to tilled soil in spring. The grown stages are 2 for a turnip and 3 for a cucumber, a strawberry, and a cabbage, and a picked cucumber regrows from stage 1.
  - Tomorrow's weather becomes today's overnight, and a morning with weather 1, rain, waters every tilled and sown tile of the field, not of the greenhouse.
  - Tile 45r + c of the field is row r, column c, at X −4200 + 400c, Z 1400 − 400r: the screen showed row 1 in column order, rows 0 and 2 beside it, and X picked column 5 from above it. Values 0x3A, 0x40, and 0x3E are a stone, weeds, and a branch.
  - The greenhouse at level 1 grows its crops as the field does. Where tiles 0, 8, and 48 are in the greenhouse wasn't seen, so the greenhouse's layout stays hypothesized, and so do the 2-by-2 objects, grass, lumber, and the winter rules.

## E028: Sleep one night with animals whose every counter is set

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1: "5 Thu" of Spring in the first year, with today's and tomorrow's weather 1, one chicken, Joan, the dog, Bob, and no cow, sheep, horse, or fish. The decompilation's `src/include/actor.h` and `items.h`, `src/overlay/11_GF_FARM/animals/` (`animals.c`, `chicken.c`, `livestock.c`, `dog.c`, `horse.c`, and their headers), `field/pond.c` and `pond.h`, and `menu/status_pages.c`, read verbatim at the commit cited in the README. In these, each night the game updates every animal record from its flags at byte 0x34 and the 2-byte counters after its head, and the updates have no random part when no animal is sick for 3 days or more, or old.
- **Change:** a short Python script filled records with only a kind, a name, hearts, a birthday from byte 0x1A, flags, and counters, every other byte 0, and recomputed every checksum. Two cards differ only in the daily flags: `e028-a-flags` sets fed today (bit 0), talked to today (bit 1), and trained today (bit 5) where listed, and the pond's fed value to 1; `e028-b-no-flags` leaves them clear. Each card was loaded from Diary 1, the farm status pages were read on card A, the farmer slept with "Make diary entry and then sleep", and the game saved to Diary 2. The cards were kept as card copies `015-e028-a-overnight` and `016-e028-b-overnight`.
  - Cows and sheep, records 0 to 6 from image offset 0x708, with the counters at bytes 0xAE (days sick), 0xB0 (growth days), 0xB2 (pregnancy), and 0xB4 (days since shearing): "Aa", kind 0x162, hearts 100, born on day 9, growth 28, pregnancy 5, fed; "Bb", 0x162, 100, sick 1, growth 31, pregnancy 20, talked to; "Cc", 0x160, 50, born on day 4 a year ago, growth 13, fed; "Dd", 0x161, 50, born on day 5 a year ago, growth 27, fed; "Ee", 0x164, 50, growth 13, fed, and flag bit 16; "Ff", 0x165, 60, growth 31, pregnancy 1, shearing 3, fed yesterday (bit 4), fed, and bit 16; "Kk", the same as "Ff" without pregnancy and without bit 16.
  - Chickens, records 1 to 3, with byte 0xAE days sick and byte 0xB0 the decompilation's "pregnancy": "Gg", kind 0x10A, hearts 50, 0xB0 9; "Hh", 0x109, 100, sick 1, 0xB0 5, fed; "Jj", 0x109, 100, 0xB0 12.
  - The dog's record: hearts 15, byte 0xAC 40, trained. The horse's record, image offset 0x17E8: "Ii", kind 0x15E, hearts 150, born on day 3 a year ago, byte 0xAC 50, talked to and trained.
  - The pond, image offset 0x1568: fish 0 to 2 as item 0xA3 with 9 days, 0xA2 with 19, and 0xA1 with 25.
- **Bytes changed:** compared with `010-bought-chicken-saved`, `compare-saves` counts 297 bytes in 106 runs for card A, and 288 in 97 runs for card B. Results:
  - Both cards loaded as "5 Thu". The first farm status page showed 4 beside the chicken icon, 4 beside the cow icon, 3 beside the sheep icon, and 3 beside the fish icon, and "Ii" with 6 hearts below Bob. The chicken list showed Gg and Hh with a chick icon, and Joan and Jj with a chicken icon. The cow list showed Aa and Bb with a red heart on the cow icon, Cc and Dd with a smaller cow icon, and each row "/ 9 Age 0" for Aa and Bb, "/ 4 Age 1" for Cc, and "/ 5 Age 1" for Dd. The sheep list showed Ee with a smaller icon, Ff with a red heart, and "/10 Age 0" on every row. In RAM after the load, Hh's kind was 0x10A, and the other kinds were as written.
  - Both games woke on "6 Fri". Each Diary 2 holds the date day 5, weekday 5. The two Diary 2 saves differ in 163 bytes. In both, after the night:

    | Record | Card A | Card B |
    | --- | --- | --- |
    | Aa | hearts 101, growth 29, pregnancy 6, flags 0x10 | hearts 90, growth 29, pregnancy 6, flags 0 |
    | Bb | hearts 93, sick 2, growth 31, pregnancy 0, flags 0x200 | hearts 90, the rest as card A |
    | Cc | hearts 51, growth 14, born a year ago | hearts 40, the same |
    | Dd | hearts 51, growth 28, born two years ago | hearts 40, the same |
    | Ee | hearts 51, growth 14 | hearts 40, growth 14 |
    | Ff | hearts 61, pregnancy 2, shearing 4 | hearts 50, pregnancy 2, shearing 4 |
    | Kk | hearts 61, shearing 3 | hearts 50, shearing 3 |
    | Gg | kind 0x109, hearts 50, 0xB0 10 | the same |
    | Hh | kind 0x10A, hearts 100, sick 1, 0xB0 6 | the same |
    | Jj | hearts 80, 0xB0 13 | the same |
    | Dog | hearts 10, byte 0xAC 42 | hearts 9, byte 0xAC 40 |
    | Horse | kind 0x15F, hearts 152, byte 0xAC 52, flag 0x8000 set | kind 0x15F, hearts 149, byte 0xAC 50, flag 0x8000 set |
    | Pond | 0xA2 with 10 days, 0xA1 with 20, 0xA1 with 26, fed 0 | as written, fed 0 |

  - In both, the 2-byte value at image offset 0x1F30 is 3; it was 0 before. The farm actions from image offset 0x18D8 and the extra chickens from 0x1CF8 are still zero, and the bytes from 0x1F14 to 0x1F2F are unchanged. Card B's tomorrow's weather was 0, and card A's 1.
  - Every value in the table is the one the decompilation's overnight code gives, with the dog and the horse losing 5 hearts for rain only when they're outside: the dog's record has area 1, the farm, and the horse's has 0.
- **Conclusion:** the game reads and updates these fields of the animal records each night (status: verified, for the records and values tested):
  - Flags at byte 0x34: bit 0 fed today, which adds 1 to a cow's or sheep's hearts value and sets bit 4, fed yesterday; without it, a cow or sheep loses 10 and a chicken 20. Bit 1 talked to today, which adds 3 to a cow and 2 to the horse. Bit 5 trained today, which raises the dog's and the horse's training at byte 0xAC by a step that depends on their hearts, 2 at the values tested, and spares them the nightly loss of 1. Bit 9, set when a pregnancy ends. Bit 15, set when the pony grows up. The night clears bits 0, 1, and 5. Bit 16 makes a cow or sheep record a sheep's: only with it does the days since shearing grow.
  - A cow's or sheep's days sick at byte 0xAE, growth days at 0xB0, which stop at 31, pregnancy at 0xB2, which ends at 21 with bit 9, and days since shearing at 0xB4, which grows while bit 4 is set.
  - A chicken's age in days at byte 0xB0, not a pregnancy: the game shows a chick below 10 days and sets the kind to 0x10A or 0x109 from it, on load and each night. A chick's hearts don't change at night.
  - The birthday's year is the animal's age, which the lists show as "Age", and grows on the night the new date reaches the birthday's season and day. The lists show the birthday's day as it is for chickens and cows, and plus 1 for sheep, as `status_pages.c` does.
  - Kinds 0x10A chick, 0x15E pony, 0x160 calf, 0x161 young cow, and 0x164 lamb: the pony became a horse on a night after its birthday, in a later year, and the calf, the young cow, and the lamb count with the cows and sheep. Each fish is an item, 0xA3 small, 0xA2 medium, and 0xA1 large, and a day count that grows only when the pond's fed value is 1, with the item following the count at 10 and 20 days. The value at image offset 0x1F30 is the number of fish, counted each night.
  - The red heart in a list marks a pregnant cow or sheep. What else the flags' other bits, the dog's kind 0x107, the chicken's days sick, and the cow's graze count and helper mean stays hypothesized.

## E027: Sleep into a new year with friendship at the letters' thresholds

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1: "5 Thu" of Spring in the first year, with friendship 48 to 50 for most villagers and 0 for the five girls. The decompilation's `src/overlay/11_GF_FARM/estate.c` and `estate.h`, `people/villager.c` and `villager.h`, `world/clock_events.c`, `event/event_commands.c`, and `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README. In `estate.c`, on the 1st of Spring the game queues a New Year letter from each of 10 villagers whose friendship reaches a threshold, and a letter from the Mayor whose text depends on his: 100 for the doctor, Rick, Gray, Ellen, and Kai, 150 for Saibara, Basil, May, Mayor Thomas, and Duke, and 200 for Cliff. Each letter waits 0 to 4 days in a second queue before it reaches the mailbox.
- **Change:** a short Python script set the date in the save image and the slot record to the 30th of Winter, a Saturday, in the first year, as in E022, set the friendship at byte 4 of 11 villager records, and recomputed every checksum. Two cards:
  - `e027-a-at`: each of the 11 villagers exactly at their threshold: indexes 5, 8, 19, 23, and 25 at 100, 4, 12, 16, 17, and 21 at 150, and 11 at 200.
  - `e027-b-below`: each one below: 99, 149, and 199.

  Each card was loaded from Diary 1, the farmer slept with "Make diary entry and then sleep", and the game saved to Diary 2. Then the farmer walked out of the farmhouse to the red mailbox left of its door, and Cross opened it at X −4792, Z 3007, facing Left. The cards were kept as card copies `013-e027-a-new-year-letters` and `014-e027-b-new-year-letters`.
- **Bytes changed:** each card's Diary 1 differs from `010-bought-chicken-saved` in the date, the 11 friendship values, and the checksums. Results:
  - Both cards loaded on "30 Sat" and woke on "1 Sun" of Spring. Before the night, RAM held each edited friendship at 0x80076220 + 0x1D4 × index + 2, checked for indexes 4, 8, 11, and 17.
  - Card A's Diary 2 holds Saibara at 149, and the other 10 villagers as written: his friendship fell by 1 overnight. Its message queues at image offset 0x287C hold letters 4, 21, and 23 in the mailbox, and letters 2, 6, 10, 12, 15, 17, 19, 20, 24, 25, and 31 waiting, with timers of 1 to 4, the numbers and delays that `estate.c` gives. Letter 16, Saibara's, isn't there.
  - Card B's Diary 2 holds the doctor at 98, Cliff at 198, and Mayor Thomas at 148, and the others as written. Its queues hold only letter 22 in the mailbox, and letters 15, 17, 19, and 31 waiting.
  - Card A's mailbox gave three letters, signed by the doctor and Elli from the clinic, by May, then Barley, and by "Thomas & Harris". To read the waiting letters without sleeping four more nights, a script copied them from the second queue in RAM, at 0x8007126C, into the mailbox's queue at 0x8007121C. The mailbox then gave letters signed by Cliff, by Lillia, Rick, and Popuri, by Kai, by Gray, by Basil and Anna, by Manna and Duke, by Ellen, by Jeff, by Doug, and by Carter, in queue order. Message 31 was not read.
  - Card B's mailbox gave one letter, signed "Thomas & Harris", with a different text from card A's, and then "Nothing has come...".
- **Conclusion:** byte 4 of a villager record is the villager's friendship, and the game reads it from the save (status: verified for indexes 5, 8, 11, 12, 16, 17, 19, 21, 23, and 25). Those indexes are Gray, the doctor, Cliff, Basil, May, Mayor Thomas, Rick, Duke, Ellen, and Kai, as the decompilation names them (status: verified). The letters' thresholds are 100, 150, and 200 as the decompilation gives them: each villager at the threshold sent a letter, and none sent one below it (status: verified for those 10; Saibara's letter wasn't tested, because his friendship fell to 149 on both cards). Friendship can fall by 1 overnight before the letters are chosen (status: verified). The save keeps the message queues, and each message is a letter whose number picks its sender (status: verified for the 14 letters read).

## E026: Load saves with items in every store

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1: "5 Thu" of Spring in the first year, house level 0, rucksack level 0. Its toolbox holds the five farm tools in slots 0 to 4, and its icebox, cabinet, hands, and rucksack are empty. The decompilation's `src/include/items.h`, `src/overlay/11_GF_FARM/menu/item_storage.c`, and `src/overlay/11_GF_FARM/estate.h`, read verbatim at the commit cited in the README.
- **Change:** a short Python script wrote 6-byte stored item records, with modifier 0, count 1 for items and 0 for tools, and recomputed every checksum. Three cards:
  - `e026-items`: toolbox slot 5 the milker, ID 0x1A, slot 8 the brush, 0x1C, and slot 63 the fishing rod, 0x38. Rucksack tool slots 0 and 1 the clippers, 0x1B, and the bell, 0x1D; item slots 0 and 1 a tomato, 0x46, and an egg, 0x86. Icebox slots 0, 9, and 63 an apple, 0x57, Milk L, 0x8D, and a cake, 0xE1. Cabinet slots 0, 9, and 63 a blue feather, 0x21, a power berry, 0x67, and an ocarina, 0x37.
  - `e026-items-house1`: the same, with the estate's house level at image offset 0x2366 set to 1 and event flag 0x3B set, which the decompilation sets together when the first house extension is built.
  - `e026-items-count`: `e026-items-house1` with icebox slot 0's count set to 7 and cabinet slot 0's count to 12.

  Each card was loaded from Diary 1. Triangle on a store screen names the item under the cursor.
- **Bytes changed:** compared with `010-bought-chicken-saved`, `e026-items` differs in the 13 records and the checksums. `e026-items-house1` differs from `e026-items` in 6 bytes: the house level, the flag byte, and four checksums. `e026-items-count` differs from it in 6 bytes. Results:
  - With `e026-items`, R1 put the clippers in the farmer's hand and left the bell in the rucksack, and R2 put the tomato in his arms: RAM then held 0x1B at the held tool, 0x46 at the held item, and 0x86 in item slot 0.
  - The toolbox screen, opened at the chest, shows "Equip", the held tool, the rucksack's two tool slots, and the toolbox as 8 pages of 8 slots, "1 / 8" to "8 / 8", two rows of four. Page 1 showed the five tools and "Milker" in its sixth slot, page 2 "Brush" in its first slot, and page 8 "Fishing rod" in its last slot. The rucksack slots showed "Bell", and Equip "Clippers".
  - `e026-items-house1` loaded into the larger house, with a kitchen, a refrigerator, and a glass cabinet. At X −1587, Z 996, facing Up, Cross showed "What could be in the refrigerator?", and the screen titled "Icebox" listed the rucksack's "Tomato" and "Egg", then "Apple" with "× 1" in the first slot of page 1, "Milk L" in the second slot of page 2, and "Cake" in the last slot of page 8. At X −685, Z 1078, facing Up, Cross opened the "Cabinet" screen, with "Blue Feather" in the first slot of page 1, "Power Berry" in the second slot of page 2, and "Ocarina" in the last slot of page 8.
  - With `e026-items-count`, the apple showed "× 7", and the blue feather showed no count. In the decompilation, the store screens draw a count only for seeds and crops, which stack up to 99.
- **Conclusion:** the toolbox, the icebox, and the cabinet each hold 64 stored items, which the game shows as 8 pages of 8, with slot `n` on page `n div 8 + 1` (status: verified for slots 0, 5, 8, 9, and 63). The rucksack's first two tool and item slots, and the held tool and item, use the same record (status: verified at rucksack level 0). A record's first 2 bytes are the item ID, and the IDs tested name the items that `items.h` gives them (status: verified for the 13 IDs tested and the five farm tools). The count at byte 4 is the number of a crop the slot holds (status: verified for the apple in the icebox). The modifier is untested. The house at level 1 has the kitchen with the refrigerator and the cabinet (status: verified with both the house level and flag 0x3B set; which of them the game reads is hypothesized).

## E025: Load saves with an edited slot record

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with copies of card copy `010-bought-chicken-saved` in slot 1. Its one save is Diary 1 at "5 Thu" of Spring in the first year, and its slot record holds year 0, season 0, day 4, and weekday 4.
- **Change:** a short Python script edited only the slot record of three copies, then recomputed the record's checksum at save offset 0x27F, except in card C. It left the save image, the chunk checksums, the combined checksum, and the title frame as they were. Each card was loaded in its own start of PCSX-Redux, through Continue and memory card slot 1:
  - `e025-a-slot-date-names`: the date set to year 2, season 2, day 14, and weekday 3, the farm's name to "Qwerty", and the player's name to "Zxcvb", coded as animal names are.
  - `e025-b-slot-tag`: the tag at 0x234 set to 0x15.
  - `e025-c-slot-checksum`: the record's checksum at 0x27F inverted.
- **Bytes changed:** compared with `010-bought-chicken-saved`, card A differs in 24 bytes, all in the slot record; card B in 2, the tag and the record's checksum; and card C in 1. Results:
  - Card A's diary list showed Diary 1 as "15th of Fall 3rd Year" and "QwertyFarm Zxcvb". The diary loaded, and the game resumed at "5 Thu" of Spring, the save image's date.
  - Card B's diary list showed Diary 1 as before. Choosing it showed "The diary is damaged. Loading failed."
  - With card C, the game showed "No loadable diary in MEMORY CARD slot 1" and no diary list.
- **Conclusion:** the diary list reads the date, the farm's name, and the player's name from the slot record, and shows the year and day counted from 0 as ordinals and season 2 as Fall (status: verified). The game loads its date from the save image, not from the slot record (status: verified). A load is refused as damaged when the tag at 0x234 isn't 0x14 (status: verified for 0x15). A slot whose record fails its checksum counts as having no diary (status: verified). The list doesn't show the weekday, so this experiment doesn't test it.

## E024: Read the title frame and slot record of every save

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the 11 complete saves on the card copies from E002 to E022. The decompilation's save code, `src/overlay/15_saveload/saveload.c`, read verbatim at the commit cited in the README.
- **Change:** none in the game. A short Python script read the title frame, the slot record, and save offset 0x7FFE of every save, and compared them with what the decompilation's save code writes.
- **Bytes changed:** none; this is a comparison, not a pair. Results:
  - In the decompilation, the game zeroes its whole save buffer, fills the slot record, packs the save image, inserts the chunk checksums, writes a random value from 0 to 255 to save offset 0x7FFE, and computes the checksums. Then it builds the title frame: `SC`, 0x13, 4 as the save's block count, and a title made from the slot record's date.
  - Every save has 0x13 and 4 at title frame bytes 2 and 3, zeros after the title and in the reserved bytes from 0x44 to 0x5F, and a title of the form "HARVEST MOON FILE1 Yr 1 Spring" in full-width characters. The diary's number, the year plus 1, and the season match the slot record's date in every save.
  - The slot record holds the date at save offset 0x200, the farm's name at 0x208, the player's name at 0x21A, the save ID at 0x22C, and 0x14 at 0x234, then the combined checksum at 0x238, zeros from 0x239 to 0x27E, and the record's checksum. The save ID is the same in every save.
  - The value at save offset 0x7FFE differs between saves made at different times, and is the same in copies of the same save.
  - In the decompilation, the diary list reads only the slot record, at save offset 0x200 for 0x80 bytes, and checks its checksum. It shows the diary number, the year, season, and day, the farm's name, and the player's name from it. A slot whose record fails the checksum shows as having no diary. A load is refused as damaged when any checksum fails or when the tag isn't 0x14. The animal exchange refuses a diary whose save ID matches the game you're playing.
- **Conclusion:** the title frame, the slot record, and save offset 0x7FFE hold what the decompilation writes (status: hypothesized for each field, from the decompilation and 11 saves that fit it; no edited save has tested them). The bytes from image offset 0x6378 are never nonzero, because the game zeroes the buffer before each save (status: hypothesized).

## E023: Check the decompilation's save layout against the saves so far

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the 11 complete saves on the card copies from E002 to E022, and the RAM dump of E001. The decompilation's save code and types, read at the commit cited in the README.
- **Change:** none in the game. A short Python script read each region of the decompilation's save type from every save, and compared the regions of the save from E002 with the RAM of E001's dump.
- **Bytes changed:** none; this is a comparison, not a pair. Results:
  - Image offsets 0x60D4 to 0x61FF and 0x6378 to 0x7C83 are zero in every complete save. In E001's RAM, the bytes behind 0x60D4 to 0x61FF, from 0x8007AD4C, aren't.
  - Image offsets 0x225C to 0x2273 match RAM 0x8006C838 to 0x8006C84F, except 5 bytes of the frame count and the last caller address. Image offsets 0x2274 to 0x228B match RAM 0x8006C858 to 0x8006C86F. E012's single copy from 0x8006C840 doesn't match: 21 of the first 24 bytes differ.
  - The runs table at image offset 0x594C matches RAM 0x8007A5C4, and is the same in every save. Its entries 16 and 18 hold 0x8004FD6C and 0x8004FF4C, with counts 10 and 2: the RAM addresses and sizes, 0xF0 and 0x30 bytes, of the copies at image offsets 0x213C and 0x222C.
  - The greenhouse tiles, the weather and options, the day counters, the sky tint, the family, and the ending match RAM byte for byte at the addresses in the decompilation.
  - The slot record holds the clock's date, the farm name at image offset 0x2378, the player's name at 0x3060, and the 8 bytes at image offset 0x225C, then 0x14. Only the edited save of E015 holds a date that differs from its clock.
  - Every save holds 6:00 as the time, 0 as the farmer's facing at image offset 0x3098, and zeros in the three extra chicken records. The last byte, 0x7C84, differs between saves.
  - In E002's save, the villagers' friendship is 50, except 0 for the five girls and 49 for two others.
- **Conclusion:** the decompilation's save type fits every save seen: the region at image offset 0x225C is two copies of 0x18 bytes, from RAM 0x8006C838 and 0x8006C858, not one (status: verified for the copies; the field meanings stay hypothesized). The bytes from 0x60D4 to 0x61FF and from 0x6378 aren't written by the save code (status: hypothesized).

## E022: Sleep into a new year with affection near 1,500

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with a copy of card copy `006-pcsx-redux-diary-save-day4` in slot 1 and save state 2 of E014: "4 Wed" of Spring in the first year, with every girl's affection at 0, and event flags 0x0E for Wednesday, 0x12, 0x17, 0x7B, and 0x96 set, as E021 reads them.
- **Change:** a short script wrote into live RAM the season 3 at 0x80070CF2, the day 29 at 0x80070CF4, and the weekday 6 at 0x80070CF6, for the last day of Winter, a Saturday, still in the first year. It set the affection of Karen to 1,501, Ann to 1,500, Elli to 1,700, and Mary to 1,300, at the cheat list's addresses, and left Popuri at 0. The clock then showed "30 Sat", and the event flags were unchanged. The farmer was steered to the diary, and the game was saved with "Make diary entry and then sleep", memory card slot 1, Diary 1, and "Yes". RAM was snapshot before the farmer slept, at the save screen, and the next morning. The card was kept as card copy `012-e022-new-year-saved`.
- **Bytes changed:** compared with `006-pcsx-redux-diary-save-day4`, `compare-saves` counts 108 of the save's 32,768 bytes in 80 runs. Every checksum of the new save matches. Results:
  - The game went on to "1 Sun" with a Spring icon. The save and RAM hold year 1, season 0, day 0, and weekday 0.
  - In the save, the event flags set are 0x0B, 0x12, 0x17, 0x1B, 0x2B, 0x78, 0xE0, 0xE2, 0x107, and 0x1C1. Flag 0x96 is clear, and 0x0E and 0x7B are too. RAM at the save screen held the same flags.
  - The save holds Karen 1,501, Ann 1,500, Elli 1,700, Mary 1,300, and Popuri 0, so no girl's affection fell overnight.
  - The next morning, RAM also held flags 0x129 and 0x22D, which the save doesn't.
- **Conclusion:** at the start of each day, the game sets the flag of the new weekday, 0x0B for Sunday, the new season, 0x17 for Spring, and the new day, 0x78 for the 1st, and clears the others in each group. When the year changes, it clears flag 0x96, so 0x96 marks the first year (status: verified). Each night it sets a girl's flag from 0xE0 to 0xE4, in the order Karen, Ann, Elli, Mary, Popuri, when her affection is more than 1,500: 1,501 sets it, and 1,500 doesn't (status: verified for Karen and Elli set, and Ann and Mary not set). Flag 0x2B, which the decompilation sets on days with a dated event, was set on the 1st of Spring (status: hypothesized). What sets 0x129 and 0x22D is unknown.

## E021: Read the event flags of every save so far

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** every card copy and edited card from E001 to E020, the RAM dumps of E001, E003, E004, and E005, and the RAM snapshot that E015 took after copy A loaded.
- **Change:** none in the game. The decompilation's event flag code (see the README) keeps 1,184 flags as 37 words of 32 bits, flag n at bit (n mod 32) of word (n div 32), from RAM 0x8006C870, and its save code copies those 0x94 bytes to image offset 0x228C. E012's mapping gives the same image offset for that address. A short Python script listed the flags set in each save at image offset 0x228C, and in each dump at 0x8006C870, and printed them next to the date and the weather, the 2-byte value at image offset 0x6088 that the decompilation calls today's weather.
- **Bytes changed:** none; this is a comparison, not a pair. Results:
  - Every save of a normal game sets exactly one flag from 0x0B to 0x11, and it's 0x0B plus the weekday: Tuesday, Wednesday, Thursday, and Saturday were seen.
  - Exactly one flag from 0x17 to 0x1A, 0x17 plus the season: Spring, Fall, and Winter were seen.
  - Exactly one flag from 0x78 to 0x95, 0x78 plus the day counted from 0: the 3rd, 4th, 5th, 11th, and 21st were seen.
  - Exactly one of 0x12 and 0x13, 0x12 plus the weather value: 0x12 with 0, and 0x13 with 1. The decompilation names 0 sunny and 1 rain. No screenshot of these days shows the weather outside.
  - Flags 0x1B, 0x96, and 0x107 are set in every save, and 0x1C1 in every save made after the first night.
  - Copy A of E015 changed the date to Winter of the second year without changing the flags. In RAM after it loaded, the flags still marked Thursday, Spring, and the 5th. Its later save to Diary 2, made after a night, marks Saturday, Winter, and the 21st, and still sets 0x96. It also sets 0xE0 to 0xE4, after E015 had set the girls' affection to 2,001 to 2,005. E014's save, with affection 1,001 to 1,005, sets none of them.
  - In RAM, the dump of E003, taken in a shop, also held flags 0x02, 0x03, and 0xCE, which no save holds. The snapshot of E015 held 0x129 and 0x22D.
- **Conclusion:** the event flags are at image offset 0x228C, 0x94 bytes, a copy of RAM 0x8006C870 (status: hypothesized for the region, from the decompilation and E012; the flags below are checked one by one). The game keeps date and weather flags: one each for the weekday, the season, the day, and the weather value, set as 0x0B plus the weekday, 0x17 plus the season, 0x78 plus the day, and 0x12 plus the weather value (status: verified for the values seen, by 11 saves that agree; E022 then watched the game change them). That 0 is sunny and 1 is rain comes from the decompilation (status: hypothesized). It sets them at the start of a day, not when it loads a save, so an edited date leaves them stale until the next morning (status: verified). Each girl's flag from 0xE0 to 0xE4 is set after a night with her affection above some value from 1,005 to 2,001; E022 narrows it (status: hypothesized).

## E020: Talk to the girls and read the medals on edited saves

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** card copy `010-bought-chicken-saved`, "5 Thu" of Spring in the first year, where all five girls' affection values are 0.
- **Change:** a short Python script made two copies of the card, `e020-a-race-day` and `e020-b-race-day`. In each, it set the day to 17 and the weekday to 3, for "18 Wed", the day that fan sources give for the horse race; set the medals; set the affection of each girl, byte 6 of her villager record; and recomputed every checksum as E008 describes. Each girl's value falls in a different band of the heart levels that the decompilation gives (see the README), and each girl's level differs between the two cards:

  | Girl | Card A | Level | Card B | Level |
  | --- | --- | --- | --- | --- |
  | Karen | 65,000 | 6 | 1,000 | 0 |
  | Ann | 55,000 | 5 | 10,000 | 1 |
  | Elli | 45,000 | 4 | 25,000 | 2 |
  | Mary | 35,000 | 3 | 65,000 | 6 |
  | Popuri | 25,000 | 2 | 55,000 | 5 |

  The medals were 1,234 on card A and 567 on card B. Card A was loaded in PCSX-Redux 33635.20261208.1.x64 to check it. Then each card was put in DuckStation 0.1-13119, Diary 1 was loaded, and the person went to the horse race, read the medals, talked to all five girls, and read the heart at the lower right of the text box. The game wasn't saved.
- **Bytes changed:** compared with `010-bought-chicken-saved`, `compare-saves` counts 21 of the save's 32,768 bytes in 15 runs for card A: the day at 0x261B and the weekday at 0x261D, the medals at 0x33A2, the five affection values at 0x2223, 0x225B, 0x2277, 0x22BE, and 0x2313, and the checksums. Results:
  - In PCSX-Redux, card A loaded on "18 Wed", and RAM held day 17, weekday 3, medals 1,234 at 0x80071A60, and Karen's 65,000 and Popuri's 25,000 at their cheat list addresses.
  - On card A, the game showed 1,234 medals. Karen showed a red heart, Ann an orange heart, Elli a yellow heart, Mary a green heart, and Popuri a blue heart.
  - On card B, the game showed 567 medals. Karen showed a black heart, Ann a purple heart, Elli a blue heart, Mary a red heart, and Popuri an orange heart.
- **Conclusion:** the medals that the game shows at the horse race are the 4-byte value at save offset 0x33A2 (status: verified for these two values). The heart that a girl's dialogue shows follows the 2-byte value at byte 6 of her villager record, so it's her affection (status: verified for all five girls). The colors fit the decompilation's seven levels, and each color was seen at the same level for every girl tested there: black for level 0, below 5,000; purple for 1, from 5,000; blue for 2, from 20,000; green for 3, from 30,000; yellow for 4, from 40,000; orange for 5, from 50,000; and red for 6, from 60,000. No value near a boundary was tested, so the exact thresholds stay hypothesized.

## E019: Load an edited save with a cow, a sheep, and a horse

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** card copy `010-bought-chicken-saved`, with one chicken and no cow, sheep, or horse (E017).
- **Change:** the decompilation's animal headers (see the README) give each animal a shared 0xAC-byte actor record: a 2-byte kind, then 2 bytes, a 9-character name, a 2-byte affection value at byte 0x16, and a birthday from byte 0x1A. Cows and sheep follow the ten chicken records as twenty records of 0xB8 bytes, and the dog and the horse are records of 0xF0 bytes. That puts the first cow and sheep record at image offset 0x708 and the horse at image offset 0x17E8. In the save, both were empty: kind 0, and `FF FF` as the name's first character. The dog's record, at image offset 0x16F8, holds kind 0x107, the name "Bob", and its hearts value at byte 0x16, as the headers describe.

  A short Python script filled three records, setting only the kind, the name, the value at byte 0x16, and the 6 bytes from byte 0x1A, then recomputed every checksum as E008 describes:
  - Image offset 0x708, save offset 0x996: kind 0x162, the decompilation's ID for a cow, name "Bess", value 100, and 0, 0, 2 from byte 0x1A.
  - Image offset 0x7C0, save offset 0xA4F: kind 0x165, a sheep, name "Dot", value 200, and 0, 0, 3.
  - Image offset 0x17E8, save offset 0x1A98: kind 0x15F, a horse, name "Ace", value 150, and 0, 0, 1.

  The card, `e019-cow-sheep-horse`, was loaded in PCSX-Redux 33635.20261208.1.x64, and the farm status pages were turned with Right.
- **Bytes changed:** compared with `010-bought-chicken-saved`, `compare-saves` counts 64 of the save's 32,768 bytes in 21 runs: the three records, and the checksums at 0x0238, 0x027F, 0x09FF, 0x0A7F, and 0x1AFF. Results:
  - The save loaded, as "5 Thu" with 3500G. RAM held 0x162, 0x165, and 0x15F at 0x800749F4, 0x80074AAC, and 0x80075AD4, and 100 and 150 at 0x80074A0A and 0x80075AEA.
  - The first farm status page listed "Ace" with 6 hearts below the dog, Bob, and showed 1 beside the cow icon and 1 beside the sheep icon, below the chicken's 1.
  - Two new list pages followed the chicken list, each headed by an animal icon: a cow list with "1 Bess", 4 hearts, and a sheep list with "1 Dot", 8 hearts. Each row also showed a season icon and a number, "/ 2" for Bess and "/ 4" for Dot, then "Age 0". The chicken list showed "1 Joan" with "/ 3 Age 0", from E017's 0, 0, 3.
  - The game wasn't saved.
- **Conclusion:** the game reads a cow or sheep from each record of 0xB8 bytes from image offset 0x708, with the kind at byte 0, 0x162 for a cow and 0x165 for a sheep, the name at byte 4, and the hearts value at byte 0x16, shown as one heart for each 25 (status: verified for the first two records). It reads the horse from the record at image offset 0x17E8, with the same fields and kind 0x15F, and lists it on the first page only when the kind isn't 0 (status: verified). The number after the season icon doesn't follow the third value from byte 0x1A in the same way for all three animals, so what the bytes from 0x1A hold stays unknown.

## E018: Load an edited save with a second chicken

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** card copy `010-bought-chicken-saved`, with one chicken, Joan, in the first chicken record (E017).
- **Change:** a short Python script copied the first chicken record, image offsets 0x0000 to 0x00B3, to the empty second record, image offset 0x00B4, save offset 0x0335. In the copy, it changed the name to "Kate", as `0A 00 20 00 33 00 24 00` and then `FF FF`, following E017's encoding, and raised the 4-byte value at byte 0x38 by 120. It set the 2-byte value at byte 0x16 to 100 in the first record and 200 in the second, and recomputed every checksum as E008 describes. The card, `e018-two-chickens`, was loaded in PCSX-Redux 33635.20261208.1.x64, and the farm status screen was opened.
- **Bytes changed:** compared with `010-bought-chicken-saved`, `compare-saves` counts 73 of the save's 32,768 bytes in 29 runs: 68 bytes of the save image, and the checksums. Results:
  - The save loaded, as "5 Thu" with 3500G.
  - RAM held 0x109 at 0x800742EC and 0x800743A0, the kind of both records, and 100 and 200 at 0x80074302 and 0x800743B6.
  - The farm status screen showed 2 beside the chicken icon. Before the edit, the save had one chicken.
  - In PCSX-Redux, the farm status pages read there showed no chicken's name or hearts. Pressing X closes the screen.
  - Then the card was put in DuckStation 0.1-13119, Diary 1 was loaded, and the person turned the farm status pages with Right and Left until a list of the chickens appeared. It showed Joan with 4 hearts and Kate with 8. The game wasn't saved.
- **Conclusion:** the game counts a chicken for each record whose kind is 0x109, so the chicken records are 0xB4 bytes apart from image offset 0, with the kind at byte 0 (status: verified for the first two records). The name at byte 4 is the chicken's name, and the value at byte 0x16 is its hearts value, shown as one heart for each 25, as for the dog and the harvest sprites (status: verified). The farm status screen shows a list of the chickens only when the farm has one, so the pages read in E015 didn't include it.

## E017: Buy a chicken

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** `e017-money-5000`, a copy of DuckStation's card with Diary 1, "4 Wed" of Spring in the first year, edited from 300G to 5,000G with every checksum recomputed. Only those 5 bytes differ from the card it was made from, kept as card copy `009-duckstation-card-before-money-edit`.
- **Change:** in DuckStation 0.1-13119, the person loaded Diary 1 and left the farmhouse. A traveling seller offered something in a scene in front of the house, and the person refused. The person waited until the poultry farm opened, bought a hen, named it "Joan", went back to the farmhouse, and saved to Diary 1. The save holds the next day, so the person saved with a choice that sleeps. Kept as card copy `010-bought-chicken-saved`.
- **Bytes changed:** compared with `e017-money-5000`, `compare-saves` counts 190 of the save's 32,768 bytes in 117 runs, and the raw cards differ in the same 190 bytes. Every checksum of the new save matches. With the checksums removed, 157 bytes of the save image differ. Among them:
  - Image offsets 0x0000 to 0x00B3, the first record of the animal region, at save offset 0x0280 and RAM address 0x800742EC, went from almost all zeros to a filled record. Its first 2 bytes are 0x0109, the decompilation's ID for a chicken. Bytes 4 to 0x15 hold `09 00 2E 00 20 00 2D 00`, then `FF FF` five times: "Joan", one 2-byte character each. Byte 0x16, the cheat list's hearts address 0x80074302, stays 0. Bytes 0x1A to 0x1F hold 0, 0, and 3, and later bytes hold values that look like positions, such as −760 at byte 0x38.
  - The second chicken record, from image offset 0xB4, and the first cow and sheep record stay empty.
  - Money, at 0x80071A5C: 5,000 → 3,500.
  - 0x80071200, a 2-byte value 4 bytes after this month's earnings: 200 → 1,700. In E015 the "Earnings & expenses" page showed −200G of expenses.
  - 0x80070D33, one byte: 0 → 8.
  - The day, weekday, weather, days region, dog's value (8 → 7), harvest sprites, three villager records, and four bytes of the flags region changed too, as after any night.
- **Conclusion:** buying a chicken fills the first chicken record of the animal region: its kind, 0x109 for a chicken, at byte 0, and its name at byte 4, 9 characters of 2 bytes, with `FF FF` after the name. The name's characters fit capital letters counted from 0 for A and small letters counted from 0x20 for a. The chicken costs 1,500G, and 0x80071200 likely holds this month's expenses. Bytes 0x1A to 0x1F may be the day the chicken was bought, year 0, season 0, and day 3; the four changed bytes of the flags region may record the seller's scene. All hypothesized; an edited save tests the record next.

## E016: Load an edited save to test tool upgrades

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** card copy `006-pcsx-redux-diary-save-day4`, and the RAM snapshot `a-loaded-ram.bin` taken in E015 after copy A loaded.
- **Change:** first, a short Python script searched the snapshot for the five tools as 6-byte stored-item records, the layout and item IDs that the decompilation gives (see the README). It found them at 0x80070EC2, 0x80070EC8, 0x80070ECE, 0x80070ED4, and 0x80070EDA, with IDs 1, 11, 6, 16, and 21: the sickle, ax, hoe, hammer, and watering can, in the toolbox's order. Then a copy of the card, `e016-c-tool-tiers`, was edited at their save offsets to IDs 2, 13, 9, 20, and 22, with every checksum recomputed as E008 describes. It was loaded in PCSX-Redux 33635.20261208.1.x64, and the toolbox was opened from the chest, with Triangle on each tool.
- **Bytes changed:** compared with `006-pcsx-redux-diary-save-day4`, `compare-saves` counts 9 of the save's 32,768 bytes in 8 runs: the tool IDs at 0x27EC, 0x27F2, 0x27F8, 0x27FE, and 0x2805, and the checksums at 0x0238, 0x027F, 0x27FF, and 0x287F. The hammer's ID straddles the checksum at 0x27FF, so its high byte is at 0x2800 and stays 0. Results:
  - The save loaded, and RAM held the new IDs at the five addresses.
  - The toolbox showed the tools in new colors, and explained them as "Copper Sickle", "Silver Ax", "Golden Hoe", "Mystrile Hammer", and "Copper Watering Can".
  - The diary's "Read diary" choice asks for a memory card slot, so it loads a diary and shows neither the medals nor the girls' affection.
- **Conclusion:** a tool's upgrade level isn't a separate field: it's part of the tool's item ID, `1 + 5 × kind + tier`, with kinds sickle 0, hoe 1, ax 2, hammer 3, and watering can 4, and tiers basic 0, copper 1, silver 2, gold 3, and mystrile 4. The toolbox keeps each tool as a 6-byte record that starts with its 2-byte item ID (status: verified for these five slots and IDs).

## E015: Load edited saves to confirm the basic fields

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** card copy `006-pcsx-redux-diary-save-day4`, whose Diary 1 loads as "5 Thu", Spring of the first year, with 300G. Before editing, the farm status screens of E014's game, loaded from `007-pcsx-redux-ram-test-values-saved`, were read to find where each field shows.
- **Change:** a short Python script wrote new values into copies of the card's save at the save offsets in the README, by way of image offsets, and recomputed every checksum as E008 describes. The same script, given E009's edit, rebuilt E009's card `e1-money-1234-fixed` byte for byte. Two copies:
  - `e015-a-basic-fields`: year 1, season 3, day 19, weekday 5; money 1,000,000; medals 33; this month's earnings 24,680; tool values 600, 1,200, 3,000, 4,800, and 6,000; lumber 321, fodder 54, fish food 76, and chicken feed 98; shipped counts 300 to 320; dog 100; the seven harvest sprites' values 0, 25, 75, 100, 150, 200, and 255, 1 byte each; and affection 2,001 to 2,005 for Karen, Ann, Elli, Mary, and Popuri.
  - `e015-b-money-byte3`: money only, set to 16,777,316, `64 00 00 01`, so that the fourth byte is 1.

  Each copy was put in PCSX-Redux 33635.20261208.1.x64's slot 1 in turn, the console was started, and Diary 1 was loaded. In copy A's game, the farmer then saved to the empty Diary 2 with "Make diary entry and then sleep". That card was kept as card copy `008-e015-edited-loaded-saved-diary2`.
- **Bytes changed:** compared with `006-pcsx-redux-diary-save-day4`, `compare-saves` counts 101 of the save's 32,768 bytes in 41 runs for copy A, and 6 bytes in 5 runs for copy B: 0x0238, 0x027F, 0x339E to 0x339F, 0x33A1, and 0x33FF. The raw cards differ in the same bytes. Results:
  - Both copies loaded with the message that the data was loaded.
  - After copy A loaded, all 50 edited values were in RAM at the cheat list's addresses and the addresses E013 found, unchanged.
  - The clock showed "20 Fri", with a blue season icon of a snowy tree. The diary list before loading still showed "5th of Spring 1st Year", so it doesn't read the date fields. The save made to Diary 2 has the title "Yr 2 Winter", holds year 1, season 3, day 20, and weekday 6, and the game went on to "21 Sat".
  - The first farm status page showed 1000000G, and chicken feed 98, fodder 54, fish food 76, and lumber 321, each beside its icon. The dog, Bob, showed 4 hearts. In E014's game, with the value 199, it showed 7.
  - The "Amount shipped" page showed 300 to 320 in reading order.
  - The "Help" page lists the seven harvest sprites, Chef, Nappy, Timid, Hoggy, Staid, Bold, and Aqua, in that order, with 0, 1, 3, 4, 6, 8, and 10 hearts. In E014's game, each held 50 and showed 2 hearts.
  - The "Earnings & expenses" page showed "This month's accounts" as + 24680G and − 200G. In E014's game it showed + 54321G, the value written to 0x800711FC.
  - The "Level" page showed the five tools at 10%, 20%, 50%, 80%, and 100%. Before this, in E014's game, live RAM writes of 100 to 500 showed 1%, 3%, 5%, 6%, and 8%, which fit one percent for each 60, rounded down. E014's values of 1 and 2 had shown 0%. The toolbox, opened from the chest at X 1017, Z 705, facing Right, still showed the plain sickle, hoe, ax, hammer, and watering can, and explained the first as "Sickle".
  - The medals and the girls' affection appear on none of these pages. The Diary 2 save holds medals 33, and Karen, Ann, Elli, and Mary at 2,001 to 2,004. Popuri's value fell overnight by 200, to 1,805. The dog's value fell from 100 to 94.
  - After copy B loaded, RAM held 16,777,316 at 0x80071A5C, and the farm status page showed 9999999G. A 3-byte money value would have read 100.
- **Conclusion:** the game reads each edited field from the save, and shows it as follows (status: verified): the year counted from 0, the season counted from 0 with 3 for Winter, the day of the season counted from 0, and the weekday counted from Sunday as 0; money as 4 bytes, shown up to 9,999,999; lumber, fodder, fish food, and chicken feed; the 21 shipped counts; this month's earnings, not total earnings; each tool's skill, 6,000 for 100%, not its upgrade level; and the dog's and harvest sprites' hearts, one heart for each 25. The medals and the girls' affection load into RAM at the cheat list's addresses, but no screen shows them, so their meaning stays hypothesized. The horse, chickens, and livestock weren't tested, because the farm has none.

## E014: Save test values written to RAM

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux 33635.20261208.1.x64, with card copy `006-pcsx-redux-diary-save-day4` in slot 1 and save state 2, taken after loading Diary 1 of `005-day2-spent-200g-saved`: "4 Wed, AM 6:00", 300G.
- **Change:** a short script wrote 43 distinct test values into live RAM, at the addresses that E013 and the cheat lists in the README give, then the game was saved in the usual way: the diary, "Make diary entry and then sleep", slot 1, Diary 1, "Yes". The values:
  - Date: 1 at 0x80070CF0, 2 at 0x80070CF2, 9 at 0x80070CF4, and 2 at 0x80070CF6.
  - Money 123,456 at 0x80071A5C, medals 77 at 0x80071A60, and total earnings 54,321 at 0x800711FC, each 4 bytes.
  - Tool levels 1, 2, 1, 2, 1 at 0x80071A40 to 0x80071A48, 2 bytes apart.
  - Lumber 123, fodder 45, fish food 67, and chicken feed 89 at 0x80070D38, 0x80070D3A, 0x80070D3E, and 0x80070D40.
  - The 21 shipped counts at 0x800711C4 to 0x800711EC, 2 bytes apart: 100 to 120 in address order.
  - Affection 1,001 to 1,005 for Karen, Ann, Elli, Mary, and Popuri at the cheat list's addresses, 2 bytes each.
  - Dog hearts 200 at 0x800759FA, 1 byte.

  The save was kept as card copy `007-pcsx-redux-ram-test-values-saved`. Then the console was reset, and Diary 1 was loaded.
- **Bytes changed:** compared with `006-pcsx-redux-diary-save-day4`, `compare-saves` counts 167 of the save's 32,768 bytes, in 124 runs, and the raw cards differ in the same 167 bytes. Results:
  - Before saving, the clock showed "10 Tue" with a red season icon. The farm status screen showed 123456G, and lumber 123, fodder 45, fish food 67, and chicken feed 89, each beside its icon. Its "Amount shipped" page showed 100 to 120 in reading order, against these icons: turnip, potato, cucumber, strawberry, cabbage, tomato, corn, onion, pumpkin, pineapple, eggplant, carrot, sweet potato, spinach, green pepper, egg, milk, wool, mayonnaise, cheese, and yarn.
  - Every chunk checksum of the new save matches.
  - Each value written to the 0x80070CC0 and 0x80071A00 regions is at the save offset that E012's mapping predicts, with the same size, except the day and the weekday, which are one higher: the game slept before it saved. For example, money 123,456 is at 0x339E as `40 E2 01 00`, the first shipped count at 0x2AF4, and lumber at 0x265F.
  - The save's title frame reads "Yr 2 Fall". After the reset, the diary list showed Diary 1 as "11th of Fall, 2nd Year".
  - The girls' affection values aren't in a copied region. They're in the villager records at save offsets 0x21F2 to 0x23FB, as byte 6 to 7 of the 14-byte record whose number is the villager's index; see E012. Karen, Ann, Mary, and Popuri hold 1,001, 1,002, 1,004, and 1,005. Elli's record holds 803, 200 less than was written. Why is unknown.
  - The dog's value is at save offset 0x19BC, the predicted offset, as 199, one less than was written.
  - After loading, RAM held money 123,456, Karen's affection 1,001, Elli's 803, and the dog's value 199, and both farm status pages showed the same values as before saving.
- **Conclusion:** the game saves each tested field at the save offset that E012's mapping predicts, and loads it back to the same RAM address (status: hypothesized for each field's meaning, until an edited save confirms it). Money takes more than 2 bytes, because 123,456 was saved, shown, and loaded intact; 4 bytes stays hypothesized. The 0x80070CF0 value is the year counted from 0, and 0x80070CF2 is the season counted from 0, with 2 for Fall, as the save's title and the diary list show (status: hypothesized).

## E013: Find the date

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the saves on card copies `005-day2-spent-200g-saved`, which loads as "4 Wed", and `006-pcsx-redux-diary-save-day4`, which loads as "5 Thu", and save state 2 of E014.
- **Change:** first, the two saves were compared after removing their chunk checksums, as E012 describes. Then, starting each time from save state 2, one value was written into live RAM through PCSX-Redux 33635.20261208.1.x64, and the clock in the corner of the screen was read:
  - 0x80070CF4 set from 3 to 10.
  - 0x80070CF6 set from 3 to 0.
  - 0x80070CF2 set from 0 to 1.
  - 0x80070CF0 set from 0 to 1.
- **Bytes changed:** results:
  - Between the two saves, two 2-byte values that sit in the 0x80070CC0 region rose by one: 0x80070CF4 and 0x80070CF6, both 3 → 4, at save offsets 0x261B and 0x261D. The days on the screen went from 4 to 5 and from Wed to Thu. E011 counts all 120 changed bytes of this pair.
  - Setting 0x80070CF4 to 10 changed the clock to "11 Wed".
  - Setting 0x80070CF6 to 0 changed the clock to "4 Sun".
  - Setting 0x80070CF2 to 1 changed the season icon from a pink flower to a green one. The day and weekday stayed "4 Wed".
  - Setting 0x80070CF0 to 1 changed nothing on the screen. E014 shows that it's the year.
- **Conclusion:** the day of the season, counted from 0, is at 0x80070CF4, and the weekday, counted from Sunday as 0, at 0x80070CF6. The season is at 0x80070CF2. Their save offsets are 0x261B, 0x261D, and 0x2619 (status: hypothesized).

## E012: Map the save to the game's memory

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the save on card copy `005-day2-spent-200g-saved`, and a snapshot of all 2 MiB of RAM taken with `snapshot-ram` from PCSX-Redux 33635.20261208.1.x64, at save state 2, right after that save was loaded.
- **Change:** none; this is a comparison, not a pair. A short Python script looked for runs of the save that match RAM.
- **Bytes changed:** none. Results:
  - Matching runs drifted by one byte every 128 bytes of the save: the distance from save to RAM fell by one at each chunk checksum. With the last byte of each chunk from chunk 5 to 255 removed, the remaining 251 × 127 = 31,877 bytes form one packed block. Call it the save image. Image offset `i` is at save offset `0x280 + 128 × (i div 127) + (i mod 127)`.
  - The image follows the save layout that the decompilation's type definitions give (see the README), with these regions copied from RAM. The decompilation names the region at 0x8006C840 flags and event flags. The first two rows match RAM outside the regions it lists, and the first of them has a second copy elsewhere in RAM. Bytes equal to the snapshot, of the region's size:

    | Image offset | Save offset | RAM address | Size | Equal |
    | --- | --- | --- | --- | --- |
    | 0x0000 | 0x0280 | 0x800742EC | 0x1F34 | 7,810 of 7,988 |
    | 0x213C | 0x23FE | 0x8004FD6C | 0xF0 | all |
    | 0x222C | 0x24F0 | 0x8004FF4C | 0x30 | all |
    | 0x225C | 0x2521 | 0x8006C840 | 0xC4 | 175 of 196 |
    | 0x2320 | 0x25E6 | 0x80070CC0 | 0xD40 | 3,390 of 3,392 |
    | 0x3060 | 0x3341 | 0x80071A00 | 0x3FC | 853 of 1,020 |
    | 0x345C | 0x3745 | 0x80071DFC | 0x2328 | all |
    | 0x5784 | 0x5AB4 | 0x80074124 | 0x188 | all |
    | 0x590C | 0x5C3F | 0x800742AC | 0x40 | all |
    | 0x594C | 0x5C80 | 0x8007A5C4 | 0x74 | all |
    | 0x59C0 | 0x5CF4 | 0x8007A638 | 0x6C8 | all |
    | 0x6088 | 0x63CA | 0x8007AD00 | 0x178 | all |
    | 0x6200 | 0x6545 | 0x8007AE78 | 0x108 | all |
    | 0x6308 | 0x664F | 0x8007AF80 | 0x24 | 35 of 36 |
    | 0x632C | 0x6673 | 0x8007AFA4 | 0x34 | all |
    | 0x6360 | 0x66A8 | 0x8007AFD8 | 0x18 | all |

  - Image offsets 0x1F34 to 0x2139, save offsets 0x21F2 to 0x23FB, hold no copy of a RAM region. They're 37 records of 14 bytes. In RAM, each girl in the cheat list has a small number 4 bytes before her affection address: 3 for Karen, 7 for Ann, 9 for Elli, 14 for Mary, and 20 for Popuri. Her affection addresses are 0x1D4 bytes apart for each step of that number, so it's an index into an array of villagers. Record number `n` starts at image offset `0x1F34 + 14 × n`. The first 4 bytes of these five records are two small 2-byte values: 2 and 14 for Karen, 1 and 16 for Ann, 0 and 15 for Elli, 3 and 19 for Mary, and 1 and 2 for Popuri.
  - Money, at 0x80071A5C, is image offset 0x30BC, save offset 0x339E, where E009 verified it.
  - The image ends at image offset 0x6377, save offset 0x66BF. From there to 0x7FFD, the save holds zeros and checksums.
- **Conclusion:** the save is a packed image of fixed RAM regions and villager records, with a checksum byte inserted after every 127 bytes. A field's save offset follows from its RAM address with the table above (status: hypothesized; E014 tests it by saving known values). The decompilation names the first 4 bytes of a record the villager's birthday; the values fit a season and a day counted from 0, but this hasn't been tested (status: unknown).

## E011: Save under PCSX-Redux, steered by position

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux dev build 33635.20261208.1.x64, with a copy of card copy `005-day2-spent-200g-saved` in slot 1, and a save state taken after loading its Diary 1: "4 Wed, AM 6:00", 300G, the farmer at X −90, Z 541.
- **Change:** a short script pressed the D-pad through PCSX-Redux's Lua pad override, a few frames at a time, and read the position at 0x80071B00 and 0x80071B08 after each press. After 19 presses the farmer stood at X −1115, Z −607, facing 1 (Left), the spot found in E010. X opened the diary's menu. Then "Make diary entry and then sleep", memory card slot 1, Diary 1, and "Yes" to overwrite it. The game went on to "5 Thu, AM 6:00". The card was kept as card copy `006-pcsx-redux-diary-save-day4`.
- **Bytes changed:** compared with `005-day2-spent-200g-saved`, `compare-saves` counts 120 of the save's 32,768 bytes, in 85 runs. The raw cards also differ in 120 bytes, so nothing outside the save changed. Results:
  - PCSX-Redux wrote the card file 15 times in about 10 seconds after the last "Yes". The final file holds one four-block save, `BASLUS-01115-FARM0`, in blocks 1 to 4.
  - Every chunk checksum from chunk 4 to 255 matches, and save offset 0x238 holds `77`, the XOR of the checksums of chunks 5 to 255, as E008 describes.
  - After a hard reset, the game's diary list showed Diary 1 as the 5th of Spring, and loading it started on "5 Thu, AM 6:00" with 300G.
  - RAM read about 25 seconds after the save differed from the save in 26,156 of the 32,768 bytes at dump offsets 0x137830 to 0x13F82F, so the game had already reused its save buffer, as in E003.
  - Save offset 0x3443 holds the little-endian values −90, 0, and 541, the position the farmer has after loading. Card copies 002, 004, and 005 hold the same 12 bytes there.
- **Conclusion:** standing at the position and facing found in E010 and pressing X opens the diary, so those RAM addresses are the farmer's position and facing (status: verified for live RAM). PCSX-Redux writes a complete save that passes the game's checksums and loads, so it can stand in for DuckStation in experiments (status: verified). The position at save offset 0x3443 may be where the farmer appears after loading. Every save so far holds the same value there, so this is hypothesized.

## E010: Find the farmer's position and facing in RAM

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** Diary 1 of card copy `005-day2-spent-200g-saved`, loaded in DuckStation 0.1-13119. The person placed the farmer where pressing X opens the diary, facing the notebook next to the bed.
- **Change:** the person made one small move at a time. After each, all 2 MiB of main RAM was read through DuckStation's GDB server, which pauses the game while it reads. The seven snapshots were: facing the notebook, facing Down, facing the notebook again, facing Right, facing Up, one step Right, and a second step Right. A short Python script kept the addresses whose values changed and held in step with these moves.
- **Bytes changed:** results, as live RAM addresses:
  - 0x80071A38, one byte: 1, 0, 1, 3, 2 in the first five snapshots, so 0 is Down, 1 is Left, 2 is Up, and 3 is Right. The same values appear at 0x80071A3A, at 0x80071C65, and every 4 bytes from 0x80071DD4 to 0x80071DF8.
  - 0x80071B00, a signed 32-bit value: −1115 in the first five snapshots, then −992 and −951 after the two steps Right.
  - 0x80071B04: 0 in every snapshot.
  - 0x80071B08, a signed 32-bit value: −607, then −566 from the fifth snapshot on. The tap that turned the farmer Up also moved him slightly.
  - The same position values appear at 0x8005E50C and 0x8005E510, and at 0x80061DF4 and 0x80061DFC.
- **Conclusion:** hypothesized: the farmer's facing is at 0x80071A38, and his position is three signed 32-bit values at 0x80071B00: X, height, and Z. Pressing Right raises X, and pressing Up raises Z. The diary opens from X −1115, Z −607, facing Left. E011 tests this by steering the farmer to those values (status: hypothesized).

## E009: Load edited saves to test the checksum

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** card copy `005-day2-spent-200g-saved`, with 300G.
- **Change:** three edited copies of the card were made with a short Python script. In each, save offset 0x339E was set from 300 (`2C 01 00 00`) to 1,234 (`D2 04 00 00`). Each copy was put in DuckStation 0.1-13119's card slot 1 in turn, and the game was booted and told to load Diary 1. The copies differ in their checksums:
  - `e1-money-1234-fixed`: every checksum recomputed by the scheme of E008.
  - `e2-money-1234-unfixed`: checksums left as they were.
  - `e3-money-1234-bad-slot-xor`: every checksum recomputed, then save offset 0x238 changed by one bit, and the slot record's own checksum at 0x27F recomputed to match. Only the combined checksum is wrong.
- **Bytes changed:** compared with `005-day2-spent-200g-saved`, `compare-saves` lists these changes in `e1`:
  - 0x0238: `22` → `D9`, the combined checksum.
  - 0x027F: `DE` → `25`, the slot record's checksum.
  - 0x339E: `2C 01` → `D2 04`, money. The next two bytes stay `00 00`.
  - 0x33FF: `27` → `DC`, the checksum of the chunk that holds money.
  - `e2` differs only at 0x339E and 0x339F. `e3` differs from `e1` only at 0x0238 and 0x027F.
- **Results:**
  - `e1` loaded with the message that the data was loaded. The game started on "4 Wed, AM 6:00", and its farm status screen showed 1234G.
  - `e2` and `e3` were refused: after "Loading from memory card slot 1", the game showed that the diary is damaged and loading failed, then went back to choosing a card slot.
  - Booting the game changed the card file at card offsets 0x1F80 to 0x1FFF, the last directory frame, outside the save. Loading changed no byte of the save.
- **Conclusion:** the game checks the chunk checksums and the combined checksum at 0x238 when it loads a save, and accepts an edited save whose checksums follow E008's scheme (status: verified). Money is at save offset 0x339E, little-endian (status: verified). Its size, 2 or 4 bytes, is still unknown, because 1,234 fits in 2 bytes.

## E008: Find the checksum on the card copies

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the saves on card copies `002-first-save-complete`, `004-loaded-state-saved-again`, and `005-day2-spent-200g-saved`, three different saves.
- **Change:** none. The scheme the decompilation describes (see the README) was tested on each save with a short Python script. The save was split into its 256 chunks of 128 bytes, and each chunk's last byte was compared with the XOR of its first 127 bytes.
- **Bytes changed:** none; this is a reading, not a pair. Results, the same on all three saves:
  - In chunks 4 to 255, save offsets 0x200 to 0x7FFF, every chunk's last byte is the XOR of its first 127 bytes: 252 of 252 chunks. Chunks 0 to 3, the title frame and three icon frames, don't follow it.
  - Save offset 0x238, in chunk 4, holds the XOR of the last bytes of chunks 5 to 255: `B4`, `2F`, and `22` on the three saves, each equal to the value computed from its own save.
  - Chunk 255 is zero except for its last two bytes, so its checksum at 0x7FFF always equals the byte at 0x7FFE. That explains the save's equal last two bytes in E004 and E005. What 0x7FFE holds is unknown.
- **Conclusion:** chunk 4, save offsets 0x200 to 0x27F, is the slot record the decompilation describes. Each chunk from 4 to 255 ends in the XOR of its first 127 bytes, and offset 0x238 holds the XOR of the checksums of chunks 5 to 255 (status: hypothesized; E009 tests it in the game).

## E007: Isolate the save on the card

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the card copies of E001 to E005: `001-first-save-incomplete`, `002-first-save-complete`, `004-loaded-state-saved-again`, and `005-day2-spent-200g-saved`.
- **Change:** none. Each card's directory was read with `extract-save --list` and with a short Python script, using the directory layout in `specs/psx_memcard.ksy`, which follows the [psx-spx memory card data format](https://psx-spx.consoledev.net/controllersandmemorycards/).
- **Bytes changed:** none; this is a reading, not a pair. Results, the same on all four copies:
  - Each card is 131,072 bytes and starts with `MC`. Every directory frame's checksum, the XOR of its first 127 bytes, matches.
  - Directory frame 1 has state 0x51 (first block), size 32,768, filename `BASLUS-01115-FARM0`, and next pointer 1. Frames 2 and 3 have state 0x52 (middle block) and next pointers 2 and 3. Frame 4 has state 0x53 (last block) and next pointer 0xFFFF. Frames 5 to 15 have state 0xA0 (free).
  - So the save's chain is blocks 1, 2, 3, and 4, card offsets 0x2000 to 0x9FFF. `extract-save --list` gives the same chain and size. Blocks 5 to 15 hold only 0xFF.
  - The title frame starts with `53 43 13 04`: `SC`, then 0x13, then 4. Its title, in full-width Shift-JIS characters, names the game, the save file's number, and the in-game year and season.
- **Conclusion:** one save takes four blocks, 32,768 bytes, in one chain on the card, as the directory records it. This agrees with E001, where the game's save buffer is 32,768 bytes, and with byte 0x03 of the title frame, which is 4 (status: verified). That byte 0x03 is the save's block count stays hypothesized, because a save of another size hasn't been seen.

## E006: Identify the disc

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (see the README)
- **Starting point:** the disc image used in E001 to E005.
- **Change:** none. The image was read with a short Python script: its checksums were computed over the whole file, and `SYSTEM.CNF` was read through the disc's ISO 9660 file system. The checksums were then searched on [Redump](https://redump.info/).
- **Bytes changed:** none; this is an identification, not a pair. Results:
  - The image is 213,954,384 bytes: 90,967 raw sectors of 2,352 bytes, each starting with the CD sync pattern. The first sector's header marks it Mode 2.
  - CRC-32 `b0e8f078`, MD5 `424f9fbda58e95f597e39b4bdde239b1`, SHA-1 `cb26381fa1336bdd15f07469e59f1143ccf37b03`.
  - `SYSTEM.CNF` boots `cdrom:\\SLUS_011.15;1`, with two backslashes. The volume identifier is `HARVESTMOON`.
  - A Redump search for the CRC-32 returns one disc: [disc 86](https://redump.info/disc/86), Harvest Moon: Back to Nature, USA, serial SLUS-01115, original edition, one track. Its size, sector count, CRC-32, MD5, and SHA-1 all match the image.
- **Conclusion:** every experiment so far used the North American original release, SLUS-01115, as Redump disc 86 records it (status: verified).

## E005: Spend 200G, then save

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the game after the save of E004, with 500G.
- **Change:** started the next in-game day, bought grape juice for 200G, leaving 300G, and saved. Kept as card copy `005-day2-spent-200g-saved`. The game was then paused at the start of the following day, on a screen showing "4 Wed, AM 6:00", and RAM was dumped as `005-day3-morning-after-save.bin`.
- **Bytes changed:** compared with card copy `004-loaded-state-saved-again`, 162 bytes of the save differ. Among them:
  - Save offset 0x339E: `F4 01 00 00` (500) → `2C 01 00 00` (300). The value 300 appears nowhere else in the save, and 500 no longer appears in it.
  - The save's last two bytes changed to `BE BE`.
  - In the dump, offset 0x71A5C holds 300.
- **Conclusion:** the save's value at offset 0x339E followed the money shown in the game, as did dump offset 0x71A5C in E003 and here. This strongly supports money at save offset 0x339E. It stays hypothesized until an edited save confirms it, which needs the checksum first. Its size, 2 or 4 bytes, is unknown (status: hypothesized).

## E004: Save again from the same save state

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** save state `000-before-first-save`, loaded after E003.
- **Change:** the game was saved again, then paused on its message that the save was done. Kept as card copy `004-loaded-state-saved-again` and RAM dump `004-loaded-state-saved-again.bin`.
- **Bytes changed:** compared with card copy `002-first-save-complete`, 106 bytes of the save differ:
  - 104 are in the first 27,392 bytes, and 2 are the save's last two bytes, 0x7FFE and 0x7FFF, which changed from `A9 A9` to `8A 8A`.
  - Changes fall in 31 of the save's 128-byte chunks. In 29 of those chunks, the chunk's last byte changed too.
  - Save offset 0x339E still holds 500 (`F4 01 00 00`), and dump offset 0x71A5C holds 500.
  - The save's full 32,768 bytes match dump offsets 0x137830 to 0x13F82F, as in E001.
- **Conclusion:** two saves made from the same save state differ, so the save records something that depends on what happens after the state is loaded, such as time played. Hypothesized: the last byte of each 128-byte chunk, and the save's last two bytes, are checksums. Money stayed 500 in both RAM and the save, which fits E003 (status: hypothesized).

## E003: Spend 200G without saving

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the game right after the first save of E001, with 500G.
- **Change:** bought wine for 200G, leaving 300G, without saving. Paused in the shop, and RAM was dumped as `003-spent-200g-no-save.bin`. No new save was made; the only card write in this time is the late write that E002 describes.
- **Bytes changed:** compared with RAM dump `001-first-save.bin`:
  - Dump offset 0x71A5C: `F4 01 00 00` (500) → `2C 01 00 00` (300). It's the only location that went from 500 to 300; the others that now hold 300 held unrelated values before.
  - 26,158 of the 32,768 bytes at dump offsets 0x137830 to 0x13F82F changed, so the game reuses the memory that it builds the save in.
  - Save offset 0x339E holds 500 (`F4 01`) in the first save, and that value appears nowhere else in the save.
- **Conclusion:** hypothesized: money is a little-endian value at dump offset 0x71A5C while the game runs, and at save offset 0x339E in the save. Its size, 2 or 4 bytes, is unknown. To verify it, save after spending, and check that the save holds the new amount. The save isn't built in the memory where the game keeps its live values (status: hypothesized).

## E002: First save reaches the card in two writes

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the first save of E001.
- **Change:** none in the game. The card file had been written at 10:09 and copied as `001-first-save-incomplete`. The game was paused on its message that the save was done, then resumed, and no new save was made. DuckStation 0.1-13119 wrote the card file again at 10:18. This copy is kept as `002-first-save-complete`.
- **Bytes changed:** card offsets 0x8B00 to 0x9FFF changed from 0xFF to the save's remaining bytes: zeros, then `A9 A9` at 0x9FFE. Nothing else on the card changed.
- **Conclusion:** the card file can hold an incomplete save for a while after the game shows its message that the save is done. Whether the game was still writing while paused, or DuckStation wrote the file late, is unknown. The complete copy, `002-first-save-complete`, matches the RAM dump of E001 across all 32,768 bytes (status: verified for the two writes; unknown for the cause).

## E001: Match RAM to the first save

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** save state `000-before-first-save`, then the game's first save.
- **Change:** none. The game was paused on its message that the save was done, and RAM was dumped with DuckStation 0.1-13119 as `001-first-save.bin`. The dump was compared with the card, looking for long runs of bytes they share.
- **Bytes changed:** none; this is a comparison, not a pair. Results:
  - The save's space on the card is 32,768 bytes, at card offsets 0x2000 to 0x9FFF. Using the complete card copy from E002, `002-first-save-complete`, all of it matches dump offsets 0x137830 to 0x13F82F exactly. So save offset `s` sits at dump offset `0x137830 + s`.
  - The save starts with the bytes `53 43`, ASCII `SC`, and ends with `A9 A9`.
  - Elsewhere in the dump, a search with 32-byte windows found only scattered pieces of the save's data, at 173 different distances, with no second copy at one constant distance. The most common distances, 0x6E68B to 0x6E6EC, cover save offsets 0x3480 to 0x4D58.
  - The first card copy, `001-first-save-incomplete`, matched only the first 27,392 bytes. E002 explains why.
- **Conclusion:** the game builds the whole 32,768-byte save in one RAM buffer and writes it to the card unchanged (status: verified). The four-block size is hypothesized, from the card directory read with the standard card layout.
