# Retro save docs

Retro save docs documents the save file layouts of older console games that have little or no public documentation. Each layout says what every documented byte means, and backs each field with evidence that anyone can reproduce.

The documentation is for people who build tools that read old saves, such as completion trackers, save editors, save converters, and achievement or speedrun tooling. It isn't a game guide, and it doesn't cover ROM or RAM layouts except where they help explain the save.

## Status

The goal is to understand each game's save completely. No game is finished yet, but you can already use all three layouts:

| Game | Platform | Progress | What's left |
| --- | --- | --- | --- |
| [Suikoden](games/suikoden/save-layout.md) | PlayStation | Almost finished | Test a few limits and rare values, and list the weapon types and runes |
| [Harvest Moon: Back to Nature](games/harvest-moon-back-to-nature/save-layout.md) | PlayStation | Almost finished | Test a few details, such as how farm animals grow, and compare other releases |
| [Suikoden II](games/suikoden-ii/save-layout.md) | PlayStation | Usable | Confirm the story events that some flags record, and compare other releases |

- **Usable:** the layout says what every part of the save is for, but many details still need testing.
- **Almost finished:** only a few details are left to test.
- **Finished:** nothing is left to test, and a final check of the whole game found nothing missing.

For the exact counts, see [Progress in detail](docs/progress.md). For the planned work, see [the roadmap](docs/roadmap.md).

## Why save layouts need documenting

An emulator stores a save as raw bytes. It never needs to know what those bytes mean, because the game code running inside the emulator interprets them. Without a documented layout, the only way to read a save is to boot the game and look through its menus. For more about who uses these layouts and why they matter for preservation, see [Background](docs/background.md).

## How the documentation is organized

The repository has the following parts:

- `docs/`: project-wide guides, such as the method, emulator setup, and the data policy.
- `games/GAME_NAME/`: one folder per game, with the game's layout, notes, and evidence log.
- `specs/`: [Kaitai Struct](https://kaitai.io/) specs of formats that many games share, such as the PlayStation memory card.
- `src/retrosave/` and `tests/`: small Python scripts that extract and compare saves, and their tests. See [Tooling](docs/tooling.md).

Each game folder holds these files:

- `README.md`: what is known, the sources, and how to reach and read the game's fields.
- `evidence-log.md`: every experiment, with the save pair it produced and what it showed.
- Machine-readable specs of the layout, in [Kaitai Struct](https://kaitai.io/) format, as `.ksy` files.
- `save-layout.md`: a prose write-up of the layout.
- `routes.yaml`, where the game has one: the recorded walks that the `route` script replays. See [Tooling](docs/tooling-emulator.md#record-and-walk-routes).

## How fields are verified

Every documented field has one of these statuses:

- **Verified:** confirmed by changing the field in a save and checking what the game shows, or by a reproducible experiment recorded in the evidence log. Bytes that a test shows the game doesn't use are verified as unused.
- **Hypothesized:** consistent with the evidence so far, but not yet confirmed.
- **Unknown:** nobody knows yet what the bytes mean, or whether the game uses them.

Treat hypothesized fields as leads, not facts. For the full process, see [Methodology](docs/methodology.md).

## Contribute

Corrections and new evidence are welcome. Each claim needs an entry in the game's evidence log that someone else can reproduce. Before you contribute, read [the legal and data policy](docs/legal-and-data.md). Never submit ROMs, BIOS files, real save files, or disassembled game code.

## How AI is used

This project uses Claude, an AI model by Anthropic, to write analysis scripts, run most of the experiments in an emulator, compare saves, propose what bytes mean, and draft documentation. Claude also decides when the evidence is enough to mark a field verified. A person directs the project, but doesn't review every claim. To check a claim yourself, follow its link to the evidence log, which records the experiment behind it so that you can repeat it.

## License

Everything in this repository is dedicated to the public domain under [CC0 1.0](LICENSE): the documentation, the specs, and the scripts. Use it for anything, without asking and without giving credit. By contributing, you agree to release your contribution under the same terms.

This is an independent project. It isn't affiliated with, endorsed by, or sponsored by the publishers, developers, or platform holders of the games it documents. The games, and the names and trademarks that belong to them, remain the property of their owners.
