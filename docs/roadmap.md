# Roadmap

This page lists the planned work, in order. Check an item off when it's done.

## Project setup

- [x] Write the project documentation: purpose, method, emulator setup, and data policy.
- [ ] Write a script that extracts a single save from a PlayStation memory card image.
- [ ] Write a script that compares two saves and lists the changed bytes.
- [ ] Write a script that watches DuckStation's `memcards` folder, copies the card after each save, and records a label.
- [ ] Set up Kaitai Struct specs and tests on synthetic bytes.

## Harvest Moon: Back to Nature

- [ ] Collect existing knowledge: cheat codes, guides, and related memory maps.
- [ ] Isolate the save on the memory card and record its size.
- [ ] Match the game's memory to the save.
- [ ] Find and document the checksum.
- [ ] Document the basic fields: money, date, tools, livestock, shipping, and affection.
- [ ] Confirm every basic field by editing a save.
- [ ] Publish version 1 of the spec and write-up.
- [ ] Document event flags, marking each one verified or hypothesized.

## Later candidates

See [Candidate games](candidate-games.md).
