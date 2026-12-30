# Roadmap

This page lists the planned work, in order. When an item is done, check it off and move it to [Finished items](roadmap-done.md), under the same heading.

## Scripts

- [ ] Turn the scratch helpers of Suikoden II's work that ran most into scripts with tests, or options of the scripts that exist: join screenshots into one sheet by name (`mont.py`, about 250 calls, which `contact_sheet` in `retrosave.screen` can do), and print a window of a disassembly compactly (`win.py`, about 190). Check first whether `run-saves` already replaces `farm.py`, about 250 calls. The [process review](process-review.md#reviews) of 2026-12-30 counted them.

## Harvest Moon: Back to Nature, complete map

The goal is a map of every byte of the save, so that any tool can use it, not only a save editor. Complete means that every byte has a status, verified, hypothesized, or unknown, and that each unknown byte says what was tried. The map isn't complete while a hypothesized field could still be verified: each field that stays hypothesized gives the reason no experiment can settle it. Some event flags may stay unknown, as [the methodology](methodology.md#reach-late-game-content-without-a-full-playthrough) expects.

Verify the remaining hypothesized fields one experiment at a time, in the items below. Force each state in RAM where playing to it would take too long, and record a reason for any field left hypothesized.

Find what the event flags mean, and verify every hypothesized field that an experiment can settle, in the items below. Run [`spec-coverage`](tooling-docs.md#report-a-specs-coverage) after each item, and record the new counts.

- [ ] Compare the two European releases, SLES-02781 and its Rev 1, and the North American trade demo, SLUS-81115, with the documented ones, and record how their layouts differ. This needs a disc of each release, and none was available on 2026-12-28. [Versions](../games/harvest-moon-back-to-nature/README.md#versions) gives their checksums.
- [ ] Go through the lines that [`finish-check`](tooling-docs.md#check-whether-a-game-is-finished) lists as untested, such as the young cow's threshold and a fed chicken's gain. Test those that an experiment can settle, and give the others their reason.

## Suikoden

The goal is the same as Harvest Moon's: a map of every byte of the save. [When a game is finished](working-on-a-game.md#when-a-game-is-finished) says what that takes.

- [ ] Test the gains of the growth values 1 to 7, and of all nine at levels 20 to 59 and from 60 on. The table in [Growth](../games/suikoden/save-layout.md#growth) was read from the code, and only 0 and 8 were measured, at level 2 ([E028](../games/suikoden/evidence-log.md#e028-test-the-rest-of-the-character-record)). Edited records and E028's fight can show them. Then record the [full check](working-on-a-game.md#when-a-game-is-finished).

## Suikoden II

The goal is the same as Harvest Moon's: a map of every byte of the save. [When a game is finished](working-on-a-game.md#when-a-game-is-finished) says what that takes.

- [ ] Make the last flags of [Event flags](../games/suikoden-ii/event-flags.md) go on in the game that no run has set: 0x210A bit 2 (`VD07:0:23`), 0x216E bit 3 (`VG03:0:31`), and those that [Flags that programs set](../games/suikoden-ii/event-flags.md#flags-that-programs-set) marks *Read: verified*, *Hypothesized*, or *Unknown*. [E035](../games/suikoden-ii/evidence-log.md#e035-find-what-sets-the-rest-of-the-event-flags-and-run-the-programs) says where each run stopped. They need play from an earlier save, or a closer look at the scene.
- [ ] Compare another release, such as SLPM-86168 or SLES-02442. This needs a disc of that release.

## Later candidates

See [Candidate games](candidate-games.md).
