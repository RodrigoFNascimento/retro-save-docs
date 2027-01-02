# Suikoden

This folder documents the save layout of Suikoden for the PlayStation. Every byte of the save is verified: experiments in the game tested each field, and the bytes that no program uses. The save has two copies of itself and a checksum, and holds the game's state in RAM: money, items, the party, 78 character records, 110 recruitment bytes, the settings, and the event flags. [Save layout](save-layout.md) describes it, with a Kaitai Struct spec, [`suikoden_save.ksy`](suikoden_save.ksy). [Event flags](event-flags.md) lists the 699 flags that the game uses, with what each records, mostly from reading the scripts. This page holds the versions, the sources, and how the published offsets compare.

## Versions

Record the release each experiment uses. Two North American releases share the serial SLUS-00292, so the serial alone doesn't tell you which one you have.

| Release | Serial | Redump entry | Data track's CRC-32 | Used in experiments |
| --- | --- | --- | --- | --- |
| North America, Rev 1 | SLUS-00292 | [Disc 7712](https://redump.info/disc/7712) | `e0df06e0` | E001 to E042 |
| North America, first release | SLUS-00292 | [Disc 1234](https://redump.info/disc/1234) | `5cb74712` | E027 |

The disc image used in every experiment, except where E027 says otherwise, matches the Rev 1 entry exactly ([E001](evidence-log.md#e001-identify-the-disc)). It is one data track of 250,901 raw 2,352-byte sectors, 590,119,152 bytes in all, with these checksums:

- CRC-32: `e0df06e0`
- MD5: `0a5aaa5aaa7649b1cb48a900f1649c8c`
- SHA-1: `409453aaedfb6bb7d5bb8a228cce5f04b7c35ee0`

Redump dates the executable 1997-02-10 on Rev 1 and 1996-11-27 on the first release, so the two hold different builds. The save layout is the same, and each release loads the other's saves ([E027](evidence-log.md#e027-compare-the-first-release)). The state sits at RAM 0x801B8000 in both, but the program's own addresses differ, such as the script pointer's, so the project's scripts that read RAM work with Rev 1 only.

To check which release you have, compute the same checksums over your image of the data track with [`identify-disc`](../../docs/tooling-disc.md#identify-a-disc-image).

## Sources

Each source below is cited for what it provides. Nothing from a source counts as verified until this project's own experiments confirm it; see [Rules for claims](../../AGENTS.md#rules-for-claims). All were read on 2026-12-26.

### Published offsets

- [Save-editor.com thread on Suikoden](https://web.save-editor.com/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=1295), in Japanese, posted 2020-01-02. It gives memory card offsets for money, recruitment, 178 item bytes, and the main stats of 78 characters. It says that the save has a checksum, and links a tool that fixes it, but doesn't say how the checksum is computed. It doesn't name the release.
- [Suikoden-Bizhawk-HUD](https://github.com/ak505188/Suikoden-Bizhawk-HUD/tree/f1d93051ee6084a293b969781cf22e6edf0efa66), a speedrunning tool, read at commit `f1d9305`. `lib/Address.lua`, `lib/Characters/Addresses.lua`, and `lib/Characters/Utils.lua` give RAM addresses for the party, the location, 108 recruitment bytes, and the 0x50-byte record of 78 characters. The files read don't name the release. For Cleo, Gremio, and Eileen, its recruitment addresses don't match its own character IDs. The game's code finds each byte by the ID ([E017](evidence-log.md#e017-read-the-visibility-lists-the-army-battles-and-the-other-fields-in-the-code)).

### Releases

- [gs1-bugfixes](https://github.com/pyriell/gs1-bugfixes), read at commit `ea471ea`. Its readme says that the patches support only version 1.0 of the North American release, and that a rarer version 1.1 exists.

### Mechanics

These GameFAQs guides were read for the facts that the save has to record:

- [Recruitment Guide](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/57391), by Hobson. The [Character Recruitment FAQ](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/13944) wasn't read.
- [Character Endings Guide](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/31959), by ProjectEoj
- [Special Item FAQ](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/4225), by ZyXx

The [GameFAQs cheats page](https://gamefaqs.gamespot.com/ps/198843-suikoden/cheats) lists no GameShark codes. One tip there says that Suikoden II can tell whether you took 100 potch from an armor stand in Gregminster castle, which suggests that the save holds a flag for that treasure.

### Facts from the guides

This table says where the save records each fact that the guides mention. The offsets come from this project's evidence, not from the guides. [Event flags](event-flags.md) has each flag's status.

| Fact | Where the save records it |
| --- | --- |
| Who joined, and who is gone for good | The [recruitment bytes](save-layout.md#recruitment) |
| Castle size, which decides when many characters can join | 0x2B8 |
| Hugo's old books | 0x2B9 ([E020](evidence-log.md#e020-read-the-castles-programs-and-the-trigger-conditions)) |
| Ivanov's paints | 0x2BB, and flag 0x441 bit 2 for the finished painting ([E020](evidence-log.md#e020-read-the-castles-programs-and-the-trigger-conditions)) |
| Window and sound settings given | Flag 0x438 |
| Favors for Sarah, and the stew for Lester | Flags 0x4B7 bits 0 to 4, and 0x4B6 bit 2 |
| Lotte's cat, Zen's seeds, and Leon's letter | Flags 0x43F bit 5, 0x4B6 bit 1, and 0x439 bit 4 |
| Bits won from Marco, and Georges's game | Flags 0x4B6 bits 5 to 7, and 0x4B7 bits 5 to 7. The best times are at 0x1E18 |
| Chests | One flag each, such as those of the runes, books, and paints that the guides place |
| Quincy's 80 recruits, and the 108 Stars | Nothing of its own: the scripts count the recruitment bytes |
| Eikei and Rubi, who ask for a level | Nothing of its own: the scripts read the level in the character record |
| Each character's ending | Nothing of its own: no byte is left that could record it. The guide lists one ending for each character, and the recruitment bytes say who joined and who is gone |

The disc disagrees with the recruitment guide in two places ([E020](evidence-log.md#e020-read-the-castles-programs-and-the-trigger-conditions)):

- **Rubi.** The guide asks for Kirkis at level 40. The script asks for level 35.
- **Antonio.** The guide says to stay at the inn three times. No byte counts the stays: each time you talk to Marie, the script has 1 chance in 9 to ask for a cook. Clive's place in Rikon is a draw too, 1 in 3 each time you enter, at castle level 4.

### Not read

- The Data Crystal page for Suikoden refused an automated fetch.

## Offsets to test

The Save-editor.com thread counts offsets from the start of a memory card image whose first block holds the save. Subtract 0x2000 to get a save offset. The HUD gives RAM addresses: subtract 0x801B7D7C. [Save layout](save-layout.md) lists every offset, with its status.

The thread contradicts itself on the weapon: its general table puts the level at record offset 0x44, and its table for the hero at 0x45. The first save's levels are at 0x45, as the HUD says.

The sources left these points open, and experiments settled them:

- **Recruitment's bits.** The thread gives 110 bytes and the HUD 108. The thread writes 1 for a recruited character, while a [Suikosource thread](https://suikosource.com/phpBB3/viewtopic.php?t=15354) about the HD Remaster gives 9 for recruited and 10 for dead. The game keeps 110 bytes, and counts the first 108 ([E032](evidence-log.md#e032-test-the-blocks-that-no-code-was-found-to-use)). It counts a character when bit 0 is set and bit 1 is clear ([E010](evidence-log.md#e010-find-the-code-that-changes-flags-and-recruitment)). Bit 1 marks a character who is gone for good ([E016](evidence-log.md#e016-run-the-event-where-a-character-is-gone-for-good)). When a character falls in an army battle, the code puts the battle's number in bits 4 to 7 ([E017](evidence-log.md#e017-read-the-visibility-lists-the-army-battles-and-the-other-fields-in-the-code)), and a fall in each of the nine battles confirmed it ([E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried), [E021](evidence-log.md#e021-trace-the-area-bytes-bit-7-and-the-play-times-reset-and-run-a-battle)). Nothing uses bits 2 and 3, so the remaster's 9 and 10 don't exist here ([E034](evidence-log.md#e034-test-the-values-that-no-experiment-had-tried)). Gremio, Pahn, and Cleo are in the party in the first save, and their bytes are still 0. In the game, recruiting three characters set their bytes from 0 to 1 ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)).
- **Event flags.** Scripts on the disc set, clear, and test them by a byte number and a mask ([E010](evidence-log.md#e010-find-the-code-that-changes-flags-and-recruitment)). [`suikoden-events`](../../docs/tooling-events.md#list-what-suikodens-event-scripts-do) lists each flag with the events that use it. Every flag set in the first save and the save states is one that a script sets in the area they are in ([E011](evidence-log.md#e011-list-every-flag-and-recruitment-from-the-discs-event-scripts)). Three of them, tested in the game, did what the list says ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)). A run of 30 more events agreed in 29 ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)). The rest ran in E023 to E025, and every flag that a script sets is now verified, and one whose command the game never reaches still works when an edit sets it ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left), [E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)). So are those that the program sets ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)). [Event flags](event-flags.md) describes each one ([E019](evidence-log.md#e019-describe-the-event-flags)).

## Evidence

See [the evidence log](evidence-log.md).
