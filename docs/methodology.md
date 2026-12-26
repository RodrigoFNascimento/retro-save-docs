# Methodology

This page describes how a save layout is worked out and verified, from setup to publication. It's for anyone documenting a game in this project, whether a person or an AI agent.

## Roles

The work divides between the person playing and the tools:

- **The person** decides what to test, makes the in-game changes, and judges whether a result makes sense.
- **Scripts and AI agents** extract saves, compare them, propose what bytes mean, keep the evidence log, and draft the spec and write-up.

Knowing the game well matters: most experiments are "set up a situation and see which bytes change", which is fast when you know how to make each thing happen.

## Before you begin

You need the following:

- A copy of the game made from a disc or cartridge you own.
- For PlayStation games, a BIOS dumped from a console you own.
- An emulator with save states. For PlayStation setup, see [Emulator setup](emulator-setup.md).
- An empty evidence log for the game. Copy the format from an existing game folder.

## Steps

### 1. Collect existing knowledge

Gather what's already known, and cite every source in the game's `README.md`:

- **Cheat codes.** Each GameShark or Action Replay code is a memory address and a value, so codes such as "maximum money" tell you where the running game keeps that value.
- **Guides and FAQs.** They explain the mechanics: thresholds, events and their conditions, and rules. They tell you which fields the save should contain.
- **Offsets from different places.** A list of card offsets and a list of RAM addresses check each other. If many of their fields sit at one constant distance, the save probably copies that part of RAM. For Suikoden, that distance held for 78 character records, and the first save confirmed it ([E003](../games/suikoden/evidence-log.md#e003-match-ram-to-the-first-save)).
- **Memory maps and related games.** Maps of the game's memory, or of a remake or sequel, suggest what to look for, even when their addresses don't apply.
- **Decompilations.** A decompilation of the same release can show the save's structure and checksum directly. Check which release it matches, cite it, and summarize what it shows; never copy its code. Its record types can also tell you how to fill an empty record, such as an animal the farm doesn't have yet ([E019](../games/harvest-moon-back-to-nature/evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse)).

Two cheat lists that give the same addresses for every code they share are likely copies of each other. Don't count them as independent confirmation.

A decompilation's struct sizes check themselves. Lay its save type out in the spec, field by field: the sizes should add up to the save's size, and put the fields you've already verified at their offsets. Harvest Moon's types added up to the save image's 31,877 bytes exactly, and agreed with every verified field ([E023](../games/harvest-moon-back-to-nature/evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far)).

A cheat code's name is a hypothesis too. Its address can be right while its name is wrong: the Harvest Moon codes for "total earnings" and "tool levels" set this month's earnings and each tool's skill ([E015](../games/harvest-moon-back-to-nature/evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)). Check what the game shows for the value before you name the field.

### 2. Isolate the save

Pull the game's save out of its container. For PlayStation, the memory card format is documented: find the game's blocks in the card's directory, and join them in the order the directory chains them. The [`extract-save` script](tooling.md#extract-a-save-from-a-memory-card) does this.

Keep the title and icon frames at the start of the first block. Save offsets in this project count from the start of the first block, so a save's offset 0 is its title frame.

### 3. Match memory to the save

Capture the game's memory at the moment it saves, then search for long runs of bytes that the memory and the save share. Many games save by copying blocks of memory directly. If the game does, every known memory address converts to a save offset by a constant difference.

To find a value that has no copy in the save yet, such as a position, take RAM snapshots as you change it in the game, and narrow them with `narrow-ram`. Mix kinds of change: after four turns of the Harvest Moon farmer, 30 addresses were left, many of them copies of the facing value. A step to the side, or a turn back to an earlier facing, removes more candidates than another turn of the same kind.

A checksum inside the save can hide a direct copy. If the distance between matching runs of the save and RAM drifts by one byte at a fixed interval, the game inserts a checksum byte at that interval. Remove those bytes, then match again: the Harvest Moon save turned into a packed copy of fixed RAM regions once its last byte of every 128 was removed ([E012](../games/harvest-moon-back-to-nature/evidence-log.md#e012-map-the-save-to-the-games-memory)).

Confirm a mapping byte by byte, not by its edges. A run that matches at its start and end can still be two copies with a gap between them: Harvest Moon's 0x30 bytes at image offset 0x225C seemed one copy of RAM, but are two copies of 0x18 bytes with 8 bytes of RAM left out between them ([E023](../games/harvest-moon-back-to-nature/evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far)). Compare each region with a RAM dump taken at the moment of the save, and count the bytes that differ.

To find a structure from a decompilation in RAM, look for a pointer to it. Many games keep a pointer to their current data next to the data, so a 4-byte value that holds its own address less a fixed distance marks the structure. One pass over a Harvest Moon snapshot found the current area's block at 0x8009F78C this way, from the pointer that the decompilation places right after it ([E043](../games/harvest-moon-back-to-nature/evidence-log.md#e043-read-the-areas-trigger-zones-from-ram-and-walk-recorded-routes)).

If the emulator can't dump memory, use known addresses instead. Read a value such as money at a known address, search the save for the same value, and check whether several values sit at the same distance from their addresses.

### 4. Find the checksum

Find out whether the game protects its save with a checksum, which bytes it covers, and how it's computed. Test common methods, such as sums and CRC variants, against several saves. You need the checksum before step 6, because the game rejects edited saves whose checksum doesn't match.

If simple sums don't match, don't widen the search: a search over many ranges and CRCs finds matches by chance. Without a decompilation, read the game's own code. Take the RAM dump while the game shows that it saved, so the save code is still loaded, and disassemble around each instruction that stores to the checksum's offset. For Suikoden this gave the sum, the range it covers, and the use of a backup copy in one pass ([E004](../games/suikoden/evidence-log.md#e004-find-the-checksum)).

To confirm a checksum, make one edit, such as a new money value, in three copies of a save, and load each in the game:

1. One with every checksum fixed. The game should load it and show the edited value.
1. One with the checksums left as they were. The game should refuse it.
1. One with every checksum fixed except one, such as a checksum over other checksums. The game should refuse it, which shows that it checks that one too.

If the second copy loads, the game doesn't check the bytes you thought were checksums. See [Harvest Moon's E009](../games/harvest-moon-back-to-nature/evidence-log.md#e009-load-edited-saves-to-test-the-checksum).

### 5. Compare controlled pairs

Work through one group of fields at a time:

1. Load a save state.
1. Make one change in the game, such as shipping one item or giving one gift.
1. Save, and keep a copy of the save labeled with the change.
1. Reload the same save state, make a different single change, and save again.
1. Compare each save against the save made from the same state with no change. The [`compare-saves` script](tooling.md#compare-two-saves) lists the bytes that changed.

Record each pair and its result in the evidence log.

Early in a game, many fields are still zero, so a pair can't show them. Once you know how RAM maps to the save, map many fields in one save instead: write a distinct test value to each field's RAM address, such as 100 to 120 for 21 shipped counts, and save in the game. Each value should appear at the save offset the mapping predicts. Check the game's own screens before saving, such as a status page, to see what each value means. The fields stay hypothesized until an edited save confirms them ([E014](../games/harvest-moon-back-to-nature/evidence-log.md#e014-save-test-values-written-to-ram)).

When the game decides by a random roll, a single pair can't show the rule. Repeat the action until a wrong rule would be unlikely, and work out beforehand how likely the result is under the rule: in E073, 44 nights at 1 in 10 make no loss at all about a 1 percent chance. A control with the same odds needs as many tries, since 11 nights at 1 in 10 still give no loss about a third of the time. Records that the code exempts from the roll are a control you get for free: Harvest Moon's six exempt villagers lost nothing in 66 nights ([E073](../games/harvest-moon-back-to-nature/evidence-log.md#e073-sleep-eleven-nights-without-talking-to-the-girls)).

Before you plan new play, read the bytes you're interested in across every card copy and RAM dump you already have. Saves made on different days are pairs you didn't plan: Harvest Moon's 11 saves showed the date flags, one for each weekday, season, and day, without any new play ([E021](../games/harvest-moon-back-to-nature/evidence-log.md#e021-read-the-event-flags-of-every-save-so-far)).

### 6. Confirm by editing

For Harvest Moon, build each edited card with [`card-fields edit`](tooling.md#edit-and-show-save-fields-by-name), and read the results with `card-fields show` from the saved card or from RAM. Keep the commands in the evidence log's change. A scratch script that writes bytes at offsets gets copied from one experiment to the next, and reading RAM at a guessed address gave wrong bytes in E071.

For each hypothesis, such as "bit 3 of this byte marks the second power berry", change the bytes in a copy of the save, fix the checksum, load the save, and check what the game shows. A field becomes verified only after this check, or after a reproducible experiment that leaves no other explanation.

Put several edited saves on one card, beside the untouched original, so that one card tests them all. Copy the save's blocks and directory frames, and change the number at the end of the filename if the game keeps several files. Give each save a different value in a field that the load menu shows, to tell them apart there. In Suikoden, five edited saves with their own header levels fit beside the original on one card ([E007](../games/suikoden/evidence-log.md#e007-load-edited-saves-to-test-the-hero-the-party-and-the-location)). Start the game from the disc for each run, not from a save state, so that it reads the card you built.

To find a field's size, set a byte that only the larger size would read. For example, set a money value's fourth byte to 1 and its low bytes to 100. If the game shows 100, the field is 3 bytes or fewer; Harvest Moon showed its maximum, 9,999,999, so it reads all 4 ([E015](../games/harvest-moon-back-to-nature/evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields)).

Before you plan an edit, find the screen that shows the field. A decompilation's drawing code tells you which screen reads which value, and when it appears: Harvest Moon lists a horse only when its record's kind isn't 0, and shows the medals only at the horse race ([E019](../games/harvest-moon-back-to-nature/evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse), [E020](../games/harvest-moon-back-to-nature/evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).

Find the code that reads a field before you trust what a screen shows, because a screen can read a copy. Harvest Moon's diary list shows the date from the slot record, a copy the game writes when it saves, while loading takes the date from the save image. An edited date in the image doesn't change the list, and an edited date in the slot record doesn't change the game ([E015](../games/harvest-moon-back-to-nature/evidence-log.md#e015-load-edited-saves-to-confirm-the-basic-fields), [E025](../games/harvest-moon-back-to-nature/evidence-log.md#e025-load-saves-with-an-edited-slot-record)).

Read the code that processes a record, not only the type that declares it, before you design test records. A type's field names and comments can miss what the code checks. Harvest Moon's cows and sheep share one record type, and the type gives each a kind, but the nightly update tells a sheep from a cow by flag bit 16. A sheep record written without that bit was updated as a cow's ([E028](../games/harvest-moon-back-to-nature/evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)). A type's comment can also call a field unused that the code reads: Harvest Moon's field tile type names byte 5 unused, while the night's code counts a crop's watered days in it ([E029](../games/harvest-moon-back-to-nature/evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).

Before each run, write down every value you expect and everything you will capture: the RAM to read, when to read it, and the screens to take. A run that only reads the value has to be repeated to see the screen that shows it: in E069, card D's ending ran once for its route and again for the mayor's words ([E069](../games/harvest-moon-back-to-nature/evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)).

When the game doesn't react as you expect, such as a door that doesn't open, read the code that checks it before you try more presses. Holding Left against Harvest Moon's farmhouse door for 120 frames did nothing; its zone's flag 0x1000 tells the game to wait for X from inside the doorway, and X opened it at once ([E043](../games/harvest-moon-back-to-nature/evidence-log.md#e043-read-the-areas-trigger-zones-from-ram-and-walk-recorded-routes)).

A screen can depend on how far the game has gone. Harvest Moon's refrigerator and cabinet exist only in the house at level 1, so their screens couldn't show an edited item until the edited save also raised the house level ([E026](../games/harvest-moon-back-to-nature/evidence-log.md#e026-load-saves-with-items-in-every-store)). Look up in the decompilation what makes a screen reachable, and set that in the same edited save.

To test an array, write a different value into its first element, an element on its second page or row, and its last element. One load then checks the record size, the order the screen shows the elements in, and the array's length: Harvest Moon's stores showed slots 0, 9, and 63 as the first slot of page 1, the second slot of page 2, and the last slot of page 8 ([E026](../games/harvest-moon-back-to-nature/evidence-log.md#e026-load-saves-with-items-in-every-store)).

A summary screen can confirm many fields in one load. Find in the decompilation every value that one screen draws, give each a distinct value in one edited save, and read the screen once. Harvest Moon's first farm status page and its earnings page confirmed the names, the power berries, the building levels, the recipe count, two estate flags, and three past seasons' ledgers from one save ([E030](../games/harvest-moon-back-to-nature/evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)).

When a save holds several records of one kind, test a different field in each record, and predict from the decompilation what the game does to each. One load and one night then test many fields, and no edit hides another's effect. Pick values whose effect shows in a field you can read in RAM: Harvest Moon's Chef, given Nappy's number, stood at Nappy's spot as soon as the house showed. A flag that makes the game skip a record gives you a control: the harvest sprite with bit 5 set kept every edited value through the night, so the other sprites' changes came from the game's update ([E041](../games/harvest-moon-back-to-nature/evidence-log.md#e041-load-a-save-with-the-harvest-sprites-other-fields-edited)).

A field that every save holds at the same value may be one the game writes, not one it reads. Edit it and read RAM a little after the load, then again later. Harvest Moon loaded an edited position, then moved the farmer to the bed within 1,200 frames, so the saved position is only where the night left him ([E030](../games/harvest-moon-back-to-nature/evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited)).

To find which bits of a flags field the game rebuilds on load, write a value that differs from the save's in every byte, such as 0xFF00FF00, and read RAM right after the load. Bits that return to what the game's other fields imply are rebuilt; bits that keep the written value are loaded. Harvest Moon's status flags read 0xFF7C4240: bits 0 to 22 rebuilt and bits 24 to 31 kept ([E044](../games/harvest-moon-back-to-nature/evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)).

To show that nothing gives a value a meaning, such as a flag, search for every way the game can name it, not only the decompilation's names. Search the code for calls whose argument is computed, such as a base plus an index, and read the data that the code interprets, such as event scripts and trigger tables on the disc: the decompilation gives their format, and a script that reads them all covers every use. Harvest Moon's code named about 150 of its 1,184 event flags; its event data named 392, among them two treasures' flags that the code computes from a base, and named none of 531 others ([E050](../games/harvest-moon-back-to-nature/evidence-log.md#e050-read-every-flag-that-the-discs-event-data-names-and-test-a-heart-event-and-the-treasures)).

A record you build by hand can stop the game: a stray dog written into Harvest Moon's farm actions left the load on "Now Loading". When a card with several edits stops loading, split the edits into one card each to find the cause, and record the hang as a result. To test what a live record does, let the game make it instead: set the condition it needs, such as the flag that brings stray dogs, and read the record in RAM. For the control, change the saved value in RAM and repeat the step, which saves a second card ([E052](../games/harvest-moon-back-to-nature/evidence-log.md#e052-load-saves-with-grazing-a-stray-dog-the-spawn-gate-and-the-regions-tail-edited)).

Before you choose what to measure, read how the code uses the value. Harvest Moon's move speeds sounded like how far a sprite walks each frame, but the game divides a frame count by them to time each step, so the step counter showed the change where the sprite's distance didn't. A field that the game sets and clears within one call never shows in a RAM read between frames: test it through what it causes, such as the milk that went to the sprite whose number the field held ([E053](../games/harvest-moon-back-to-nature/evidence-log.md#e053-load-saves-with-a-birth-an-egg-and-harvest-sprites-at-work-and-run-a-stray-dogs-countdown-out)).

When the game doesn't do what the decompilation's conditions promise, record the attempt and its conditions, and keep the field hypothesized; don't drop the test or guess why. Harvest Moon's Chef didn't get its one-time reward with every listed condition met, so the decompilation may read another field than the one you set. A slip during a test can still be a result: when the farmer gave Chef a branch by mistake, the loss of 45 confirmed the date's factor of five for a bad gift ([E054](../games/harvest-moon-back-to-nature/evidence-log.md#e054-give-harvest-sprites-gifts-on-and-off-their-date-and-follow-a-sprite-on-the-animal-job)).

Before you load edited cards, check what the card copies you already have can settle: in E070, one script compared the icon frames of all 118 saves on the card copies with the disc's icon file, and showed where the game takes them from before any emulator run ([E070](../games/harvest-moon-back-to-nature/evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)).

To test whether the game reads a field at all, fill it with values that would break the game if it did, such as RAM addresses that point nowhere, then load, play, and save again. If the game plays normally and the next save holds its usual values, the game doesn't read the field, and the save holds whatever the game writes there ([E033](../games/harvest-moon-back-to-nature/evidence-log.md#e033-load-a-save-with-its-unread-tables-junked)). Use junk that depends on its offset, so you can also search RAM after the load for a run of it: in E037, no 16-byte run of the padding's junk was anywhere in RAM, which showed that the load doesn't copy it ([E037](../games/harvest-moon-back-to-nature/evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)).

To test padding that the game may carry over, save over the same diary, not to an empty slot. The game can keep a record in RAM that it read from the card, and write it back: in E070, Harvest Moon's slot record in RAM is 0x3C bytes, and the 3 junk bytes past its fields survived a save over their diary, while the rest of the padding came back zero. A save to an empty slot would have shown zeros there ([E070](../games/harvest-moon-back-to-nature/evidence-log.md#e070-load-a-save-with-junk-in-its-title-frame-icons-and-slot-record-and-save-over-it)).

When a save holds a field twice, such as an ID in the save and a copy in a header, cross the copies to find which one the game reads. Make one save where the main copy matches and the other differs, and one the other way round. Before you test, list what each save on the card holds: the edited save is one of them. In E049, the animal exchange refused a diary whose image ID matched the game's although its slot record's didn't, and accepted one the other way round, so it reads the image's copy. A first refusal looked like a failure until the list showed that Diary 1 was the edited save itself ([E049](../games/harvest-moon-back-to-nature/evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited)).

To show that the game loads a word of flags, set a bit whose effect you can measure in RAM, and measure it against a control card over the same number of frames. In E049, Harvest Moon's fast-time debug bit made the clock run 129 game minutes in 600 frames, against 17 on a card without it ([E049](../games/harvest-moon-back-to-nature/evidence-log.md#e049-load-saves-with-the-state-head-the-table-addresses-and-the-unnamed-flags-edited)).

When the game rebuilds one field from another as it loads, a load is the whole test: one card for each combination of bits, read in RAM in the house, needs no play. In E060, four cards tested four of Harvest Moon's estate flag bits by the carpenter's orders that the load opened in the status flags. Before you plan to play until an event writes a bit, search the decompilation for every read of it. When nothing reads a bit, no edit shows an effect, and only the event that writes it can verify it; say so in the field's note instead of leaving it as untested ([E060](../games/harvest-moon-back-to-nature/evidence-log.md#e060-load-and-sleep-with-the-estate-flags-last-bits-and-the-notices-high-bytes-set)). Code that writes a bit can also be dead: when only a command of the event scripts reaches it, search the disc's scripts for that command and argument. In E065, no script ran the command that sets Harvest Moon's event bit 2, and the event the code ties to it, the power berry's delivery, left the bit clear ([E065](../games/harvest-moon-back-to-nature/evidence-log.md#e065-take-delivery-of-the-ordered-power-berry)).

A script that no trigger table names can still run, because another script can queue it. Before you call one unreachable, search the scripts for steps that queue its number. In E060, Harvest Moon's script 448 was in no trigger table, and in E066 the Summer festival's script queued it after the swimming race ([E066](../games/harvest-moon-back-to-nature/evidence-log.md#e066-win-the-summer-swimming-race)).

When a minigame of skill stands between you and the field you test, the minigame isn't the subject. Take a save state as it starts, win it with a RAM write, such as moving your racer to the finish, and record the write in the entry. Run the same state again with the field set beforehand as the control. In E066, three runs from one state of the swimming race gave both of the script's paths ([E066](../games/harvest-moon-back-to-nature/evidence-log.md#e066-win-the-summer-swimming-race)).

Take an emulator save state at each milestone of a long setup: when the farmer reaches the target area, when an event starts, and when a minigame begins. A retry then starts from the state in seconds, instead of from the card with every walk again. A save state isn't evidence, because it holds RAM that no save file holds: use it to repeat runs, and keep the card as the documented starting point. In E066, the walk to the beach took seven area changes and was repeated twice before the first state was taken ([E066](../games/harvest-moon-back-to-nature/evidence-log.md#e066-win-the-summer-swimming-race)).

Before you try to start an event, check every condition of its trigger in RAM, the weather among them: a dark screen at noon was rain, and no offering started the goddess's event until today's weather was set to sunny ([E063](../games/harvest-moon-back-to-nature/evidence-log.md#e063-make-offerings-at-the-goddesss-spring)).

To start an event that has a condition, build the condition into the card instead of playing toward it, and make a control card just short of it, such as one item fewer. In E062, 90 grown flowers on the field started Harvest Moon's flower event, and 89 started nothing, which shows the count is the condition. Pack every edited value at its field's size in the spec: the first card wrote the clock's hour and minute as single bytes into two 2-byte fields, the game read hour 2,572, and no event came ([E062](../games/harvest-moon-back-to-nature/evidence-log.md#e062-walk-out-of-the-house-at-noon-with-90-grown-flowers)).

When a field sits in a type that many records share, search the decompilation for every place that reads it before you plan the test. A search for `actor.date` showed that only the animals' code reads an actor's birthday, so junk in the harvest sprites' birthdays could test that the game ignores it. When the code writes a field only in some state, such as while a sprite shares the player's area, put the record into that state in RAM instead of playing until it happens ([E038](../games/harvest-moon-back-to-nature/evidence-log.md#e038-load-a-save-with-junk-in-the-harvest-sprites-kind-and-birthday)).

Junk in a field that the game uses as a table index can stop the game, and then the card tells you nothing about its other fields. Before you junk a block of fields, look in the decompilation for any that index a table or hold an address, and keep those at their saved values on the main card. If a card stops the game anyway, split its edits over smaller cards, by field group and by record, and load each one: in E039, four split cards found that the chicken's and dog's task number stopped the game, and a card with every other field marked then ran normally. Before you write a record array, take its record size from the spec, and read the first records back from RAM after the load. Harvest Moon's cooking records are 22 bytes, and a card written with a stride of 20 showed record 0 ending in record 1's dish ID. A field that picks an animation or an action can stop the game as an index does. Give it a value the game itself would write: a hoe's modifier other than its upgrade level stuck the farmer in the swing ([E042](../games/harvest-moon-back-to-nature/evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)). Give each record you test a place where the game runs it: an edited cow with area 0 kept every marker, because the game never ran it ([E039](../games/harvest-moon-back-to-nature/evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)).

A bad value can also leave the load unfinished while the emulator keeps counting frames, so a time limit on each step doesn't catch it. Treat a load that still shows its loading screen after a few thousand frames as stopped, and split the card. Put a field that picks an icon, a picture, or an animation on a card of its own: in E045, a card with the player's trails, place, shown item, and cue stayed on "Now Loading", and a card with the cue alone showed that the cue's icon caused it ([E045](../games/harvest-moon-back-to-nature/evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)).

To compare how a value draws, write it into RAM and make the game draw the screen again, for example by leaving and entering the area, instead of building a card for each value. In E037, writing a field row's growth flags and walking into the house and back showed each value's look from the same spot ([E037](../games/harvest-moon-back-to-nature/evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)).

When a person must read a value in the game, such as a heart color after a conversation, make two edited saves. Give each character a value in a different band, and give each character a different band on the second save. One visit then tests several bands, and seeing the same character on both saves shows that the value, not the character, sets what the screen shows ([E020](../games/harvest-moon-back-to-nature/evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).

When the game applies a rule at random, such as a nightly drop on a roll of 1 in 10, test it on many records at once and keep half of them as the control. Set the field that should block the rule on one half, and leave the other half as saved. One night then shows the effect without waiting for a single record's roll: in E046, two villagers without the talked-to-today bit lost friendship, and none of the 13 with it did ([E046](../games/harvest-moon-back-to-nature/evidence-log.md#e046-sleep-one-night-with-the-villagers-records-edited)).

When an edit should change something the next day, such as the weather, also sleep once without it. Save a state before bed, sleep with the edit, then load the state, write only that field back in RAM, and sleep again. Without the control, the outcome could come from the game's own roll: in E046, Popuri's birthday made a sunny day although the save forecast rain, and with her birthday written back, the same night brought rain ([E046](../games/harvest-moon-back-to-nature/evidence-log.md#e046-sleep-one-night-with-the-villagers-records-edited)). [Run faster and retry from a save state](tooling.md#run-faster-and-retry-from-a-save-state) gives the steps.

To test a threshold, make two edited saves: one with the value exactly at the threshold, and one with it one below. A result on the first and none on the second pins the threshold from both sides. Read each result against the value in the save the game makes afterward, not the value you wrote, because the game can change it first. In Harvest Moon, a villager's friendship can fall by 1 overnight before the game picks the New Year letters, so Saibara's 150 became 149 and sent no letter ([E027](../games/harvest-moon-back-to-nature/evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).

To check what the game writes back, save the edited game to an empty slot, not over the edited save. The card then holds both saves, and you can compare them. In E027, the edited save in Diary 1 and the game's save after the night in Diary 2 showed which friendship values fell and which letters the game queued ([E027](../games/harvest-moon-back-to-nature/evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).

To test fields that the game updates overnight, make two edited saves that differ only in the day's flags, such as fed or talked to today, and set the counters on both to values whose next-day result the code predicts. Sleep once on each and save to an empty slot. The two saves the game writes test every counter at once, and their differences show which flag drives each change, without visiting each animal. Keep each counter below any value where the code rolls a random result, such as an illness that can kill. In E028, one night on two cards confirmed the flags, counters, and birthdays of 12 edited animal records and the pond ([E028](../games/harvest-moon-back-to-nature/evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)).

Set every input of the night that the code reads, not only the fields you test. The weather matters in a farming game: Harvest Moon's starting save had rain for tomorrow, and a rainy morning waters the whole field, which would have hidden which crops dried overnight. Set tomorrow's weather in the edited save, and use it as the one difference between the two cards when you want to test it too ([E029](../games/harvest-moon-back-to-nature/evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).

When the game delays an effect by several days, you can bring it forward in RAM instead of playing through the days. Move only entries that the game itself created, such as letters already waiting in a queue, and record the shortcut in the evidence log. In E027, copying the waiting letters to the mailbox's queue let the farmer read in one morning the letters that would have arrived over four days ([E027](../games/harvest-moon-back-to-nature/evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).

To test many values on one screen, write each into RAM in turn instead of loading an edited save for each. Write the value, open the screen, and read it. In E035, writing three names at a time showed 55 character codes on three views of one status page, and writing a girl's affection before each talk tested both sides of six thresholds in one visit ([E035](../games/harvest-moon-back-to-nature/evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes)). To find where a character stands, search RAM for three 4-byte values near the player's own position: X, height, and Z.

To test a field's size, pick values whose low bytes give a different result under each shorter read. A value of 0x01000000 reads as 0 in 3 bytes, and 65,536 reads as 0 in 2 bytes, so the screen shows whether the game reads the top byte. A screen that caps what it shows, such as a counter that stops at 99,999, still tells you this, because a value read as 0 shows 0 instead of the cap ([E036](../games/harvest-moon-back-to-nature/evidence-log.md#e036-read-the-medals-the-shipped-value-and-the-past-ledgers-past-3-bytes)).

One night can test many fields when they don't touch each other. Make one card with every field set to give a result, and a second with each flipped to give none, and sleep each once. In E057, two nights tested a build's timer, a notice, the greenhouse's level, and the barn's feeding together. A later card that changes one more field can use those two cards as its control ([E057](../games/harvest-moon-back-to-nature/evidence-log.md#e057-sleep-with-a-build-due-a-notice-due-the-greenhouse-at-0-and-the-barns-bins-and-load-a-carpenter-order-and-the-estate-flags)).

When you can't find where something in the game is, such as a shipping bin, ask the user to walk there and stop, then read the position and facing from RAM. Your scripts can then go back to that spot on every card. In E058, the user found Harvest Moon's shipping bin in a minute, after screenshots of the farm hadn't shown it ([E058](../games/harvest-moon-back-to-nature/evidence-log.md#e058-ship-fish-grass-and-a-basket-at-the-shipping-bin-and-put-a-fish-in-the-pond)).

### 7. Write up

For each game, produce these outputs:

- A [Kaitai Struct](https://kaitai.io/) spec of the layout, so tools can generate parsers from it.
- A prose write-up of the layout, with each field's status.
- Tests that check the spec against synthetic bytes.

When a script applies many text edits to the write-up and the spec, have it check that every edit finds its text exactly once before it writes any file. A script that wrote each file as it went stopped on a field name that appears twice in the spec, after it had already changed half the files, and the rest had to be applied by hand ([E040](../games/harvest-moon-back-to-nature/evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited)). Anchor each edit on text around it that's unique, such as the field before it.

Give each field its status in the spec, with a `-status` key, as well as in the write-up, and change both together. Before you publish, run [`spec-coverage`](tooling.md#report-a-specs-coverage) on the spec. It lists any field without a status, and its counts show how much of the save is still unknown. Publish a version by changing its number everywhere it appears: the write-up's first line and Changes entry, each spec's title, the game README, and the project README's status. Change every spec's title, not only the one you edited most: the Harvest Moon chunk spec still said version 1 after changes for version 3. Also reread every summary of the work: the game README's summary and its range of experiments, and the write-up's introduction and its list of what isn't documented. For version 6 of Harvest Moon, the game README still listed experiments up to E042 and called most fields hypothesized, when 90.6 percent were verified. Check each claim in a summary against `spec-coverage`'s counts by region: a first draft said that every region had verified fields, and the two runs of estate records had none.

To write a version's Changes entry, list the experiments since the last version with [`evidence-log`](tooling.md#list-evidence-log-entries), and draft the entry from their conclusions rather than by opening each entry. Take the links from `evidence-log --links` instead of typing each anchor. For version 7 of Harvest Moon, the entry cited 23 experiments, and links built from the headings resolved on the first check. Then run the tests, which check every relative link and anchor.

## Reach late-game content without a full playthrough

Most of a save exists from the first day, so early-game experiments cover a lot. For later content, use these shortcuts:

- **Save states:** branch many experiments from one state without replaying. A DuckStation state also holds the whole of RAM, compressed with Zstandard, so you can compare states made earlier without opening the emulator ([E005](../games/suikoden/evidence-log.md#e005-compare-the-first-save-with-the-menus-and-the-earlier-save-states)).
- **State pointer:** when the code reaches the save's data through one pointer, list every offset that instructions use with it. For Suikoden, one search of a RAM dump gave about 50 offsets, among them the party's items, the settings, and the vault, before any test ([E015](../games/suikoden/evidence-log.md#e015-find-the-partys-items-the-settings-and-the-display-bytes-at-the-end)).
- **Event scripts:** read the game's scripts from the disc before you plan to play through the story. Find the code that sets a known flag in a RAM dump. If it reads the flag's number from a stream of bytes, it's a script command, and the scripts list every flag the story uses. Suikoden's flags work this way ([E010](../games/suikoden/evidence-log.md#e010-find-the-code-that-changes-flags-and-recruitment)).
- **Cheat codes:** jump forward by setting the year, affection, or money. The resulting state can be inconsistent, but it shows where a value is stored.
- **Edited saves:** set flags directly, without reaching the event.
- **Rollovers:** to test what happens when a season or year changes, write the last day of the period into the clock in RAM, then sleep and save. Harvest Moon cleared its first-year flag this way, without a year of play ([E022](../games/harvest-moon-back-to-nature/evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500)).
- **Weekdays:** to reach a weekday, edit only the weekday in the clock and sleep. The night adds 1 to it without checking the date: Harvest Moon's Thursday save, with its weekday set to Friday, woke on Saturday the 6th ([E048](../games/harvest-moon-back-to-nature/evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday)).
- **Slow rules:** before you call a rule too slow to test, check whether the save holds its inputs. A chicken's egg depends on its affection, which takes weeks to raise, but an edited save set the affection, and one night laid each kind of egg. Setting the season in the save, with its season flags, tested what each season shows ([E051](../games/harvest-moon-back-to-nature/evidence-log.md#e051-load-saves-with-eggs-the-basket-and-the-ball-placed-in-the-coop)).
- **Queued events:** when the save holds the game's queue of events waiting to run, an edited queue starts an event's script without its trigger. Harvest Moon ran the traveling salesman's offer in the house at load from a request for event 287, though its trigger fires only on the farm. A third argument of 1 kept the event's done flag clear, so the same card could replay it ([E068](../games/harvest-moon-back-to-nature/evidence-log.md#e068-load-event-requests-in-each-state-test-day-value-2-at-the-salesmans-offer-and-hold-a-past-wedding)).
- **Saves shared online:** show what a late-game save looks like. Treat them as untrusted files, and never commit them.

Event flags are the hardest part: scattered bits with no obvious values. Trigger each event in a controlled pair when you can. Otherwise, switch unknown bits on in an edited save and check what changes in the game. Expect event flags to stay partly unknown, and mark them so.

Look in the decompilation for a rule that maps events to flags, such as one done flag for each event. With it, read the flags in RAM while an event plays to find its flag, and clear that flag in RAM to replay the event. When an event doesn't play, rule out its time window before you credit a flag: clear the flag in RAM and try again at the same time of day. Harvest Moon's Poultry Farm event didn't play with its done flag set, and played again 10 minutes later once the flag was cleared in RAM ([E034](../games/harvest-moon-back-to-nature/evidence-log.md#e034-clear-and-set-the-done-flags-of-events)).

## Evidence log format

Each game's `evidence-log.md` has one entry per experiment. Each entry records:

- An ID, such as `E001`, that the spec and write-up cite.
- The date.
- The starting point: which save or save state.
- The single change made in the game, or the bytes edited.
- The bytes that changed, with offsets and old and new values. Make each count of changed bytes with the [`compare-saves` script](tooling.md#compare-two-saves), not by hand, and say which offsets it covers. A count taken over only part of a range is easy to misreport as the whole.
- The conclusion, and the field status it supports. Start each `(status: ...)` note with the status, verified, hypothesized, or unknown, and put any reason after it, as in `(status: verified, for one roll)`. [`evidence-log`](tooling.md#list-evidence-log-entries) lists every one of those three words that a note holds, so word the reason without them, or its summary gives a status that the entry doesn't, and a status in other words, such as "confirmed", is left out.

Save files stay out of the repository. The log describes them well enough for someone else to repeat the experiment with their own copy of the game.

## Common pitfalls

- **Building cards for what a saved card already shows.** Before you build cards for a question, check the card copies you already have. In E071, card copy 031 already held the answer: E040's night had kept the three junk farm actions with flag bit 17, byte for byte, and cleared the other three ([E071](../games/harvest-moon-back-to-nature/evidence-log.md#e071-load-saves-with-a-held-farm-action-and-with-animal-flag-bits-set)).
- **Planning an experiment for a field already verified.** Before you plan, compare the spec's statuses with the write-up's: in E072, three player fields were verified in the write-up by E067, and only the spec still called them hypothesized ([E072](../games/harvest-moon-back-to-nature/evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table)).
- **Adding up a field's RAM address by hand.** When a script needs a field's address, look it up from the spec with `card-fields`' `load_spec` and `ram_address`, as `route animal` does. In [E072](../games/harvest-moon-back-to-nature/evidence-log.md#e072-hold-the-players-wedding-ride-a-cow-and-load-junk-in-the-position-and-the-runs-table), a hand-written script added the cow record's offsets itself, where one wrong term would have read another field.
- **Trusting remembered offsets.** AI models can state offsets from training data that are wrong or belong to another version. Every field needs evidence from this project's own experiments.
- **Mixing versions.** Regional releases and re-releases can use different layouts. Record which version each experiment used.
- **Changing two things at once.** Sleeping in a farming game advances the date, the weather, growth, and more. Compare against a save that made the same transition without your change.
- **Reading every card file change as a new save.** One save can reach the card file in more than one write, minutes apart. When the card changes unexpectedly, compare it with the previous copy before deciding what happened.
- **Analyzing before you know the order of events.** Before you interpret a set of saves and dumps, list every in-game action in order: loads, saves, purchases, and day changes. A result read against the wrong order leads to a wrong conclusion.
- **Reading offsets by eye.** Counting bytes in a hex dump goes wrong easily: a value read as offset 0x234 was at 0x238. Find an offset with a script, and check every hypothesis by computing it from the save. The same goes for offsets you work out: in a table of 13 save offsets converted by hand, 12 were wrong until a script computed them. Paste offsets from a script's output. Before you publish a write-up, have a script check every offset pair in it: the Harvest Moon write-up had two save offsets typed by hand, and both were wrong.
- **Calling a missing change a failure too soon.** When an expected change doesn't happen, read the code's early exits before you conclude anything, then test the case they allow. Harvest Moon's Saturday TV offers didn't advance in the first house, because the code skips its four scenes; in the house at level 1, they advanced ([E048](../games/harvest-moon-back-to-nature/evidence-log.md#e048-sleep-one-night-as-a-married-farmer-and-watch-tv-on-saturday)).
- **Trusting a decompilation's names.** A name describes what the decompiler's author guessed, not what the field does in the game. Harvest Moon's "ending tracks" are the library's bookshelves: the zones of kind 35 that call the tracks' code all sit in the library. Before you design an experiment, find where the game reads the field, such as the zone kinds in the disc's area data, and test it there ([E069](../games/harvest-moon-back-to-nature/evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)).
- **Predicting a branch from part of its inputs.** Before you predict which branch a rule takes, read every input of every condition in the base save, and look for values exactly on a threshold. In E069, the ending's route read 13, not the 12 expected, because two villagers' friendship was exactly 50 and the rule tests under 50 ([E069](../games/harvest-moon-back-to-nature/evidence-log.md#e069-choose-the-wifes-name-for-the-player-read-the-librarys-shelves-load-toy-markers-and-reach-the-ending)).
- **Trusting an edited value after the load.** A game can rewrite a field as it loads a save, from another field. Harvest Moon set a chicken's kind from its age, so an edited chicken of 5 days loaded as a chick. Read the record in RAM after the load, and compare your results with that, not with what you wrote ([E028](../games/harvest-moon-back-to-nature/evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)).
- **Reading a card change at boot as a save.** Booting a game can change the card file outside its save: booting Harvest Moon rewrote card offsets 0x1F80 to 0x1FFF, the last directory frame, outside the save. `watch-cards` skips a change to that frame alone, but another tool may not, so compare the save itself, not the whole card.
