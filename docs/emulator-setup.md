# Emulator setup

This page describes how to set up an emulator for documenting PlayStation saves. DuckStation is the main emulator; another emulator helps with one step that DuckStation doesn't cover.

## Local working folder

Keep emulators, BIOS files, disc images, memory cards, save states, and memory dumps in the `local/` folder at the root of the repository. Git ignores the whole folder, so nothing in it reaches the remote repository. Create it yourself, with this layout:

```
local/
├── emulators/        one folder per emulator, such as duckstation/
├── bios/             BIOS files
├── games/
│   └── GAME_NAME/    the same name as the game's folder in games/
│       ├── disc/     your disc image
│       ├── cards/    labeled card copies
│       ├── states/   save states
│       └── dumps/    memory dumps
└── scratch/          temporary files
```

Name each card copy with a three-digit number and its label, such as `001-shipped-one-turnip.mcd`. The number keeps copies in the order of the experiments, and the evidence log refers to the copy by its label.

Run each emulator as a portable install inside `local/emulators/`, so its settings and live memory cards stay in the folder too. TODO(verify): how to turn on portable mode in the current DuckStation version.

## DuckStation

DuckStation covers most of the method in [Methodology](methodology.md):

- **One memory card per game.** DuckStation can give each game its own memory card. Each card is a raw 128 KB image (`.mcd`, the same layout as `.mcr`) that holds only that game's saves, so comparing two cards mostly shows changes in the save itself.
- **Save states** let you branch many experiments from one point in the game.
- **Cheat codes** let you jump forward or set values.
- **A memory card editor** exports a single save from a card when you need it on its own.
- **A memory scanner** confirms where the running game keeps a value. TODO(verify): the scanner's location in the menus of the current DuckStation version.

### Configure the memory card

1. Set the memory card type to a separate card for each game. TODO(verify): the exact setting name in the current DuckStation version.
1. Start the game, create one save, and confirm that a new card file for the game appears in DuckStation's `memcards` folder.
1. Keep only one save on the card while experimenting, so every comparison concerns the same save.

### Keep a copy after every save

Each in-game save overwrites the same card file, and loading a save state doesn't restore the card. After each experiment, copy the card file to the game's `cards/` folder and label the copy with the change you made, such as "shipped one turnip". The evidence log refers to these labels.

A planned script will watch the `memcards` folder, copy the card each time it changes, and prompt for the label.

## What DuckStation doesn't cover

DuckStation has no scripting, so in-game actions are done by hand. With save states, each experiment takes a minute or two.

DuckStation also has no simple way to dump the game's full memory, which step 3 of the method uses. You have two options:

- Use known memory addresses from cheat codes instead of a full dump, as step 3 of the method describes.
- Do that one step in an emulator that can dump memory, such as [BizHawk](https://tasvideos.org/BizHawk) or [PCSX-Redux](https://github.com/grumpycoders/pcsx-redux). A DuckStation card is a standard raw card image, so it works in either. Both also support Lua scripting, which can automate in-game actions if that becomes useful.
