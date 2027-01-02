# Event flags: Suikoden

This page lists the 682 event flags that the disc's event scripts name, and the 17 that only the program uses, for the North American release, Rev 1. The first release's scripts name the same flags in the same events ([E027](evidence-log.md#e027-compare-the-first-release)). Each flag is one bit of the save. [Save layout](save-layout.md#event-flags) says where the flags sit, and [E019](evidence-log.md#e019-describe-the-event-flags) says how this list was made. It gives away the whole story.

Read the tables this way:

- **Flag:** the save offset of the byte, and the bit in it. Bit 0 is the lowest, mask 0x01.
- **What it records:** what has happened when the bit is set.
- **Event:** the event that sets it, as area file, screen, and event number, for [`suikoden-events`](../../docs/tooling-events.md#list-what-suikodens-event-scripts-do). "Use" marks an event that only tests or clears it.
- **Tests:** how many conditions in triggers, visibility lists, and scripts test it.
- **Basis:** where the description comes from. *Text*: the event's dialogue. *Object*: a chest or another object, whose own list names the flag. *Script*: only the event's place, trigger, and commands, because it shows no text that explains it. *Program*: the game's program, not a script. *None*: nothing found sets it.

A verified flag went on when its event ran in the game. For 0x4FD bits 6 and 7, no read of RAM caught that, because a later event clears them: an event that needs the flag ran from a save that had it off ([E024](evidence-log.md#e024-trace-the-events-that-failed), [E025](evidence-log.md#e025-walk-to-the-events-that-were-left)). What it records still comes from reading the event. For the flags that nothing sets, an edited save set them, and the events that test them ran or not as described. For 0x41D bit 6, the script has a command that sets it, but the game leaves the script before it, so the flag stays off ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)). The scripts that read it do act on it ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)). Some chests' scripts don't set their flag, and it goes on anyway when you open the chest. A few of the events are leftovers that the game may never reach. Three area files also hold scripts that no event points to, and the bits that only those name count as unused.

The program itself also uses flags that no script names; see [Flags that the program sets](#flags-that-the-program-sets). The other 1,189 bits of the block are unused: no event or program reaches them, and the game carries them from one save to the next ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)).

## Gregminster

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x414 bit 0 | Kasim greeted the hero as Teo's son | `VAA:2:16` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x414 bit 1 | Kasim complimented Teo on the hero | `VAA:2:18` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x414 bit 3 | Teo showed the hero Kraze's room and said to introduce themselves | `VAA:1:48` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x414 bit 4 | Kraze asked the hero's name | `VAA:1:18` | 15 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x414 bit 5 | Gremio welcomed the hero home, and Teo mentioned Ted had come to congratulate | `VA1:1:13` | 13 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x414 bit 6 | Teo and the hero had an audience with the Emperor | `VAA:2:22` | 25 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x414 bit 7 | Ted heard the news and joined the party | `VA1:2:2` | 3 | Text | Verified ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)) |
| 0x415 bit 0 | The hero found Pahn asleep, and Pahn woke up | `VA1:1:6` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x415 bit 1 | Cleo scolded the hero for entering without knocking and asked about the audience | `VA1:1:10` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x415 bit 4 | Ted talked about wanting to see Windy, and Gremio called everyone to supper | `VA1:2:21` | 28 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x415 bit 5 | Pahn and Cleo joined the party for the first day of work | `VA1:1:22` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x415 bit 6 | Ted joined the party after asking the hero to wait | `VA1:1:19` | 17 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x415 bit 7 | Kraze gave the first assignment, a trip to Magician's Island | `VAA:1:20` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x416 bit 5 | Pahn grumbled that the first job was just an errand | `VAA:0:21` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x416 bit 6 | Kraze ordered the party to Rockland with Kanaan about unpaid taxes | `VAA:1:22` | 16 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x416 bit 7 | Kanaan took over reporting to Kraze, and Ted left with Kanaan | `VA1:0:39` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x417 bit 0 | Kanaan took over reporting to Kraze, and Ted left with Kanaan | `VA1:0:39` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x417 bit 1 | Kanaan took over reporting to Kraze, and Ted left with Kanaan | `VA1:0:39` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x417 bit 2 | Kanaan took over reporting to Kraze, and Ted left with Kanaan | `VA1:0:39` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x417 bit 3 | Kanaan took over reporting to Kraze, and Ted left with Kanaan | `VA1:0:39` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x417 bit 4 | Kanaan took over reporting to Kraze, and Ted left with Kanaan | `VA1:0:39` | 23 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x418 bit 3 | Gremio served tea after Pahn enjoyed a proper meal | `VA1:2:16` | 9 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x418 bit 4 | Cleo asked whether the hero missed Teo | `VA1:2:11` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x418 bit 5 | Pahn and Cleo discussed the Imperial Army's poor reputation | `VA1:2:8` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x418 bit 6 | Automatic scene in VA1 screen 1 has run | `VA1:1:29` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x418 bit 7 | Automatic scene in VA1 screen 2 has run | `VA1:2:18` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x419 bit 0 | Gremio and the others brought the wounded Ted inside the house | `VA1:1:24` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x419 bit 2 | Ted passed out, and Pahn suggested contacting the Imperial Guard | `VA1:1:32` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x419 bit 3 | Ted woke with a fever, showed a rune, and entrusted it to the hero | `VA1:1:8` | 6 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x419 bit 4 | Ted said that he could sleep at last, after handing over the rune | `VA1:1:25` | 2 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x419 bit 5 | Kraze came for Ted, and the party escaped while Ted stayed behind | `VA1:1:33` | 15 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x419 bit 6 | Automatic scene in VA1 screen 0 has run | `VA1:0:41` | 19 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x419 bit 7 | Marie let the soaked party hide from the Imperial soldiers | `VA1:5:1` | 23 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x41A bit 0 | Gremio warned the hero not to wander around | `VA1:5:2` | 2 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x41A bit 1 | Imperial soldiers confronted the hero, and Viktor stepped in to defuse things | `VA1:3:16` | 5 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x41A bit 2 | Viktor offered an escape plan and joined the party | `VA1:0:37` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41A bit 3 | Viktor bribed the guards, and the party agreed to head for Lenankamp | `VA1:0:43` | 10 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x428 bit 2 | Gremio woke the hero after Teo left and joined the party | `VA1:2:22` | 9 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x428 bit 5 | Futch introduced Black and flew the party toward Magician's Island | `VAA:0:10` | 6 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42C bit 6 | Viktor brushed off thanks and admitted trying to skip paying for a meal | `VA1:0:42` | 2 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x42D bit 0 | Viktor and Flik joined the party in VAC | `VAC:0:15` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42D bit 1 | Liukan urged the injured Mathiu not to strain himself outside | `VAC:0:16` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42D bit 2 | Ain Gide refused to abandon Barbarosa and fought the party | `VAC:17:3` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42D bit 3 | Ain Gide spoke his parting words, and Viktor and Flik reflected on him | `VAC:17:4` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42D bit 4 | Barbarosa mourned his Empire in the garden and invoked the Dragon King Sword | `VAD:9:8` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42D bit 5 | Barbarosa cried out while Kasim was recruited but not in the party | `VAD:9:9` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42D bit 6 | Scene for recruited Milich outside the party in VAD screen 9 has run | `VAD:9:11` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42D bit 7 | Scene for recruited Kwanda outside the party in VAD screen 9 has run | `VAD:9:13` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42E bit 0 | The Soul Eater rejected Windy, and Barbarosa told her he had loved her | `VAD:9:38` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42E bit 1 | Milich addressed the Emperor | `VAD:9:20` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42E bit 2 | Kwanda called out to the Emperor | `VAD:9:22` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42E bit 3 | Barbarosa bid farewell, and Viktor urged escaping the palace | `VAD:9:24` | 15 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42E bit 4 | A battle in VAD screen 1 event 2 has happened | `VAD:1:2` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42E bit 5 | A battle in VAD screen 3 event 2 has happened | `VAD:3:2` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42E bit 6 | A battle in VAD screen 3 event 3 has happened | `VAD:3:3` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42E bit 7 | A battle in VAD screen 5 event 3 has happened | `VAD:5:3` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42F bit 0 | A battle in VAD screen 5 event 4 has happened | `VAD:5:4` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42F bit 1 | A battle in VAD screen 5 event 5 has happened | `VAD:5:5` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42F bit 2 | A battle in VAD screen 6 event 3 has happened | `VAD:6:3` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42F bit 3 | A battle in VAD screen 6 event 4 has happened | `VAD:6:4` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42F bit 4 | A battle in VAD screen 6 event 5 has happened | `VAD:6:5` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42F bit 5 | A battle in VAD screen 6 event 6 has happened | `VAD:6:6` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42F bit 6 | A battle in VAD screen 6 event 7 has happened | `VAD:6:7` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42F bit 7 | A battle in VAD screen 7 event 9 has happened | `VAD:7:9` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x436 bit 4 | Scene for recruited Sonya outside the party in VAD screen 9 has run | `VAD:9:26` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x436 bit 5 | Sonya called out to Emperor Barbarosa | `VAD:9:18` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x436 bit 6 | Scene with Kasim outside the party in VAD screen 9 has run | `VAD:9:15` | 8 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x436 bit 7 | Scene with Kasim in the party in VAD screen 9 has run | `VAD:9:25` | 1 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x437 bit 4 | Teo held a farewell dinner before leaving for the north | `VA1:2:13` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43A bit 7 | The screen is red. Switched by script command 0x42 with 0x18 | `VAD:8:3` | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x43E bit 6 | The party has visited Gregminster | `VAC:0:15` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x440 bit 3 | The party celebrated the destruction of the Empire | `VAC:16:1` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x440 bit 4 | Pahn remarked that the Empire had been destroyed | `VAC:16:2` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CE bit 4 | Treasure taken: Windspun armor | `VAD:1:5` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CE bit 5 | Treasure taken: Horned helmet | `VAD:7:10` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CE bit 6 | Treasure taken: Power ring | `VAD:7:11` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FD bit 2 | Kasim confronted Barbarosa about Windy's deception, and Windy mocked the Emperor | `VAD:9:17` | 6 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x4FD bit 3 | Scene for recruited Milich outside the party in VAD screen 9 has run | `VAD:9:11` | 1 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FD bit 4 | Scene for recruited Sonya outside the party in VAD screen 9 has run | `VAD:9:26` | 1 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FD bit 5 | Scene for recruited Kwanda outside the party in VAD screen 9 has run | `VAD:9:13` | 1 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Rockland

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x417 bit 5 | Kanaan visited Grady's mansion, and the party set out for Mt. Seifu | `VA2:3:11` | 20 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x418 bit 1 | Kanaan delivered the captured bandits to Grady and accepted a gift of money | `VA2:3:13` | 15 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41B bit 1 | A guard drove the party away, threatening to string them up | `VA2:0:21` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41B bit 2 | Viktor raised a false fire alarm at the Grady mansion to get inside | `VA2:0:22` | 18 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41B bit 3 | The party freed Varkas and Sydonia | `VA2:0:32` | 6 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x41B bit 4 | Grady threatened the party after the bandits were freed and his house burned | `VA2:3:9` | 6 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41B bit 5 | Varkas thanked the party, promised help to Odessa, and left with Sydonia | `VA2:0:23` | 15 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x436 bit 3 | A man with muddied boots confronted the hero, offering a fight | `VA2:0:35` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43E bit 7 | The party has visited Rockland | `VZ2:0:11` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C0 bit 4 | Treasure taken: Medicine | `VA2:3:27` | 2 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C0 bit 5 | Treasure taken: Brass armor | `VA2:7:5` | 2 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C0 bit 6 | Treasure taken: Hex doll | `VA2:8:1` | 2 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C0 bit 7 | Treasure taken: 700 potch | `VA2:9:1` | 2 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C1 bit 0 | Treasure taken: 1,000 potch | `VA2:9:2` | 2 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Lenankamp

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x41A bit 4 | The party arrived in Lenankamp, and Viktor left the party | `VA3:0:11` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41A bit 5 | The party visited the Keyaki Inn and fled when soldiers hunted fugitives | `VA3:2:11` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41A bit 6 | Someone urged the party to hurry away and avoid capture | `VA3:2:9` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41A bit 7 | Odessa greeted Viktor's new friends and told them to follow | `VA3:1:23` | 3 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x41B bit 0 | Odessa introduced herself as leader of the Liberation Army | `VA3:1:24` | 9 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41B bit 7 | Odessa showed the fire spear plans and asked the party for help | `VA3:1:7` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41C bit 0 | Odessa set out for Sarady with the blueprint and joined the party | `VA3:1:6` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41D bit 5 | Imperials attacked the hideout, and Odessa left the party to respond | `VA3:2:5` | 24 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41D bit 6 | Automatic scene in VA3 screen 1 has run after the hideout alarm | `VA3:1:25` | 2 | Script | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left), [E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)) |
| 0x41D bit 7 | Odessa cried out, and the party hurried toward the noise | `VA3:1:26` | 1 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x41E bit 0 | A battle took place in VA3 screen 1 at the hideout | `VA3:1:35` | 11 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41E bit 1 | Odessa died after saving a child and leaving the party two requests | `VA3:1:39` | 31 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41E bit 2 | The party decided to go to Seika to find Mathiu | `VA3:2:8` | 5 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x42C bit 5 | A Mt. Seifu bandit asked Odessa to save Varkas and Sydonia, and Viktor joined | `VA3:1:38` | 3 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x439 bit 5 | Meg visited home and said she would keep traveling | `VZ3:9:1` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43F bit 0 | The party has visited Lenankamp | `VZ3:0:9` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x441 bit 1 | Someone confronted Krin over lost money, and Krin fled | `VZ3:3:1` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x443 bit 1 | A battle took place in VA3 screen 1 | `VA3:1:32` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Magician's Island

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x416 bit 0 | Luc tested the party and welcomed them to see Leknaat | `VA4:3:4` | 3 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x416 bit 1 | Leknaat greeted the Imperial messengers and led the hero away | `VA4:10:8` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x416 bit 2 | Leknaat handed over the Astral Conclusions | `VA4:11:3` | 28 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x416 bit 4 | Futch flew the party to the destination and waited there | `VA4:0:9` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x428 bit 4 | Futch flew the party to the destination and waited there | `VA4:0:9` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x439 bit 6 | The party said goodbye to Leknaat, who asked Luc to take them to shore | `VA4:10:10` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x442 bit 5 | Futch offered to fly the party back to Gregminster | `VA4:0:2` | 0 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C0 bit 2 | Treasure taken: Leather coat | `VA4:3:9` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C0 bit 3 | Treasure taken: Medicine | `VA4:12:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Sarady

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x41C bit 7 | Odessa arrived in town to meet a messenger from the secret factory | `VA5:0:4` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41D bit 0 | Odessa found the inn and suggested waiting there for the messenger | `VA5:1:2` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41D bit 1 | An innkeeper, surprised to have customers, offered rooms | `VA5:1:13` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41D bit 2 | Odessa talked with the hero at night about doubts and the future | `VA5:1:6` | 2 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x41D bit 3 | Kage met Odessa and took the Fire Spear blueprint | `VA5:1:3` | 4 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x41D bit 4 | Odessa declared the business finished the next morning, and the party left | `VA5:1:4` | 11 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43F bit 1 | The party has visited Sarady | `VZ5:0:4` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x443 bit 5 | Someone rewarded two visitors' courage with a Prosperity crystal | `VA5:3:2` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Kwaba

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x41E bit 3 | The party chose fake names before passing the Fortress of Kwaba | `VA6:1:7` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41E bit 4 | Gremio apologized for harsh words used to get past danger | `VA6:2:4` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43F bit 2 | The party has visited Kwaba | `VA6:1:3` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Mt. Seifu

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x417 bit 6 | Kanaan sent Pahn ahead as the party started up Mt. Seifu | `VA7:0:2` | 1 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x417 bit 7 | Ted used a mysterious power and declined to explain it | `VA7:9:5` | 5 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x418 bit 0 | The party defeated and captured the Mt. Seifu bandits | `VA7:13:5` | 20 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42C bit 7 | Kanaan rushed the party down the mountain toward Rockland | `VA7:0:3` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43F bit 3 | The party has visited Mt. Seifu | `VA7:0:6` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BE bit 0 | Treasure taken: Boots | `VA7:1:2` | 1 | Object | Verified ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)) |
| 0x4BE bit 1 | Treasure taken: Medicine | `VA7:1:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BE bit 2 | Treasure taken: Defense rune piece | `VA7:2:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BE bit 3 | Treasure taken: Vase | `VA7:3:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BE bit 4 | Treasure taken: 1,000 potch | `VA7:4:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BE bit 5 | Treasure taken: Medicine | `VA7:6:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BE bit 6 | Treasure taken: Escape talisman | `VA7:6:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BE bit 7 | Treasure taken: Leggings | `VA7:6:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BF bit 0 | Treasure taken: Thunder rune piece | `VA7:11:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Mt. Tigerwolf

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x41C bit 1 | Odessa urged the party up the mountain as the sun set | `VA8:0:2` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41C bit 2 | Ledon invited the party to stay the night and served tea | `VA8:5:5` | 6 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41C bit 3 | Ledon drugged the party, and Kessler scolded him for robbing Odessa | `VA8:10:5` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41C bit 4 | Ledon vowed to stop serving poisoned tea | `VA8:10:11` | 1 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x41C bit 5 | Kessler praised Odessa as a true heroine | `VA8:10:12` | 1 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x41C bit 6 | The party woke up and prepared to reach Sarady | `VA8:10:6` | 5 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x43F bit 4 | The party has visited Mt. Tigerwolf | `VA8:0:4` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BF bit 1 | Treasure taken: Circlet | `VA8:0:5` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BF bit 2 | Treasure taken: Medicine | `VA8:1:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BF bit 3 | Treasure taken: Gloves | `VA8:2:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BF bit 5 | Treasure taken: Wind rune piece | `VA8:4:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BF bit 6 | Treasure taken: Octopus urn | `VA8:7:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4BF bit 7 | Treasure taken: Medicine | `VA8:8:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C0 bit 0 | Treasure taken: Clone crystal | `VA8:9:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C0 bit 1 | Treasure taken: 1,000 potch | `VA8:9:5` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Seika

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x41E bit 5 | Mathiu learned of Odessa's death and refused the earring | `VB1:0:12` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41E bit 6 | Mathiu refused to have anything to do with Odessa | `VB1:5:10` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41E bit 7 | Imperial soldiers headed toward Mathiu's house | `VB1:0:7` | 4 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x41F bit 0 | Mathiu refused Imperial service, and the party fought the soldiers | `VB1:5:11` | 6 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x41F bit 1 | Mathiu lamented the killing in front of children | `VB1:5:13` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41F bit 2 | Mathiu revealed Odessa was his sister and joined the cause | `VB1:5:15` | 4 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x41F bit 3 | Mathiu revealed Odessa was his sister and joined the cause | `VB1:5:15` | 7 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x428 bit 3 | The party was told that Mathiu was out for a walk | `VB1:5:5` | 6 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43B bit 0 | The party has visited Seika | `VB1:0:0` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B4 bit 1 | Sheena introduced himself as the son of Lepant of Kouan | `VB1:4:7` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Kaku

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x41F bit 4 | Camille demanded money from Gremio and joined the party | `VB2:5:3` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41F bit 5 | Tai Ho set terms for risking a boat trip to Toran Castle | `VB2:6:3` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41F bit 6 | Tai Ho agreed to take the party by boat with Yam Koo | `VB2:6:9` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x41F bit 7 | Tai Ho asked the hero to bet all the party's money | `VB2:6:4` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x420 bit 0 | Tai Ho agreed to take the party by boat with Yam Koo | `VB2:6:9` | 10 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x420 bit 1 | Automatic scene 1 in VB2 screen 6 has run near the dice game | `VB2:6:1` | 5 | Script | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x420 bit 2 | Automatic scene 2 in VB2 screen 6 has run near the dice game | `VB2:6:2` | 4 | Script | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x420 bit 3 | Tai Ho asked the hero to bet all the party's money | `VB2:6:4` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x420 bit 4 | Automatic scene in VB2 screen 6 led to the dice game | `VB2:6:6` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43B bit 1 | The party has visited Kaku | `VB2:0:0` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43F bit 5 | The party obtained Lotte's cat | `VB2:0:33` | 2 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x4B4 bit 4 | Gaspar offered to join if the hero won a dice game | `VB2:6:12` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D6 bit 1 | The hero was ahead by 5,000 potch or more at the dice game | `VB2:6:13` use | 3 | Program | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed), [E042](evidence-log.md#e042-test-the-limits-that-only-the-code-showed)) |
| 0x4FA bit 3 | Flik asked for help saving his comrades and was recruited | `VB2:2:1` | 29 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Kouan

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x421 bit 0 | Giovanni turned the party away, saying Lepant was too busy | `VB3:0:12` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x421 bit 1 | Krin offered a plan for meeting Lepant | `VB3:2:5` | 1 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x421 bit 2 | Krin proposed stealing the sword Kirinji to reach Lepant | `VB3:2:4` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x421 bit 3 | Juppo was recruited in VB3 | `VB3:20:8` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events), [E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x421 bit 4 | The party took the sword Kirinji | `VB3:30:1` | 4 | Text | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x421 bit 5 | Krin asked about the item and suggested returning to the inn | `VB3:0:16` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x421 bit 6 | Lepant got his sword back and learned Eileen had been taken | `VB3:2:7` | 8 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x421 bit 7 | Lepant demanded to see the commander who arrested his wife | `VB3:0:18` | 5 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x422 bit 0 | Lepant forced a way into Kraze's residence | `VB3:5:5` | 3 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x422 bit 1 | Lepant, facing many opponents, asked for help and joined the party | `VB3:5:13` | 2 | Text | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices)) |
| 0x422 bit 2 | The party confronted Eileen's captor, and Lepant demanded her return | `VB3:9:6` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x422 bit 3 | Pahn refused the captor's order, and Eileen's captor was spared | `VB3:9:8` | 10 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x422 bit 4 | Lepant left Eileen to join, and she insisted on coming along | `VB3:9:3` | 20 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x422 bit 5 | Pahn apologized and rejoined, asking the commander to forgive him | `VB3:9:1` | 9 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x422 bit 6 | Pahn apologized and rejoined, asking the commander to forgive him | `VB3:9:1` | 2 | Text | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices)) |
| 0x422 bit 7 | Lepant left Eileen to join, and she insisted on coming along | `VB3:9:3` | 2 | Text | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices)) |
| 0x43B bit 2 | The party has visited Kouan | `VB3:0:6` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x440 bit 0 | A party member carries the roulette's best prize, item 0x50. The roulette then gives another | `VB3:28:5` | 2 | Script | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed), [E037](evidence-log.md#e037-run-the-roulettes-event-without-its-prize)) |
| 0x442 bit 6 | Cleo and Gremio appealed to the hero in VB3 | `VB3:7:5` | 1 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x443 bit 6 | Krin let the party in and waited outside | `VB3:0:15` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x443 bit 7 | The party has left Kouan for the world map | `VB3:0:17` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C1 bit 1 | Treasure taken: Shoulder pads | `VB3:12:4` | 1 | Object | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4C1 bit 2 | Treasure taken: Speed rune piece | `VB3:13:5` | 1 | Object | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4C1 bit 3 | Treasure taken: 700 potch | `VB3:13:6` | 1 | Object | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4C1 bit 4 | Treasure taken: Medicine | `VB3:13:7` | 1 | Object | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4C1 bit 5 | Treasure taken: Counter crystal | `VB3:17:2` | 1 | Object | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4C1 bit 6 | Treasure taken: Fire rune piece | `VB3:20:4` | 1 | Object | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4C1 bit 7 | Treasure taken: Leather armor | `VB3:20:5` | 1 | Object | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4C2 bit 0 | Treasure taken: Medicine | `VB3:20:6` | 1 | Object | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4C2 bit 1 | Treasure taken: White paint | `VB3:20:7` | 1 | Object | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4C2 bit 2 | Treasure taken: Water rune piece | `VB3:6:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C2 bit 3 | Treasure taken: Hex doll | `VB3:8:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Garan

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43B bit 3 | The party has visited Garan | `VB4:0:16` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DA bit 1 | A scouting party with Viktor and Flik was formed to see the roses | `VB4:0:1` | 24 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x4DA bit 2 | Flik led a charge against the Imperial Army after Viktor's boasting | `VB4:0:0` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DA bit 3 | A scouting party with Viktor and Flik was formed to see the roses | `VB4:0:1` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DA bit 4 | Mathiu offered to change party membership in VB4 | `VB4:0:4` | 1 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |

## Castle of Toran

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x420 bit 5 | Tai Ho joined the party to explore the haunted house for treasure | `VB5:0:2` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x420 bit 6 | The party fought the boss of the haunted castle | `VB5G:1:0` | 14 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x420 bit 7 | The fog cleared, the castle was won, and naming it came up | `VB5G:1:1` | 24 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x42C bit 4 | Yam Koo offered to take the party back to Kaku | `VB5:0:3` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x437 bit 6 | Yam Koo offered to take the party back to Kaku | `VB5:0:3` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C3 bit 1 | Treasure taken: Mega medicine | `VB5:0:5` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C3 bit 2 | Treasure taken: Toe shoes | `VB5:9:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C3 bit 3 | Treasure taken: Antitoxin | `VB5:10:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C3 bit 4 | Treasure taken: 2,000 potch | `VB5:10:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C3 bit 5 | Treasure taken: Power rune piece | `VB5:13:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C3 bit 6 | Treasure taken: Pointed hat | `VB5:13:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C3 bit 7 | Treasure taken: Medicine | `VB5:13:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C4 bit 0 | Treasure taken: Antitoxin | `VB5:16:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C4 bit 1 | Treasure taken: Hazy crystal | `VB5:19:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C4 bit 2 | Treasure taken: Wind crystal | `VB5:19:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Great Forest

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x423 bit 4 | An elf sighting caused a stir, and Kirkis led to a secret trail | `VB6:0:7` | 4 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x423 bit 5 | Kirkis found the Kobold Village deserted | `VB6:6:5` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x423 bit 6 | Kuromimi accused humans of taking away his friends | `VB6:6:7` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x424 bit 0 | Kuromimi spoke of sickness, and the party headed for the Elf Village | `VB6:6:9` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x425 bit 2 | Valeria surrendered to protect the others, and Kuromimi joined the fight | `VB6:6:15` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x425 bit 3 | Valeria surrendered to protect the others, and Kuromimi joined the fight | `VB6:6:15` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x425 bit 4 | The Liberation Army arrived and drove off the attackers surrounding the party | `VB6:6:17` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x426 bit 3 | Mathiu arrived with Sylvina and Stallion, and troops were ordered forward | `VB6:6:10` | 10 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43B bit 4 | The party has visited Great Forest | `VB6:0:1` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x442 bit 7 | Kirkis warned that the area ahead is under a spell | `VB6:1:3` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B4 bit 2 | Viki appeared lost in the forest and asked for protection | `VB6:3:6` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B4 bit 3 | Kirkis asked Rubi for help, and Rubi brushed him off | `VB6:12:7` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C2 bit 4 | Treasure taken: Needle | `VB6:2:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C2 bit 5 | Treasure taken: Water rune piece | `VB6:2:5` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C2 bit 6 | Treasure taken: Gauntlet | `VB6:4:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C2 bit 7 | Treasure taken: Escape talisman | `VB6:4:5` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C3 bit 0 | Treasure taken: Fortune rune piece | `VB6:4:6` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Headquarters

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x423 bit 1 | Automatic scene after the night watch has run in VB5A2 | `VB5A2:4:20` | 7 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x423 bit 2 | A soaked Kirkis was found and carried inside | `VB5AG:0:9` | 6 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x423 bit 3 | Kirkis woke, asked for help, and joined for a reconnaissance mission | `VB5A2:0:19` | 10 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x427 bit 4 | Varkas and Sydonia offered to join the Liberation Army | `VB5A1:0:15` | 24 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x427 bit 5 | An enemy demanded the hero's rune at headquarters, and a battle followed | `VB5A2:4:15` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x427 bit 6 | An intruder infiltrated the Liberation Army headquarters and was confronted | `VB5A2:4:17` | 9 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x427 bit 7 | Pahn, Gremio, and Viktor settled who guards the hero overnight | `VB5A2:4:19` | 6 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x428 bit 0 | Gremio greeted the hero in the morning and joined the party | `VB5A2:0:6` | 3 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x428 bit 1 | Kirkis explained the route to his village through the Forest Village | `VB5AG:0:5` | 2 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x42A bit 4 | Krin and Kasumi argued over whether a captured stranger was a spy | `VB5AG:0:6` | 27 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x431 bit 0 | The party returned from the Dragon Knights and questioned the captive Taggart | `VB5C4:0:134` | 18 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x431 bit 1 | The hero was told that harder battles were coming and would need sacrifices | `VB5C4:3:7` | 11 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x431 bit 2 | Mathiu asked the commander to go when everyone was waiting | `VB5C4:0:12` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x432 bit 1 | Mathiu planned a decoy attack to rescue Warren and Viktor | `VB5C4:0:136` | 6 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x432 bit 2 | Scene following Mathiu's rescue plan has run in VB5C4 | `VB5C4:0:137` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x432 bit 4 | Mathiu planned attacking Shasarazade and promised 500 boats overnight | `VB5C4:0:13` | 27 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x432 bit 5 | Humphrey confessed to Mathiu his part in the Kalekka attack | `VB5C4:0:143` | 12 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x432 bit 6 | Gen visited Kamandol for tea the night before battle | `VB5CG:2:18` | 12 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x432 bit 7 | Cleo and Pahn talked about the hero the night before battle | `VB5C4:0:145` | 10 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x433 bit 0 | Kimberly, Tai Ho, and Yam Koo drank together the night before battle | `VB5CG:3:10` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x433 bit 2 | Sanchez found Flik thinking about Odessa the night before battle | `VB5C3:2:3` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x433 bit 3 | Krin talked about treasure in his sleep | `VB5CG:2:20` | 9 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x433 bit 4 | Liukan and Fukien worried about young lives before the battle | `VB5C3:0:23` | 11 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x433 bit 5 | Viktor gave the hero Gremio's hatchet before the big battle | `VB5C4:3:11` | 16 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x433 bit 7 | Cleo spoke with Sonya about Teo and the hero | `VB5CG:2:26` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x434 bit 0 | Mathiu insisted on going to battle despite Liukan's objection | `VB5C4:0:14` | 60 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x434 bit 1 | Flik reported to Mathiu that the troops were assembled | `VB5C4:8:2` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x434 bit 2 | Lepant urged the troops to fight for friends and families | `VB5C4:8:4` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x434 bit 3 | Warren addressed the troops about the people's anger | `VB5C4:8:5` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x434 bit 4 | A speaker explained why Windy sought the Rune of the Gate | `VB5C4:8:6` | 6 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x434 bit 5 | The 108 Stars of Destiny united and brought Gremio back | `VB5C4:8:7` | 21 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x434 bit 6 | Gen urged fixing what could be fixed before the last chance | `VB5BG:0:19` | 4 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x434 bit 7 | The commander gave the go-ahead for the final battle | `VB5C4:0:15` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x437 bit 1 | Gremio woke the hero and suggested consulting Mathiu | `VB5A2:0:3` | 5 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x437 bit 2 | Viktor and Cleo joined up for Mathiu's morning meeting | `VB5A2:0:13` | 3 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x437 bit 7 | Automatic scene in VB5C4 screen 0 has run | `VB5C4:0:150` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x439 bit 4 | Mathiu gave the party a letter for Leon Silverberg | `VB5C4:0:16` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x440 bit 1 | Someone offered to change party members at headquarters | `VB5A2:0:26` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x441 bit 0 | The new recruits celebrated with food at headquarters | `VB5A2:4:5` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x441 bit 2 | Ivanov has all seven paints and finished his painting | `VB5C3:0:8` use | 1 | Program | Verified ([E020](evidence-log.md#e020-read-the-castles-programs-and-the-trigger-conditions)) |
| 0x441 bit 3 | Kasios asked whether the hero came to hear him sing | `VB5C1:1:6` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x441 bit 4 | Ivanov handed over binoculars | `VB5C3:0:8` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B4 bit 0 | Marie opened her inn and asked for a good cook | `VB5A1:0:5` | 4 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4D5 bit 6 | The party's boat reached the whirlpool in zone 10 of the world map, while 0x4D5 bit 2 was clear | `VB5BG:2:2` use | 6 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x4DA bit 0 | Flik reported the crackdown, and attacking the Fortress of Garan was proposed | `VB5A2:0:32` | 28 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DB bit 0 | Gen and Kamandol offered a test ride on their high-speed boat | `VB5CG:0:2` | 11 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4E3 bit 0 | Kasumi reported Kasim Hazil's buildup, and seeking the Dragon Knights was agreed | `VB5C4:0:73` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FA bit 1 | Three months passed after the defeat of Kwanda Rosman's army | `VB5AG:0:0` | 68 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FA bit 2 | Flik learned of Odessa's death and argued about the new leader | `VB5A2:0:31` | 20 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FA bit 4 | Flik reported the crackdown, and attacking the Fortress of Garan was proposed | `VB5A2:0:32` | 24 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FA bit 5 | Flik reported the crackdown, and attacking the Fortress of Garan was proposed | `VB5A2:0:32` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FA bit 6 | Mathiu gave a letter and asked to recruit Kimberly and Tesla | `VB5C4:0:59` | 19 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FA bit 7 | Kimberly and Tesla produced the fake orders | `VB5C4:0:60` | 17 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FB bit 0 | Liukan brought an antitoxin, joined, and troop assembly came up | `VB5C4:0:61` | 31 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FB bit 1 | Liukan brought an antitoxin, joined, and troop assembly came up | `VB5C4:0:61` | 15 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FB bit 2 | Teo's troops appeared on the far shore, and the hero faced battle | `VB5C4:0:96` | 19 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FB bit 3 | A speaker described Windy, the Clan of the Gate, and the Soul Eater | `VB5C4:3:4` | 34 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FB bit 4 | Flik proposed getting Fire Spears from the secret factory | `VB5C4:0:29` | 30 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FB bit 5 | Gen and Kamandol offered a test ride on their high-speed boat | `VB5CG:0:2` | 24 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4FB bit 6 | Kasumi joined as the fight with General Teo approached | `VB5C4:0:95` | 26 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FB bit 7 | Scene after the boat launch has run in VB5CG | `VB5CG:0:3` | 8 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FC bit 0 | Teo's troops appeared on the far shore, and the hero faced battle | `VB5C4:0:96` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FC bit 1 | Mathiu asked the commander to order all troops to advance | `VB5C4:0:65` | 29 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FC bit 2 | Kasumi reported Kasim Hazil's buildup, and seeking the Dragon Knights was agreed | `VB5C4:0:73` | 25 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FC bit 3 | Lepant and others proposed attacking the Fortress of Lorimar | `VB5C4:0:105` | 12 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FC bit 4 | Lepant and others proposed attacking the Fortress of Lorimar | `VB5C4:0:105` | 33 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FC bit 5 | Gen, Kamandol, and others showed Mathiu's floating contraption made with Thrash | `VB5CG:0:9` | 14 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FC bit 6 | The 500 boats were ready and all forces moved across the ice | `VB5C4:0:75` | 44 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FC bit 7 | The 500 boats were ready and all forces moved across the ice | `VB5C4:0:75` | 24 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FD bit 0 | Gaspar offered his coin and dice gambling game | `VB5C1:0:18` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FD bit 1 | Tai Ho said he was tired and went to rest | `VB5CG:0:14` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4FD bit 6 | Talk event in VB5C4 after Flik's report has run | `VB5C4:0:24` | 26 | Script | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4FD bit 7 | Humphrey left the party | `VB5C4:0:25` | 6 | Script | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x4FE bit 0 | Nothing sets it. With it set, `VB5C4:0:19` runs and clears it | `VB5A2:0:15` use | 1 | None | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |

## Pirates' Fortress

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x439 bit 1 | Anji, Leonardo, and Kanak joined | `VB8:1:1` | 5 | Text | Verified ([E012](evidence-log.md#e012-run-a-story-event-a-chest-and-a-recruitment)) |
| 0x439 bit 2 | Tai Ho challenged Anji, leading to a fight with Anji's group | `VB8:1:3` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43B bit 5 | The party has visited Pirates' Fortress | `VB8:0:0` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x441 bit 5 | Tai Ho challenged Anji, leading to a fight with Anji's group | `VB8:1:3` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Dwarf Trail

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x424 bit 2 | Kuromimi complained that the dwarves keep the sickness cure secret | `VC1:8:2` | 3 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x425 bit 0 | The party returned from the Dwarves' Village too late | `VC1:5:4` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43B bit 6 | The party has visited Dwarf Trail | `VC1:0:0` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43C bit 2 | The party returned from the Dwarves' Village too late | `VC1:5:4` | 0 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C4 bit 3 | Treasure taken: Feather | `VC1:1:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C4 bit 4 | Treasure taken: Karate uniform | `VC1:2:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C4 bit 5 | Treasure taken: Sacrificial Buddha | `VC1:3:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C4 bit 6 | Treasure taken: Killer crystal | `VC1:4:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C4 bit 7 | Treasure taken: Guard robe | `VC1:5:5` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C5 bit 0 | Treasure taken: Medicine | `VC1:6:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C5 bit 1 | Treasure taken: Fortune rune piece | `VC1:7:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Village of the Dwarves

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x424 bit 3 | The dwarf chief challenged the party to steal the Running Water Root | `VC2:9:1` | 11 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x424 bit 6 | The dwarf chief accepted the party's story after the vault break-in | `VC2:9:4` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43B bit 7 | The party has visited Village of the Dwarves | `VC2:0:0` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x443 bit 2 | The dwarf chief challenged the party to steal the Running Water Root | `VC2:9:1` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Dwarves' vault

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x424 bit 4 | The party heard that an elf could not open the dwarves' vault | `VC3:0:3` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x424 bit 5 | Treasure taken: no item in the script | `VC3:32:1` | 15 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x428 bit 7 | Examined spot in VC3 screen 5, event 3 | `VC3:5:3` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x429 bit 0 | Examined spot in VC3 screen 5, event 5 | `VC3:5:5` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x429 bit 1 | Examined spot in VC3 screen 5, event 7 | `VC3:5:7` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x429 bit 2 | Automatic scene in VC3 screen 15, event 2 has run | `VC3:15:2` | 3 | Script | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x429 bit 3 | Automatic scene in VC3 screen 15, event 5 has run | `VC3:15:5` | 3 | Script | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x429 bit 4 | Automatic scene in VC3 screen 15, event 8 has run | `VC3:15:8` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x429 bit 5 | Automatic scene in VC3 screen 15, event 11 has run | `VC3:15:11` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x429 bit 6 | Automatic scene in VC3 screen 15, event 14 has run | `VC3:15:14` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x429 bit 7 | Automatic scene in VC3 screen 15, event 17 has run | `VC3:15:17` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42A bit 0 | Automatic scene in VC3 screen 15, event 20 has run | `VC3:15:20` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42A bit 1 | Automatic scene in VC3 screen 21, event 5 has run | `VC3:21:5` | 10 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42A bit 2 | Scene in VC3 screen 21 ran after all eight 42B flags were set | `VC3:21:15` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42B bit 0 | Step 1 of 8 on two floor plates, in the order that the program asks for. A wrong step clears all eight | `VC3:21:5`, `VC3:21:10` | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x42B bit 1 | Step 2 of 8 on two floor plates, in the order that the program asks for. A wrong step clears all eight | `VC3:21:5`, `VC3:21:10` | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x42B bit 2 | Step 3 of 8 on two floor plates, in the order that the program asks for. A wrong step clears all eight | `VC3:21:5`, `VC3:21:10` | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x42B bit 3 | Step 4 of 8 on two floor plates, in the order that the program asks for. A wrong step clears all eight | `VC3:21:5`, `VC3:21:10` | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x42B bit 4 | Step 5 of 8 on two floor plates, in the order that the program asks for. A wrong step clears all eight | `VC3:21:5`, `VC3:21:10` | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x42B bit 5 | Step 6 of 8 on two floor plates, in the order that the program asks for. A wrong step clears all eight | `VC3:21:5`, `VC3:21:10` | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x42B bit 6 | Step 7 of 8 on two floor plates, in the order that the program asks for. A wrong step clears all eight | `VC3:21:5`, `VC3:21:10` | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x42B bit 7 | Step 8 of 8 on two floor plates, in the order that the program asks for. A wrong step clears all eight | `VC3:21:5`, `VC3:21:10` | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x437 bit 3 | A battle in VC3 screen 29 took place | `VC3:29:2` | 1 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43C bit 0 | The party has visited Dwarves' vault | `VC3:0:0` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C5 bit 2 | Treasure taken: Sunbeam crystal | `VC3:5:11` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C5 bit 3 | Treasure taken: Magic robe | `VC3:10:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C5 bit 4 | Treasure taken: Blue ribbon | `VC3:10:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C5 bit 5 | Treasure taken: Medicine | `VC3:10:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C5 bit 6 | Treasure taken: Thunder rune piece | `VC3:15:23` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C5 bit 7 | Treasure taken: Pointed hat | `VC3:20:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C6 bit 0 | Treasure taken: Skill rune piece | `VC3:20:3` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C6 bit 1 | Treasure taken: Medicine | `VC3:20:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C6 bit 2 | Treasure taken: Mega medicine | `VC3:24:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C6 bit 3 | Treasure taken: 5,000 potch | `VC3:25:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C6 bit 4 | Treasure taken: Escape talisman | `VC3:26:4` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C6 bit 5 | Treasure taken: Defense rune piece | `VC3:31:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Village of the Elves

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x424 bit 1 | Valeria joined, and Sylvina stayed behind to wait for Kirkis | `VC4:0:5` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x425 bit 5 | Valeria warned the elves of Kwanda's plan and was ordered locked up | `VC4:1:9` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x425 bit 6 | Sylvina reproached Kirkis for leaving her behind | `VC4:9:2` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x426 bit 0 | An elder rejected outside help and had Kirkis and company arrested | `VC4:9:4` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x426 bit 1 | Valeria told the party in prison about the Burning Mirror | `VC4:11:1` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x426 bit 2 | Sylvina visited the prison, and the party resolved to reach the dwarves | `VC4:11:4` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43C bit 1 | The party has visited Village of the Elves | `VC4:0:0` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Burnt village of the Elves

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x425 bit 1 | Kirkis mourned the destruction and vowed to destroy the Burning Mirror | `VC5:0:5` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Pannu Yakuta

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x426 bit 4 | Kwanda threatened to burn the attackers | `VC6:14:2` | 24 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x426 bit 5 | Kwanda attacked the spread-out forces, then was taken by surprise | `VC6:14:6` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x426 bit 6 | The dwarves' Firewind Cannon struck, and the party entered Kwanda's castle | `VC6:0:9` | 7 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x427 bit 0 | Sylvina, Stallion, and others joined after the spell on the kobolds broke | `VC6:0:8` | 13 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x427 bit 1 | Kwanda confronted the hero, recognizing him as Teo's son | `VC6:14:7` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x427 bit 2 | Kwanda's Black Rune reacted violently when Kuromimi confronted him | `VC6:14:9` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x427 bit 3 | Kwanda was defeated, freed of the Black Rune, and joined | `VC6:14:4` | 18 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x437 bit 5 | A battle in VC6 screen 13 took place | `VC6:13:2` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43C bit 3 | The party has visited Pannu Yakuta | `VC6:0:0` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C6 bit 6 | Treasure taken: Thunder rune piece | `VC6:1:9` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C6 bit 7 | Treasure taken: Steel shield | `VC6:3:2` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C7 bit 0 | Treasure taken: Half armor | `VC6:4:6` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C7 bit 1 | Treasure taken: Gauntlet | `VC6:6:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C7 bit 2 | Treasure taken: Medicine | `VC6:8:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C7 bit 3 | Treasure taken: Old Book Vol. 1 | `VC6:9:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C7 bit 4 | Treasure taken: Gale crystal | `VC6:10:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Antei

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43C bit 4 | The party has visited Antei | `VD1:0:42` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B5 bit 0 | Esmeralda met the leader and assumed she would be kidnapped for ransom | `VD1:7:2` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D7 bit 0 | Kimberly met the party in her workplace before receiving any letter | `VD1:1:1` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D7 bit 1 | Nothing sets it. With it set, `VD1:1:2` doesn't run | `VD1:1:2` use | 1 | None | Verified ([E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x4D7 bit 2 | Kimberly received Mathiu's letter and joined in exchange for dinner with Flik | `VD1:1:0` | 12 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D7 bit 3 | Tesla dropped his false identity as Albert and joined | `VD1:5:0` | 14 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D7 bit 4 | Flik paid for Vincent's unpaid meal and lost 200 bits | `VD1:0:0` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D7 bit 5 | Flik paid for Vincent's unpaid meal and lost 200 bits | `VD1:0:0` | 4 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4D7 bit 6 | The party washed dishes because of the swindler Vincent | `VD1:6:0` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D7 bit 7 | Mina said she was going ahead to the castle | `VD1:0:12` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E9 bit 4 | Talk event in VD1 screen 0, event 30 has run | `VD1:0:30` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Teien

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43C bit 5 | The party has visited Teien | `VD2:0:24` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x442 bit 0 | The party was offered a boat ride from VD2 | `VD2:0:16` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x442 bit 1 | The party was offered a boat ride from VD2 | `VD2:0:16` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x442 bit 2 | The party was offered a boat ride from VD2 | `VD2:0:16` | 5 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x442 bit 3 | The party was offered a boat ride from VD2 | `VD2:0:16` | 8 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x442 bit 4 | The party was offered a boat ride from VD2 | `VD2:0:16` | 10 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CF bit 5 | Treasure taken: Blinking Mirror | `VD2:4:5` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CF bit 6 | Treasure taken: Mega medicine | `VD2:4:6` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4D4 bit 0 | Gen dismissed the Liberation Army, saying only boats interest him | `VD2:1:0` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D4 bit 1 | Gen agreed to tackle the Dunan Rapids and joined the party | `VD2:1:2` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D4 bit 2 | Gen agreed to tackle the Dunan Rapids and joined the party | `VD2:1:2` | 10 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D4 bit 3 | Gen and Kamandol bickered, and Kamandol offered a way past the rapids | `VD2:0:0` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D4 bit 4 | Kamandol showed his oil-burning engine and joined the party | `VD2:2:0` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D4 bit 5 | Kamandol showed his oil-burning engine and joined the party | `VD2:2:0` | 21 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Rikon

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x439 bit 7 | Lotte asked for help finding her cat Mina | `VD3:4:4` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43C bit 6 | The party has visited Rikon | `VD3:0:22` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x443 bit 4 | Someone recalled a time Jabba failed to appraise an item | `VD3:0:13` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B5 bit 5 | Automatic castle scene in VD3 screen 0 has run | `VD3:0:17` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B5 bit 6 | Automatic castle scene in VD3 screen 0 has run | `VD3:0:17` | 1 | Script | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x4D5 bit 0 | The party arrived with Kamandol's equipment, and Gen and Kamandol unloaded it | `VD3:0:2` | 21 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D5 bit 1 | Gremio reflected on caring for the hero while the others slept | `VD3:4:0` | 12 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D5 bit 2 | Gen and Kamandol finished working through the night and showed the result | `VD3:0:5` | 11 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D5 bit 3 | The hero was again offered the choice to board the boat | `VD3:0:7` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D5 bit 4 | Viktor and Gremio concluded an ordinary boat could not go farther | `VD3:0:1` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D5 bit 5 | The hero was offered the choice to board a boat in VD3 | `VD3:0:0` | 6 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Soniere

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43C bit 7 | The party has visited Soniere | `VD5:0:10` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C8 bit 0 | Treasure taken: Silver necklace | `VD5:1:9` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4C8 bit 1 | Treasure taken: Old Book Vol. 6 | `VD5:1:10` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4C8 bit 2 | Treasure taken: Antitoxin | `VD5:6:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4C8 bit 3 | Treasure taken: Sound setting 0 | `VD5:7:14` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4C8 bit 4 | Treasure taken: Half helmet | `VD5:7:15` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4D8 bit 0 | The party got past an Imperial soldier by claiming Milich's orders | `VD5:0:1` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D8 bit 1 | Flik and the party rescued Liukan from his cell | `VD5:7:0` | 23 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4D8 bit 2 | Milich unleashed man-eating spores on the party during the prison rescue | `VD5:1:0` | 50 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D8 bit 3 | Automatic scene in VD5 screen 1 has run | `VD5:1:13` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D8 bit 4 | An Imperial guard challenged the party and started a battle | `VD5:7:1` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D8 bit 5 | A second Imperial guard blocked the party and started a battle | `VD5:7:4` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D8 bit 6 | A third Imperial guard questioned the party and started a battle | `VD5:7:7` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D8 bit 7 | A nervous fourth Imperial guard challenged the party to a battle | `VD5:7:10` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F2 bit 0 | Follow-up to the first prison guard battle in VD5 has run | `VD5:7:2` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F2 bit 1 | Follow-up to the second prison guard battle in VD5 has run | `VD5:7:5` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F2 bit 2 | Follow-up to the third prison guard battle in VD5 has run | `VD5:7:8` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F2 bit 3 | Follow-up to the fourth prison guard battle in VD5 has run | `VD5:7:11` | 3 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Scarleticia

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43D bit 0 | The party has visited Scarleticia | `VD6:0:27` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C7 bit 5 | Treasure taken: Red paint | `VD6:2:2` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4C7 bit 6 | Treasure taken: Magic robe | `VD6:2:3` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4C7 bit 7 | Treasure taken: Spark crystal | `VD6:3:2` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4D9 bit 0 | Milich was defeated, spared, and recruited before Stallion reported an Imperial attack | `VD6:0:0` | 60 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D9 bit 1 | The hero examined the portrait of Milich | `VD6:2:8` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D9 bit 2 | Viktor and Flik joined the party and Mathiu asked for the rest | `VD6:0:11` | 23 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D9 bit 3 | Viktor declared the party ready to set out | `VD6:0:12` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4D9 bit 4 | Treasure taken: Window setting 1 | `VD6:4:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4D9 bit 5 | Treasure taken: Magic rune piece | `VD6:4:1` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |

## Northern Checkpoint

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x42A bit 7 | Mathiu asked Griffith to help sneak into Moravia Castle with a ruse | `VD7:0:20` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x431 bit 3 | Griffith learned the Liberation Army was attacking and stalled for time | `VD7:0:4` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x431 bit 4 | Griffith surrendered and agreed to join the Liberation Army | `VD7:0:6` | 14 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x432 bit 3 | Mathiu asked Griffith to help sneak into Moravia Castle with a ruse | `VD7:0:20` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43D bit 1 | The party has visited Northern Checkpoint | `VD7:0:27` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B9 bit 7 | Max and Sancho offered to help the Liberation Army and asked to join | `VD7:0:25` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C8 bit 5 | Treasure taken: Old Book Vol. 7 | `VD7:0:2` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |

## Lorimar

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43D bit 4 | The party has visited Lorimar | `VE4:0:27` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DE bit 0 | Kasumi scouted after getting no answer, and Viktor joined the party | `VE4:0:0` | 29 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DE bit 1 | Cleo joined the party to help scout ahead | `VE4:0:5` | 15 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DE bit 2 | Mathiu headed back to the castle and urged caution | `VE4:0:8` | 9 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DE bit 3 | The hero was asked whether to change something after Cleo joined | `VE4:0:6` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DE bit 4 | Mathiu asked the hero to confirm the party lineup | `VE4:0:7` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Dragon's Den

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43D bit 6 | The party has visited Dragon's Den | `VF1:0:13` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C8 bit 6 | Treasure taken: Goldlet | `VF1:2:0` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C8 bit 7 | Treasure taken: Old Book Vol. 5 | `VF1:4:0` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C9 bit 0 | Treasure taken: Power gloves | `VF1:7:0` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E3 bit 1 | A gatekeeper refused Humphrey entry to the Dragon Knights' domain | `VF1:0:0` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E3 bit 2 | Vincent showed the party a hidden way into the Dragon Knights' domain | `VF1:0:2` | 16 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E3 bit 3 | Milia found the party near sleeping dragons and agreed to inform Joshua | `VF1:8:0` | 16 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E3 bit 4 | Liukan found the dragons were poisoned and asked for antidote ingredients | `VF1:8:4` | 9 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Warriors' Village

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43D bit 2 | The party has visited Warriors' Village | `VE1:0:54` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B6 bit 5 | Marco challenged the hero to win 5000 bits to recruit him | `VE1:0:42` | 0 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B6 bit 6 | The hero won 5,000 potch or more at the coin game, after the challenge of 0x4B6 bit 5 | `VE1:0:41` use | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on), [E042](evidence-log.md#e042-test-the-limits-that-only-the-code-showed)) |
| 0x4B6 bit 7 | Marco kept his promise and joined | `VE1:0:41` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DC bit 2 | Player interaction in VE1 screen 0 event 49 has happened | `VE1:0:49` | 5 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DF bit 0 | The party met Hix, Tengaar, and Zorak in the Warriors' Village | `VE1:0:0` | 21 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DF bit 1 | Zorak told how Neclord had been threatening the villages for women | `VE1:1:0` | 21 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DF bit 2 | Tengaar asked about Cleo, who was talking with Hix | `VE1:1:5` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DF bit 3 | Cleo encouraged Hix, who felt too weak to fight | `VE1:1:3` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DF bit 4 | Viktor and Cleo greeted the hero in the morning | `VE1:1:9` | 46 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DF bit 6 | Neclord came for Tengaar and Viktor attacked him | `VE1:0:5` | 13 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DF bit 7 | Viktor asked whether someone had come to their senses | `VE1:1:11` | 13 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4E0 bit 0 | The party showed Zorak the talking sword as a wedding invitation arrived | `VE1:0:17` | 45 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E0 bit 1 | Hix explained that as a novice he may not go to war | `VE1:0:18` | 0 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E0 bit 2 | Tengaar agreed to go with Neclord to protect the villagers | `VE1:0:6` | 37 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Qlon

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43D bit 3 | The party has visited Qlon | `VE2:0:16` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B6 bit 1 | Zen the gardener asked for red, blue, and yellow flower seeds | `VE2:0:4` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CB bit 3 | Treasure taken: Crimson Cape | `VE2:5:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CB bit 4 | Treasure taken: Flowing crystal | `VE2:7:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CB bit 5 | Treasure taken: Medicine | `VE2:7:1` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CB bit 6 | Treasure taken: Head gear | `VE2:8:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CB bit 7 | Treasure taken: Escape talisman | `VE2:8:1` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CC bit 0 | Treasure taken: Old Book Vol. 2 | `VE2:9:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CC bit 1 | Treasure taken: Window crystal | `VE2:10:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CC bit 2 | Treasure taken: no item in the script | `VE2:11:0` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CC bit 3 | Treasure taken: War scroll | `VE2:13:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CC bit 4 | Treasure taken: Medicine | `VE2:16:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CC bit 5 | Treasure taken: Silverlet | `VE2:16:1` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CC bit 6 | Treasure taken: Mega medicine | `VE2:19:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CC bit 7 | Treasure taken: Skill rune piece | `VE2:19:1` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CF bit 2 | The party picked up Old Book Vol. 3 | `VE2:1:7` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E1 bit 0 | Fukien explained the 108 Stars and joined to help against Neclord | `VE2:1:0` | 9 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E1 bit 1 | Fukien led the party to the entrance of the Cave of the Past | `VE2:0:0` | 19 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E1 bit 2 | The talking sword cursed the party as Viktor awakened it | `VE2:22:0` | 21 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E1 bit 3 | The party returned from the past without Ted | `VE2:23:0` | 7 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4E1 bit 4 | Viktor agreed to pull out the talking sword to fight Neclord | `VE2:22:4` | 30 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E1 bit 5 | Automatic scene transition in VE2 screen 0 has run | `VE2:0:12` | 1 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E1 bit 6 | Follow-up to getting Old Book Vol. 3 has run | `VE2:1:8` | 2 | Script | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |

## Neclord's Castle

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43D bit 5 | The party has visited Neclord's Castle | `VE6:0:31` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CD bit 0 | Treasure taken: Sound setting 1 | `VE3:6:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CD bit 1 | Treasure taken: Antitoxin | `VE3:7:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CD bit 2 | Treasure taken: Medicine | `VE3:8:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CD bit 3 | Treasure taken: Earth boots | `VE3:12:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CD bit 4 | Treasure taken: Green paint | `VE3:13:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CD bit 5 | Treasure taken: Antitoxin | `VE3:16:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CD bit 6 | Treasure taken: Earth rune piece | `VE3:17:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CD bit 7 | Treasure taken: Magic rune piece | `VE3:18:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CE bit 0 | Treasure taken: Cape of Darkness | `VE3:19:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CE bit 1 | Treasure taken: Rage crystal | `VE3:23:15` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CE bit 2 | Treasure taken: Full helmet | `VE3:24:1` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4D6 bit 2 | Player interaction in VE3 screen 1 event 5 has happened | `VE3:1:5` | 4 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E2 bit 0 | Neclord barred the wedding guests, and Hix earned his sword name and joined | `VE6:0:0` | 44 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E2 bit 1 | Viktor and Hix confronted Neclord to save Tengaar | `VE3:23:0` | 34 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E2 bit 2 | Tengaar joined after Neclord's defeat, and Viktor left to visit family graves | `VE6:0:22` | 58 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4E2 bit 3 | The painting "King of the Night" was examined | `VE3:5:3` | 5 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4E2 bit 4 | Viktor defeated Neclord, and Hix was reunited with Tengaar | `VE3:23:1` | 17 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E2 bit 5 | Zorak begged the hero to save Tengaar | `VE6:0:19` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E2 bit 6 | The painting "Peasant Girl" was examined | `VE3:5:0` | 2 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4E2 bit 7 | The painting "Chestnut Tree" was examined | `VE3:5:1` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F1 bit 0 | The painting "Girl in the Early Afternoon" was examined | `VE3:5:2` | 2 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4F1 bit 1 | The painting "King of the Night" was examined | `VE3:5:3` | 1 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4F1 bit 2 | The painting "Girl in the Early Afternoon" was examined | `VE3:5:2` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F1 bit 3 | Automatic scene in VE3 screen 4 has run | `VE3:4:5` | 5 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F1 bit 4 | Automatic scene in VE3 screen 10 has run | `VE3:10:4` | 7 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F1 bit 5 | Automatic scene in VE3 screen 21 has run | `VE3:21:3` | 8 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F1 bit 7 | Neclord barred the wedding guests, and Hix earned his sword name and joined | `VE6:0:0` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Seek Valley

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x4C9 bit 1 | Treasure taken: Master robe | `VF2:1:0` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C9 bit 2 | Treasure taken: Sound setting 2 | `VF2:8:1` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C9 bit 3 | Treasure taken: Mega medicine | `VF2:8:0` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C9 bit 4 | Treasure taken: Gold necklace | `VF2:10:0` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C9 bit 5 | Treasure taken: Cyclone crystal | `VF2:9:5` | 1 | Object | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E5 bit 0 | The party reached Seek Valley to look for moonlight weed | `VF2:0:0` | 25 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4E5 bit 2 | Automatic scene transition in VF2 screen 0 has run | `VF2:0:1` | 5 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E5 bit 4 | The party reached Seek Valley to look for moonlight weed | `VF2:0:0` | 7 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4E5 bit 7 | A battle surprised Flik in Seek Valley | `VF2:9:0` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E6 bit 4 | Player interaction in VF2 screen 1 has happened | `VF2:1:2` | 6 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Dragon Knights' Fortress

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x42A bit 3 | Joshua joined, and Futch left the Dragon's Den to join too | `VF3:2:13` | 18 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x439 bit 0 | Joshua reported that Futch went alone to Gregminster for the black dragon orchid | `VF3:2:5` | 0 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43D bit 7 | The party has visited Dragon Knights' Fortress | `VF3:0:15` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CF bit 3 | Treasure taken: Window setting 2 | `VF3:2:21` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CF bit 4 | The party picked up Old Book Vol. 4 | `VF3:2:22` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E4 bit 1 | Humphrey introduced the party to Joshua, and Liukan agreed to examine the dragons | `VF3:2:1` | 9 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E4 bit 3 | Humphrey introduced the party to Joshua, and Liukan agreed to examine the dragons | `VF3:2:1` | 15 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E4 bit 4 | Joshua reported that Futch went alone to Gregminster for the black dragon orchid | `VF3:2:5` | 10 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E4 bit 5 | Futch woke and learned the antidote had needed Black's liver | `VF3:2:9` | 29 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E4 bit 6 | Humphrey and Flik noted that an alliance was not yet committed | `VF3:1:0` | 17 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4E4 bit 7 | Joshua joined, and Futch left the Dragon's Den to join too | `VF3:2:13` | 10 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F0 bit 0 | The party was offered a flight to Seek Valley on Thrash | `VF3:0:3` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F0 bit 1 | Automatic scene in VF3 screen 0 event 0 has run | `VF3:0:0` | 4 | Script | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4F0 bit 4 | The party was offered a flight to Seek Valley on Thrash | `VF3:0:3` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F0 bit 5 | Joshua joined, and Futch left the Dragon's Den to join too | `VF3:2:13` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F0 bit 6 | The party was offered a flight home on Thrash | `VF3:0:2` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F0 bit 7 | Follow-up to getting Old Book Vol. 4 has run | `VF3:2:23` | 2 | Script | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |

## Flying Garden

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x4E6 bit 0 | Futch told Black to wait and went off alone | `VA9:0:0` | 7 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E6 bit 1 | Futch told Black to wait and went off alone | `VA9:0:0` | 11 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E6 bit 2 | The Emperor caught Futch picking a black dragon orchid and let him go | `VA9:1:2` | 11 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E6 bit 3 | Windy attacked Futch, who was leaving with the black dragon orchid | `VA9:0:3` | 17 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Kirov

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43E bit 0 | The party has visited Kirov | `VG1:0:50` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x443 bit 0 | The hero was offered the choice to board a boat in VG1 | `VG1:0:43` | 4 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x443 bit 3 | The hero was offered the choice to board a boat in VG1 | `VG1:0:43` | 1 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4B6 bit 2 | The hero tasted the stew | `VG1:2:0` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B7 bit 0 | Sarah agreed to join if the hero brings her soap | `VG1:0:25` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B7 bit 1 | Someone offered Sarah's soap in exchange for soy sauce | `VG1:0:12` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B7 bit 2 | Someone offered soy sauce in exchange for salt during Sarah's errand | `VG1:0:16` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B7 bit 3 | Someone offered salt in exchange for a yardstick during Sarah's errand | `VG1:0:20` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B7 bit 4 | Someone offered a yardstick in exchange for sugar during Sarah's errand | `VG1:5:6` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B7 bit 5 | Georges challenged the hero to a game to recruit him | `VG1:5:9` | 0 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4B7 bit 6 | The hero beat one of the card game's four set times, after the challenge of 0x4B7 bit 5 | `VG1:5:8` use | 1 | Program | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on), [E042](evidence-log.md#e042-test-the-limits-that-only-the-code-showed)) |
| 0x4B7 bit 7 | Georges lost the game and joined | `VG1:5:8` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DC bit 0 | Kun To agreed to lend Tai Ho ten boats and joined | `VG1:6:0` | 17 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DC bit 1 | Mose and Ronnie finished loading and joined | `VG1:0:0` | 25 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Kalekka

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x439 bit 3 | Leon remarked on how the Liberation Army had grown | `VG2:3:1` | 1 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43E bit 1 | The party has visited Kalekka | `VG2:0:16` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4C9 bit 6 | Treasure taken: Old Book Vol. 8 | `VG2:1:3` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4C9 bit 7 | Treasure taken: Flower painting | `VG2:2:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CA bit 0 | Treasure taken: Sound crystal | `VG2:4:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CA bit 1 | Treasure taken: Earth rune piece | `VG2:5:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4DD bit 0 | Automatic scene transition in VG2 screen 0 has run | `VG2:0:8` | 1 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DD bit 1 | First of three short noise events in VG2 has fired | `VG2:0:2` | 3 | Script | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4DD bit 2 | Second of three short noise events in VG2 has fired | `VG2:0:3` | 3 | Script | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4DD bit 3 | Third of three short noise events in VG2 has fired | `VG2:0:4` | 3 | Script | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |

## Secret factory

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43E bit 2 | The party has visited Secret factory | `VG3:0:8` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CA bit 2 | Treasure taken: Window setting 0 | `VG3:1:7` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4DB bit 1 | Ronnie confronted Ledon and Kessler and learned who the hero was | `VG3:0:2` | 5 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DB bit 2 | Kessler joined after being chased off the mountain | `VG3:0:0` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DB bit 3 | Ledon joined and went ahead down the mountain | `VG3:0:1` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4DB bit 4 | Ronnie complained the party was late and pointed them to Mose | `VG3:1:0` | 2 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4DB bit 5 | Mose learned of Odessa's fate and handed over the Fire Spears | `VG3:1:2` | 12 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Moravia

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x42A bit 5 | Someone angrily vowed revenge after hearing about the Fortress of Rakan | `VH1:0:7` | 12 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42A bit 6 | Griffith got inside by presenting Mathiu as his prisoner | `VH1:0:5` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42C bit 0 | Griffith said the prison was on the castle's top floor | `VH1:1:4` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42C bit 1 | The party freed Warren from the prison, and he joined | `VH1:13:2` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x42C bit 2 | Mathiu trapped Kasim with decoy attacks and asked him to surrender | `VH1:5:1` | 30 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x437 bit 0 | Krin got the party across an obstacle | `VH1:6:6` | 2 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x43E bit 3 | The party has visited Moravia | `VH1:0:4` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CA bit 3 | Treasure taken: Taikioku wear | `VH1:2:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CA bit 4 | Treasure taken: Mega medicine | `VH1:11:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CA bit 5 | Treasure taken: Needle | `VH1:12:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CA bit 6 | Treasure taken: Mother earth crystal | `VH1:13:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CE bit 3 | Treasure taken: Pink paint | `VH1:1:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |

## Shasarazade

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x433 bit 6 | Sanchez admitted to being the Emperor's spy, and Mathiu was badly injured | `VS2:0:6` | 18 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x43E bit 4 | The party has visited Shasarazade | `VS2:0:23` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CA bit 7 | Treasure taken: Chaos shield | `VS1:2:11` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CB bit 0 | Treasure taken: Guard ring | `VS1:4:2` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CB bit 1 | Treasure taken: Master garb | `VS1:4:3` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CB bit 2 | Treasure taken: Thunder crystal | `VS1:6:5` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4D0 bit 0 | Treasure taken: Mega medicine | `VS1:7:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4EA bit 1 | Mathiu had the oil barrels unloaded and Viktor joined to infiltrate | `VS2:0:0` | 19 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4EA bit 2 | Viktor went to close the floodgate before burning the fortress | `VS1:6:0` | 38 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4EA bit 3 | Sonya confronted the hero as the oil caught fire and attacked | `VS1:2:0` | 14 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4EA bit 4 | Sanchez admitted to being the Emperor's spy, and Mathiu was badly injured | `VS2:0:6` | 25 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4EA bit 5 | Sonya was defeated, and Viktor stopped her from dying | `VS1:2:1` | 37 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4EA bit 6 | Mathiu urged the hero to be careful | `VS2:0:1` | 5 | Text | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4EA bit 7 | Viktor found someone and a battle started | `VS1:6:2` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4F4 bit 0 | Mathiu asked whom the hero would take along | `VS2:0:2` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Liukan's hermitage

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x43E bit 5 | The party has visited Liukan's hermitage | `VD4:0:8` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CF bit 7 | Treasure taken: Black paint | `VD4:1:0` | 1 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4D6 bit 0 | Milich took Liukan away to Soniere Prison | `VD4:0:0` | 18 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |

## Areas with no name in the load menu

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x431 bit 5 | Scene in VB5I0 screen 0 has run | `VB5I0:0:1` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x431 bit 6 | Automatic scene in VB5I2 screen 0 has run | `VB5I2:0:1` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x431 bit 7 | Automatic scene in VB5I3 screen 0 has run | `VB5I3:0:1` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x432 bit 0 | Automatic scene in VB5I4 screen 0 has run | `VB5I4:0:1` | 0 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x433 bit 1 | Tengaar and Hix talked under the moon | `VB9:0:3` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x435 bit 0 | Yuber was told of the Liberation Army's arrival and scoffed | `VAAD:0:1` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x435 bit 1 | Leknaat used the Rune of the Gate to send away the monsters | `VAAD:1:1` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x435 bit 2 | Yuber learned that the monsters were vanishing | `VAAD:0:2` | 2 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x435 bit 3 | Joshua lent Leknaat power through the Dragon Rune | `VAAD:1:2` | 3 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x435 bit 4 | Yuber ordered an advance despite losing the monsters | `VAAD:0:3` | 37 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x435 bit 5 | Hanzo and the Rokkaku ninjas emerged, and Yuber conceded defeat | `VAAD:1:4` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x435 bit 6 | Kasumi was reunited with Chief Hanzo, who had survived | `VAAD:1:5` | 16 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x435 bit 7 | Pahn stayed behind to duel Teo and cover the retreat | `VB7D:0:1` | 8 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x436 bit 0 | Pahn bested Teo in their duel, and Teo retreated | `VB7D:0:1` | 2 | Program | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x436 bit 1 | Pahn refused to return to the Empire and fell to Teo | `VB7D:0:1` | 2 | Program | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x436 bit 2 | Teo's army was defeated, and Teo challenged the hero to a duel | `VB7D:1:1` | 6 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4CE bit 7 | Treasure taken: Champion's crystal | `VI1:2:1` | 2 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CF bit 0 | Treasure taken: Mega medicine | `VI1:3:8` | 2 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4CF bit 1 | Treasure taken: Boar crystal | `VI1:0:21` | 2 | Object | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4E5 bit 1 | Ted returned the Soul Eater rune, and the party got moonlight weed | `VF4:0:0` | 25 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E7 bit 0 | Viktor and Cleo found themselves thrown out of the cave | `VI1:0:0` | 4 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E7 bit 1 | Automatic scene in VI1 screen 0 event 3 has run | `VI1:0:3` | 2 | Script | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E7 bit 2 | Automatic scene in VI1 screen 0 event 4 has run | `VI1:0:4` | 2 | Script | Verified ([E022](evidence-log.md#e022-run-30-events-and-compare-their-flags)) |
| 0x4E7 bit 3 | The party met a young Ted and his grandfather, the Village Chief | `VI1:0:5` | 13 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |
| 0x4E7 bit 4 | The Village Chief asked about a woman and told the party to leave | `VI1:0:7` | 13 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E7 bit 5 | Windy appeared while the Village Chief was turning the party away | `VI1:3:0` | 17 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E7 bit 6 | Windy demanded the Soul Eater from the Village Chief | `VI1:0:8` | 20 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E7 bit 7 | The Village Chief passed the Soul Eater to Ted and sent him fleeing | `VI1:3:5` | 31 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E9 bit 0 | The party faced Yuber and realized they were 300 years in the past | `VI2:0:0` | 16 | Text | Verified ([E023](evidence-log.md#e023-run-555-events-with-run-events)) |
| 0x4E9 bit 1 | Cleo told Ted he must go on alone, and the party left him | `VI2:0:1` | 6 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4E9 bit 2 | Cleo told Ted he must go on alone, and the party left him | `VI2:0:1` | 2 | Text | Verified ([E024](evidence-log.md#e024-trace-the-events-that-failed)) |
| 0x4E9 bit 3 | Cleo told Ted he must go on alone, and the party left him | `VI2:0:1` | 2 | Text | Verified ([E025](evidence-log.md#e025-walk-to-the-events-that-were-left)) |

## Flags that the program sets

These flags come from the game's code ([E017](evidence-log.md#e017-read-the-visibility-lists-the-army-battles-and-the-other-fields-in-the-code)), and no script names them. Scripts switch those of 0x43A by a number instead, as they do bit 7, which turns the screen red:

| Flag | What it records | Status |
| --- | --- | --- |
| 0x438 bits 0 to 3 | The window types of the items Window setting 0 to 3 can be chosen. Opening the window menu sets the bits and takes the items | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices), [E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x438 bits 4 to 7 | The same, for the melodies of Sound setting 0 to 3 | Verified ([E018](evidence-log.md#e018-test-the-castle-level-the-must-stay-list-the-shops-bits-and-the-menu-choices), [E026](evidence-log.md#e026-see-the-programs-own-flags-go-on)) |
| 0x43A bit 0 | A white mist covers the screen. Script command 0x42 sets it with 0x00 and clears it with 0x01, such as in `VB2:0:24` | Verified ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)) |
| 0x43A bit 1 | The Escape talisman works here. Script command 0x42 sets it with 0x11 and clears it with 0x12, such as in `VA7:0:5` | Verified ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)) |
| 0x43A bit 2 | The main menu doesn't open. Script command 0x42 switches it with 0x13, such as in `VE1:1:9` | Verified ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)) |
| 0x43A bit 3 | The next area starts without its music. Then the bit goes off. Script command 0x42 switches it with 0x14, such as in `VA1:17:1` | Verified ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)) |
| 0x43A bit 4 | The game is to store the hero's position at 0x288. It does so a frame later, and the bit goes off. Script command 0x42 switches it with 0x15, such as in `VB5C4:0:19` | Verified ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)) |
| 0x43A bit 5 | The next door plays another sound, 0x547. Then the bit goes off. Script command 0x42 switches it with 0x16, such as in `VF3:1:7` | Verified ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)) |
| 0x43A bit 6 | The screen shakes. Script command 0x42 switches it with 0x17, such as in `VAD:9:24` | Verified ([E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names)) |
| 0x43F bit 6 | Random fights are off. The world map clears it. Script command 0x42 switches it with 0x19, such as in `VB3:20:8` | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on), [E033](evidence-log.md#e033-test-the-flags-that-no-script-or-program-names), [E036](evidence-log.md#e036-search-again-for-what-the-first-searches-missed)) |
| 0x440 bit 2 | The next area plays sound 0x549, and clears it. Script command 0x42 switches it with 0x1B | Verified ([E026](evidence-log.md#e026-see-the-programs-own-flags-go-on), [E035](evidence-log.md#e035-load-every-place-and-the-last-untested-values)) |
