# Roadmap

This page lists the planned work, in order. When an item is done, check it off and move it to [Finished items](roadmap-done.md), under the same heading.

## Scripts

Nothing is open.

## Harvest Moon: Back to Nature, complete map

The goal is a map of every byte of the save, so that any tool can use it, not only a save editor. Complete means that every byte has a status, verified, hypothesized, or unknown, and that each unknown byte says what was tried. The map isn't complete while a hypothesized field could still be verified: each field that stays hypothesized gives the reason no experiment can settle it. Some event flags may stay unknown, as [the methodology](methodology.md#reach-late-game-content-without-a-full-playthrough) expects.

Verify the remaining hypothesized fields one experiment at a time, in the items below. Force each state in RAM where playing to it would take too long, and record a reason for any field left hypothesized.

Find what the event flags mean, and verify every hypothesized field that an experiment can settle, in the items below. Run [`spec-coverage`](tooling-docs.md#report-a-specs-coverage) after each item, and record the new counts.

- [ ] Compare the two European releases, SLES-02781 and its Rev 1, and the North American trade demo, SLUS-81115, with the documented ones, and record how their layouts differ. This needs a disc of each release, and none was available on 2026-12-28. [Versions](../games/harvest-moon-back-to-nature/README.md#versions) gives their checksums.
- [ ] Go through the lines that [`finish-check`](tooling-docs.md#check-whether-a-game-is-finished) lists as untested, such as the young cow's threshold and a fed chicken's gain. Test those that an experiment can settle, and give the others their reason.

## Suikoden

The goal is the same as Harvest Moon's: a map of every byte of the save. [When a game is finished](working-on-a-game.md#when-a-game-is-finished) says what that takes.

The full check of 2027-01-02 found these gaps:

- [ ] Settle item 0xB3: whether the vault counts it at 0x3C7, which the layout calls unused, and add it to the item list.
- [ ] Compare the lists of [characters](../games/suikoden/save-layout.md#characters) and items with the game's own name tables, and list the weapon types and rune IDs.
- [ ] Test condition bits 4 to 15 in the menu, on the world map, and in a fight.
- [ ] Try to take a character of the must-stay list out of the party.
- [ ] Test the limits that were only read from code: an eighth party item, a gain of exactly 5,000 potch for 0x4B6 bit 6 and 0x4D6 bit 1, the card game's three other tables for 0x4B7 bit 6, and recruits 0x6C and 0x6D in the count for the castle's level.
- [ ] Correct the wording that the check found wrong, in the write-up, the spec, and the event flags.

## Suikoden II

The goal is the same as Harvest Moon's: a map of every byte of the save. [When a game is finished](working-on-a-game.md#when-a-game-is-finished) says what that takes.

- [ ] Make the last flags of [Event flags](../games/suikoden-ii/event-flags.md) go on in the game that no run has set: 0x210A bit 2 (`VD07:0:23`), 0x216E bit 3 (`VG03:0:31`), and those that [Flags that programs set](../games/suikoden-ii/event-flags.md#flags-that-programs-set) marks *Read: verified*, *Hypothesized*, or *Unknown*. [E035](../games/suikoden-ii/evidence-log.md#e035-find-what-sets-the-rest-of-the-event-flags-and-run-the-programs) says where each run stopped. They need play from an earlier save, or a closer look at the scene. On hold by decision on 2026-12-30, after several passes: the flags stay open, and the work waits for a request or a save that reaches one of these scenes.
- [ ] Compare another release, such as SLPM-86168 or SLES-02442. This needs a disc of that release.

## Later candidates

See [Candidate games](candidate-games.md).
