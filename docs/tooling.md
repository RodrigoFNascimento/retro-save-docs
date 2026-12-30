# Tooling

This page records the language and tools for the project's scripts, and why they were chosen. The scripts themselves are planned in [the roadmap](roadmap.md#scripts).

Mark any fact about a tool that this project hasn't checked, such as an install step or a requirement, with `TODO(verify)`. Don't state it from memory. Replace the marker once someone confirms the fact. When you confirm a menu path or other user interface detail, record the version of the tool you checked it in, because menus move between releases.

## Language

Write the project's scripts in Python 3. Python fits the work for these reasons:

- [Kaitai Struct](https://kaitai.io/) can generate Python parsers from a spec, and has a Python runtime library, so the same language reads saves and tests the specs.
- The standard library covers the byte work the method needs: reading card images, slicing blocks, comparing saves, and computing sums and CRCs.
- The scripts are small command-line tools, where a short edit-and-run loop matters more than speed.

## Environment and dependencies

Manage the environment with [uv](https://docs.astral.sh/uv/):

- Declare dependencies and the supported Python version in a `pyproject.toml` at the root of the repository. To add a script's entry to `[project.scripts]`, edit the file with a Python replacement that checks its text appears once, not with chained `sed` commands: a `sed` edit for `evidence-log` left a stray blank line among the entries.
- Commit the `uv.lock` file, so everyone runs the same dependency versions.
- Run scripts and tests with `uv run`, which creates the virtual environment when it's missing.
- Keep the virtual environment (`.venv/`) out of the repository.

## Tools

The scripts use these tools:

| Purpose | Tool |
| --- | --- |
| Tests | [pytest](https://docs.pytest.org/), with [pytest-xdist](https://pytest-xdist.readthedocs.io/) to run them in parallel |
| Watching the `memcards` folder | [watchdog](https://github.com/gorakhargosh/watchdog) |
| Compiling specs to Python parsers | The [Kaitai Struct compiler](https://kaitai.io/#download) |
| Reading data through generated parsers | The `kaitaistruct` Python runtime |

### Install the Kaitai Struct compiler

The compiler runs on Java. Install Java 8 or later before the compiler; [Kaitai Struct](https://kaitai.io/#download) recommends Java 21, and either a JDK or a JRE works. On Windows, install the compiler with the `.msi` installer, which adds `kaitai-struct-compiler` to your `PATH`, or unpack the `.zip` build and add it to your `PATH` yourself. In December 2026, the stable release is 0.11.

The `kaitaistruct` runtime doesn't need Java, and uv installs it with the other dependencies. Keep the runtime's version in step with the compiler's, because generated parsers only work with a matching runtime.

On Windows 11, in December 2026, winget installed both: `winget install --id Microsoft.OpenJDK.21 -e` for Java, which asks for administrator rights, and `winget install --id Kaitai.StructCompiler -e` for compiler 0.11. Open a new terminal afterward, so it picks up the new `PATH`.

To try a spec without installing anything, use the [Kaitai Struct Web IDE](https://ide.kaitai.io/), which runs in the browser.

## Scripts

The scripts live in `src/retrosave/`, and their tests in `tests/`. A script with subcommands can't take an optional positional argument before them: the subcommand's name would be read as its value, so make such an argument an option, as `--decomp` is. In a docstring, write a path with forward slashes, such as `../hmbtn-decomp`: a backslash path such as `..\hmbtn-decomp` makes Python warn of an invalid escape sequence. A test can reuse another test file's helpers, such as `make_png`, with `from test_screen import make_png`: `tests/` isn't a package, so `from tests.test_screen` fails. Keep the scripts' output in ASCII: on Windows, output piped to a file uses the system code page, which can't print characters such as arrows. In a script with subcommands, store the subcommand's name under a key that no option uses, such as `action`: an option named `--command` overwrote a subcommand stored as `command`, and `disc-data uses --command 6` failed until the key changed. Run the tests from the root of the repository: When a test builds a synthetic card, check that its marker bytes don't already pass the checksums before you test a checksum warning: `card-fields`' test of a stale checksum first passed for the wrong reason, because each block's repeated marker byte made every chunk's checksum right, until the test corrupted one byte.

```powershell
uv run pytest -n 4
```

`-n 4` runs the tests in four processes at once, with [pytest-xdist](https://pytest-xdist.readthedocs.io/). On a computer with 16 logical processors, the whole suite of 537 tests took 12 seconds instead of 25, and 6 processes were only a second faster. Leave it out for one or two test files.

The tests also check every Markdown file that git tracks: each relative link must name a file that exists, and each `#anchor` must name a heading of its file, by GitHub's rule for anchors. A broken link fails `test_repository_links_and_anchors_resolve`, which lists each one with its file and line. To check only the links, such as after you rename a heading:

```powershell
uv run pytest tests/test_markdown_links.py
```

The check skips links with a scheme, such as `https:`, and links inside code. In December 2026, it checked 882 relative links in 13 files, 846 of them with anchors.

### Extract a save from a memory card

`extract-save` reads a raw 128 KiB PlayStation card image, such as DuckStation's `.mcd`, and writes one save to its own file. It follows the card layout in the [psx-spx memory card data format](https://psx-spx.consoledev.net/controllersandmemorycards/).

To list the saves on a card, with their filenames and blocks:

```powershell
uv run extract-save local/games/GAME_NAME/cards/001-LABEL.mcd --list
```

To extract a save, give an output file in the `local/` folder. When the card holds more than one save, name the save with `--name` and its filename from the list:

```powershell
uv run extract-save local/games/GAME_NAME/cards/001-LABEL.mcd -o local/scratch/001-LABEL.bin
```

The output is the save's blocks joined in the order the directory chains them. Offset 0 is the start of the save's first block, its title frame, which begins with `SC`. Save offsets in the evidence logs count from this point.

The script reports problems that leave the save readable as warnings, such as a frame checksum that doesn't match or a directory size that disagrees with the block chain. It stops with an error when it can't follow the chain. It refuses to overwrite an output file unless you pass `--force`.

With DuckStation 0.1-13119, `extract-save` read all four Harvest Moon card copies of E001 to E005 without warnings. Its output for `002-first-save-complete` matched card offsets 0x2000 to 0x9FFF byte for byte.

### Compare two saves

`compare-saves` compares two files and lists the bytes that differ, grouped into runs of adjacent offsets. Each input can be a save from `extract-save`, a memory dump, or a raw card image. It reads a card image as the save it holds, so offsets count from the save's title frame, as in `extract-save`'s output.

To compare the saves on two card copies:

```powershell
uv run compare-saves local/games/GAME_NAME/cards/001-BEFORE.mcd local/games/GAME_NAME/cards/002-AFTER.mcd
```

Each line gives a run's offset, its length, and its old and new bytes in hexadecimal. The last line counts the bytes that differ and the runs they fall in. Use these options to narrow the output:

- `--start` and `--length` compare only part of the files, such as the save's buffer in a memory dump. They take decimal or `0x` hexadecimal values, and the output keeps offsets from the start of the file.
- `--gap` joins runs separated by at most this many unchanged bytes.
- `--max-bytes` sets how many bytes each side of a line shows before it's shortened. The default is 16.
- `--name` picks the save when a card holds more than one, as in `extract-save`.
- `--raw` compares card images byte for byte, instead of the saves they hold.

When the inputs differ in size, the script warns and compares only the length they share.

On the Harvest Moon card copies and dumps of E002 to E005, `compare-saves` gave the same changed bytes and counts as the evidence log, except for one count in E003, which the log had taken over the first 27,392 bytes only. The log now gives the count over all 32,768 bytes.

### Watch the memory cards

`watch-cards` watches an emulator's memory card folder, and copies a card to your `cards/` folder each time the card changes. It copies every change, because one save can reach the card file in more than one write (see [E002](../games/harvest-moon-back-to-nature/evidence-log.md#e002-first-save-reaches-the-card-in-two-writes)). A write that leaves the card's bytes unchanged makes no copy. Nor does a write that changes only card offsets 0x1F80 to 0x1FFF, the last directory frame, which holds no save. Suikoden rewrote it several times each session, which made 30 useless copies in the runs of [E006](../games/suikoden/evidence-log.md#e006-load-edited-saves-to-test-the-checksum), [E007](../games/suikoden/evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location), and [E009](../games/suikoden/evidence-log.md#e009-load-edited-saves-to-test-the-item-list-the-place-and-moneys-size) before the script skipped it.

Start it before you play, with the game's card and the label for the first save:

```powershell
uv run watch-cards local/emulators/duckstation/memcards local/games/GAME_NAME/cards --card "GAME TITLE*" --label "first save"
```

Each copy is named with the next free number in the folder and the current label, such as `003-shipped-one-turnip.mcd`. To change the label, type the new one in the script's window and press Enter, before you save in the game. Labels are lowercased, with hyphens between words. Press Ctrl+C to stop.

Use these options:

- `--card` picks the cards to watch by filename pattern. The default, `*.mcd`, watches every card in the folder, so narrow it when other games have cards there.
- `--settle` sets how many seconds a card must stay unchanged before it's copied. The default is 2.

Because the label stays until you change it, a late second write gets the same label as the save it completes, with the next number. Rename the copies afterward if the evidence log needs to tell them apart, as with `001-first-save-incomplete` and `002-first-save-complete`.

The script also adds a line for each copy to `watch-log.tsv` in the same folder: the time, the copy's name, the source card, its size, and how many bytes changed since the previous copy. The time shows how long after a save a late write arrived.

When the script starts, it reads the cards already in the folder without copying them, so the first copy comes from the next change. A card that appears later, such as the first save of a new game, is copied as soon as it settles.

On a scratch folder, `watch-cards` copied the Harvest Moon card copies `001-first-save-incomplete`, `002-first-save-complete`, and `005-day2-spent-200g-saved` byte for byte as they were written in turn. It skipped a rewrite with the same bytes, and counted 5,376 changed bytes for the second write of E002, which is card offsets 0x8B00 to 0x9FFF. It hasn't yet been run with DuckStation writing the card.

### Identify a disc image

`identify-disc` reports what you need to match a disc image against [Redump](https://redump.info/): the file's size, its CRC-32, MD5, and SHA-1, its sector format and sector count, the volume identifier, and the file that `SYSTEM.CNF` boots, with the serial that the file's name gives. It reads the sectors and the ISO 9660 file system as the [psx-spx CDROM disk format](https://psx-spx.consoledev.net/cdromformat/) describes them.

Give it the disc's data track, such as a `.bin` or `.iso` file:

```powershell
uv run identify-disc local/games/GAME_NAME/disc/IMAGE.bin
```

The checksums cover the whole file as it is, because Redump lists checksums of raw tracks. The script tells raw 2,352-byte sectors, whose first sector starts with the CD sync pattern, from 2,048-byte user data sectors, whatever the file's extension. A converted image with 2,048-byte sectors still gives its serial, but its checksums won't match Redump's.

The serial comes from the boot file's name, such as `SLUS_011.15` for SLUS-01115. The disc doesn't store it as such, so confirm it with the Redump entry that the CRC-32 finds. A serial can also cover more than one release: both North American releases of Suikoden are SLUS-00292, and only the checksums tell them apart ([E001](../games/suikoden/evidence-log.md#e001-identify-the-disc)). When the boot file's name doesn't follow that pattern, the script warns and gives no serial.

On the Harvest Moon disc image, `identify-disc` gave the same size, sector count, checksums, volume identifier, and boot line as [E006](../games/harvest-moon-back-to-nature/evidence-log.md#e006-identify-the-disc), and the serial SLUS-01115.

### Drive PCSX-Redux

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

To look at many screenshots, tile them into one contact sheet with `contact_sheet` from `retrosave.screen`, which needs no Pillow, and read the sheet once. In E069, one sheet of 14 screenshots showed the whole ending's text, in reading order, where 14 separate images would have cost 14 reads ([E069](../games/harvest-moon-back-to-nature/evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)).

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

### Load a card into PCSX-Redux

`load-card` loads a memory card into PCSX-Redux and waits until the game shows a room. Give it the card's name in the game's `edited/` or `cards/` folder under `local/games/GAME/`, without `.mcd`, or a path to a `.mcd` file:

```powershell
uv run load-card e069-z-base
```

PCSX-Redux reads the card in slot 1 only when it starts, so the script stops PCSX-Redux, both `pcsx-redux` and `pcsx-redux.main`, waits until the old web server stops answering, copies the card into the emulator's `memcards/` folder under the card's own name, and starts PCSX-Redux with it, as [the emulator setup](emulator-setup.md#install-and-start-it) does by hand. The game's saves go to that copy, not to your card. It drives only a new emulator: when the emulator that answers has already counted 600 frames or more, it stops with an error, because an old emulator that still holds the port would play the previous card.

Then it goes from the title to a loaded save, the way the game's profile in `load_card.py` describes. For Harvest Moon: Back to Nature, it waits 1,500 frames, presses START every 90 frames until the title menu shows, picks Continue and the card, checks that the diary list shows, picks the first diary, and takes a screenshot every 120 frames, 20 times at most, until one is larger than 60 KB, the size of a room. It prints each stage and the frame count when the room shows.

It knows the title menu and the diary list by comparing a part of the screen with reference screenshots in `local/games/GAME/screens/`: for Harvest Moon, `title-menu.png` and `diary-list.png`. They are screenshots of the game, so they stay in `local/`. Make them once with `redux-control --screenshot` while the game shows each screen, or give another folder with `--screens`.

- `--save-state SLOT` saves a state once the room shows, so that you can [retry from it](#run-faster-and-retry-from-a-save-state). It overwrites what the slot held. Pick a slot whose state you no longer need, from your list of what each slot holds: an agent's permission check refused a first run with `--save-state 9`, because it would have overwritten slot 9's state.
- `--keep-screens DIR` writes each screenshot that the script takes to DIR, numbered, so that you can see where a load stopped. Keep a screen check's box tight on text that differs between screens, and its limit low, as [Save to a diary](#save-to-a-diary) explains.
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

### Run a card's saves at once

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

### Open a program of a game's castle

To test a field that only a late screen shows, start an edited save next to someone who opens that kind of screen, and swap the program in RAM. In Suikoden II, the table at 0x800EB590 points to the file entries of the shops and castle programs. Write another program's pointer over the storehouse's, and talk to Barbara for programs that load at 0x8010DC50, or over the teleport's, and talk to Viki for those at 0x8015DC50 ([E013](../games/suikoden-ii/evidence-log.md#e013-open-the-castles-programs-from-edited-saves)). A program at the wrong address stops the game. Swapping the inn's programs didn't work.

To find someone in an area, read the people's positions from RAM. In Suikoden II, the word at 0x80025924 points to their records, which are 0x50 bytes apart, with x and y as 16.16 pixels: the party first, then the area's people. Write the hero's position 18 pixels below one of them, press UP and X, and the message names the person.

### Save to a diary

`save-diary` saves Harvest Moon: Back to Nature to a diary in PCSX-Redux and waits for the next morning. Run it with the farmer in his house:

```powershell
uv run save-diary 2
```

It walks the farmer to the diary with [`route`](#record-and-walk-routes)'s walk, opens it with a short press of X, moves the cursor to "Make diary entry and then sleep", picks memory card slot 1, or 2 with `--card-slot 2`, and the diary you give, 1 to 3. When the game asks "OK to overwrite this diary?", whose cursor starts on No, it moves to Yes and confirms. Then it takes a screenshot every 120 frames, 30 times at most, until one is the size of a room. With `--no-walk`, it opens the diary from where the farmer stands.

Before each press that picks a row, it checks the screen against reference screenshots in `local/games/harvest-moon-back-to-nature/screens/`, as [`load-card`](#load-a-card-into-pcsx-redux) does: `diary-menu.png`, the diary's menu with the cursor on its first row; `save-card-slots.png`, the memory card slots; `save-list.png`, the list of diaries to save to with the cursor on Diary 1; and `save-overwrite.png`, the overwrite question with the cursor on Yes. A cursor on a lower row is checked against the first row's cursor in the reference, moved down by the rows' spacing. When a screen doesn't match, the script stops with exit code 2 before the next press, and prints how far each screen was from its reference. `--keep-screens DIR` keeps each screenshot it takes.

The game writes the card file in PCSX-Redux's `memcards/` folder; copy it to your `cards/` folder to keep it.

Keep a screen check's box on text that differs between screens, and its limit low. A box of sparse text over a plain fill scores close to another screen with text in the same place: the first run's check for the overwrite question, over the whole message box with a limit of 25, scored 16 against "Saving to memory card slot 1", matched it, and pressed Up during the save. The save still finished. On the screens of E070 and of these runs, a box scored 0 to 4 against its own screen and 14 to 38 against the others, so the text boxes now match up to 8. A cursor on the right row scored up to 14, because the row's own background differs a little from the first row's, and about 40 on a wrong row, so the cursors match up to 20.

To find where a cursor or a line of text sits, compare two screenshots inside a box that holds only the menu, not the whole screen: the save screens' background tiles scroll, so a difference over the whole screen covered all of it. Before a new script's screen checks drive the game, score them in one Python script against screenshots you already have, each check against its own screen and against the screens that come before and after it, and set each limit between the two. The first run of `save-diary` used limits that weren't scored this way, and pressed a button during a save; scoring the kept screenshots then set every limit at once.

With PCSX-Redux 33635.20261208.1.x64 at real-time speed, after `load-card 010-bought-chicken-saved`, `save-diary 2` saved over Diary 2, which the first run had made, through the overwrite question, and `save-diary 3` saved to the empty Diary 3 without one. Each call took about 30 seconds and woke in the house. The card then held Diary 1 at day index 4, as loaded, Diary 2 at day index 6, and Diary 3 at day index 7.

To sleep many nights in a row, give `--nights N`, and `--show FIELD` for each field under test, named as for [`card-fields`](#edit-and-show-save-fields-by-name):

```powershell
uv run save-diary 1 --nights 6 --show "villagers[3].affection" --show "villagers[7].affection"
```

It prints one line for each night, with each field's value in RAM before and after it, and saves over the same diary each time. Run it in the background, and read the lines when it ends: at real-time speed, each night took about 50 seconds. A morning event can take the farmer out of the house: the graveyard's prayer on Spring 9 and another event on Spring 17 stopped E073's run. The script then prints the last night's steps, writes a screenshot to `local/scratch/save-diary-stopped.png`, or to `--stopped FILE`, and exits with 2. Look at the screenshot, page through the event, and start the script again for the nights that are left. On E073's card, `--nights 6` slept three nights and stopped at the graveyard's prayer, on the morning where E073 met it. To keep each night's card, or to write to RAM between nights, call `save` and `sleep_nights` from a script of your own ([E073](../games/harvest-moon-back-to-nature/evidence-log.md#e073-sleep-eleven-nights-without-talking-to-the-girls)).

### Edit and show save fields by name

`card-fields` edits a Harvest Moon: Back to Nature save on a card copy by the field names of [`hmbtn_save_image.ksy`](../games/harvest-moon-back-to-nature/hmbtn_save_image.ksy), or of [`hmbtn_save_jp_image.ksy`](../games/harvest-moon-back-to-nature/hmbtn_save_jp_image.ksy) for a Japanese save, and shows fields from a card or from the running game. Use it instead of a scratch script that writes bytes at offsets.

```powershell
uv run card-fields edit 031-e040-a-animals-overnight e071-b-night --from-diary 2 --diary 1 --set "animals.chickens[1].actor.hearts=220" --or "animals.chickens[1].actor.flags=0x50" --clear animals.dog.actor.flags=0x22
uv run card-fields show e071-b-night "animals.chickens[1]" animals.dog.actor.hearts
uv run card-fields show ram "player.held[1]"
```

A field is a spec path, with an index for each repeated field on the way, such as `animals.field_actions[0].countdown`, or `@OFFSET:SIZE` for raw bytes of the save image, such as `@0x228E:1` for an event flag byte. `edit` copies the card, takes the image of diary `--from-diary`, which is `--diary` by default, applies `--set`, `--or`, and `--clear` in the order you give them, puts the image into diary `--diary`, 1 by default, and recomputes the checksums in the order [Checksum](../games/harvest-moon-back-to-nature/save-layout.md#checksum) gives. It prints each edit with its image and save offsets and the old and new bytes. A value is a number, such as `-3800` or `0x15B`, written little-endian across the field, or `x:` and hex bytes for a field of any size, such as a whole farm action. `--or` and `--clear` set and clear a mask's bits. The diary must already be on the card: the script doesn't add directory entries. A copy of another diary's blocks keeps that diary's title frame, which the next save rebuilds. The edited card goes to `local/games/harvest-moon-back-to-nature/edited/`, and `--force` replaces one that exists.

`show` prints each field with its image offset, its value, and its value in hex; for a field of a user type or a repeated field, it prints every field inside it. From a card, it reads diary `--diary`, 1 by default. With `ram`, it reads the field where the game keeps it while it runs: the image offset less its region's image offset, plus the region's RAM address, from [the region table](../games/harvest-moon-back-to-nature/save-layout.md#save-image). The save code builds the villager records from six fields of each villager's live record, so `show ram` reads those fields there, at the offsets in the decompilation's `villager.h`:

```powershell
uv run card-fields show ram "villagers[3].affection" "villagers[3].flags"
```

In the RAM dumps of E001, E004, and E005, all 37 villagers' six fields held what the save made at the same time holds, and in the running game, Karen's matched E073's card, with 0x200 in her flags. A field in a region that the game doesn't copy from RAM, such as the bytes at 0x213A, stops the script with an error.

On a card, the script tells the Japanese release from the North American one by the save's filename, so `edit` and `show` take the same arguments for both. The fields have the same names, at other offsets, and a name takes 14 bytes instead of 18. RAM doesn't tell them apart: for `show ram`, give `--release japan` for the original edition or `--release japan-rev1`. The other Harvest Moon scripts, such as `save-diary`, `route`, and `find-code`, know only the North American release's addresses. `card-fields` made the same image as E075's scratch script for its edited Japanese save.

`card-fields` rebuilt E071's cards A and B, from card copy 031, byte for byte as E071's scratch script had built them, and `show ram` read card B's chickens, dog, and hands in the running game as the scratch script had.

Take a long `x:` value from a card, with `card-fields show` or a short script, instead of typing it: a farm action typed by hand came out 17 bytes short, and only the size check stopped it.

To bring the farmer to an animal, edit the card to put the animal on the farm near the house's door, with its place area 1 and a position, as E052 did with a chicken, and run [`route animal`](#record-and-walk-routes). In the barn, the troughs blocked a walk by hand through ten screenshots without reaching the cow, and on the farm a script reached it at once ([E072](../games/harvest-moon-back-to-nature/evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)).

To give a villager something, write the farmer's position 250 units from the villager, facing it, and press X. A villager's live record holds its position at byte 0x30, but while flag bit 11 is set, an event has placed it, and it stands at the position at byte 0x60 and answers from the event. In the church, four tries beside byte 0x30's position only threw the item on the floor. Leaving the area and coming back ended the event, and the next press reached him ([E074](../games/harvest-moon-back-to-nature/evidence-log.md#e074-litter-give-a-hated-gift-hit-a-chicken-and-confess-at-the-church)).

To play many events in a row, start each by its trigger's conditions, and page through it with X. When it stands still with no new message, it waits for the farmer: put him beside each person whose flag bit 11 is set, one side after another, press X, and give each try only about 330 frames, because a running event never counts as idle. With 1,500 frames a try, a minute was too short to find who talks at a festival. For an event with the wife or the child, write the marriage first and sleep a night ([E084](../games/harvest-moon-back-to-nature/evidence-log.md#e084-play-every-event-and-read-what-it-shows)).

When an event doesn't start, or stops the game, suspect the set-up first. Setting every done flag to keep other events away also claims a child who has no name, and a wrong done flag left clear, or another event of the same morning, keeps the wanted one from starting. When the game stops, read the CPU's `pc` and `ra` with `PCSX.getRegisters()` in a Lua handler: the same address in every run points at the cause. Count an event as played only when the running request is its own ([E086](../games/harvest-moon-back-to-nature/evidence-log.md#e086-play-the-events-that-e084-only-read)).

On a sunny morning on the farm, a villager can bring a gift: the event stops the farmer's walk, and the gift ends up in his hands, where it keeps X from acting on anything else. Page through the event, and put the gift away with R2, before you test what X does ([E072](../games/harvest-moon-back-to-nature/evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)).

### Build a card of edited saves

`build-card` copies a card that holds one save, changes bytes in the save, and repairs what the game checks. It supports Suikoden, whose repair is the checksum and the second copy, and Suikoden II (`--game suikoden-ii`), which needs none. For Harvest Moon, use [`card-fields edit`](#edit-and-show-save-fields-by-name).

```powershell
uv run build-card local/games/suikoden/cards/004-first-save.mcd -o local/games/suikoden/edited/NAME.mcd --game suikoden --in-place "0x285=02 0x2A0=u32:1111 0x414-0x80 0x439+0x04"
```

An edit is an offset from the start of the save, then `=` and hex bytes, `=u8:`, `=u16:`, or `=u32:` and a number, `+` and a mask of bits to set, or `-` and a mask of bits to clear. `--in-place` edits the card's own save, which leaves one save for `load-card` to pick. `--add` keeps the original and adds an edited copy, once for each time you give it; change the level at 0x208 to tell the copies apart in the load menu. The script never writes over the base card.

To run an event from Suikoden's scripts, set the area, the screen, and the position, and make its conditions true. Take the area byte from [the table of places](../games/suikoden/save-layout.md#places), not from the file's name: three cards of [E012](../games/suikoden/evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment) loaded the wrong place before the table was found. An event's record in the area file starts with its position, two 16-bit values, and a trigger without condition 5 starts by itself. Condition 5 waits for a press.

Give the save the party that the event expects. Script command 0x3B lists the characters who act in it, after a count, and an event that moves someone who isn't in the party stalls, or freezes the game. Set the party's size at 0x287, the characters at 0x28C, and their order at 0x292, as in `0x287=03 0x28c=080204ffffff 0x292=000102ffffff` ([E022](../games/suikoden/evidence-log.md#e022-run-30-events-and-compare-their-flags)). In a script that waits for frames, stop when the frame count stands still, as `load_card.Driver.wait` does: `ReduxClient.wait_frames` waits forever on a frozen game. Set the castle's level at 0x2B8 for an event in the castle, or that leads there: at level 0, the party can end up in an area that doesn't exist.

### Watch the save in RAM

`probe-save` runs steps in PCSX-Redux, and after each one prints the bytes of the save's copy in RAM that changed, by save offset. It supports Suikoden and Suikoden II. Load a card first, then page through an event:

```powershell
uv run probe-save --game suikoden --card e016-dies --sheet local/scratch/suikoden/sheet.png shot UP:8 talk:30 shot
```

The steps are [`redux-control`'s](#drive-pcsx-redux) buttons, `wait`, `save`, and `load`, and also `shot`, which takes a screenshot, and `talk:N`, which presses X N times with 60 frames between, and takes a screenshot after every 10. `--card` compares the first read with that card's save, so that you see what loading it changed. `--sheet` joins the screenshots, four across, into one PNG. Bytes that change all the time, such as Suikoden's screen fade, are left out unless you give `--all`. In a menu, `talk` can change a setting, so page only through text.

### Log the code that uses save bytes

`watch-code` logs each instruction that reads or writes the save bytes you choose, while the game runs in PCSX-Redux. Start the emulator with `load-card --watch`, then name the bytes, and give [`redux-control`'s steps](#drive-pcsx-redux) after `--steps`, or play by hand:

```powershell
uv run load-card 004-first-save --game suikoden --watch
uv run watch-code --game suikoden 0x284:4 0x2A0:4 --steps UP:20 SQUARE wait:120
uv run watch-code --game suikoden 0x284:4 0x2A0:4
```

For Suikoden, name bytes by save offset, as `OFFSET` or `OFFSET:SIZE`. For Harvest Moon, name fields as for [`card-fields`](#edit-and-show-save-fields-by-name), such as `player.idle_frames`. The first call starts watching, and each later call with the same bytes prints everything logged since then. `--clear` stops watching all bytes and forgets the log first. Each line gives the instruction's address, its width, how many times it ran, the return address and the frame of its first run, and the bytes it reached; `--all` prints them all when there are more than 6.

The breakpoints cover whole words, and the script keeps only the accesses that reach your bytes. It doesn't log a copy that the hardware makes by DMA, or a save state's load. It was tested with PCSX-Redux 33635.20261208.1.x64 on Harvest Moon, Suikoden, and Suikoden II.

Watch a byte through a battle before you write that nothing reads it. Suikoden II gets the address of a character's data from a routine of the main program, so no instruction holds the offset, and a search of all files missed the battle code that reads it. The watch found it in one fight ([E024](../games/suikoden-ii/evidence-log.md#e024-test-the-characters-flags-their-temper-in-battle-and-the-count-of-defeats)). To read such code, dump RAM while it's loaded.

### Find the code that uses save bytes

`find-code` lists each instruction in a disc's program files that reads or writes the save bytes you choose. Name them as for `watch-code`:

```powershell
uv run find-code "local/games/suikoden/disc/Suikoden (v1.1).bin" --game suikoden 0x2F4:0x20 --pointers local/games/suikoden/dumps/001-first-save.bin
```

It traces each register back over the whole routine, through branches, loops, jump tables, and the stack, to an address that the code builds from constants, or to a pointer to the save's copy. It finds the pointers that a program file sets itself, and `--pointers` adds those that a RAM dump holds. Give a dump whenever you have one: Suikoden keeps a second pointer to its state at 0x8017C164, which the search of the disc alone missed, and with it an instruction that `watch-code` had logged.

- `indexed from` marks an address with an unknown index added to it, which may reach the bytes after it. `--near N` sets how many bytes before yours it can start, 0x40 by default. With `--near 0`, only an address that starts in your bytes counts.
- `pass` marks a call that gets the address of your bytes as an argument.
- `--files` prints one line for each file.
- In place of the disc image, a RAM dump searches the programs that were loaded when it was made.

When a call passes an address in the save's copy, the script traces the called routine with it, and marks what it finds `from a caller`. It follows the four arguments that calls pass in registers, inside a program file, and from any file into the executables. It doesn't follow a call from an executable or one overlay into another overlay, because several overlays share the same addresses. Nor does it follow an argument on the stack, or a pointer that it reads from a structure. No result is a prediction, not proof, so [test it in the game](methodology.md#7-write-up).

It also finds the routines that return an address in the save's copy, up to four calls deep, and goes on from their result. Suikoden II's main program gets each character's record from such a routine.

A dump helps only with pointers into the save's copy. When a game keeps its copy inside a larger block and holds a pointer to the block's start, add the pointer to `BASE_POINTERS` in `find_code.py`. When a game has few uses in its main program, look for such a pointer first: with Suikoden II's, the uses in the main program went from 21 to 756 ([E006](../games/suikoden-ii/evidence-log.md#e006-find-the-overlays-addresses-and-the-states-base-pointer)). To find it, disassemble a routine that should return a record, and see where it loads its address from.

The first search with a disc and a dump traces the whole save, and keeps the result in `local/scratch/find-code/`. It takes about 20 seconds for Suikoden II's 843 files, and a later search for any bytes takes half a second. A change to the disc, the dump, or the code that searches starts it afresh. So search one block at a time, as often as you like.

For a record in an array, search the array's first two records too. Code that picks a record by its number shows up as `indexed from` the first one, and a loop can start at the second:

```powershell
uv run find-code local/games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso --game harvest-moon-back-to-nature "villagers[0].flags" "villagers[1].flags" --near 0
```

In Harvest Moon, this found all five instructions that `watch-code` saw use `villagers[3].flags`, while a search for `villagers[3]` with `--near 0` found none of them. For `player.idle_frames`, following the calls found the read that `watch-code` saw at 0x800C981C, and the code that raises the count.

On Suikoden Rev 1, it read 346 program files, as [E036](../games/suikoden/evidence-log.md#e036-search-again-for-what-the-first-searches-missed) did, in about 10 seconds. It found the bits from 0x2F4 in the 12 area files that E036 lists, and in the main program. For the bytes that E036 calls unused, it found only two loops that start at 0x314, the byte before the item list. It listed all five instructions that `watch-code` logged for 0x285, 0x287, and 0x2A0 while the hero walked and opened the menu.

### Compare two releases' save code

To find how another release's save differs, run the save routines of both releases in a CPU emulator before you play either. For Harvest Moon, a script of about 100 lines, run with `uv run --with unicorn --with capstone`, gave the full region table, the slot record, and the checksum's place for three discs in seconds, and a save made in the game then matched it ([E075](../games/harvest-moon-back-to-nature/evidence-log.md#e075-compare-the-japanese-releases-save-with-the-north-american-one)):

1. Take the program files from the disc with `disc_programs` in `find_code.py`, and an overlay's address from `infer_base` in `mips_trace.py`.
1. Fill RAM with words that are all different and that are all valid RAM addresses, so that a pointer the routine follows leads somewhere. Then load the executable and the overlay.
1. Replace the calls into the BIOS, such as `memset`, with your own code, because the BIOS isn't there.
1. Call the routine that packs the save, and look up each word of its output to find the RAM it came from. Do the known release first: its result must match the layout you have.

To verify the other release's fields, replay the edited saves that you already have instead of planning new ones. Convert each to the other layout, load it on both releases, do the same thing on both, such as sleeping with a diary entry, and compare every field of the RAM and of the new save by name. Write the same value in the BIOS's random seed before the step. Then run a few saves on each release with a second seed: a field that differs between the seeds on one release is random or live, and one that differs only between the releases is a real difference. For Harvest Moon, a load and a night took about 18 seconds a save with four copies of PCSX-Redux running, each with its own folder and web port. The 151 saves found one difference in how the night works ([E077](../games/harvest-moon-back-to-nature/evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release)). Give each run a timeout on the frame counter, because a save can hang the game: without one, half of a batch stood still until someone looked.

The Japanese release confirms with Circle and cancels with X, the reverse of the North American one, and boots in PCSX-Redux with the BIOS SCPH101.

When a scripted talk or gift does nothing, check that the game took it as a talk before you call it a difference: read who the farmer talks to from RAM, and try again from the four sides of the person's current position. Every apparent difference between the two releases in E083 was a farmer who stood too far away, or beside something else that answers to the button.

### Snapshot RAM

`snapshot-ram` saves the 2 MiB of main RAM from a running emulator as `DEST/NNN-LABEL.bin`, with the next free number, as `watch-cards` numbers its copies. Offset 0 in the file is address 0x80000000. Use `--from duckstation` to read through DuckStation's GDB server, which pauses the game for the read, or `--from pcsx-redux` to read through the web server. DuckStation is the default. `--port` picks another port.

```powershell
uv run snapshot-ram local/scratch/facing facing left --from pcsx-redux
```

`--state FILE` takes RAM out of a DuckStation save state instead, with no emulator running, so states you made earlier can answer a new question:

```powershell
uv run snapshot-ram local/scratch/party no party --state local/games/suikoden/states/001-no-party.sav
```

It needs Python 3.14 or later, whose standard library decompresses Zstandard. It reads state version 109, which DuckStation 0.1-13119 writes, and refuses others, because RAM could start elsewhere in them. To add a version, compare one of its states with a snapshot of the same moment, then add it to `TESTED_VERSIONS` in `duckstation_state.py`. On the seven states of [E005](../games/suikoden/evidence-log.md#e005-compare-the-first-save-with-the-menus-and-the-earlier-save-states), it gave the same bytes as E005's scratch script.

### Narrow RAM snapshots

`narrow-ram` finds the addresses whose values follow a series of changes in the game. Take a snapshot after each change, then give rules that compare two snapshots by number:

- `same:A,B` keeps the values that are equal in snapshots A and B.
- `diff:A,B` keeps the values that differ.
- `up:A,B` and `down:A,B` keep the values that are greater or smaller in B than in A.

The script keeps the addresses that pass every rule, and prints each with its value in every snapshot. `--width` reads 1, 2, or 4-byte values, aligned to their width, and `--signed` reads them as signed. `--limit` sets how many addresses it prints, 40 by default.

To find a facing value, turn the character Left, Up, Left, and Down, with a snapshot after each turn, then keep the values that change with each turn and come back with the same facing:

```powershell
uv run narrow-ram local/scratch/facing diff:1,2 same:1,3 diff:3,4 diff:2,4
```

### Run faster and retry from a save state

Two settings cut the waiting:

- **Run faster than real time.** In `pcsx.json`, set `SPU` → `Speed` to 4 while PCSX-Redux is stopped, because it writes the file when it closes. The emulator then runs 4 times as fast. PCSX-Redux's source says that 0 or less runs it as fast as it can; that wasn't tested. The Lua scripts can't change it, so set it back to 1 before you play by hand. Edit the file from Bash, such as with `sed -i`: in Windows PowerShell 5.1, `Set-Content -Encoding utf8` adds a byte order mark to the file ([E067](../games/harvest-moon-back-to-nature/evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)). The scripts count frames, not seconds, so their waits still hold. See [the emulator setup](emulator-setup.md#install-and-start-it).
- **Retry from a save state.** After a card loads and the game reaches a room, save a state with `redux-control save:1`. When a test leaves the game stuck, load the state with `redux-control load:1` instead of loading the card again. A save state holds the whole console, so use it only to retry: an edited card's effect still needs a real load of the card.
- **Run each test from the state.** When one load feeds several tests, load the state before each, so that one test's changes don't reach the next. In Harvest Moon, emptying the farmer's hands for the request box would otherwise have taken away the basket that the next test needed ([E044](../games/harvest-moon-back-to-nature/evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)).
- **Test a flag against a control from the same state.** Save a state just before the action, run the action with the flag as loaded, then load the state, change only the flag in RAM, and run the action again. In Harvest Moon, the watering can added no fatigue and no skill with latch bit 3 set, and 1 fatigue and 40 skill a use after a script cleared it, from the same spot and the same water ([E045](../games/harvest-moon-back-to-nature/evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)). To show what a loaded field does when the game only reads it in some state, set the bit that starts that state in RAM from a save state, then run the same write with a known good value in the field. A write that stops the game leaves no state to go back to, so load the card again for the control. In Harvest Moon, setting the player's state flag bit 20 with markers in the event's animation block stopped the game, and with the body's block copied in, the game ran on ([E067](../games/harvest-moon-back-to-nature/evidence-log.md#e067-load-saves-with-the-players-last-hidden-fields-edited)).

### Steer a character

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

### Test bytes that loading may rebuild

To learn whether a game uses a block of its save or rebuilds it, put junk in one group of bytes in each save of a card, load each, and compare RAM with the file. One card settled Suikoden's last 452 bytes in 37 seconds at speed 8 ([E029](../games/suikoden/evidence-log.md#e029-test-the-smaller-blocks)). Compare the whole block: `run_events`'s `state` reads RAM only up to save offset 0x1DE3, and E027 missed the pointers after it. To find leftover memory, write a pattern into the save's buffer in RAM while the save menu is open, with `ReduxClient.write_ram`, and look for it in the card.

### Record and walk routes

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

### List what Suikoden's event scripts do

`suikoden-events` reads the event scripts of every area file on Suikoden's disc, North American Rev 1. For each event flag, it lists the events that set, clear, or test it, and for each character, the events that recruit them or change the party. Uses that start with "show if" are conditions that show or hide a person on the screen ([E017](../games/suikoden/evidence-log.md#e017-read-the-visibility-lists-the-army-battles-and-the-other-fields-in-the-code)). An event is written as area file, screen, and event number, such as `VA1:2:2`. [E011](../games/suikoden/evidence-log.md#e011-list-every-flag-and-recruitment-from-the-discs-event-scripts) describes the format.

```powershell
uv run suikoden-events "local/games/suikoden/disc/Suikoden (v1.1).bin"
uv run suikoden-events "local/games/suikoden/disc/Suikoden (v1.1).bin" --flag 0x414:0x80
uv run suikoden-events "local/games/suikoden/disc/Suikoden (v1.1).bin" --character 0x12
uv run suikoden-events "local/games/suikoden/disc/Suikoden (v1.1).bin" --area VA1 --scripts --text
```

The whole report is about 110 KB, so save it to a file under `local/` and search it. With `--text`, the script prints the game's own dialogue: use it to work out what a flag means, describe that in your own words, and never commit the output. The whole output with `--scripts --text` is 1.7 MB, so search it for the event you need. The script doesn't read the files of the army battles, or flags that the program itself changes. In a trigger, `13[CHARACTER LEVEL]` asks for a level, `14[ff N]` for a castle level, `16[N]` for N active characters, and `15[N]` is a random draw, 1 in N + 1 ([E020](../games/suikoden/evidence-log.md#e020-read-the-castles-programs-and-the-trigger-conditions)).

### Run Suikoden's events

`run-events` checks what [`suikoden-events`](#list-what-suikodens-event-scripts-do) reads against the game. It picks the events that set a flag that [Event flags](../games/suikoden/event-flags.md) still marks hypothesized, builds a save that starts each one, packs 7 saves on a card, runs each event in PCSX-Redux, and compares the flags and recruitments in RAM with the ones the script names. Give it the disc and a card with one save:

```powershell
uv run run-events "local/games/suikoden/disc/Suikoden (v1.1).bin" --base local/games/suikoden/cards/004-first-save.mcd --kind object --log local/scratch/suikoden/chests.log
```

- `--kind` limits the run to events that start by themselves (`auto`), that need a press next to a person or a spot (`press`), or that belong to a chest or another object (`object`). `--recruits` keeps only those that recruit someone, and `--limit N` the first N.
- `--event AREA:SCREEN:EVENT` runs one event, whatever its flags' status. Give two or more with slashes, such as `--event VA3:1:39/VA3:2:8`, to start from an event that leads to the one you want, when that one needs the people or the party that the others leave on the screen. The script walks the hero from each person to the next.
- `--answer N` picks the Nth answer of every choice, for a dialogue that repeats until you agree, or that sets other flags for another answer. The first is the default.
- `--edit "EDITS"` adds edits to every save, made last, such as a flag that a script tests to pick its branch, or a smaller party.
- `--at X,Y` says where the person stands, when the script can't tell.
- `--money N` sets the hero's money, for a script that asks for more, or for less.
- `--seed N` writes the seed of the game's random numbers before each load, for a trigger that draws one. A save state restores the seed, so without this the draw is always the same.
- `--presses N` gives an event more presses of X than the default 150.
- `--dry-run` prints each save's edits and the flags expected, and starts nothing.
- `--log FILE` appends each result to a file, and skips the events already in it, so that you can stop a run and start it again. With `--retry`, it skips only those that set all their flags.
- `--shots DIR` writes a screenshot of each event's end.
- `--side` picks where to stand for a press. Without it, the script stands below, and tries the left, the right, and above for the events that didn't start.

Each result starts with a word: `OK` when everything expected went on and nothing else, `EXTRA` when other flags went on too, `PART` when only some went on, `MISS` when the event started and none did, `NOSTART` when the event didn't start, and `STOP` when the game froze. The line ends with the events that ran, in order, so you can see when another one ran first, and with the address of the command where it was stuck, if it was. A script stuck at command 0x33 waits for someone who isn't there, or whose way is blocked, to finish walking. A `STOP` line gives the flags that were on when the game froze, and `on for a while` lists flags that a later script cleared again. An event that sets no flag is skipped, because there's nothing to check. After a freeze, the script starts the emulator again and goes on with the next event. It uses save state slot 7, or the one you give with `--slot`.

For each save, the script:

- makes the conditions of the trigger true, and those that show the person or the object, and everyone else that the script acts on: without them the game waits for ever, or freezes;
- puts the hero in the trigger's range, out of the ranges of other events, or at a place where a script sends the party to that screen;
- holds the direction that condition 4 asks for: 0 is up, 1 right, 2 down, and 3 left (3 wasn't tested);
- gives the party the characters that commands 0x3B and 0x34 list, in the event or in the one that prepares its screen, without those who join in the event;
- puts the hero next to where the events that prepare the screen leave the person, or at an entrance when that isn't known, and then walks to where RAM says that the person is;
- changes a flag of any other event that would start first, when the event it runs doesn't test that flag;
- sets the hero's money to 5,000 plus the save's number on the card, and loads the save again when RAM holds another number.

The game can freeze or not depending on who is in the party, for reasons not known. When an event stops or gets stuck, try a party of the hero alone: `--edit "0x287=01 0x28c=08ffffffffff 0x292=00ffffffffff"`.

When you add a kind of event to a script that checks results, make sure that it expects something. In E023, 58 events passed because the list of flags expected was empty, and a pass after 0 presses was the only sign.

The address at RAM 0x8017AF84 is the script's next command. It can go to 0 when the script ends, or stay on the byte after its last command, where another event's script often starts, so the script counts neither as running. It says which event is running, and is a better sign of progress than the bytes at 0x2B4, which stay the same in many dialogues. The script gives an event up 10 presses after nothing runs.

The `Speed` of the sound unit in `pcsx.json` sets how fast the game runs. Change it with the emulator stopped, and put it back to 1 when you finish. Speed 16 gave the same results as speed 4, and a card of 7 chests took 30 to 40 seconds instead of 55. At that speed, the list of saves can lose a press of DOWN, which loads another save: that is why the money is checked.

A high `Speed` doesn't help while the emulator interprets the game's code. PCSX-Redux saves the choice that `-interpreter` makes, as `"Dynarec": false` in `pcsx.json`, and keeps it for later runs without the option. Setting it back to `true`, with the emulator stopped, raised Harvest Moon from about 110 to about 632 frames a second ([E079](../games/harvest-moon-back-to-nature/evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them)).

To learn what sets a flag, log every change of the flag block on the frame that it happens, from a Lua handler that runs on each frame, and then play the act. One log shows flags that a comparison before and after misses, because the game clears them again within a second. For an act that depends on chance, such as a catch, write the weights of the game's table in RAM so that the entry you want comes up, instead of trying until it does. Before you test on a farm full of events, set the done flags of all events in RAM, or an event starts in the middle of the test ([E079](../games/harvest-moon-back-to-nature/evidence-log.md#e079-set-the-event-flags-by-the-acts-that-set-them)).

When an event of Harvest Moon doesn't start, check these before you doubt its trigger ([E082](../games/harvest-moon-back-to-nature/evidence-log.md#e082-play-the-scenes-that-set-the-other-event-flags)):

- A repeatable event still checks its done flag. Clear the flags of the event under test and, for talks, of scripts 351 to 428.
- Triggers of mode 2 are skipped when you walk from one indoor area to another. Arrive from outdoors.
- The villagers' timetables are chosen each morning from the season, the weekday, and the day's events. Set those, then sleep a night, instead of writing them on the day itself.
- An item written into the farmer's hands can be given, but not thrown. Put it in the rucksack and press R2 to take it out. A throw lands about 1,100 units ahead.
- A flag that is set and cleared within one frame never shows in a log that runs once a frame. Make the function that clears it return at once, by writing `jr ra` at its start in RAM, then save and load a state: with the dynamic recompiler, the emulator keeps running the old code until then.
- Run one script at a time on each copy of the emulator, and make the script lock its copy. Two scripts on one copy gave wrong results with no error.

To read the names of many items, open a store screen once, save a state there, and write each ID into the slot under the cursor: Harvest Moon redraws the slot at once, and Triangle explains the item. One contact sheet of cropped text boxes shows 80 items, so all 382 IDs took five images. Before you count a missing effect as a result, vary how long the button is held: a charged hammer broke a rock after 200 to 300 frames of Square, and holding it for 330 cancelled the swing ([E080](../games/harvest-moon-back-to-nature/evidence-log.md#e080-strike-pick-and-explain-the-tile-and-item-values)).

A person who walks about moves on before the script reads the position at speed 16. Use speed 1 or 2 for those.

Before you guess at the party for an event that freezes, list the people who act in it, and give the party those characters. An event can also wait for the animation of a person who is off the screen: start the hero near the people who act.

When the frame count stops, the emulator may have paused on a bad address, not frozen. Its log says where. In E025, that showed that the area had no map on the disc for its screens, and that another area held a copy of them that works. Look for such a copy before you trace a freeze.

A person with several events has one record for each: the first has the person, the rest have 0 in the word at 0x0C and share that person, and the game runs the first whose trigger holds. A position of 0xFE means that a script places the person, with command 0x07, most often in an event with bit 0x10 of its record's flags, which prepares the screen.

### List what Suikoden II's event scripts do

`suikoden-ii-events` does the same for Suikoden II, North American release. It reads the 233 area files of the disc, and lists each event flag with the events that set, clear, test, or wait for it. An event is written as area file, screen, and event number, such as `VC12:2:11`.

```powershell
uv run suikoden-ii-events "local/games/suikoden-ii/disc/Suikoden II.bin"
uv run suikoden-ii-events "local/games/suikoden-ii/disc/Suikoden II.bin" --flag 0x20A9:0x02
uv run suikoden-ii-events "local/games/suikoden-ii/disc/Suikoden II.bin" --area VC12 --scripts --text
```

The first runs take a few seconds each. Never commit the output of `--text`, which holds the game's dialogue.

An answer to a question (command `29`) or a jump (`33`) goes to a label, `FF` and a number, and the branches with those labels follow the script's first end, `FF FE`. An earlier version of the script stopped at that end. It missed 10,006 commands in 633 events, and 119 flags that those set seemed to be set by nothing. When you read another game's scripts, check that every label that a script names is among what you read.

In a script, `2A` starts an army battle, `1E` and `55` call a routine of the area file by its index, and `54` changes a character's recruitment. In the output of `--scripts`, these conditions of a trigger aren't about flags:

| Condition | Meaning |
| --- | --- |
| `01[A B]`, `02[A B]` | The hero's x or y, divided by 8, is from A to B |
| `05[N]` | The player talks to person N, who is the screen's record N - 8 |
| `06[MASK]`, `07[MASK]` | A temporary flag of the area is set, or clear. Only RAM holds these, at 0x80025664 |
| `09[N]` | The hero faces down (0), up (1), left (2), or right (3) |
| `0A[X]`, `0B[Y]`, `0C[X]`, `0D[Y]` | The hero's tile is at least X or Y, or at most X or Y |
| `0E[N A B]`, `0F[N A B]` | The x or y of person N, divided by 8, is from A to B |
| `10[1 ID]`, `10[0 ID]` | The character is in one of the party's eight slots, or isn't |
| `12[1 N]`, `12[0 N]` | The party has at least N hundred potch, or less |
| `13[MASK]`, `14[MASK]` | A bit of save byte 0x21A8 is set, or clear. The text of a message sets these bits to tell a script how far it is |
| `17[ID N]`, `18[ID N]` | Bit N of the character's `recruitment` byte is set, or clear. N is a bit number, not a mask, and `17[ID 01]` also asks that the character isn't in the party |
| `1A[N C ID M P]` | The party has at least M (N is 0), or at most M (1), of an item, by its category and ID. With P 1 only the bag counts, and otherwise what the party members carry does too |
| `21[N L]` | The castle's level is L (N is 0), at least L (1), or at most L (2) |
| `25[N T H M S]` | Timer T is at least (N is 0), or at most (1), H hours, M minutes, and S seconds |

### Run Suikoden II's events

`run-suikoden-ii-events` runs events of Suikoden II without a card for each, on the copies that [`run-saves`](#run-a-cards-saves-at-once) uses, and logs the flags that go on. Give it the disc, a card whose first save has the hero alone, a log, and events, or `@FILE` with a list of them:

```powershell
uv run run-suikoden-ii-events "local/games/suikoden-ii/disc/Suikoden II.bin" --base 001-first-save --log local/scratch/suikoden-ii/runs/events.log VF05:0:12 VD06:1:1
```

It takes one save state in the frames after the game has read a save into RAM and before it uses it. For each event, it loads that state, writes a whole edited save over the state block, and lets the game go on, so an event takes seconds instead of a boot. Each line of the log starts with a word: `OK` when every flag went on from the event's own trigger, `SHOW` when someone had to be put on the screen first, `STEER` when the script had to be made to take the branch with the flag, `SKIP` when it had to be stepped past a command that stood still, `HAND` when it had to be started by a write to RAM, `PART` or `MISS` when flags stayed off, and `FAIL` when the game stopped. The flags follow, grouped by the help that the scene had had when each went on, then the events that ran, the conditions that didn't hold, and the command at which the script stood still.

- `--states` picks how the flags that the trigger doesn't test are set, to try in turn: `story` sets those that must be on for the event to be reached, `all` sets every one, and `none` clears them.
- `--test FLAG` runs each event with a flag as its trigger wants it, and with that flag the other way. Use it for a flag that no script sets.
- `--shots FOLDER` saves a screenshot each time that a script stands still. Look at them before you read any code: one sheet of 16 showed open menus, people who weren't there, and a hero in front of a wall.
- `--copies`, `--first`, and `--limit` are as for `run-saves`. To stop a long run after its current events, make a file named `stop` next to the log.

What it does, to repeat for another game with scripts on the disc:

- It meets the trigger: it sets each flag that the event needs, clears those that it sets, and switches off the events of the same screen that could run in its place, by changing a flag that they need and the wanted event doesn't. It writes the hero's position, facing, and tile to RAM instead of walking.
- It puts the hero on the grid of 8 pixels, and near the place to which the script first makes the hero walk. A walk goes in whole steps, first along one axis and then the other, so it never ends for someone who starts between two steps, or behind a wall. The first version of the script started 4 pixels off the grid, and had to step most scenes past their walks.
- It puts everyone that the script uses in the party. The commands `21`, `3F`, and `4B` load the scene's actors, and look each one up in the party's eight slots. The game crashes when one isn't there. The last two slots are for people who come along and don't fight. The hero must come first: with someone else in front, the list of saves hangs.
- It answers questions. A script that asks something runs again with other answers, because each answer has its own branch with its own flags.
- It fights battles with X alone, which attacks with everyone. The byte at 0x80025948 tells what the screen's program does, and 0x2A and 0x2B are a battle. Party members with full stats and a weapon at level 16 win soon. After 20 seconds, it leaves the enemies with 1 HP.
- It fills the bag with the items that the trigger asks for, and sets the timers that it reads.
- It steers. Command `29` goes to a label by the answer to the last question, or by the result of a routine of the area, which may look for something that the test save doesn't have. When the answers don't bring a flag on, the script writes the label that leads to it over the others of that command in RAM.
- It shows people. A scene often uses someone whom an earlier event of the same visit put on the screen. When a command waits for a person who isn't shown, the script sets the byte at 1 of the person's record, as command `00` does.
- It reads the script's position on every poll. When the script stands still, it tries the other buttons, more slowly, in case a menu is open: the window in which someone joins ends with a question whose cursor starts on No. Then it steps the script past the command. When a script runs others together with command `31`, step those, and not the one that waits for them. The running scripts sit in 35 slots of 16 bytes from 0x800256D4: a byte that is 1 while the slot is used, the step of the current command at 1, the event's number at 4, and the address of the next command at 8. Whoever moves a script to its next command must set the step back to 0. The first version didn't, and the next command, begun in its middle, crashed the game in many of the events.
- It notes every flag bit that is on in any frame, with `ReduxClient.gather`, because some scripts clear a flag soon after they set it.

Keep these lessons from E033's four long passes in mind:

- A line `FAIL ... LinkError` says that the emulator didn't answer, not that the game failed. On 16 threads, 12 copies loaded the computer fully, and three more for another test brought timeouts. Run at most 11 or 12 in all, and run the events with a `LinkError` again.
- When the reader finds a setter for a flag, the flag's old status speaks of its test only. Choose the events to run from the new setters, not from the statuses on the page: 34 flags were missed that way until the last pass.
- A run can hang on its last event. When the log stands still for minutes, read the runner's position with `uvx py-spy dump --pid PID` before you stop it. The process that plays the game is `pcsx-redux.main`, a child of `pcsx-redux.exe`, so stop both.

### List what the disc does with each event flag

`event-flags` reads Harvest Moon: Back to Nature's event data from the disc and lists, for each event flag, what names it: the event scripts that set, clear, or test it, the events' triggers that need it set or clear, the event whose done flag it is, and the treasure zones that set it. It ends with the flags that nothing on the disc names. With `--events`, it lists each event's trigger entries instead, decoded: the place, the hours and days, the seasons, weekdays, and weather, the affection a villager needs, and the done and story flags. With `--flag`, it lists only the flags you give. With `--why EVENT`, it reads RAM from PCSX-Redux, takes the current area's section from the area head, and checks each of the event's triggers there against RAM, test by test, in the game's order: the request-busy flag, the area flags, the year, day, and hour, the place, the done and story flags, the season, weekday, and weather, and the done flag. Each test shows `pass`, `FAIL`, or `?` for one it doesn't read, such as a variable, a bond, or the trigger mode, which the game posts only at that moment, such as mode 2 on entering an area. Run it in the area where the event should start, right after you enter.

The script needs a checkout of the [decompilation](../games/harvest-moon-back-to-nature/README.md#decompilation) at the commit the README cites, because it reads two tables from its C source: where each script starts in the archive, and the farm's section table. Clone it beside the repository, in `..\hmbtn-decomp`, where both `event-flags` and `disc-data` look for it, and don't commit any of it. To use a checkout in another folder, give it with `--decomp`. When the folder holds no checkout, the scripts stop and print the commands that clone it at the cited commit, and when the checkout is at another commit, they warn that its tables may not match the disc:

```powershell
git clone https://github.com/coalslav/hmbtn-decomp.git ..\hmbtn-decomp
git -C ..\hmbtn-decomp checkout a2dd23e4554154bb34a4c8a09d1a74b4039028dc
uv run event-flags local/games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso
uv run event-flags local/games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso --events
uv run event-flags local/games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso --flag 0x10F
uv run event-flags local/games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso --why 414
```

When another clone of the decompilation is already on the machine, such as one in a scratch folder, clone that folder instead of GitHub, then point `origin` at GitHub with `git -C ..\hmbtn-decomp remote set-url origin https://github.com/coalslav/hmbtn-decomp.git`. The local clone copies no data over the network, and it took seconds.

It reads the archive, `A_FILE.BIN`, and its directory, `A_FILE.HDT`, from the disc image's file system, so it works on raw and on 2,048-byte images. It reads the data only, as the decompilation's code reads it; the decompilation's code names more flags, such as the date's, which you find by searching it for `event_flag_get` and `event_flag_set`. The decompilation matches SLUS-01115 only: another release needs its own tables.

A trigger's day counts from 1, the way the game's calendar shows it, while the date in RAM counts from 0: a trigger on day 1 needs day index 0 ([E066](../games/harvest-moon-back-to-nature/evidence-log.md#e066-win-the-summer-swimming-race)). A trigger's place is the area the farmer comes from, for an event that starts when he enters an area: Mary's visit, at place 2, the house, starts as he walks out onto the farm. Sections come in groups of four, one for each season, and a section's number in the list is its index in the section table ([E050](../games/harvest-moon-back-to-nature/evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures)).

On the Harvest Moon disc image, in December 2026, it read 439 scripts and 255 sections, found trigger entries for 313 events, and listed 392 flags; 792 flags were named by nothing on the disc. Without a checkout in `..\hmbtn-decomp`, `event-flags` and `disc-data` stopped with the clone commands, and with the checkout there at the cited commit, both ran without `--decomp` and without a warning.

To find which scripts use another command, such as the birthday check, use [`disc-data uses`](#read-event-scripts-and-areas-from-the-disc). A step's type is its handler's index in the decompilation's `event_script_handlers` table in `event_script.c`, counted from 0: the birthday check, `event_cmd_is_birthday`, is type 94 ([E055](../games/harvest-moon-back-to-nature/evidence-log.md#e055-give-barley-a-gift-on-and-off-his-birthday-and-load-villager-flag-bits-not-yet-tested)). The decompilation's `event_cmd_dispatch` is type 81: its step's command picks one of the commands in `event_commands.h`, and its operand is the command's argument. Command 6 sets or tests the estate's event bits ([E059](../games/harvest-moon-back-to-nature/evidence-log.md#e059-buy-the-power-fruit-at-the-horse-races-medal-exchange)). A script branches: each 16-byte step holds, after its type, the step to go to when its handler returns 1 and the step to go to otherwise, 0xFF for the next step. `disc-data script` prints both, so read them before you guess which branch writes a bit. A trigger's mode value names a villager for both the talk mode and the gift mode: event 182's value 33 is the villager whose liking the gift must win, not item 0x21 ([E063](../games/harvest-moon-back-to-nature/evidence-log.md#e063-make-offerings-at-the-goddesss-spring)).

### Read event scripts and areas from the disc

`disc-data` reads Harvest Moon: Back to Nature's event scripts and areas from the disc, with the same disc image and decompilation checkout as [`event-flags`](#list-what-the-disc-does-with-each-event-flag). It has four commands:

- **`script N`** prints each step of event script N: its index, its type and its handler's name from the decompilation's `event_script_handlers` table, its command, operand, x, and y, where it goes when its handler returns 1 and otherwise, when either isn't the next step, and `stop` when the step's flag bit 0 tells the game to stop running steps after it, until its next turn. A step of `event_cmd_dispatch`, type 81, also names its command from `event_commands.h`, and a step that names an event flag says what it does with it. Give more than one number for more scripts, and `--steps FROM:TO` for only steps FROM to TO − 1. `--text` prints the text of each message under the step that shows it, so that you can tell what a scene is about. The text is the game's own: describe the scene in your own words, and never commit the output. A step whose number is in a script variable, such as a gift's reaction, prints no text.
- **`uses HANDLER`** lists every step whose handler is HANDLER, given by its index or its name, such as `event_cmd_is_birthday`, and ends with the count of steps and scripts. `--command` and `--operand` keep only the steps with that command or operand.
- **`zones KIND`** lists the zones of a kind in every section's area data, the way [`route zones`](#record-and-walk-routes) prints them from RAM, with the section's place, its map and area. Give the kind by its name, such as `treasure`, by its number, or as `exit` for every exit. Sections whose zone reads the same share a line, such as the four seasons of an area. `--section` keeps only the sections you give.
- **`path FROM TO`** finds the shortest chain of exits from section FROM to the area of section TO, any section with TO's place, and prints each exit to walk into, where it is, and the section it leads to. It picks the section that an exit leads to the way the game does: an exit to the farm, the house, the barn, or the coop leaves the choice to the season and the buildings' levels. Give them with `--season`, 0 for spring to 3 for winter, by default FROM's number modulo 4, and `--house`, `--coop`, `--barn`, and `--greenhouse`, 0 by default. It doesn't follow the game's other changes of where an exit leads: on a festival day, the exits to sections 0x34 to 0x37 can lead elsewhere, and in the mines, event flags change the way back. When the path uses such an exit, it says so.

```powershell
uv run disc-data local/games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso script 400 --steps 30:60
uv run disc-data local/games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso uses event_cmd_dispatch --command 6
uv run disc-data local/games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso zones treasure
uv run disc-data local/games/harvest-moon-back-to-nature/disc/HARVESTMOON.iso path 80 168 --house 0
```

A section's number is its scene, and an exit zone's kind is the section it leads to, so a numbered kind never matches an exit: `zones 0x30` lists the zones of kind 48, the treasures, and not the exits to section 0x30. The sections' area data on the disc starts with the same block that the game copies into RAM when the farmer enters the area, so `zones` gives the zones of areas you haven't entered.

To survey the sections in a script of your own, print one section of each group of four, such as every section whose number is a multiple of 4. Most areas exist four times in a row, one for each season, and a list of all 255 sections repeats each area four times.

On the Harvest Moon disc image, in December 2026, `uses event_cmd_is_birthday` found 71 steps in 43 scripts, `uses event_cmd_dispatch --command 6` found 6 steps in 5 scripts, and `zones treasure` found the two treasures of sections 56 and 71. `path 80 168` led from the house at level 0 in spring out to the farm, section 0, through the town's sections 32 and 36, and through section 164 to section 168. `path 168 92 --house 1` led back out to the farm of section 8, which the house at level 1 chooses, and in through its exit to section 92. These were read from the disc only, and weren't walked in the emulator.

### Run a PocketStation program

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

### What was tested with the emulators

On Harvest Moon, in December 2026, with PCSX-Redux 33635.20261208.1.x64 and DuckStation 0.1-13119:

- `redux-control` loaded a save state, read the farmer's position and facing, and saved a screenshot.
- `steer` walked the farmer from X −1320, Z −238 to the diary spot, X −1115, Z −607, in 7 presses.
- After the walk moved into the control script, `steer` walked the farmer through the house at level 1, from the wake spot to the diary, in 7 legs and 259 frames, with `--tolerance 21` and `--run` on the 3 longest legs. Pressing a few frames at a time, the same route had taken several minutes.
- With the speed set to 4, a card loaded in 31 seconds, about 243 frames a second, and the scripts' frame counts and waits worked unchanged.
- `snapshot-ram` read RAM from both emulators.
- `route` listed the zones of the house at level 1 and the farm, walked the farmer to the stove and the diary, where X opened each, and through the house's door both ways. It recorded scripted walks as routes, among them one through both doors, and walked them again ([E043](../games/harvest-moon-back-to-nature/evidence-log.md#e043-read-the-areas-trigger-zones-from-ram-and-walk-recorded-routes)).
- After four snapshots of the farmer turning, `narrow-ram` kept 30 addresses, among them the facing value at 0x80071A38 from [E010](../games/harvest-moon-back-to-nature/evidence-log.md#e010-find-the-farmers-position-and-facing-in-ram).

### Compile the specs

Specs are Kaitai Struct `.ksy` files. Put a format that many games share, such as the memory card, in `specs/`, and a game's save layout in its folder, such as `games/GAME_NAME/GAME_save.ksy`. Each spec cites its sources and the evidence log entries behind its fields.

Follow these rules when you write a spec:

- Give each spec a `meta/id` that no other spec uses, and name the file after it. Every parser goes into the same Python package, named after its `meta/id`, so start a game's id with a short name for the game, such as `hmbtn_save`, rather than a plain `save`.
- Don't give a type and an enum the same name. The Python parser makes a class for each, and one hides the other: with a type and an enum both named `villager`, the enum couldn't be reached.
- Write a `doc` that contains a colon and a space as a block, with `doc: |`. On one line, YAML reads the colon as the start of a mapping, and the compiler stops with "mapping values are not allowed here".
- Give each field that holds bytes a `-status` key: `verified`, `hypothesized`, or `unknown`, as [How fields are verified](../README.md#how-fields-are-verified) defines them. When a field's bytes differ, list one status for each byte, such as `[verified, verified, hypothesized, hypothesized]` for a 4-byte value whose tests fit in 2 bytes. The compiler ignores keys that start with a hyphen, so the parsers don't change. [`spec-coverage`](#report-a-specs-coverage) reads them.

`compile-specs` compiles every spec in those folders to a Python parser in `src/retrosave/parsers/`, one module per spec, named after the spec's `meta/id`. It writes the parsers with LF line endings. Run it after you change a spec, even when you change only its documentation, because the parsers carry the spec's `doc` text. Commit the parsers in the same change as the spec. The test that compares them runs only where the compiler is installed, so a parser left out of date can pass the tests elsewhere:

```powershell
uv run compile-specs
```

The parsers are committed so that the tests run without Java or the compiler. Don't edit them by hand. To check that they match the specs without changing anything, pass `--check`, which lists each parser that is missing, out of date, or left without a spec. When the compiler is on your `PATH`, `uv run pytest` runs the same check, and skips it otherwise. Pass `--compiler` with the compiler's path when it isn't on your `PATH`.

Test each spec in `tests/` by parsing synthetic bytes through its parser. A field that the generated Python parser skips, because its `if` is false, is left unset rather than set to `None`, so test it with `hasattr`. A value instance whose `if` is false returns `None` instead.

`specs/psx_memcard.ksy` describes the raw PlayStation card image, from the [psx-spx memory card data format](https://psx-spx.consoledev.net/controllersandmemorycards/). It reads the layout only; `psx_memcard.py` still checks the checksums, follows the block chains, and replaces broken sectors. On the Harvest Moon card copies of E001 to E005, its parser followed the same block chain as `extract-save`, blocks 1 to 4. The title frame showed three icon frames, and its byte 0x03 was 4, the save's block count, where psx-spx gives 1 or 2 as the usual values.

`games/harvest-moon-back-to-nature/` holds two specs of one game's save, because Kaitai Struct can't join the data bytes that the save's checksum bytes interleave. `hmbtn_save.ksy` reads the save's chunks and checksums but doesn't compute them, and `hmbtn_save_image.ksy` reads the fields from the joined data bytes. On every Harvest Moon card copy and edited card of E001 to E020, the two parsers read the values that the evidence log records.

### Derive the Japanese spec

`japanese-spec` writes [`hmbtn_save_jp_image.ksy`](../games/harvest-moon-back-to-nature/hmbtn_save_jp_image.ksy) from `hmbtn_save_image.ksy`: it shortens each name from 9 values to 7, and takes the difference off every size that holds a name. The Japanese save differs in nothing else ([E075](../games/harvest-moon-back-to-nature/evidence-log.md#e075-compare-the-japanese-releases-save-with-the-north-american-one)). It keeps the statuses, which [E077](../games/harvest-moon-back-to-nature/evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release) confirmed for the Japanese release, and leaves out the docs, whose offsets and values describe the North American one. Run it after you change the North American spec, and then `compile-specs`:

```powershell
uv run japanese-spec
```

With `--check`, it changes nothing, and exits with 1 when the Japanese spec is out of date. A test makes the same check. It stops with an error on a field at a fixed position inside a type, which it can't move.

### Report a spec's coverage

`spec-coverage` reports how much of a spec is verified. It gives each byte the `-status` of the innermost field that covers it, and counts the bytes of each top-level field by status:

```powershell
uv run spec-coverage games/harvest-moon-back-to-nature/hmbtn_save_image.ksy
```

Besides the three statuses, the report has two columns:

- **Undescribed:** no field covers the byte, such as a byte between two instances of a region.
- **No status:** a field covers the byte but has no `-status` key. The script lists these fields at the end, and exits with 1 when there's one.

`--fields` lists each field that has a status, with its offset, size, how many times it repeats, and its statuses, instead of the regions.

`--gaps` lists each field whose own status isn't verified, the most bytes first. It shows the field's `-why` key, or `NEEDS WORK` when it has none. Add `-why` only when no experiment can settle the field, and say what was tried. `tests/test_roadmap_gaps.py` fails when a field that needs work isn't named in an open roadmap item of its game, so a roadmap can't run out before the save is understood.

Follow these rules when you set a status:

- A status belongs to the field in its type, so it applies to every record of that type. When a field is verified for some records only, use the status that most records have: the villager record's affection is hypothesized, because only 5 of the 37 villagers were tested.
- A status on a field of a user type caps the fields inside it: a byte is never more certain than any field that holds it. Use it when a shared type's verified fields weren't tested in this use: the harvest sprites share the animals' record head, whose kind and name were verified on animals only, so the `harvest_sprites` field is hypothesized. A field of a user type takes one status, not a list. Before you count on lifting a cap, list the fields under it with `--fields`: lifting it moves only the fields that are verified in the shared type. The harvest sprites' cap hides 1,736 bytes, but only about 200 of them would turn verified ([E037](../games/harvest-moon-back-to-nature/evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)).
- When you verify a field of a shared type through one use, search the spec for every other field of that type, and cap each use you didn't test with `-status: hypothesized`. In E047, the date type was verified on the rival weddings, and the player's wedding and the family's selection date needed caps; without them, the report counted 6 untested bytes as verified ([E047](../games/harvest-moon-back-to-nature/evidence-log.md#e047-sleep-one-night-with-a-rival-wedding-a-stale-request-and-a-storm)). Check that each cap is in the spec, not only in the plan: the selection date had none, so verifying the date's weekday in E068 also counted the selection's weekday. When a use has fields verified of its own, a cap would hide them too, so give that use its own type with its own statuses, as the selection date's `selection_date` does ([E068](../games/harvest-moon-back-to-nature/evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)).
- The report counts bytes, not bits, so a block of event flags has one status, whatever its flags' own statuses. The flags' statuses stay in their `doc` and in the write-up.

The script reads fixed layouts only. It stops with an error on a size, position, or repeat count given as an expression, on fields with `if`, on switch types, and on specs that import other specs, such as `hmbtn_save.ksy`.

On `hmbtn_save_image.ksy`, version 2, in December 2026, it counted 31,877 bytes, the size of the save image: 765 verified, 272 hypothesized, 26,552 unknown, and 4,288 undescribed. On the version 3 draft, with the decompilation's layout and the cap rule, it counted 727 verified, 31,126 hypothesized, and 24 unknown. On version 3, published in December 2026, it counted 9,654 verified, 22,199 hypothesized, and 24 unknown, on version 4, 18,717 verified, 13,136 hypothesized, and 24 unknown, on version 5, 18,913 verified, 12,940 hypothesized, and 24 unknown, on version 6, 28,868 verified, 2,985 hypothesized, and 24 unknown, and on version 7, 31,679 verified, 198 hypothesized, and none unknown.

### Check whether a game is finished

`finish-check` gathers what [When a game is finished](working-on-a-game.md#when-a-game-is-finished) asks about a game, named by its folder in `games/`:

```powershell
uv run finish-check suikoden-ii
```

The report has two parts:

- **Open work:** fields that need work in the game's specs, open items in its roadmap sections, and lines of its pages that say `TODO`. The script exits with 1 when there is any.
- **To read:** table rows whose Status cell says hypothesized or unknown, lines that say something wasn't tested or was only read from code, the commits to the game's pages and specs since its last version, and the pages and specs that name the game, with their line numbers. These don't change the exit status, because only a reader can tell whether a row can still be tested, or whether a page is out of date. Evidence logs and checked roadmap items are left out.

An exit status of 0 doesn't mean that the game is finished, only that the second part is what's left to read. Long lists are cut to ten lines; `--all` shows them whole.

When you have read the second part and found nothing wrong, commit, then record the check, and commit the file it writes, `games/finish-checks.yaml`:

```powershell
uv run finish-check suikoden --record
```

Later runs list only the lines of other pages that changed since the recorded commit, and say "Finished" when there are none. They list everything again when the game's own pages or specs changed, other than its evidence log, or when the rules in [When a game is finished](working-on-a-game.md#when-a-game-is-finished) did. `--full` lists everything anyway. The script refuses to record a game with open work, or while a tracked file has uncommitted changes.

The rows matter because [`spec-coverage`](#report-a-specs-coverage) counts whole bytes. On 2026-12-30, every byte of Suikoden II's save was verified, and 57 of the 1,506 rows of its event flags were still hypothesized or unknown. The README's status table gives this count as open entries, and `tests/test_doc_status.py` checks it.

### Start a game

`new-game start` creates a game's `README.md` and `evidence-log.md`, its section in the [roadmap](roadmap.md) with the items that every game needs, and its folders in `local/games/`:

```powershell
uv run new-game start GAME_NAME --title "GAME_TITLE"
```

It prints the game's lines in [Candidate games](candidate-games.md), for you to move into the README and delete: `tests/test_doc_status.py` fails until you do. Fill in each `TODO` of the README; [`finish-check`](#check-whether-a-game-is-finished) lists those that are left.

The items that start with `Routine:` are those that [a cheaper model can lead](working-on-a-game.md#let-a-cheaper-model-lead-a-session).

Once the first save has shown its size, `new-game spec` creates the spec:

```powershell
uv run new-game spec GAME_NAME --size 0x4000 --release SLUS-00958
```

The spec holds one field, `unmapped`, that covers the whole save as unknown, so that `spec-coverage` counts from the start. An item of the new roadmap section names the field, which `tests/test_roadmap_gaps.py` asks for. Then run [`compile-specs`](#compile-the-specs), and split `unmapped` as you map its parts. `--endian be` sets the byte order of a big-endian console.

The script never overwrites a file, and changes nothing when it refuses.

### Add up what an item cost

`item-cost` adds up the tokens and the active time of a piece of work from the records that Claude Code keeps of its sessions. Give it the last commit before the work started:

```powershell
uv run item-cost --since HEAD~3 --record "Suikoden: growth values"
```

It prints the tokens of each model by kind, and a cost at the API's list prices, which lets you compare two models. A subscription doesn't pay that cost. `--record` also adds a row to `local/item-costs.md`, which stays out of the repository because it shows the user's own usage.

By default it reads the newest session with its subagents. When another session ran at the same time, name yours with `--session` and the start of its ID. `--all-sessions` adds up every session, for work that took several, and `--until` ends the time at a commit or a local time. The active time leaves out pauses of more than five minutes, so it also leaves out a command that ran longer than that without output.

The prices are in the script, with their date and source. A model that it doesn't know is counted in tokens, and named as left out of the cost. The format of the records isn't documented, so an update of Claude Code can break the script. It read those of version 2.1.358.

### List evidence log entries

`evidence-log` lists a game's evidence log entries, newest first, for drafting a version's Changes entry. For each entry it prints the ID and title, the start of its conclusion with the statuses the conclusion gives, and a Markdown link to the entry, whose anchor follows the same rule as the [link check](#scripts):

```powershell
uv run evidence-log games/harvest-moon-back-to-nature/evidence-log.md --from E070
```

Use these options:

- `--from` and `--to` keep the entries between two IDs, both included, such as `--from E073` for the entries since the last version. `E073` and `73` both work.
- `--width` sets how many characters of each conclusion to show. The default is 160, and 0 shows the whole conclusion.
- `--links-from` makes the links relative to another Markdown file, such as `docs/roadmap.md`. By default they're relative to the log's folder, which suits the write-up beside it.
- `--links` prints only the links, joined by commas, ready to paste into a Changes entry.

The script reads entries from `## E` headings outside code blocks, so the log's template isn't listed. A conclusion that continues on indented lines is joined into one. Its output is ASCII: symbols such as `×` and `→` are spelled `x` and `->`.

On the Harvest Moon log, in December 2026, it listed all 72 entries, and the links it gave for E070 to E072 matched the anchors the link check accepts.

## Test data

Tests run on synthetic bytes that the tests build themselves, never on real saves or card images. See [the legal and data policy](legal-and-data.md).

Synthetic bytes only show that a script matches your reading of the format. Before you rely on a new script, also run it on a real card copy or dump, and keep its output in the `local/` folder. Check the output against something known, such as the card offsets of the save.

For a script that reacts to the emulator, such as `watch-cards`, a check on a scratch folder doesn't show how the emulator writes its files, such as when it locks or rewrites them. Run the script once with the emulator before you rely on it.
