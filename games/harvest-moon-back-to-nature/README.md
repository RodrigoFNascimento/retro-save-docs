# Harvest Moon: Back to Nature

This folder documents the save layout of Harvest Moon: Back to Nature for the PlayStation. No field is verified yet; see [Hypothesized fields](#hypothesized-fields).

## Versions

Record the release each experiment uses. Regional releases may differ.

| Release | Serial | Redump entry | Used in experiments |
| --- | --- | --- | --- |
| North America, original edition | SLUS-01115 | [Disc 86](http://redump.org/disc/86/) | E001 to E006 |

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

Add each source used, with a link and a one-line summary of what it provided:

- TODO: cheat code lists with memory addresses.
- TODO: guides that explain affection, shipping, and events.
- [Data Crystal: Harvest Moon: Friends of Mineral Town memory map](https://datacrystal.tcrf.net/wiki/Harvest_Moon:_Friends_of_Mineral_Town/RAM_map): a memory map of the Game Boy Advance remake. Its addresses don't apply to this game, but its field list suggests what to look for.

## Open questions

- How many memory card blocks does one save use? Hypothesized: four, at card offsets 0x2000 to 0x9FFF, 32,768 bytes in all. The count is read from the card's directory using the standard card layout, which this project hasn't checked yet. [E001](evidence-log.md#e001-match-ram-to-the-first-save) shows that the game fills all 32,768 bytes. A second sign agrees: on the card copies of E001 to E005, byte 0x03 of the save's title frame is 4. psx-spx calls this byte the icon block count and gives 1 or 2 as its usual values, so its meaning here is unconfirmed. See [Compile the specs](../../docs/tooling.md#compile-the-specs).
- Does the save copy the game's memory directly? Answered: the game builds the whole save in one RAM buffer and writes it unchanged ([E001](evidence-log.md#e001-match-ram-to-the-first-save)). That buffer isn't where the game keeps its live values: the game reuses it after saving ([E003](evidence-log.md#e003-spend-200g-without-saving)). Hypothesized: much of the save is a packed copy of the live values around dump offset 0x71A00, at distances near 0x6E6BE.
- Does the save have a checksum, and how is it computed? Hypothesized: the last byte of each 128-byte chunk, and the save's last two bytes, are checksums ([E004](evidence-log.md#e004-save-again-from-the-same-save-state)).

## Hypothesized fields

| Field | Save offset | Live RAM (dump offset) | Status | Evidence |
| --- | --- | --- | --- | --- |
| Money | 0x339E, little-endian, 2 or 4 bytes | 0x71A5C | Hypothesized; to verify, edit a save once the checksum is known | [E003](evidence-log.md#e003-spend-200g-without-saving), [E004](evidence-log.md#e004-save-again-from-the-same-save-state), [E005](evidence-log.md#e005-spend-200g-then-save) |

## Evidence

See [the evidence log](evidence-log.md).
