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

- Declare dependencies and the supported Python version in a `pyproject.toml` at the root of the repository.
- Commit the `uv.lock` file, so everyone runs the same dependency versions.
- Run scripts and tests with `uv run`, which creates the virtual environment when it's missing.
- Keep the virtual environment (`.venv/`) out of the repository.

## Tools

The scripts use these tools:

| Purpose | Tool |
| --- | --- |
| Tests | [pytest](https://docs.pytest.org/) |
| Watching the `memcards` folder | [watchdog](https://github.com/gorakhargosh/watchdog) |
| Compiling specs to Python parsers | The [Kaitai Struct compiler](https://kaitai.io/#download) |
| Reading data through generated parsers | The `kaitaistruct` Python runtime |

### Install the Kaitai Struct compiler

The compiler runs on Java. Install Java 8 or later before the compiler; [Kaitai Struct](https://kaitai.io/#download) recommends Java 21, and either a JDK or a JRE works. On Windows, install the compiler with the `.msi` installer, which adds `kaitai-struct-compiler` to your `PATH`, or unpack the `.zip` build and add it to your `PATH` yourself. In December 2026, the stable release is 0.11.

The `kaitaistruct` runtime doesn't need Java, and uv installs it with the other dependencies. Keep the runtime's version in step with the compiler's, because generated parsers only work with a matching runtime.

On Windows 11, in December 2026, winget installed both: `winget install --id Microsoft.OpenJDK.21 -e` for Java, which asks for administrator rights, and `winget install --id Kaitai.StructCompiler -e` for compiler 0.11. Open a new terminal afterward, so it picks up the new `PATH`.

To try a spec without installing anything, use the [Kaitai Struct Web IDE](https://ide.kaitai.io/), which runs in the browser.

## Scripts

The scripts live in `src/retrosave/`, and their tests in `tests/`. Keep the scripts' output in ASCII: on Windows, output piped to a file uses the system code page, which can't print characters such as arrows. Run the tests from the root of the repository:

```powershell
uv run pytest
```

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

`watch-cards` watches an emulator's memory card folder, and copies a card to your `cards/` folder each time the card changes. It copies every change, because one save can reach the card file in more than one write (see [E002](../games/harvest-moon-back-to-nature/evidence-log.md#e002-first-save-reaches-the-card-in-two-writes)). A write that leaves the card's bytes unchanged makes no copy.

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

`identify-disc` reports what you need to match a disc image against [Redump](http://redump.org/): the file's size, its CRC-32, MD5, and SHA-1, its sector format and sector count, the volume identifier, and the file that `SYSTEM.CNF` boots, with the serial that the file's name gives. It reads the sectors and the ISO 9660 file system as the [psx-spx CDROM disk format](https://psx-spx.consoledev.net/cdromformat/) describes them.

Give it the disc's data track, such as a `.bin` or `.iso` file:

```powershell
uv run identify-disc local/games/GAME_NAME/disc/IMAGE.bin
```

The checksums cover the whole file as it is, because Redump lists checksums of raw tracks. The script tells raw 2,352-byte sectors, whose first sector starts with the CD sync pattern, from 2,048-byte user data sectors, whatever the file's extension. A converted image with 2,048-byte sectors still gives its serial, but its checksums won't match Redump's.

The serial comes from the boot file's name, such as `SLUS_011.15` for SLUS-01115. The disc doesn't store it as such, so confirm it with the Redump entry that the CRC-32 finds. When the boot file's name doesn't follow that pattern, the script warns and gives no serial.

On the Harvest Moon disc image, `identify-disc` gave the same size, sector count, checksums, volume identifier, and boot line as [E006](../games/harvest-moon-back-to-nature/evidence-log.md#e006-identify-the-disc), and the serial SLUS-01115.

### Compile the specs

Specs are Kaitai Struct `.ksy` files. Put a format that many games share, such as the memory card, in `specs/`, and a game's save layout in its folder, such as `games/GAME_NAME/save.ksy`. Each spec cites its sources and the evidence log entries behind its fields.

`compile-specs` compiles every spec in those folders to a Python parser in `src/retrosave/parsers/`, one module per spec, named after the spec's `meta/id`. It writes the parsers with LF line endings. Run it after you change a spec, even when you change only its documentation, because the parsers carry the spec's `doc` text. Commit the parsers in the same change as the spec. The test that compares them runs only where the compiler is installed, so a parser left out of date can pass the tests elsewhere:

```powershell
uv run compile-specs
```

The parsers are committed so that the tests run without Java or the compiler. Don't edit them by hand. To check that they match the specs without changing anything, pass `--check`, which lists each parser that is missing, out of date, or left without a spec. When the compiler is on your `PATH`, `uv run pytest` runs the same check, and skips it otherwise. Pass `--compiler` with the compiler's path when it isn't on your `PATH`.

Test each spec in `tests/` by parsing synthetic bytes through its parser. A field that the generated Python parser skips, because its `if` is false, is left unset rather than set to `None`, so test it with `hasattr`.

`specs/psx_memcard.ksy` describes the raw PlayStation card image, from the [psx-spx memory card data format](https://psx-spx.consoledev.net/controllersandmemorycards/). It reads the layout only; `psx_memcard.py` still checks the checksums, follows the block chains, and replaces broken sectors. On the Harvest Moon card copies of E001 to E005, its parser followed the same block chain as `extract-save`, blocks 1 to 4. The title frame showed three icon frames, and its byte 0x03 was 4, the save's block count, where psx-spx gives 1 or 2 as the usual values.

## Test data

Tests run on synthetic bytes that the tests build themselves, never on real saves or card images. See [the legal and data policy](legal-and-data.md).

Synthetic bytes only show that a script matches your reading of the format. Before you rely on a new script, also run it on a real card copy or dump, and keep its output in the `local/` folder. Check the output against something known, such as the card offsets of the save.

For a script that reacts to the emulator, such as `watch-cards`, a check on a scratch folder doesn't show how the emulator writes its files, such as when it locks or rewrites them. Run the script once with the emulator before you rely on it.
