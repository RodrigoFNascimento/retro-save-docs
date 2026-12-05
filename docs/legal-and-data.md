# Legal and data policy

This page lists what may and may not be committed to this repository. It isn't legal advice; laws on reverse engineering and interoperability differ by country.

## What the project publishes

The project publishes descriptions of save layouts, written in its own words: offsets, sizes, field meanings, checksum methods, and the evidence behind them. It also publishes tools and tests that work on synthetic bytes.

## Never commit

Never commit the following:

- ROMs, disc images, or any other copy of a game.
- BIOS or firmware files.
- Real save files or memory card images, including your own and ones shared online.
- Save states.
- Disassembled or decompiled game code, beyond the few instructions needed to explain a single point.
- Text, graphics, audio, or other assets extracted from a game.
- Text copied from guides, FAQs, wikis, or forums.

## Rules for sources

- Summarize what a source says, and link to it. Don't copy it.
- Cheat codes are short facts about memory addresses. Cite the addresses you rely on, not whole code lists.
- Record where each fact came from: this project's experiments, or a named and linked source.

## Rules for test data

- Tests use synthetic byte arrays built for the test, not bytes taken from a real save.
- A synthetic save may follow a documented layout, but its values must be made up for the test.
