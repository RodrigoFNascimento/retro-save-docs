# Harvest Moon: Back to Nature

This folder documents the save layout of Harvest Moon: Back to Nature for the PlayStation. The checksum is verified, and so are the basic fields that the game shows on screen: the date, money, feed, shipped counts, earnings, tool skill, tool upgrades, the records of chickens, cows, sheep, and the horse, and the hearts of the dog, the harvest sprites, and the farm animals, the medals, and the girls' affection. So are the animals' counters and flags that each night updates, the pond, the field and greenhouse tiles with their crops' growth, the clock, the fields that the farm status pages show, the facing, the settings, the family's entries, the day counters, the event flags of the date, the first year, and the girls' affection, the padding, which the game ignores, and how the game loads, rebuilds, or keeps each field of the animals' and harvest sprites' live state; the decompilation names more, which stay hypothesized. The decompilation also gives a field to every other byte of the save image, which fits every save seen; those fields stay hypothesized. [Save layout](save-layout.md) documents all of it.

## Save layout

[Save layout](save-layout.md) is the write-up of the save's layout, version 5: the save file, its checksum, the save image, and every documented field with its offsets, size, status, and evidence. Two Kaitai Struct specs describe the same layout for tools: [`hmbtn_save.ksy`](hmbtn_save.ksy) reads the save's chunks and checksums, and [`hmbtn_save_image.ksy`](hmbtn_save_image.ksy) reads the fields from the save image. `compile-specs` compiles both to parsers in `src/retrosave/parsers/`; see [Tooling](../../docs/tooling.md#compile-the-specs).

## Versions

Record the release each experiment uses. Regional releases may differ.

| Release | Serial | Redump entry | Used in experiments |
| --- | --- | --- | --- |
| North America, original edition | SLUS-01115 | [Disc 86](http://redump.org/disc/86/) | E001 to E042 |

The disc image used in every experiment matches this Redump entry exactly ([E006](evidence-log.md#e006-identify-the-disc)):

- The disc's `SYSTEM.CNF` boots `SLUS_011.15`, so the serial is SLUS-01115. The save's directory entry, `BASLUS-01115-FARM0`, agrees.
- The image is one data track of 90,967 raw 2,352-byte sectors, 213,954,384 bytes in all, with these checksums:
  - CRC-32: `b0e8f078`
  - MD5: `424f9fbda58e95f597e39b4bdde239b1`
  - SHA-1: `cb26381fa1336bdd15f07469e59f1143ccf37b03`

To check that your copy is the same release, compute the same checksums over your image of the data track, and compare them with the checksums above or the Redump entry.

## Fields to find

A completion tracker needs the following groups, in rough order of difficulty:

1. Money and date (year, season, day).
1. Tools and their upgrade levels.
1. Livestock and their affection.
1. Shipped items and their counts.
1. Affection with each character.
1. Collectibles, such as power berries.
1. Event flags, such as heart events seen and story milestones.

## Sources

Each source below is cited for what it provides. Nothing from a source counts as verified until this project's own experiments confirm it; see [Rules for claims](../../AGENTS.md#rules-for-claims).

### Decompilation

- [coalslav/hmbtn-decomp](https://github.com/coalslav/hmbtn-decomp): a matching decompilation of the North American release, `SLUS_011.15`, the release this project uses. Its README says its C source rebuilds the game's executable and overlays byte for byte. Licensed CC0 for its own work. Read on 2026-12-08 at the commit pushed 2026-10-13. Its save code, in `src/overlay/15_saveload/saveload.c`, suggests the following, all hypothesized here:
  - **Card header.** The save's first block starts with the standard card header, and the decompilation names its byte 0x03 the save's block count. That agrees with the 4 found there and with the four-block size that [E007](evidence-log.md#e007-isolate-the-save-on-the-card) reads from the card's directory.
  - **Checksum.** The game splits the save into 128-byte chunks. For chunks 5 to 255, starting at save offset 0x280, each chunk's last byte is the XOR of its first 127 bytes. The XOR of all those chunk checksums is stored in a separate 128-byte slot record, and the last byte of chunk 4, save offset 0x27F, is the XOR of that record's first 127 bytes. The game refuses to load a save when any of these checks fails. This fits the chunk-checksum pattern of [E004](evidence-log.md#e004-save-again-from-the-same-save-state). [E008](evidence-log.md#e008-find-the-checksum-on-the-card-copies) found the slot record at chunk 4, and [E009](evidence-log.md#e009-load-edited-saves-to-test-the-checksum) confirmed the scheme in the game; see [Checksum](save-layout.md#checksum).
  - **Packing.** To save, the game copies fixed regions of live RAM into the save buffer, plus a 14-byte record for each villager that holds birthday, friendship, and affection. One region is 0x3FC bytes from address 0x80071A00, which holds the money address below. This explains the packed copy near dump offset 0x71A00 that [E001](evidence-log.md#e001-match-ram-to-the-first-save) and [E003](evidence-log.md#e003-spend-200g-without-saving) found. Other regions start at 0x8006C838 (flags and event flags), 0x80070CC0 (clock and farm), 0x800742EC (chickens and livestock), 0x8007A638 (harvest sprites), and 0x8007AE78 (days).
  - **Items and tools.** `src/include/items.h` numbers the items, with 0 for an empty slot. It gives each farm tool the ID `1 + 5 × kind + tier`: kinds sickle 0, hoe 1, ax 2, hammer 3, and watering can 4; tiers basic 0, copper 1, silver 2, gold 3, and mystrile 4. `src/overlay/11_GF_FARM/menu/item_storage.h` describes a stored item, in the toolbox, rucksack, boxes, or fridge, as a 6-byte record that starts with its 2-byte ID. [E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades) confirmed both for the toolbox, and [E026](evidence-log.md#e026-load-saves-with-items-in-every-store) for the refrigerator, the cabinet, the rucksack, and 13 more item IDs. `src/overlay/11_GF_FARM/menu/item_storage.c` draws the store screens, and stacks a seed's or crop's count up to 99. Read on 2026-12-08 at the same commit.
  - **Player and animals.** `src/overlay/11_GF_FARM/people/player.h` names the 4-byte value after money the horse-race medals, and the five 2-byte values at 0x80071A40 tool experience. `src/overlay/11_GF_FARM/animals/animals.h` lays out the animal region as ten chicken records, twenty cow and sheep records of 0xB8 bytes, a pond record, then the dog's and the horse's records of 0xF0 bytes. Each is built on the shared actor record of `src/include/actor.h`: a 2-byte kind, 0 for a free slot, then a 2-byte value, a 9-character name, a 2-byte affection value, and a birthday. `src/include/items.h` gives the kinds: 0x109 a chicken, 0x160 to 0x162 a calf, a young cow, and a cow, 0x164 and 0x165 a lamb and a sheep, 0x15E and 0x15F a pony and a horse. [E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken) and [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse) confirmed the records' kind, name, and affection for chickens, cows, sheep, and the horse. `animals.c`, `chicken.c`, `livestock.c`, `dog.c`, `horse.c`, and `field/pond.c` update the records each night from their flags and counters; [E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set) confirmed the updates it tested, and found that the counter the decompilation names a chicken's pregnancy is its age. Read on 2026-12-08 at the same commit.
  - **Where the game shows them.** `src/overlay/11_GF_FARM/menu/status_pages.c` lists the horse on the first farm status page only when its kind isn't 0, and counts as cattle every record whose kind is 0x160 to 0x163. `src/main/ui/heart.c` draws a heart in some dialogue windows for Karen, Ann, Elli, Mary, and Popuri, villagers 3, 7, 9, 14, and 20, at one of seven levels: 0 below 5,000 affection, 1 from 5,000, 2 from 20,000, then one more for each 10,000 up to 6 from 60,000. `src/overlay/11_GF_FARM/menu/shop_dialogues.c` shows the medals in the medal exchange at the horse race. Hypothesized; read on 2026-12-08 at the same commit.
  - **Event flags.** `src/main/game/event_flags.h` and `event_flags.c` keep the event flags as 37 words of 32 bits, flag n at bit (n mod 32) of word (n div 32), and name about 150 of them. `src/main/game/farm_state.h` puts the words 0x38 bytes into the game's state, at RAM 0x8006C870, and the save code copies them to image offset 0x228C. `src/overlay/11_GF_FARM/world/clock.c` sets the weekday, day, and season flags each morning and clears the first-year flag when the year changes; `world/weather.c` sets the weather flag; `people/villager.c` sets a girl's flag each night when her affection is more than 1,500. [E021](evidence-log.md#e021-read-the-event-flags-of-every-save-so-far) and [E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500) confirmed these; see [Event flags](save-layout.md#event-flags). Read on 2026-12-08 at the same commit.
  - **Affection overnight.** `src/overlay/11_GF_FARM/people/villager.c` lowers a villager's affection or friendship each night, on a 1-in-10 roll, when you didn't talk to them that day, by 200 for a girl's affection. Six villagers never lose it. Hypothesized; read on 2026-12-08 at the same commit. [E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds) saw friendship fall by 1 overnight.
  - **Villagers and letters.** `src/overlay/11_GF_FARM/people/villager.h` numbers the 37 villager records, names each index, and lays out the live record of 0x1D4 bytes. `event/event_commands.c` sets the villagers' birthdays in a new game. `estate.c` queues a New Year letter on the 1st of Spring from each of 11 villagers whose friendship reaches 100, 150, or 200, delays some of them by up to 4 days, and serves the mailbox's queue when you press X at the mailbox. [E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds) confirmed the letters for 10 of the villagers, and found the birthdays it sets in every save; see [Villagers](save-layout.md#villagers). Read on 2026-12-08 at the same commit.
  - **Save image.** The file's type definitions give the layout of the packed block, field by field, with sizes; the image offsets in [Save image](save-layout.md#save-image) add up those sizes. A summary of the file, fetched on 2026-12-08, also said that the game moves the block forward one byte for each 127 bytes, which fits the inserted checksums.
  - **Every region of the save image.** Read verbatim on 2026-12-08 through `gh api` at commit `a2dd23e`, the same commit. The function that packs the save copies each region in the order of the save type, and builds each villager's record from six values of its live record. It copies two 0x18-byte runs from the start of the game's state, at 0x8006C838 and 0x8006C858, not one; and it copies the records that two entries of the runs table point to. It clears the sprite address of each chicken, cow, and sheep, and the three extra chicken records. The save type leaves padding at image offsets 0x213A and 0x60D4 to 0x61FF, and ends at 0x6378. After it inserts the checksum bytes, the game writes a random value to save offset 0x7FFE. The types of each region are in `src/main/game/farm_state.h`, `src/overlay/11_GF_FARM/estate.h`, `people/player.h`, `people/villager.h`, `people/family.h`, `people/harvest_sprites.h`, `animals/`, `field/`, `world/clock.h`, `world/weather.h`, and `src/include/actor.h`. The slot record, in `saveload.c`, holds the date, the farm's name, the player's name, the first 8 bytes of the game's state, and 0x14 once it's filled. [E023](evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far) checked all of these against the saves; see [Save image](save-layout.md#save-image). Hypothesized.

The legal and data policy forbids committing decompiled code. Summarize what it shows and link to the file instead.

To find a file by its name, list the repository's tree at the cited commit: `gh api "repos/coalslav/hmbtn-decomp/git/trees/a2dd23e4554154bb34a4c8a09d1a74b4039028dc?recursive=1" --jq '.tree[].path'`. Shared headers such as `actor.h` are in `src/include/`, and each overlay's headers sit beside its C files, such as `src/overlay/11_GF_FARM/people/harvest_sprites.h`; a guessed path such as `include/actor.h` returns 404.

To find every file that uses a field, search the repository with GitHub's code search, such as `gh api "search/code?q=medal+repo:coalslav/hmbtn-decomp" --jq '.items[].path'`, then read the files it lists. A search for `medal` found the race screen that shows the medals, and one for `affection` found the dialogue heart ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).

To find what an event flag does, search for `event_flag_get(` and the flag's name, then read the function that tests it before you plan a test. A file's name can mislead: `photo_album.c` tests some flags, but only for the ending's dialogue, not to show photos.

### Cheat codes

The codes below are for the North American release. Subtract 0x80000000 from an address to get its offset in a DuckStation RAM dump: the money address 0x80071A5C is dump offset 0x71A5C, where [E003](evidence-log.md#e003-spend-200g-without-saving) and [E005](evidence-log.md#e005-spend-200g-then-save) found money.

- [GameFAQs: Game Shark Codes by JagDogger2525 and puddntater](https://gamefaqs.gamespot.com/ps/397212-harvest-moon-back-to-nature/faqs/54991): version 1.00, 2010. The fullest list: affection for the five marriageable girls, money, medals, earnings, tool levels, shipped counts, inventory slots with a table of item IDs, animal hearts, harvest sprites, stamina, and power berries. It names no region, but its addresses match the next source's.
- [Almar's Guides: CodeBreaker codes (NTSC-U)](https://almarsguides.com/retro/walkthroughs/PS1/Games/HarvestMoonBackToNature/CodeBreaker/) and its [animal codes page](https://almarsguides.com/retro/walkthroughs/ps1/games/harvestmoonbacktonature/codebreaker/animalcodes/): the same addresses and values as the GameFAQs list for every code they share. It's likely not an independent source.
- [GameFAQs: Debug and Gameshark codes by Fragrantradish](https://gamefaqs.gamespot.com/ps/397212-harvest-moon-back-to-nature/faqs/82808): version 1.00, 2026, NTSC-U, tested in DuckStation. Debug flags, a frozen clock, walking speed, and the developers' debug window. It found its codes through the decompilation above.

These addresses relate to the basic fields. The cheat lists give each address and the value written; the size and meaning of each field are hypothesized until tested:

| Field | Live RAM address | What the codes suggest |
| --- | --- | --- |
| Money | 0x80071A5C | "Max money" writes `967F` there and `0098` at 0x80071A5E, together 9,999,999, so money is likely 4 bytes. |
| Medals | 0x80071A60 | Same form as money. |
| Total earnings | 0x800711FC | Same form as money. [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) found that it holds this month's earnings. |
| Tool levels | 0x80071A40 to 0x80071A48 | Sickle, hoe, ax, hammer, and watering can, 2 bytes apart. [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) found that they hold each tool's skill, not its upgrade level. |
| Lumber, fodder, fish food, chicken feed | 0x80070D38, 0x80070D3A, 0x80070D3E, 0x80070D40 | Each set to 999. |
| Shipped counts | 0x800711C4 to 0x800711EC | 21 values, 2 bytes apart, each set to 999. Which item each counts isn't listed. |
| Power berries eaten | 0x800712BC | Set to 10. |
| Maximum stamina | 0x80071A12 | Set to 60. |
| Rucksack level | 0x80071A1E | Set to 2. |
| Girls' affection | Popuri 0x800786B4, Elli 0x80077298, Karen 0x800767A0, Ann 0x80076EF0, Mary 0x80077BBC | Set to values up to 0xFFFF, so likely 2 bytes. |
| Dog and horse hearts | 0x800759FA, 0x80075AEA | Each set to 0xFF. |
| Chickens | From 0x80074302, every 0xB4 bytes | Four listed. 0xB4 is the chicken record size in the decompilation's save code. |
| Cows and sheep | From 0x80074A0A, every 0xB8 bytes | Twenty listed. 0xB8 is the livestock record size in the decompilation's save code. |
| Harvest sprites' affection | From 0x8007A64E, every 0xF8 bytes | Seven listed. Seven records of 0xF8 bytes make the 0x6C8-byte region the decompilation saves from 0x8007A638. |

No cheat list found gives the date (year, season, day).

### Guides

- [GameFAQs: cheats page](https://gamefaqs.gamespot.com/ps/397212-harvest-moon-back-to-nature/cheats): where to find each of the ten power berries, and one more, and the shipping totals that unlock extra seeds and items. Useful for the collectibles and shipping groups.
- [Almar's Guides: Karen](https://almarsguides.com/retro/walkthroughs/ps1/games/harvestmoonbacktonature/girls/karen/): affection is 0 to 65,535 points, and the heart color changes at 5,000, 20,000, 30,000, 40,000, 50,000, and 60,000. It also gives the points a gift adds. The GameFAQs code list sets different values for some colors, such as 15,000 for blue, so the thresholds are unconfirmed. [E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves) found a different color for each of the decompilation's seven levels, which use the same thresholds, but tested no value near a threshold.
- [RPGClassics: Back to Nature events](https://shrines.rpgclassics.com/psx/hmbtn/events.shtml): a partial list of heart events and rival events, with the heart color each needs. A starting point for event flags.

### Related games

- [Data Crystal: Harvest Moon: Friends of Mineral Town memory map](https://datacrystal.tcrf.net/wiki/Harvest_Moon:_Friends_of_Mineral_Town/RAM_map): a memory map of the Game Boy Advance remake. Its addresses don't apply to this game, but its field list suggests what to look for.

### Not yet read

- [GameFAQs guide list](https://gamefaqs.gamespot.com/ps/397212-harvest-moon-back-to-nature/faqs): its full guides, a calendar guide, a save guide for animal transfers, a rival event guide, and a Pro Action Replay code list, which may be for the European release.
- Cheat pages on GameRevolution, SuperCheats, and CheatCC refused the web fetch tool's connections. GameFAQs opened in the in-app browser.
- Data Crystal has no page for this game: both the game page and a memory map page returned 404.
- The [TCRF page for this game](https://tcrf.net/Harvest_Moon:_Back_to_Nature) returned text addressed to AI agents instead of game content when fetched on 2026-12-08. Nothing from it is used.

## Open questions

- How many memory card blocks does one save use? Answered: four blocks, 32,768 bytes, chained as blocks 1 to 4 at card offsets 0x2000 to 0x9FFF on the card copies of E001 to E005 ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)). The game fills all 32,768 bytes ([E001](evidence-log.md#e001-match-ram-to-the-first-save)). Byte 0x03 of the save's title frame is 4 on every copy; psx-spx calls this byte the icon block count and gives 1 or 2 as its usual values, while the decompilation's save code writes 4 there as the save's block count, and never reads it (see [Decompilation](#decompilation), [E024](evidence-log.md#e024-read-the-title-frame-and-slot-record-of-every-save)). Its meaning stays hypothesized.
- Does the save copy the game's memory directly? Answered: the game builds the whole save in one RAM buffer and writes it unchanged ([E001](evidence-log.md#e001-match-ram-to-the-first-save)). That buffer isn't where the game keeps its live values: the game reuses it after saving ([E003](evidence-log.md#e003-spend-200g-without-saving)). Most of the save is a packed copy of fixed RAM regions, with a checksum byte inserted after every 127 bytes; see [Save image](save-layout.md#save-image).
- Does the save have a checksum, and how is it computed? Answered; see [Checksum](save-layout.md#checksum).
- What does save offset 0x7FFE hold? It's the only nonzero data byte in the last chunk, and it changed in every new save of E004 and E005. Answered from the decompilation: a random value that the game writes on each save and never reads (see [Decompilation](#decompilation); hypothesized).
- Why did one girl's affection fall by 200 overnight, Elli's in [E014](evidence-log.md#e014-save-test-values-written-to-ram) and Popuri's in [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields), when the other four girls' values stayed as written? The decompilation lowers a girl's affection by 200 on a 1-in-10 roll each night that you don't talk to her; see [Decompilation](#decompilation). Hypothesized: no experiment has tested the roll.
- Where does the save record the heart events you've seen? Unknown: the decompilation names no event flag for them.
- Where does the save keep each tool's upgrade level? Answered: in the tool's item ID, wherever the tool is kept; see [Stored item](save-layout.md#stored-item) ([E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades)).

## Moving the farmer

In the farmhouse, the D-pad doesn't follow the screen: Right raises X, Up raises Z, and the farmer's sprite turns along the room's diagonals. To steer him in a script, use `steer` with his position from RAM, instead of judging it from the picture. From a standstill he moves 41 units at a time, and a press of 1 or 2 frames only turns him, so give `steer` `--tolerance 21`. Running with Circle hardly helps on short legs: it took 40 frames on a leg of 740 units, as walking did, 53 instead of 58 on one of 950, and 63 instead of 84 on one of 1,640. To save, stand him at X −1115, Z −607, facing Left (1), and press X to open the diary next to the bed ([E011](evidence-log.md#e011-save-under-pcsx-redux-steered-by-position)). "Make diary entry and then sleep" sleeps before it saves, so the save holds the next day: the day and the weekday are one higher than the clock showed ([E014](evidence-log.md#e014-save-test-values-written-to-ram)).

When you save over a diary, the game asks whether to overwrite it with the cursor on "No". Press Up, then X ([E022](evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500)). To keep the loaded save, choose an empty diary instead: Down, then X. The game saves without asking ([E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).

In the house at level 1, the door is in the right wall too: steer the farmer to X 791, Z 627, then X 1300, Z 250, then X 2900, Z −850, and press Right for 40 frames. Going in from the farm puts him at X 3035, Z −842. To save in that house, stand at X −2735, Z −603, facing Left, beside the bed, and press X at the diary. From the kitchen, steer to X −1100, Z 1000, then X 791, Z 627, X 135, Z 627, X −152, Z 627, X −152, Z 258, X −1100, Z 135, X −1100, Z −603, and X −2735, Z −603. The table blocks a straight walk from X 791, Z 258 to X −152 ([E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)).

Just after a diary loads, the farmer can ignore the first presses, so `steer` stops short where he stands. Run it again until he moves; in E027 that took two or three runs ([E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).

To go back into the farmhouse, steer the farmer to X −4300, Z 4032, press Left until he stops at the door, at X −4628, and press X. He can't open the door with an item in his hands: press R2 first to put it in the rucksack. Leaving the house puts him outside at X −4464, Z 4032 ([E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).

To leave the first farmhouse, steer the farmer to X 1300, Z −900 and press Right for 40 frames: the door is in the room's right wall, and the mat in front of it doesn't open it. Pressing Down or Right elsewhere along the mat stops him at the wall, at Z −1099 or X 1468. Wait for a screenshot over 60 KB before you read RAM or steer again: `steer` started during the change of scene walked the farmer across the farm ([E041](evidence-log.md#e041-load-a-save-with-the-harvest-sprites-other-fields-edited)).

## Load a diary

To load a diary from the title screen in PCSX-Redux, press Start on "PRESS START BUTTON", choose CONTINUE, then "MEMORY CARD slot 1", then the diary. Wait 300 to 600 frames after each choice: the game ignores buttons pressed while the screen changes. If Start seems to do nothing, take a screenshot before you press on, because the title screen can still be fading in.

From a fresh start of PCSX-Redux, these `redux-control` steps reached the diary list every time in [E025](evidence-log.md#e025-load-saves-with-an-edited-slot-record): `wait:2400 START wait:300 START wait:300 CROSS wait:800 CROSS wait:600`. Take a screenshot at the end, and press `CROSS` again to load Diary 1. When the card holds no loadable diary, the game says so instead of showing the list.

The diary list comes from the save's [slot record](save-layout.md#slot-record), and the save's title, such as "Yr 2 Winter", from the title frame; the game writes both when it saves, from the date ([E024](evidence-log.md#e024-read-the-title-frame-and-slot-record-of-every-save)). They don't change when you edit the date fields in the save image, so read an edited date from the clock after loading ([E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)), or edit the slot record's date too. The game loads the image's date, not the slot record's ([E025](evidence-log.md#e025-load-saves-with-an-edited-slot-record)).

## Edit the clock and the position

The game loads the hour and the minute from the save, so an edited save can start late in the day: one at 4:30 PM loaded at that time, and the shipper came at 5:00 PM. The clock doesn't run indoors, so wait outside. The game doesn't load the farmer's position: it puts him at the house's wake spot, X −90, Z 541 in the first house and X 791, Z 258 in the house at level 1 ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E031](evidence-log.md#e031-load-a-larger-house-without-its-flag-and-fill-a-coop-feed-bin)).

## Add an animal to a save

To test a field of an animal that the farm doesn't have, fill its empty record instead of buying one. Set only the kind at byte 0, the name at byte 4, with `FF FF` after it, and the hearts value at byte 0x16, then fix the checksums. The game loaded a cow, a sheep, and a horse made this way, and listed each one; the positions and other values could stay 0 ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)). For a sheep or a lamb, also set flag bit 16, the byte at 0x36 to 1, or the night updates it as a cow. For a chicken, set its age in days at byte 0xB0: the game makes it a chick below 10, whatever kind you write ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)). Names use one 2-byte character each: capital letters count from 0 for A, and small letters from 0x20 for a ([E017](evidence-log.md#e017-buy-a-chicken)).

## Read the fields on screen

Press Start to open the farm status screens, and press Right to turn the page. The pages show money, feed, and the dog's hearts; the shipped counts; the harvest sprites' hearts on the "Help" page; this month's earnings and expenses; and each tool's skill on the "Level" page. Some pages appear only when the farm has what they list: a list of the chickens, with each one's name and hearts, appears once the farm has a chicken ([E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken)), and lists of the cows and of the sheep follow it once the farm has them. The horse appears on the first page, below the dog ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)). The animal lists show each animal's birthday and its age as "Age", and a red heart on a pregnant cow's or sheep's icon ([E028](evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)). The first page also shows the farm's and the player's names, the power berries eaten as red berries, a building score of 20% for each building level, the number of recipes, and a mark for each of six estate flags; the earnings page labels the three past seasons too ([E030](evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)). Turn through every page with Right or Left before you decide that a field isn't shown. The lists come before the "Help" page, so its place moves: on card copy 010, with one chicken, it's Start and then Right three times ([E041](evidence-log.md#e041-load-a-save-with-the-harvest-sprites-other-fields-edited)). Select opens the town map instead, and Circle closes it. The toolbox opens from the chest in the farmhouse: stand at X 1017, Z 705, facing Right, and press X ([E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)).

To cook, in the house at level 1, steer the farmer to X 791, Z 627, then X −1100, Z 1000, then X −2550, Z 996, face Up, and press X at the stove; X −1950 works too. Choose "Cook dish" and then "Follow a recipe" to list the cooking records. Triangle shows a record and Circle goes back to the list, with the cursor on its first entry. The farmer must have empty hands, so stow a dish with R2 before you cook again ([E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)).

Close a store screen, such as the toolbox or the icebox, with Start: Circle doesn't close it, and the presses that follow move its cursor instead ([E031](evidence-log.md#e031-load-a-larger-house-without-its-flag-and-fill-a-coop-feed-bin)). The refrigerator and the cabinet are in the kitchen of the house at level 1. In that house, stand at X −1587, Z 996, facing Up, for the refrigerator, and at X −685, Z 1078, facing Up, for the cabinet, and press X. Steer the farmer to X 791, Z 627 first, with Up, so that he doesn't catch on the table. On a store screen, Triangle names the item under the cursor, and moving past the last column turns the page; Start closes the screen ([E026](evidence-log.md#e026-load-saves-with-items-in-every-store)). The bookshelf opens the options menu: at X 422, Z 1119 in the house at level 1, and at X −860, Z 1135, facing Up, in the first house. Pressing X at the TV, right of the bookshelf, turns it on instead; press Circle until its text closes. The menu's Configuration page shows the four saved settings, each one's current value undimmed. The first status page lists the wife and the child below the player, once you have them ([E032](evidence-log.md#e032-load-a-save-with-the-options-a-wife-and-a-child-edited-and-test-the-day-counters)).

To read the medals, go to the horse race in Rose Square on the 18th of Spring, the date that fan guides give; the race shows how many medals you have. An edited save can start on that day: set the day to 17 and the weekday to match ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).

Popuri is in the Poultry Farm's house in the afternoon, at about X 1390, Z −1024: enter it by the steps below its sign, pressing Up. At the horse race, Rose Square opens at 10:00 AM; earlier, the Mayor sends the farmer back out. The counter's seller is reached from the square's north side: stand at about X −2458, Z 2324, facing Up, and press X. The race's bets board shows the medals ([E036](evidence-log.md#e036-read-the-medals-the-shipped-value-and-the-past-ledgers-past-3-bytes)). Avoid festival days for talking to the girls: on the horse race's day, an event held the square and the crowd hemmed the farmer in. Press X for 3 frames to talk; a longer press can close the text at once. To test her heart at several values in one visit, write her affection to RAM address 0x800786B4 before each talk ([E035](evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes)).

To read a girl's affection, talk to her: while her text waits for a button, a heart at the lower right of the text box shows her level by its color ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).

To read a villager's friendship, read the New Year letter that the villager sends. Set the date to the 30th of Winter, sleep, and read the mailbox on the 1st of Spring. To leave the farmhouse, steer the farmer to X 1386, Z −1017 and press Right. Outside, steer him to X −4792, Z 3007, the spot right of the red mailbox, face Left, and press X. Each X shows the next page, and a letter ends with its senders' names. Wait about 150 frames after each X before a screenshot, because the text box fills in slowly. The letters that wait a few days stay in the save's second message queue, and you can copy them to the mailbox's queue in RAM to read them that morning ([E027](evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).

## Find an event's done flag

Each event sets its own done flag when it starts, so to find which flag an event sets, read the 0x94 bytes of the flags from RAM address 0x8006C870 before the event and while it runs, and compare them. To reach the Poultry Farm, leave the farm by its north edge at X −3562: steer the farmer to X −3562, Z 5000, and press Up until the road loads. On the road, press Right for 80 frames, Up for 80, Right for 80, Down for 25, and Right until the Poultry Farm loads. On the 5th of Spring of the first year, its event of Popuri and Rick played as you entered, at 11:20 AM and again at 12:20 PM once its done flag was cleared. By the time 30 presses of X had run through the event, the clock read 2:20 PM, so start an event early in its time window. To clear a flag mid-session, write its byte with `ReduxClient.write_ram` from `retrosave.emulator_link` ([E034](evidence-log.md#e034-clear-and-set-the-done-flags-of-events)).

## Read the field

To use a tool, hold Square; `redux-control SQUARE:90` charges it for 90 frames and swings it on release. A tool whose modifier isn't its upgrade level, or one held past its charge for about 61 frames, can leave the farmer stuck in the swing for good, with the clock still running. Writing the idle mode, 1, to his mode at RAM 0x80071A3C didn't free him, so load the card again. Save edits to the farm before you try a tool ([E042](evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)).

The field lies beside the farmhouse: tile (row r, column c) has its centre at X −4200 + 400c, Z 1400 − 400r, so row 0, along Z 1400, is the row nearest the house. Outside, the D-pad follows the same axes as indoors, and the screen shows a row of tiles as a line running from upper left to lower right. To see the first dozen tiles of rows 0 to 3, steer the farmer to Z 1777, just north of the field, at X −3400 or −1800. To pick a crop, stand on the tile north of it, within about 330 units of its centre, face Down, and press X. X picked a cucumber from 285 and 326 units away, and did nothing from 367 ([E029](evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).

## Evidence

See [the evidence log](evidence-log.md).
