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

## E011: Save under PCSX-Redux, steered by position

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** PCSX-Redux dev build 33635.20261208.1.x64, with a copy of card copy `005-day2-spent-200g-saved` in slot 1, and a save state taken after loading its Diary 1: "4 Wed, AM 6:00", 300G, the farmer at X −90, Z 541.
- **Change:** a short script pressed the D-pad through PCSX-Redux's Lua pad override, a few frames at a time, and read the position at 0x80071B00 and 0x80071B08 after each press. After 19 presses the farmer stood at X −1115, Z −607, facing 1 (Left), the spot found in E010. X opened the diary's menu. Then "Make diary entry and then sleep", memory card slot 1, Diary 1, and "Yes" to overwrite it. The game went on to "5 Thu, AM 6:00". The card was kept as card copy `006-pcsx-redux-diary-save-day4`.
- **Bytes changed:** compared with `005-day2-spent-200g-saved`, `compare-saves` counts 120 of the save's 32,768 bytes, in 85 runs. The raw cards also differ in 120 bytes, so nothing outside the save changed. Results:
  - PCSX-Redux wrote the card file 15 times in about 10 seconds after the last "Yes". The final file holds one four-block save, `BASLUS-01115-FARM0`, in blocks 1 to 4.
  - Every chunk checksum from chunk 4 to 255 matches, and save offset 0x238 holds `77`, the XOR of the checksums of chunks 5 to 255, as E008 describes.
  - After a hard reset, the game's diary list showed Diary 1 as the 5th of Spring, and loading it started on "5 Thu, AM 6:00" with 300G.
  - RAM read about 25 seconds after the save differed from the save in 26,156 of the 32,768 bytes at dump offsets 0x137830 to 0x13F82F, so the game had already reused its save buffer, as in E003.
  - Save offset 0x3443 holds the little-endian values −90, 0, and 541, the position the farmer has after loading. Card copies 002, 004, and 005 hold the same 12 bytes there.
- **Conclusion:** standing at the position and facing found in E010 and pressing X opens the diary, so those RAM addresses are the farmer's position and facing (status: verified for live RAM). PCSX-Redux writes a complete save that passes the game's checksums and loads, so it can stand in for DuckStation in experiments (status: verified). The position at save offset 0x3443 may be where the farmer appears after loading. Every save so far holds the same value there, so this is hypothesized.

## E010: Find the farmer's position and facing in RAM

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** Diary 1 of card copy `005-day2-spent-200g-saved`, loaded in DuckStation 0.1-13119. The person placed the farmer where pressing X opens the diary, facing the notebook next to the bed.
- **Change:** the person made one small move at a time. After each, all 2 MiB of main RAM was read through DuckStation's GDB server, which pauses the game while it reads. The seven snapshots were: facing the notebook, facing Down, facing the notebook again, facing Right, facing Up, one step Right, and a second step Right. A short Python script kept the addresses whose values changed and held in step with these moves.
- **Bytes changed:** results, as live RAM addresses:
  - 0x80071A38, one byte: 1, 0, 1, 3, 2 in the first five snapshots, so 0 is Down, 1 is Left, 2 is Up, and 3 is Right. The same values appear at 0x80071A3A, at 0x80071C65, and every 4 bytes from 0x80071DD4 to 0x80071DF8.
  - 0x80071B00, a signed 32-bit value: −1115 in the first five snapshots, then −992 and −951 after the two steps Right.
  - 0x80071B04: 0 in every snapshot.
  - 0x80071B08, a signed 32-bit value: −607, then −566 from the fifth snapshot on. The tap that turned the farmer Up also moved him slightly.
  - The same position values appear at 0x8005E50C and 0x8005E510, and at 0x80061DF4 and 0x80061DFC.
- **Conclusion:** hypothesized: the farmer's facing is at 0x80071A38, and his position is three signed 32-bit values at 0x80071B00: X, height, and Z. Pressing Right raises X, and pressing Up raises Z. The diary opens from X −1115, Z −607, facing Left. E011 tests this by steering the farmer to those values (status: hypothesized).

## E009: Load edited saves to test the checksum

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** card copy `005-day2-spent-200g-saved`, with 300G.
- **Change:** three edited copies of the card were made with a short Python script. In each, save offset 0x339E was set from 300 (`2C 01 00 00`) to 1,234 (`D2 04 00 00`). Each copy was put in DuckStation 0.1-13119's card slot 1 in turn, and the game was booted and told to load Diary 1. The copies differ in their checksums:
  - `e1-money-1234-fixed`: every checksum recomputed by the scheme of E008.
  - `e2-money-1234-unfixed`: checksums left as they were.
  - `e3-money-1234-bad-slot-xor`: every checksum recomputed, then save offset 0x238 changed by one bit, and the slot record's own checksum at 0x27F recomputed to match. Only the combined checksum is wrong.
- **Bytes changed:** compared with `005-day2-spent-200g-saved`, `compare-saves` lists these changes in `e1`:
  - 0x0238: `22` → `D9`, the combined checksum.
  - 0x027F: `DE` → `25`, the slot record's checksum.
  - 0x339E: `2C 01` → `D2 04`, money. The next two bytes stay `00 00`.
  - 0x33FF: `27` → `DC`, the checksum of the chunk that holds money.
  - `e2` differs only at 0x339E and 0x339F. `e3` differs from `e1` only at 0x0238 and 0x027F.
- **Results:**
  - `e1` loaded with the message that the data was loaded. The game started on "4 Wed, AM 6:00", and its farm status screen showed 1234G.
  - `e2` and `e3` were refused: after "Loading from memory card slot 1", the game showed that the diary is damaged and loading failed, then went back to choosing a card slot.
  - Booting the game changed the card file at card offsets 0x1F80 to 0x1FFF, the last directory frame, outside the save. Loading changed no byte of the save.
- **Conclusion:** the game checks the chunk checksums and the combined checksum at 0x238 when it loads a save, and accepts an edited save whose checksums follow E008's scheme (status: verified). Money is at save offset 0x339E, little-endian (status: verified). Its size, 2 or 4 bytes, is still unknown, because 1,234 fits in 2 bytes.

## E008: Find the checksum on the card copies

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the saves on card copies `002-first-save-complete`, `004-loaded-state-saved-again`, and `005-day2-spent-200g-saved`, three different saves.
- **Change:** none. The scheme the decompilation describes (see the README) was tested on each save with a short Python script. The save was split into its 256 chunks of 128 bytes, and each chunk's last byte was compared with the XOR of its first 127 bytes.
- **Bytes changed:** none; this is a reading, not a pair. Results, the same on all three saves:
  - In chunks 4 to 255, save offsets 0x200 to 0x7FFF, every chunk's last byte is the XOR of its first 127 bytes: 252 of 252 chunks. Chunks 0 to 3, the title frame and three icon frames, don't follow it.
  - Save offset 0x238, in chunk 4, holds the XOR of the last bytes of chunks 5 to 255: `B4`, `2F`, and `22` on the three saves, each equal to the value computed from its own save.
  - Chunk 255 is zero except for its last two bytes, so its checksum at 0x7FFF always equals the byte at 0x7FFE. That explains the save's equal last two bytes in E004 and E005. What 0x7FFE holds is unknown.
- **Conclusion:** chunk 4, save offsets 0x200 to 0x27F, is the slot record the decompilation describes. Each chunk from 4 to 255 ends in the XOR of its first 127 bytes, and offset 0x238 holds the XOR of the checksums of chunks 5 to 255 (status: hypothesized; E009 tests it in the game).

## E007: Isolate the save on the card

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the card copies of E001 to E005: `001-first-save-incomplete`, `002-first-save-complete`, `004-loaded-state-saved-again`, and `005-day2-spent-200g-saved`.
- **Change:** none. Each card's directory was read with `extract-save --list` and with a short Python script, using the directory layout in `specs/psx_memcard.ksy`, which follows the [psx-spx memory card data format](https://psx-spx.consoledev.net/controllersandmemorycards/).
- **Bytes changed:** none; this is a reading, not a pair. Results, the same on all four copies:
  - Each card is 131,072 bytes and starts with `MC`. Every directory frame's checksum, the XOR of its first 127 bytes, matches.
  - Directory frame 1 has state 0x51 (first block), size 32,768, filename `BASLUS-01115-FARM0`, and next pointer 1. Frames 2 and 3 have state 0x52 (middle block) and next pointers 2 and 3. Frame 4 has state 0x53 (last block) and next pointer 0xFFFF. Frames 5 to 15 have state 0xA0 (free).
  - So the save's chain is blocks 1, 2, 3, and 4, card offsets 0x2000 to 0x9FFF. `extract-save --list` gives the same chain and size. Blocks 5 to 15 hold only 0xFF.
  - The title frame starts with `53 43 13 04`: `SC`, then 0x13, then 4. Its title, in full-width Shift-JIS characters, names the game, the save file's number, and the in-game year and season.
- **Conclusion:** one save takes four blocks, 32,768 bytes, in one chain on the card, as the directory records it. This agrees with E001, where the game's save buffer is 32,768 bytes, and with byte 0x03 of the title frame, which is 4 (status: verified). That byte 0x03 is the save's block count stays hypothesized, because a save of another size hasn't been seen.

## E006: Identify the disc

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (see the README)
- **Starting point:** the disc image used in E001 to E005.
- **Change:** none. The image was read with a short Python script: its checksums were computed over the whole file, and `SYSTEM.CNF` was read through the disc's ISO 9660 file system. The checksums were then searched on [Redump](http://redump.org/).
- **Bytes changed:** none; this is an identification, not a pair. Results:
  - The image is 213,954,384 bytes: 90,967 raw sectors of 2,352 bytes, each starting with the CD sync pattern. The first sector's header marks it Mode 2.
  - CRC-32 `b0e8f078`, MD5 `424f9fbda58e95f597e39b4bdde239b1`, SHA-1 `cb26381fa1336bdd15f07469e59f1143ccf37b03`.
  - `SYSTEM.CNF` boots `cdrom:\\SLUS_011.15;1`, with two backslashes. The volume identifier is `HARVESTMOON`.
  - A Redump search for the CRC-32 returns one disc: [disc 86](http://redump.org/disc/86/), Harvest Moon: Back to Nature, USA, serial SLUS-01115, original edition, one track. Its size, sector count, CRC-32, MD5, and SHA-1 all match the image.
- **Conclusion:** every experiment so far used the North American original release, SLUS-01115, as Redump disc 86 records it (status: verified).

## E005: Spend 200G, then save

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the game after the save of E004, with 500G.
- **Change:** started the next in-game day, bought grape juice for 200G, leaving 300G, and saved. Kept as card copy `005-day2-spent-200g-saved`. The game was then paused at the start of the following day, on a screen showing "4 Wed, AM 6:00", and RAM was dumped as `005-day3-morning-after-save.bin`.
- **Bytes changed:** compared with card copy `004-loaded-state-saved-again`, 162 bytes of the save differ. Among them:
  - Save offset 0x339E: `F4 01 00 00` (500) → `2C 01 00 00` (300). The value 300 appears nowhere else in the save, and 500 no longer appears in it.
  - The save's last two bytes changed to `BE BE`.
  - In the dump, offset 0x71A5C holds 300.
- **Conclusion:** the save's value at offset 0x339E followed the money shown in the game, as did dump offset 0x71A5C in E003 and here. This strongly supports money at save offset 0x339E. It stays hypothesized until an edited save confirms it, which needs the checksum first. Its size, 2 or 4 bytes, is unknown (status: hypothesized).

## E004: Save again from the same save state

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** save state `000-before-first-save`, loaded after E003.
- **Change:** the game was saved again, then paused on its message that the save was done. Kept as card copy `004-loaded-state-saved-again` and RAM dump `004-loaded-state-saved-again.bin`.
- **Bytes changed:** compared with card copy `002-first-save-complete`, 106 bytes of the save differ:
  - 104 are in the first 27,392 bytes, and 2 are the save's last two bytes, 0x7FFE and 0x7FFF, which changed from `A9 A9` to `8A 8A`.
  - Changes fall in 31 of the save's 128-byte chunks. In 29 of those chunks, the chunk's last byte changed too.
  - Save offset 0x339E still holds 500 (`F4 01 00 00`), and dump offset 0x71A5C holds 500.
  - The save's full 32,768 bytes match dump offsets 0x137830 to 0x13F82F, as in E001.
- **Conclusion:** two saves made from the same save state differ, so the save records something that depends on what happens after the state is loaded, such as time played. Hypothesized: the last byte of each 128-byte chunk, and the save's last two bytes, are checksums. Money stayed 500 in both RAM and the save, which fits E003 (status: hypothesized).

## E003: Spend 200G without saving

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the game right after the first save of E001, with 500G.
- **Change:** bought wine for 200G, leaving 300G, without saving. Paused in the shop, and RAM was dumped as `003-spent-200g-no-save.bin`. No new save was made; the only card write in this time is the late write that E002 describes.
- **Bytes changed:** compared with RAM dump `001-first-save.bin`:
  - Dump offset 0x71A5C: `F4 01 00 00` (500) → `2C 01 00 00` (300). It's the only location that went from 500 to 300; the others that now hold 300 held unrelated values before.
  - 26,158 of the 32,768 bytes at dump offsets 0x137830 to 0x13F82F changed, so the game reuses the memory that it builds the save in.
  - Save offset 0x339E holds 500 (`F4 01`) in the first save, and that value appears nowhere else in the save.
- **Conclusion:** hypothesized: money is a little-endian value at dump offset 0x71A5C while the game runs, and at save offset 0x339E in the save. Its size, 2 or 4 bytes, is unknown. To verify it, save after spending, and check that the save holds the new amount. The save isn't built in the memory where the game keeps its live values (status: hypothesized).

## E002: First save reaches the card in two writes

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** the first save of E001.
- **Change:** none in the game. The card file had been written at 10:09 and copied as `001-first-save-incomplete`. The game was paused on its message that the save was done, then resumed, and no new save was made. DuckStation 0.1-13119 wrote the card file again at 10:18. This copy is kept as `002-first-save-complete`.
- **Bytes changed:** card offsets 0x8B00 to 0x9FFF changed from 0xFF to the save's remaining bytes: zeros, then `A9 A9` at 0x9FFE. Nothing else on the card changed.
- **Conclusion:** the card file can hold an incomplete save for a while after the game shows its message that the save is done. Whether the game was still writing while paused, or DuckStation wrote the file late, is unknown. The complete copy, `002-first-save-complete`, matches the RAM dump of E001 across all 32,768 bytes (status: verified for the two writes; unknown for the cause).

## E001: Match RAM to the first save

- **Date:** 2026-12-08
- **Release:** North America, SLUS-01115 (identified in E006)
- **Starting point:** save state `000-before-first-save`, then the game's first save.
- **Change:** none. The game was paused on its message that the save was done, and RAM was dumped with DuckStation 0.1-13119 as `001-first-save.bin`. The dump was compared with the card, looking for long runs of bytes they share.
- **Bytes changed:** none; this is a comparison, not a pair. Results:
  - The save's space on the card is 32,768 bytes, at card offsets 0x2000 to 0x9FFF. Using the complete card copy from E002, `002-first-save-complete`, all of it matches dump offsets 0x137830 to 0x13F82F exactly. So save offset `s` sits at dump offset `0x137830 + s`.
  - The save starts with the bytes `53 43`, ASCII `SC`, and ends with `A9 A9`.
  - Elsewhere in the dump, a search with 32-byte windows found only scattered pieces of the save's data, at 173 different distances, with no second copy at one constant distance. The most common distances, 0x6E68B to 0x6E6EC, cover save offsets 0x3480 to 0x4D58.
  - The first card copy, `001-first-save-incomplete`, matched only the first 27,392 bytes. E002 explains why.
- **Conclusion:** the game builds the whole 32,768-byte save in one RAM buffer and writes it to the card unchanged (status: verified). The four-block size is hypothesized, from the card directory read with the standard card layout.
