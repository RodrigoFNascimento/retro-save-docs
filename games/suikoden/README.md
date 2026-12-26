# Suikoden

This folder documents the save layout of Suikoden for the PlayStation. The first save has been read. Its size, its two copies, its checksum, and its match with the game's memory are known, and the published offsets for money, the party, and the characters agree with the game's menus. Edited saves confirmed the checksum, the backup copy, money, the party, and most of the character record. The disc's event scripts give a list of 672 event flags, and the events that recruit each character. A story event, a chest, and a recruitment from that list ran in the game and changed the bytes it names. The castle vault's item counts, the party's items, the settings, and the play time are confirmed too. What each flag records is listed, mostly from reading the scripts. [Save layout](save-layout.md) describes the save, with a Kaitai Struct spec, [`suikoden_save.ksy`](suikoden_save.ksy), and this page holds the versions, the sources, and what's still open.

## Versions

Record the release each experiment uses. Two North American releases share the serial SLUS-00292, so the serial alone doesn't tell you which one you have.

| Release | Serial | Redump entry | Data track's CRC-32 | Used in experiments |
| --- | --- | --- | --- | --- |
| North America, Rev 1 | SLUS-00292 | [Disc 7712](https://redump.info/disc/7712) | `e0df06e0` | E001 to E019 |
| North America, first release | SLUS-00292 | [Disc 1234](https://redump.info/disc/1234) | `5cb74712` | None |

The disc image used in every experiment matches the Rev 1 entry exactly ([E001](evidence-log.md#e001-identify-the-disc)). It is one data track of 250,901 raw 2,352-byte sectors, 590,119,152 bytes in all, with these checksums:

- CRC-32: `e0df06e0`
- MD5: `0a5aaa5aaa7649b1cb48a900f1649c8c`
- SHA-1: `409453aaedfb6bb7d5bb8a228cce5f04b7c35ee0`

Redump dates the executable 1997-02-10 on Rev 1 and 1996-11-27 on the first release, so the two hold different builds. RAM addresses can differ between them. Whether the save layout differs is unknown.

To check which release you have, compute the same checksums over your image of the data track with [`identify-disc`](../../docs/tooling.md#identify-a-disc-image).

## Sources

Each source below is cited for what it provides. Nothing from a source counts as verified until this project's own experiments confirm it; see [Rules for claims](../../AGENTS.md#rules-for-claims). All were read on 2026-12-26.

### Published offsets

- [Save-editor.com thread on Suikoden](https://web.save-editor.com/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=1295), in Japanese, posted 2020-01-02. It gives memory card offsets for money, recruitment, 178 item bytes, and the main stats of 78 characters. It says that the save has a checksum, and links a tool that fixes it, but doesn't say how the checksum is computed. It doesn't name the release.
- [Suikoden-Bizhawk-HUD](https://github.com/ak505188/Suikoden-Bizhawk-HUD/tree/f1d93051ee6084a293b969781cf22e6edf0efa66), a speedrunning tool, read at commit `f1d9305`. `lib/Address.lua`, `lib/Characters/Addresses.lua`, and `lib/Characters/Utils.lua` give RAM addresses for the party, the location, 108 recruitment bytes, and the 0x50-byte record of 78 characters. The files read don't name the release. For Cleo, Gremio, and Eileen, its recruitment addresses don't match its own character IDs. The game's code finds each byte by the ID ([E017](evidence-log.md#e017-read-the-visibility-lists-the-army-battles-and-the-other-fields-in-the-code)).

### Releases

- [gs1-bugfixes](https://github.com/pyriell/gs1-bugfixes), read at commit `ea471ea`. Its readme says that the patches support only version 1.0 of the North American release, and that a rarer version 1.1 exists.

### Mechanics

These GameFAQs guides are found but not read yet. They should say which facts the save has to record:

- [Character Recruitment FAQ](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/13944) and [Recruitment Guide](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/57391)
- [Character Endings Guide](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/31959)
- [Special Item FAQ](https://gamefaqs.gamespot.com/ps/198843-suikoden/faqs/4225)

The [GameFAQs cheats page](https://gamefaqs.gamespot.com/ps/198843-suikoden/cheats) lists no GameShark codes. One tip there says that Suikoden II can tell whether you took 100 potch from an armor stand in Gregminster castle, which suggests that the save holds a flag for that treasure.

### Not read

- The Data Crystal page for Suikoden refused an automated fetch.

## Offsets to test

The Save-editor.com thread counts offsets from the start of a memory card image whose first block holds the save. Subtract 0x2000 to get a save offset. The HUD gives RAM addresses: subtract 0x801B7D7C. [Save layout](save-layout.md) lists every offset, with its status.

The thread contradicts itself on the weapon: its general table puts the level at record offset 0x44, and its table for the hero at 0x45. The first save's levels are at 0x45, as the HUD says.

These points need an experiment:

- **Recruitment's bits.** The thread gives 110 bytes and the HUD 108. The thread writes 1 for a recruited character, while a [Suikosource thread](https://suikosource.com/phpBB3/viewtopic.php?t=15354) about the HD Remaster gives 9 for recruited and 10 for dead. The game's code uses 108 bytes, and counts a character when bit 0 is set and bit 1 is clear ([E010](evidence-log.md#e010-find-the-code-that-changes-flags-and-recruitment)). Bit 1 marks a character who is gone for good ([E016](evidence-log.md#e016-run-the-event-where-a-character-is-gone-for-good)). When a character falls in an army battle, the code puts the battle's number in bits 4 to 7 ([E017](evidence-log.md#e017-read-the-visibility-lists-the-army-battles-and-the-other-fields-in-the-code)); no run tested that. Gremio, Pahn, and Cleo are in the party in the first save, and their bytes are still 0. In the game, recruiting three characters set their bytes from 0 to 1 ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)).
- **Area byte's bit 7.** An event left 0x83 in the area byte ([E016](evidence-log.md#e016-run-the-event-where-a-character-is-gone-for-good)). What the bit means is open.
- **Event flags.** Scripts on the disc set, clear, and test them by a byte number and a mask ([E010](evidence-log.md#e010-find-the-code-that-changes-flags-and-recruitment)). [`suikoden-events`](../../docs/tooling.md#list-what-suikodens-event-scripts-do) lists each flag with the events that use it. Every flag set in the first save and the save states is one that a script sets in the area they are in ([E011](evidence-log.md#e011-list-every-flag-and-recruitment-from-the-discs-event-scripts)). Three of them, tested in the game, did what the list says ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)). [Event flags](event-flags.md) describes each one ([E019](evidence-log.md#e019-describe-the-event-flags)).

## Evidence

See [the evidence log](evidence-log.md).
