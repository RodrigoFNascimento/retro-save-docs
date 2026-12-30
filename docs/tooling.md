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
- Don't add a dependency or a script while a script of the project runs. Windows locks the running script's `.exe`, and uv then fails with "Access is denied" and undoes the change.

## Tools

The scripts use these tools:

| Purpose | Tool |
| --- | --- |
| Tests | [pytest](https://docs.pytest.org/), with [pytest-xdist](https://pytest-xdist.readthedocs.io/) to run them in parallel |
| Disassembling the game's code | [Capstone](https://www.capstone-engine.org/) |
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

The other pages describe the scripts, in groups. Open only the one you need:

- **[Cards and saves](tooling-saves.md):** read, compare, edit, and build memory cards and saves.
  - [Extract a save from a memory card](tooling-saves.md#extract-a-save-from-a-memory-card)
  - [Compare two saves](tooling-saves.md#compare-two-saves)
  - [Watch the memory cards](tooling-saves.md#watch-the-memory-cards)
  - [Save to a diary](tooling-saves.md#save-to-a-diary)
  - [Edit and show save fields by name](tooling-saves.md#edit-and-show-save-fields-by-name)
  - [Build a card of edited saves](tooling-saves.md#build-a-card-of-edited-saves)
- **[Emulator and RAM](tooling-emulator.md):** drive the emulator, read its memory, and walk around in a game.
  - [Drive PCSX-Redux](tooling-emulator.md#drive-pcsx-redux)
  - [Load a card into PCSX-Redux](tooling-emulator.md#load-a-card-into-pcsx-redux)
  - [Run a card's saves at once](tooling-emulator.md#run-a-cards-saves-at-once)
  - [Open a program of a game's castle](tooling-emulator.md#open-a-program-of-a-games-castle)
  - [Watch the save in RAM](tooling-emulator.md#watch-the-save-in-ram)
  - [Log the code that uses save bytes](tooling-emulator.md#log-the-code-that-uses-save-bytes)
  - [Snapshot RAM](tooling-emulator.md#snapshot-ram)
  - [Narrow RAM snapshots](tooling-emulator.md#narrow-ram-snapshots)
  - [Run faster and retry from a save state](tooling-emulator.md#run-faster-and-retry-from-a-save-state)
  - [Steer a character](tooling-emulator.md#steer-a-character)
  - [Test bytes that loading may rebuild](tooling-emulator.md#test-bytes-that-loading-may-rebuild)
  - [Record and walk routes](tooling-emulator.md#record-and-walk-routes)
  - [Run a PocketStation program](tooling-emulator.md#run-a-pocketstation-program)
  - [What was tested with the emulators](tooling-emulator.md#what-was-tested-with-the-emulators)
- **[Discs and code](tooling-disc.md):** identify a disc, and search its code and data.
  - [Identify a disc image](tooling-disc.md#identify-a-disc-image)
  - [Find the code that uses save bytes](tooling-disc.md#find-the-code-that-uses-save-bytes)
  - [Show a window of code](tooling-disc.md#show-a-window-of-code)
  - [Compare two releases' save code](tooling-disc.md#compare-two-releases-save-code)
  - [List what the disc does with each event flag](tooling-disc.md#list-what-the-disc-does-with-each-event-flag)
  - [Read event scripts and areas from the disc](tooling-disc.md#read-event-scripts-and-areas-from-the-disc)
- **[Suikoden's event scripts](tooling-events.md):** read and run the event scripts of Suikoden and Suikoden II.
  - [List what Suikoden's event scripts do](tooling-events.md#list-what-suikodens-event-scripts-do)
  - [Run Suikoden's events](tooling-events.md#run-suikodens-events)
  - [List what Suikoden II's event scripts do](tooling-events.md#list-what-suikoden-iis-event-scripts-do)
  - [Run Suikoden II's events](tooling-events.md#run-suikoden-iis-events)
- **[Specs and documentation](tooling-docs.md):** compile and measure specs, start and finish a game, and keep the logs.
  - [Compile the specs](tooling-docs.md#compile-the-specs)
  - [Derive the Japanese spec](tooling-docs.md#derive-the-japanese-spec)
  - [Report a spec's coverage](tooling-docs.md#report-a-specs-coverage)
  - [Check whether a game is finished](tooling-docs.md#check-whether-a-game-is-finished)
  - [Start a game](tooling-docs.md#start-a-game)
  - [Add up what an item cost](tooling-docs.md#add-up-what-an-item-cost)
  - [List evidence log entries](tooling-docs.md#list-evidence-log-entries)

## Test data

Tests run on synthetic bytes that the tests build themselves, never on real saves or card images. See [the legal and data policy](legal-and-data.md).

Synthetic bytes only show that a script matches your reading of the format. Before you rely on a new script, also run it on a real card copy or dump, and keep its output in the `local/` folder. Check the output against something known, such as the card offsets of the save.

For a script that reacts to the emulator, such as `watch-cards`, a check on a scratch folder doesn't show how the emulator writes its files, such as when it locks or rewrites them. Run the script once with the emulator before you rely on it.
