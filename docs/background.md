# Background

This page explains why save layouts are worth documenting, who uses them, and how this project fits next to existing communities.

## Emulators store saves but don't understand them

On original hardware, a game wrote its save to battery-backed memory in the cartridge or to a memory card. An emulator stands in for that storage: when the game reads or writes its save, the emulator hands over or stores the raw bytes. The game code, running inside the emulator, decides what those bytes mean.

Save formats have two levels:

- **The container:** memory card file systems, emulator file formats, save sizes, and save types. Emulator developers document this level, because emulation needs it.
- **The contents:** what each byte means for one game. Emulation doesn't need this level, so it's usually undocumented. This project documents it.

## Why the contents matter

Without a documented layout, reading a save means booting the game, loading the save, and looking through its menus. That fails in these cases:

- **The game doesn't show the value.** Hidden flags, affection points, event progress, and counters for missable content are stored but never displayed, and they're what a tracker needs most.
- **The reader isn't running the game.** Trackers, editors, randomizers, and save converters must parse the bytes themselves.
- **The save moves between versions.** Regional releases, re-releases, and remasters often use different layouts.
- **The save is damaged.** Repairing a broken checksum or section requires knowing where it is.
- **The software is gone.** A save can outlive working copies of the game that understands it. A documented layout keeps its meaning readable.

## Who uses save layouts

Save layout documentation reaches few readers directly. Its value comes from what they build:

- Authors of completion trackers, save editors, and randomizers.
- Achievement and speedrun tooling, which mostly needs memory maps that overlap with save layouts.
- Emulator developers who convert saves between emulators and original hardware.
- Fan translators and modders.
- Players who copy old saves off original cartridges and memory cards.

## Knowledge at risk

Much of what players know about older games lives in places that don't last: chat servers that can't be searched or archived, forums and fan sites that have shut down, and guides written in languages other readers can't use. Collecting that knowledge into a durable, sourced, public repository is part of this project's purpose. Summarize and cite sources; never copy them.

## Existing communities

Before documenting a game, check whether someone already has:

- [Data Crystal](https://datacrystal.tcrf.net/) collects ROM and RAM maps for many games.
- [The Cutting Room Floor](https://tcrf.net/) documents unused content and sometimes links to technical notes.
- [ModdingWiki](https://moddingwiki.shikadi.net/) documents file formats of DOS and PC games, and is a good model for this project.
- Projects that rebuild a game's source code from its binary document save structures completely.

When a community already covers a game, contribute there or link to it instead of duplicating its work. This project focuses on games nobody covers, and on machine-readable specs that wikis don't offer.
