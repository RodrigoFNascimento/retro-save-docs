# Tooling: discs and code

This page describes the scripts that identify a disc, and search its code and data. [Tooling](tooling.md) lists the other pages, and says how to run and test the scripts.

## Identify a disc image

`identify-disc` reports what you need to match a disc image against [Redump](https://redump.info/): the file's size, its CRC-32, MD5, and SHA-1, its sector format and sector count, the volume identifier, and the file that `SYSTEM.CNF` boots, with the serial that the file's name gives. It reads the sectors and the ISO 9660 file system as the [psx-spx CDROM disk format](https://psx-spx.consoledev.net/cdromformat/) describes them.

Give it the disc's data track, such as a `.bin` or `.iso` file:

```powershell
uv run identify-disc local/games/GAME_NAME/disc/IMAGE.bin
```

The checksums cover the whole file as it is, because Redump lists checksums of raw tracks. The script tells raw 2,352-byte sectors, whose first sector starts with the CD sync pattern, from 2,048-byte user data sectors, whatever the file's extension. A converted image with 2,048-byte sectors still gives its serial, but its checksums won't match Redump's.

The serial comes from the boot file's name, such as `SLUS_011.15` for SLUS-01115. The disc doesn't store it as such, so confirm it with the Redump entry that the CRC-32 finds. A serial can also cover more than one release: both North American releases of Suikoden are SLUS-00292, and only the checksums tell them apart ([E001](../games/suikoden/evidence-log.md#e001-identify-the-disc)). When the boot file's name doesn't follow that pattern, the script warns and gives no serial.

On the Harvest Moon disc image, `identify-disc` gave the same size, sector count, checksums, volume identifier, and boot line as [E006](../games/harvest-moon-back-to-nature/evidence-log.md#e006-identify-the-disc), and the serial SLUS-01115.

## Find the code that uses save bytes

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

## Show a window of code

`show-code` prints the instructions between two addresses, six to a line and without `nop`, which takes far fewer tokens than one to a line. Give it a dump of main RAM, a PlayStation executable, or another program file with `--base`, the address that it's loaded at:

```powershell
uv run show-code local/games/suikoden-ii/dumps/DUMP.bin 80074718-80074740 800BF590-800BF680
```

A RAM dump is the safest source, because it shows the code where the game runs it. When you work out an executable's addresses by hand, remember its header of 0x800 bytes: notes that forgot it were 0x800 off for a whole session. The output is the game's code, so keep it in `local/`.

## Compare two releases' save code

To find how another release's save differs, run the save routines of both releases in a CPU emulator before you play either. For Harvest Moon, a script of about 100 lines, run with `uv run --with unicorn --with capstone`, gave the full region table, the slot record, and the checksum's place for three discs in seconds, and a save made in the game then matched it ([E075](../games/harvest-moon-back-to-nature/evidence-log.md#e075-compare-the-japanese-releases-save-with-the-north-american-one)):

1. Take the program files from the disc with `disc_programs` in `find_code.py`, and an overlay's address from `infer_base` in `mips_trace.py`.
1. Fill RAM with words that are all different and that are all valid RAM addresses, so that a pointer the routine follows leads somewhere. Then load the executable and the overlay.
1. Replace the calls into the BIOS, such as `memset`, with your own code, because the BIOS isn't there.
1. Call the routine that packs the save, and look up each word of its output to find the RAM it came from. Do the known release first: its result must match the layout you have.

To verify the other release's fields, replay the edited saves that you already have instead of planning new ones. Convert each to the other layout, load it on both releases, do the same thing on both, such as sleeping with a diary entry, and compare every field of the RAM and of the new save by name. Write the same value in the BIOS's random seed before the step. Then run a few saves on each release with a second seed: a field that differs between the seeds on one release is random or live, and one that differs only between the releases is a real difference. For Harvest Moon, a load and a night took about 18 seconds a save with four copies of PCSX-Redux running, each with its own folder and web port. The 151 saves found one difference in how the night works ([E077](../games/harvest-moon-back-to-nature/evidence-log.md#e077-replay-the-edited-saves-on-the-japanese-release)). Give each run a timeout on the frame counter, because a save can hang the game: without one, half of a batch stood still until someone looked.

The Japanese release confirms with Circle and cancels with X, the reverse of the North American one, and boots in PCSX-Redux with the BIOS SCPH101.

When a scripted talk or gift does nothing, check that the game took it as a talk before you call it a difference: read who the farmer talks to from RAM, and try again from the four sides of the person's current position. Every apparent difference between the two releases in E083 was a farmer who stood too far away, or beside something else that answers to the button.

## List what the disc does with each event flag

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

## Read event scripts and areas from the disc

`disc-data` reads Harvest Moon: Back to Nature's event scripts and areas from the disc, with the same disc image and decompilation checkout as [`event-flags`](#list-what-the-disc-does-with-each-event-flag). It has four commands:

- **`script N`** prints each step of event script N: its index, its type and its handler's name from the decompilation's `event_script_handlers` table, its command, operand, x, and y, where it goes when its handler returns 1 and otherwise, when either isn't the next step, and `stop` when the step's flag bit 0 tells the game to stop running steps after it, until its next turn. A step of `event_cmd_dispatch`, type 81, also names its command from `event_commands.h`, and a step that names an event flag says what it does with it. Give more than one number for more scripts, and `--steps FROM:TO` for only steps FROM to TO − 1. `--text` prints the text of each message under the step that shows it, so that you can tell what a scene is about. The text is the game's own: describe the scene in your own words, and never commit the output. A step whose number is in a script variable, such as a gift's reaction, prints no text.
- **`uses HANDLER`** lists every step whose handler is HANDLER, given by its index or its name, such as `event_cmd_is_birthday`, and ends with the count of steps and scripts. `--command` and `--operand` keep only the steps with that command or operand.
- **`zones KIND`** lists the zones of a kind in every section's area data, the way [`route zones`](tooling-emulator.md#record-and-walk-routes) prints them from RAM, with the section's place, its map and area. Give the kind by its name, such as `treasure`, by its number, or as `exit` for every exit. Sections whose zone reads the same share a line, such as the four seasons of an area. `--section` keeps only the sections you give.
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
