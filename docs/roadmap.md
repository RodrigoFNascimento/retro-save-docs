# Roadmap

This page lists the planned work, in order. Check an item off when it's done.

## Project setup

- [x] Write the project documentation: purpose, method, emulator setup, and data policy.
- [x] Choose the language and tools for the project's scripts, and record the choice in [Tooling](tooling.md).

## Local setup

- [x] Install DuckStation as a portable install in `local/emulators/`, and resolve the `TODO(verify)` items in [Emulator setup](emulator-setup.md).
- [x] Make a test save, and confirm that the game's card file appears where [Emulator setup](emulator-setup.md) says it does.

## Scripts

- [x] Write a script that extracts a single save from a PlayStation memory card image.
- [x] Write a script that compares two saves and lists the changed bytes.
- [x] Write a script that watches DuckStation's `memcards` folder, copies the card after each save, and records a label. Copy the card on every change, because one save can reach the file in more than one write.
- [x] Set up Kaitai Struct specs and tests on synthetic bytes.
- [x] Write a script that identifies a disc image: report its size, sector format, checksums, and the serial that its `SYSTEM.CNF` boots, for matching against Redump.
- [x] Write scripts that drive PCSX-Redux and find values from RAM snapshots: a Lua control script with fixed web endpoints for button presses and frame counts, a tool that snapshots RAM over DuckStation's GDB server or PCSX-Redux's web server, a tool that narrows the addresses that follow a series of in-game changes, and a script that steers a character to a position read from RAM.
- [x] Make driving PCSX-Redux faster: walk a character in the Lua control script, holding the D-pad, and Circle to run on long stretches, until its position reaches the target, checked each frame; read single values from RAM instead of all of it; save a state after each card loads, to retry from it after a freeze; and run the emulator faster than real time during long waits, if its Lua interface allows. Lua can't change the speed, so `pcsx.json` sets it for the whole session ([Tooling](tooling.md#run-faster-and-retry-from-a-save-state)).
- [x] Record routes: log a character's position while a person walks it somewhere, store each route as named waypoints in a file, and walk a named route with the new walking script. Read the current area's trigger zones, room bounds, and furniture from RAM, where the game copies them when the area loads, and list each zone's box, kind, and the facing it needs, so that a route can end at a door, a stove, or a diary without a search. The area's block holds the zones and the camera's clamp, but no walls or furniture, so routes keep their waypoints ([`route`](tooling.md#record-and-walk-routes), [E043](../games/harvest-moon-back-to-nature/evidence-log.md#e043-read-the-areas-trigger-zones-from-ram-and-walk-recorded-routes)).

## Harvest Moon: Back to Nature

- [x] Identify the release: record the disc serial and the disc image's checksum, and match them against a disc database such as [Redump](http://redump.org/).
- [x] Collect existing knowledge: cheat codes, guides, and related memory maps.
- [x] Isolate the save on the memory card and record its size.
- [x] Match the game's memory to the save.
- [x] Find and document the checksum.
- [x] Document the basic fields: money, date, tools, livestock, shipping, and affection.
- [x] Confirm by editing a save the basic fields that the game shows on screen: the date, money, feed, shipped counts, earnings, tool skill, and the dog's and harvest sprites' hearts.
- [x] Confirm the remaining basic fields by editing a save: medals, the girls' affection, the horse, and cows and sheep ([E016](../games/harvest-moon-back-to-nature/evidence-log.md#e016-load-an-edited-save-to-test-tool-upgrades), [E018](../games/harvest-moon-back-to-nature/evidence-log.md#e018-load-an-edited-save-with-a-second-chicken), [E019](../games/harvest-moon-back-to-nature/evidence-log.md#e019-load-an-edited-save-with-a-cow-a-sheep-and-a-horse), [E020](../games/harvest-moon-back-to-nature/evidence-log.md#e020-talk-to-the-girls-and-read-the-medals-on-edited-saves)).
- [x] Publish version 1 of the spec and write-up ([Save layout](../games/harvest-moon-back-to-nature/save-layout.md)).
- [x] Document event flags, marking each one verified or hypothesized ([Event flags](../games/harvest-moon-back-to-nature/save-layout.md#event-flags), [E021](../games/harvest-moon-back-to-nature/evidence-log.md#e021-read-the-event-flags-of-every-save-so-far), [E022](../games/harvest-moon-back-to-nature/evidence-log.md#e022-sleep-into-a-new-year-with-affection-near-1500)).

## Harvest Moon: Back to Nature, complete map

The goal is a map of every byte of the save, so that any tool can use it, not only a save editor. Complete means that every byte has a status, verified, hypothesized, or unknown, and that each unknown byte says what was tried. Some event flags may stay unknown, as [the methodology](methodology.md#reach-late-game-content-without-a-full-playthrough) expects.

- [x] Write a script that reports the coverage of the save image spec: how many bytes are verified, hypothesized, unknown, or not described at all, region by region ([`spec-coverage`](tooling.md#report-a-specs-coverage)).
- [x] Read the decompilation's save code and data structures for every region of the save image, and record a hypothesized layout for each region marked unknown ([Save image](../games/harvest-moon-back-to-nature/save-layout.md#save-image), [E023](../games/harvest-moon-back-to-nature/evidence-log.md#e023-check-the-decompilations-save-layout-against-the-saves-so-far)).
- [x] Explain the bytes outside the save image: the slot record's other bytes, byte 0x03 of the title frame, and save offset 0x7FFE. Find out whether the 0x190C bytes from image offset 0x6378 are ever nonzero ([Slot record](../games/harvest-moon-back-to-nature/save-layout.md#slot-record), [E024](../games/harvest-moon-back-to-nature/evidence-log.md#e024-read-the-title-frame-and-slot-record-of-every-save), [E025](../games/harvest-moon-back-to-nature/evidence-log.md#e025-load-saves-with-an-edited-slot-record)).
- [x] Document the items: the rucksack, the storage boxes, the fridge, the toolbox's size, the other 4 bytes of the stored item record, and the item IDs other than the farm tools ([Stored item](../games/harvest-moon-back-to-nature/save-layout.md#stored-item), [E026](../games/harvest-moon-back-to-nature/evidence-log.md#e026-load-saves-with-items-in-every-store)).
- [x] Document the villagers: the index of each of the 37 records, and every field of the villager record ([Villagers](../games/harvest-moon-back-to-nature/save-layout.md#villagers), [E027](../games/harvest-moon-back-to-nature/evidence-log.md#e027-sleep-into-a-new-year-with-friendship-at-the-letters-thresholds)).
- [x] Document the animals: every field of the animal records, the dog, the pond, image offsets 0x18D8 to 0x1F33, and the animal kinds not yet confirmed ([Animals](../games/harvest-moon-back-to-nature/save-layout.md#animals), [Animal flags](../games/harvest-moon-back-to-nature/save-layout.md#animal-flags), [E028](../games/harvest-moon-back-to-nature/evidence-log.md#e028-sleep-one-night-with-animals-whose-every-counter-is-set)).
- [x] Document the field tiles: crops, growth, watering, and what each tile holds ([Field and greenhouse tiles](../games/harvest-moon-back-to-nature/save-layout.md#field-and-greenhouse-tiles), [E029](../games/harvest-moon-back-to-nature/evidence-log.md#e029-sleep-one-night-on-a-field-of-test-tiles)).
- [x] Document the rest of the clock and farm region and the player region, among them the farmer's facing and what the saved position means ([Clock and farm](../games/harvest-moon-back-to-nature/save-layout.md#clock-and-farm), [Player](../games/harvest-moon-back-to-nature/save-layout.md#player), [E030](../games/harvest-moon-back-to-nature/evidence-log.md#e030-load-a-save-with-the-status-pages-fields-the-clock-and-the-position-edited), [E031](../games/harvest-moon-back-to-nature/evidence-log.md#e031-load-a-larger-house-without-its-flag-and-fill-a-coop-feed-bin)).
- [x] Document the remaining regions: weather and options, days, requests, family, ending, and the regions at image offsets 0x213A, 0x213C, 0x222C, 0x225C, 0x5784, 0x594C, and 0x6308 ([Weather, options, and weddings](../games/harvest-moon-back-to-nature/save-layout.md#weather-options-and-weddings), [Day counters](../games/harvest-moon-back-to-nature/save-layout.md#day-counters), [Family and ending](../games/harvest-moon-back-to-nature/save-layout.md#family-and-ending), [Requests and the sky](../games/harvest-moon-back-to-nature/save-layout.md#requests-and-the-sky), [Unread tables](../games/harvest-moon-back-to-nature/save-layout.md#unread-tables), [E032](../games/harvest-moon-back-to-nature/evidence-log.md#e032-load-a-save-with-the-options-a-wife-and-a-child-edited-and-test-the-day-counters), [E033](../games/harvest-moon-back-to-nature/evidence-log.md#e033-load-a-save-with-its-unread-tables-junked)).
- [x] Document every event flag, among them the heart events, marking each one verified, hypothesized, or unknown ([Event flags](../games/harvest-moon-back-to-nature/save-layout.md#event-flags), [E034](../games/harvest-moon-back-to-nature/evidence-log.md#e034-clear-and-set-the-done-flags-of-events)).
- [x] Settle the sizes and ranges left hypothesized: the medals, earnings, expenses, hearts, the affection thresholds, and the name characters other than letters. The medals' size is still open, in the next item ([E035](../games/harvest-moon-back-to-nature/evidence-log.md#e035-test-the-sizes-the-affection-thresholds-and-the-name-codes)).
- [x] Settle the medals' size at the horse race, and the sizes of today's shipped value and the past seasons' ledgers ([E036](../games/harvest-moon-back-to-nature/evidence-log.md#e036-read-the-medals-the-shipped-value-and-the-past-ledgers-past-3-bytes)).
- [x] Publish version 3 of the spec and write-up, with every byte of the save described ([Save layout](../games/harvest-moon-back-to-nature/save-layout.md)).
- [x] Verify the large hypothesized regions that one experiment can settle: the padding, the harvest sprites' records, and the field tiles. Publish the result as version 4. The sprites' kind and birthday stay open, in the next item ([E037](../games/harvest-moon-back-to-nature/evidence-log.md#e037-load-saves-with-junk-padding-edited-harvest-sprites-and-grass-shapes)).
- [x] Verify the harvest sprites' kind and birthday, so that their records count by their own fields, and publish the result as version 5 ([E038](../games/harvest-moon-back-to-nature/evidence-log.md#e038-load-a-save-with-junk-in-the-harvest-sprites-kind-and-birthday)).
- [x] Junk-test the live state that the save copies from RAM: the animals' and the harvest sprites' positions, speeds, destinations, tasks, timers, and animation blocks. Record for each field whether the game restores it on load, rebuilds it, or ignores it ([Live state](../games/harvest-moon-back-to-nature/save-layout.md#live-state), [E039](../games/harvest-moon-back-to-nature/evidence-log.md#e039-load-saves-with-markers-in-the-animals-and-harvest-sprites-live-state)).
Verify the remaining hypothesized fields one experiment at a time, in the items below. Force each state in RAM where playing to it would take too long, and record a reason for any field left hypothesized.

- [x] Verify the rest of the animal records: the dog's kind and name, the birthday's season and weekday, the place, the chickens' grazing time and days sick, the cows' graze count and tending sprite, and what the game does with the farm actions and the extra chickens ([E040](../games/harvest-moon-back-to-nature/evidence-log.md#e040-load-a-save-with-the-animals-other-fields-edited)). The grazing counts, the tending sprite, the place's first value, and an active farm action stay hypothesized, with their reasons in the spec.
- [x] Verify the rest of the harvest sprites' records: their number, skills, carried item and its sprite, flags, target animal, idle count, and saved task ([E041](../games/harvest-moon-back-to-nature/evidence-log.md#e041-load-a-save-with-the-harvest-sprites-other-fields-edited)). The date at byte 0xC4 stays hypothesized, with its reason in the spec.
- [x] Verify the stored items' modifier and count, and the cooking records ([E042](../games/harvest-moon-back-to-nature/evidence-log.md#e042-cook-from-edited-records-and-use-tools-with-an-edited-modifier-and-count)). A gift's modifier, the cooking records' option bits 3 to 11, and how cooking anew compares a dish's value stay hypothesized, with their reasons in the spec.
- [x] Verify the rest of the clock and farm region: the elapsed time, the entry step and its arguments, the estate's counters, timers, and flags, the message queues, the shipping basket, the barn's feed bins, and the status flags ([Clock and farm](../games/harvest-moon-back-to-nature/save-layout.md#clock-and-farm), [E044](../games/harvest-moon-back-to-nature/evidence-log.md#e044-load-a-save-with-the-clock-and-estates-other-fields-edited)). The build timer, the carpenter order, the fish count, the four extra shipped counts, the notices, the event bits, the estate flags' untested bits, the basket, and the barn's feeding stay hypothesized, with their reasons in the spec.
- [x] Verify the player's fields that no screen shows ([Player](../games/harvest-moon-back-to-nature/save-layout.md#player), [E045](../games/harvest-moon-back-to-nature/evidence-log.md#e045-load-saves-with-the-players-hidden-fields-edited)). The item slots, the mode, the script fields, the cow reins, the velocity, and the sprites weren't edited, and the countdown, the facing index, happiness, and five of the day counts were only kept through a night; their reasons are in the spec.
- [x] Verify the villagers' records: the birthdays, affection, flags, place flags, and schedule step ([Villager record](../games/harvest-moon-back-to-nature/save-layout.md#villager-record), [E046](../games/harvest-moon-back-to-nature/evidence-log.md#e046-sleep-one-night-with-the-villagers-records-edited)). The birthdays other than Popuri's, which only event scripts read, and the flag and place flag bits that weren't tested stay hypothesized, with their reasons in the spec.
- [ ] Verify the requests, the second bank of day counters, the unused options, the rival weddings, and the sky's tint.
- [ ] Verify the family's and the ending's fields.
- [ ] Verify the state head, the table addresses that the game reads, and the event flags without a meaning.
- [ ] Publish version 6 of the spec and write-up.
- [ ] Compare other releases of the game, if you have their discs, and record how their layouts differ.

## Later candidates

See [Candidate games](candidate-games.md).
