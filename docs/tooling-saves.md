# Tooling: cards and saves

This page describes the scripts that read, compare, edit, and build memory cards and saves. [Tooling](tooling.md) lists the other pages, and says how to run and test the scripts.

## Extract a save from a memory card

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

## Compare two saves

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

## Watch the memory cards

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

## Save to a diary

`save-diary` saves Harvest Moon: Back to Nature to a diary in PCSX-Redux and waits for the next morning. Run it with the farmer in his house:

```powershell
uv run save-diary 2
```

It walks the farmer to the diary with [`route`](tooling-emulator.md#record-and-walk-routes)'s walk, opens it with a short press of X, moves the cursor to "Make diary entry and then sleep", picks memory card slot 1, or 2 with `--card-slot 2`, and the diary you give, 1 to 3. When the game asks "OK to overwrite this diary?", whose cursor starts on No, it moves to Yes and confirms. Then it takes a screenshot every 120 frames, 30 times at most, until one is the size of a room. With `--no-walk`, it opens the diary from where the farmer stands.

Before each press that picks a row, it checks the screen against reference screenshots in `local/games/harvest-moon-back-to-nature/screens/`, as [`load-card`](tooling-emulator.md#load-a-card-into-pcsx-redux) does: `diary-menu.png`, the diary's menu with the cursor on its first row; `save-card-slots.png`, the memory card slots; `save-list.png`, the list of diaries to save to with the cursor on Diary 1; and `save-overwrite.png`, the overwrite question with the cursor on Yes. A cursor on a lower row is checked against the first row's cursor in the reference, moved down by the rows' spacing. When a screen doesn't match, the script stops with exit code 2 before the next press, and prints how far each screen was from its reference. `--keep-screens DIR` keeps each screenshot it takes.

The game writes the card file in PCSX-Redux's `memcards/` folder; copy it to your `cards/` folder to keep it.

Keep a screen check's box on text that differs between screens, and its limit low. A box of sparse text over a plain fill scores close to another screen with text in the same place: the first run's check for the overwrite question, over the whole message box with a limit of 25, scored 16 against "Saving to memory card slot 1", matched it, and pressed Up during the save. The save still finished. On the screens of E070 and of these runs, a box scored 0 to 4 against its own screen and 14 to 38 against the others, so the text boxes now match up to 8. A cursor on the right row scored up to 14, because the row's own background differs a little from the first row's, and about 40 on a wrong row, so the cursors match up to 20.

To find where a cursor or a line of text sits, compare two screenshots inside a box that holds only the menu, not the whole screen: the save screens' background tiles scroll, so a difference over the whole screen covered all of it. Before a new script's screen checks drive the game, score them in one Python script against screenshots you already have, each check against its own screen and against the screens that come before and after it, and set each limit between the two. The first run of `save-diary` used limits that weren't scored this way, and pressed a button during a save; scoring the kept screenshots then set every limit at once.

With PCSX-Redux 33635.20261208.1.x64 at real-time speed, after `load-card 010-bought-chicken-saved`, `save-diary 2` saved over Diary 2, which the first run had made, through the overwrite question, and `save-diary 3` saved to the empty Diary 3 without one. Each call took about 30 seconds and woke in the house. The card then held Diary 1 at day index 4, as loaded, Diary 2 at day index 6, and Diary 3 at day index 7.

To sleep many nights in a row, give `--nights N`, and `--show FIELD` for each field under test, named as for [`card-fields`](#edit-and-show-save-fields-by-name):

```powershell
uv run save-diary 1 --nights 6 --show "villagers[3].affection" --show "villagers[7].affection"
```

It prints one line for each night, with each field's value in RAM before and after it, and saves over the same diary each time. Run it in the background, and read the lines when it ends: at real-time speed, each night took about 50 seconds. A morning event can take the farmer out of the house: the graveyard's prayer on Spring 9 and another event on Spring 17 stopped E073's run. The script then prints the last night's steps, writes a screenshot to `local/scratch/save-diary-stopped.png`, or to `--stopped FILE`, and exits with 2. Look at the screenshot, page through the event, and start the script again for the nights that are left. On E073's card, `--nights 6` slept three nights and stopped at the graveyard's prayer, on the morning where E073 met it. To keep each night's card, or to write to RAM between nights, call `save` and `sleep_nights` from a script of your own ([E073](../games/harvest-moon-back-to-nature/evidence-log.md#e073-sleep-eleven-nights-without-talking-to-the-girls)).

## Edit and show save fields by name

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

To bring the farmer to an animal, edit the card to put the animal on the farm near the house's door, with its place area 1 and a position, as E052 did with a chicken, and run [`route animal`](tooling-emulator.md#record-and-walk-routes). In the barn, the troughs blocked a walk by hand through ten screenshots without reaching the cow, and on the farm a script reached it at once ([E072](../games/harvest-moon-back-to-nature/evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)).

To give a villager something, write the farmer's position 250 units from the villager, facing it, and press X. A villager's live record holds its position at byte 0x30, but while flag bit 11 is set, an event has placed it, and it stands at the position at byte 0x60 and answers from the event. In the church, four tries beside byte 0x30's position only threw the item on the floor. Leaving the area and coming back ended the event, and the next press reached him ([E074](../games/harvest-moon-back-to-nature/evidence-log.md#e074-litter-give-a-hated-gift-hit-a-chicken-and-confess-at-the-church)).

To play many events in a row, start each by its trigger's conditions, and page through it with X. When it stands still with no new message, it waits for the farmer: put him beside each person whose flag bit 11 is set, one side after another, press X, and give each try only about 330 frames, because a running event never counts as idle. With 1,500 frames a try, a minute was too short to find who talks at a festival. For an event with the wife or the child, write the marriage first and sleep a night ([E084](../games/harvest-moon-back-to-nature/evidence-log.md#e084-play-every-event-and-read-what-it-shows)).

When an event doesn't start, or stops the game, suspect the set-up first. Setting every done flag to keep other events away also claims a child who has no name, and a wrong done flag left clear, or another event of the same morning, keeps the wanted one from starting. When the game stops, read the CPU's `pc` and `ra` with `PCSX.getRegisters()` in a Lua handler: the same address in every run points at the cause. Count an event as played only when the running request is its own ([E086](../games/harvest-moon-back-to-nature/evidence-log.md#e086-play-the-events-that-e084-only-read)).

On a sunny morning on the farm, a villager can bring a gift: the event stops the farmer's walk, and the gift ends up in his hands, where it keeps X from acting on anything else. Page through the event, and put the gift away with R2, before you test what X does ([E072](../games/harvest-moon-back-to-nature/evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)).

## Build a card of edited saves

`build-card` copies a card that holds one save, changes bytes in the save, and repairs what the game checks. It supports Suikoden, whose repair is the checksum and the second copy, and Suikoden II (`--game suikoden-ii`), which needs none. For Harvest Moon, use [`card-fields edit`](#edit-and-show-save-fields-by-name).

```powershell
uv run build-card local/games/suikoden/cards/004-first-save.mcd -o local/games/suikoden/edited/NAME.mcd --game suikoden --in-place "0x285=02 0x2A0=u32:1111 0x414-0x80 0x439+0x04"
```

An edit is an offset from the start of the save, then `=` and hex bytes, `=u8:`, `=u16:`, or `=u32:` and a number, `+` and a mask of bits to set, or `-` and a mask of bits to clear. `--in-place` edits the card's own save, which leaves one save for `load-card` to pick. `--add` keeps the original and adds an edited copy, once for each time you give it; change the level at 0x208 to tell the copies apart in the load menu. The script never writes over the base card.

To run an event from Suikoden's scripts, set the area, the screen, and the position, and make its conditions true. Take the area byte from [the table of places](../games/suikoden/save-layout.md#places), not from the file's name: three cards of [E012](../games/suikoden/evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment) loaded the wrong place before the table was found. An event's record in the area file starts with its position, two 16-bit values, and a trigger without condition 5 starts by itself. Condition 5 waits for a press.

Give the save the party that the event expects. Script command 0x3B lists the characters who act in it, after a count, and an event that moves someone who isn't in the party stalls, or freezes the game. Set the party's size at 0x287, the characters at 0x28C, and their order at 0x292, as in `0x287=03 0x28c=080204ffffff 0x292=000102ffffff` ([E022](../games/suikoden/evidence-log.md#e022-run-30-events-and-compare-their-flags)). In a script that waits for frames, stop when the frame count stands still, as `load_card.Driver.wait` does: `ReduxClient.wait_frames` waits forever on a frozen game. Set the castle's level at 0x2B8 for an event in the castle, or that leads there: at level 0, the party can end up in an area that doesn't exist.
