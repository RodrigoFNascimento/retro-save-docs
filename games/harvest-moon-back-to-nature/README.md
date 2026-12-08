# Harvest Moon: Back to Nature

This folder documents the save layout of Harvest Moon: Back to Nature for the PlayStation. No field is documented yet.

## Versions

Record the release each experiment uses. Regional releases may differ.

| Release | Serial | Used in experiments |
| --- | --- | --- |
| North America | TODO(verify): probably SLUS-01115 | E001 |

The serial is a hypothesis, not yet checked against the disc. It comes from a test save made in DuckStation 0.1-13119 on 2026-12-08 (card copy `001-first-save`):

- The save's entry in the card directory holds the text `BASLUS-01115-FARM0`, which suggests the serial SLUS-01115.
- DuckStation named the card file `Harvest Moon - Back to Nature (USA)_1.mcd`, so its game database matched the disc to a North American release.
- DuckStation named a save state for this game `SLUS-01115_1.sav`.

Confirm the serial from the disc image itself, as the roadmap's release item describes.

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

- How many memory card blocks does one save use? Hypothesized: four, at card offsets 0x2000 to 0x9FFF. The count is read from the card's directory using the standard card layout, which this project hasn't checked yet. In [E001](evidence-log.md#e001-match-ram-to-the-first-save), the game wrote data to the first 27,392 bytes of that range.
- Does the save copy the game's memory directly? Partly answered: [E001](evidence-log.md#e001-match-ram-to-the-first-save) shows that the save's first 27,392 bytes are an exact copy of one buffer in RAM. Unknown: whether the game keeps its live values in that buffer, or copies them there only when it saves. A dump made later in play, without saving, would tell.
- Does the save have a checksum, and how is it computed?

## Evidence

See [the evidence log](evidence-log.md).
