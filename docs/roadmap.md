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

- [ ] Find what sets the 41 flags that nothing was found to set, or show that nothing does, and make the programs set the 40 that only their code was read for. Playing each program from its place in the castle would show it.
- [ ] Set the last three flags of [Event flags](../games/suikoden-ii/event-flags.md) that scripts set and no run has: 0x216E bit 3 (`VG03:0:31`), 0x2164 bit 4 (`VE08:3:10`), and 0x210A bit 2 (`VD07:0:23`). An edited save doesn't get through the battle in their scenes ([E034](../games/suikoden-ii/evidence-log.md#e034-run-the-last-scenes-that-scripts-set-flags-in)). They need play from an earlier save, or the code that starts the battle read.
- [ ] Read how the world map of Suikoden II loads an area, and find whether it leads to `VJ18` or `VJ20` to `VJ24`. If nothing does, no real save has the flags of those areas ([E034](../games/suikoden-ii/evidence-log.md#e034-run-the-last-scenes-that-scripts-set-flags-in)).
- [ ] Compare another release, such as SLPM-86168 or SLES-02442. This needs a disc of that release.

## Later candidates

See [Candidate games](candidate-games.md).
