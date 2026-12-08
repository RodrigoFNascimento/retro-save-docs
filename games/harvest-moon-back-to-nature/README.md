# Harvest Moon: Back to Nature

This folder documents the save layout of Harvest Moon: Back to Nature for the PlayStation. The checksum is verified, and so are the basic fields that the game shows on screen: the date, money, feed, shipped counts, earnings, tool skill, tool upgrades, the records of chickens, cows, sheep, and the horse, and the hearts of the dog, the harvest sprites, and the farm animals, the medals, and the girls' affection. The save's layout is hypothesized; see [Save layout](#save-layout) and [Fields](#fields).

## Save on the card

One save takes four memory card blocks, 32,768 bytes, with the filename `BASLUS-01115-FARM0` ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)). Extract it with [`extract-save`](../../docs/tooling.md#extract-a-save-from-a-memory-card). Save offsets in this folder count from the start of the save's first block, its title frame, which starts with `SC`.

## Checksum

The game checks these bytes when it loads a save, and refuses a save that fails them with a message that the diary is damaged ([E008](evidence-log.md#e008-find-the-checksum-on-the-card-copies), [E009](evidence-log.md#e009-load-edited-saves-to-test-the-checksum)). The save is split into 256 chunks of 128 bytes:

- **Chunk checksums.** For each chunk from 4 to 255, save offsets 0x200 to 0x7FFF, the chunk's last byte is the XOR of its first 127 bytes. Chunks 0 to 3 are the title and icon frames, which have no game checksum.
- **Combined checksum.** Save offset 0x238 holds the XOR of the last bytes of chunks 5 to 255. It sits in chunk 4, the slot record that the decompilation describes, so chunk 4's own checksum at 0x27F covers it.

To fix the checksums after you edit a save, recompute them in this order: the chunk checksums of chunks 5 to 255, then the combined checksum at 0x238, then chunk 4's checksum at 0x27F. Status: verified.

## Save layout

From chunk 5 on, the save holds one packed block of game data, with a checksum byte inserted after every 127 bytes ([E012](evidence-log.md#e012-map-the-save-to-the-games-memory)). This page calls the block without its checksums the save image. Image offset `i` is at save offset:

```
0x280 + 128 * (i div 127) + (i mod 127)
```

So a field's distance from the start of the image is fixed, but its save offset isn't: a record that repeats every 0xB4 bytes in the image doesn't repeat every 0xB4 bytes in the save, and a field can be split by a checksum byte. Work in image offsets, and convert at the end.

The image is 0x6378 bytes, save offsets 0x280 to 0x66BF. The rest of the save, to 0x7FFD, holds zeros and checksums. Most of the image is copied from fixed regions of RAM, so a field's image offset is its RAM address minus the region's address, plus the region's image offset. Status: hypothesized; [E014](evidence-log.md#e014-save-test-values-written-to-ram) found all 38 test values that it wrote into these regions at the offsets this predicts, three of them changed overnight: the day, the weekday, and the dog's value.

| Image offset | Save offset | RAM address | Size | What the decompilation calls it |
| --- | --- | --- | --- | --- |
| 0x0000 | 0x0280 | 0x800742EC | 0x1F34 | Animals |
| 0x1F34 | 0x21F2 | None | 0x206 | Villager records, 37 of 14 bytes |
| 0x213C | 0x23FE | 0x8004FD6C | 0xF0 | Not named in the list of regions |
| 0x222C | 0x24F0 | 0x8004FF4C | 0x30 | Not named in the list of regions |
| 0x225C | 0x2521 | 0x8006C840 | 0xC4 | Part of the flags and event flags region, which it starts at 0x8006C838 |
| 0x2320 | 0x25E6 | 0x80070CC0 | 0xD40 | Clock and farm |
| 0x3060 | 0x3341 | 0x80071A00 | 0x3FC | Player |
| 0x345C | 0x3745 | 0x80071DFC | 0x2328 | Field tiles |
| 0x5784 | 0x5AB4 | 0x80074124 | 0x188 | Not named |
| 0x590C | 0x5C3F | 0x800742AC | 0x40 | Requests |
| 0x594C | 0x5C80 | 0x8007A5C4 | 0x74 | Not named |
| 0x59C0 | 0x5CF4 | 0x8007A638 | 0x6C8 | Harvest sprites |
| 0x6088 | 0x63CA | 0x8007AD00 | 0x178 | Weather, options, and rival weddings |
| 0x6200 | 0x6545 | 0x8007AE78 | 0x108 | Days |
| 0x6308 | 0x664F | 0x8007AF80 | 0x24 | Not named |
| 0x632C | 0x6673 | 0x8007AFA4 | 0x34 | Family |
| 0x6360 | 0x66A8 | 0x8007AFD8 | 0x18 | Ending |

Villager record `n` starts at image offset `0x1F34 + 14 * n`, where `n` is the villager's index: Karen 3, Ann 7, Elli 9, Mary 14, and Popuri 20. Its byte 6, a 2-byte value, is the villager's affection. The decompilation names its first 4 bytes the birthday, then friendship, affection, and three more 2-byte values ([E012](evidence-log.md#e012-map-the-save-to-the-games-memory)).

## Versions

Record the release each experiment uses. Regional releases may differ.

| Release | Serial | Redump entry | Used in experiments |
| --- | --- | --- | --- |
| North America, original edition | SLUS-01115 | [Disc 86](http://redump.org/disc/86/) | E001 to E020 |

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
  - **Checksum.** The game splits the save into 128-byte chunks. For chunks 5 to 255, starting at save offset 0x280, each chunk's last byte is the XOR of its first 127 bytes. The XOR of all those chunk checksums is stored in a separate 128-byte slot record, and the last byte of chunk 4, save offset 0x27F, is the XOR of that record's first 127 bytes. The game refuses to load a save when any of these checks fails. This fits the chunk-checksum pattern of [E004](evidence-log.md#e004-save-again-from-the-same-save-state). [E008](evidence-log.md#e008-find-the-checksum-on-the-card-copies) found the slot record at chunk 4, and [E009](evidence-log.md#e009-load-edited-saves-to-test-the-checksum) confirmed the scheme in the game; see [Checksum](#checksum).
  - **Packing.** To save, the game copies fixed regions of live RAM into the save buffer, plus a 14-byte record for each villager that holds birthday, friendship, and affection. One region is 0x3FC bytes from address 0x80071A00, which holds the money address below. This explains the packed copy near dump offset 0x71A00 that [E001](evidence-log.md#e001-match-ram-to-the-first-save) and [E003](evidence-log.md#e003-spend-200g-without-saving) found. Other regions start at 0x8006C838 (flags and event flags), 0x80070CC0 (clock and farm), 0x800742EC (chickens and livestock), 0x8007A638 (harvest sprites), and 0x8007AE78 (days).
  - **Items and tools.** `src/include/items.h` numbers the items, with 0 for an empty slot. It gives each farm tool the ID `1 + 5 × kind + tier`: kinds sickle 0, hoe 1, ax 2, hammer 3, and watering can 4; tiers basic 0, copper 1, silver 2, gold 3, and mystrile 4. `src/overlay/11_GF_FARM/menu/item_storage.h` describes a stored item, in the toolbox, rucksack, boxes, or fridge, as a 6-byte record that starts with its 2-byte ID. [E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades) confirmed both for the toolbox. Read on 2026-12-08 at the same commit.
  - **Player and animals.** `src/overlay/11_GF_FARM/people/player.h` names the 4-byte value after money the horse-race medals, and the five 2-byte values at 0x80071A40 tool experience. `src/overlay/11_GF_FARM/animals/animals.h` lays out the animal region as ten chicken records, twenty cow and sheep records of 0xB8 bytes, a pond record, then the dog's and the horse's records of 0xF0 bytes. Each is built on the shared actor record of `src/include/actor.h`: a 2-byte kind, 0 for a free slot, then a 2-byte value, a 9-character name, a 2-byte affection value, and a birthday. `src/include/items.h` gives the kinds: 0x109 a chicken, 0x160 to 0x162 a calf, a young cow, and a cow, 0x164 and 0x165 a lamb and a sheep, 0x15E and 0x15F a pony and a horse. [E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken) and [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse) confirmed the records' kind, name, and affection for chickens, cows, sheep, and the horse. Read on 2026-12-08 at the same commit.
  - **Where the game shows them.** `src/overlay/11_GF_FARM/menu/status_pages.c` lists the horse on the first farm status page only when its kind isn't 0, and counts as cattle every record whose kind is 0x160 to 0x163. `src/main/ui/heart.c` draws a heart in some dialogue windows for Karen, Ann, Elli, Mary, and Popuri, villagers 3, 7, 9, 14, and 20, at one of seven levels: 0 below 5,000 affection, 1 from 5,000, 2 from 20,000, then one more for each 10,000 up to 6 from 60,000. `src/overlay/11_GF_FARM/menu/shop_dialogues.c` shows the medals in the medal exchange at the horse race. Hypothesized; read on 2026-12-08 at the same commit.
  - **Save image.** The file's type definitions give the layout of the packed block, field by field, with sizes; the image offsets in [Save layout](#save-layout) add up those sizes. A summary of the file, fetched on 2026-12-08, also said that the game moves the block forward one byte for each 127 bytes, which fits the inserted checksums. The body of the function that packs the save couldn't be read verbatim, so the order of the copies comes from [E012](evidence-log.md#e012-map-the-save-to-the-games-memory), not from the code.

The legal and data policy forbids committing decompiled code. Summarize what it shows and link to the file instead.

To find every file that uses a field, search the repository with GitHub's code search, such as `gh api "search/code?q=medal+repo:coalslav/hmbtn-decomp" --jq '.items[].path'`, then read the files it lists. A search for `medal` found the race screen that shows the medals, and one for `affection` found the dialogue heart ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).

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

- How many memory card blocks does one save use? Answered: four blocks, 32,768 bytes, chained as blocks 1 to 4 at card offsets 0x2000 to 0x9FFF on the card copies of E001 to E005 ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)). The game fills all 32,768 bytes ([E001](evidence-log.md#e001-match-ram-to-the-first-save)). Byte 0x03 of the save's title frame is 4 on every copy; psx-spx calls this byte the icon block count and gives 1 or 2 as its usual values, while the decompilation names it the save's block count (see [Decompilation](#decompilation)). Its meaning stays hypothesized.
- Does the save copy the game's memory directly? Answered: the game builds the whole save in one RAM buffer and writes it unchanged ([E001](evidence-log.md#e001-match-ram-to-the-first-save)). That buffer isn't where the game keeps its live values: the game reuses it after saving ([E003](evidence-log.md#e003-spend-200g-without-saving)). Most of the save is a packed copy of fixed RAM regions, with a checksum byte inserted after every 127 bytes; see [Save layout](#save-layout).
- Does the save have a checksum, and how is it computed? Answered; see [Checksum](#checksum).
- What does save offset 0x7FFE hold? It's the only nonzero data byte in the last chunk, and it changed in every new save of E004 and E005. Unknown.
- Why did one girl's affection fall by 200 overnight, Elli's in [E014](evidence-log.md#e014-save-test-values-written-to-ram) and Popuri's in [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields), when the other four girls' values stayed as written? Unknown.
- Where does the save keep each tool's upgrade level? Answered: in the tool's item ID, wherever the tool is kept; see [Fields](#fields) ([E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades)).

## Fields

| Field | Save offset | Live RAM (dump offset) | Status | Evidence |
| --- | --- | --- | --- | --- |
| Money | 0x339E, 4 bytes, little-endian | 0x71A5C | Verified; the farm status screen shows at most 9,999,999 | [E003](evidence-log.md#e003-spend-200g-without-saving), [E005](evidence-log.md#e005-spend-200g-then-save), [E009](evidence-log.md#e009-load-edited-saves-to-test-the-checksum), [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Year, counted from 0 | 0x2617, 2 bytes | 0x70CF0 | Verified | [E013](evidence-log.md#e013-find-the-date), [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Season: 0 Spring, 1 Summer, 2 Fall, 3 Winter | 0x2619, 2 bytes | 0x70CF2 | Verified | [E013](evidence-log.md#e013-find-the-date), [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Day of the season, counted from 0 | 0x261B, 2 bytes | 0x70CF4 | Verified | [E013](evidence-log.md#e013-find-the-date), [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Weekday, 0 for Sunday | 0x261D, 2 bytes | 0x70CF6 | Verified | [E013](evidence-log.md#e013-find-the-date), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Medals | 0x33A2, 4 bytes | 0x71A60 | Verified: the horse race shows the value | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields), [E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves) |
| This month's earnings | 0x2B2D, 4 bytes | 0x711FC | Verified; the cheat list calls it total earnings | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| This month's expenses | 0x2B31, 2 bytes or more | 0x71200 | Hypothesized; rose by the chicken's price | [E017](evidence-log.md#e017-buy-a-chicken) |
| Tool upgrade level, as part of each tool's item ID | Toolbox records of 6 bytes from 0x27EC, each starting with a 2-byte item ID; the tools started at 0x27EC, 0x27F2, 0x27F8, 0x27FE, and 0x2805 | 0x70EC2, every 6 bytes | Verified for these slots: the ID is `1 + 5 × kind + tier`, with kinds sickle 0, hoe 1, ax 2, hammer 3, watering can 4, and tiers basic 0 to mystrile 4 | [E016](evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades) |
| Tool skill: sickle, hoe, ax, hammer, watering can | 0x3382, 0x3384, 0x3386, 0x3388, 0x338A, 2 bytes each | 0x71A40 to 0x71A48 | Verified; the "Level" page shows 6,000 as 100%; the cheat list calls these tool levels | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Lumber, fodder, fish food, chicken feed | 0x265F, 0x2661, 0x2665, 0x2667, 2 bytes each | 0x70D38, 0x70D3A, 0x70D3E, 0x70D40 | Verified | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Shipped counts, 21 items | 0x2AF4 to 0x2B1D, 2 bytes each; see [Shipped items](#shipped-items) | 0x711C4 to 0x711EC | Verified | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Villager affection | Byte 6 of villager record `n`: Karen 0x2223, Ann 0x225B, Elli 0x2277, Mary 0x22BE, Popuri 0x2313, 2 bytes each | Karen 0x767A0, Ann 0x76EF0, Elli 0x77298, Mary 0x77BBC, Popuri 0x786B4 | Verified: the heart in the girl's dialogue changes color with the value, black below 5,000, purple from 5,000, blue from 20,000, green from 30,000, yellow from 40,000, orange from 50,000, and red from 60,000; the exact thresholds are hypothesized | [E012](evidence-log.md#e012-map-the-save-to-the-games-memory), [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields), [E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves) |
| Dog's hearts value | 0x19BC, 1 byte | 0x759FA | Verified; the farm status screen shows one heart for each 25; falls overnight | [E014](evidence-log.md#e014-save-test-values-written-to-ram), [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Horse | A record of 0xF0 bytes at image offset 0x17E8, save offset 0x1A98: kind at byte 0, 2 bytes, 0x15F for a horse and 0 for none; name at byte 4; hearts value at byte 0x16, save offset 0x1AAE, 2 bytes | 0x75AD4; hearts value 0x75AEA | Verified: the first farm status page lists the horse by name, with one heart for each 25 | [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse) |
| Chickens | Records of 0xB4 bytes from image offset 0, save offset 0x280: kind at byte 0, 2 bytes, 0x109 for a chicken and 0 for none; name at byte 4, 9 characters of 2 bytes; hearts value at byte 0x16, 2 bytes | From 0x742EC | Verified for the first two records: the farm status screen counts each record of kind 0x109, and its chicken list shows the name and one heart for each 25 | [E017](evidence-log.md#e017-buy-a-chicken), [E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken) |
| Cows and sheep | Records of 0xB8 bytes from image offset 0x708, save offset 0x996: kind at byte 0, 2 bytes, 0x162 for a cow, 0x165 for a sheep, and 0 for none; name at byte 4; hearts value at byte 0x16, 2 bytes | From 0x749F4 | Verified for the first two records: the farm status screen counts the cows and the sheep, and lists each with its name and one heart for each 25 | [E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse) |
| Harvest sprites' affection | Records of 0xF8 bytes from image offset 0x59D6, save offset 0x5D0B, in the order Chef, Nappy, Timid, Hoggy, Staid, Bold, Aqua | From 0x7A64E | Verified for values up to 255, so 1 byte is hypothesized; the "Help" page shows one heart for each 25 | [E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields) |
| Farmer's facing | Unknown | 0x71A38, 1 byte: 0 Down, 1 Left, 2 Up, 3 Right | Verified in live RAM | [E010](evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram), [E011](evidence-log.md#e011-save-under-pcsx-redux-steered-by-position) |
| Farmer's position | 0x3443, hypothesized; every save so far holds the position after loading | 0x71B00, three signed 32-bit values: X, height, Z | Verified in live RAM; save offset hypothesized | [E010](evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram), [E011](evidence-log.md#e011-save-under-pcsx-redux-steered-by-position) |

For the records of chickens, livestock, and harvest sprites, convert each record's image offset to a save offset with the formula in [Save layout](#save-layout); the save offset given is the first record's.

### Shipped items

The 21 shipped counts are in the order the "Amount shipped" page shows them, reading across each row. Count `k` is at image offset `0x2824 + 2 * k`. The checksum byte at save offset 0x2AFF splits the sixth count, tomato, between 0x2AFE and 0x2B00. The page's icons, in order: turnip, potato, cucumber, strawberry, cabbage, tomato, corn, onion, pumpkin, pineapple, eggplant, carrot, sweet potato, spinach, green pepper, egg, milk, wool, mayonnaise, cheese, and yarn ([E014](evidence-log.md#e014-save-test-values-written-to-ram)). The names come from the icons and are hypothesized.

## Moving the farmer

In the farmhouse, the D-pad doesn't follow the screen: Right raises X, Up raises Z, and the farmer's sprite turns along the room's diagonals. To steer him in a script, press a direction for a few frames and read his position from RAM after each press, instead of judging it from the picture. To save, stand him at X −1115, Z −607, facing Left (1), and press X to open the diary next to the bed ([E011](evidence-log.md#e011-save-under-pcsx-redux-steered-by-position)). "Make diary entry and then sleep" sleeps before it saves, so the save holds the next day: the day and the weekday are one higher than the clock showed ([E014](evidence-log.md#e014-save-test-values-written-to-ram)).

## Load a diary

To load a diary from the title screen in PCSX-Redux, press Start on "PRESS START BUTTON", choose CONTINUE, then "MEMORY CARD slot 1", then the diary. Wait 300 to 600 frames after each choice: the game ignores buttons pressed while the screen changes. If Start seems to do nothing, take a screenshot before you press on, because the title screen can still be fading in.

The diary list and the save's title, such as "Yr 2 Winter", come from the save's title frame, which the game writes when it saves. They don't change when you edit the date fields, so read an edited date from the clock after loading ([E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)).

## Add an animal to a save

To test a field of an animal that the farm doesn't have, fill its empty record instead of buying one. Set only the kind at byte 0, the name at byte 4, with `FF FF` after it, and the hearts value at byte 0x16, then fix the checksums. The game loaded a cow, a sheep, and a horse made this way, and listed each one; the positions and other values could stay 0 ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)). Names use one 2-byte character each: capital letters count from 0 for A, and small letters from 0x20 for a ([E017](evidence-log.md#e017-buy-a-chicken)).

## Read the fields on screen

Press Start to open the farm status screens, and press Right to turn the page. The pages show money, feed, and the dog's hearts; the shipped counts; the harvest sprites' hearts on the "Help" page; this month's earnings and expenses; and each tool's skill on the "Level" page. Some pages appear only when the farm has what they list: a list of the chickens, with each one's name and hearts, appears once the farm has a chicken ([E018](evidence-log.md#e018-load-an-edited-save-with-a-second-chicken)), and lists of the cows and of the sheep follow it once the farm has them. The horse appears on the first page, below the dog ([E019](evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)). Turn through every page with Right or Left before you decide that a field isn't shown. The toolbox opens from the chest in the farmhouse: stand at X 1017, Z 705, facing Right, and press X ([E015](evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)).

To read the medals, go to the horse race in Rose Square on the 18th of Spring, the date that fan guides give; the race shows how many medals you have. An edited save can start on that day: set the day to 17 and the weekday to match ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).

To read a girl's affection, talk to her: while her text waits for a button, a heart at the lower right of the text box shows her level by its color ([E020](evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).

## Evidence

See [the evidence log](evidence-log.md).
