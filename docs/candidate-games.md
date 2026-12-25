# Candidate games

This page lists games that could be documented after the first one. A search on 2026-12-05 found no public save layout for any of them. A second search on 2026-12-25 found partial save offsets for five of them, listed under [Partly mapped elsewhere](#partly-mapped-elsewhere). For the rest, no layout turned up, which doesn't mean that none exists: check again before starting a game, and include Japanese titles in the search.

## Shortlist

The following games are shortlisted because a maintainer has played them or plans to:

| Game | Platform | Notes |
| --- | --- | --- |
| Harvest Moon: Back to Nature | PlayStation | The first game. Played by a maintainer. |
| Suikoden II | PlayStation | Played by a maintainer. Imports Suikoden saves, and Suikoden III imports its saves, so a layout helps players move saves between games. A completion tracker could follow the 108 Stars of Destiny. [Partly mapped](#partly-mapped-elsewhere). |
| Suikoden | PlayStation | Planned to be played in the remaster collection, whose save format differs from the original. [Partly mapped](#partly-mapped-elsewhere). |
| Wild Arms | PlayStation | Planned to be played. Translation tools exist for its text. [Partly mapped](#partly-mapped-elsewhere). |
| Harvest Moon: Friends of Mineral Town | Game Boy Advance | A remake of Back to Nature. Data Crystal has a partial memory map, but no save layout. |

## Partly mapped elsewhere

The following games have published save offsets, but no complete layout turned up. They are still worth documenting. Treat the offsets as hypotheses to test: no release name or test method turned up in the parts of the threads that were read.

| Game | Platform | What exists |
| --- | --- | --- |
| Suikoden | PlayStation | A [Japanese thread](https://web.save-editor.com/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=1295) lists memory card offsets for money, recruited characters, items, and the main stats of 78 characters. It says that the save has a checksum, but not how to compute it. No map of the event or treasure flags turned up. |
| Suikoden II | PlayStation | A [Japanese thread](https://emu.web-g-p.com/info/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=2103) lists offsets for money, play time, party, items, and stats, and says that the save has no checksum. GameFAQs has a [save hacking guide](https://gamefaqs.gamespot.com/ps/198844-suikoden-ii/faqs/7234), seen only in search results because the site blocked the visit. |
| Wild Arms | PlayStation | A [Japanese thread](https://web.save-editor.com/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=2009) lists offsets for money, items, and magic, with attachments for stats and other data. It says that the save has no checksum. |
| Legend of Legaia | PlayStation | A [Japanese thread](https://web.save-editor.com/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=1949) lists offsets for money, coins, and items, with attachments for stats and other data. It says that the save has a checksum. |
| Monster Rancher 2 | PlayStation | A [Japanese thread](https://web.save-editor.com/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=1913) lists offsets for the name, money, records, cards, and items, with attachments for stats and other data. It says that the save has a checksum. |

For Suikoden, a speedrunning tool, [Suikoden-Bizhawk-HUD](https://github.com/ak505188/Suikoden-Bizhawk-HUD/tree/f1d93051ee6084a293b969781cf22e6edf0efa66), also lists RAM addresses. Its 78 character records and the start of its recruitment states sit at one constant distance from the thread's card offsets, which suggests that the save copies that part of RAM unchanged. No experiment has tested this yet.

Before you start Suikoden, open this [Suikosource thread](https://suikosource.com/phpBB3/viewtopic.php?t=15354&start=15) in a browser. A search summary says that a poster there is mapping the original game's event and treasure flags, but the site blocked automated access, so this is unconfirmed.

## Other games with no layout found

The following games had no save layout in the 2026-12-05 search. The second search didn't look for them:

- Legaia 2: Duel Saga (PlayStation 2)
- Mega Man Battle Network series (Game Boy Advance), which has editors for some versions only
- Digimon World (PlayStation)
- Dark Cloud 2 (PlayStation 2)
- Skies of Arcadia Legends (GameCube)
- Shadow Hearts: Covenant (PlayStation 2)
- Brigandine: The Legend of Forsena (PlayStation)
- Azure Dreams (PlayStation)

## Already covered elsewhere

The following games already have a layout or an editor. Contribute to those projects instead of starting over:

| Game | Platform | What exists |
| --- | --- | --- |
| Final Fantasy VII | PlayStation, PC | A field-by-field save map in [Black Chocobo](https://sourceforge.net/p/blackchocobo/wiki/Savemap). |
| Dragon Warrior Monsters | Game Boy Color | About 75% of the save decoded, with the checksum, in [DWM RE](https://jbperr.github.io/DWM_RE/). |
| Chrono Cross | PlayStation, PC | An editor for the PC release, whose offsets partly differ from the PlayStation version, announced in a [Steam thread](https://steamcommunity.com/app/1133760/discussions/0/3808407060888556424). |
| Final Fantasy IX | PlayStation | A save library, [ff9SaveLib](https://pkg.go.dev/github.com/euanfh/ff9SaveLib). |
| Breath of Fire III and IV | PlayStation | Web save editors, such as the [Breath of Fire III save editor](https://glitch-in-the-herring.github.io/bof3-save-editor/info.html). |
| The Legend of Dragoon | PlayStation | A [MemcardRex plugin](https://github.com/greenbrettmichael/memcardrex-plugins-LODEdit) and standalone editors. |
| Digimon World 2 | PlayStation | A save editor, [DW2-TT](https://github.com/acemon33/DW2-TT). |
