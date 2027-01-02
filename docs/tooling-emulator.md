# Tooling: emulator and RAM

This page describes the scripts that drive the emulator, read its memory, and walk around in a game. [Tooling](tooling.md) lists the other pages, and says how to run and test the scripts.

## Drive PCSX-Redux

`redux-control` runs a series of steps in PCSX-Redux through its web server: it presses buttons, waits for frames, saves and loads states, and resets the console. Start PCSX-Redux with `-webserver` and with `-dofile` pointing at the control script, `src/retrosave/lua/pcsx_redux_control.lua`, as [the emulator setup](emulator-setup.md#install-and-start-it) shows. The script adds fixed endpoints: they press a pad 1 button for a number of frames, count frames, read up to 4,096 bytes of RAM, and start, report, and stop a walk for [`steer`](#steer-a-character). It runs no code that it receives, and a test checks that it has no other endpoints.

Each step runs in order:

- `BUTTON` or `BUTTON:FRAMES` presses a button, such as `CROSS` or `UP:4`, and waits until it's released. The default is 10 frames. A held button counts as one press, so `DOWN:3` moves a menu's cursor once: to press a button three times, give three steps with waits between them, such as `DOWN wait:12 DOWN wait:12 DOWN wait:12` ([E056](../games/harvest-moon-back-to-nature/evidence-log.md#e056-cook-from-records-that-name-each-utensil-bit-cook-a-dish-anew-against-its-record-and-give-wrapped-gifts)).
- `wait:FRAMES` lets the game run that many frames.
- `save:SLOT` and `load:SLOT` save or load a save state.
- `reset` hard-resets the console.
- `close` or `close:PRESSES` presses a button until the game's text box is gone, at most PRESSES times in all, 30 by default. Before each press it takes a screenshot and reads the pixels that `--box X,Y` names, once for each pixel: the box is open while every pixel is within `--box-tolerance`, 16 by default, of `--box-color R,G,B` in each channel. Each press is `--close-press`, `CROSS:3` by default, followed by `--close-wait` frames, 120 by default. A box that isn't open takes no press. When the limit runs out with the box still open, the step fails and the script stops with exit code 1, so `close:0` checks that no box is open.

After the steps, `--screenshot FILE` saves the screen as a PNG, and each `--show ADDRESS[:SIZE]` prints the little-endian value at a RAM address, unsigned and signed, with its bytes. It reads only those bytes, not all of RAM. Sizes are 1, 2, or 4 bytes, and 4 is the default. For example, to load a state and read the farmer's position:

```powershell
uv run redux-control load:2 wait:30 --show 0x80071B00 --show 0x80071B08 --screenshot local/scratch/screen.png
```

The script prints the frame count last.

For example, to load a state and close Harvest Moon's text, whose box margin reads about (246, 205, 139) at y 222:

```powershell
uv run redux-control load:1 wait:30 close:20 --box 60,222 --box 160,222 --box 260,222 --box-color 246,205,139
```

Paging through an event can change the values under test. In Harvest Moon, the graveyard's prayer, paged through with `close:40`, took 1,000 affection from every girl and 20 friendship from almost every villager ([E073](../games/harvest-moon-back-to-nature/evidence-log.md#e073-sleep-eleven-nights-without-talking-to-the-girls)). Read every record under test before and after an event, not only at the end of the test.

An event can close one box and open the next after a pause, and `close` stops in the pause. Give `--close-settle FRAMES` for such an event: the box must then stay closed that many frames, checked every 30, and a box that opens again takes more presses. In Harvest Moon, the prayer at the graveyard, in save state 5, closed its first box after 4 presses, and opened the next about 420 frames later. `close:40 --close-settle 600` closed both in one call, and 900 frames later no box was open. The same text took 6 presses in one run and 7 in another, which is why a fixed count of presses gets out of step. `close` stops at a choice, such as "Buy" and "Don't buy", only if the limit runs out first, so give a limit below the presses that reach the choice, or read the text first. The pixels are read from the PNG screenshot by `retrosave.screen`, which needs no Pillow. These runs used PCSX-Redux 33635.20261208.1.x64 and save states of the Harvest Moon release SLUS-01115.

Put a sequence's steps and reads in one call. Each call starts `uv` and connects to the emulator again, so a loop of calls with one press each is slow, and each call's output costs tokens. To press until a text box closes, use the `close` step. When a script must decide between presses in another way, call `ReduxClient` from one Python script instead of `redux-control` in a shell loop.

To look at many screenshots, tile them into one sheet with `contact-sheet`, which needs no Pillow, and read the sheet once: `uv run contact-sheet SHEET SHOT SHOT ... --folder local/scratch/GAME_NAME`. A shot that doesn't exist leaves a purple cell. In your own script, call `contact_sheet` from `retrosave.screen`. In E069, one sheet of 14 screenshots showed the whole ending's text, in reading order, where 14 separate images would have cost 14 reads ([E069](../games/harvest-moon-back-to-nature/evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)).

To find the spot where a button opens something, such as a chest, script a search: steer to each point of a small grid, face each direction, take a screenshot, press the button, and take another. A screen that changes in more than a few percent of its bytes marks the spot. Compare the decompressed pixel data, not the PNG files. Pillow isn't one of the project's dependencies, but Python's `zlib` can decompress a PNG's pixel data, and a short script can crop and enlarge a part of a screenshot, such as a row of hearts, so that you can count it. These scripts stay in `local/`.

A screenshot's file size tells you at once whether a menu opened: in Harvest Moon, a PCSX-Redux screenshot of a menu took 20 to 30 KB, and one of a room about 140 KB ([E026](../games/harvest-moon-back-to-nature/evidence-log.md#e026-load-saves-with-items-in-every-store)). Stop the scan as soon as a screen opens, and close the screen before you go on. Otherwise the scan's next presses act on the menu: in E026, a scan opened the options menu at a bookshelf, and its next presses opened the configuration screen, where they could have changed a setting.

When the action changes a value in RAM, watch that value instead of the screenshots. In Harvest Moon, the mailbox serves letters from a queue, so a scan that read the queue's first entry after each press found the mailbox's spot and facing at once, while screenshots of the open field barely changed ([E027](../games/harvest-moon-back-to-nature/evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).

Read the weather from RAM, not from the screen's weather icon: in Harvest Moon, a storm morning and a rainy morning showed the same small icon, while today's weather at 0x8007AD00 read 3 and 1 ([E047](../games/harvest-moon-back-to-nature/evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm)).

Before you conclude that a screen leaves something out, take two or three more screenshots a few frames apart: in E037, one screenshot of the "Help" page showed a sprite without its hearts, and the next three showed them ([E037](../games/harvest-moon-back-to-nature/evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)).

Text boxes fill in a few characters at a time. Wait about 150 frames after each press before you take a screenshot of the text, and check that the screenshot shows text before you press again. In E027, screenshots taken 50 frames after each press showed blank boxes, and the letters they missed had to be queued and read again ([E027](../games/harvest-moon-back-to-nature/evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).

Keep a list of what each save state slot holds in `local/`, such as the room and whether a text box is open. Without one, finding a state with a text box took loading all nine slots and a contact sheet of their screenshots.

Check that a load has finished before you read RAM or press buttons: take a screenshot every 120 frames until it shows a room, as [`load-card`](#load-a-card-into-pcsx-redux) does. In Harvest Moon, a diary's load shows "Now Loading" for about 1,300 frames after the memory card screen, and a screenshot of a room took more than 60 KB, while "Now Loading" took about 7 KB ([E039](../games/harvest-moon-back-to-nature/evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)). An event that starts at load can play over a black screen, whose screenshot is as small as "Now Loading": in E068, the size check reported a load still running while the salesman talked. When the check runs out, look at the last screenshot, or read RAM, before you call the load stuck ([E068](../games/harvest-moon-back-to-nature/evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)). Through the title, press START and compare the screenshot's menu text with a saved screenshot until the menu shows, because how many presses it takes varies from run to run. After Continue, wait about 720 frames for the memory card screen, and after "Make diary entry and then sleep", about 1,000 frames; a press made sooner is lost, and the next one acts on the wrong row.

Run at most four emulator copies at once at 16 times real speed. With six, three North American runs stayed on the title screen, because the presses counted by frames came too early, and the same runs loaded with fewer copies ([E078](../games/harvest-moon-back-to-nature/evidence-log.md#e078-play-the-bookshelves-the-blacksmiths-order-the-wifes-question-and-the-ending-on-the-japanese-release)).

When a game stops, the emulator stops counting frames too, and `redux-control` waits forever. Run each step with a time limit, such as `timeout 60 uv run redux-control wait:120`, and treat a step that runs out as a stopped game ([E039](../games/harvest-moon-back-to-nature/evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)).

To read more than 4 bytes from a script, such as a 0x30-byte animation block, call `ReduxClient.read_ram()` from `retrosave.emulator_link`, which returns all 2 MiB, and slice it: offset 0 is address 0x80000000. `ReduxClient.read` returns at most 4 bytes, and `redux-control --show` reads 1, 2, or 4 ([E067](../games/harvest-moon-back-to-nature/evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)).

The save image isn't one block in RAM: each region has its own address. Harvest Moon's animals, from image offset 0, are at 0x800742EC, but the farmer's hands and the coop's eggs aren't at 0x800742EC plus their image offset, and reading them there gave wrong bytes. Find each region's address from a field you already know in it, such as the farmer's position for the player, before you read its other fields ([E071](../games/harvest-moon-back-to-nature/evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)).

`retrosave.screen` can decode, join, and encode screenshots, but not crop or enlarge one. To see a small part of the screen, take the screenshot and read it whole, or compare boxes with `load_card.difference`.

Don't write an item into a character's hands that the game didn't put there itself. In Harvest Moon, the farmer stopped answering the D-pad after X with a basket written into his hands, and a later test had to start again from a save state ([E044](../games/harvest-moon-back-to-nature/evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)).

A loaded idle count can keep a character from moving. In Harvest Moon, a save whose idle frames were 101 or more put the farmer to sleep on the floor as soon as the house showed, and he lay down again after each press that woke him; neither the D-pad nor `route` moved him. Write 0 to the idle frames, at 0x80071A1A, then wake him with a press ([E045](../games/harvest-moon-back-to-nature/evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)).

In a list of saves, a press right after a message closes can be lost, and the next press then confirms the wrong row. Take a screenshot of the cursor before you confirm a row: in E049, a press of Up after a refusal was lost, and the game read the same diary again ([E049](../games/harvest-moon-back-to-nature/evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited)).

Don't count presses through text that ends in a choice. Take a screenshot after each press, and stop when the choice shows: X on a choice picks the row under the cursor, the first one. In E068, the salesman's offer took 3 presses to reach "Buy" and "Don't buy", and a fourth press bought the vase on two cards that were meant to refuse it ([E068](../games/harvest-moon-back-to-nature/evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)).

Talk to a character with a short press, such as `CROSS:3`. In Harvest Moon, a 10-frame press of X opened a conversation and closed it again, so the screenshot showed no text. Check that the text box is on screen before each press that closes it, by a pixel of its fill: a fixed count of closing presses got out of step and opened the next talk too soon ([E035](../games/harvest-moon-back-to-nature/evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes)). The `close` step makes this check. A script of your own can call `retrosave.screen.decode_png` and `retrosave.redux_control.TextBox`, or run with `uv run --with pillow`, since the project's environment doesn't include Pillow. Sample the box's fill on its bottom margin, below the last line of text, not inside the text area: in E069, a check that sampled the text area read open boxes as closed when letters covered its pixels. Harvest Moon's box margin, at y 222 and x 60, 160, and 260, reads about (246, 205, 139) ([E069](../games/harvest-moon-back-to-nature/evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)).

An event can keep running while the farmer walks about, so its request stays in state 1 after its text closes. In E069, Mary's welcome in the library waited for the farmer to talk to her, and then kept running while he read the shelves. Before you press X until a request ends, dump the event's script and read what its last steps wait for ([E069](../games/harvest-moon-back-to-nature/evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)).

To find the code that uses save bytes, run [`watch-code`](#log-the-code-that-uses-save-bytes), which sets the breakpoints for you. For another address, or to log more registers, set a breakpoint in Lua yourself. Start PCSX-Redux with `-interpreter` and `-debugger`, and with `-dofile` on a script of your own that runs the control script with `dofile` and then calls `PCSX.addBreakpoint(ADDRESS, 'Write', SIZE, 'NAME', function(address, width, cause) ... return true end)`. In the function, `PCSX.getRegisters()` gives `pc` and, in `GPR.n.ra`, the caller. Keep the object that `addBreakpoint` returns in a global variable. It showed in one run which routine cleared a byte, and who called it ([E021](../games/suikoden/evidence-log.md#e021-trace-the-area-bytes-bit-7-and-the-play-times-reset-and-run-a-battle)).

To show that nothing uses a set of bytes, watch them with `watch-code` through a whole session. In a script of your own, add a `'Read'` and a `'Write'` breakpoint over each block, however long, and count the hits by `pc` in a table. Return `true`, so that the game doesn't pause, and return the table's text from a handler of `PCSX.WebServer.Handlers`, so that a script can fetch it after each step. The game still ran at about 200 frames a second with 24 such breakpoints, and one session covered every unknown byte of Suikoden's save ([E031](../games/suikoden/evidence-log.md#e031-test-the-last-bytes-of-the-character-record), [E032](../games/suikoden/evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)). Only one script may drive the emulator at a time: when a second one pressed buttons while a card still loaded in the background, both results were useless.

To test many values of one field, reach the place once and save a state there. Then load the state, write the value into RAM with `ReduxClient.write_ram`, and play from it: E034 tried about 30 values this way, in about 4 seconds each ([E034](../games/suikoden/evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)).

## Load a card into PCSX-Redux

`load-card` loads a memory card into PCSX-Redux and waits until the game shows a room. Give it the card's name in the game's `edited/` or `cards/` folder under `local/games/GAME/`, without `.mcd`, or a path to a `.mcd` file:

```powershell
uv run load-card e069-z-base
```

PCSX-Redux reads the card in slot 1 only when it starts, so the script stops PCSX-Redux, both `pcsx-redux` and `pcsx-redux.main`, waits until the old web server stops answering, copies the card into the emulator's `memcards/` folder under the card's own name, and starts PCSX-Redux with it, as [the emulator setup](emulator-setup.md#install-and-start-it) does by hand. The game's saves go to that copy, not to your card. It drives only a new emulator: when the emulator that answers has already counted 600 frames or more, it stops with an error, because an old emulator that still holds the port would play the previous card.

Then it goes from the title to a loaded save, the way the game's profile in `load_card.py` describes. For Harvest Moon: Back to Nature, it waits 1,500 frames, presses START every 90 frames until the title menu shows, picks Continue and the card, checks that the diary list shows, picks the first diary, and takes a screenshot every 120 frames, 20 times at most, until one is larger than 60 KB, the size of a room. It prints each stage and the frame count when the room shows.

It knows the title menu and the diary list by comparing a part of the screen with reference screenshots in `local/games/GAME/screens/`: for Harvest Moon, `title-menu.png` and `diary-list.png`. They are screenshots of the game, so they stay in `local/`. Make them once with `redux-control --screenshot` while the game shows each screen, or give another folder with `--screens`.

- `--save-state SLOT` saves a state once the room shows, so that you can [retry from it](#run-faster-and-retry-from-a-save-state). It overwrites what the slot held. Pick a slot whose state you no longer need, from your list of what each slot holds: an agent's permission check refused a first run with `--save-state 9`, because it would have overwritten slot 9's state.
- `--keep-screens DIR` writes each screenshot that the script takes to DIR, numbered, so that you can see where a load stopped. Keep a screen check's box tight on text that differs between screens, and its limit low, as [Save to a diary](tooling-saves.md#save-to-a-diary) explains.
- `--no-restart` drives the emulator that is running, from its start, without a card.
- `--watch` starts the emulator with breakpoints on and the watch script loaded, for [`watch-code`](#log-the-code-that-uses-save-bytes).
- `--pick N` loads the Nth save of the list, counted from 1. It was tested on Suikoden only.
- `--list-state SLOT` saves a state at the list of saves, and `--from-list SLOT` starts from that state, on the card that is already in the emulator, instead of starting the emulator again.

Pack the saves you want to test onto one card, and load each from the list. In Suikoden, a save takes two blocks, so `build-card` with `--in-place` and six `--add` fits 7 on a card. At speed 4, starting the emulator took 15 to 60 seconds, and each load from the list about 7 ([E021](../games/suikoden/evidence-log.md#e021-trace-the-area-bytes-bit-7-and-the-play-times-reset-and-run-a-battle)):

```powershell
uv run load-card --game suikoden e022-events1 --list-state 7
uv run load-card --game suikoden --from-list 7 --pick 4
```

The script exits with 0 when a room shows, with 2 when a screen doesn't show or the game stops counting frames for 30 seconds, and with 1 when it can't reach the emulator. A load that ends in an event over a black screen looks like "Now Loading" to the size check, so when the check runs out, look at the last kept screenshot or read RAM before you call the load stuck.

With PCSX-Redux 33635.20261208.1.x64 at real-time speed, `load-card e069-z-base` loaded the Harvest Moon card E069 had built, in one call: the title menu showed after 9 presses of START, the diary list matched its reference, and a room showed at frame 5,017, after 10 checks. The area head read place 0/2, the house, and the last screenshot showed the farmer in it. The reference screenshots were E069's, taken with the same emulator and disc.

For Suikoden, add `--game suikoden`. The references are `redux-title-menu.png` and `redux-file-list.png` in `local/games/suikoden/screens/`. At speed 4, its cards loaded in under 30 seconds: the title menu showed after 4 or 5 presses of START, and a room at about frame 4,500. The game takes START to the title menu, but only X picks a row, and "Load file?" takes a second X. In the game, Square opens the menu, X talks and confirms, and Circle goes back. The first press after a choice opens can be lost: wait 200 frames before you move its cursor. At speed 1, a load took 75 seconds. Don't put a shorter `timeout` on `load-card`: when it runs out, it can kill the emulator too, and the error, a connection closed by the remote host, looks like a crash.

For Suikoden II, add `--game suikoden-ii`. The references are `title-menu.png`, with NEW GAME and CONTINUE, and `file-list.png`. Its list of saves runs down three columns of three rows, and `--pick` follows that order. Seven saves fit on a card, and each load from the list took about 11 seconds.

Leave PCSX-Redux's SPU `"Speed"` in `pcsx.json` at 1 for Suikoden II. At 8, the emulator sometimes loses the signal that a sound transfer has ended, and the game waits for it on a black screen for good. To go on from there, mark the event as delivered: the word at 0x120 points to the BIOS's event table, whose first entry was the SPU's in every case seen, and writing 0x4000 to the entry's second word lets the game continue ([E002](../games/suikoden-ii/evidence-log.md#e002-make-the-first-save)).

To move Suikoden II's hero by writing RAM, change the position record, not the copy at 0x80025968, which the game derives. Keep to multiples of 8 pixels, because scripted walks from other positions never end. Move at most 12 pixels every 2 frames, so that the map loads, and wait about 110 frames after a change of screen.

## Run a card's saves at once

`run-saves` runs several copies of PCSX-Redux, and tests a card of seven saves in the time of two. Name the saves by their place in the list, then the steps to run on each. It supports Suikoden II:

```powershell
uv run run-saves 001-first-save "1 w:60 DOWN:30 shot:down diff" "1 TRIANGLE:4:60 chg:menu CROSS chg:page"
```

The steps are the buttons, as `DOWN:FRAMES:WAIT`, and those that `run-saves --help` lists: `shot` and `ram` keep a file, `poke` and `peek` write and read, `tp` moves the hero, `diff` prints the bytes of the state that differ from the save, and `chg` those that changed since the last `chg`. Everything goes to `local/scratch/GAME/runs/`. Seven saves with a few menu steps each took 20 to 40 seconds on four copies, against about 35 seconds for each save on one.

Each copy has a folder, `local/emulators/copies/N`, which the script makes from `local/emulators/pcsx-redux/` the first time, and its own port. It keeps a state at the list of saves, so only its first save waits for the boot. The script stops only the copies that it started, and a copy that crashes starts again for its next save. These points came from the runs, and hold for another game too:

- Call a save stopped when the frame count stands still for 6 seconds. PCSX-Redux pauses on a CPU exception, such as a jump to a wrong address, so a stopped count means that the game crashed. `ReduxClient.registers` then says where. An `epc` of 0x80000080 means that the exception handler itself was gone: something wrote through a null pointer first, over the start of RAM. Watch that range with [`watch-code`](#log-the-code-that-uses-save-bytes) to find the code that did it.
- After each step, compare the whole state in RAM with the state before it. One pass through Suikoden II's Settings page found five fields this way.
- The copies run with `-no-ui`. With seven copies at work, one with a window ran at 72 frames a second, and one without at 350. Without a window, the web server's `/state/save` and `/state/load` return error 500, so the control script keeps the states itself, with `keep_state` and `bring_state` of `ReduxClient`.
- Only one run can use a copy at a time. Each run holds a local port for each of its copies, and a second one stops with an error: give it other copies with `--first`. Before the scripts did this, a run that was told to stop but didn't kept writing its saves into another run's games, and all results of that hour had to be thrown away. Stopping `uv` or a `timeout` doesn't stop the Python process under it, so use `--limit`, or check that no runner and no copy is left.

To repeat an action in another game, such as a fight, import `Copy`, `claim`, and `run_jobs` from `retrosave.run_saves` in a scratch script. Subclass `Copy`, have its `start` reach the place and keep a second state there, and have each job bring that state back, write its values and the random seed, and play. Suikoden's 94 fights took 70 seconds this way on four copies, where one copy with a window at speed 1 took 40 seconds for each ([E038](../games/suikoden/evidence-log.md#e038-measure-every-growth-value-at-every-level)). Before you read a result, wait until the values stop changing: the first run read some characters halfway through their levels.

## Open a program of a game's castle

To test a field that only a late screen shows, start an edited save next to someone who opens that kind of screen, and swap the program in RAM. In Suikoden II, the table at 0x800EB590 points to the file entries of the shops and castle programs. Write another program's pointer over the storehouse's, and talk to Barbara for programs that load at 0x8010DC50, or over the teleport's, and talk to Viki for those at 0x8015DC50 ([E013](../games/suikoden-ii/evidence-log.md#e013-open-the-castles-programs-from-edited-saves)). A program at the wrong address stops the game. Swapping the inn's programs didn't work.

To find someone in an area, read the people's positions from RAM. In Suikoden II, the word at 0x80025924 points to their records, which are 0x50 bytes apart, with x and y as 16.16 pixels: the party first, then the area's people. Write the hero's position 18 pixels below one of them, press UP and X, and the message names the person.

## Watch the save in RAM

`probe-save` runs steps in PCSX-Redux, and after each one prints the bytes of the save's copy in RAM that changed, by save offset. It supports Suikoden and Suikoden II. Load a card first, then page through an event:

```powershell
uv run probe-save --game suikoden --card e016-dies --sheet local/scratch/suikoden/sheet.png shot UP:8 talk:30 shot
```

The steps are [`redux-control`'s](#drive-pcsx-redux) buttons, `wait`, `save`, and `load`, and also `shot`, which takes a screenshot, and `talk:N`, which presses X N times with 60 frames between, and takes a screenshot after every 10. `--card` compares the first read with that card's save, so that you see what loading it changed. `--sheet` joins the screenshots, four across, into one PNG. Bytes that change all the time, such as Suikoden's screen fade, are left out unless you give `--all`. In a menu, `talk` can change a setting, so page only through text.

## Log the code that uses save bytes

`watch-code` logs each instruction that reads or writes the save bytes you choose, while the game runs in PCSX-Redux. Start the emulator with `load-card --watch`, then name the bytes, and give [`redux-control`'s steps](#drive-pcsx-redux) after `--steps`, or play by hand:

```powershell
uv run load-card 004-first-save --game suikoden --watch
uv run watch-code --game suikoden 0x284:4 0x2A0:4 --steps UP:20 SQUARE wait:120
uv run watch-code --game suikoden 0x284:4 0x2A0:4
```

For Suikoden, name bytes by save offset, as `OFFSET` or `OFFSET:SIZE`. For Harvest Moon, name fields as for [`card-fields`](tooling-saves.md#edit-and-show-save-fields-by-name), such as `player.idle_frames`. The first call starts watching, and each later call with the same bytes prints everything logged since then. `--clear` stops watching all bytes and forgets the log first. Each line gives the instruction's address, its width, how many times it ran, the return address and the frame of its first run, and the bytes it reached; `--all` prints them all when there are more than 6.

The breakpoints cover whole words, and the script keeps only the accesses that reach your bytes. It doesn't log a copy that the hardware makes by DMA, or a save state's load. It was tested with PCSX-Redux 33635.20261208.1.x64 on Harvest Moon, Suikoden, and Suikoden II.

Watch a byte through a battle before you write that nothing reads it. Suikoden II gets the address of a character's data from a routine of the main program, so no instruction holds the offset, and a search of all files missed the battle code that reads it. The watch found it in one fight ([E024](../games/suikoden-ii/evidence-log.md#e024-test-the-characters-flags-their-temper-in-battle-and-the-count-of-defeats)). To read such code, dump RAM while it's loaded.

## Snapshot RAM

`snapshot-ram` saves the 2 MiB of main RAM from a running emulator as `DEST/NNN-LABEL.bin`, with the next free number, as `watch-cards` numbers its copies. Offset 0 in the file is address 0x80000000. Use `--from duckstation` to read through DuckStation's GDB server, which pauses the game for the read, or `--from pcsx-redux` to read through the web server. DuckStation is the default. `--port` picks another port.

```powershell
uv run snapshot-ram local/scratch/facing facing left --from pcsx-redux
```

`--state FILE` takes RAM out of a DuckStation save state instead, with no emulator running, so states you made earlier can answer a new question:

```powershell
uv run snapshot-ram local/scratch/party no party --state local/games/suikoden/states/001-no-party.sav
```

It needs Python 3.14 or later, whose standard library decompresses Zstandard. It reads state version 109, which DuckStation 0.1-13119 writes, and refuses others, because RAM could start elsewhere in them. To add a version, compare one of its states with a snapshot of the same moment, then add it to `TESTED_VERSIONS` in `duckstation_state.py`. On the seven states of [E005](../games/suikoden/evidence-log.md#e005-compare-the-first-save-with-the-menus-and-the-earlier-save-states), it gave the same bytes as E005's scratch script.

## Narrow RAM snapshots

`narrow-ram` finds the addresses whose values follow a series of changes in the game. Take a snapshot after each change, then give rules that compare two snapshots by number:

- `same:A,B` keeps the values that are equal in snapshots A and B.
- `diff:A,B` keeps the values that differ.
- `up:A,B` and `down:A,B` keep the values that are greater or smaller in B than in A.

The script keeps the addresses that pass every rule, and prints each with its value in every snapshot. `--width` reads 1, 2, or 4-byte values, aligned to their width, and `--signed` reads them as signed. `--limit` sets how many addresses it prints, 40 by default.

To find a facing value, turn the character Left, Up, Left, and Down, with a snapshot after each turn, then keep the values that change with each turn and come back with the same facing:

```powershell
uv run narrow-ram local/scratch/facing diff:1,2 same:1,3 diff:3,4 diff:2,4
```

## Run faster and retry from a save state

Two settings cut the waiting:

- **Run faster than real time.** In `pcsx.json`, set `SPU` → `Speed` to 4 while PCSX-Redux is stopped, because it writes the file when it closes. The emulator then runs 4 times as fast. PCSX-Redux's source says that 0 or less runs it as fast as it can; that wasn't tested. The Lua scripts can't change it, so set it back to 1 before you play by hand. Edit the file from Bash, such as with `sed -i`: in Windows PowerShell 5.1, `Set-Content -Encoding utf8` adds a byte order mark to the file ([E067](../games/harvest-moon-back-to-nature/evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)). The scripts count frames, not seconds, so their waits still hold. See [the emulator setup](emulator-setup.md#install-and-start-it).
- **Retry from a save state.** After a card loads and the game reaches a room, save a state with `redux-control save:1`. When a test leaves the game stuck, load the state with `redux-control load:1` instead of loading the card again. A save state holds the whole console, so use it only to retry: an edited card's effect still needs a real load of the card.
- **Run each test from the state.** When one load feeds several tests, load the state before each, so that one test's changes don't reach the next. In Harvest Moon, emptying the farmer's hands for the request box would otherwise have taken away the basket that the next test needed ([E044](../games/harvest-moon-back-to-nature/evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)).
- **Test a flag against a control from the same state.** Save a state just before the action, run the action with the flag as loaded, then load the state, change only the flag in RAM, and run the action again. In Harvest Moon, the watering can added no fatigue and no skill with latch bit 3 set, and 1 fatigue and 40 skill a use after a script cleared it, from the same spot and the same water ([E045](../games/harvest-moon-back-to-nature/evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)). To show what a loaded field does when the game only reads it in some state, set the bit that starts that state in RAM from a save state, then run the same write with a known good value in the field. A write that stops the game leaves no state to go back to, so load the card again for the control. In Harvest Moon, setting the player's state flag bit 20 with markers in the event's animation block stopped the game, and with the body's block copied in, the game ran on ([E067](../games/harvest-moon-back-to-nature/evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)).

## Steer a character

`steer` walks a character in PCSX-Redux to a target position, read from two signed 32-bit values in RAM. The control script does the walking inside the emulator: each frame, it reads the position and holds the D-pad button for the axis with the larger gap, the way a person holds the D-pad. When that axis hasn't moved for 8 frames, it tries the other axis, and it goes back to the first axis after 20 frames on the other. `steer` starts the walk and waits for it to end. RIGHT raises X and UP raises Z by default; change that with `--x-plus`, `--x-minus`, `--z-plus`, and `--z-minus`.

With `--run`, the walk also holds Circle while the character is more than 300 units from the target. When the run ends, it lets go of every button for 6 frames, because a character can keep running while the direction stays held.

The walk ends in one of these states, which `steer` prints with the position and the frames it took:

- **reached:** both coordinates are within `--tolerance` units of the target, 12 by default.
- **blocked:** neither axis moves, such as against a wall or a table.
- **overshot:** the character crossed the target four times without stopping inside the tolerance.
- **timeout:** the walk ran `--max-frames` frames, 1,800 by default.
- **changed:** the 32-bit value at the walk's watch address changed. [`route`](#record-and-walk-routes) watches the area's scene this way, to stop a walk through a door when the next area loads; `steer` has no option for it.

A character that moves in fixed steps can only stop at some positions. If a walk ends as overshot, give a tolerance of at least half a step. In Harvest Moon, the farmer moves 41 units at a time from a standstill, so use `--tolerance 21`.

```powershell
uv run steer -1115 -607 --x-address 0x80071B00 --z-address 0x80071B08
```

Give negative targets as they are, such as `-1115`. Don't put `--` before them: the options that follow it aren't read as options.

The script exits with 0 when it reaches the target, and with 2 when the walk ends any other way. It doesn't steer around obstacles. When the game stops, the walk stops counting frames too, so `steer` stops the walk and exits with 1 after 120 seconds. Outdoors, give it a route in short legs around what's in the way: in Harvest Moon, game time runs while it presses, and three runs that stopped short of a spot behind field objects took the clock from 6:00 to 9:30 ([E029](../games/harvest-moon-back-to-nature/evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).

Right after the game loads a save, the character can ignore the first presses, and `steer` stops as blocked without moving. Run it again until the character moves: in Harvest Moon, it reached the diary on the second or third run ([E027](../games/harvest-moon-back-to-nature/evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).

To learn a route from a person who walks the character, record it with [`route record`](#record-and-walk-routes).

## Test bytes that loading may rebuild

To learn whether a game uses a block of its save or rebuilds it, put junk in one group of bytes in each save of a card, load each, and compare RAM with the file. One card settled Suikoden's last 452 bytes in 37 seconds at speed 8 ([E029](../games/suikoden/evidence-log.md#e029-test-the-smaller-blocks)). Compare the whole block: `run_events`'s `state` reads RAM only up to save offset 0x1DE3, and E027 missed the pointers after it. To find leftover memory, write a pattern into the save's buffer in RAM while the save menu is open, with `ReduxClient.write_ram`, and look for it in the card.

## Record and walk routes

`route` reads the current area's trigger zones from RAM, walks the character to a zone, and records and walks routes that it stores by name. It knows Harvest Moon: Back to Nature's addresses and zone layout, which [E043](../games/harvest-moon-back-to-nature/evidence-log.md#e043-read-the-areas-trigger-zones-from-ram-and-walk-recorded-routes) found from the decompilation; another game needs its own. It walks with the control script's walk, as [`steer`](#steer-a-character) does, with `--tolerance 21` by default. Each command takes `--file`, the routes file, `games/harvest-moon-back-to-nature/routes.yaml` by default, and `--port`.

`route zones` lists the zones of the area the farmer is in. The game copies them into RAM when the area loads, so the list changes with the area, the season, and the house's level. For each zone, it prints its index, kind, flags, and box, and how it acts:

- **press X facing N:** pressing X acts on the zone when a point 224 units in front of the farmer is inside the box and he faces that way. The list gives where to stand. Facing 0 is Down, 1 Left, 2 Up, and 3 Right.
- **walk in:** the zone acts when the farmer walks into its box. An exit's kind is the area it leads to, such as `exit_0x50` for the house, and the list gives where he appears there. A zone that also says **and press X** is a closed door: walk in, face that way, and press X.

The kinds' names, such as `pick_menu` for the diary and `cooking_menu` for the stove, are the decompilation's. The zones hold no walls or furniture, so `route` can't steer around them.

`route go ZONE` walks to a zone, given by index or by kind, such as `route go pick_menu`. For a zone that X acts on, it walks to a point 150 units back from where to stand, then walks the last stretch toward the zone, and turns with a 2-frame press if he faces the wrong way. It stops where X acts on the zone, and doesn't press X. For an exit, it walks into the box, presses X at a closed door, and waits until the next area has loaded and the farmer stands still. It walks in straight legs, so use it from an open part of the room, or at the end of a route.

`route record NAME` logs the farmer's position about 30 times a second while a person walks him, until he stands still for `--idle` seconds, 5 by default. Wait until it prints `walk now` before you start walking. It keeps the corners of the path and drops the points within `--epsilon` units, 40 by default, of a straight leg, and cuts each diagonal leg into legs of 200 units, because the walk moves one axis at a time. A walk through a door becomes a step into that exit zone. A walk that ends where X acts on a zone ends with a step to that zone, and any other walk ends with the farmer's facing. `--note` stores a note. The script rewrites the routes file, so it keeps no comments.

`route walk NAME` walks a stored route, and `route list` lists the stored routes. A route stores the place and scene it starts in, and `route walk` refuses to start in another place, and warns in another scene, such as another season. It walks each waypoint in turn and stops at the first that it can't reach. A waypoint also counts as reached when the walk stops blocked no farther from it than the tolerance plus one step of 41 units. When a walk stops blocked short of a waypoint, `route` steps the farmer one and two steps to either side and tries again: furniture can stop him a few units off the line that the recorded walk took.

`route animal RECORD` walks to an animal and presses X beside it. RECORD is the animal's record in the save image spec, such as `animals.livestock[0]`, `animals.chickens[3]`, `animals.dog`, or `harvest_sprites[0]`, and the script reads the record's position and place from RAM. It refuses an animal in another place than the farmer's. It stands 330 units from the animal on the farmer's side, along X or Z, whichever the farmer is further along, faces it, and reads the animal's position again: when the animal has moved more than 100 units, it walks again, up to `--tries` times, 6 by default. `--button` presses another button than X, and `--reach` sets another distance. In E072's cow card, on the farm, its first walk was blocked 50 units short, the second reached the cow, and X put the farmer on its back. The 330-unit reach was tested on a grown cow only; a chicken or the dog may need a shorter `--reach`, so record what works the first time you try one. A walk to an animal can stop short against the animal itself: the retry covers that, so one blocked walk isn't a failure.

```powershell
uv run route zones
uv run route go pick_menu
uv run route animal "animals.livestock[0]"
uv run route record house1-stove-to-diary --note "From the stove to the diary."
uv run route walk house1-door-to-diary
```

The script exits with 0 when it's done, with 2 when a walk stops short or a zone isn't there, and with 1 when it can't reach the emulator.

To tell that the character went through a door, watch both the area and the position. Harvest Moon moves the farmer to the next area's entry point before the area's scene value changes, so a walk can end blocked at coordinates of the next area while the old area still shows. `route` counts a jump of more than 400 units as a door ([E043](../games/harvest-moon-back-to-nature/evidence-log.md#e043-read-the-areas-trigger-zones-from-ram-and-walk-recorded-routes)).

Prefer `route go` to an exit over steering to a door by coordinates. In Harvest Moon, with the house at level 0, steering to the farmhouse door and pressing Left didn't take the farmer inside, and `route go exit_0x50` did ([E049](../games/harvest-moon-back-to-nature/evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited)).

With the house at level 2, `route go exit_0x0` stopped blocked by the furniture short of the door. Writing the farmer's position to X 3000 and Z 800, at 0x80071B00 and 0x80071B08, and holding Right took him out to the farm ([E068](../games/harvest-moon-back-to-nature/evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)).

An action zone has a height too: Harvest Moon acts on it only when the farmer's height is within 128 below and 120 above the zone's. `route zones` doesn't print the height, so the treasure of section 71, at height −1544, didn't act while the farmer stood on the ice below it, at −188. Where no walk reaches a zone, write the farmer's X, height, and Z in RAM, at 0x80071B00, 0x80071B04, and 0x80071B08, then press X; say so in the evidence log. Also write the facing, at 0x80071A38, so that the point in front of the farmer falls inside the zone. In the library, `route go` stopped blocked in the middle of the room, and writing each shelf's spot, at height 0 on the ground floor and −1440 upstairs, read all ten shelves. When the zone list gives a stand spot inside a furnished room, such as a library or a shop, write the position at once instead of trying `route go` first ([E069](../games/harvest-moon-back-to-nature/evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending), [E050](../games/harvest-moon-back-to-nature/evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures)).

Not every spot that the game acts on is a zone. Harvest Moon's shipping bin has none: the game ships an item that lands on the bin's ground, so `route zones` doesn't list it ([E044](../games/harvest-moon-back-to-nature/evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)).

Keep waypoints on the line that the person walked. The characters' collisions are tight: a walk that stopped 14 units off a recorded line was blocked by furniture that the recorded walk had passed, and a sidestep of one step got past it ([E043](../games/harvest-moon-back-to-nature/evidence-log.md#e043-read-the-areas-trigger-zones-from-ram-and-walk-recorded-routes)).

## Run a PocketStation program

PCSX-Redux and DuckStation don't run a PocketStation's program. A scratch script of about 200 lines does, with `uv run --with unicorn --with capstone`, the PocketStation's BIOS from `local/bios/`, and a raw memory card image as its flash memory. The [psx-spx PocketStation chapter](https://github.com/psx-spx/psx-spx.github.io/blob/0d531d3248b4aa85cbc990ee8a3e3a5331df6c81/docs/pocketstation.md) gives the memory map, the interrupts, the timers, and the flash bank registers. It ran two to six times as fast as the device, and several copies ran side by side ([E087](../games/harvest-moon-back-to-nature/evidence-log.md#e087-play-the-pocketstation-program-with-the-harvest-sprite)). These points took the most time:

- Read the program's code before you play it. Harvest Moon's is plain ARM code, copies its record to RAM at 0x480, and has a table of handlers for each screen, so one listing gave a prediction for every value.
- To start a file without setting the clock in the BIOS's menus, put a stub in RAM that calls `PrepareExecute` (SWI 8) and `DoExecute` (SWI 9), and run it in user mode.
- Run at most 40 instructions between interrupts. With 400, the interrupts left no time for the program.
- Don't call `emu_stop` or write memory from an I/O callback, because `unicorn` hangs or crashes. Note what to do, and do it after the slice.
- Harvest Moon takes bit 4 of `IOP_DATA` (0x0D80000C) as the docked signal, and quits at once when it's 1. Return 0 for a device that isn't docked.
- Put back the bytes at the two flash unlock addresses after a write, in the reverse order of the writes. Otherwise the card changes in a block that the program never wrote.
- Give each scenario its own process and its own copy of the card, and start them together. Up to ten ran at once, and a batch took about as long as its slowest scenario.
- Name a card copy in full. Two copies can share a number, and a pattern such as `075-*` picked the wrong one.
- Set the clock by writing the emulated clock's registers, which makes an hour or a midnight pass in seconds.

## What was tested with the emulators

On Harvest Moon, in December 2026, with PCSX-Redux 33635.20261208.1.x64 and DuckStation 0.1-13119:

- `redux-control` loaded a save state, read the farmer's position and facing, and saved a screenshot.
- `steer` walked the farmer from X −1320, Z −238 to the diary spot, X −1115, Z −607, in 7 presses.
- After the walk moved into the control script, `steer` walked the farmer through the house at level 1, from the wake spot to the diary, in 7 legs and 259 frames, with `--tolerance 21` and `--run` on the 3 longest legs. Pressing a few frames at a time, the same route had taken several minutes.
- With the speed set to 4, a card loaded in 31 seconds, about 243 frames a second, and the scripts' frame counts and waits worked unchanged.
- `snapshot-ram` read RAM from both emulators.
- `route` listed the zones of the house at level 1 and the farm, walked the farmer to the stove and the diary, where X opened each, and through the house's door both ways. It recorded scripted walks as routes, among them one through both doors, and walked them again ([E043](../games/harvest-moon-back-to-nature/evidence-log.md#e043-read-the-areas-trigger-zones-from-ram-and-walk-recorded-routes)).
- After four snapshots of the farmer turning, `narrow-ram` kept 30 addresses, among them the facing value at 0x80071A38 from [E010](../games/harvest-moon-back-to-nature/evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram).
