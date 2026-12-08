# Evidence log: Harvest Moon: Back to Nature

This log records every experiment on this game's save. The spec and write-up cite entries by ID. For the entry format, see [Methodology](../../docs/methodology.md#evidence-log-format).

Add entries newest first, in this form:

```markdown
## E001: SHORT_TITLE

- **Date:** YYYY-MM-DD
- **Release:** RELEASE
- **Starting point:** SAVE_OR_SAVE_STATE
- **Change:** CHANGE_MADE
- **Bytes changed:** OFFSET: OLD_VALUE → NEW_VALUE
- **Conclusion:** CONCLUSION (status: verified | hypothesized | unknown)
```

Replace the following placeholders:

- `SHORT_TITLE`: a few words naming the experiment, such as "Ship one turnip".
- `RELEASE`: the release used, as listed in the game's README.
- `SAVE_OR_SAVE_STATE`: the labeled save or save state the experiment started from.
- `CHANGE_MADE`: the single change made in the game, or the bytes edited.
- `OFFSET`, `OLD_VALUE`, `NEW_VALUE`: one line for each changed byte or range, in hexadecimal.
- `CONCLUSION`: what the change shows, and the status it supports.

## E001: Match RAM to the first save

- **Date:** 2026-12-08
- **Release:** North America (probably SLUS-01115; see the README)
- **Starting point:** save state `000-before-first-save`, then the game's first save, kept as card copy `001-first-save`.
- **Change:** none. The game was paused on its message that the save was done, and RAM was dumped with DuckStation 0.1-13119 as `001-first-save.bin`. The dump was compared with the card copy, looking for long runs of bytes they share.
- **Bytes changed:** none; this is a comparison, not a pair. Results:
  - Card offsets 0x2000 to 0x8AFF (27,392 bytes) match dump offsets 0x137830 to 0x13E32F exactly, so save offset `s` from 0x2000 sits at dump offset `0x137830 + (s - 0x2000)`.
  - Card offsets 0x8B00 to 0x9FFF hold 0xFF, while the dump holds 0x00 there.
  - The save starts with the bytes `53 43`, ASCII `SC`.
  - Elsewhere in the dump, a search with 32-byte windows found only scattered pieces of the save's data, at 173 different distances, with no second copy at one constant distance.
- **Conclusion:** the game writes one contiguous RAM buffer of 27,392 bytes to the card, starting with the save's header. The match itself is verified. Whether the game keeps its live values in that buffer is unknown. The four-block size is hypothesized, from the card directory (status: verified for the buffer match; hypothesized for the block count).
