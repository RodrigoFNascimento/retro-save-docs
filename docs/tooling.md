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

To try a spec without installing anything, use the [Kaitai Struct Web IDE](https://ide.kaitai.io/), which runs in the browser.

## Scripts

The scripts live in `src/retrosave/`, and their tests in `tests/`. Run the tests from the root of the repository:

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

## Test data

Tests run on synthetic bytes that the tests build themselves, never on real saves or card images. See [the legal and data policy](legal-and-data.md).

Synthetic bytes only show that a script matches your reading of the format. Before you rely on a new script, also run it on a real card copy or dump, and keep its output in the `local/` folder. Check the output against something known, such as the card offsets of the save.
