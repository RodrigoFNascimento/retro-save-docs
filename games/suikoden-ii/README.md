# Suikoden II

This folder documents the save layout of Suikoden II for the PlayStation. The save has no checksum and holds an unchanged copy of the game's state in RAM. The load menu's fields, the party, the bag, money, the place, the settings, the play time, and the character records are verified, apart from a count of defeated enemies. The event flags and several large blocks are still open. [Save layout](save-layout.md) describes it, with a Kaitai Struct spec, [`suikoden_ii_save.ksy`](suikoden_ii_save.ksy). The [roadmap](../../docs/roadmap.md#suikoden-ii) lists what is left.

## Versions

Record the release each experiment uses.

| Release | Serial | Redump entry | Used in experiments |
| --- | --- | --- | --- |
| North America | SLUS-00958 | [Disc 148](https://redump.info/disc/148) | E001 to E011 |
| Japan | SLPM-86168 | [Disc 7464](https://redump.info/disc/7464) | None |
| Japan, Rev 1 | SLPM-86389, SLPM-87100 | [Disc 33237](https://redump.info/disc/33237) | None |
| Europe | SLES-02442 | [Disc 2378](https://redump.info/disc/2378) | None |
| Europe | SLES-02443 | [Disc 57737](https://redump.info/disc/57737) | None |
| Europe | SLES-02444 | [Disc 727](https://redump.info/disc/727) | None |
| Europe | SLES-02445 | [Disc 1124](https://redump.info/disc/1124) | None |
| Europe | SLES-02446 | [Disc 48713](https://redump.info/disc/48713) | None |

Redump also lists four demos: SLPM-86116, SLPM-80347, SLPM-86113, and SLED-02742.

The disc image used in every experiment matches disc 148 exactly ([E001](evidence-log.md#e001-identify-the-disc)). It is one track of 218,498 raw 2,352-byte sectors, 513,907,296 bytes in all, with these checksums:

- CRC-32: `7fbe0579`
- MD5: `d0e75f47e4b2451339a5f13ad821ca5d`
- SHA-1: `123ad3a15b3f634afd2ba0144405f9d156417907`

## Sources

Nothing from a source counts as verified until this project's own experiments confirm it; see [Rules for claims](../../AGENTS.md#rules-for-claims).

### Published offsets

- [Suikoden II Gamesave Hacking Guide](https://gamefaqs.gamespot.com/ps/198844-suikoden-ii/faqs/7234), version 1.1, by David Holmes, on GameFAQs, read on 2026-12-29. It gives offsets for the load menu's fields, 83 character records, the party, the bag, special items, money, names, the storehouse, the play time, and 122 recruitment bytes, and lists the IDs of characters, items, and letters. It doesn't name the release. Every offset that the experiments tested holds what it says, with one doubt: its offsets for two names used in Greenhill, 0x1A37 and 0x1A4A, don't line up with a row of 9-byte names from 0x1A12, which would start at 0x1A36 and 0x1A48 ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)).
- A [Japanese thread](https://emu.web-g-p.com/info/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=2103) lists offsets for money, play time, party, items, and stats, and says that the save has no checksum, which [E004](evidence-log.md#e004-load-seven-edited-saves) confirms. Its money and play time offsets agree with the guide's, once you subtract the 0x2000 bytes before the card's first save block.
- A [Suikosource thread](https://suikosource.com/phpBB3/viewtopic.php?t=15354) lists addresses for the recruitment status of 24 characters in the original game. In April 2025, the poster was recording event and treasure flags too, but the thread doesn't list any.

## Saves moved between games

The game imports saves from [Suikoden](../suikoden/save-layout.md): its program `G1LOAD.BIN` reads the files `BASLUS-00292GENSOU00` to `07` ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). What it takes from them isn't documented yet. Suikoden III imports saves from this game.
