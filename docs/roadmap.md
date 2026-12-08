# Roadmap

This page lists the planned work, in order. Check an item off when it's done.

## Project setup

- [x] Write the project documentation: purpose, method, emulator setup, and data policy.
- [x] Choose the language and tools for the project's scripts, and record the choice in [Tooling](tooling.md).

## Local setup

- [x] Install DuckStation as a portable install in `local/emulators/`, and resolve the `TODO(verify)` items in [Emulator setup](emulator-setup.md).
- [x] Make a test save, and confirm that the game's card file appears where [Emulator setup](emulator-setup.md) says it does.

## Scripts

- [x] Write a script that extracts a single save from a PlayStation memory card image.
- [x] Write a script that compares two saves and lists the changed bytes.
- [x] Write a script that watches DuckStation's `memcards` folder, copies the card after each save, and records a label. Copy the card on every change, because one save can reach the file in more than one write.
- [x] Set up Kaitai Struct specs and tests on synthetic bytes.
- [x] Write a script that identifies a disc image: report its size, sector format, checksums, and the serial that its `SYSTEM.CNF` boots, for matching against Redump.
- [x] Write scripts that drive PCSX-Redux and find values from RAM snapshots: a Lua control script with fixed web endpoints for button presses and frame counts, a tool that snapshots RAM over DuckStation's GDB server or PCSX-Redux's web server, a tool that narrows the addresses that follow a series of in-game changes, and a script that steers a character to a position read from RAM.

## Harvest Moon: Back to Nature

- [x] Identify the release: record the disc serial and the disc image's checksum, and match them against a disc database such as [Redump](http://redump.org/).
- [x] Collect existing knowledge: cheat codes, guides, and related memory maps.
- [x] Isolate the save on the memory card and record its size.
- [x] Match the game's memory to the save.
- [x] Find and document the checksum.
- [x] Document the basic fields: money, date, tools, livestock, shipping, and affection.
- [x] Confirm by editing a save the basic fields that the game shows on screen: the date, money, feed, shipped counts, earnings, tool skill, and the dog's and harvest sprites' hearts.
- [x] Confirm the remaining basic fields by editing a save: medals, the girls' affection, the horse, and cows and sheep ([E016](../games/harvest-moon-back-to-nature/evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades), [E018](../games/harvest-moon-back-to-nature/evidence-log.md#e018-load-an-edited-save-with-a-second-chicken), [E019](../games/harvest-moon-back-to-nature/evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse), [E020](../games/harvest-moon-back-to-nature/evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).
- [x] Publish version 1 of the spec and write-up ([Save layout](../games/harvest-moon-back-to-nature/save-layout.md)).
- [x] Document event flags, marking each one verified or hypothesized ([Event flags](../games/harvest-moon-back-to-nature/save-layout.md#event-flags), [E021](../games/harvest-moon-back-to-nature/evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](../games/harvest-moon-back-to-nature/evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500)).

## Later candidates

See [Candidate games](candidate-games.md).
