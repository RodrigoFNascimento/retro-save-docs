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

Run each emulator as a portable install inside `local/emulators/`, so its settings and live memory cards stay in the folder too.

To run DuckStation as a portable install, create an empty file named `portable.txt` in the folder that holds the DuckStation program. DuckStation then keeps `settings.ini`, `memcards/`, `savestates/`, and its other data folders next to the program, instead of in `%LOCALAPPDATA%\DuckStation`. If you used DuckStation before you turned on portable mode, copy `settings.ini` from `%LOCALAPPDATA%\DuckStation` to keep your settings. This was confirmed with DuckStation 0.1-13119 on Windows.

## DuckStation

DuckStation covers most of the method in [Methodology](methodology.md):

- **One memory card per game.** DuckStation can give each game its own memory card. Each card is a raw 128 KB image (`.mcd`, the same layout as `.mcr`) that holds only that game's saves, so comparing two cards mostly shows changes in the save itself.
- **Save states** let you branch many experiments from one point in the game.
- **Cheat codes** let you jump forward or set values.
- **A memory card editor** exports a single save from a card when you need it on its own. Open it from **Tools > Memory Card Editor**.
- **A memory scanner** confirms where the running game keeps a value. Open it from **Tools > Memory Scanner**.

The menu locations on this page were confirmed with DuckStation 0.1-13119 on Windows.

### Configure the memory card

1. Set the memory card type to a separate card for each game. In DuckStation, open **Settings > Memory Cards**, and on the **Port 1** tab set **Memory Card Type** to **Separate Card Per Game (Title)**. In `settings.ini`, this setting is `Card1Type = PerGameTitle` in the `[MemoryCards]` section.
1. Start the game, create one save, and confirm that a new card file for the game appears in DuckStation's `memcards` folder.
1. Keep only one save on the card while experimenting, so every comparison concerns the same save.

### Keep a copy after every save

Each in-game save overwrites the same card file, and loading a save state doesn't restore the card. After each experiment, copy the card file to the game's `cards/` folder and label the copy with the change you made, such as "shipped one turnip". The evidence log refers to these labels.

A planned script will watch the `memcards` folder, copy the card each time it changes, and prompt for the label.

## What DuckStation doesn't cover

DuckStation has no scripting, so in-game actions are done by hand. With save states, each experiment takes a minute or two.

DuckStation also has no simple way to dump the game's full memory, which step 3 of the method uses. TODO(verify): DuckStation 0.1-13119 has a **Tools > Memory Editor**, which may be able to export memory; this project hasn't tested it yet. Until someone does, you have two options:

- Use known memory addresses from cheat codes instead of a full dump, as step 3 of the method describes.
- Do that one step in an emulator that can dump memory, such as [BizHawk](https://tasvideos.org/BizHawk) or [PCSX-Redux](https://github.com/grumpycoders/pcsx-redux). A DuckStation card is a standard raw card image, so it works in either. Both also support Lua scripting, which can automate in-game actions if that becomes useful.
