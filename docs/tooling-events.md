# Tooling: Suikoden's event scripts

This page describes the scripts that read and run the event scripts of Suikoden and Suikoden II. [Tooling](tooling.md) lists the other pages, and says how to run and test the scripts.

## List what Suikoden's event scripts do

`suikoden-events` reads the event scripts of every area file on Suikoden's disc, North American Rev 1. For each event flag, it lists the events that set, clear, or test it, and for each character, the events that recruit them or change the party. Uses that start with "show if" are conditions that show or hide a person on the screen ([E017](../games/suikoden/evidence-log.md#e017-read-the-visibility-lists-the-army-battles-and-the-other-fields-in-the-code)). An event is written as area file, screen, and event number, such as `VA1:2:2`. [E011](../games/suikoden/evidence-log.md#e011-list-every-flag-and-recruitment-from-the-discs-event-scripts) describes the format.

```powershell
uv run suikoden-events "local/games/suikoden/disc/Suikoden (v1.1).bin"
uv run suikoden-events "local/games/suikoden/disc/Suikoden (v1.1).bin" --flag 0x414:0x80
uv run suikoden-events "local/games/suikoden/disc/Suikoden (v1.1).bin" --character 0x12
uv run suikoden-events "local/games/suikoden/disc/Suikoden (v1.1).bin" --area VA1 --scripts --text
```

The whole report is about 110 KB, so save it to a file under `local/` and search it. With `--text`, the script prints the game's own dialogue: use it to work out what a flag means, describe that in your own words, and never commit the output. The whole output with `--scripts --text` is 1.7 MB, so search it for the event you need. The script doesn't read the files of the army battles, or flags that the program itself changes. In a trigger, `13[CHARACTER LEVEL]` asks for a level, `14[ff N]` for a castle level, `16[N]` for N active characters, and `15[N]` is a random draw, 1 in N + 1 ([E020](../games/suikoden/evidence-log.md#e020-read-the-castles-programs-and-the-trigger-conditions)).

## Run Suikoden's events

`run-events` checks what [`suikoden-events`](#list-what-suikodens-event-scripts-do) reads against the game. It picks the events that set a flag that [Event flags](../games/suikoden/event-flags.md) still marks hypothesized, builds a save that starts each one, packs 7 saves on a card, runs each event in PCSX-Redux, and compares the flags and recruitments in RAM with the ones the script names. No flag of Suikoden is hypothesized now, so name the events with `--event`. Give it the disc and a card with one save:

```powershell
uv run run-events "local/games/suikoden/disc/Suikoden (v1.1).bin" --base local/games/suikoden/cards/004-first-save.mcd --event VA3:1:39 --log local/scratch/suikoden/event.log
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

## List what Suikoden II's event scripts do

`suikoden-ii-events` does the same for Suikoden II, North American release. It reads the 233 area files of the disc and the 10 world maps, `WA` to `WK` without `WF`, and lists each event flag with the events that set, clear, test, or wait for it. An event is written as area file, screen, and event number, such as `VC12:2:11`.

```powershell
uv run suikoden-ii-events "local/games/suikoden-ii/disc/Suikoden II.bin"
uv run suikoden-ii-events "local/games/suikoden-ii/disc/Suikoden II.bin" --flag 0x20A9:0x02
uv run suikoden-ii-events "local/games/suikoden-ii/disc/Suikoden II.bin" --area VC12 --scripts --text
```

The first runs take a few seconds each. Never commit the output of `--text`, which holds the game's dialogue.

The first versions left the world maps out, and 32 flags that their scripts set seemed to be set by nothing, or weren't found at all. When you search a disc, list every kind of file on it first, and say which ones the search skipped.

An answer to a question (command `29`) or a jump (`33`) goes to a label, `FF` and a number, and the branches with those labels follow the script's first end, `FF FE`. An earlier version of the script stopped at that end. It missed 10,006 commands in 633 events, and 119 flags that those set seemed to be set by nothing. When you read another game's scripts, check that every label that a script names is among what you read.

In a script, `2A` starts an army battle, `1E`, `55`, and `80` call a routine of the area file by its index, and `54` changes a character's recruitment. `1F` with mode 0 or 1 loads an area, mode `0D` a program, and mode `0F` a battle module. `46` opens the program that was loaded. `0D`, `23`, `56`, and `2A` name an area too ([E035](../games/suikoden-ii/evidence-log.md#e035-find-what-sets-the-rest-of-the-event-flags-and-run-the-programs)). `63` and `64` set and clear a temporary flag, and `7F` waits until one is clear. In the output of `--scripts`, these conditions of a trigger aren't about flags:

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
| `1F[A B]`, `20[A B]` | The hero's tile x or y is from A to B, two 16-bit numbers. Only the world maps use them, because they are more than 256 tiles wide |
| `21[N L]` | The castle's level is L (N is 0), at least L (1), or at most L (2) |
| `25[N T H M S]` | Timer T is at least (N is 0), or at most (1), H hours, M minutes, and S seconds |

## Run Suikoden II's events

`run-suikoden-ii-events` runs events of Suikoden II without a card for each, on the copies that [`run-saves`](tooling-emulator.md#run-a-cards-saves-at-once) uses, and logs the flags that go on. Give it the disc, a card whose first save has the hero alone, a log, and events, or `@FILE` with a list of them:

```powershell
uv run run-suikoden-ii-events "local/games/suikoden-ii/disc/Suikoden II.bin" --base 001-first-save --log local/scratch/suikoden-ii/runs/events.log VF05:0:12 VD06:1:1
```

It takes one save state in the frames after the game has read a save into RAM and before it uses it. For each event, it loads that state, writes a whole edited save over the state block, and lets the game go on, so an event takes seconds instead of a boot. Each line of the log starts with a word: `OK` when every flag went on from the event's own trigger, `SHOW` when someone had to be put on the screen first, `STEER` when the script had to be made to take the branch with the flag, `SKIP` when it had to be stepped past a command that stood still, `HAND` when it had to be started by a write to RAM, `PART` or `MISS` when flags stayed off, and `FAIL` when the game stopped. The flags follow, grouped by the help that the scene had had when each went on, then the events that ran, the conditions that didn't hold, and the command at which the script stood still.

- `--states` picks how the flags that the trigger doesn't test are set, to try in turn: `story` sets those that must be on for the event to be reached, `all` sets every one, and `none` clears them.
- `--test FLAG` runs each event with a flag as its trigger wants it, and with that flag the other way. Use it for a flag that no script sets.
- `--until FLAG` leaves a scene when that flag goes on, and keeps on trying until then. Use it for a flag that a program sets, because the script of the event doesn't name it.
- `--shots FOLDER` saves a screenshot each time that a script stands still. Look at them before you read any code: one sheet of 16 showed open menus, people who weren't there, and a hero in front of a wall.
- `--party`, `--save`, `--ram`, `--answer`, and `--menu` give a scene what its trigger doesn't say. The next list says when to use each.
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

When a scene stands still or the game stops, look at a screenshot, and then try these in turn. They set 24 of the 27 flags that four long passes had left ([E034](../games/suikoden-ii/evidence-log.md#e034-run-the-last-scenes-that-scripts-set-flags-in)):

- `--party 1`, the hero alone. Command `27` waits for every follower to walk back to the hero, and never ends for one without a sprite. Seven of the scenes needed nothing else. Boss scenes want the opposite, six members.
- `--save 1C18:XXXXYYYY`, a start some tiles from the trigger, in pixels, with the low byte first. The script then puts the hero on the trigger itself. A hero who starts there can take an exit on the same spot, or start the scene before the screen has loaded a file with command `1F`.
- `--answer 1`, for a flag behind another answer.
- `--menu`, when the script opens a shop or the choice of the party, where the byte at 0x80025948 is 0x3E or 0x3A. Triangle leaves most of them.
- `--ram`, for what an earlier scene leaves in RAM, such as the other fighting groups at 0x800622DD. Each group needs its leader there, not only its members, or the scene draws people that no file was loaded for and the game stops. The log can't tell that a scene had this help, so mark the flag as helped yourself.

Commands that explain most of the scenes that stand still: `24` and `25` set and clear signals, which start other events. `36` waits for those events to end, so look there for the person who is missing. `1F` loads an area or a battle module ahead of its use, and `20` goes to that area. `53` starts a battle. The table at 0x800ECBB0 has the address of each command's code.

When the game stops with all registers 0, run the event again with `--interpreter`. The recompiler lets a read from a bad address pass, and the interpreter stops at it: `epc` then gives the instruction and `badvaddr` the address. Two battles that stopped the game in E034 were explained that way ([E035](../games/suikoden-ii/evidence-log.md#e035-find-what-sets-the-rest-of-the-event-flags-and-run-the-programs)). Some scenes run in one and stop in the other.

To see a flag that a program sets, end the program early by writes to RAM instead of playing it: the HP in a battle or a duel, the winnings of a dice game, the enemy's units in an army battle. Wait some seconds after it starts. A program that starts from a talk needs the event of the talk, not the event that shows its result.

When the emulator crawls, at a few frames a second, the game is reading garbage after a scene that lacked something. The emulator's settings for speed and sound make no difference.

Keep these lessons from E033's four long passes in mind:

- A line `FAIL ... LinkError` says that the emulator didn't answer, not that the game failed. On 16 threads, 12 copies loaded the computer fully, and three more for another test brought timeouts. Run at most 11 or 12 in all, and run the events with a `LinkError` again.
- With 20 copies or more, Windows ran out of socket buffers (`WinError 10055`), and all of the runs lost their answers.
- When the reader finds a setter for a flag, the flag's old status speaks of its test only. Choose the events to run from the new setters, not from the statuses on the page: 34 flags were missed that way until the last pass.
- A run can hang on its last event. When the log stands still for minutes, read the runner's position with `uvx py-spy dump --pid PID` before you stop it. The process that plays the game is `pcsx-redux.main`, a child of `pcsx-redux.exe`, so stop both.
