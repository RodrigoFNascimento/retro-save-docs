# Tooling: specs and documentation

This page describes the scripts that compile and measure specs, start and finish a game, and keep the logs. [Tooling](tooling.md) lists the other pages, and says how to run and test the scripts.

## Compile the specs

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

## Derive the Japanese spec

`japanese-spec` writes [`hmbtn_save_jp_image.ksy`](../games/harvest-moon-back-to-nature/hmbtn_save_jp_image.ksy) from `hmbtn_save_image.ksy`: it shortens each name from 9 values to 7, and takes the difference off every size that holds a name. The Japanese save differs in nothing else ([E075](../games/harvest-moon-back-to-nature/evidence-log.md#e075-compare-the-japanese-releases-save-with-the-north-american-one)). It keeps the statuses, which [E077](../games/harvest-moon-back-to-nature/evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release) confirmed for the Japanese release, and leaves out the docs, whose offsets and values describe the North American one. Run it after you change the North American spec, and then `compile-specs`:

```powershell
uv run japanese-spec
```

With `--check`, it changes nothing, and exits with 1 when the Japanese spec is out of date. A test makes the same check. It stops with an error on a field at a fixed position inside a type, which it can't move.

## Report a spec's coverage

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

## Check whether a game is finished

`finish-check` gathers what [When a game is finished](working-on-a-game.md#when-a-game-is-finished) asks about a game, named by its folder in `games/`:

```powershell
uv run finish-check suikoden-ii
```

The report has two parts:

- **Open work:** fields that need work in the game's specs, open items in its roadmap sections, and lines of its pages that say `TODO`. The script exits with 1 when there is any.
- **To read:** table rows whose Status cell says hypothesized or unknown, lines that say something wasn't tested or was only read from code, the commits to the game's pages and specs since the date of its last update changed, and the pages and specs that name the game, with their line numbers. These don't change the exit status, because only a reader can tell whether a row can still be tested, or whether a page is out of date. Evidence logs and finished roadmap items are left out.

An exit status of 0 doesn't mean that the game is finished, only that the second part is what's left to read. Long lists are cut to ten lines; `--all` shows them whole.

When you have read the second part and found nothing wrong, commit, then record the check, and commit the file it writes, `games/finish-checks.yaml`:

```powershell
uv run finish-check suikoden --record
```

Later runs list only the lines of other pages that changed since the recorded commit, and say "Finished" when there are none. They list everything again when the game's own pages or specs changed, other than its evidence log, or when the rules in [When a game is finished](working-on-a-game.md#when-a-game-is-finished) did. `--full` lists everything anyway. The script refuses to record a game with open work, or while a tracked file has uncommitted changes.

The rows matter because [`spec-coverage`](#report-a-specs-coverage) counts whole bytes. On 2026-12-30, every byte of Suikoden II's save was verified, and 24 of the 1,542 rows of its event flags were still hypothesized or unknown. [Progress in detail](progress.md) gives this count as entries still open, and `tests/test_doc_status.py` checks it.

## Start a game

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

## Add up what an item cost

`item-cost` adds up the tokens and the active time of a piece of work from the records that Claude Code keeps of its sessions. Give it the last commit before the work started:

```powershell
uv run item-cost --since HEAD~3 --record "Suikoden: growth values"
```

It prints the tokens of each model by kind, and a cost at the API's list prices, which lets you compare two models. A subscription doesn't pay that cost. `--record` also adds a row to `local/item-costs.md`, which stays out of the repository because it shows the user's own usage.

By default it reads the newest session with its subagents. When another session ran at the same time, name yours with `--session` and the start of its ID. `--all-sessions` adds up every session, for work that took several, and `--until` ends the time at a commit or a local time. The active time leaves out pauses of more than five minutes, so it also leaves out a command that ran longer than that without output.

The report also gives the size of the context: its average, the share of calls above 200,000 tokens, and its size now. `--top 25` lists the tool results that put the most text into the context, which is where most of the cost comes from. `--review` only says whether a [process review](process-review.md) is due, which `--record` does too.

The prices are in the script, with their date and source. A model that it doesn't know is counted in tokens, and named as left out of the cost. The format of the records isn't documented, so an update of Claude Code can break the script. It read those of version 2.1.358.

## List evidence log entries

`evidence-log` lists a game's evidence log entries, newest first, for seeing what a block of work found. For each entry it prints the ID and title, the start of its conclusion with the statuses the conclusion gives, and a Markdown link to the entry, whose anchor follows the same rule as the [link check](tooling.md#scripts):

```powershell
uv run evidence-log games/harvest-moon-back-to-nature/evidence-log.md --from E070
```

Use these options:

- `--from` and `--to` keep the entries between two IDs, both included, such as `--from E073` for the entries since the last block of work. `E073` and `73` both work.
- `--width` sets how many characters of each conclusion to show. The default is 160, and 0 shows the whole conclusion.
- `--links-from` makes the links relative to another Markdown file, such as `docs/roadmap.md`. By default they're relative to the log's folder, which suits the write-up beside it.
- `--links` prints only the links, joined by commas, ready to paste into a Changes entry.

The script reads entries from `## E` headings outside code blocks, so the log's template isn't listed. A conclusion that continues on indented lines is joined into one. Its output is ASCII: symbols such as `×` and `→` are spelled `x` and `->`.

On the Harvest Moon log, in December 2026, it listed all 72 entries, and the links it gave for E070 to E072 matched the anchors the link check accepts.
