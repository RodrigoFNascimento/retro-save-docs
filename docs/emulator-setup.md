# Emulator setup

This page describes how to set up an emulator for documenting PlayStation saves. DuckStation is the main emulator, and it covers every step of the method. [PCSX-Redux](#pcsx-redux) runs experiments from a script, without anyone at the controller.

## Local working folder

Keep emulators, BIOS files, disc images, memory cards, save states, and memory dumps in the `local/` folder at the root of the repository. Git ignores the whole folder, so nothing in it reaches the remote repository. Create it yourself, with this layout:

```
local/
├── emulators/        one folder per emulator, such as duckstation/ and pcsx-redux/
│   └── copies/       copies of PCSX-Redux that run-saves makes, one numbered folder each
├── bios/             BIOS files
├── games/
│   └── GAME_NAME/    the same name as the game's folder in games/
│       ├── disc/     your disc image
│       ├── cards/    labeled card copies
│       ├── states/   save states
│       └── dumps/    memory dumps
└── scratch/          temporary files
```

A disc image's file extension doesn't tell you its sector format. An image named `.iso` can hold raw 2,352-byte sectors, as a `.bin` track does; the file's size divides evenly by 2,352, and each sector starts with the CD sync pattern. [Redump](https://redump.info/) lists checksums of raw tracks, so to identify a disc, hash the track file as it is, without converting it. A converted image with 2,048-byte sectors won't match. [`identify-disc`](tooling-disc.md#identify-a-disc-image) reports the checksums and the serial for you.

Name each card copy with a three-digit number and its label, such as `001-shipped-one-turnip.mcd`. The number keeps copies in the order of the experiments, and the evidence log refers to the copy by its label.

Run each emulator as a portable install inside `local/emulators/`, so its settings and live memory cards stay in the folder too.

To run DuckStation as a portable install, create an empty file named `portable.txt` in the folder that holds the DuckStation program. DuckStation then keeps `settings.ini`, `memcards/`, `savestates/`, and its other data folders next to the program, instead of in `%LOCALAPPDATA%\DuckStation`. If you used DuckStation before you turned on portable mode, copy `settings.ini` from `%LOCALAPPDATA%\DuckStation` to keep your settings. This was confirmed with DuckStation 0.1-13119 on Windows.

## DuckStation

DuckStation covers the method in [Methodology](methodology.md):

- **One memory card per game.** DuckStation can give each game its own memory card. Each card is a raw 128 KB image (`.mcd`, the same layout as `.mcr`) that holds only that game's saves, so comparing two cards mostly shows changes in the save itself.
- **Save states** let you branch many experiments from one point in the game.
- **Cheat codes** let you jump forward or set values.
- **A memory card editor** exports a single save from a card when you need it on its own. Open it from **Tools > Memory Card Editor**.
- **A memory scanner** confirms where the running game keeps a value. Open it from **Tools > Memory Scanner**.
- **A RAM dump** saves the game's full memory to a file. See [Dump the game's memory](#dump-the-games-memory).

The menu locations on this page were confirmed with DuckStation 0.1-13119 on Windows.

### Configure the memory card

1. Set the memory card type to a separate card for each game. In DuckStation, open **Settings > Memory Cards**, and on the **Port 1** tab set **Memory Card Type** to **Separate Card Per Game (Title)**. In `settings.ini`, this setting is `Card1Type = PerGameTitle` in the `[MemoryCards]` section.
1. Before you start the game, note which files are in DuckStation's `memcards` folder. Then start the game, create one save, and confirm that a new card file for the game appears in the folder. Checking before and after shows which file the save created. DuckStation names the file after the game's title, followed by `_1.mcd`, such as `Harvest Moon - Back to Nature (USA)_1.mcd`. This was confirmed with DuckStation 0.1-13119 on Windows: the card file was 131,072 bytes.
1. Keep only one save on the card while experimenting, so every comparison concerns the same save.

### Keep a copy after every save

Each in-game save overwrites the same card file, and loading a save state doesn't restore the card. After each experiment, copy the card file to the game's `cards/` folder and label the copy with the change you made, such as "shipped one turnip". The evidence log refers to these labels.

The card file can hold an incomplete save for a while after the game shows that the save is done. In one test, the end of the save reached the file nine minutes later, after the game had been unpaused; the cause is unknown (see [E002](../games/harvest-moon-back-to-nature/evidence-log.md#e002-first-save-reaches-the-card-in-two-writes)). Before you copy the card, let the game keep running after the save, and compare the copy with a RAM dump from the same save when you have one. When you use `watch-cards`, check its `watch-log.tsv` for a later write from the same save before you treat a copy as that save's result.

To make the copies as you play, run `watch-cards` on the `memcards` folder. It copies the card each time it changes, with the label you type. See [Watch the memory cards](tooling-saves.md#watch-the-memory-cards).

Keep save states the same way. DuckStation writes them to its `savestates/` folder under names that don't describe the moment, such as `SLUS-01115_1.sav`. Copy each state you want to keep to the game's `states/` folder, with a number and label, such as `000-before-first-save.sav`.

### Dump the game's memory

Step 3 of the method compares the game's memory with its save. DuckStation writes the PlayStation's full 2 MB of main RAM to a file:

1. Open **Settings > Advanced**, and under **Interface Settings** turn on **Show Debug Menu**. A **Debug** menu appears in the menu bar.
1. While the game runs, choose **Debug > Dump RAM...**, and save the file in the game's `dumps/` folder.

The dump is a raw 2,097,152-byte file: offset 0 in the file is address 0 of main RAM. To capture memory at the moment the game saves, pause the game while it shows its message that the save is done, then dump. Give the dump the same number and label as the card copy from the same save, such as `001-shipped-one-turnip.bin`.

DuckStation has no hotkey for the dump: searching **Settings > Hotkeys** for "dump" finds nothing. Use the menu each time.

The **Debug** menu also has **Dump VRAM...** and **Dump SPU RAM...**. **Tools > Memory Editor** shows and searches memory but doesn't export it.

This was confirmed with DuckStation 0.1-13119 on Windows. A dump made on the title screen was 2,097,152 bytes, and its first bytes matched the Memory Editor at address 0. A dump made while the game was paused on its "save is done" message held the whole save, so the timing works. Don't wait long: by a dump a few minutes later, Harvest Moon had reused that memory. See [the Harvest Moon evidence log](../games/harvest-moon-back-to-nature/evidence-log.md).

### Read memory while the game runs

DuckStation has a GDB server: a debugger connection that reads and writes the game's memory while it runs, without the **Debug > Dump RAM...** menu. Turn it on in `settings.ini`, under `[Debug]`, with `EnableGDBServer = true`, and restart DuckStation. `GDBServerPort` sets the port, 2345 by default.

Any program that speaks the GDB remote protocol can connect, such as a short Python script. With DuckStation 0.1-13119 on Windows, in December 2026:

- The server listened on 127.0.0.1 only, so other computers on the network can't reach it.
- Connecting pauses the game. The `c` command resumes it, and Ctrl-C (byte 0x03) pauses it again.
- Reading all 2 MiB of main RAM, from address 0x80000000, took 0.42 seconds.
- Writing memory works: money written as 777 showed as 777G on the game's status screen.
- A read watchpoint on money stopped the game when its status screen read the value, and reported the address of the code that read it. Use watchpoints to find the code that reads or writes a field.

To find a value by watching it change, such as a character's position, take a RAM snapshot after each small change in the game, and keep the addresses whose values follow the changes. See [Harvest Moon's E010](../games/harvest-moon-back-to-nature/evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram).

### Let an AI agent drive DuckStation

An AI agent with computer use can play through a short test for you, such as loading an edited save and reading what the game shows. With DuckStation 0.1-13119 on Windows 11, in December 2026, the following worked:

- **Ask for access by path.** The portable install isn't in the Start menu, so its display name and process name weren't recognized. Asking for the full path of `duckstation-qt-x64-ReleaseLTCG.exe` in `local/emulators/duckstation/` worked.
- **Click the game's picture first.** Keys reach the game only after the game display has the focus.
- **Hold each key for about 0.3 seconds.** The game ignored short key presses. The controller's keys are set in `settings.ini` under `[Pad1]`, such as Enter for Start and K for Cross.
- **Close the emulator from the shell.** To swap cards between tests, stop the process, copy the card into `memcards/`, and start DuckStation again.

Each step needs a screenshot to check, which makes this slow. For experiments an agent runs on its own, use [PCSX-Redux](#pcsx-redux), which takes button presses and returns the screen over HTTP.

## What DuckStation doesn't cover

DuckStation has no scripting, so in-game actions are done by hand or with computer use. To run an experiment from a script, use PCSX-Redux.

[BizHawk](https://tasvideos.org/BizHawk) also has Lua scripting. Its PlayStation core pages on TASVideos couldn't be opened in December 2026, so this project hasn't checked it.

## PCSX-Redux

[PCSX-Redux](https://github.com/grumpycoders/pcsx-redux) is a PlayStation emulator with Lua scripting and a built-in web server. A script can press buttons for an exact number of frames, read and write memory, take the game's own screenshot, and save and load states, so an experiment can run without anyone at the controller. Its [documentation](https://pcsx-redux.consoledev.net/) lists the Lua API, the web server's endpoints, and the command-line flags.

Everything below was confirmed on Windows 11 in December 2026, with the development build 33635.20261208.1.x64. Development builds change often, so record the version from `version.json` in each experiment that uses it.

### Install and start it

Unpack the Windows build into `local/emulators/pcsx-redux/`. Start `pcsx-redux.exe` from that folder, so that `-portable` keeps its settings (`pcsx.json`) and save states next to the program:

```powershell
Start-Process -FilePath .\pcsx-redux.exe -WorkingDirectory . -ArgumentList '-portable','-bios','..\..\bios\BIOS_FILE','-iso','..\..\games\GAME_NAME\disc\IMAGE.iso','-memcard1','memcards\CARD.mcd','-webserver','-dofile','..\..\..\src\retrosave\lua\pcsx_redux_control.lua','-run'
```

- `-bios`, `-iso`, and `-memcard1` pick the BIOS, the disc image, and the card in slot 1. It reads a raw 128 KiB `.mcd` card, such as a DuckStation card copy. Give it a copy, not the card in DuckStation's `memcards/` folder.
- `-webserver` starts the web server on port 8080. `-dofile` runs a Lua file at startup. A path relative to the program folder works, so point it at the repository's control script rather than a copy in `local/`. The control script adds the button and frame endpoints that [`redux-control`](tooling-emulator.md#drive-pcsx-redux) uses. `-run` starts the game.
- `-gdb` starts a GDB server on port 3333, and `-debugger` turns on the debugger it needs.

PCSX-Redux reads the card in slot 1 only when it starts. To load a different card, stop it, copy the card into `memcards/`, and start it again with that card in `-memcard1`.

`pcsx-redux.exe` only launches the emulator, which runs as `pcsx-redux.main`. Stopping `pcsx-redux` leaves the emulator running, with its web server still open. Stop both:

```powershell
Stop-Process -Name pcsx-redux.main,pcsx-redux
```

The emulator's image file is `pcsx-redux.main`, without `.exe`, so `taskkill /IM pcsx-redux.main.exe` matches nothing: give `taskkill` the name `pcsx-redux.main`. Test a script that restarts the emulator while one is running: `load-card`'s first test ran with no emulator and missed that it left the old one running ([E070](../games/harvest-moon-back-to-nature/evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)).

To see what the BIOS shows for a card, such as its memory card screen, start PCSX-Redux without `-iso`, with the cards in `-memcard1` and `-memcard2`. In the BIOS shell, a 10-frame press of X did nothing, and `CROSS:30` opened the memory card screen; the saves' icons showed about 600 frames later. A save's title shows only after you choose COPY and move the hand to the save; don't confirm the copy ([E070](../games/harvest-moon-back-to-nature/evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)).

Before you drive a newly started emulator, check that it owns port 8080, with `netstat -ano | Select-String "LISTENING" | Select-String ":8080 "` and `Get-Process pcsx-redux.main`. A new emulator can't open the port while an old one holds it, and `redux-control` then drives the old game without an error: in [E025](../games/harvest-moon-back-to-nature/evidence-log.md#e025-load-saves-with-an-edited-slot-record), a run meant for a new card loaded the previous card's diary.

When you start it from an agent's shell, pass the program folder to `-WorkingDirectory` as a full path, and don't `Set-Location` into it first: in the Claude desktop app, a `Set-Location` in PowerShell moved the session's working folder too, and later commands ran from `local/emulators/pcsx-redux/`.

To run faster than real time, set `Speed` under `SPU` in `pcsx.json` while PCSX-Redux is stopped: 1 is real time, and 4 ran it 4 times as fast. PCSX-Redux's source says that 0 or less runs it as fast as it can, which wasn't tested. Set it back to 1 before you play by hand.

To play by hand with DuckStation's keys, set the keyboard keys in `pcsx.json` while PCSX-Redux is stopped, because it writes the file when it closes. Under `pads`, the first pad's `Keyboard_Pad` entries hold SDL scancodes: 4 for A, counting up through the letters, 30 to 33 for 1 to 4, 40 for Enter, 42 for Backspace, and 79 to 82 for Right, Left, Down, and Up. Keep a copy of the file first. Scripts that press buttons through the web server don't use these keys.

On first start, it asks whether to update itself automatically. Choose **No thanks** to keep the version fixed.

### Keep the servers off the network

The web server and the GDB server listened on every network interface, 0.0.0.0, not only on this computer. Anyone on the same network can then read and write the game's memory. Start the servers only for an experiment, and stop PCSX-Redux when it ends.

Never add a Lua endpoint that runs code it receives, such as one that passes the request body to `loadstring`: on an open port, that lets anyone on the network run code on your computer. Give each endpoint one fixed job instead.

### Control the game over HTTP

These web server endpoints worked:

| Request | What it does |
| --- | --- |
| `GET /api/v1/cpu/ram/raw` | Returns all 2 MiB of main RAM. It took 0.07 seconds. |
| `POST /api/v1/cpu/ram/raw?offset=OFFSET&size=SIZE` | Writes the uploaded file, sent as multipart form data, into RAM at that offset. |
| `GET /api/v1/screen/still` | Returns the screen as a PNG at the game's own resolution, such as 320 by 240. |
| `GET /api/v1/state/save?slot=N`, `GET /api/v1/state/load?slot=N` | Saves or loads a save state, kept in the program folder as `SERIAL.sstateN`. |
| `POST /api/v1/execution-flow?function=reset&type=hard` | Resets the console. A `GET` with the same query didn't reset it. |
| `GET /api/v1/cd/info` | Returns the disc's serial, label, and tracks. |

The web server has no endpoint for button presses, so the repository's control script, `src/retrosave/lua/pcsx_redux_control.lua`, adds one in Lua. A Lua file loaded with `-dofile` can register a handler in `PCSX.WebServer.Handlers`: a handler named `press` answers `/api/v1/lua/press`. It receives the request, with its query in `request.urlData.query`, and returns a string. These Lua calls worked:

- `PCSX.SIO0.slots[1].pads[1].setOverride(button)` holds a button on pad 1 until `clearOverride(button)` releases it. The button names in `PCSX.CONSTS.PAD.BUTTON` include `START`, `CROSS`, `CIRCLE`, `SQUARE`, `TRIANGLE`, `UP`, `DOWN`, `LEFT`, and `RIGHT`.
- `PCSX.Events.createEventListener("GPU::Vsync", callback)` calls the callback once per frame, about 60 times a second for an NTSC game. Count frames there, and release each button after the number of frames it was pressed for. Keep the returned listener in a global variable: the listener stops when it's garbage collected.
- `PCSX.getMemPtr()` gives direct access to RAM from Lua. Cast it with the `ffi` library, which PCSX-Redux makes a global, such as `ffi.cast("int32_t*", PCSX.getMemPtr() + offset)[0]` for a signed 32-bit value. The control script reads RAM this way to walk a character and to answer `/api/v1/lua/read`.

To find out what a Lua script can do, read PCSX-Redux's own source at the build you run, rather than guessing. `version.json` in the program folder names the build's commit in `changeset`. List the files at that commit with `gh api "repos/grumpycoders/pcsx-redux/git/trees/COMMIT?recursive=1"`, and read `src/core/pcsxffi.lua`, which defines the `PCSX` table, with `gh api -H "Accept: application/vnd.github.raw"`. It showed that `PCSX.getMemPtr()` and save states are open to Lua and the emulator's speed isn't, which is set in `pcsx.json` instead.

Press a button for about 10 frames. Wait by counting frames, not seconds, and check the result in RAM where you can: for example, wait until money changes instead of guessing how long a load takes. Take a screenshot only to read text on the screen.

### What was tested with Harvest Moon

- The game booted, loaded a save from a DuckStation card copy, and showed the same values as in DuckStation.
- A save made in the game reached the card file in 15 writes over about 10 seconds. The card held a complete save that passed the game's checksums and loaded again. See [Harvest Moon's E011](../games/harvest-moon-back-to-nature/evidence-log.md#e011-save-under-pcsx-redux-steered-by-position).
- Unlike DuckStation, PCSX-Redux didn't change the card file when the game booted.
- The GDB server read memory far more slowly than DuckStation's, 64 KiB in 0.54 seconds, and a read watchpoint on money never stopped the game, in the default dynamic recompiler mode. Use DuckStation's GDB server for watchpoints.
