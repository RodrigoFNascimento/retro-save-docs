# Harvest Moon: Back to Nature

This folder documents the save layout of Harvest Moon: Back to Nature for the PlayStation. The checksum and the money field are verified; see [Checksum](#checksum) and [Fields](#fields).

## Save on the card

One save takes four memory card blocks, 32,768 bytes, with the filename `BASLUS-01115-FARM0` ([E007](evidence-log.md#e007-isolate-the-save-on-the-card)). Extract it with [`extract-save`](../../docs/tooling.md#extract-a-save-from-a-memory-card). Save offsets in this folder count from the start of the save's first block, its title frame, which starts with `SC`.

## Checksum

The game checks these bytes when it loads a save, and refuses a save that fails them with a message that the diary is damaged ([E008](evidence-log.md#e008-find-the-checksum-on-the-card-copies), [E009](evidence-log.md#e009-load-edited-saves-to-test-the-checksum)). The save is split into 256 chunks of 128 bytes:

- **Chunk checksums.** For each chunk from 4 to 255, save offsets 0x200 to 0x7FFF, the chunk's last byte is the XOR of its first 127 bytes. Chunks 0 to 3 are the title and icon frames, which have no game checksum.
- **Combined checksum.** Save offset 0x238 holds the XOR of the last bytes of chunks 5 to 255. It sits in chunk 4, the slot record that the decompilation describes, so chunk 4's own checksum at 0x27F covers it.

To fix the checksums after you edit a save, recompute them in this order: the chunk checksums of chunks 5 to 255, then the combined checksum at 0x238, then chunk 4's checksum at 0x27F. Status: verified.

## Versions

Record the release each experiment uses. Regional releases may differ.

| Release | Serial | Redump entry | Used in experiments |
| --- | --- | --- | --- |
| North America, original edition | SLUS-01115 | [Disc 86](http://redump.org/disc/86/) | E001 to E011 |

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

The legal and data policy forbids committing decompiled code. Summarize what it shows and link to the file instead.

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
| Total earnings | 0x800711FC | Same form as money. |
| Tool levels | 0x80071A40 to 0x80071A48 | Sickle, hoe, ax, hammer, and watering can, 2 bytes apart. |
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
- [Almar's Guides: Karen](https://almarsguides.com/retro/walkthroughs/ps1/games/harvestmoonbacktonature/girls/karen/): affection is 0 to 65,535 points, and the heart color changes at 5,000, 20,000, 30,000, 40,000, 50,000, and 60,000. It also gives the points a gift adds. The GameFAQs code list sets different values for some colors, such as 15,000 for blue, so the thresholds are unconfirmed.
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
- Does the save copy the game's memory directly? Answered: the game builds the whole save in one RAM buffer and writes it unchanged ([E001](evidence-log.md#e001-match-ram-to-the-first-save)). That buffer isn't where the game keeps its live values: the game reuses it after saving ([E003](evidence-log.md#e003-spend-200g-without-saving)). Hypothesized: much of the save is a packed copy of the live values around dump offset 0x71A00, at distances near 0x6E6BE.
- Does the save have a checksum, and how is it computed? Answered; see [Checksum](#checksum).
- What does save offset 0x7FFE hold? It's the only nonzero data byte in the last chunk, and it changed in every new save of E004 and E005. Unknown.

## Fields

| Field | Save offset | Live RAM (dump offset) | Status | Evidence |
| --- | --- | --- | --- | --- |
| Money | 0x339E, little-endian | 0x71A5C | Verified at 0x339E by an edited save; size, 2 or 4 bytes, hypothesized | [E003](evidence-log.md#e003-spend-200g-without-saving), [E004](evidence-log.md#e004-save-again-from-the-same-save-state), [E005](evidence-log.md#e005-spend-200g-then-save), [E009](evidence-log.md#e009-load-edited-saves-to-test-the-checksum) |
| Farmer's facing | Unknown | 0x71A38, 1 byte: 0 Down, 1 Left, 2 Up, 3 Right | Verified in live RAM | [E010](evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram), [E011](evidence-log.md#e011-save-under-pcsx-redux-steered-by-position) |
| Farmer's position | 0x3443, hypothesized; every save so far holds the position after loading | 0x71B00, three signed 32-bit values: X, height, Z | Verified in live RAM; save offset hypothesized | [E010](evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram), [E011](evidence-log.md#e011-save-under-pcsx-redux-steered-by-position) |

## Moving the farmer

In the farmhouse, the D-pad doesn't follow the screen: Right raises X, Up raises Z, and the farmer's sprite turns along the room's diagonals. To steer him in a script, press a direction for a few frames and read his position from RAM after each press, instead of judging it from the picture. To save, stand him at X −1115, Z −607, facing Left (1), and press X to open the diary next to the bed ([E011](evidence-log.md#e011-save-under-pcsx-redux-steered-by-position)).

## Evidence

See [the evidence log](evidence-log.md).
