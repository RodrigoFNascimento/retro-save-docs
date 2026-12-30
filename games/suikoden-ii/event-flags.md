# Event flags: Suikoden II

This page lists the 1,542 event flags that the disc's event scripts and programs use, for the North American release. 1,452 of them are set by scripts, and 58 only by programs. Nothing on the disc sets the other 32.

Read the tables this way:

- **Flag:** the save offset of the byte, and the bit in it. Bit 0 is the lowest, mask 0x01. Flags up to 0x21A8 belong to `event_flags`, and those from 0x21B1 to `chest_flags`.
- **What it records:** what has happened when the bit is set.
- **Event:** the event that explains it best, as area file, screen, and event number, for [`suikoden-ii-events`](../../docs/tooling-events.md#list-what-suikoden-iis-event-scripts-do), and how many other events set it too.
- **Tests:** how many conditions in triggers and scripts test it.
- **Basis:** where the description comes from. *Text*: the event's dialogue. *Object*: the item that a chest or a spot gives. *Script*: only the event's place and trigger, because it shows no text.
- **Status:** what the experiments showed ([E030](evidence-log.md#e030-read-the-event-scripts-and-run-the-events), [E033](evidence-log.md#e033-read-the-branches-of-the-scripts-and-run-the-events-again), [E034](evidence-log.md#e034-run-the-last-scenes-that-scripts-set-flags-in), and [E035](evidence-log.md#e035-find-what-sets-the-rest-of-the-event-flags-and-run-the-programs)). What a flag records always comes from reading the event.
  - *Verified*: the flag went on as its event ran in the game from its own trigger. For a flag that nothing sets, an event that tests it ran with the flag one way and not the other.
  - *Verified, helped*: the flag went on too, but the test helped the scene by a write to RAM. It showed someone whom an earlier scene brings, chose the branch of the script, stepped the script past a command that stood still, replaced something that the scene loads, wrote the winnings or the HP of a battle or a game, or started it.
  - *Read: verified*: for a flag that programs set, an event that tests it ran with the flag one way and not the other. That the program sets it was read from its code.
  - *Hypothesized*: read from the script or the code only.
  - *Unknown*: nothing tests the flag.

The areas `VJ18` and `VJ20` to `VJ24` were left out of the game. No area, world map, or program leads to them, and some of their battles are missing from the disc ([E034](evidence-log.md#e034-run-the-last-scenes-that-scripts-set-flags-in), [E035](evidence-log.md#e035-find-what-sets-the-rest-of-the-event-flags-and-run-the-programs)). A real save doesn't have the flags that only their events set.

The descriptions come from messages that don't name who speaks. Where the text doesn't make it clear, the description says "someone".

The scripts name a flag by the number of its byte and a mask. Byte N is at 0x20A9 + N, or at 0x21B1 + N for the second list.

The other 714 bits of the two lists have no use that was found, except that the scripts clear 12 of them together with others of their bytes. This leaves out the eight of 0x21A8, which record nothing: the text of a message sets and clears them to tell a script how far the scene is, and the scripts wait for them. `suikoden-ii-events` lists their uses too. The code that shows messages also keeps two bits of 0x21A7 for itself.

## Banner

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20DA bit 0 | The party found: Alert | `VF05:0:12` | 2 | Object | Verified |
| 0x20DA bit 1 | The party found: Seed Potato | `VF05:3:4` | 2 | Object | Verified |
| 0x20E6 bit 1 | The hero was told a mountain path leads to the Toran Republic | `VF05:0:48` | 6 | Text | Verified |
| 0x20E7 bit 4 | Valeria came to help, and warned that the Highland Army was near | `VF05:0:71` and 1 more | 34 | Text | Verified |
| 0x20E8 bit 1 | Someone apologetically stopped the hero from passing through | `VF05:0:61` and 3 more | 5 | Text | Verified |
| 0x20E8 bit 2 | The party talked to or examined someone or something on screen 0 | `VF05:0:56` and 1 more | 2 | Script | Verified, helped |
| 0x20E8 bit 3 | A boy proposed yelling for help from a hill to scare someone | `VF05:0:59` and 1 more | 2 | Text | Verified, helped |
| 0x20E8 bit 4 | A boy proposed yelling for help from a hill to scare someone | `VF05:0:59` and 1 more | 9 | Text | Verified |
| 0x20E8 bit 5 | The boy from the inn was heard screaming to distract a guard | `VF05:0:65` and 1 more | 9 | Text | Verified |
| 0x20E8 bit 6 | Someone begged the young lord to help Ko | `VF05:0:68` and 1 more | 2 | Text | Verified, helped |
| 0x20E8 bit 7 | Someone begged the young lord to help Ko | `VF05:0:68` and 3 more | 21 | Text | Verified |
| 0x20E9 bit 0 | The young lord was begged to save Ko from the hills | `VF05:1:19` and 3 more | 15 | Text | Verified |
| 0x20EA bit 4 | Farewells were made as the Young Master stayed behind in Gregminster | `VF05:0:69` and 1 more | 19 | Text | Verified |

## Banner Pass

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20DF bit 5 | Varkas of the Border Patrol stopped the party, then offered an escort | `VF07:4:6` and 8 more | 0 | Text | Verified |
| 0x20E0 bit 0 | The party reached a spot on screen 4 | `VF06:4:2` | 0 | Script | Verified |
| 0x20E6 bit 2 | Varkas of the Border Patrol stopped the party, then offered an escort | `VF07:4:6` and 3 more | 4 | Text | Verified |
| 0x20E6 bit 3 | Varkas of the Border Patrol stopped the party, then offered an escort | `VF07:4:6` | 7 | Text | Verified |
| 0x20E6 bit 4 | The party reached a spot on screen 2 | `VF07:2:4` | 1 | Script | Verified |
| 0x20E7 bit 0 | Varkas of the Border Patrol stopped the party, then offered an escort | `VF07:4:6` and 3 more | 2 | Text | Verified |
| 0x20E7 bit 3 | Varkas was thanked and warned the party to be careful | `VF07:4:10` and 1 more | 8 | Text | Verified |
| 0x20E9 bit 2 | Bandits refused to release a captured child and provoked a fight | `VF07:1:16` and 5 more | 12 | Text | Verified, helped |
| 0x20E9 bit 3 | Ko was found poisoned by a monster and needed Doctor Liukan | `VF07:2:9` and 1 more | 5 | Text | Verified |
| 0x20E9 bit 4 | Varkas recognized the returning lord and rushed the poisoned child to Gregminster | `VF07:4:12` and 1 more | 13 | Text | Verified |
| 0x20EA bit 3 | Varkas parted company with the hero and was thanked | `VF06:0:9` and 1 more | 12 | Text | Verified |
| 0x20EA bit 6 | Someone urged the young lord to take Ko and flee | `VF07:2:11` and 1 more | 2 | Text | Verified |
| 0x21B8 bit 0 | The party found: Mega Medicine | `VF06:0:5` | 3 | Object | Verified |
| 0x21B8 bit 1 | The party found: Full Helmet | `VF06:1:2` | 3 | Object | Verified |
| 0x21B8 bit 2 | The party found: Stone of Luck | `VF06:2:8` | 3 | Object | Verified |
| 0x21B8 bit 3 | The party found: Magic Ring | `VF06:2:9` | 3 | Object | Verified |
| 0x21B8 bit 4 | The party found: Poison | `VF06:2:10` | 3 | Object | Verified |
| 0x21B8 bit 5 | The party found: Wing Ornament | `VF06:2:11` | 3 | Object | Verified |
| 0x21B8 bit 6 | The party found: Silver Shield | `VF07:1:7` | 3 | Object | Verified |
| 0x21B8 bit 7 | The party found: Silverlet | `VF07:1:8` | 3 | Object | Verified |

## Cave of the Wind

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20EB bit 7 | The Red Flower was obtained, leaving the Green Bell to find | `VD06:1:1` | 4 | Text | Verified |
| 0x20FE bit 0 | The party found the boulder that blocks the Cave of the Wind | `VD06:0:3` | 8 | Text | Verified |
| 0x20FE bit 1 | A hunter of the Marley family waited for Viktor to hunt Neclord together | `VD06:15:0` | 11 | Text | Verified |
| 0x20FE bit 2 | The talking Star Dragon Sword was found, insulted and angered | `VD06:18:1` | 8 | Text | Verified |
| 0x20FE bit 5 | Someone apologized to the angry Star Dragon Sword after a struggle | `VD06:18:4` and 1 more | 4 | Text | Verified |
| 0x20FE bit 6 | The Star Dragon Sword was persuaded to help against Neclord | `VD06:18:5` | 5 | Text | Verified, helped |
| 0x213B bit 2 | An automatic scene ran on screen 11 | `VD06:11:4` and 3 more | 6 | Script | Verified |
| 0x213B bit 3 | The party reached a spot on screen 0 | `VD06:0:4` | 4 | Script | Verified |
| 0x213B bit 4 | The Red Flower was obtained, leaving the Green Bell to find | `VD06:1:1` | 2 | Text | Verified |
| 0x213B bit 5 | Someone hunting Yuber met the hero and offered to help | `VD06:18:11` | 2 | Text | Verified, helped |
| 0x21BD bit 0 | The party found: Sun Badge | `VD06:3:2` | 3 | Object | Verified |
| 0x21BD bit 1 | The party found: Fish Badge | `VD06:5:2` | 3 | Object | Verified |
| 0x21BD bit 2 | The party found: Fire Wall | `VD06:6:2` | 3 | Object | Verified |
| 0x21BD bit 3 | The party found: Blue Gate | `VD06:11:32` | 3 | Object | Verified |
| 0x21BD bit 4 | The party found: Medicine | `VD06:11:35` | 3 | Object | Verified |
| 0x21BD bit 5 | The party talked to or examined someone or something on screen 11 | `VD06:11:38` | 3 | Script | Verified |
| 0x21BD bit 6 | The party found: Stone of Defense | `VD06:14:3` | 3 | Object | Verified |
| 0x21BD bit 7 | The party found: Half Helmet | `VD06:14:6` | 3 | Object | Verified |

## Coronet

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20B8 bit 0 | The party planned a boat crossing from Coronet to Kuskus | `VC06:0:21` | 2 | Text | Verified |
| 0x20B8 bit 1 | Someone hoping for passage to Kuskus found no boat available | `VC18:0:15` | 15 | Text | Verified, helped |
| 0x20B8 bit 2 | Eilie met the hero again and explained nobody would take a boat out | `VC06:1:17` | 21 | Text | Verified |
| 0x20B8 bit 3 | Someone pleaded with Tai Ho to take out the boat | `VC19:0:8` | 7 | Text | Verified |
| 0x20BE bit 1 | The hero thought of gambling for a boat and regained travelling mates | `VC06:1:32` | 21 | Text | Verified |
| 0x20C0 bit 0 | Someone remarked on how polite certain people were | `VC18:0:19` | 67 | Text | Verified, helped |
| 0x20C0 bit 3 | A swordsman asked to see the hero's weapon before joining | `VC18:0:27` | 2 | Text | Verified, helped |
| 0x20C5 bit 0 | A starving man in Coronet begged for food and gave thanks | `VC06:0:22` | 5 | Text | Verified, helped |
| 0x20C5 bit 1 | The party was asked to pay a bill of 3,000 potch, or work it off | `VC06:1:38` and 2 more | 7 | Text | Verified |
| 0x20C5 bit 2 | Someone paid a man's 3000 potch debt and was thanked | `VC06:1:41` and 1 more | 6 | Text | Verified |
| 0x20C5 bit 3 | Rikimaru, in Coronet, offered help on hearing about the mercenary's fort | `VC06:0:23` and 1 more | 2 | Text | Verified |
| 0x20CC bit 6 | The party found: Recipe #5 | `VC06:1:68` | 7 | Object | Verified |
| 0x20E4 bit 4 | The party reached a spot on screen 0 | `VC18:0:12` and 1 more | 1 | Script | Verified |
| 0x20E4 bit 5 | The party reached a spot on screen 0 | `VC19:0:6` | 1 | Script | Verified |

## Crom

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20C8 bit 1 | Wakaba's master praised leg training and was reminded to pay for dinner | `VG03:0:40` and 2 more | 7 | Text | Verified |
| 0x20C8 bit 2 | Wakaba's master praised leg training and was reminded to pay for dinner | `VG03:0:40` and 1 more | 8 | Text | Verified |
| 0x20F6 bit 2 | A maker of windows asked to buy a window set, and was asked to join | `VG13:1:20` and 1 more | 0 | Text | Verified, helped |
| 0x20F6 bit 3 | A maker of windows asked to buy a window set, and was asked to join | `VG13:1:20` and 1 more | 0 | Text | Verified, helped |
| 0x20F7 bit 2 | The maker of windows was asked again to join | `VG13:1:22` and 1 more | 0 | Text | Verified, helped |
| 0x20F7 bit 3 | The maker of windows was asked again to join | `VG13:1:22` and 1 more | 0 | Text | Verified, helped |
| 0x216B bit 5 | The hero awoke in Crom after two days and learned Tinto had fallen | `VG13:0:14` | 12 | Text | Verified |
| 0x216B bit 6 | Kahn explained that Neclord's soul must be sealed and suggested seeking help | `VG03:0:16` and 1 more | 21 | Text | Verified |
| 0x216C bit 1 | A woman named Sierra was introduced to the hero on his return | `VG13:0:25` | 7 | Text | Verified |
| 0x216C bit 2 | Someone bade the hero goodnight and told him to rest | `VG13:0:28` | 13 | Text | Verified |
| 0x216C bit 3 | The party reached a spot on screen 0 | `VG13:0:37` | 18 | Script | Verified |
| 0x216C bit 4 | Sierra told the hero how Neclord stole her village's Moon Rune | `VG13:0:30` | 2 | Text | Verified |
| 0x216C bit 5 | Sierra told the hero how Neclord stole her village's Moon Rune | `VG13:0:30` | 3 | Text | Verified |
| 0x216C bit 6 | Someone told the hero late at night about hunting Neclord for revenge | `VG13:0:33` | 4 | Text | Verified |
| 0x216C bit 7 | Someone told the hero late at night about hunting Neclord for revenge | `VG13:0:33` | 3 | Text | Verified |
| 0x216D bit 0 | Someone greeted the morning and proposed a good day's work | `VG13:0:39` | 13 | Text | Verified |
| 0x216D bit 1 | The party learned that Lilly and Lo Wen had been taken by Neclord | `VG13:0:41` | 13 | Text | Verified, helped |
| 0x216D bit 5 | The hero, first taken for a suspicious stranger, received villagers' apologies | `VG13:0:46` | 32 | Text | Verified |
| 0x216D bit 6 | Bandits gave up a fine room and planned to slip out at night | `VG13:0:49` | 4 | Text | Verified |
| 0x216D bit 7 | Marlowe arrived exhausted with news that Lilly and Lo Wen were captured | `VG13:0:51` | 7 | Text | Verified |
| 0x216E bit 0 | The hero was told that Marlowe had escaped from Tinto | `VG13:0:52` | 2 | Text | Verified |
| 0x216E bit 1 | The party planned an early departure but someone overslept | `VG13:0:55` | 15 | Text | Verified |
| 0x216E bit 2 | The party fought through Crom while almost all the villagers escaped | `VG03:0:31` | 10 | Text | Verified |
| 0x216E bit 3 | The party fought through Crom while almost all the villagers escaped | `VG03:0:31` | 1 | Text | Hypothesized |
| 0x216E bit 4 | The party fought through Crom while almost all the villagers escaped | `VG03:0:31` | 1 | Text | Verified, helped |
| 0x216E bit 5 | The party fought through Crom while almost all the villagers escaped | `VG03:0:31` | 0 | Text | Verified |
| 0x216E bit 6 | Koyu and others stayed behind to hold off the enemy while the hero fled | `VG03:0:34` and 1 more | 15 | Text | Verified |
| 0x2170 bit 7 | Someone found it strange how Viktor's demands had brought night so suddenly | `VG13:0:59` | 9 | Text | Verified |
| 0x2171 bit 0 | The hero was consoled over Ridley and told who knew of his flight | `VG13:0:60` | 1 | Text | Verified, helped |
| 0x2171 bit 1 | Lilly's rescue party packed gear as Viktor set out against Neclord | `VG13:0:62` | 2 | Text | Verified |
| 0x2171 bit 2 | Lilly's rescue party packed gear as Viktor set out against Neclord | `VG13:0:62` and 2 more | 10 | Text | Verified |
| 0x2171 bit 3 | Sierra woke thirsty and the party set out, leaving Klaus to attack later | `VG13:0:66` | 16 | Text | Verified |
| 0x2174 bit 0 | The hero awoke in Crom after two days and learned Tinto had fallen | `VG13:0:14` | 0 | Text | Verified |
| 0x217C bit 3 | A maker of windows asked to buy a window set, and was asked to join | `VG13:1:20` and 2 more | 3 | Text | Verified, helped |
| 0x217C bit 4 | A maker of windows asked to buy a window set, and was asked to join | `VG13:1:20` and 2 more | 3 | Text | Verified, helped |
| 0x217C bit 5 | A maker of windows asked to buy a window set, and was asked to join | `VG13:1:20` and 1 more | 2 | Text | Verified, helped |
| 0x217F bit 5 | Wakaba found her master, who was being chased for an unpaid meal | `VG03:0:37` | 6 | Text | Verified |
| 0x217F bit 6 | Wakaba's master praised leg training and was reminded to pay for dinner | `VG03:0:40` | 10 | Text | Verified |
| 0x2194 bit 1 | The party learned that Lilly and Lo Wen had been taken by Neclord | `VG13:0:41` and 9 more | 14 | Text | Verified |
| 0x21C8 bit 7 | The party found: Sunbeam | `VG13:0:104` | 3 | Object | Verified |

## Drakemouth Village

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x2167 bit 1 | Someone volunteered to get the party past the guard station | `VG06:0:9` | 3 | Text | Verified |
| 0x2167 bit 2 | Koyu reminded guard Kokto of a favor so the party could pass | `VG06:0:10` | 7 | Text | Verified |
| 0x2170 bit 1 | Someone proposed heading south, then cried out the hero's name | `VG06:0:13` | 8 | Text | Verified |
| 0x2170 bit 2 | Nanami regretted urging flight as zombies attacked again | `VG06:1:7` | 6 | Text | Verified, helped |
| 0x2170 bit 3 | Flik, Shu and Apple persuaded the fleeing hero to return to the army | `VG06:0:15` | 50 | Text | Verified, helped |
| 0x2170 bit 4 | Flik, Shu and Apple persuaded the fleeing hero to return to the army | `VG06:0:15` | 0 | Text | Verified, helped |
| 0x2170 bit 5 | Flik, Shu and Apple persuaded the fleeing hero to return to the army | `VG06:0:15` | 2 | Text | Verified, helped |
| 0x2170 bit 6 | The hero answered whether to leave through the village's far exit for good | `VG06:0:17` | 2 | Text | Verified, helped |
| 0x218F bit 4 | The hero accepted a Calf from someone lacking room to raise it | `VG06:0:54` | 8 | Text | Verified, helped |
| 0x21C9 bit 1 | The party found: Cabbage seed | `VG06:1:77` | 3 | Object | Verified |

## Forest Village

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20C7 bit 3 | Tony answered the hero's request to come and farm at the castle | `VE02:1:24` | 0 | Text | Verified, helped |
| 0x2101 bit 4 | The party reached a spot on screen 0 | `VE02:0:47` | 3 | Script | Verified |
| 0x2101 bit 5 | Someone asked the hero to come along to a woman in the village | `VE02:0:50` | 1 | Text | Verified |
| 0x2101 bit 6 | Someone offered to sell a lamb for 4000 potch | `VE02:0:89` | 2 | Text | Verified |
| 0x2101 bit 7 | Someone offered to sell the hero an Iron Hammer meant for a blacksmith | `VE02:1:26` | 2 | Text | Verified |
| 0x2102 bit 4 | Someone asked the hero to come along to a woman in the village | `VE02:0:50` and 1 more | 8 | Text | Verified |
| 0x2102 bit 5 | An automatic scene ran on screen 0 | `VE02:0:45` | 8 | Script | Verified, helped |
| 0x2107 bit 3 | A Howling Voice Guild gunner learned the hunted woman had left for Matilda | `VE02:0:53` | 14 | Text | Verified |
| 0x217A bit 3 | Someone gave away some clay from a secret spot | `VE02:0:10` | 5 | Text | Verified |
| 0x2180 bit 2 | Ayda shielded a wounded beast from villagers, and more beasts were called | `VE02:0:15` and 1 more | 21 | Text | Verified, helped |
| 0x2180 bit 4 | Ayda shielded a wounded beast from villagers, and more beasts were called | `VE02:0:15` and 1 more | 8 | Text | Verified, helped |
| 0x2180 bit 5 | Feather and Ayda pledged their strength to the hero | `VE02:0:22` and 1 more | 19 | Text | Verified |
| 0x2180 bit 6 | Feather and Ayda pledged their strength to the hero | `VE02:0:22` | 17 | Text | Verified |
| 0x2180 bit 7 | Someone thanked the one who had saved them | `VE02:0:26` | 6 | Text | Verified |
| 0x2181 bit 0 | A phonologist named Connell introduced himself in the village | `VE02:1:14` | 2 | Text | Verified |
| 0x2181 bit 1 | A phonologist explained that Sound Sets are used to create sounds | `VE02:1:16` | 2 | Text | Verified |
| 0x2181 bit 2 | A maker of sound sets joined | `VE02:1:17` | 5 | Text | Verified, helped |
| 0x2181 bit 3 | Tony introduced himself and said he now worked for the village elder | `VE02:1:20` | 4 | Text | Verified, helped |
| 0x2181 bit 4 | Tony greeted the hero and began recalling something he used to have | `VE02:1:22` and 1 more | 3 | Text | Verified, helped |
| 0x2181 bit 5 | Tony answered the hero's request to come and farm at the castle | `VE02:1:24` | 2 | Text | Verified, helped |
| 0x2181 bit 7 | Wakaba introduced herself as being on a training journey | `VE02:0:39` | 4 | Text | Verified, helped |
| 0x2182 bit 0 | Wakaba could not judge how strong the hero was | `VE02:0:41` and 1 more | 3 | Text | Verified, helped |
| 0x2182 bit 1 | Wakaba could not judge how strong the hero was | `VE02:0:41` and 2 more | 1 | Text | Verified, helped |
| 0x21C1 bit 2 | A child gave away a Sound Set forgotten by an older brother | `VE02:1:30` | 2 | Text | Verified |
| 0x21C1 bit 3 | Someone asked the hero to deliver a Spinach seedling to Tony | `VE02:1:29` | 1 | Text | Verified |
| 0x21C1 bit 4 | Someone handed over a Lamb and asked that she be cared for | `VE02:0:90` | 5 | Text | Verified |
| 0x21C1 bit 5 | The seller handed over an Iron Hammer to be given to a blacksmith | `VE02:1:27` | 9 | Text | Verified |
| 0x21C1 bit 6 | A villager gave a newcomer Old Book Vol.6 as a memento | `VE02:1:25` | 7 | Text | Verified |

## Greenhill

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20D0 bit 2 | An automatic scene ran on screen 0 | `VE06:0:155` | 1 | Script | Verified |
| 0x2155 bit 0 | A girl stamped on a big man's foot, and the two quarreled | `VE01:1:12` | 0 | Text | Verified, helped |
| 0x2155 bit 1 | Someone being abused over Teresa's hiding place prompted a follow | `VE01:1:15` | 0 | Text | Verified |
| 0x2155 bit 2 | The party checked a supposed haunted shack and found Shin and his lady | `VE14:0:8` | 0 | Text | Verified |
| 0x2155 bit 3 | Someone called on the hero to go | `VE06:0:70` | 0 | Text | Verified, helped |
| 0x2155 bit 6 | The party picked cover names and prepared to set out | `VE01:0:17` | 19 | Text | Verified, helped |
| 0x2155 bit 7 | Posing as Academy students with a bodyguard, the party entered Greenhill | `VE01:0:18` | 4 | Text | Verified, helped |
| 0x2156 bit 0 | The party planned to enroll while awaiting instructions | `VE01:1:11` | 2 | Text | Verified |
| 0x2156 bit 1 | A girl stamped on a big man's foot, and the two quarreled | `VE01:1:12` | 8 | Text | Verified |
| 0x2156 bit 2 | The party was welcomed to New Leaf Academy as late-enrolling students | `VE07:0:34` and 1 more | 21 | Text | Verified |
| 0x2156 bit 3 | Shin appeared while the new students were being shown around the school | `VE07:0:41` and 1 more | 38 | Text | Verified |
| 0x2156 bit 4 | A dreamy girl gushed about her prince and was delighted to meet again | `VE06:0:36` | 13 | Text | Verified |
| 0x2156 bit 5 | The new students were shown their dorm rooms and told the rules | `VE07:1:13` and 1 more | 10 | Text | Verified |
| 0x2156 bit 6 | The party found its dorm room and considered searching for Teresa | `VE07:1:18` and 1 more | 4 | Text | Verified, helped |
| 0x2157 bit 0 | The party found its dorm room and considered searching for Teresa | `VE07:1:18` and 3 more | 12 | Text | Verified, helped |
| 0x2157 bit 1 | Nina approached Nanami in the cafeteria after a delicious meal | `VE07:1:22` and 1 more | 21 | Text | Verified |
| 0x2157 bit 2 | A girl hunting for Flik passed while the party set out after Shin | `VE06:0:42` | 15 | Text | Verified |
| 0x2157 bit 3 | Someone wished the children good morning and cautioned them about going into town | `VE06:0:44` | 7 | Text | Verified |
| 0x2157 bit 4 | Someone being abused over Teresa's hiding place prompted a follow | `VE01:1:15` | 10 | Text | Verified |
| 0x2157 bit 5 | The party wondered where someone had gone and about a rumored battle | `VE06:0:46` | 5 | Text | Verified |
| 0x2157 bit 6 | Finding nothing, the party chose between resting and searching further for Shin | `VE07:1:28` and 1 more | 4 | Text | Verified |
| 0x2158 bit 0 | Finding nothing, the party chose between resting and searching further for Shin | `VE07:1:28` and 3 more | 18 | Text | Verified |
| 0x2158 bit 1 | Nina asked Nanami what Flik liked for dinner, and morning came | `VE07:1:32` and 1 more | 13 | Text | Verified |
| 0x2158 bit 2 | The party reached a spot on screen 0 | `VE06:0:47` | 6 | Script | Verified |
| 0x2158 bit 3 | Nanami questioned Nina and was challenged to a duel | `VE07:0:45` and 1 more | 7 | Text | Verified |
| 0x2158 bit 4 | Someone arrived late after avoiding Nina and said to await Fitcher | `VE06:0:49` | 6 | Text | Verified |
| 0x2158 bit 5 | A person with a Muse accent was harassed as a traitor | `VE01:1:21` | 6 | Text | Verified |
| 0x2158 bit 6 | A girl chased after Flik, and the tired party considered returning to their rooms | `VE06:0:51` | 118 | Text | Verified |
| 0x2158 bit 7 | Teresa declined to help, saying she was no longer acting mayor | `VE14:1:7` | 115 | Text | Verified |
| 0x2160 bit 0 | Someone explained that citizens had prepared to fight Highland's designs on Greenhill | `VE14:1:8` | 6 | Text | Verified |
| 0x2160 bit 6 | Someone recounted comrades killing over food and asked the hero to go home | `VE14:1:10` | 6 | Text | Verified |
| 0x2160 bit 7 | The party was asked to leave Greenhill and resolved to go tomorrow | `VE14:0:12` | 14 | Text | Verified |
| 0x2161 bit 1 | Someone noted a girl had been missing since morning as departure neared | `VE06:0:53` | 7 | Text | Verified |
| 0x2161 bit 2 | Someone returned from shopping and the group remarked on an absent girl | `VE06:0:56` and 2 more | 53 | Text | Verified |
| 0x2161 bit 4 | Someone shouted that the target had been spotted and another cursed | `VE06:0:60` | 5 | Text | Verified, helped |
| 0x2161 bit 5 | The party reached a spot on screen 0 | `VE06:0:63` | 21 | Script | Verified |
| 0x2161 bit 6 | Someone shouted to point out where the target was | `VE06:0:66` and 1 more | 2 | Text | Verified |
| 0x2161 bit 7 | Someone was shocked to conclude that the commander must have been Jowy | `VE03:1:11` | 16 | Text | Verified |
| 0x2162 bit 0 | Nina was found supplying Teresa, and Flik refused to let Teresa die | `VE14:1:12` | 23 | Text | Verified |
| 0x2162 bit 1 | Shin defended Lady Teresa as soldiers were ordered to seize them | `VE06:0:69` | 18 | Text | Verified |
| 0x2162 bit 2 | Shin defended Lady Teresa as soldiers were ordered to seize them | `VE06:0:69` and 1 more | 5 | Text | Verified |
| 0x2162 bit 3 | Someone ordered the capture of the fools who had returned | `VE06:0:72` | 5 | Text | Verified |
| 0x2162 bit 4 | Someone pleaded for the fighting to stop and was dismissed | `VE06:0:75` | 7 | Text | Verified |
| 0x2162 bit 5 | Teresa fled from the main force, vowing to return to the citizens | `VE06:0:77` | 15 | Text | Verified |
| 0x2162 bit 6 | Someone urged the hero to hurry while a diversion still lasted | `VE03:0:11` | 18 | Text | Verified |
| 0x2162 bit 7 | Shin stayed behind with his blade Tarantula to hold off pursuers | `VE14:0:14` | 13 | Text | Verified |
| 0x2163 bit 0 | Jowy was encountered during the escape before Captain Rowd found the party | `VE14:5:3` | 10 | Text | Verified |
| 0x2163 bit 1 | The hero was urged to hurry back to the castle | `VE03:4:2` | 16 | Text | Verified |
| 0x2163 bit 2 | A commander denied seeing fugitives, then was thanked by Culgan and Seed | `VE03:3:3` | 391 | Text | Verified |
| 0x2163 bit 3 | The party reached a spot on screen 1 | `VE13:1:16` | 1 | Script | Verified |
| 0x2163 bit 4 | The party reached a spot on screen 1 | `VE13:1:17` | 1 | Script | Verified |
| 0x2164 bit 0 | The hero arrived to learn the assault on the defenses was going badly | `VE13:0:11` and 1 more | 6 | Text | Verified |
| 0x2164 bit 1 | Teresa proposed using secret passages into Greenhill and joined the hero | `VE13:0:13` | 6 | Text | Verified, helped |
| 0x2164 bit 2 | The hero was asked to choose party members | `VE13:0:16` | 16 | Text | Verified, helped |
| 0x2164 bit 4 | Lucia, daughter of the Karaya chieftain, challenged Teresa and was defeated | `VE08:3:10` | 24 | Text | Verified, helped |
| 0x2164 bit 5 | A voice called the hero an accursed rune bearer and summoned a servant | `VE13:1:22` and 1 more | 315 | Text | Verified |
| 0x2164 bit 6 | Highland soldiers fled Greenhill, and Shu summoned the hero back to the castle | `VE13:1:27` and 1 more | 106 | Text | Verified, helped |
| 0x2164 bit 7 | A guard told someone to go home | `VE01:0:21` and 1 more | 4 | Text | Verified |
| 0x2165 bit 1 | Lady Teresa was sheltered in a hiding place while the troops rested | `VE07:1:73` and 1 more | 17 | Text | Verified, helped |
| 0x2165 bit 2 | Someone urged the hero to chase the woman who had attacked him | `VE06:0:89` | 18 | Text | Verified |
| 0x2165 bit 3 | Jowy appeared with Lady Lucia and left to the party's distress | `VE15:1:9` | 32 | Text | Verified |
| 0x2165 bit 4 | The hero was told preparations were complete and the attack could begin | `VE07:1:81` and 3 more | 19 | Text | Verified |
| 0x2165 bit 5 | Jowy appeared with Lady Lucia and left to the party's distress | `VE15:1:9` | 0 | Text | Verified |
| 0x2166 bit 4 | The strategy for taking Rockaxe Castle began to be explained | `VE07:1:92` and 3 more | 37 | Text | Verified, helped |
| 0x2166 bit 5 | The hero was assigned to infiltrate Rockaxe Castle and replace the enemy flag | `VE07:1:95` and 2 more | 12 | Text | Verified, helped |
| 0x2166 bit 6 | The hero was asked whether he was ready to depart | `VE07:1:112` and 4 more | 23 | Text | Verified |
| 0x217A bit 2 | The party talked to or examined someone or something on screen 0 | `VE07:0:83` and 1 more | 5 | Script | Verified |
| 0x217A bit 4 | Someone agreed to join the army and greeted the hero | `VE07:0:85` and 1 more | 4 | Text | Verified, helped |
| 0x217A bit 5 | Someone agreed to join the army and greeted the hero | `VE07:0:85` and 3 more | 8 | Text | Verified |
| 0x217A bit 6 | Someone was asked about Shin, and guessed at the party's purpose | `VE07:0:96` and 5 more | 13 | Text | Verified |
| 0x217A bit 7 | Someone was asked about Shin, and guessed at the party's purpose | `VE07:0:96` and 2 more | 6 | Text | Verified |
| 0x217B bit 0 | Someone in Greenhill who had heard of Teresa's rescue joined | `VE07:0:102` and 6 more | 7 | Text | Verified |
| 0x217B bit 1 | Someone in Greenhill who had heard of Teresa's rescue joined | `VE07:0:102` and 1 more | 4 | Text | Verified |
| 0x217B bit 3 | Someone held a running-away race as training | `VE01:1:29` | 4 | Text | Verified, helped |
| 0x217B bit 4 | Someone held a running-away race as training | `VE01:1:29` | 10 | Text | Verified, helped |
| 0x217B bit 5 | Mairie quarreled jealously over Annallee and then asked where the castle was | `VE10:0:22` | 6 | Text | Verified |
| 0x217E bit 5 | The party talked to or examined someone or something on screen 0 | `VE07:0:106` and 1 more | 14 | Script | Verified |
| 0x2196 bit 3 | A feared ghost in the dark turned out to be perhaps a cat | `VE07:1:57` and 1 more | 12 | Text | Verified, helped |
| 0x2196 bit 4 | The party reached a spot on screen 1 | `VE07:1:59` and 3 more | 14 | Script | Verified |
| 0x2196 bit 5 | The party reached a spot on screen 1 | `VE07:1:63` and 4 more | 7 | Script | Verified |
| 0x2196 bit 7 | The party reached a spot on screen 1 | `VE07:1:64` and 2 more | 3 | Script | Verified |
| 0x2197 bit 1 | A creaking noise frightened someone who asked the hero to check for ghosts | `VE07:1:53` and 9 more | 95 | Text | Verified |
| 0x2197 bit 2 | The party reached a spot on screen 1 | `VE07:1:63` and 13 more | 54 | Script | Verified |
| 0x2197 bit 3 | Jowy appeared with Lady Lucia and left to the party's distress | `VE15:1:9` and 7 more | 38 | Text | Verified |
| 0x2197 bit 4 | The hero was told preparations were complete and the attack could begin | `VE07:1:81` and 37 more | 165 | Text | Verified |
| 0x2198 bit 2 | A sister praised the hero as cool and urged him onward | `VE07:0:71` and 7 more | 60 | Text | Verified |
| 0x2198 bit 3 | The party checked a supposed haunted shack and found Shin and his lady | `VE14:0:8` | 36 | Text | Verified |
| 0x2198 bit 4 | Teresa declined to help, saying she was no longer acting mayor | `VE14:1:7` and 3 more | 129 | Text | Verified |
| 0x21C4 bit 7 | The party found: Protect Mist | `VE03:1:2` and 1 more | 6 | Object | Verified |
| 0x21C5 bit 0 | The party found: Silver Hat | `VE08:3:6` and 1 more | 6 | Object | Verified |
| 0x21C5 bit 1 | The party found: Toe Shoes | `VE08:3:7` and 1 more | 6 | Object | Verified |
| 0x21C5 bit 2 | The party found: Chimera | `VE08:4:4` and 1 more | 6 | Object | Verified |
| 0x21C6 bit 0 | The party found: Dream Robe | `VE08:7:6` | 3 | Object | Verified |
| 0x21C6 bit 1 | The party found: Stone of Skill | `VE08:7:7` | 3 | Object | Verified |
| 0x21C6 bit 2 | The party found: Winged Boots | `VE08:7:8` | 3 | Object | Verified |
| 0x21C7 bit 5 | The party found: Old Book Vol.5 | `VE07:0:161` and 1 more | 4 | Object | Verified |
| 0x21C8 bit 1 | The party found: Recipe #20 | `VE10:0:36` | 2 | Object | Verified |
| 0x21C8 bit 2 | The party found: Piglet | `VE06:0:153` | 2 | Object | Verified |
| 0x21C9 bit 5 | The party found: Rage | `VE07:0:166` and 1 more | 4 | Object | Verified |
| 0x21C9 bit 6 | The party found: Old Book Vol.10 | `VE07:0:148` and 1 more | 4 | Object | Verified |
| 0x21C9 bit 7 | The party found: Silver Hammer | `VE07:0:29` | 2 | Object | Verified, helped |

## Gregminster

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20DA bit 5 | The party found: Old Book Vol.7 | `VF04:0:11` | 2 | Object | Verified |
| 0x20DA bit 6 | The party found: Cyclone | `VF03:3:1` and 1 more | 3 | Object | Verified |
| 0x20DA bit 7 | The party found: Copper Hammer | `VF04:0:2` | 2 | Object | Verified |
| 0x20DB bit 1 | Someone gratefully gave the hero a Tomato seedling | `VF02:0:9` | 3 | Text | Verified |
| 0x20E7 bit 1 | The party waited nervously before being shown in to the President | `VF04:0:50` | 7 | Text | Verified |
| 0x20E7 bit 2 | Someone urged the hero to leave quickly and told Sheena to move | `VF04:0:52` and 1 more | 11 | Text | Verified |
| 0x20E9 bit 5 | Dr. Liukan cured the boy, and the young lord declined to stay home | `VF04:0:55` and 1 more | 12 | Text | Verified, helped |
| 0x20E9 bit 6 | The party reached a spot on screen 1 | `VF03:1:24` and 1 more | 17 | Script | Verified |
| 0x20E9 bit 7 | Someone asked a lonely-looking lord whether he was happy | `VF03:3:19` and 1 more | 7 | Text | Verified |
| 0x20EA bit 0 | The hero was told Ko had recovered and Varkas was waiting | `VF03:0:33` and 1 more | 8 | Text | Verified |
| 0x20EA bit 1 | A recovered Ko marveled at meeting two heroes before an escort left | `VF04:0:56` and 2 more | 10 | Text | Verified, helped |
| 0x20EA bit 2 | A recovered Ko marveled at meeting two heroes before an escort left | `VF04:0:56` and 2 more | 9 | Text | Verified |
| 0x20ED bit 0 | Someone refused to join what seemed a losing army | `VF02:0:107` and 2 more | 2 | Text | Verified, helped |
| 0x20ED bit 1 | A shopkeeper in Gregminster agreed to leave the shop to a son and join | `VF03:13:16` | 3 | Text | Verified, helped |
| 0x213F bit 5 | The party talked to or examined someone or something on screen 0 | `VF04:0:15` | 1 | Script | Verified |

## Headquarters

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20C3 bit 1 | Flik raged at a failure and someone agreed to tell the hero later | `VK05:3:3` and 2 more | 2 | Text | Verified |
| 0x20D6 bit 2 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 10 more | 6 | Text | Verified |
| 0x20D6 bit 6 | Someone left for a walk and told the listener not to stay up | `VK13:0:69` and 2 more | 6 | Text | Verified |
| 0x20D7 bit 1 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 10 more | 4 | Text | Verified |
| 0x20D7 bit 6 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 19 more | 3 | Text | Verified |
| 0x20D8 bit 1 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 11 more | 4 | Text | Verified |
| 0x20D8 bit 2 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 11 more | 4 | Text | Verified |
| 0x20D8 bit 3 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 10 more | 4 | Text | Verified |
| 0x20D8 bit 7 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 7 more | 4 | Text | Verified |
| 0x20D9 bit 0 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 8 more | 5 | Text | Verified |
| 0x20D9 bit 1 | Koyu of the Lampdragon bandits found the hero and asked a favor | `VK34:0:29` and 2 more | 1 | Text | Verified |
| 0x20D9 bit 4 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 17 more | 3 | Text | Verified |
| 0x20D9 bit 7 | The hero was asked to order the march on L'Renouille | `VK26:0:41` | 2 | Text | Verified |
| 0x20E6 bit 5 | Hai Yo won the final cook-off and discarded the Moon Bird Recipe | `VK30:0:60` | 1 | Text | Verified |
| 0x20E6 bit 6 | Barbara was thought poisoned but had only swallowed a sleeping potion | `VK30:0:26` and 6 more | 13 | Text | Verified |
| 0x20E6 bit 7 | An automatic scene ran on screen 0 | `VK36:0:1` | 0 | Script | Verified |
| 0x20EA bit 7 | Lester coached Hai Yo about Retso and pointed him to Gremio | `VK30:0:50` and 1 more | 6 | Text | Verified |
| 0x20EE bit 0 | Someone playfully told the listener not to do anything reckless | `VK09:0:19` and 3 more | 21 | Text | Verified |
| 0x20EE bit 6 | A dance partner gave a keepsake to remember the dance | `VK09:1:12` and 1 more | 24 | Text | Verified |
| 0x20EE bit 7 | The hero copied a dance on the stage | `VK09:1:4` and 2 more | 3 | Text | Verified |
| 0x20F0 bit 0 | Hai Yo won a cook-off and received a family recipe | `VK30:0:14` and 1 more | 1 | Text | Verified |
| 0x20F0 bit 1 | Hai Yo defeated Goetsu at cooking and received the promised prize | `VK30:0:18` and 1 more | 1 | Text | Verified |
| 0x20F0 bit 2 | A mysterious stranger warned Hai Yo about the Group, and poison was found | `VK30:0:22` and 1 more | 1 | Text | Verified |
| 0x20F0 bit 3 | A defeated chef warned Hai Yo of the Black Dragon Group and died | `VK30:0:27` and 1 more | 2 | Text | Verified |
| 0x20F0 bit 4 | Bashok lost, explained needing money for Mei Mi, and left Hai Yo something | `VK30:0:31` and 1 more | 1 | Text | Verified |
| 0x20F0 bit 5 | A defeated chef despaired over the Black Dragon Group and handed something over | `VK30:0:35` and 1 more | 1 | Text | Verified |
| 0x20F0 bit 6 | Hai Yo regained his resolve after a cook-off and Antonio gave a gift | `VK30:0:39` and 1 more | 1 | Text | Verified |
| 0x20F0 bit 7 | Gyokuran lost to Hai Yo, left a keepsake and departed alone | `VK30:0:43` and 1 more | 1 | Text | Verified |
| 0x20F1 bit 0 | Retso defeated Hai Yo, accused him, and offered another chance | `VK30:0:47` | 1 | Text | Verified |
| 0x20F1 bit 1 | Lester coached Hai Yo about Retso and pointed him to Gremio | `VK30:0:50` and 3 more | 1 | Text | Verified |
| 0x20F1 bit 2 | Retso lost, returned the recipe and gave Hai Yo his own secret one | `VK30:0:56` and 1 more | 0 | Text | Verified |
| 0x20F1 bit 3 | Hai Yo won the final cook-off and discarded the Moon Bird Recipe | `VK30:0:60` and 1 more | 0 | Text | Verified |
| 0x20F1 bit 4 | An automatic change ran on screen 2 | `VK06:2:27` | 0 | Script | Verified |
| 0x20F2 bit 4 | The hero copied a dance on the stage | `VK09:1:4` and 2 more | 0 | Text | Verified |
| 0x20F2 bit 5 | The hero copied a dance on the stage | `VK09:1:4` and 2 more | 0 | Text | Verified |
| 0x20F2 bit 6 | The hero copied a dance on the stage | `VK09:1:4` and 2 more | 0 | Text | Verified |
| 0x20F2 bit 7 | The hero copied a dance on the stage | `VK09:1:4` and 2 more | 0 | Text | Verified |
| 0x20F3 bit 2 | The hero copied a dance on the stage | `VK09:1:4` and 2 more | 0 | Text | Verified |
| 0x20F3 bit 3 | The hero copied a dance on the stage | `VK09:1:4` and 2 more | 0 | Text | Verified |
| 0x20F3 bit 4 | The 108 Stars granted the hero the Bright Shield Rune's full power | `VK26:0:23` | 2 | Text | Verified |
| 0x20F3 bit 7 | The hero copied a dance on the stage | `VK09:1:4` and 2 more | 0 | Text | Verified |
| 0x2103 bit 0 | An automatic scene ran on screen 5 | `VK34:5:6` | 2 | Script | Verified |
| 0x2103 bit 7 | The inventor Adlai showed off a newly built elevator | `VK29:0:40` | 16 | Text | Verified |
| 0x2106 bit 0 | An accuser confronting Alex about the Sindar ruins gate apologized after listening | `VK08:2:11` and 1 more | 13 | Text | Verified, helped |
| 0x2117 bit 0 | News of General Solon Jhee's attack led to seeking an escape route | `VK24:0:3` | 34 | Text | Verified |
| 0x2117 bit 1 | The hero reported no escape route and a way out was sought | `VK24:0:23` and 1 more | 22 | Text | Verified |
| 0x2117 bit 2 | News of General Solon Jhee's attack led to seeking an escape route | `VK24:0:3` | 20 | Text | Verified |
| 0x2117 bit 3 | The party reached a spot on screen 2 | `VK01:2:124` | 2 | Script | Verified |
| 0x2117 bit 4 | Someone insisted on fighting Highland instead of running away | `VK24:0:24` | 19 | Text | Verified, helped |
| 0x2117 bit 6 | Shu arrived and asked the hero to carry out a dangerous mission | `VK24:0:49` | 18 | Text | Verified, helped |
| 0x2117 bit 7 | Shu arrived and asked the hero to carry out a dangerous mission | `VK24:0:49` and 1 more | 4 | Text | Verified, helped |
| 0x2118 bit 0 | Defenders were assigned and soldiers picked for the battle against Luca Blight | `VK24:0:66` | 25 | Text | Verified, helped |
| 0x2118 bit 1 | The hero was woken late and someone voiced doubts about trusting Shu | `VK07:3:52` | 5 | Text | Verified |
| 0x2118 bit 2 | The Highland Army arrived to surround the castle and defenders readied | `VK24:0:71` | 11 | Text | Verified, helped |
| 0x2118 bit 3 | The Highland Army arrived to surround the castle and defenders readied | `VK24:0:71` and 1 more | 2 | Text | Verified, helped |
| 0x2118 bit 4 | The operation began and the hero was wished good luck | `VK24:0:82` | 17 | Text | Verified, helped |
| 0x2118 bit 5 | The hero was welcomed back and led toward the great hall | `VK27:2:105` | 76 | Text | Verified |
| 0x2118 bit 6 | The hero was asked to lead an army from the old castle | `VK24:0:85` | 7 | Text | Verified |
| 0x2118 bit 7 | Someone questioned whether the hero really wanted to accept such great power | `VK07:3:55` | 11 | Text | Verified |
| 0x2119 bit 0 | The hero chose whether to sleep or to hear about Genkaku | `VK07:3:56` and 5 more | 22 | Text | Verified |
| 0x2119 bit 1 | The hero was greeted in the morning and asked about sleeping well | `VK07:3:59` | 24 | Text | Verified |
| 0x2119 bit 2 | Viktor began the story of Genkaku and the last war | `VK08:1:30` and 1 more | 12 | Text | Verified |
| 0x2119 bit 4 | Someone asked whether the listener had reached a decision | `VK24:0:94` | 1 | Text | Verified |
| 0x2119 bit 5 | The hero was urged by Nanami and others to become the leader, and answered | `VK24:0:96` and 3 more | 31 | Text | Verified |
| 0x2119 bit 6 | Several fighters pledged their strength to the hero against Luca Blight | `VK24:0:118` | 405 | Text | Verified, helped |
| 0x2119 bit 7 | The hero was told a yes could be taken back, and answered | `VK24:0:97` and 1 more | 1 | Text | Verified, helped |
| 0x211A bit 0 | The hero was asked to become the leader, and answered | `VK24:0:95` | 1 | Text | Verified, helped |
| 0x211A bit 1 | The hero was urged by Nanami and others to become the leader, and answered | `VK24:0:96` | 1 | Text | Verified, helped |
| 0x211A bit 2 | The hero was loudly woken as the new leader of the Alliance Army | `VK07:3:62` | 7 | Text | Verified |
| 0x211A bit 3 | A lost traveler abandoned by a guide asked for North Window | `VK34:1:90` and 3 more | 4 | Text | Verified |
| 0x211A bit 4 | A lost traveler abandoned by a guide asked for North Window | `VK34:1:90` and 3 more | 14 | Text | Verified, helped |
| 0x211A bit 5 | A lost traveler abandoned by a guide asked for North Window | `VK34:1:90` and 3 more | 4 | Text | Verified |
| 0x211A bit 6 | Mr. Fitcher visited to check out the army, and a boat captain was needed | `VK10:0:5` | 60 | Text | Verified, helped |
| 0x211A bit 7 | Tai Ho was greeted and the party set out toward Two River by boat | `VK10:0:16` and 1 more | 23 | Text | Verified, helped |
| 0x211B bit 0 | Someone admired a boat and urged the hero to set off | `VK22:0:19` and 1 more | 15 | Text | Verified |
| 0x211B bit 1 | The alliance with Two River was praised and more news was put off | `VK10:0:32` | 59 | Text | Verified |
| 0x211B bit 2 | Greenhill's fall was announced and students were to be chosen to infiltrate | `VK10:0:51` | 45 | Text | Verified, helped |
| 0x211B bit 3 | Teresa and Shin reunited after escaping Greenhill through secret paths | `VK10:0:59` | 17 | Text | Verified |
| 0x211B bit 4 | The party reached a spot on screen 3 | `VK07:3:66` and 1 more | 11 | Script | Verified |
| 0x211B bit 5 | The hero was told Viktor and Shu were waiting for a meeting | `VK07:3:69` and 1 more | 11 | Text | Verified |
| 0x211B bit 6 | The hero was asked to pick a small group to travel to Matilda | `VK10:0:64` | 17 | Text | Verified, helped |
| 0x211B bit 7 | The hero's sister insisted on coming along on the trip north | `VK07:3:17` and 1 more | 12 | Text | Verified |
| 0x211C bit 0 | The party returned from Matilda without an alliance but with many recruits | `VK10:0:77` | 77 | Text | Verified |
| 0x211C bit 1 | Someone came back to Pilika and said goodnight to the hero | `VK13:0:38` and 1 more | 11 | Text | Verified |
| 0x211C bit 3 | Someone brought alarming news that everyone was gathering in the square | `VK07:3:21` | 16 | Text | Verified |
| 0x211C bit 4 | Highland troops reported at Radat prompted a proposal to go and look | `VK10:0:82` | 43 | Text | Verified |
| 0x211D bit 2 | Someone was asked about waiting for the hero | `VK29:0:21` and 3 more | 8 | Text | Verified |
| 0x211D bit 3 | Shu said no strategy was needed and asked for the deployment signal | `VK10:0:99` | 9 | Text | Verified |
| 0x211D bit 4 | The hero gave the order to deploy | `VK10:0:100` and 1 more | 15 | Text | Verified, helped |
| 0x211D bit 5 | Shu said no strategy was needed and asked for the deployment signal | `VK10:0:99` and 1 more | 11 | Text | Verified, helped |
| 0x211D bit 6 | After talk of Lord Ridley, everyone was told to rest before countering Kiba | `VK10:0:122` | 18 | Text | Verified, helped |
| 0x211E bit 0 | The hero was told it was time to get up | `VK07:3:78` and 1 more | 43 | Text | Verified |
| 0x211E bit 1 | A plan splitting the army to meet the Highland assault was explained | `VK10:0:140` | 11 | Text | Verified |
| 0x211E bit 2 | The hero gave the order to set out | `VK10:0:141` and 1 more | 30 | Text | Verified |
| 0x211E bit 3 | The hero gave the order to set out | `VK10:0:141` and 1 more | 12 | Text | Verified |
| 0x211E bit 4 | Someone fled and planned to hide with Viktor until things calmed down | `VK01:0:26` and 2 more | 19 | Text | Verified |
| 0x211E bit 5 | The hero was scolded for wandering off and an alliance with Toran was debated | `VK10:0:169` | 20 | Text | Verified |
| 0x211E bit 6 | The council settled on asking the Toran Republic for an alliance | `VK10:0:184` | 32 | Text | Verified, helped |
| 0x211E bit 7 | Someone asked the hero to stop at South Window before going to Radat | `VK07:3:23` | 12 | Text | Verified |
| 0x211F bit 2 | The exhausted hero was asked to go to the great hall first | `VK34:0:24` and 2 more | 567 | Text | Verified, helped |
| 0x211F bit 3 | News arrived that a far larger Highland army was marching on the castle | `VK10:0:205` | 62 | Text | Verified, helped |
| 0x211F bit 4 | The hero's sister joined a late-night chat about old times | `VK29:0:44` and 6 more | 29 | Text | Verified |
| 0x211F bit 5 | Someone recalled life in Kyaro with Genkaku and urged the hero to sleep | `VK07:3:82` and 2 more | 6 | Text | Verified |
| 0x211F bit 6 | The hero's sister joined a late-night chat about old times | `VK29:0:44` | 6 | Text | Verified |
| 0x211F bit 7 | Someone reassured the hero, visiting late, about winning the war | `VK07:3:35` and 2 more | 6 | Text | Verified |
| 0x2120 bit 0 | The party reached a spot on screen 0 | `VK13:0:51` and 2 more | 25 | Script | Verified |
| 0x2120 bit 1 | Someone apologized for yesterday's words and told the hero to be careful | `VK07:3:87` and 8 more | 44 | Text | Verified |
| 0x2120 bit 2 | A report said Lord Ridley's forces had been ambushed and needed reinforcements | `VK10:0:224` | 15 | Text | Verified |
| 0x2120 bit 3 | A report said Lord Ridley's forces had been ambushed and needed reinforcements | `VK10:0:224` and 1 more | 23 | Text | Verified |
| 0x2120 bit 4 | A report said Lord Ridley's forces had been ambushed and needed reinforcements | `VK10:0:224` and 1 more | 9 | Text | Verified |
| 0x2120 bit 6 | A quarrel with a child ended with a strategy promised for tomorrow | `VK10:0:245` | 11 | Text | Verified |
| 0x2120 bit 7 | The party reached a spot on screen 0 | `VK13:0:60` and 2 more | 8 | Script | Verified |
| 0x2121 bit 0 | Someone called for the hero to get out of bed | `VK07:3:96` and 2 more | 28 | Text | Verified |
| 0x2121 bit 2 | A plan to beat the huge army by killing Luca Blight was explained | `VK10:0:256` | 17 | Text | Verified, helped |
| 0x2121 bit 3 | The army got ready to deploy, with Kiba's unit | `VK10:0:258` | 36 | Text | Verified |
| 0x2121 bit 4 | The army got ready to deploy, with Kiba's unit | `VK10:0:258` | 10 | Text | Verified |
| 0x2121 bit 6 | The wounded had been treated amid unease over Lord Shu's strategy | `VK10:0:291` | 20 | Text | Verified |
| 0x2121 bit 7 | Ridley returned alive and thanked the hero for saving him | `VK29:0:22` | 8 | Text | Verified |
| 0x2122 bit 0 | Leon Silverburg introduced himself to the hero and then slipped away | `VK29:0:27` | 4 | Text | Verified |
| 0x2122 bit 1 | Leon Silverburg introduced himself to the hero and then slipped away | `VK29:0:27` and 1 more | 30 | Text | Verified |
| 0x2122 bit 2 | The hero was asked to show Leon's letter left for Shu | `VK10:0:309` and 1 more | 11 | Text | Verified, helped |
| 0x2122 bit 3 | The ambush units for Luca Blight's night raid were chosen | `VK10:0:314` | 21 | Text | Verified, helped |
| 0x2122 bit 4 | Apple was told to call Chaco | `VK10:0:263` | 1 | Text | Verified |
| 0x2122 bit 5 | Apple was told to call Chaco and Mondo | `VK10:0:265` | 1 | Text | Verified |
| 0x2122 bit 6 | Apple was told to call Chaco and Sasuke | `VK10:0:264` | 1 | Text | Verified |
| 0x2122 bit 7 | Apple was told to call Sasuke and Mondo | `VK10:0:266` | 1 | Text | Verified |
| 0x2123 bit 0 | The hero was urged to decide on ambushing Luca Blight's night raid | `VK10:0:312` | 7 | Text | Verified |
| 0x2123 bit 3 | The victors were welcomed back and a defeated strategist conceded to someone | `VK27:0:1` | 0 | Text | Verified |
| 0x2123 bit 4 | The hero was cheered for winning, then fainted from exhaustion | `VK27:0:5` and 2 more | 1015 | Text | Verified |
| 0x2123 bit 6 | Someone who had nursed the hero after a collapse said good morning | `VK07:3:99` and 2 more | 22 | Text | Verified |
| 0x2123 bit 7 | An automatic scene ran on screen 0 | `VK10:0:326` | 1 | Script | Verified |
| 0x2124 bit 0 | Someone remarked to the hero that the war might soon be over | `VK01:0:27` and 4 more | 9 | Text | Verified |
| 0x2124 bit 3 | The castle's newly finished Guardian Deity was unveiled to cheers | `VK33:0:16` | 11 | Text | Verified |
| 0x2124 bit 4 | The castle's newly finished Guardian Deity was unveiled to cheers | `VK33:0:16` | 11 | Text | Verified, helped |
| 0x2124 bit 5 | The castle's newly finished Guardian Deity was unveiled to cheers | `VK33:0:16` | 11 | Text | Verified, helped |
| 0x2124 bit 6 | An automatic scene ran on screen 0 | `VK33:0:17` | 0 | Script | Verified, helped |
| 0x2125 bit 0 | The party arrived at the castle and went to see Shu in the great hall | `VK29:0:36` | 1 | Text | Verified |
| 0x2125 bit 1 | Culgan delivered Jowy Blight's letter proposing peace talks in Muse | `VK10:0:333` | 12 | Text | Verified, helped |
| 0x2125 bit 2 | Advisers debated whether the peace invitation to Muse was a trap | `VK10:0:336` | 15 | Text | Verified, helped |
| 0x2125 bit 3 | The acting mayor of Greenhill joined the hero's party bound for Muse | `VK10:0:338` | 23 | Text | Verified, helped |
| 0x2125 bit 4 | The party was seen off toward Muse by way of Coronet | `VK22:0:25` | 151 | Text | Verified |
| 0x2126 bit 0 | The party returned from the dangerous route east of Muse | `VK34:0:26` and 2 more | 14 | Text | Verified |
| 0x2126 bit 1 | Lord Shu was blamed for using Pilika and defended the choice | `VK29:0:30` | 17 | Text | Verified |
| 0x2126 bit 2 | Someone insisted on being fine and wondered about Pilika staying with Joei | `VK07:3:102` and 2 more | 6 | Text | Verified |
| 0x2126 bit 3 | Koyu of the Lampdragon bandits found the hero and asked a favor | `VK34:0:29` and 2 more | 19 | Text | Verified |
| 0x2126 bit 4 | Koyu of the Lampdragon bandits begged for help against a vampire's ghouls | `VK10:0:351` | 8 | Text | Verified |
| 0x2126 bit 5 | The hero's big sister demanded to join the fight against Neclord | `VK07:3:26` and 1 more | 5 | Text | Verified |
| 0x2127 bit 0 | The hero was told Shu waited upstairs with a plan | `VK29:0:32` and 4 more | 18 | Text | Verified |
| 0x2127 bit 1 | Tinto's help arrived and an attack on Greenhill, held by Yuber, was planned | `VK10:0:364` | 18 | Text | Verified |
| 0x2127 bit 2 | Someone left for a walk and told the listener not to stay up | `VK13:0:69` and 2 more | 61 | Text | Verified |
| 0x2127 bit 3 | A late-night talk turned to Odessa, an old love, and changing feelings | `VK37:0:4` and 9 more | 12 | Text | Verified |
| 0x2127 bit 4 | A stranger confirmed the hero's identity and attacked | `VK13:0:73` and 2 more | 64 | Text | Verified |
| 0x2127 bit 5 | A stranger confirmed the hero's identity and attacked | `VK13:0:73` and 2 more | 15 | Text | Verified |
| 0x2127 bit 6 | An assassin was caught after attacking the hero | `VK13:0:75` and 2 more | 42 | Text | Verified |
| 0x2127 bit 7 | Security was ordered tightened and the forces to liberate Greenhill were divided | `VK10:0:382` | 15 | Text | Verified, helped |
| 0x2128 bit 0 | The hero was asked to choose which army to accompany | `VK10:0:402` | 33 | Text | Verified |
| 0x2128 bit 1 | An assassin was caught after attacking the hero | `VK13:0:75` and 2 more | 1 | Text | Verified, helped |
| 0x2128 bit 2 | An assassin was caught after attacking the hero | `VK13:0:75` and 2 more | 1 | Text | Verified |
| 0x2128 bit 3 | The hero was asked to choose which army to accompany | `VK10:0:402` | 0 | Text | Verified |
| 0x2128 bit 4 | The hero was asked to choose which army to accompany | `VK10:0:402` | 2 | Text | Verified |
| 0x2128 bit 5 | The hero was asked to choose which army to accompany | `VK10:0:402` | 9 | Text | Verified |
| 0x2129 bit 0 | News came that Matilda had surrendered and attacking Muse was proposed | `VK10:0:452` | 824 | Text | Verified, helped |
| 0x2129 bit 1 | The hero was named general, with Hauser as lieutenant and Apple as strategist | `VK10:0:473` | 35 | Text | Verified, helped |
| 0x2129 bit 2 | Someone wondered how long the war would last and vowed to endure it | `VK34:5:1` | 13 | Text | Verified |
| 0x212A bit 0 | Someone consoled the hero after the failure to retake Muse | `VK29:0:35` | 26 | Text | Verified |
| 0x212A bit 1 | Lord Shu asked General Kiba to take a great gamble in battle | `VK13:0:18` and 2 more | 23 | Text | Verified |
| 0x212A bit 2 | A strategy for the decisive battle was proposed for the hero's approval | `VK13:0:23` and 2 more | 6 | Text | Verified |
| 0x212A bit 3 | The hero was asked for a decision and a meeting was assembled | `VK13:0:24` and 5 more | 34 | Text | Verified |
| 0x212A bit 4 | A risky plan to split Highland's larger army was announced | `VK26:0:13` | 28 | Text | Verified |
| 0x212B bit 7 | A risky plan to split Highland's larger army was announced | `VK26:0:13` | 16 | Text | Verified |
| 0x212C bit 0 | The hero was woken to see off General Kiba's departing army | `VK07:3:113` and 3 more | 28 | Text | Verified |
| 0x212C bit 1 | An automatic scene ran on screen 5 | `VK34:5:5` and 1 more | 63 | Script | Verified |
| 0x212C bit 2 | General Kiba and Klaus exchanged farewells before the battle | `VK34:0:32` and 2 more | 27 | Text | Verified |
| 0x212C bit 3 | Preparations were reported for marching through Greenhill to Matilda | `VK10:0:482` | 12 | Text | Verified |
| 0x212C bit 4 | The hero gave the word to fight for victory | `VK10:0:483` and 1 more | 33 | Text | Verified, helped |
| 0x212C bit 5 | Someone desperately begged for Eilie to be saved and apologized to the hero | `VK05:0:16` and 1 more | 18 | Text | Verified, helped |
| 0x212C bit 6 | Someone asked to speak with Lord Shu privately inside | `VK05:0:23` and 5 more | 392 | Text | Verified |
| 0x212C bit 7 | Someone asked to speak with Lord Shu privately inside | `VK05:0:23` and 2 more | 0 | Text | Verified, helped |
| 0x212D bit 0 | Highland retreated home and the hero was asked to order an invasion | `VK10:0:501` | 4 | Text | Verified |
| 0x212D bit 1 | The hero answered whether to give the order to invade Highland | `VK10:0:502` and 1 more | 11 | Text | Verified, helped |
| 0x212D bit 2 | The party reached a spot on screen 3 | `VK07:3:29` | 7 | Script | Verified |
| 0x212D bit 3 | Friends worried over the hero's collapse before the invasion of Highland | `VK16:0:7` and 3 more | 24 | Text | Verified |
| 0x212D bit 4 | Apple learned that Shu had expected the Muse attack plan to fail | `VK13:2:15` and 2 more | 23 | Text | Verified |
| 0x212D bit 5 | The hero was roused and told everyone had gathered in the great hall | `VK07:3:121` and 3 more | 28 | Text | Verified |
| 0x212D bit 6 | People waited anxiously to hear whether an injured woman would be okay | `VK05:0:18` and 2 more | 573 | Text | Verified, helped |
| 0x212E bit 0 | A strategy for the decisive battle was proposed for the hero's approval | `VK13:0:23` and 9 more | 3 | Text | Verified |
| 0x212E bit 1 | The hero was asked to order the march on L'Renouille | `VK26:0:41` and 1 more | 21 | Text | Verified |
| 0x212E bit 2 | An automatic scene ran on screen 5 | `VK34:5:6` | 2 | Script | Verified |
| 0x212F bit 0 | The hero woke to news that Makai and Gustav waited to meet | `VK07:3:123` and 3 more | 827 | Text | Verified |
| 0x212F bit 1 | The hero was congratulated on the war's end and asked for something more | `VK25:0:3` | 14 | Text | Verified, helped |
| 0x212F bit 2 | The birth of the hero's new country was announced | `VK25:0:4` | 15 | Text | Verified |
| 0x212F bit 3 | The hero woke to news that Makai and Gustav waited to meet | `VK07:3:123` and 3 more | 3 | Text | Verified |
| 0x212F bit 4 | The hero was stopped on the way out and reminded of home | `VK29:0:56` and 2 more | 17 | Text | Verified |
| 0x212F bit 5 | The birth of the hero's new country was announced | `VK25:0:4` | 0 | Text | Verified |
| 0x2135 bit 0 | Someone congratulated the leader on the great results | `VK10:0:27` | 3 | Text | Verified |
| 0x2135 bit 1 | Someone replied that success came from being with the listener | `VK10:0:28` and 1 more | 4 | Text | Verified |
| 0x2135 bit 2 | Someone said all was fine as long as the listener was safe | `VK10:0:31` and 1 more | 3 | Text | Verified |
| 0x2135 bit 3 | The hero was asked to stay and wait for battlefield reports | `VK10:0:411` | 10 | Text | Verified |
| 0x2135 bit 4 | An automatic scene ran on screen 0 | `VK10:0:412` | 2 | Script | Verified |
| 0x2135 bit 5 | A messenger reported that General Hauser had met enemies from Muse | `VK10:0:413` | 2 | Text | Verified |
| 0x2135 bit 6 | An automatic scene ran on screen 0 | `VK10:0:414` | 2 | Script | Verified |
| 0x2135 bit 7 | A report came of an army from Muse, and the hero answered Shu's plan | `VK10:0:415` | 2 | Text | Verified |
| 0x2136 bit 0 | An automatic scene ran on screen 0 | `VK10:0:416` | 2 | Script | Verified |
| 0x2136 bit 1 | A report came that Kiba's unit had met Highland's defenders | `VK10:0:417` | 2 | Text | Verified |
| 0x2136 bit 2 | An automatic scene ran on screen 0 | `VK10:0:418` | 2 | Script | Verified |
| 0x2136 bit 3 | A report said new Highland units kept falling back before General Hauser | `VK10:0:419` | 8 | Text | Verified |
| 0x2136 bit 4 | A report said new Highland units kept falling back before General Hauser | `VK10:0:419` and 3 more | 9 | Text | Verified |
| 0x2136 bit 5 | A report from Lord Shu identified the enemy facing General Kiba's unit | `VK10:0:427` | 2 | Text | Verified |
| 0x2136 bit 6 | An automatic scene ran on screen 0 | `VK10:0:428` | 10 | Script | Verified |
| 0x2136 bit 7 | A report came that Hauser had driven off the reinforcements | `VK10:0:429` | 10 | Text | Verified |
| 0x2137 bit 0 | A report came of an army from Muse, and the hero answered Shu's plan | `VK10:0:415` | 12 | Text | Verified, helped |
| 0x2137 bit 1 | A report came that Kiba's unit had met Highland's defenders | `VK10:0:417` | 12 | Text | Verified, helped |
| 0x2137 bit 2 | The hero was warned against a reckless order to General Hauser's unit | `VK10:0:425` and 1 more | 8 | Text | Verified, helped |
| 0x2137 bit 3 | An automatic scene ran on screen 0 | `VK10:0:438` | 2 | Script | Verified |
| 0x2137 bit 4 | Lord Shu sent word that Highland had withdrawn from Greenhill | `VK10:0:439` | 4 | Text | Verified |
| 0x2137 bit 7 | Lord Shu sent word that Highland had withdrawn from Greenhill | `VK10:0:439` | 4 | Text | Verified |
| 0x2138 bit 1 | The victors were welcomed back and a defeated strategist conceded to someone | `VK27:0:1` and 2 more | 163 | Text | Verified |
| 0x2138 bit 2 | Flik raged at a failure and someone agreed to tell the hero later | `VK05:3:3` and 2 more | 11 | Text | Verified |
| 0x2138 bit 3 | The party talked to or examined someone or something on screen 7 | `VK02:7:9` | 2 | Script | Verified |
| 0x2138 bit 4 | The party talked to or examined someone or something on screen 7 | `VK02:7:8` | 3 | Script | Verified |
| 0x2138 bit 5 | The party talked to or examined someone or something on screen 7 | `VK02:7:7` | 4 | Script | Verified |
| 0x2138 bit 6 | The party talked to or examined someone or something on screen 7 | `VK02:7:6` | 5 | Script | Verified |
| 0x2138 bit 7 | Someone regretted a failure and offered to teleport the listener anywhere | `VK29:0:38` | 2 | Text | Verified |
| 0x2139 bit 0 | Someone questioned whether the hero really wanted to accept such great power | `VK07:3:55` | 16 | Text | Verified |
| 0x2139 bit 2 | Teresa and Shin reunited after escaping Greenhill through secret paths | `VK10:0:59` and 7 more | 143 | Text | Verified |
| 0x2139 bit 3 | The Highland Army arrived to surround the castle and defenders readied | `VK24:0:71` | 16 | Text | Verified, helped |
| 0x2139 bit 6 | Someone desperately begged for Eilie to be saved and apologized to the hero | `VK05:0:16` | 24 | Text | Verified |
| 0x213A bit 0 | An eager cook asked to be hired and joined the army | `VK20:1:11` | 5 | Text | Verified |
| 0x213A bit 1 | An automatic scene ran on screen 1 | `VK20:1:14` | 2 | Script | Verified |
| 0x213A bit 2 | An automatic scene ran on screen 1 | `VK20:1:15` | 2 | Script | Verified |
| 0x213A bit 3 | An automatic scene ran on screen 1 | `VK20:1:16` | 3 | Script | Verified |
| 0x213A bit 4 | An automatic scene ran on screen 1 | `VK20:1:12` | 4 | Script | Verified |
| 0x213A bit 5 | Sir Flik was asked about past battles on the night before fighting | `VK37:0:1` and 1 more | 20 | Text | Verified |
| 0x213A bit 6 | A late-night talk turned to Odessa, an old love, and changing feelings | `VK37:0:4` and 1 more | 10 | Text | Verified |
| 0x213A bit 7 | The party reached a spot on screen 0 | `VK22:0:29` | 7 | Script | Verified |
| 0x213B bit 0 | Something tumbled and crashed with loud rumbling noises | `VK22:0:36` | 8 | Text | Verified, helped |
| 0x213B bit 6 | The party reached a spot on screen 0 | `VK13:0:88` and 3 more | 12 | Script | Verified |
| 0x213B bit 7 | Clive awoke wounded and doubted the gunner had really missed | `VK35:3:22` and 1 more | 5 | Text | Verified |
| 0x213C bit 0 | An automatic scene ran on screen 0 | `VK32:0:17` and 1 more | 4 | Script | Verified |
| 0x213C bit 1 | Someone panicked on realizing the real hero of the castle was present | `VK32:0:20` and 1 more | 2 | Text | Verified |
| 0x213C bit 2 | Someone met the hero out at night and praised the hero's leadership | `VK07:4:1` and 1 more | 4 | Text | Verified |
| 0x213C bit 3 | Gengen rallied the Kobolds on the eve of a big fight | `VK31:0:5` | 12 | Text | Verified |
| 0x213C bit 4 | Yoshino told her lord of hoping for a son like him | `VK31:2:9` and 4 more | 8 | Text | Verified |
| 0x213C bit 6 | Tomo's father explained why he would not return home before the war ended | `VK31:0:17` | 2 | Text | Verified |
| 0x213C bit 7 | Plans to resume a gypsy life after the war included the hero | `VK29:0:50` and 1 more | 5 | Text | Verified |
| 0x213D bit 0 | Leona served the hero hot lemon tea and offered encouragement | `VK31:1:26` | 3 | Text | Verified |
| 0x213D bit 1 | Jinkai challenged Hai Yo to a last cook-off for the recipe | `VK30:0:58` and 11 more | 4 | Text | Verified |
| 0x213D bit 2 | An automatic change ran on screen 1 | `VK06:1:8` | 4 | Script | Verified |
| 0x213D bit 3 | An automatic change ran on screen 2 | `VK06:2:6` | 5 | Script | Verified |
| 0x213D bit 5 | The castle's newly finished Guardian Deity was unveiled to cheers | `VK33:0:16` | 57 | Text | Verified |
| 0x213D bit 6 | Someone tried to cheer up the listener after a hopeless fight | `VK13:0:41` and 1 more | 12 | Text | Verified |
| 0x213D bit 7 | Tai Ho was greeted and the party set out toward Two River by boat | `VK10:0:16` | 4 | Text | Verified, helped |
| 0x213E bit 0 | An automatic scene ran on screen 3 | `VK07:3:108` and 2 more | 6 | Script | Verified |
| 0x2140 bit 6 | Greenhill's fall was announced and students were to be chosen to infiltrate | `VK10:0:51` and 1 more | 206 | Text | Verified, helped |
| 0x2141 bit 0 | An automatic change ran on screen 1 | `VK06:1:0` | 6 | Script | Verified |
| 0x2141 bit 1 | An automatic change ran on screen 1 | `VK06:1:1` | 11 | Script | Verified |
| 0x2141 bit 2 | An automatic change ran on screen 1 | `VK06:1:2` | 11 | Script | Verified |
| 0x2141 bit 3 | An automatic change ran on screen 1 | `VK06:1:3` | 14 | Script | Verified |
| 0x2141 bit 4 | Barbara was thought poisoned but had only swallowed a sleeping potion | `VK30:0:26` and 1 more | 13 | Text | Verified |
| 0x2141 bit 5 | An automatic change ran on screen 1 | `VK06:1:6` and 1 more | 11 | Script | Verified |
| 0x2141 bit 6 | An automatic change ran on screen 1 | `VK06:1:7` and 1 more | 11 | Script | Verified |
| 0x2141 bit 7 | An automatic change ran on screen 1 | `VK06:1:9` and 1 more | 12 | Script | Verified |
| 0x2142 bit 0 | An automatic change ran on screen 1 | `VK06:1:10` and 1 more | 10 | Script | Verified |
| 0x2142 bit 1 | An automatic change ran on screen 1 | `VK06:1:11` and 1 more | 12 | Script | Verified |
| 0x2142 bit 2 | An automatic change ran on screen 1 | `VK06:1:12` and 1 more | 13 | Script | Verified |
| 0x2142 bit 3 | Retso lost, returned the recipe and gave Hai Yo his own secret one | `VK30:0:56` and 2 more | 10 | Text | Verified |
| 0x2142 bit 4 | Jinkai challenged Hai Yo to a last cook-off for the recipe | `VK30:0:58` and 24 more | 39 | Text | Verified |
| 0x2142 bit 5 | Barbara was thought poisoned but had only swallowed a sleeping potion | `VK30:0:26` | 50 | Text | Verified |
| 0x2142 bit 6 | Barbara was thought poisoned but had only swallowed a sleeping potion | `VK30:0:26` | 50 | Text | Verified |
| 0x2142 bit 7 | An automatic change ran on screen 1 | `VK06:1:4` and 1 more | 3 | Script | Verified |
| 0x2148 bit 2 | Someone showed the hero the castle and went off for a walk | `VK01:2:105` | 4 | Text | Verified, helped |
| 0x2163 bit 6 | The hero was asked to choose which army to accompany | `VK10:0:402` and 1 more | 16 | Text | Verified |
| 0x2179 bit 4 | A craftsman asked the hero to retrieve tools left at home | `VK13:0:59` and 3 more | 8 | Text | Verified |
| 0x2186 bit 2 | The party reached a spot on screen 4 | `VJ21:4:3` | 4 | Script | Verified, helped |
| 0x2186 bit 3 | The party reached a spot on screen 4 | `VJ22:4:3` | 4 | Script | Verified, helped |
| 0x2188 bit 6 | The party reached a spot on screen 4 | `VJ23:4:6` and 1 more | 6 | Script | Verified |
| 0x2189 bit 5 | The party talked to or examined someone or something on screen 1 | `VJ23:1:4` | 5 | Script | Verified |
| 0x2189 bit 6 | The party talked to or examined someone or something on screen 4 | `VJ23:4:5` | 5 | Script | Verified |
| 0x218A bit 4 | The party reached a spot on screen 0 | `VK14:0:56` | 1 | Script | Verified |

## Highway Village

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20C9 bit 0 | Someone rushed past, saying there was no time to stop | `VI12:1:17` | 11 | Text | Verified |
| 0x20C9 bit 1 | The innkeeper chatted with Sir Humphrey about his stay and Harmonia | `VI12:1:19` | 10 | Text | Verified |
| 0x20C9 bit 2 | Futch promised Kent a ride if he ever got a new dragon | `VI12:0:15` and 1 more | 7 | Text | Verified |
| 0x20C9 bit 3 | Humphrey paid for the party's lodging after a quiet talk | `VI12:1:25` | 10 | Text | Verified, helped |
| 0x20C9 bit 4 | Kent ran off to Rakutei Mountain after hearing a rumor | `VI12:0:18` and 1 more | 2 | Text | Verified |
| 0x20C9 bit 5 | Kent ran off to Rakutei Mountain after hearing a rumor | `VI12:0:18` | 10 | Text | Verified |
| 0x20C9 bit 6 | Kent was not at home, so waiting until tomorrow was decided | `VI12:1:29` | 6 | Text | Verified, helped |
| 0x20C9 bit 7 | The innkeeper welcomed another night's stay in the village | `VI12:1:32` and 1 more | 20 | Text | Verified |
| 0x20CA bit 0 | Kent went missing, and the party set out for Rakutei Mountain | `VI12:1:34` | 10 | Text | Verified |
| 0x20CB bit 2 | Futch, a former Dragon Knight, and a companion offered the hero their help | `VI12:1:42` and 1 more | 6 | Text | Verified |
| 0x20CB bit 3 | Futch said goodbye to Kent, promising to become a Dragon Knight again | `VI12:0:23` | 8 | Text | Verified |
| 0x20CD bit 0 | The party found: Recipe #32 | `VI12:1:69` | 1 | Object | Verified |
| 0x20CD bit 1 | The party found: Calf | `VI12:0:66` | 4 | Object | Verified, helped |
| 0x20CD bit 5 | The party found: Calf | `VI12:0:68` | 4 | Object | Verified, helped |

## Kobold Village

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20DB bit 2 | The party found: item 0x67 of kind 2 | `VH03:0:55` | 2 | Object | Verified |
| 0x20DB bit 3 | The party found: Recipe #13 | `VH03:1:5` | 2 | Object | Verified |
| 0x20EB bit 1 | Two travelers reached Kobold Village with heavy bags for a test | `VH03:0:77` | 2 | Text | Verified, helped |
| 0x20EB bit 2 | Hix was urged to take the Test of the Unicorn | `VH03:0:78` | 4 | Text | Verified, helped |
| 0x20EB bit 3 | Tengaar pushed a reluctant Hix to face the unicorn despite local objections | `VH03:1:37` | 6 | Text | Verified |
| 0x20EB bit 4 | Tengaar would not wake, and Hix learned the Blue Stone is sold in South Window | `VH03:1:39` | 11 | Text | Verified |
| 0x20EB bit 6 | The Blue Stone was delivered, and the Red Flower was sought next | `VH03:1:40` | 8 | Text | Verified |
| 0x20EC bit 0 | The Red Flower was delivered, and the Green Bell was sought next | `VH03:1:41` | 7 | Text | Verified |
| 0x20EC bit 2 | The Green Bell was brought back, but Tengaar had gone to the Unicorn Woods | `VH03:1:42` | 10 | Text | Verified |
| 0x20EC bit 3 | Hix resolved to save Tengaar and asked the hero to set out | `VH03:0:79` | 4 | Text | Verified |
| 0x20EC bit 5 | The unicorn acknowledged Hix as a warrior, and he joined the hero with Tengaar | `VH03:1:43` | 5 | Text | Verified |
| 0x20ED bit 4 | A child named Yuzu was promised help after sheep strayed into the woods | `VH03:0:85` | 2 | Text | Verified, helped |
| 0x20EF bit 0 | Yuzu gratefully agreed to take the sheep to the castle | `VH03:0:87` | 5 | Text | Verified |

## Kuskus

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x2124 bit 2 | People hailed Lord hero about a messenger and rumors of the war ending | `VD16:0:38` | 3 | Text | Verified |
| 0x2143 bit 0 | A promise was kept and the group set off for South Window | `VD16:0:34` | 8 | Text | Verified |
| 0x2143 bit 6 | A promise was kept and the group set off for South Window | `VD16:0:34` | 1 | Text | Verified |
| 0x2143 bit 7 | A promise was kept and the group set off for South Window | `VD16:0:34` | 1 | Text | Verified |
| 0x2144 bit 0 | The party talked to or examined someone or something on screen 0 | `VD01:0:7` | 5 | Script | Verified |
| 0x2144 bit 1 | Oulan, a jobless bodyguard, rescued someone from thugs demanding gold and women | `VD01:0:30` | 8 | Text | Verified, helped |
| 0x2144 bit 4 | A fisherman offered to join if the hero won 5,000 potch at dice | `VD16:0:43` and 1 more | 2 | Text | Verified, helped |
| 0x2144 bit 6 | A shy dancer offered to join if the hero could keep up with a dance | `VD01:1:68` | 2 | Text | Verified, helped |
| 0x2144 bit 7 | A sharpener asked to join after seeing the Star Dragon Sword | `VD01:1:64` | 2 | Text | Verified, helped |
| 0x2145 bit 0 | The hero was taken to see a Highland ship that had just arrived | `VD01:0:32` | 9 | Text | Verified |
| 0x2145 bit 1 | People hailed Lord hero about a messenger and rumors of the war ending | `VD16:0:38` | 4 | Text | Verified |
| 0x2145 bit 6 | An automatic scene ran on screen 0 | `VD01:0:34` | 1 | Script | Verified, helped |
| 0x2145 bit 7 | An automatic scene ran on screen 0 | `VD01:0:33` | 1 | Script | Verified, helped |
| 0x21BB bit 6 | Someone handed over a recipe | `VD01:1:43` | 2 | Text | Verified |

## Kyaro

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20A9 bit 3 | Someone relieved to see the hero prepared to leave after praying to Genkaku | `VA05:0:14` and 7 more | 58 | Text | Verified |
| 0x20A9 bit 5 | A former captain ambushed the hero and ordered everyone taken | `VA05:0:30` and 6 more | 67 | Text | Verified |
| 0x20AC bit 0 | An automatic scene ran on screen 0 | `VA04:0:5` | 5 | Script | Verified |
| 0x20AD bit 0 | Back in Kyaro, the travelling companions said goodbye and went their separate ways | `VA03:0:82` and 2 more | 59 | Text | Verified |
| 0x20AD bit 1 | A former captain ambushed the hero and ordered everyone taken | `VA05:0:30` and 3 more | 107 | Text | Verified |
| 0x20AD bit 2 | The party reached a spot on screen 0 | `VA03:0:86` and 6 more | 15 | Script | Verified |
| 0x20AD bit 3 | Someone tearfully pleaded with a mother who would not believe her son | `VA03:0:87` and 1 more | 15 | Text | Verified |
| 0x20AD bit 4 | A former captain ambushed the hero and ordered everyone taken | `VA05:0:30` and 3 more | 12 | Text | Verified |
| 0x20AE bit 1 | The party reached a spot on screen 0 | `VA03:0:94` | 1 | Script | Verified |
| 0x20AE bit 2 | Someone paused before leaving, wondering about the future, then urged not looking back | `VA03:0:95` | 0 | Text | Verified |
| 0x20AE bit 3 | Someone paused before leaving, wondering about the future, then urged not looking back | `VA03:0:95` | 6 | Text | Verified |
| 0x20AE bit 6 | Someone paused before leaving, wondering about the future, then urged not looking back | `VA03:0:95` | 0 | Text | Verified |
| 0x20CC bit 0 | Someone suggested taking one valuable vase as money for running away | `VA12:0:8` | 1 | Text | Verified |
| 0x20CC bit 1 | Someone suggested taking one valuable vase as money for running away | `VA12:0:8` | 1 | Text | Verified |
| 0x20CC bit 2 | Someone suggested taking one valuable vase as money for running away | `VA12:0:8` | 1 | Text | Verified, helped |
| 0x20CC bit 3 | Someone suggested taking one valuable vase as money for running away | `VA12:0:8` | 4 | Text | Verified |
| 0x20CC bit 4 | The party talked to or examined someone or something on screen 0 | `VA12:0:12` | 1 | Script | Verified |
| 0x20CE bit 1 | The party found: Hunter, Trio Painting | `VA05:0:12` | 0 | Object | Verified, helped |
| 0x20CE bit 2 | The party found: Hunter, Trio Painting | `VA05:0:12` | 0 | Object | Verified, helped |
| 0x20CE bit 3 | The party found: Hunter, Trio Painting | `VA05:0:12` | 0 | Object | Verified, helped |
| 0x20CE bit 5 | The party found: Hunter, Trio Painting | `VA05:0:12` | 2 | Object | Verified, helped |
| 0x20D1 bit 0 | The party reached a spot on screen 0 | `VA03:0:101` | 9 | Script | Verified |
| 0x20D1 bit 1 | The party reached a spot on screen 0 | `VA05:0:45` | 9 | Script | Verified |
| 0x20D1 bit 2 | The party reached a spot on screen 0 | `VA03:0:103` | 6 | Script | Verified |
| 0x20D1 bit 3 | The party reached a spot on screen 0 | `VA03:0:106` | 10 | Script | Verified |
| 0x20E5 bit 3 | The party talked to or examined someone or something on screen 0 | `VA05:0:11` | 6 | Script | Verified, helped |
| 0x20F8 bit 0 | The party talked to or examined someone or something on screen 1 | `VA03:1:6` | 2 | Script | Verified |
| 0x20F8 bit 1 | Someone in Kyaro angrily confronted the hero for daring to show up | `VA03:0:47` | 2 | Text | Verified |
| 0x20F8 bit 2 | The party talked to or examined someone or something on screen 1 | `VA03:1:23` | 2 | Script | Verified |
| 0x20F8 bit 3 | The party talked to or examined someone or something on screen 1 | `VA03:1:62` and 1 more | 4 | Script | Verified |
| 0x20F8 bit 4 | The party talked to or examined someone or something on screen 1 | `VA03:1:1` | 2 | Script | Verified |
| 0x20F8 bit 5 | The party talked to or examined someone or something on screen 0 | `VA03:0:58` | 0 | Script | Verified |

## L'Renouille

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20D8 bit 6 | Lord Luca welcomed a strong new general summoned for the decisive battle | `VJ13:0:9` | 2 | Text | Verified, helped |
| 0x20D9 bit 5 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 3 | Text | Verified |
| 0x2103 bit 2 | Word of the Highland Army led to plans for a split final attack | `VJ14:0:1` | 3 | Text | Verified |
| 0x2103 bit 3 | Someone traded bitter words with Shu about strategy and serving Highland | `VJ15:0:2` | 7 | Text | Verified |
| 0x2103 bit 4 | Apple cried out for Shu before the march on L'Renouille was ordered | `VJ15:0:5` | 2 | Text | Verified |
| 0x2108 bit 0 | A Silverburg strategist discussed a plot concerning Kiba with a relative by marriage | `VJ10:0:2` | 7 | Text | Verified |
| 0x2108 bit 1 | Jillia received permission to marry, then wept over a brother's deed | `VJ10:0:5` | 12 | Text | Verified |
| 0x2108 bit 2 | Lord Luca overruled a cautious plan and chose to strike the castle first | `VJ13:0:4` | 23 | Text | Verified |
| 0x2108 bit 3 | Someone who took Greenhill asked to marry Princess Jillia | `VJ13:0:1` | 7 | Text | Verified |
| 0x2108 bit 4 | A defiant captive left behind by the army was condemned after Radat fell | `VJ13:0:7` and 1 more | 5 | Text | Verified |
| 0x2108 bit 5 | Lord Luca welcomed a strong new general summoned for the decisive battle | `VJ13:0:9` | 10 | Text | Verified, helped |
| 0x2108 bit 6 | Highland soldiers were rallied and a sacrifice was offered to the Beast Rune | `VJ19:0:1` | 32 | Text | Verified |
| 0x2108 bit 7 | The hero was asked to choose companions for the assault on L'Renouille | `VJ01:0:3` | 50 | Text | Verified, helped |
| 0x2109 bit 0 | Teresa vowed to investigate a murder claim against her father, and Lucia relented | `VJ02:0:12` | 26 | Text | Verified, helped |
| 0x2109 bit 1 | A dying man apologized for how he and Genkaku had sealed their runes | `VJ02:2:4` | 20 | Text | Verified |
| 0x2109 bit 2 | The beaten defenders, including Culgan, chose to die with their country | `VJ07:0:6` | 18 | Text | Verified, helped |
| 0x2109 bit 3 | Pilika and Jillia bade farewell to Jowy | `VJ09:0:1` | 15 | Text | Verified |
| 0x210B bit 0 | Someone admitted the end had come and spoke of the Beast Rune | `VJ08:0:3` | 8 | Text | Verified |
| 0x2123 bit 5 | Jillia Blight took Jowy as husband, and he pledged to serve her | `VJ08:1:1` | 13 | Text | Verified |
| 0x2138 bit 0 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 1168 | Text | Verified |
| 0x2185 bit 0 | An automatic scene ran on screen 0 | `VJ16:0:1` | 201 | Script | Verified |
| 0x2185 bit 1 | An automatic scene ran on screen 0 | `VJ08:0:9` | 6 | Script | Verified |
| 0x2185 bit 3 | The party reached a spot on screen 1 | `VJ02:1:20` and 1 more | 4 | Script | Verified |
| 0x2185 bit 4 | The party reached a spot on screen 1 | `VJ02:1:26` and 1 more | 5 | Script | Verified |
| 0x2185 bit 5 | The party reached a spot on screen 2 | `VJ02:2:30` and 1 more | 4 | Script | Verified |
| 0x2185 bit 6 | The party reached a spot on screen 1 | `VJ02:1:31` | 3 | Script | Verified |
| 0x2185 bit 7 | The party reached a spot on screen 0 | `VJ02:0:38` and 1 more | 4 | Script | Verified |
| 0x2186 bit 0 | The party reached a spot on screen 5 | `VJ18:5:3` | 5 | Script | Verified, helped |
| 0x2186 bit 4 | The party reached a spot on screen 0 | `VJ11:0:22` | 3 | Script | Verified |
| 0x2186 bit 5 | The party reached a spot on screen 0 | `VJ03:0:22` | 3 | Script | Verified |
| 0x2186 bit 6 | The party reached a spot on screen 1 | `VJ03:1:13` | 3 | Script | Verified |
| 0x2186 bit 7 | The party reached a spot on screen 1 | `VJ03:1:17` | 3 | Script | Verified |
| 0x2187 bit 0 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 4 | Text | Verified |
| 0x2187 bit 1 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 4 | Text | Verified |
| 0x2187 bit 2 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 5 | Text | Verified |
| 0x2187 bit 3 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 5 | Text | Verified |
| 0x2187 bit 4 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 6 | Text | Verified |
| 0x2187 bit 5 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 4 | Text | Verified |
| 0x2187 bit 6 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 3 | Text | Verified |
| 0x2187 bit 7 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 3 | Text | Verified |
| 0x2188 bit 0 | Someone insisted that a missing man would return and bring peace | `VJ01:0:41` | 4 | Text | Verified |
| 0x2188 bit 1 | The party reached a spot on screen 0 | `VJ04:0:26` and 1 more | 8 | Script | Verified |
| 0x2188 bit 2 | The party reached a spot on screen 0 | `VJ04:0:32` | 3 | Script | Verified |
| 0x2188 bit 3 | The party reached a spot on screen 1 | `VJ05:1:28` | 3 | Script | Verified |
| 0x2188 bit 4 | The party reached a spot on screen 1 | `VJ05:1:32` | 3 | Script | Verified |
| 0x2188 bit 5 | The party reached a spot on screen 0 | `VJ05:0:29` | 7 | Script | Verified |
| 0x218A bit 0 | Highland defenders challenged the hero before the Blight throne room | `VJ07:0:3` | 0 | Text | Verified |
| 0x218A bit 2 | An automatic scene ran on screen 0 | `VJ16:0:1` | 0 | Script | Verified |
| 0x21B9 bit 0 | The party found: Robe of Mist | `VJ02:2:41` | 3 | Object | Verified |
| 0x21B9 bit 1 | The party found: Bolt of Wrath | `VJ02:2:38` | 3 | Object | Verified |
| 0x21B9 bit 2 | The party found: Fury | `VJ02:1:37` | 3 | Object | Verified |
| 0x21B9 bit 3 | The party found: Champion's | `VJ03:2:11` | 3 | Object | Verified |
| 0x21B9 bit 4 | The party found: Wind Amulet | `VJ03:2:14` | 3 | Object | Verified |
| 0x21B9 bit 5 | The party found: Stone of Power | `VJ05:0:20` | 3 | Object | Verified |
| 0x21B9 bit 6 | The party found: Stone of Defense | `VJ05:0:23` | 3 | Object | Verified |
| 0x21B9 bit 7 | The party found: Escape Talisman | `VJ05:1:15` | 3 | Object | Verified |
| 0x21BA bit 0 | The party found: Goldlet | `VJ04:0:17` | 3 | Object | Verified |
| 0x21BA bit 1 | The party found: Window Set #7 | `VJ05:2:21` | 3 | Object | Verified |
| 0x21BA bit 2 | The party found: Medicine | `VJ02:2:45` | 2 | Object | Verified |
| 0x21BA bit 3 | The party found: Medicine | `VJ02:2:47` | 2 | Object | Verified |
| 0x21BA bit 4 | The party found: Mega Medicine | `VJ02:2:49` | 2 | Object | Verified |

## Lakewest

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20EB bit 0 | Someone was overjoyed to find Flik and Viktor still alive | `VH02:1:20` | 1 | Text | Verified, helped |
| 0x2107 bit 2 | A man asked the innkeeper about Elza, and got the letter she had left | `VH02:1:27` | 14 | Text | Verified |
| 0x215A bit 0 | The party got directions to Two River and a letter of introduction | `VH02:0:14` and 1 more | 4 | Text | Verified |
| 0x215A bit 1 | The party got directions to Two River and a letter of introduction | `VH02:0:14` | 2 | Text | Verified |
| 0x2167 bit 7 | A leader from Tinto proposed joining forces against the coming zombies | `VG18:1:10` | 5 | Text | Verified |
| 0x2168 bit 0 | Someone from Tinto apologized for an insult, and urged an alliance | `VG18:1:11` | 6 | Text | Verified |
| 0x2168 bit 1 | The party talked about Gustav before going to bed | `VG18:1:15` | 2 | Text | Verified |
| 0x2168 bit 2 | The party talked about Gustav before going to bed | `VG18:1:15` and 1 more | 6 | Text | Verified |
| 0x2168 bit 3 | The hero overslept and heard that Ridley and Klaus had arrived | `VG18:1:17` | 5 | Text | Verified |
| 0x2168 bit 4 | Ridley and Klaus reported with troops, and a child raised a monster alarm | `VG18:1:29` | 7 | Text | Verified |
| 0x2168 bit 7 | Accusations against the hero were rebuked by the general of Two River | `VG18:1:36` | 10 | Text | Verified, helped |
| 0x2169 bit 0 | Someone proposed resuming the talks about an attack by Neclord | `VG18:1:39` | 1 | Text | Verified, helped |
| 0x2169 bit 1 | The hero was consoled about Lord Jess before strategy talks on Neclord resumed | `VG18:1:41` | 0 | Text | Verified |
| 0x2169 bit 2 | Someone proposed resuming the talks about an attack by Neclord | `VG18:1:39` and 2 more | 10 | Text | Verified |
| 0x2169 bit 3 | The troops were told to prepare, and someone openly declared distrust of the hero | `VG18:1:42` | 5 | Text | Verified |
| 0x2169 bit 4 | The inconclusive talks ran late, and Klaus advised going to bed early | `VG18:1:44` | 8 | Text | Verified, helped |
| 0x2169 bit 5 | Nanami chatted with Lilly, who was looking for her strong father | `VG18:1:46` | 2 | Text | Verified, helped |
| 0x2169 bit 6 | Someone denied wanting a fight but declared distrust over Anabelle | `VG18:1:49` and 1 more | 4 | Text | Verified |
| 0x2169 bit 7 | Someone promised to wake the hero in the morning and said good night | `VG18:1:51` | 13 | Text | Verified |
| 0x216A bit 0 | The hero was awakened by an acquaintance who spoke about the future | `VG18:1:52` | 4 | Text | Verified, helped |
| 0x216A bit 2 | Someone urged the hero to stop fighting, then passed it off as teasing | `VG18:1:61` | 189 | Text | Verified |
| 0x216A bit 3 | Someone urged the hero to stop fighting, then passed it off as teasing | `VG18:1:61` | 136 | Text | Verified |
| 0x216A bit 4 | Someone urged the hero to stop fighting, then passed it off as teasing | `VG18:1:61` | 156 | Text | Verified |
| 0x216A bit 5 | The hero was cheerfully roused from bed in the morning | `VG18:1:64` | 8 | Text | Verified |
| 0x216A bit 6 | Master Gustav was warned that Jess was sending soldiers into battle | `VG18:1:67` | 7 | Text | Verified, helped |
| 0x216B bit 0 | Someone hoped that the information Jess had acted on was correct | `VG18:1:69` | 4 | Text | Verified |
| 0x216D bit 2 | The party paused to check nothing was left behind before setting out | `VG18:1:72` | 7 | Text | Verified, helped |
| 0x216D bit 3 | A note was left so nobody would think the party was lost | `VG18:1:74` | 10 | Text | Verified |
| 0x2178 bit 0 | The party talked to or examined someone or something on screen 1 | `VH02:1:14` and 1 more | 7 | Script | Verified, helped |
| 0x2178 bit 1 | Someone was overjoyed to find Flik and Viktor still alive | `VH02:1:20` | 6 | Text | Verified, helped |
| 0x2182 bit 7 | Granny told the hero about Tetsu, a bath maker | `VH02:1:29` | 2 | Text | Verified, helped |
| 0x2183 bit 0 | Granny told the hero about a shy boy named Sid | `VH02:1:30` | 2 | Text | Verified, helped |
| 0x2183 bit 1 | Granny told the hero about bandits at Kuskus Town | `VH02:1:31` | 2 | Text | Verified, helped |
| 0x2183 bit 2 | Granny agreed to travel to the castle on her own | `VH02:1:32` | 6 | Text | Verified, helped |
| 0x2183 bit 3 | The party reached a spot on screen 0 | `VH02:0:3` and 1 more | 4 | Script | Verified |
| 0x2183 bit 4 | An out-of-work bath maker greeted the hero doubtfully | `VH02:1:35` | 2 | Text | Verified |
| 0x2183 bit 5 | The bath maker suggested that the tired-looking hero take a bath | `VH02:1:36` | 2 | Text | Verified |
| 0x2183 bit 6 | An out-of-work bath maker greeted the hero doubtfully | `VH02:1:35` and 3 more | 5 | Text | Verified |
| 0x2183 bit 7 | An out-of-work bath maker greeted the hero doubtfully | `VH02:1:35` and 1 more | 4 | Text | Verified, helped |
| 0x2184 bit 0 | A shopkeeper told the hero to go home for being too young | `VH02:1:40` | 2 | Text | Verified |
| 0x2184 bit 1 | Someone who dislikes brats doubted that the hero led the army | `VH02:1:42` and 2 more | 3 | Text | Verified |
| 0x2184 bit 2 | Someone gruffly challenged the hero and doubted the invitation to join | `VH02:1:43` | 3 | Text | Verified |
| 0x2184 bit 3 | Someone who dislikes brats doubted that the hero led the army | `VH02:1:42` and 2 more | 7 | Text | Verified |
| 0x2184 bit 4 | Someone kept a promise, closed up shop, and joined the army | `VH02:1:46` | 10 | Text | Verified |
| 0x218F bit 3 | Someone who dislikes brats doubted that the hero led the army | `VH02:1:42` and 2 more | 0 | Text | Verified |
| 0x21C7 bit 1 | The party found: item 0x66 of kind 2 | `VH02:0:67` | 2 | Object | Verified |
| 0x21C7 bit 2 | Someone gave the hero the Sunomono recipe as healthy food | `VH02:1:106` and 1 more | 3 | Text | Verified |
| 0x21C7 bit 3 | The party found: Chick | `VH02:0:72` | 4 | Object | Verified |
| 0x21C7 bit 4 | The party found: Cabbage seed | `VH02:0:69` | 2 | Object | Verified |
| 0x21C8 bit 3 | The party found: Mother Earth | `VG18:1:89` | 3 | Object | Verified |

## Mercenary Fortress

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x2149 bit 1 | The oily-floor chore was praised, then someone came searching to free the hero | `VB11:2:83` | 3 | Text | Verified |
| 0x2149 bit 5 | The fort fell and someone set off with the hero to save Pilika | `VB02:0:64` | 0 | Text | Verified |
| 0x2149 bit 7 | The hero was given a prisoner's room, met Pohl and started chores | `VB11:2:13` | 7 | Text | Verified |
| 0x214A bit 0 | The hero was given a prisoner's room, met Pohl and started chores | `VB11:2:13` | 35 | Text | Verified |
| 0x214A bit 1 | An automatic scene ran on screen 2 | `VB11:2:36` | 20 | Script | Verified |
| 0x214A bit 2 | The party talked to or examined someone or something on screen 2 | `VB11:2:15` and 2 more | 9 | Script | Verified |
| 0x214A bit 3 | The hero finished a job, had supper and got a shopping errand | `VB11:2:47` | 26 | Text | Verified |
| 0x214A bit 4 | The party talked to or examined someone or something on screen 2 | `VB11:2:58` and 1 more | 4 | Script | Verified |
| 0x214A bit 5 | The party talked to or examined someone or something on screen 0 | `VB11:0:23` | 4 | Script | Verified |
| 0x214A bit 6 | A supplier handed the prisoner the boots for the errand | `VB11:2:52` | 4 | Text | Verified |
| 0x214A bit 7 | Someone found the flour was out and asked the hero to visit Ryube | `VB11:2:67` and 2 more | 34 | Text | Verified, helped |
| 0x214B bit 0 | Leona asked Gengen to escort the child to Ryube with Tuta | `VB11:0:30` and 2 more | 13 | Text | Verified |
| 0x214B bit 1 | Someone gave the hero directions northeast to Ryube with Gengen and Tuta | `VB11:0:34` | 15 | Text | Verified |
| 0x214B bit 2 | Companions said goodbye to the hero and someone went off to eat | `VB11:0:37` | 5 | Text | Verified, helped |
| 0x214B bit 3 | Someone said extra food had been ordered for the hard-working hero | `VB11:2:71` | 5 | Text | Verified |
| 0x214B bit 4 | The hero was told to wipe spilled oil off the floor with a rag | `VB11:2:73` | 26 | Text | Verified |
| 0x214B bit 5 | An automatic scene ran on screen 0 | `VB11:0:41` and 4 more | 8 | Script | Verified |
| 0x214C bit 0 | The oily-floor chore was praised, then someone came searching to free the hero | `VB11:2:83` | 25 | Text | Verified |
| 0x214C bit 1 | The oily-floor chore was praised, then someone came searching to free the hero | `VB11:2:83` | 14 | Text | Verified |
| 0x214C bit 4 | Jowy Atreides was questioned after coming to rescue the hero and was jailed | `VB11:1:36` | 9 | Text | Verified |
| 0x214C bit 5 | The prisoners escaped using a bent spoon, flint, oily rag and rope | `VB11:2:90` | 8 | Text | Verified |
| 0x214C bit 6 | Someone used a rag and flint to get past a locked door | `VB11:0:45` | 35 | Text | Verified |
| 0x214C bit 7 | The party climbed down by rope and fled despite worries about Kyaro | `VB15:0:8` | 125 | Text | Verified |
| 0x214F bit 1 | The party returned to the mercenary fort and was told to rest or find recruits | `VB02:0:21` and 1 more | 34 | Text | Verified |
| 0x214F bit 7 | Apple, Mathiu's student, was introduced and the boys were sent to rest | `VB14:1:28` | 6 | Text | Verified, helped |
| 0x2150 bit 0 | Jowy or someone confided torn loyalties while Pilika had cried herself to sleep | `VB14:2:17` | 8 | Text | Verified |
| 0x2150 bit 1 | Someone told the two downcast boys that Viktor was calling them | `VB14:2:18` and 2 more | 11 | Text | Verified |
| 0x2150 bit 2 | Plans to defend the fort included Fire Spears that Tsai needed to repair | `VB14:1:31` | 9 | Text | Verified |
| 0x2150 bit 3 | The hero answered someone who asked for the least that could be done | `VB14:1:34` and 3 more | 6 | Text | Verified |
| 0x2150 bit 4 | The hero received money for Tsai and set out toward Ryube Village | `VB14:1:36` | 13 | Text | Verified, helped |
| 0x2150 bit 5 | Pilika asked the departing uncles to promise not to leave her | `VB14:2:25` | 3 | Text | Verified |
| 0x2151 bit 2 | Pilika welcomed the hero and Jowy back and urged them to hurry | `VB02:0:28` | 14 | Text | Verified |
| 0x2151 bit 3 | Tsai arrived to repair the Fire Spears and the boys were told to flee | `VB14:1:42` | 9 | Text | Verified |
| 0x2151 bit 4 | Flik set a test requiring the hero to wound him to fight | `VB14:1:50` and 1 more | 12 | Text | Verified |
| 0x2151 bit 5 | An automatic scene ran on screen 1 | `VB14:1:48` and 1 more | 4 | Script | Verified |
| 0x2151 bit 6 | Someone urged the hero to act over the village burned by Luca Blight | `VB02:0:29` | 5 | Text | Verified |
| 0x2152 bit 0 | Someone asked what the hero wanted | `VB14:1:45` and 2 more | 6 | Text | Verified, helped |
| 0x2152 bit 1 | Flik set a test requiring the hero to wound him to fight | `VB14:1:50` and 1 more | 12 | Text | Verified |
| 0x2152 bit 2 | Flik approved the hero, and Viktor gave the boys a company to name | `VB14:1:52` | 18 | Text | Verified |
| 0x2152 bit 3 | Everyone was summoned to the square because the Highland Army was coming | `VB14:2:35` | 37 | Text | Verified, helped |
| 0x2152 bit 4 | The fort prepared traps and Fire Spears as the Highland Army approached | `VB02:0:37` | 11 | Text | Verified |
| 0x2152 bit 5 | The fort prepared traps and Fire Spears as the Highland Army approached | `VB02:0:37` and 1 more | 14 | Text | Verified, helped |
| 0x2152 bit 7 | A first battle was won, then the Highland Army attacked again at once | `VB02:0:49` | 13 | Text | Verified, helped |
| 0x2153 bit 0 | A first battle was won, then the Highland Army attacked again at once | `VB02:0:49` and 1 more | 13 | Text | Verified |
| 0x2153 bit 2 | The fort fell and someone set off with the hero to save Pilika | `VB02:0:64` | 21 | Text | Verified |
| 0x2153 bit 3 | Luca's cruelty at the burning fort was answered by a vow to win | `VB19:1:27` | 24 | Text | Verified |
| 0x2153 bit 5 | The party reached a spot on screen 0 | `VB19:0:16` | 2 | Script | Verified |
| 0x2153 bit 7 | The party reached a spot on screen 0 | `VB19:0:14` | 3 | Script | Verified |
| 0x2154 bit 0 | Pilika lost her voice and the party hurried on toward Muse City | `VB15:1:1` and 1 more | 186 | Text | Verified |
| 0x2154 bit 6 | Someone urged the troops to hold out for Lord hero and the army | `VB10:0:17` | 8 | Text | Verified |
| 0x2154 bit 7 | The party reached a spot on screen 0 | `VB02:0:66` | 5 | Script | Verified |
| 0x2159 bit 0 | An automatic scene ran on screen 0 | `VB19:0:13` | 3 | Script | Verified, helped |
| 0x2159 bit 1 | The party reached a spot on screen 1 | `VB19:1:18` and 1 more | 5 | Script | Verified |
| 0x2159 bit 2 | The party reached a spot on screen 1 | `VB19:1:18` | 2 | Script | Verified |
| 0x2176 bit 2 | An automatic scene ran on screen 2 | `VB11:2:34` | 3 | Script | Verified, helped |
| 0x2176 bit 3 | An automatic scene ran on screen 2 | `VB11:2:35` | 3 | Script | Verified, helped |
| 0x2176 bit 5 | An automatic scene ran on screen 2 | `VB11:2:34` and 1 more | 10 | Script | Verified, helped |
| 0x2177 bit 0 | Captain Gengen set out from the fortress leading the hero and Tuta | `VB02:0:14` | 2 | Text | Verified |
| 0x2179 bit 7 | Templton, a cartographer turned away from the fort, met the party while revising maps | `VB10:0:9` and 1 more | 12 | Text | Verified |
| 0x2194 bit 3 | The party talked to or examined someone or something on screen 0 | `VB11:0:40` | 1 | Script | Verified |
| 0x2194 bit 4 | The party talked to or examined someone or something on screen 1 | `VB11:1:32` | 1 | Script | Verified |
| 0x2195 bit 0 | The party talked to or examined someone or something on screen 2 | `VB11:2:77` and 3 more | 13 | Script | Verified |
| 0x2195 bit 1 | The party talked to or examined someone or something on screen 2 | `VB11:2:80` and 3 more | 13 | Script | Verified |
| 0x2195 bit 2 | The party talked to or examined someone or something on screen 1 | `VB11:1:29` and 3 more | 13 | Script | Verified |
| 0x2195 bit 3 | The party talked to or examined someone or something on screen 0 | `VB11:0:40` and 4 more | 12 | Script | Verified |
| 0x2195 bit 4 | The party talked to or examined someone or something on screen 1 | `VB11:1:32` and 3 more | 13 | Script | Verified |
| 0x2195 bit 5 | An automatic scene ran on screen 2 | `VB11:2:31` | 4 | Script | Verified, helped |
| 0x2196 bit 0 | The hero was given a prisoner's room, met Pohl and started chores | `VB11:2:13` and 3 more | 5 | Text | Verified |
| 0x2196 bit 1 | The hero was given a prisoner's room, met Pohl and started chores | `VB11:2:13` and 3 more | 8 | Text | Verified |
| 0x2196 bit 6 | Luca's cruelty at the burning fort was answered by a vow to win | `VB19:1:27` and 2 more | 3 | Text | Verified |

## Muse

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20A9 bit 2 | Someone was bewildered by the sight of a strange thing | `VC27:0:5` and 9 more | 42 | Text | Verified |
| 0x20A9 bit 4 | Jowy, now named Blight, returned and Pilika regained her voice | `VC10:0:12` and 4 more | 43 | Text | Verified |
| 0x20AE bit 5 | Jowy, now named Blight, returned and Pilika regained her voice | `VC10:0:12` | 0 | Text | Verified |
| 0x20AF bit 0 | The party was refused entry to Muse despite naming Viktor | `VC01:0:14` and 1 more | 39 | Text | Verified, helped |
| 0x20B1 bit 5 | Nanami planned to pose as Alex's family using a borrowed entry permit | `VC01:0:26` | 7 | Text | Verified |
| 0x20B1 bit 6 | The disguise failed when the real Alex and Hilda permit was recognized | `VC01:0:28` | 8 | Text | Verified, helped |
| 0x20B1 bit 7 | The party bickered about their failed acting under a full moon | `VC03:0:3` | 7 | Text | Verified |
| 0x20B2 bit 0 | Jowy shared memories and a dream of making the land safe again | `VC03:1:1` | 7 | Text | Verified |
| 0x20B2 bit 1 | Pilika was woken at night and someone invited the party to city hall | `VC03:0:7` | 20 | Text | Verified |
| 0x20B2 bit 2 | Someone glad the party was safe agreed to look after Pilika | `VC21:0:78` | 10 | Text | Verified, helped |
| 0x20B2 bit 3 | Viktor led the party to the meeting room to see a busy lady | `VC09:0:6` | 32 | Text | Verified |
| 0x20B2 bit 4 | Anabelle chose Fitcher as a messenger and the party went exploring | `VC09:0:14` | 35 | Text | Verified, helped |
| 0x20B2 bit 5 | Someone asked the hero and Jowy a favor involving Youth Brigade uniforms | `VC09:0:35` | 11 | Text | Verified, helped |
| 0x20B2 bit 6 | The dangerous uniform mission was accepted and directions to the border given | `VC09:0:44` and 1 more | 20 | Text | Verified, helped |
| 0x20B2 bit 7 | Someone advised the hero to take friends along while Viktor was away | `VC21:0:83` | 26 | Text | Verified, helped |
| 0x20B3 bit 0 | The hero and a companion left Pilika in someone's care for a while | `VC21:0:88` and 2 more | 5 | Text | Verified |
| 0x20B3 bit 6 | Someone noted Jowy had not caught up and suggested seeing Jess | `VC01:0:33` | 29 | Text | Verified |
| 0x20B3 bit 7 | Someone turned the party away because of an important meeting | `VC09:0:50` | 3 | Text | Verified, helped |
| 0x20B4 bit 0 | Someone fretted that neither Jess nor Anabelle could be seen | `VC09:0:51` | 1 | Text | Verified |
| 0x20B4 bit 1 | The hero told worried friends that Jowy had not come back with them | `VC21:0:93` | 25 | Text | Verified |
| 0x20B4 bit 2 | The party got past an official, argued with Jess and withdrew | `VC09:0:52` | 17 | Text | Verified, helped |
| 0x20B4 bit 3 | Worry about the missing Jowy led someone to wait out by the gate | `VC21:0:104` | 13 | Text | Verified |
| 0x20B4 bit 5 | The hero kept waiting until a friend returned as promised | `VC02:2:8` | 5 | Text | Verified |
| 0x20B5 bit 0 | Nanami roused the sleepers to see the gathering at Jowston Hill | `VC21:0:111` | 13 | Text | Verified |
| 0x20B5 bit 1 | Viktor brought the party into the Hilltop Conference on Jowston Hill | `VC11:0:12` | 15 | Text | Verified |
| 0x20B5 bit 2 | A meeting with Lady Anabelle ended with an order to gather armies | `VC10:0:5` | 17 | Text | Verified |
| 0x20B5 bit 3 | The party discussed the dull conference and headed to Leona's place | `VC11:0:15` | 10 | Text | Verified |
| 0x20B5 bit 4 | Viktor was asked to delay the Highland Army while State forces gathered | `VC21:0:115` | 10 | Text | Verified |
| 0x20B5 bit 5 | Nanami woke the hero and Jowy for a meeting outside | `VC21:0:117` | 6 | Text | Verified |
| 0x20B5 bit 6 | Troops were told to stall the Highland advance forces to protect Muse | `VC21:0:120` | 14 | Text | Verified |
| 0x20B6 bit 0 | The fighters were praised and told to get some rest | `VC21:0:127` | 13 | Text | Verified |
| 0x20B6 bit 1 | Someone had a hesitant goodnight talk with the hero about the battle | `VC21:0:131` | 10 | Text | Verified |
| 0x20B6 bit 2 | The hero and Jowy were warned to stay inside before visiting Anabelle | `VC21:0:135` | 11 | Text | Verified |
| 0x20B6 bit 3 | Someone wondered what Lady Anabelle knew about Grandpa Genkaku | `VC09:0:63` | 7 | Text | Verified |
| 0x20B6 bit 4 | City leaders argued over committing troops while Anabelle vowed to protect Muse | `VC09:0:64` | 20 | Text | Verified, helped |
| 0x20B6 bit 5 | The party reported that busy Anabelle had asked them to return at night | `VC21:0:141` | 15 | Text | Verified |
| 0x20B6 bit 6 | The hero was told there was time to rest before evening | `VC21:0:144` and 2 more | 20 | Text | Verified |
| 0x20B6 bit 7 | Someone asked the hero to care for Pilika if they were killed | `VC01:1:57` and 1 more | 8 | Text | Verified |
| 0x20B7 bit 0 | Anabelle was visited late at night for a friendly drink | `VC28:0:3` | 27 | Text | Verified |
| 0x20B7 bit 1 | Someone welcomed the hero back to see Anabelle while Pilika asked about Jowy | `VC02:2:9` and 1 more | 24 | Text | Verified |
| 0x20B7 bit 2 | The party was directed to Anabelle's room, where a friend had already gone | `VC28:0:18` | 26 | Text | Verified, helped |
| 0x20B7 bit 3 | Anabelle was found struck down and urged the hero and Nanami to flee | `VC28:0:30` | 15 | Text | Verified |
| 0x20B7 bit 4 | Someone shouted at the hero to run and save Pilika | `VC02:1:6` | 11 | Text | Verified |
| 0x20B7 bit 5 | Someone reported Viktor and Flik gathering forces to rendezvous in South Window | `VC02:2:17` | 13 | Text | Verified |
| 0x20B7 bit 6 | The party fled with crying Pilika, leaving Jowy behind | `VC02:0:2` | 10 | Text | Verified |
| 0x20BA bit 5 | Someone gloating over sacrificed souls probed another's darkness and illegitimate birth | `VC11:0:18` | 7 | Text | Verified |
| 0x20BA bit 6 | Someone was startled by something in Muse | `VC15:0:2` | 9 | Text | Verified |
| 0x20BA bit 7 | Someone remarked that a long-visited place showed no signs of life | `VC01:1:58` and 1 more | 6 | Text | Verified |
| 0x20BB bit 0 | A frightened plea for help was met with a scornful reply | `VC16:1:5` | 7 | Text | Verified |
| 0x20BB bit 1 | A dying victim told of a silver monster devouring a family | `VC16:2:3` | 10 | Text | Verified |
| 0x20BF bit 0 | Klaus and others doubted an easy retreat before entering Muse | `VC25:0:1` | 16 | Text | Verified |
| 0x20BF bit 1 | Someone cried out in alarm at something | `VC27:0:2` | 50 | Text | Verified |
| 0x20BF bit 2 | Someone explained the Beast Rune of the Blight Clan and urged the hero away | `VC25:0:4` | 25 | Text | Verified |
| 0x20BF bit 7 | Someone explained the Beast Rune of the Blight Clan and urged the hero away | `VC25:0:4` | 3 | Text | Verified |
| 0x20C0 bit 1 | Someone opened a gate so the hero could escape pursuit | `VC24:2:14` | 16 | Text | Verified |
| 0x20C0 bit 7 | Viktor brought Pilika so the party could get away, on Shu's advice | `VC24:0:12` | 44 | Text | Verified |
| 0x20C1 bit 5 | Someone told how King Agares proposed a champions' duel over Kyaro | `VC10:0:17` | 11 | Text | Verified |
| 0x20C1 bit 6 | Someone told how Genkaku refused to raise his sword and Han won | `VC11:0:30` | 11 | Text | Verified |
| 0x20C1 bit 7 | The story of Genkaku's exile as a traitor by Lord Darell was told | `VC16:0:10` | 7 | Text | Verified |
| 0x20C4 bit 0 | Someone revealed Darell had secretly poisoned the sword given to Genkaku | `VC11:0:37` | 14 | Text | Verified |
| 0x20C5 bit 4 | Someone greeted the hero after the fort burned and offered Dr. Huan's care | `VC01:1:59` | 4 | Text | Verified, helped |
| 0x20C5 bit 5 | Doctor Huan sent Tuta to help out as a doctor for the war | `VC21:0:150` and 1 more | 3 | Text | Verified |
| 0x20C6 bit 1 | Someone in a tavern agreed to join or flirted about a date | `VC21:0:158` | 2 | Text | Verified, helped |
| 0x20CC bit 5 | The party talked to or examined someone or something on screen 0 | `VC09:0:102` and 2 more | 6 | Script | Verified |
| 0x20CD bit 6 | The party found: Flowing | `VC21:0:231` and 1 more | 4 | Object | Verified |
| 0x20CD bit 7 | Someone handed the hero silver armor that had been held for this day | `VC21:0:65` and 2 more | 6 | Text | Verified |
| 0x20CE bit 0 | The party found: Old Book Vol.12 | `VC21:0:221` and 1 more | 4 | Object | Verified |
| 0x20CE bit 4 | Someone asked for Tuta to be cared for and a recipe was given | `VC21:0:151` | 2 | Text | Verified, helped |
| 0x20D0 bit 0 | An automatic scene ran on screen 0 | `VC10:0:21` | 11 | Script | Verified |
| 0x20D0 bit 1 | The party reached a spot on screen 0 | `VC09:0:73` | 16 | Script | Verified |
| 0x20E4 bit 1 | Someone chased by a bad man asked the party to hold some things | `VC01:1:60` | 1 | Text | Verified |
| 0x20E4 bit 2 | Someone chased by a bad man asked the party to hold some things | `VC01:1:60` | 6 | Text | Verified |
| 0x20E4 bit 3 | A man searching for a tall blonde woman asked about Moon and Star | `VC01:1:62` and 1 more | 8 | Text | Verified |
| 0x2107 bit 0 | Clive confronted Elza for the Howling Voice Guild; the party got Sound Set ~1 | `VC01:1:66` | 14 | Text | Verified, helped |
| 0x2139 bit 5 | Viktor brought Pilika so the party could get away, on Shu's advice | `VC24:0:12` and 8 more | 42 | Text | Verified |
| 0x2148 bit 1 | Someone left out of Story Mode introduced a mountain road mode with magic | `VB21:0:1` | 4 | Text | Verified |
| 0x214F bit 4 | A wooden amulet left for an unpaid bill was bargained for | `VC21:0:75` and 3 more | 28 | Text | Verified |
| 0x2168 bit 6 | A soldier reporting a night attack found Lady Anabelle harmed | `VC28:0:39` | 8 | Text | Verified |

## Muse-Greenhill Checkpoint

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x2166 bit 2 | Shu's reinforcements, including Barbara, drove off an army and were sent home | `VE09:0:3` | 10 | Text | Verified |
| 0x2166 bit 3 | Someone admitted the outing had been a bit scary but fun | `VE09:0:7` and 2 more | 19 | Text | Verified |
| 0x2181 bit 6 | An adventurer insisted on passing the checkpoint and met the hero with Gadget | `VE05:0:14` and 1 more | 3 | Text | Verified |

## Muse-Highland Checkpoint

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20B3 bit 1 | A checkpoint guard cleared the party sent by Jess toward the Highland camp | `VC07:0:19` and 2 more | 13 | Text | Verified |
| 0x20B3 bit 2 | The border guard admitted Chamberlain Jess's envoys and offered to lead them | `VC07:0:21` and 2 more | 10 | Text | Verified |
| 0x20B3 bit 3 | Someone decided to accompany the party through the woods to the enemy camp | `VC07:0:27` and 2 more | 16 | Text | Verified |
| 0x20B3 bit 5 | Someone worried about Jowy and said they would wait for him in Muse | `VC07:0:33` | 59 | Text | Verified |
| 0x20C1 bit 0 | The party rested at the checkpoint before riding on to L'Renouille | `VC22:0:4` and 1 more | 14 | Text | Verified |
| 0x20C1 bit 1 | The party was asked whether to leave for L'Renouille | `VC22:0:6` | 4 | Text | Verified, helped |
| 0x20C1 bit 2 | The party was asked whether to leave for L'Renouille | `VC22:0:6` | 3 | Text | Verified, helped |
| 0x20DC bit 2 | The party was asked whether to leave for L'Renouille | `VC22:0:6` and 1 more | 0 | Text | Verified, helped |
| 0x210B bit 7 | The party was asked whether to leave for L'Renouille | `VC22:0:6` | 39 | Text | Verified, helped |
| 0x21B2 bit 6 | The party found: Belt of Strength | `VC07:2:4` | 2 | Object | Verified |
| 0x21B2 bit 7 | The party found: Circuret | `VC07:5:2` | 2 | Object | Verified |

## Muse-Matilda Checkpoint

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20BA bit 2 | Someone asked to accompany the hero across the border to Muse | `VI11:0:16` | 10 | Text | Verified |
| 0x20BA bit 3 | Border guards recognized Miklotov and let his secret mission pass | `VI11:0:18` | 2 | Text | Verified |
| 0x20BA bit 4 | Someone thought of Camus and urged the hero onward | `VI11:0:19` | 95 | Text | Verified |
| 0x20BB bit 2 | Miklotov was welcomed back and told that Gorudo had closed the border | `VI11:0:20` | 11 | Text | Verified |

## North Sparrow Pass

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20F8 bit 6 | Viktor arrived and smoothed things over with the checkpoint captain | `VB17:0:17` | 1 | Text | Verified, helped |
| 0x214D bit 3 | Rina persuaded the border guard to let the party toward Highland | `VB08:0:14` | 12 | Text | Verified, helped |
| 0x214D bit 5 | Someone thanked Rina's group mates for help after a scary moment | `VB17:4:8` and 2 more | 64 | Text | Verified |
| 0x214D bit 6 | Someone noted Kyaro lay just north, where the group would part | `VB17:7:6` and 1 more | 2 | Text | Verified |
| 0x214E bit 0 | Someone lured the guard captain aside to get past, and an attack followed | `VB17:0:11` and 1 more | 9 | Text | Verified, helped |
| 0x2150 bit 6 | The party met Tsai, who denied any grand title and refused visitors | `VB09:1:2` | 8 | Text | Verified |
| 0x2150 bit 7 | The party answered a hired fighter about payment for his help in the war | `VB09:1:4` and 1 more | 22 | Text | Verified |
| 0x2179 bit 5 | Someone returned home after a long absence and looked for some tools | `VB09:0:4` | 7 | Text | Verified |
| 0x2179 bit 6 | Tomo visited her father Tsai, who apologized for losing face before Lord hero | `VB09:1:8` | 7 | Text | Verified, helped |
| 0x21C2 bit 0 | The party found: Escape Talisman | `VB08:2:3` and 1 more | 6 | Object | Verified |
| 0x21C2 bit 1 | The party found: Brass Armor | `VB08:3:3` and 2 more | 9 | Object | Verified |
| 0x21C2 bit 2 | The party found: Feathered Hat | `VB08:6:3` and 2 more | 9 | Object | Verified |
| 0x21C2 bit 3 | The party found: Fire Wall | `VB08:1:4` and 2 more | 9 | Object | Verified |

## North Window

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20FF bit 0 | Neclord appeared at ghostly North Window and claimed two girls as brides | `VD04:0:0` and 1 more | 7 | Text | Verified |
| 0x20FF bit 1 | Neclord dared the party to fetch the Star Dragon Sword | `VD04:0:4` | 5 | Text | Verified |
| 0x20FF bit 2 | Neclord dared the party to fetch the Star Dragon Sword | `VD04:0:4` and 1 more | 2 | Text | Verified |
| 0x20FF bit 3 | The party set out for the Cave of the Wind to counter Neclord | `VD04:0:5` | 2 | Text | Verified |
| 0x20FF bit 4 | Someone set out with the Star Dragon Sword to kill a vampire | `VD04:0:6` | 6 | Text | Verified |
| 0x20FF bit 5 | Neclord met Viktor and the Marley boy, and used Daisy as a hostage | `VD14:0:3` | 5 | Text | Verified |
| 0x20FF bit 7 | Someone cursed over a target that got away | `VD14:0:6` | 8 | Text | Verified |
| 0x2100 bit 0 | With Neclord having fled, the party turned back to report at South Window | `VD10:0:3` | 5 | Text | Verified, helped |
| 0x2100 bit 1 | Someone said farewell to go off tracking Neclord | `VD04:0:7` | 2 | Text | Verified |
| 0x2100 bit 2 | News arrived that South Window had fallen and Lord Granmeyer was killed | `VD04:0:8` | 5 | Text | Verified |
| 0x21BB bit 0 | The party found: Darkness | `VD13:0:2` | 3 | Object | Verified |
| 0x21BB bit 1 | The party found: Blue Ribbon | `VD13:1:2` | 3 | Object | Verified |
| 0x21BB bit 2 | The party found: Chain Mail | `VD13:4:2` | 3 | Object | Verified |
| 0x21BB bit 3 | The party found: Necklace | `VD13:4:5` | 3 | Object | Verified |
| 0x21BB bit 4 | The party found: Fire | `VD10:1:2` | 3 | Object | Verified |
| 0x21BB bit 5 | The party found: Stone of Mag-Def | `VD11:0:2` | 3 | Object | Verified |

## Path to Matilda

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20B9 bit 0 | Miklotov, Captain of the Blue Knights, came to greet the hero | `VE04:4:20` | 97 | Text | Verified |
| 0x20DC bit 3 | Miklotov, Captain of the Blue Knights, came to greet the hero | `VE04:4:20` and 1 more | 0 | Text | Verified |
| 0x2165 bit 6 | Someone accepted an explanation and let the hero's group pass | `VE04:0:8` | 6 | Text | Verified, helped |
| 0x2165 bit 7 | The party entered the forest bordering the Matilda Knightdom | `VE04:0:5` | 6 | Text | Verified |
| 0x2175 bit 0 | Miklotov and Camus, former Knight captains, joined the army after a battle | `VE04:4:22` | 11 | Text | Verified |
| 0x217B bit 6 | A bewildered stranger lost in the City-State asked the way and tried again | `VE04:3:8` and 1 more | 2 | Text | Verified |
| 0x217B bit 7 | A bewildered stranger lost in the City-State asked the way and tried again | `VE04:3:8` and 1 more | 6 | Text | Verified |
| 0x217C bit 0 | A bewildered stranger lost in the City-State asked the way and tried again | `VE04:3:8` and 1 more | 2 | Text | Verified |
| 0x217C bit 1 | A listener to the forest's voices was asked to join, and wanted crystals | `VE04:1:8` and 1 more | 2 | Text | Verified, helped |
| 0x217C bit 2 | A listener to the forest's voices was asked to join, and wanted crystals | `VE04:1:8` and 1 more | 5 | Text | Verified, helped |
| 0x218F bit 0 | An automatic scene ran on screen 1 | `VE04:1:10` | 30 | Script | Verified |
| 0x218F bit 1 | An automatic scene ran on screen 1 | `VE04:1:10` | 6 | Script | Verified |
| 0x21C5 bit 3 | The party found: Guard Ring | `VE04:1:2` | 3 | Object | Verified |
| 0x21C5 bit 4 | The party found: Mega Medicine | `VE04:3:4` | 3 | Object | Verified |
| 0x21C5 bit 5 | The party found: Dragon Armor | `VE04:3:5` | 3 | Object | Verified |

## Radat

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20C6 bit 2 | Someone lamented bad luck and wished for a Rose Broach | `VD02:0:59` and 1 more | 0 | Text | Verified, helped |
| 0x20C6 bit 3 | Someone lamented bad luck and wished for a Rose Broach | `VD02:0:59` | 4 | Text | Verified, helped |
| 0x20C6 bit 5 | Someone who recognized Lord hero offered to help the cause | `VD02:0:61` and 1 more | 2 | Text | Verified, helped |
| 0x20C6 bit 6 | Vincent was reunited with Simone and offered a tour of the castle | `VD02:0:66` | 3 | Text | Verified, helped |
| 0x20C6 bit 7 | Vincent was reunited with Simone and offered a tour of the castle | `VD02:0:66` | 2 | Text | Verified, helped |
| 0x20FB bit 0 | The party arrived where Shu was and went inside | `VD05:0:9` | 3 | Text | Verified |
| 0x20FB bit 1 | Shu refused Apple's request and had the visitors shown out | `VD19:0:84` | 5 | Text | Verified |
| 0x20FB bit 2 | Apple and the others talked over whether they could do without Shu | `VD05:0:10` | 2 | Text | Verified |
| 0x20FB bit 3 | Apple and the others talked over whether they could do without Shu | `VD05:0:10` | 1 | Text | Verified |
| 0x20FB bit 4 | Apple insisted on staying until Shu agreed to help | `VD19:0:96` | 6 | Text | Verified |
| 0x20FB bit 5 | A private eye offered his help with recruiting Shu | `VD05:0:14` | 5 | Text | Verified, helped |
| 0x20FB bit 6 | Someone who knew about the tavern scene offered to help recruit Shu | `VD05:0:17` and 1 more | 3 | Text | Verified, helped |
| 0x20FB bit 7 | Richmond agreed to investigate and told the client to wait at the inn | `VD05:0:15` | 4 | Text | Verified |
| 0x20FC bit 0 | Someone who had heard from Richmond sent the party up to the second floor | `VD19:0:77` and 1 more | 5 | Text | Verified |
| 0x20FC bit 1 | The investigator reported that Shu had an important trade the next night | `VD19:0:89` | 8 | Text | Verified |
| 0x20FC bit 2 | The investigator reported that Shu had an important trade the next night | `VD19:0:89` | 0 | Text | Verified |
| 0x20FC bit 3 | After a night's sleep, the party headed for the eastern bridge to wait | `VD05:0:20` | 4 | Text | Verified |
| 0x20FC bit 4 | The party settled in to wait for Shu on a private eye's tip | `VD02:0:28` | 5 | Text | Verified |
| 0x20FC bit 5 | The party decided to stop the water at the sluice gate to find a coin | `VD02:0:29` | 4 | Text | Verified |
| 0x20FC bit 6 | The sluice keeper offered a game with the closing of the gate as the prize | `VD02:0:31` | 4 | Text | Verified, helped |
| 0x20FC bit 7 | The sluice keeper offered the game again after a refusal | `VD02:0:37` and 1 more | 2 | Text | Verified, helped |
| 0x20FD bit 2 | Amada agreed to a one-night favor and led the way below the bridge | `VD02:0:33` | 7 | Text | Verified |
| 0x20FD bit 3 | The sluice keeper offered a game with the closing of the gate as the prize | `VD02:0:31` and 2 more | 3 | Text | Verified, helped |
| 0x20FD bit 4 | A coin search ended in a finished job, yielding helmets and other items | `VD08:0:9` | 11 | Text | Verified |
| 0x20FD bit 5 | The party was asked to go ahead while Shu finished his affairs | `VD05:0:21` | 29 | Text | Verified |
| 0x2107 bit 5 | Someone learned from a master that Elza had already left | `VD19:0:58` | 14 | Text | Verified, helped |
| 0x211C bit 5 | The party found the town full of Highland soldiers | `VD05:1:5` and 1 more | 10 | Text | Verified |
| 0x211C bit 6 | Someone eager to see the enemy pressed the party onward | `VD05:1:12` and 1 more | 4 | Text | Verified |
| 0x211C bit 7 | Someone eager to see the enemy pressed the party onward | `VD05:1:12` and 2 more | 29 | Text | Verified |
| 0x211D bit 0 | Kiba proclaimed Highland rule over the town and denied the Muse rumors | `VD05:1:15` | 19 | Text | Verified, helped |
| 0x211D bit 1 | Kiba proclaimed Highland rule over the town and denied the Muse rumors | `VD05:1:15` | 19 | Text | Verified, helped |
| 0x211F bit 1 | Master Freed was promised a boat ride to a town downriver | `VD02:0:47` | 4 | Text | Verified |
| 0x2146 bit 0 | Someone in Radat was asked about their health and answered cheerfully | `VD02:0:52` | 0 | Text | Verified, helped |
| 0x2146 bit 1 | Someone in Radat was asked about their health and answered cheerfully | `VD02:0:52` | 0 | Text | Verified, helped |
| 0x2146 bit 3 | A man who greets the leader said on what terms he would join | `VD05:0:48` | 0 | Text | Verified, helped |
| 0x2146 bit 4 | A man who greets the leader said on what terms he would join | `VD05:0:48` | 3 | Text | Verified, helped |
| 0x2146 bit 5 | Someone revealed that Richmond cheats with a trick coin | `VD19:0:64` | 4 | Text | Verified |
| 0x2146 bit 6 | A coin toss game was played | `VD05:0:52` | 3 | Text | Verified |
| 0x2146 bit 7 | An appraiser of antiques answered the hero's request to join | `VD19:0:69` and 1 more | 6 | Text | Verified |
| 0x2147 bit 0 | Stallion, an elf, introduced himself as a very fast runner | `VD05:0:33` | 0 | Text | Verified, helped |
| 0x2147 bit 1 | Yoshino, carrying a naginata, asked to join and fight for her lord | `VD05:0:43` | 3 | Text | Verified |
| 0x2147 bit 2 | Someone learned from a master that Elza had already left | `VD19:0:58` | 2 | Text | Verified, helped |
| 0x2147 bit 3 | Amada agreed to a one-night favor and led the way below the bridge | `VD02:0:33` | 3 | Text | Verified, helped |
| 0x2147 bit 5 | Someone was ordered out after coming through a forbidden door | `VD19:0:102` and 2 more | 2 | Text | Verified |
| 0x2147 bit 6 | A coin search ended in a finished job, yielding helmets and other items | `VD08:0:9` | 0 | Text | Verified |
| 0x2147 bit 7 | Someone offered to sell a piglet for 5,000 potch | `VD05:0:2` | 4 | Text | Verified, helped |
| 0x21BB bit 7 | Someone proud of their food handed over a secret recipe | `VD19:0:42` | 2 | Text | Verified |
| 0x21CB bit 0 | The party found: Mega Medicine | `VD19:0:10` | 3 | Object | Verified |
| 0x21CB bit 1 | The party found: Dragon Armor | `VD19:0:11` | 3 | Object | Verified |
| 0x21CB bit 2 | The party found: Mole Suit | `VD19:0:12` | 3 | Object | Verified |
| 0x21CB bit 3 | The party found: Gold Emblem | `VD19:0:13` | 3 | Object | Verified |
| 0x21CB bit 4 | The party found: Blue Gate | `VD19:0:14` | 3 | Object | Verified |

## Rakutei Mountain

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20CA bit 1 | Monster tracks raised fears that Kent was in danger | `VI13:0:14` and 1 more | 15 | Text | Verified |
| 0x20CA bit 2 | A magic mist barrier blocked the way to Kent | `VI13:0:25` | 7 | Text | Verified |
| 0x20CA bit 3 | A rune's power dispelled the mist on the mountain | `VI13:0:28` | 7 | Text | Verified |
| 0x20CA bit 4 | Kent was spotted on the mountain | `VI15:0:4` | 10 | Text | Verified |
| 0x20CA bit 5 | The injured Kent explained that he had heard a dragon cry above | `VI15:0:9` | 11 | Text | Verified, helped |
| 0x20CA bit 6 | A dragon egg was found that could restore Futch's knighthood | `VI15:1:3` | 9 | Text | Verified |
| 0x20CA bit 7 | Futch protested that he did not need another dragon | `VI15:1:8` and 1 more | 13 | Text | Verified |
| 0x20CB bit 0 | Futch protected a dragon pup from destruction and named it Bright | `VI15:1:10` | 3 | Text | Verified, helped |
| 0x20CB bit 1 | Futch and a companion offered to repay the hero by fighting for him | `VI13:0:29` | 12 | Text | Verified |
| 0x21B3 bit 0 | The party found: Fur Cape | `VI13:2:5` | 2 | Object | Verified |
| 0x21B3 bit 1 | The party found: Thunder Runner | `VI13:2:6` | 2 | Object | Verified |
| 0x21B3 bit 2 | The party found: Thunder Amulet | `VI13:4:3` | 2 | Object | Verified |
| 0x21B3 bit 3 | The party found: Stone of Power | `VI13:5:4` | 2 | Object | Verified |
| 0x21B3 bit 4 | The party found: Unicorn Plans #2 | `VI13:6:8` | 2 | Object | Verified |
| 0x21B3 bit 5 | The party talked to or examined someone or something on screen 6 | `VI13:6:9` | 2 | Script | Verified |
| 0x21B3 bit 6 | The party found: Dragon Plans #2 | `VI13:6:10` | 2 | Object | Verified |
| 0x21B3 bit 7 | The party found: Medicine | `VI13:6:11` | 2 | Object | Verified |
| 0x21B4 bit 0 | The party found: Skill Ring | `VI13:7:5` | 2 | Object | Verified |

## Rockaxe

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20AE bit 4 | News came that Highland was chasing Muse refugees at the Matilda border | `VI05:0:21` and 1 more | 0 | Text | Verified |
| 0x20B9 bit 1 | The visitors were told that Lord Gorudo was waiting in reception | `VI04:0:8` | 10 | Text | Verified |
| 0x20B9 bit 2 | Gorudo belittled the hero and the fallen Muse Army | `VI05:0:9` | 13 | Text | Verified |
| 0x20B9 bit 3 | The hero was awakened after talk of strength and ongoing war | `VI05:0:14` | 9 | Text | Verified |
| 0x20B9 bit 4 | Someone hurried past amid a commotion that the party decided to check | `VI05:0:18` and 1 more | 4 | Text | Verified |
| 0x20B9 bit 5 | News came that Highland was chasing Muse refugees at the Matilda border | `VI05:0:21` | 6 | Text | Verified |
| 0x20B9 bit 6 | The party said it was ready to go on | `VI05:0:22` and 2 more | 4 | Text | Verified |
| 0x20BA bit 0 | Gorudo declared the Highland threat over and ordered Miklotov to stand down | `VI05:0:25` | 3 | Text | Verified, helped |
| 0x20BA bit 1 | Miklotov resolved to enter Muse alone despite Camus's caution | `VI05:0:26` | 15 | Text | Verified, helped |
| 0x20BB bit 3 | Miklotov returned in a rage and pushed past Camus to find Gorudo | `VI05:0:27` | 25 | Text | Verified |
| 0x20BB bit 4 | Miklotov broke with Gorudo over a massacre, and some knights followed him | `VI05:0:29` | 27 | Text | Verified, helped |
| 0x20BB bit 7 | Miklotov was sent with the hero to escape Gorudo's castle through Greenhill | `VI01:0:22` | 120 | Text | Verified |
| 0x20BC bit 0 | Sir Miklotov insisted on going to Muse alone to investigate | `VI01:0:19` | 2 | Text | Verified |
| 0x20BC bit 1 | The party escaped from Muse and expected Matilda to become allies | `VI01:0:21` | 1 | Text | Verified |
| 0x20BC bit 6 | The party hurried onward through suspicious quiet during an escape | `VI08:1:29` | 2 | Text | Verified, helped |
| 0x20BC bit 7 | News came that General Kiba and Silverburg were mortally wounded | `VI14:0:9` | 50 | Text | Verified |
| 0x20BD bit 0 | A night operation was launched, and a message about General Kiba arrived | `VI14:0:1` | 56 | Text | Verified |
| 0x20BD bit 1 | Jowy barred the way to the hero and Nanami, and an attack followed | `VI10:0:1` | 35 | Text | Verified |
| 0x20BD bit 2 | A wounded Nanami pleaded with Jowy and the hero to stop fighting | `VI10:0:17` | 2 | Text | Verified |
| 0x20BD bit 3 | A wounded Nanami pleaded with Jowy and the hero to stop fighting | `VI10:0:17` | 2 | Text | Verified |
| 0x20BD bit 4 | Nanami was rushed to the castle after the Highland Army retreated | `VI10:0:19` | 2 | Text | Verified |
| 0x20BD bit 5 | Someone offered to lure away the enemy front line | `VI01:0:25` | 2 | Text | Verified |
| 0x20BD bit 6 | Jowy barred the way to the hero and Nanami, and an attack followed | `VI10:0:1` | 7 | Text | Verified |
| 0x20BD bit 7 | Nanami was rushed to the castle after the Highland Army retreated | `VI10:0:19` | 614 | Text | Verified |
| 0x20CC bit 7 | The party found: Violence | `VI02:1:57` | 2 | Object | Verified |
| 0x20CD bit 2 | The party found: Thunder | `VI08:1:27` | 2 | Object | Verified |
| 0x20CD bit 3 | The party found: Recipe #37 | `VI08:1:26` | 1 | Object | Verified |
| 0x20CD bit 4 | The party found: Old Book Vol.11 | `VI01:1:131` | 1 | Object | Verified |
| 0x20CF bit 0 | The party reached a spot on screen 0 | `VI03:0:8` | 3 | Script | Verified |
| 0x20CF bit 1 | The party reached a spot on screen 0 | `VI08:0:19` | 2 | Script | Verified |
| 0x20CF bit 2 | The party reached a spot on screen 0 | `VI08:0:21` | 2 | Script | Verified |
| 0x20CF bit 3 | The party reached a spot on screen 1 | `VI08:1:22` | 2 | Script | Verified, helped |
| 0x20E4 bit 0 | A search for a tall blonde woman came up empty | `VI01:1:35` | 5 | Text | Verified |
| 0x20E4 bit 6 | An automatic scene ran on screen 0 | `VI04:0:7` | 1 | Script | Verified |
| 0x2107 bit 4 | A search for a tall blonde woman came up empty | `VI01:1:35` | 1 | Text | Verified |
| 0x2189 bit 0 | Unreadable lines were spoken in Rockaxe | `VH16:0:14` and 1 more | 45 | Text | Verified |
| 0x2189 bit 1 | A long unreadable exchange mentioned the hero | `VH16:0:16` and 1 more | 48 | Text | Verified |
| 0x2189 bit 2 | An automatic scene ran on screen 8 | `VH15:8:7` and 2 more | 36 | Script | Verified |
| 0x2189 bit 3 | Someone spoke an unreadable line of text | `VH13:0:1` and 1 more | 6 | Text | Verified |
| 0x2189 bit 4 | An automatic scene ran on screen 0 | `VH13:0:10` and 1 more | 14 | Script | Verified |
| 0x21B5 bit 0 | The party found: Stone of Speed | `VI06:0:19` | 3 | Object | Verified |
| 0x21B5 bit 1 | The party found: Escape Talisman | `VI06:0:20` | 3 | Object | Verified |
| 0x21B5 bit 2 | The party found: Crimson Cape | `VI06:1:21` | 3 | Object | Verified |
| 0x21B5 bit 3 | The party found: Stone of Defense | `VI06:1:22` | 3 | Object | Verified |
| 0x21B5 bit 4 | The party found: Earth Shield | `VI06:2:23` | 3 | Object | Verified |
| 0x21B5 bit 5 | The party found: Power Gloves | `VI06:2:24` | 3 | Object | Verified |
| 0x21B5 bit 6 | The party found: Mega Medicine | `VI08:0:16` | 3 | Object | Verified |
| 0x21B5 bit 7 | The party found: Gold Necklace | `VI08:0:17` | 3 | Object | Verified |
| 0x21B6 bit 0 | The party found: Dragon Plans #4 | `VI08:1:19` | 3 | Object | Verified |
| 0x21B6 bit 1 | The party found: Unicorn Plans #4 | `VI08:1:20` | 3 | Object | Verified |
| 0x21B6 bit 2 | The party found: Earth Armor | `VI08:1:21` | 3 | Object | Verified |
| 0x21B6 bit 3 | The party found: Flame Helmet | `VI08:0:18` | 3 | Object | Verified |

## Rokkaku Hamlet

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20DA bit 2 | The party found: Blinking | `VF01:0:1` | 2 | Object | Verified |
| 0x20DA bit 3 | The party found: Sound Set #6 | `VF01:4:1` | 2 | Object | Verified |
| 0x20DA bit 4 | Someone gave a Piglet and thanked the hero warmly | `VF01:4:3` | 3 | Text | Verified, helped |
| 0x20ED bit 2 | The party was judged harmless and escorted out of hidden Rokkaku by Sasuke | `VF01:5:3` | 7 | Text | Verified, helped |
| 0x20EF bit 1 | The party was judged harmless and escorted out of hidden Rokkaku by Sasuke | `VF01:5:3` and 1 more | 1 | Text | Verified |
| 0x2161 bit 0 | A long unreadable exchange naming the hero took place | `VE17:1:59` and 1 more | 9 | Text | Verified, helped |
| 0x2197 bit 6 | Someone in the hamlet spoke words that are unreadable signs | `VE17:0:46` and 27 more | 144 | Text | Verified |
| 0x2197 bit 7 | An unreadable message was delivered at a spot in the hamlet | `VE17:0:53` and 5 more | 144 | Text | Verified |

## Ryube

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x214D bit 1 | Rina, Eilie and Bolgan, travelling performers, asked the hero and Jowy to travel along | `VB05:0:19` | 166 | Text | Verified |
| 0x214D bit 2 | Rina, Eilie and Bolgan, travelling performers, asked the hero and Jowy to travel along | `VB05:0:19` and 6 more | 34 | Text | Verified, helped |
| 0x214E bit 1 | A starving man begged for food and thanked the giver | `VB05:0:89` | 4 | Text | Verified |
| 0x214E bit 2 | Rikimaru ate a meal he could not pay and was made to work | `VB05:1:77` | 10 | Text | Verified, helped |
| 0x214E bit 3 | The party paid off the debt of a man who was held for 3,000 potch | `VB05:1:4` and 2 more | 8 | Text | Verified, helped |
| 0x214E bit 4 | Rikimaru offered to help after learning the hero stayed at the mercenary fort | `VB05:0:91` | 4 | Text | Verified |
| 0x214E bit 5 | The party answered whether it would help someone find a lost pet in the woods | `VB06:0:16` and 1 more | 4 | Text | Verified |
| 0x214E bit 6 | The party answered whether it would help someone find a lost pet in the woods | `VB06:0:16` and 3 more | 16 | Text | Verified |
| 0x2151 bit 1 | Someone urged hurrying to fight before Viktor's fort fell | `VB06:0:13` | 20 | Text | Verified, helped |
| 0x2177 bit 2 | The hero and Tuta arrived to buy flour at the item store | `VB05:0:15` | 2 | Text | Verified |
| 0x2177 bit 3 | Captain Gengen prepared to head back with the hero and Tuta | `VB05:1:14` | 9 | Text | Verified |
| 0x2193 bit 0 | An automatic scene ran on screen 0 | `VB18:0:55` and 5 more | 22 | Script | Verified |
| 0x2193 bit 1 | An automatic scene ran on screen 0 | `VB18:0:45` and 3 more | 22 | Script | Verified |
| 0x2193 bit 2 | An automatic scene ran on screen 0 | `VB18:0:49` and 2 more | 24 | Script | Verified |
| 0x2193 bit 3 | An automatic scene ran on screen 0 | `VB18:0:57` and 3 more | 20 | Script | Verified |
| 0x2193 bit 4 | The hero was made to assist Eilie's knife-throwing performance | `VB18:0:63` and 3 more | 2 | Text | Verified |
| 0x2193 bit 5 | The hero was made to assist Eilie's knife-throwing performance | `VB18:0:63` and 3 more | 11 | Text | Verified |
| 0x2198 bit 7 | Luca's slaughter in Ryube was witnessed, and someone held the boys back | `VB16:0:8` | 1 | Text | Verified |

## Sajah

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x2102 bit 7 | Clive settled a gunners' duel with Elza, who fell | `VJ17:0:39` and 6 more | 59 | Text | Verified |
| 0x2107 bit 7 | Clive settled a gunners' duel with Elza, who fell | `VJ17:0:39` | 12 | Text | Verified |

## Sindar Ruins

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20AF bit 5 | Someone wondered which one to choose | `VC12:0:4` | 1 | Text | Verified |
| 0x20AF bit 6 | Someone noticed a hollow where something seemed meant to be fitted | `VC12:3:8` and 1 more | 4 | Text | Verified |
| 0x20AF bit 7 | Someone guessed that an iron plate had to be fitted somewhere | `VC12:5:5` and 1 more | 5 | Text | Verified |
| 0x20B0 bit 0 | The party talked to or examined someone or something on screen 3 | `VC12:3:10` | 4 | Script | Verified |
| 0x20B0 bit 1 | Someone was pleased to have something useful for the mechanism | `VC12:6:10` | 12 | Text | Verified |
| 0x20B0 bit 2 | The party talked to or examined someone or something on screen 8 | `VC12:8:3` | 13 | Script | Verified |
| 0x20B0 bit 3 | A mechanism drained the water, opening more places to explore | `VC12:8:12` and 1 more | 10 | Text | Verified |
| 0x20B0 bit 4 | Someone declared that the treasure was now within reach | `VC12:4:8` and 1 more | 14 | Text | Verified |
| 0x20B0 bit 5 | Sindarin writing about what one holds most dear was read at the treasure site | `VC13:10:5` and 1 more | 7 | Text | Verified |
| 0x20B0 bit 6 | Someone called after Alex as he hurried toward the treasure | `VC14:0:4` | 7 | Text | Verified |
| 0x20B0 bit 7 | The party dealt with a guardian left behind in the Sindar ruins | `VC14:0:7` | 6 | Text | Verified |
| 0x20B1 bit 0 | A man eager to provide for Hilda and Pete went to open the treasure | `VC14:0:10` | 38 | Text | Verified |
| 0x20C7 bit 0 | The party talked to or examined someone or something on screen 6 | `VC13:6:27` and 1 more | 3 | Script | Verified |
| 0x20E5 bit 1 | An automatic scene ran on screen 4 | `VC12:4:6` | 0 | Script | Verified, helped |
| 0x21B1 bit 0 | The party found: Mega Medicine | `VC12:1:6` and 1 more | 6 | Object | Verified |
| 0x21B1 bit 1 | The party found: Stone of Magic | `VC12:1:7` and 1 more | 6 | Object | Verified |
| 0x21B1 bit 2 | The party found: Angry Blow | `VC12:2:9` and 1 more | 6 | Object | Verified |
| 0x21B1 bit 3 | The party found: Gauntlet | `VC12:2:10` and 1 more | 6 | Object | Verified |
| 0x21B1 bit 4 | The party found: Water | `VC12:2:11` and 1 more | 6 | Object | Verified |
| 0x21B1 bit 5 | The party found: Shoulder Pads | `VC12:5:6` and 1 more | 6 | Object | Verified |
| 0x21B1 bit 6 | The party found: Chain Mail | `VC12:6:13` and 1 more | 6 | Object | Verified |
| 0x21B1 bit 7 | The party found: Fire Lizard | `VC12:7:4` and 1 more | 6 | Object | Verified |
| 0x21B2 bit 0 | The party found: Magic Drain | `VC12:9:8` and 1 more | 6 | Object | Verified |
| 0x21B2 bit 1 | The party found: Old Book Vol.2 | `VC12:9:9` and 1 more | 6 | Object | Verified |

## South Window

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20EB bit 5 | The Blue Stone was bought for the Chief of Kobold Village | `VD17:0:98` | 7 | Text | Verified |
| 0x20F9 bit 1 | Someone hailed the hero and spoke of the scattered escapees from Muse | `VD03:0:0` | 5 | Text | Verified |
| 0x20F9 bit 2 | Someone delivered bad news and sent the hero to City Hall | `VD17:0:27` | 12 | Text | Verified |
| 0x20F9 bit 3 | A guard recognized Viktor and Flik and let them in | `VD17:0:57` | 11 | Text | Verified |
| 0x20F9 bit 4 | Lord Granmeyer asked for help with girls vanishing near North Window | `VD17:0:58` | 4 | Text | Verified |
| 0x20F9 bit 5 | Someone asked why returning to North Window would be hard | `VD17:0:59` | 4 | Text | Verified |
| 0x20F9 bit 6 | Freed was assigned to accompany the party to North Window | `VD17:0:28` | 14 | Text | Verified, helped |
| 0x2102 bit 1 | Someone hailed the hero and spoke of the scattered escapees from Muse | `VD03:0:0` | 0 | Text | Verified |
| 0x2102 bit 2 | Someone hailed the hero and spoke of the scattered escapees from Muse | `VD03:0:0` | 0 | Text | Verified |
| 0x2102 bit 3 | The party reached a spot on screen 0 | `VD03:0:47` | 3 | Script | Verified |
| 0x2103 bit 5 | Old acquaintances greeted the hero and agreed to move to the castle | `VD17:0:75` and 5 more | 9 | Text | Verified |
| 0x2103 bit 6 | Old acquaintances greeted the hero and agreed to move to the castle | `VD17:0:75` and 8 more | 16 | Text | Verified |
| 0x2104 bit 0 | Someone demanded that a Sacrificial Jizo be brought | `VD17:0:85` | 9 | Text | Verified |
| 0x2104 bit 1 | A Sacrificial Jizo was rejected and a Wooden Shield requested | `VD17:0:92` and 1 more | 9 | Text | Verified |
| 0x2104 bit 2 | An unwanted item was rejected and the Wind Crystal demanded | `VD17:0:93` and 1 more | 9 | Text | Verified |
| 0x2104 bit 3 | A Wind Crystal was rejected in favor of a Sacrificial Jizo | `VD17:0:91` | 5 | Text | Verified |
| 0x2104 bit 4 | A Wind Crystal was rejected in favor of a Sacrificial Jizo | `VD17:0:91` and 2 more | 3 | Text | Verified |
| 0x2104 bit 5 | Gantetsu told the boy that his spirit needed to advance | `VD03:0:19` | 4 | Text | Verified |
| 0x2104 bit 6 | Gantetsu, a self-styled great priest, offered to hear troubles | `VD03:0:18` | 2 | Text | Verified |
| 0x2104 bit 7 | A singer agreed to share songs with war sufferers and met the hero | `VD03:0:29` | 12 | Text | Verified |
| 0x2105 bit 0 | A penniless refugee singer was thrown out of a shop | `VD17:0:97` | 12 | Text | Verified |
| 0x2105 bit 1 | A despondent musician from Muse confided about being parted from Pico and Alberto | `VD03:0:23` and 1 more | 5 | Text | Verified |
| 0x2105 bit 2 | A despondent musician from Muse confided about being parted from Pico and Alberto | `VD03:0:23` | 5 | Text | Verified |
| 0x2105 bit 3 | A singer thanked the listeners for hearing a song to the end | `VD03:0:25` | 4 | Text | Verified, helped |
| 0x2105 bit 4 | A singer thanked the listeners for hearing a song to the end | `VD03:0:25` and 1 more | 5 | Text | Verified |
| 0x2105 bit 5 | A seeker of Sindar clues agreed to tag along with the hero | `VD03:0:38` | 12 | Text | Verified |
| 0x2105 bit 6 | Killey asked for Sindar rumors and was told about Alex | `VD03:0:32` and 1 more | 16 | Text | Verified |
| 0x2105 bit 7 | Killey asked for Sindar rumors and was told about Alex | `VD03:0:32` | 3 | Text | Verified, helped |
| 0x2106 bit 1 | Someone warned that Sindar relics should not reach ordinary people | `VD03:0:35` | 4 | Text | Verified |
| 0x2106 bit 2 | Someone brushed off an offer of friendship | `VD03:0:36` | 3 | Text | Verified |
| 0x2106 bit 3 | Someone declined to get involved in the war | `VD03:0:37` | 3 | Text | Verified |
| 0x2106 bit 4 | Maximilian, a knight leader, pledged to fight for the hero | `VD03:0:41` | 2 | Text | Verified |
| 0x2106 bit 5 | Maximilian, a knight leader, pledged to fight for the hero | `VD03:0:41` | 2 | Text | Verified |
| 0x2106 bit 6 | A boastful man argued with a girl over his worth | `VD17:0:66` | 3 | Text | Verified |
| 0x2106 bit 7 | A man set out to prove how valuable he was | `VD17:0:67` and 1 more | 3 | Text | Verified |
| 0x2107 bit 1 | A man who hunts a fugitive agreed to join forces with the hero | `VD03:0:45` and 1 more | 10 | Text | Verified, helped |
| 0x211F bit 0 | Lord Granmeyer's death was recounted and the Toran Republic was mentioned | `VD03:0:1` | 1 | Text | Verified |
| 0x21C1 bit 7 | Something was received without any words | `VD03:0:237` | 4 | Text | Verified |

## Tenzan Pass

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20A9 bit 0 | The hero and a friend chatted about home and Nanami before going to sleep | `VA01:1:10` and 26 more | 110 | Text | Verified |
| 0x20AA bit 4 | Someone warned the hero that enemies might be waiting in the only woods | `VA01:3:11` and 1 more | 5 | Text | Verified |
| 0x20AA bit 5 | The party reached a spot on screen 3 | `VA01:3:3` and 1 more | 8 | Script | Verified |
| 0x20AA bit 6 | An automatic scene ran on screen 0 | `VA01:0:10` | 1 | Script | Verified |
| 0x20AA bit 7 | Someone warned the hero that enemies might be waiting in the only woods | `VA01:3:11` | 19 | Text | Verified |
| 0x20AB bit 0 | The party overheard Prince Luca praising an ambush staged to blame the State | `VA01:0:37` | 23 | Text | Verified |
| 0x20AB bit 1 | A captain ordered the punks who had not fled east to be seized | `VA01:0:47` and 1 more | 3 | Text | Verified |
| 0x20AB bit 2 | Someone proposed escaping north up the cliff instead of going east | `VA01:0:45` | 5 | Text | Verified |
| 0x20AB bit 3 | Captain Rowd appeared with Prince Luca and soldiers to kill the witnesses | `VA09:0:8` and 1 more | 17 | Text | Verified |
| 0x20AB bit 4 | With a captain chasing them, someone urged the hero to make up their mind | `VA09:0:19` | 7 | Text | Verified, helped |
| 0x20AB bit 5 | A mark was made as a promise to reunite there if separated | `VA09:0:22` | 4 | Text | Verified |
| 0x20AB bit 6 | With a captain chasing them, someone urged the hero to make up their mind | `VA09:0:19` | 7 | Text | Verified, helped |
| 0x20AB bit 7 | An automatic scene ran on screen 0 | `VA09:0:35` and 1 more | 13 | Script | Verified |
| 0x20AC bit 1 | An automatic scene ran on screen 0 | `VA13:0:4` | 11 | Script | Verified |
| 0x20AE bit 7 | A mark was made as a promise to reunite there if separated | `VA09:0:22` | 2 | Text | Verified |
| 0x20C2 bit 0 | The King of Highland met the hero where their journey began, for battle | `VA24:0:4` | 31 | Text | Verified |
| 0x20C2 bit 1 | The defeated king spoke of runes and peace and asked the hero to lead | `VA24:0:19` and 2 more | 16 | Text | Verified |
| 0x20C2 bit 4 | The King of Highland urged the hero to strike in the last battle | `VA24:0:15` and 1 more | 12 | Text | Verified |
| 0x20C2 bit 7 | The defeated king spoke of runes and peace and asked the hero to lead | `VA24:0:19` and 2 more | 13 | Text | Verified |
| 0x20C3 bit 0 | Someone accepted the hero's leaving and prepared to report one last withheld matter | `VA22:3:4` | 18 | Text | Verified |
| 0x20C3 bit 2 | The strategist gave final words and bade Lord hero farewell | `VA22:3:6` | 2 | Text | Verified |

## Tigermouth Village

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x2167 bit 5 | The party noticed the guard station unmanned and headed north toward Tinto | `VG07:0:13` | 9 | Text | Verified |
| 0x216B bit 7 | Villagers accused a stranger of being a vampire, and the hero was asked along | `VG07:0:16` and 5 more | 16 | Text | Verified |
| 0x216C bit 0 | Someone impressed by a human agreed to lead the way to Neclord | `VG07:0:26` | 12 | Text | Verified |
| 0x216E bit 7 | News of Tinto's fall arrived and monsters attacked the village | `VG07:0:33` | 28 | Text | Verified |
| 0x216F bit 0 | News of Tinto's fall arrived and monsters attacked the village | `VG07:0:33` | 0 | Text | Verified, helped |
| 0x216F bit 1 | News of Tinto's fall arrived and monsters attacked the village | `VG07:0:33` | 0 | Text | Verified, helped |
| 0x216F bit 2 | News of Tinto's fall arrived and monsters attacked the village | `VG07:0:33` | 0 | Text | Verified |
| 0x216F bit 3 | The hero suddenly collapsed and was helped away | `VG07:0:48` | 38 | Text | Verified |
| 0x2197 bit 0 | Villagers accused a stranger of being a vampire, and the hero was asked along | `VG07:0:16` and 24 more | 84 | Text | Verified |
| 0x21C9 bit 2 | The party found: Old Book Vol.8 | `VG07:1:75` | 2 | Object | Verified |
| 0x21C9 bit 3 | The party found: Chick | `VG07:0:133` | 2 | Object | Verified |
| 0x21C9 bit 4 | The party found: Tomato seedling | `VG07:0:102` | 2 | Object | Verified |

## Tinto

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x2167 bit 6 | The army's party was admitted to see Mayor Gustav of Tinto | `VG01:0:50` | 6 | Text | Verified, helped |
| 0x2168 bit 5 | Neclord interrupted Tinto's meeting and revealed plans involving his zombies | `VG01:0:54` | 83 | Text | Verified |
| 0x216A bit 7 | A plan to strike Neclord directly was debated, and reinforcements set out | `VG01:0:57` | 8 | Text | Verified, helped |
| 0x216B bit 1 | The hero heard that a mine tunnel had collapsed and went to look | `VG01:0:65` | 7 | Text | Verified |
| 0x216B bit 4 | The panicking hero was promised protection as someone urged escape | `VG14:0:5` | 40 | Text | Verified |
| 0x216D bit 4 | The party reached a spot on screen 0 | `VG01:0:66` | 16 | Script | Verified |
| 0x2172 bit 2 | The party emerged above ground and began searching for Neclord | `VG01:0:90` | 10 | Text | Verified |
| 0x2172 bit 3 | The party reached a spot on screen 0 | `VG01:0:94` | 4 | Script | Verified |
| 0x2172 bit 4 | The party reached a spot on screen 0 | `VG01:0:94` | 4 | Script | Verified |
| 0x2172 bit 5 | Someone sensed the Moon Rune's power and knew he was inside | `VG01:0:98` | 2 | Text | Verified |
| 0x2172 bit 6 | The party prepared to burst through a door where Neclord might be | `VG09:0:29` | 2 | Text | Verified |
| 0x2172 bit 7 | The party prepared to burst through a door where Neclord might be | `VG09:0:29` and 1 more | 9 | Text | Verified |
| 0x2173 bit 0 | A captured Lo Wen was rescued and Neclord was confronted over a stolen rune | `VG09:1:11` and 1 more | 14 | Text | Verified, helped |
| 0x2173 bit 1 | Neclord was trapped, surrendered the Rune and was destroyed | `VG09:1:12` | 234 | Text | Verified |
| 0x2174 bit 1 | The party reached a spot on screen 0 | `VG01:0:84` | 2 | Script | Verified |
| 0x2174 bit 2 | The party reached a spot on screen 0 | `VG01:0:85` | 2 | Script | Verified |
| 0x2174 bit 3 | The party reached a spot on screen 0 | `VG01:0:86` | 2 | Script | Verified |
| 0x2174 bit 4 | The party reached a spot on screen 0 | `VG01:0:87` | 2 | Script | Verified |
| 0x2174 bit 5 | The party reached a spot on screen 0 | `VG01:0:94` | 3 | Script | Verified |
| 0x2174 bit 6 | The party reached a spot on screen 0 | `VG01:0:97` | 3 | Script | Verified |
| 0x217C bit 6 | Alberto, a refugee from Muse, agreed to go to the castle | `VG08:0:25` and 4 more | 5 | Text | Verified |
| 0x217C bit 7 | Alberto, a refugee from Muse, agreed to go to the castle | `VG08:0:25` and 3 more | 5 | Text | Verified |
| 0x217D bit 0 | Alberto, a refugee from Muse, agreed to go to the castle | `VG08:0:25` and 2 more | 9 | Text | Verified, helped |
| 0x217E bit 2 | Raura, a friend of Jeane, asked the way to the castle | `VG01:0:103` and 5 more | 24 | Text | Verified, helped |
| 0x217E bit 3 | Raura, a friend of Jeane, asked the way to the castle | `VG01:0:103` and 3 more | 24 | Text | Verified, helped |
| 0x217E bit 4 | Raura, a friend of Jeane, asked the way to the castle | `VG01:0:103` and 5 more | 4 | Text | Verified, helped |
| 0x2196 bit 2 | An automatic scene ran on screen 0 | `VG01:0:53` and 2 more | 5 | Script | Verified |
| 0x21C8 bit 4 | The party found: Dragon Plans #3 | `VG08:0:83` | 2 | Object | Verified |
| 0x21C8 bit 5 | The party found: Unicorn Plans #3 | `VG08:0:80` | 2 | Object | Verified |
| 0x21C8 bit 6 | The party found: Power Ring | `VG01:0:207` and 1 more | 4 | Object | Verified |

## Tinto Mine

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x216B bit 2 | Neclord ambushed the hero in the mine tunnels under Tinto | `VG11:0:14` | 12 | Text | Verified |
| 0x216B bit 3 | The hero's side rejected Neclord's Blue Moon Curse and escaped | `VG11:0:17` | 21 | Text | Verified |
| 0x2171 bit 4 | An automatic scene ran on screen 3 | `VG15:3:17` | 8 | Script | Verified, helped |
| 0x2171 bit 5 | An automatic scene ran on screen 0 | `VG02:0:19` and 3 more | 7 | Script | Verified |
| 0x2172 bit 0 | Viktor was sent ahead just as something seemed to emerge | `VG15:4:8` | 6 | Text | Verified |
| 0x2172 bit 1 | Someone grumbled about Neclord's trap and reluctantly went along with Sierra | `VG15:4:11` | 45 | Text | Verified, helped |
| 0x2173 bit 6 | Escaping people warned the party that it was dangerous inside the mine | `VG02:0:14` and 1 more | 4 | Text | Verified |
| 0x2179 bit 2 | A sorcerer named Mazus boasted about himself in the mine | `VG15:2:44` | 3 | Text | Verified, helped |
| 0x2179 bit 3 | A sorcerer decided to venture out after hearing his rival Crowley was active | `VG15:2:46` | 3 | Text | Verified |
| 0x217D bit 7 | A beast roared loudly in the mine | `VG02:1:11` and 1 more | 6 | Text | Verified |
| 0x217E bit 0 | A beast roared loudly in the mine | `VG02:1:11` | 2 | Text | Verified, helped |
| 0x217E bit 1 | A monster groaned and snarled repeatedly in the mine | `VG02:1:13` | 3 | Text | Verified |
| 0x21C3 bit 3 | The party found: Cape of Darkness | `VG11:0:23` | 3 | Object | Verified |
| 0x21C3 bit 4 | The party found: Wind Hat | `VG15:2:36` | 3 | Object | Verified |
| 0x21C3 bit 5 | The party found: Double-strike | `VG15:2:37` | 3 | Object | Verified |
| 0x21C3 bit 6 | The party found: Star Earrings | `VG15:2:38` | 3 | Object | Verified |
| 0x21C3 bit 7 | The party found: Mega Medicine | `VG15:2:39` | 3 | Object | Verified |
| 0x21C4 bit 0 | The party found: Silver Necklace | `VG15:2:40` | 3 | Object | Verified |
| 0x21C4 bit 1 | The party found: Master Garb | `VG15:0:13` | 3 | Object | Verified |
| 0x21C4 bit 2 | The party found: Old Book Vol.9 | `VG15:1:8` | 3 | Object | Verified |
| 0x21C4 bit 3 | The party found: Window Set #5 | `VG15:1:9` | 3 | Object | Verified |
| 0x21C4 bit 4 | The party found: Stone of Mag-Def | `VG02:2:4` | 3 | Object | Verified |
| 0x21C4 bit 5 | The party found: Full Helmet | `VG02:2:5` | 3 | Object | Verified |
| 0x21C4 bit 6 | The party found: Dancing Flames | `VG02:0:23` | 3 | Object | Verified |

## Toto

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x2149 bit 4 | Jowy reunited with the couple who nursed him, then left to buy a present | `VB03:1:28` | 0 | Text | Verified |
| 0x214F bit 2 | Pilika greeted the returning uncles in Toto and invited them to her house | `VB03:0:25` | 70 | Text | Verified |
| 0x214F bit 3 | Jowy reunited with the couple who nursed him, then left to buy a present | `VB03:1:28` | 21 | Text | Verified |
| 0x214F bit 5 | The party found crying Pilika, and Apple urged leaving because of Luca Blight | `VB04:0:17` | 23 | Text | Verified |
| 0x2153 bit 4 | Someone resolved to go back and fight Luca alongside the hero | `VB04:0:25` | 1 | Text | Verified |
| 0x2154 bit 1 | Someone called after Pilika as she ran off alone into danger | `VB04:0:27` and 1 more | 20 | Text | Verified |
| 0x2154 bit 2 | An automatic scene ran on screen 2 | `VB12:2:2` | 16 | Script | Verified |
| 0x2154 bit 3 | A keeper of the Gate Rune offered the hero the Rune of Beginning | `VB12:2:4` and 1 more | 33 | Text | Verified |
| 0x2154 bit 4 | The friends woke, checked the hero's right hand and left Toto with Pilika | `VB12:5:5` and 1 more | 25 | Text | Verified, helped |
| 0x2154 bit 5 | Someone urged the hero to follow a girl who had left | `VB04:0:30` | 6 | Text | Verified |
| 0x2177 bit 1 | Pilika worried that her big brother had gone missing | `VB03:1:22` | 0 | Text | Verified |
| 0x2177 bit 4 | A rude man dismissed a girl, then offered himself as an ally | `VB03:1:62` and 1 more | 8 | Text | Verified |
| 0x2179 bit 0 | A swordsman who failed to protect the village agreed to join | `VB04:0:38` and 7 more | 9 | Text | Verified |
| 0x2179 bit 1 | A swordsman who failed to protect the village agreed to join | `VB04:0:38` and 4 more | 8 | Text | Verified, helped |
| 0x217A bit 0 | A mapmaker horrified by the destruction joined and handed the hero an item | `VB04:0:33` | 5 | Text | Verified, helped |
| 0x217A bit 1 | A mapmaker horrified by the destruction joined and handed the hero an item | `VB04:0:33` and 1 more | 5 | Text | Verified |
| 0x218F bit 2 | A mapmaker horrified by the destruction joined and handed the hero an item | `VB04:0:33` and 1 more | 20 | Text | Verified |

## Twin Head Pass

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20DE bit 4 | The party reached a spot on screen 1 | `VG16:1:3` and 1 more | 0 | Script | Verified |
| 0x2167 bit 3 | Someone pointed out the paths toward their territory and Tinto | `VG04:1:3` | 3 | Text | Verified |
| 0x2167 bit 4 | Gijimu reported a sudden defeat and sent Koyu to guide the hero to Tinto | `VG05:0:2` | 11 | Text | Verified, helped |
| 0x216F bit 4 | An automatic scene ran on screen 1 | `VG16:1:8` | 8 | Script | Verified, helped |
| 0x216F bit 5 | Someone desperately vowed to protect the hero and was told to move aside | `VG16:0:5` | 9 | Text | Verified |
| 0x216F bit 6 | Someone was relieved the hero woke and mentioned an old man's help | `VG16:2:3` | 9 | Text | Verified, helped |
| 0x216F bit 7 | An old man who helped the hero spoke about loss and passing time | `VG16:2:6` | 1 | Text | Verified |
| 0x2170 bit 0 | An old man who helped the hero spoke about loss and passing time | `VG16:2:6` | 3 | Text | Verified |
| 0x217D bit 4 | An old man said he had been choosing where to travel next | `VG16:2:9` and 1 more | 6 | Text | Verified |
| 0x217D bit 5 | Georg Prime offered his sword in exchange for a promise not to give up | `VG16:2:13` and 2 more | 10 | Text | Verified |
| 0x217D bit 6 | Georg Prime offered his sword in exchange for a promise not to give up | `VG16:2:13` and 1 more | 4 | Text | Verified, helped |
| 0x21C5 bit 6 | The party found: Master Robe | `VG04:2:5` | 3 | Object | Verified |

## Two River

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20D6 bit 0 | A youngster asked to join the departing army and returned something taken | `VH01:0:83` and 46 more | 7 | Text | Verified |
| 0x20D6 bit 1 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 58 more | 1 | Text | Verified |
| 0x20D6 bit 5 | A youngster asked to join the departing army and returned something taken | `VH01:0:83` and 7 more | 6 | Text | Verified |
| 0x20D7 bit 0 | A youngster asked to join the departing army and returned something taken | `VH01:0:83` and 46 more | 6 | Text | Verified |
| 0x20D7 bit 2 | A youngster asked to join the departing army and returned something taken | `VH01:0:83` and 14 more | 7 | Text | Verified |
| 0x20D7 bit 3 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 57 more | 3 | Text | Verified |
| 0x20D7 bit 7 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 36 more | 3 | Text | Verified |
| 0x20D8 bit 0 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 38 more | 3 | Text | Verified |
| 0x20D8 bit 4 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 19 more | 4 | Text | Verified |
| 0x20D8 bit 5 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 30 more | 2 | Text | Verified |
| 0x20D9 bit 2 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 9 more | 3 | Text | Verified |
| 0x20D9 bit 3 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 13 more | 3 | Text | Verified |
| 0x20E0 bit 1 | The party reached a spot on screen 0 | `VH01:0:9` | 0 | Script | Verified |
| 0x20EC bit 1 | The Green Bell was found after its ringing was heard | `VH04:5:5` | 5 | Text | Verified |
| 0x2139 bit 4 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 18 more | 32 | Text | Verified |
| 0x215A bit 2 | The party reached a spot on screen 0 | `VH01:0:19` | 1 | Script | Verified |
| 0x215A bit 4 | Someone caught the party off guard and ran off | `VH01:0:16` | 13 | Text | Verified |
| 0x215A bit 5 | Entry was refused to a visitor whose permit had been lost to a pickpocket | `VH01:0:18` | 6 | Text | Verified |
| 0x215A bit 6 | A thief rejoiced over the riches taken from someone | `VH05:0:18` and 5 more | 74 | Text | Verified, helped |
| 0x215A bit 7 | The winged thief admitted discarding a letter of introduction and flew away | `VH05:0:81` and 2 more | 71 | Text | Verified |
| 0x215B bit 0 | Fitcher was saved from punishment when the hero showed the Bright Shield Rune | `VH01:0:42` | 14 | Text | Verified |
| 0x215B bit 1 | Lord Makai welcomed the hero and the army to Two River | `VH11:0:28` and 1 more | 23 | Text | Verified, helped |
| 0x215B bit 2 | The hero was shown to a room on the second floor | `VH11:0:32` and 1 more | 11 | Text | Verified |
| 0x215B bit 3 | Someone was puzzled that the hero had apparently already eaten upstairs | `VH11:0:33` and 1 more | 16 | Text | Verified |
| 0x215B bit 4 | A winged youth doubted the hero and admitted eating his dinner | `VH11:0:37` and 1 more | 18 | Text | Verified |
| 0x215B bit 5 | The hero was summoned because Makai and Ridley were fighting over a spy | `VH11:0:39` and 1 more | 22 | Text | Verified |
| 0x215B bit 6 | Ridley broke off the alliance, and the hero was asked to bring him back | `VH11:0:42` and 1 more | 11 | Text | Verified |
| 0x215B bit 7 | Someone warned the hero that Ridley's change of heart seemed suspicious | `VH01:0:48` | 3 | Text | Verified |
| 0x215C bit 0 | A guard barred the way to Lord Ridley on his own orders | `VH06:0:15` and 1 more | 1 | Text | Verified |
| 0x215C bit 1 | A winged thief stole another wallet and prompted a chase | `VH05:0:84` | 61 | Text | Verified |
| 0x215C bit 2 | A wallet thief was cornered but escaped through a hidden passageway | `VH05:0:144` | 64 | Text | Verified |
| 0x215C bit 4 | A Kobold leader refused to argue further, putting his own people first | `VH07:0:1` | 11 | Text | Verified |
| 0x215C bit 5 | Someone suspected an enemy plot and insisted on taking action | `VH06:0:17` | 8 | Text | Verified |
| 0x215C bit 6 | A Highland tactician named Klaus introduced himself after talks with the Two River leader | `VH01:0:50` | 20 | Text | Verified |
| 0x215C bit 7 | Makai chose to sign peace with Lord Kiba and confined the hero to an inn | `VH11:0:46` and 1 more | 19 | Text | Verified, helped |
| 0x215D bit 0 | The hero was asked what to do when Two River couldn't be defended | `VH01:0:55` and 3 more | 10 | Text | Verified |
| 0x215D bit 1 | The hero was told the way to Granny's house | `VH05:0:147` | 12 | Text | Verified |
| 0x215D bit 2 | Susu, leader of the Winged Horde, apologized and asked the hero for help | `VH05:1:33` | 10 | Text | Verified |
| 0x215D bit 3 | Someone scoffed at the hero's heritage despite Granny's faith in him | `VH05:0:150` | 2 | Text | Verified |
| 0x215D bit 4 | Someone feared that tonight was the last chance to escape | `VH11:0:47` and 3 more | 342 | Text | Verified |
| 0x215E bit 0 | General Ridley was confronted over his suspicion of a secret treaty | `VH06:0:25` | 6 | Text | Verified |
| 0x215E bit 1 | Lord Makai was rallied to defend Two River despite the Kobolds' trouble | `VH08:0:3` | 15 | Text | Verified |
| 0x215E bit 2 | The kobolds of Two River decided to fight beside the others | `VH06:0:31` and 3 more | 9 | Text | Verified |
| 0x215E bit 5 | The hero was woken after fainting in battle and sent to see Lord Makai | `VH11:0:50` and 1 more | 216 | Text | Verified |
| 0x215E bit 6 | Two River was saved, and someone agreed to work for Lord Shu | `VH11:0:52` and 1 more | 10 | Text | Verified |
| 0x215E bit 7 | Someone left to organize troops while the hero was offered a boat home | `VH01:0:80` and 1 more | 22 | Text | Verified |
| 0x215F bit 0 | A youngster asked to join the departing army and returned something taken | `VH01:0:83` and 3 more | 336 | Text | Verified, helped |
| 0x215F bit 1 | The party reached a spot on screen 8 | `VH04:8:9` and 1 more | 14 | Script | Verified |
| 0x215F bit 2 | The party reached a spot on screen 8 | `VH04:8:9` and 2 more | 0 | Script | Verified |
| 0x2173 bit 2 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 1 more | 59 | Text | Verified |
| 0x2173 bit 3 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 1 more | 0 | Text | Verified |
| 0x2173 bit 4 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 1 more | 0 | Text | Verified |
| 0x2173 bit 5 | Lilly was reunited with her father, and someone spoke of anger over Anabelle | `VG17:0:25` and 1 more | 0 | Text | Verified |
| 0x217E bit 6 | Someone agreed to join, leaving the shop to Miss Yuri | `VH11:0:81` and 17 more | 18 | Text | Verified, helped |
| 0x217E bit 7 | Someone agreed to join, leaving the shop to Miss Yuri | `VH11:0:81` and 7 more | 23 | Text | Verified, helped |
| 0x217F bit 0 | The party talked to or examined someone or something on screen 0 | `VH11:0:85` and 7 more | 8 | Script | Verified |
| 0x217F bit 1 | A trader from far Zexen lamented that Two River already had an armorer | `VH11:0:90` and 1 more | 4 | Text | Verified, helped |
| 0x217F bit 2 | A would-be shopkeeper presented the 300,000 potch and happily set out | `VH11:0:99` and 5 more | 18 | Text | Verified |
| 0x217F bit 3 | A would-be shopkeeper promised to raise 300,000 potch for a place in the castle | `VH11:0:91` and 1 more | 12 | Text | Verified |
| 0x217F bit 4 | A would-be shopkeeper promised to raise 300,000 potch for a place in the castle | `VH11:0:91` and 1 more | 12 | Text | Verified |
| 0x2182 bit 2 | Gengen told Gabocha to wait at home while he went to battle | `VH06:1:26` | 16 | Text | Verified |
| 0x2182 bit 3 | The party reached a spot on screen 1 | `VH06:1:28` and 2 more | 10 | Script | Verified, helped |
| 0x2182 bit 4 | Someone angrily refused to talk with the hero again | `VH06:0:39` and 1 more | 6 | Text | Verified |
| 0x2182 bit 5 | Someone angrily refused to talk with the hero again | `VH06:0:39` and 1 more | 8 | Text | Verified, helped |
| 0x2182 bit 6 | Sid frightened a terrified Chaco | `VH04:7:4` | 4 | Text | Verified |
| 0x2197 bit 5 | Someone taunted the pursuers to follow | `VH05:0:25` and 31 more | 140 | Text | Verified |
| 0x21C2 bit 6 | The party found: Head Gear | `VH04:3:4` and 2 more | 9 | Object | Verified |
| 0x21C2 bit 7 | The party found: Resurrection | `VH04:3:5` and 2 more | 9 | Object | Verified |
| 0x21C3 bit 0 | The party found: Fire Emblem | `VH04:6:4` and 1 more | 6 | Object | Verified |
| 0x21C3 bit 1 | The party found: Stone of Defense | `VH04:6:5` and 1 more | 6 | Object | Verified |
| 0x21C3 bit 2 | The party found: Healing Wind | `VH04:5:4` and 1 more | 6 | Object | Verified |
| 0x21C7 bit 0 | The party found: Spinach seedling | `VH05:1:110` and 1 more | 4 | Object | Verified |

## White Deer Inn

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20AF bit 1 | The White Deer Inn welcomed guests and saw them off | `VC04:1:17` | 29 | Text | Verified |
| 0x20AF bit 2 | Alex, called a liar by city folk, asked for help carrying treasure | `VC04:1:38` | 15 | Text | Verified |
| 0x20AF bit 3 | The party agreed to look for treasure in the ruins behind the inn | `VC04:1:44` and 1 more | 14 | Text | Verified |
| 0x20AF bit 4 | Alex led the party into Sindar ruins after Jowy recognized the relief | `VC04:3:8` | 5 | Text | Verified |
| 0x20B1 bit 1 | Alex regretted finding only healing herbs and was encouraged to head back | `VC04:3:11` | 16 | Text | Verified |
| 0x20B1 bit 2 | The party found Hilda suddenly ill with no doctor nearby | `VC04:1:49` | 17 | Text | Verified |
| 0x20B1 bit 3 | The party talked to or examined someone or something on screen 3 | `VC04:3:13` | 13 | Script | Verified, helped |
| 0x20B1 bit 4 | Hilda was given healing herbs and an item for entering Muse was obtained | `VC04:1:63` | 25 | Text | Verified, helped |
| 0x2140 bit 5 | The White Deer Inn welcomed guests and saw them off | `VC04:1:17` and 15 more | 0 | Text | Verified |

## Places without a name

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20A9 bit 1 | The friends wondered whether they would ever return some day | `VA18:0:9` and 14 more | 71 | Text | Verified |
| 0x20A9 bit 6 | Someone recognized the hero and Jowy and accused them of spying | `VC30:1:19` and 5 more | 45 | Text | Verified |
| 0x20A9 bit 7 | Princess Jillia turned away Rowd's search for spies in the royal tent | `VC08:0:5` and 5 more | 62 | Text | Verified |
| 0x20AA bit 0 | An enemy who had watched the Princess caught the hero's party as spies | `VC30:1:36` and 8 more | 55 | Text | Verified |
| 0x20AA bit 1 | Someone tried to buy time for friends while threatened with capture | `VC30:1:38` and 4 more | 20 | Text | Verified |
| 0x20AA bit 2 | Someone welcomed back the pair, having feared they were captured | `VC30:0:3` and 2 more | 11 | Text | Verified |
| 0x20AA bit 3 | Someone asked the hero what had happened to Jowy | `VC30:0:6` and 2 more | 10 | Text | Verified |
| 0x20AD bit 5 | The hero, Nanami and Jowy were held as spies facing Captain Rowd | `VA07:0:4` and 2 more | 21 | Text | Verified |
| 0x20AD bit 6 | Princess Jillia of the Blight family angrily confronted someone over treachery | `VA16:0:0` and 1 more | 24 | Text | Verified |
| 0x20AD bit 7 | The prisoners faced execution at sunset for betraying Highland until someone intervened | `VA08:0:1` | 35 | Text | Verified, helped |
| 0x20AE bit 0 | Someone fought past to save the hero and Jowy, then met them escaping | `VA06:1:31` | 49 | Text | Verified, helped |
| 0x20B3 bit 4 | The hero and Jowy changed into uniforms to go on alone | `VC30:0:1` and 1 more | 60 | Text | Verified |
| 0x20B4 bit 4 | The hero was urged to rest at Leona's while Jowy remained missing | `VC20:0:2` | 16 | Text | Verified |
| 0x20B4 bit 6 | The hero was urged to rest at Leona's while Jowy remained missing | `VC20:0:2` and 1 more | 8 | Text | Verified |
| 0x20B7 bit 7 | The hero woke and was told to wash before leaving for Coronet | `VC29:0:1` | 422 | Text | Verified |
| 0x20B8 bit 4 | Passage to South Window was refused by a gambler reluctant to sail | `VC23:0:3` | 0 | Text | Verified |
| 0x20B8 bit 5 | Passage to South Window was refused by a gambler reluctant to sail | `VC23:0:3` | 0 | Text | Verified |
| 0x20B8 bit 6 | Passage to South Window was refused by a gambler reluctant to sail | `VC23:0:3` | 1 | Text | Verified, helped |
| 0x20BE bit 0 | A lucky dice throw won a boat ride across the lake with Yam Koo | `VC23:0:8` | 27 | Text | Verified, helped |
| 0x20C1 bit 4 | Someone told how Genkaku, a war hero, and Han worked toward peace | `VA15:0:0` | 5 | Text | Verified |
| 0x20C4 bit 1 | Someone finished telling how Genkaku's name was cleared but he never returned | `VA17:0:8` | 3 | Text | Verified |
| 0x20D0 bit 3 | An automatic scene ran on screen 0 | `VC20:0:9` | 1 | Script | Verified |
| 0x20D1 bit 4 | An automatic scene ran on screen 0 | `VA26:0:1` and 1 more | 12 | Script | Verified |
| 0x20EC bit 4 | Hix found Tengaar, learned it was arranged, and vowed to keep trying | `VH10:5:11` | 7 | Text | Verified |
| 0x20ED bit 3 | A forest being addressed a maiden, then admitted a mistake and left | `VH10:5:21` | 1 | Text | Verified |
| 0x20ED bit 5 | The party talked to or examined someone or something on screen 6 | `VH10:6:8` | 8 | Script | Verified, helped |
| 0x20ED bit 6 | The party talked to or examined someone or something on screen 6 | `VH10:6:9` | 7 | Script | Verified, helped |
| 0x20ED bit 7 | The party talked to or examined someone or something on screen 6 | `VH10:6:10` | 11 | Script | Verified, helped |
| 0x2107 bit 6 | Clive confronted Storm about why something had been done | `VC31:0:4` | 21 | Text | Verified |
| 0x2109 bit 4 | The army ambushed Luca Blight's night raid from the woods | `VD07:0:4` | 18 | Text | Verified |
| 0x210A bit 1 | A beaten fighter swore revenge on Luca Blight | `VD07:0:17` and 1 more | 12 | Text | Verified, helped |
| 0x210A bit 2 | A wounded Luca Blight was trapped and scorned the hero's forces | `VD07:0:23` and 1 more | 96 | Text | Hypothesized |
| 0x210A bit 3 | A wounded man found a wooden amulet with fireflies and arrows flew | `VD09:0:1` | 101 | Text | Verified |
| 0x210A bit 4 | A dying foe condemned the hero's hopes for peace and the victory followed | `VD09:0:76` | 54 | Text | Verified |
| 0x210A bit 5 | A defeated Luca Blight fled and archers were moved into position | `VD07:0:29` | 16 | Text | Verified |
| 0x210A bit 6 | Someone urged the hero not to let the enemy escape | `VD07:1:1` | 2 | Text | Verified |
| 0x210C bit 0 | A defender vowed to keep the State from getting Lord Luca | `VD07:1:2` | 4 | Text | Verified |
| 0x210C bit 1 | A loyal soldier stood in the way to shield Lord Luca | `VD07:1:6` | 4 | Text | Verified |
| 0x210C bit 2 | An automatic scene ran on screen 0 | `VD07:0:1` | 16 | Script | Verified |
| 0x2119 bit 3 | Someone finished telling how Genkaku's name was cleared but he never returned | `VA17:0:8` | 8 | Text | Verified |
| 0x2149 bit 0 | Someone told Flik the captured stranger would be a personal guest | `VB01:0:2` | 2 | Text | Verified |
| 0x2149 bit 2 | Bonaparte ran off and someone called the others to chase him | `VB07:1:2` | 9 | Text | Verified |
| 0x2149 bit 3 | A boy was caught, Bonaparte was recovered, and the grateful owner joined | `VB07:2:3` | 9 | Text | Verified, helped |
| 0x2149 bit 6 | Someone told Flik the captured stranger would be a personal guest | `VB01:0:2` | 6 | Text | Verified |
| 0x215D bit 5 | The party was chased while it hurried to see Ridley again | `VH12:1:4` and 3 more | 40 | Text | Verified |
| 0x215D bit 6 | The party was chased while it hurried to see Ridley again | `VH12:1:4` and 3 more | 38 | Text | Verified |
| 0x215D bit 7 | Someone begged the hero to do something during the chase | `VH12:1:7` and 1 more | 20 | Text | Verified |
| 0x215E bit 3 | Humans and allies rallied to defend Two River, encouraged by the hero | `VH12:1:10` and 2 more | 16 | Text | Verified |
| 0x215E bit 4 | The townspeople celebrated saving Two River after the army arrived | `VH12:1:13` and 2 more | 73 | Text | Verified, helped |
| 0x2160 bit 1 | The party reached a spot on screen 0 | `VE16:0:2` | 5 | Script | Verified |
| 0x2160 bit 2 | The party reached a spot on screen 1 | `VE16:1:1` | 4 | Script | Verified |
| 0x2160 bit 3 | The party reached a spot on screen 0 | `VE16:0:4` | 4 | Script | Verified |
| 0x2160 bit 4 | The party reached a spot on screen 1 | `VE16:1:3` | 5 | Script | Verified |
| 0x2160 bit 5 | The party reached a spot on screen 1 | `VE16:1:5` | 7 | Script | Verified |
| 0x2161 bit 3 | Luca Blight's bounty was announced, but townspeople refused to give her up | `VE16:1:10` | 53 | Text | Verified |
| 0x2178 bit 4 | The party talked to or examined someone or something on screen 0 | `VB07:0:17` and 3 more | 9 | Script | Verified |
| 0x2178 bit 5 | Hunters Kinnison and Shiro joined after the baby bird was returned | `VB07:0:22` | 9 | Text | Verified, helped |
| 0x2178 bit 6 | Hunters Kinnison and Shiro joined after the baby bird was returned | `VB07:0:22` and 2 more | 14 | Text | Verified, helped |
| 0x2178 bit 7 | Hunters Kinnison and Shiro joined after the baby bird was returned | `VB07:0:22` and 3 more | 14 | Text | Verified |
| 0x2185 bit 2 | The townspeople celebrated saving Two River after the army arrived | `VH12:1:13` and 2 more | 2 | Text | Verified, helped |
| 0x2186 bit 1 | The party reached a spot on screen 4 | `VJ20:4:3` | 5 | Script | Verified |
| 0x2188 bit 7 | The party reached a spot on screen 4 | `VJ24:4:12` | 6 | Script | Verified, helped |
| 0x2189 bit 7 | The party talked to or examined someone or something on screen 3 | `VJ24:3:5` | 5 | Script | Verified |
| 0x2193 bit 6 | Humans and allies rallied to defend Two River, encouraged by the hero | `VH12:1:10` and 2 more | 10 | Text | Verified |
| 0x2193 bit 7 | The townspeople celebrated saving Two River after the army arrived | `VH12:1:13` and 1 more | 4 | Text | Verified, helped |
| 0x2194 bit 0 | The townspeople celebrated saving Two River after the army arrived | `VH12:1:13` and 6 more | 7 | Text | Verified |
| 0x2194 bit 2 | The townspeople celebrated saving Two River after the army arrived | `VH12:1:13` and 2 more | 3 | Text | Verified |
| 0x2198 bit 0 | Lord Kiba broke the peace promise and attacked Two River | `VH12:1:2` and 6 more | 55 | Text | Verified |
| 0x2198 bit 1 | The party was chased while it hurried to see Ridley again | `VH12:1:4` and 5 more | 61 | Text | Verified |
| 0x2198 bit 5 | Lord Kiba broke the peace promise and attacked Two River | `VH12:1:2` and 2 more | 9 | Text | Verified |
| 0x21B2 bit 5 | The party found: Fire Sealing | `VC30:1:43` | 2 | Object | Verified |
| 0x21B7 bit 0 | The party found: Necklace | `VH10:3:2` | 3 | Object | Verified |
| 0x21B7 bit 1 | The party found: Necklace | `VH10:1:6` | 3 | Object | Verified |
| 0x21B7 bit 2 | The party found: Necklace | `VH10:1:7` | 3 | Object | Verified |
| 0x21B7 bit 3 | The party found: Necklace | `VH10:1:8` and 1 more | 4 | Object | Verified |
| 0x21B7 bit 4 | The party found: Mangosh | `VH10:5:4` and 1 more | 6 | Object | Verified |
| 0x21B7 bit 5 | The party found: Guard Ring | `VH10:5:5` and 1 more | 6 | Object | Verified |
| 0x21C2 bit 4 | The party found: Gauntlet | `VB07:3:5` and 1 more | 6 | Object | Verified |
| 0x21C2 bit 5 | The party found: Leather Cape | `VB07:3:6` and 1 more | 6 | Object | Verified |

## World map

The world map has its own areas, `WA` to `WK`, with scripts like those of the other areas. These flags are set there only. Most of them record that the party entered a place, and nothing tests those.

| Flag | What it records | Event | Tests | Basis | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20BE bit 2 | The party reached a spot at the edge of the world map near Kuskus | `WK:0:18` | 20 | Script | Verified |
| 0x20DC bit 0 | The party entered Muse from the world map | `WC:0:7` | 0 | Script | Verified |
| 0x20DC bit 1 | The party entered Coronet from the world map | `WC:0:17` | 0 | Script | Verified |
| 0x20DC bit 4 | The party entered Forest Village from the world map | `WE:0:14` | 0 | Script | Verified |
| 0x20DC bit 5 | The party entered Greenhill from the world map | `WE:0:15` | 0 | Script | Verified |
| 0x20DC bit 6 | The party entered Highway Village from the world map | `WI:0:6` and 1 more | 0 | Script | Verified |
| 0x20DC bit 7 | The party entered Sajah from the world map | `WJ:0:11` | 0 | Script | Verified |
| 0x20DD bit 0 | The party entered Kyaro from the world map | `WA:0:8` and 3 more | 0 | Script | Verified |
| 0x20DD bit 1 | The party entered Toto or Lakewest from the world map | `WK:0:12` and 2 more | 0 | Script | Verified |
| 0x20DD bit 2 | The party entered Ryube from the world map | `WB:0:25` | 0 | Script | Verified |
| 0x20DD bit 3 | The party entered the Mercenary Fortress from the world map | `WB:0:18` | 0 | Script | Verified |
| 0x20DD bit 4 | The party entered Radat from the world map | `WB:0:30` and 4 more | 0 | Script | Verified |
| 0x20DD bit 5 | The party entered South Window from the world map | `WD:0:23` | 0 | Script | Verified |
| 0x20DD bit 6 | The party entered Kuskus from the world map | `WD:0:15` and 1 more | 0 | Script | Verified |
| 0x20DE bit 0 | The party entered Kobold Village from the world map | `WH:0:12` | 0 | Script | Verified |
| 0x20DE bit 1 | The party entered Lakewest from the world map | `WH:0:11` | 0 | Script | Verified |
| 0x20DE bit 2 | The party entered Two River from the world map | `WH:0:10` and 1 more | 0 | Script | Verified |
| 0x20DE bit 3 | The party entered Drakemouth Village from the world map | `WH:0:13` | 0 | Script | Verified |
| 0x20DE bit 5 | The party entered Tinto from the world map | `WG:0:15` and 1 more | 0 | Script | Verified |
| 0x20DE bit 6 | The party entered Crom from the world map | `WG:0:14` | 0 | Script | Verified |
| 0x20DE bit 7 | The party entered the Cave of the Wind from the world map | `WD:0:27` | 0 | Script | Verified |
| 0x20DF bit 0 | The party entered Rakutei Mountain from the world map | `WI:0:9` | 0 | Script | Verified |
| 0x20DF bit 1 | The party entered the Muse-Highland Checkpoint from the world map | `WC:0:22` | 0 | Script | Verified |
| 0x20DF bit 2 | The party entered the Muse-Matilda Checkpoint from the world map | `WC:0:24` and 1 more | 0 | Script | Verified |
| 0x20DF bit 3 | The party entered the Muse-Greenhill Checkpoint from the world map | `WC:0:30` and 1 more | 0 | Script | Verified |
| 0x20DF bit 4 | The party entered the path to Matilda from the world map | `WE:0:16` and 1 more | 0 | Script | Verified |
| 0x20DF bit 6 | The party entered Banner from the world map | `WD:0:25` | 0 | Script | Verified, helped |
| 0x20DF bit 7 | The party entered the White Deer Inn from the world map | `WC:0:15` | 0 | Script | Verified |
| 0x20E0 bit 2 | The party entered North Sparrow Pass from the world map | `WB:0:28` | 0 | Script | Verified |
| 0x214E bit 7 | A timer ran out on the world map, after the scene that starts it | `WB:0:5` | 8 | Script | Verified |
| 0x214F bit 0 | The party went on to the world map after a scene | `WB:0:31` | 74 | Script | Verified |
| 0x217D bit 1 | A timer ran out on the world map, after the scene that starts it | `WG:0:19` | 7 | Script | Verified |

## Flags that programs set

No script sets these. The programs in the table do, in the castle, in battles, and in the mini-games ([E035](evidence-log.md#e035-find-what-sets-the-rest-of-the-event-flags-and-run-the-programs)). *Event* is the event that starts the program.

An army battle's program sets the flag of the battle that runs, and each program holds the code for all of them. The first duel of `VA24` sets 0x20C2 bit 3 instead of bit 2 when it is lost after three rounds or more, and the hero only defended.

| Flag | What it records | Program | Event | Tests | Status |
| --- | --- | --- | --- | --- | --- |
| 0x20B5 bit 7 | The outcome of army battle 3 | `WAR_01` to `WAR_16` | `VC21:0:126` | 11 | Verified, helped |
| 0x20B8 bit 7 | The hero won enough at dice | `CHIN`, `CHIN2` | `VC23:0:3` | 2 | Verified, helped |
| 0x20B9 bit 7 | The outcome of army battle 5 | `WAR_01` to `WAR_16` | `VI05:0:22` | 4 | Read: verified |
| 0x20C2 bit 2 | The first duel at the pass was lost | `IPRG_A3` | `VA24:0:4` | 2 | Verified, helped |
| 0x20C2 bit 3 | The first duel at the pass was lost, and the hero only defended | `IPRG_A3` | `VA24:0:4` | 2 | Read: verified |
| 0x20C2 bit 5 | The second duel at the pass was won | `IPRG_A4` | `VA24:0:15` | 3 | Verified |
| 0x20C2 bit 6 | The second duel at the pass was lost | `IPRG_A4` | `VA24:0:15` | 5 | Verified, helped |
| 0x20EA bit 5 | The program ran to its end | `IMO2` | `VF07:2:5` | 5 | Verified, helped |
| 0x20EC bit 7 | The party passed the check that the area makes when it is entered | `VF05` | `VF05:0:46` | 9 | Verified |
| 0x20EE bit 1 | Dance 1 was danced without a mistake, and well in time | `ODORIKO` | `VK09:0:21` | 2 | Read: verified |
| 0x20EE bit 2 | Dance 2 was danced without a mistake, and well in time | `ODORIKO` | `VK09:0:21` | 4 | Read: verified |
| 0x20EE bit 3 | Dance 3 was danced without a mistake, and well in time | `ODORIKO` | `VK09:0:21` | 6 | Read: verified |
| 0x20EE bit 4 | Dance 4 was danced without a mistake, and well in time | `ODORIKO` | `VK09:0:21` | 8 | Read: verified |
| 0x20EE bit 5 | Dance 5 was danced without a mistake, and well in time | `ODORIKO` | `VK09:0:21` | 10 | Read: verified |
| 0x20EF bit 2 | The party passed the check that the area makes when it is entered | `VH10` | `VH10:5:12` | 5 | Verified |
| 0x20F6 bit 0 | The castle has window set 1, from the bag | `HWINDOW` | `VK14:0:45` | 0 | Verified |
| 0x20F6 bit 1 | The castle has window set 2, from the bag | `HWINDOW` | `VK14:0:45` | 0 | Verified |
| 0x20F6 bit 4 | The castle has window set 5, from the bag | `HWINDOW` | `VK14:0:45` | 0 | Verified |
| 0x20F6 bit 5 | The castle has window set 6, from the bag | `HWINDOW` | `VK14:0:45` | 0 | Verified |
| 0x20F6 bit 6 | The castle has window set 7, from the bag | `HWINDOW` | `VK14:0:45` | 0 | Verified |
| 0x20F7 bit 0 | The castle has sound set 1, from the bag | `HSOUND` | `VK14:0:48` | 0 | Verified |
| 0x20F7 bit 1 | The castle has sound set 2, from the bag | `HSOUND` | `VK14:0:48` | 0 | Verified |
| 0x20F7 bit 4 | The castle has sound set 5, from the bag | `HSOUND` | `VK14:0:48` | 0 | Verified |
| 0x20F7 bit 5 | The castle has sound set 6, from the bag | `HSOUND` | `VK14:0:48` | 0 | Verified |
| 0x20F7 bit 6 | The castle has sound set 7, from the bag | `HSOUND` | `VK14:0:48` | 0 | Verified |
| 0x20FD bit 0 | The duel in Radat was won | `IPRG_D` | `VD02:0:31` | 2 | Verified, helped |
| 0x20FD bit 1 | The duel in Radat was lost | `IPRG_D` | `VD02:0:38` | 1 | Read: verified |
| 0x20FE bit 3 | The battle in the cave was lost | `SEI` | `VD06:18:1` | 1 | Verified |
| 0x20FE bit 4 | The battle in the cave was won | `SEI` | `VD06:18:1` | 1 | Verified, helped |
| 0x20FF bit 6 | The program ran to its end | `NIK` | `VD14:0:0` | 10 | Verified |
| 0x2100 bit 5 | The ending ran | `ENDING` | `VC20:0:9` | 2 | Read: verified |
| 0x2109 bit 5 | The first big battle was lost | `LUC1` | `VD07:0:4` | 1 | Verified, helped |
| 0x2109 bit 6 | The first big battle was won | `LUC1` | `VD07:0:4` | 1 | Verified, helped |
| 0x2109 bit 7 | The second big battle ended, except as in the next row | `LUC2` | `VD07:0:17` | 1 | Verified, helped |
| 0x210A bit 0 | The second big battle ended with the enemy beaten from a third of its HP or more | `LUC2` | `VD07:0:17` | 1 | Verified, helped |
| 0x2120 bit 5 | The outcome of army battle 8 | `WAR_01` to `WAR_16` | `VK10:0:225` | 21 | Verified, helped |
| 0x2121 bit 5 | The outcome of army battle 9 | `WAR_01` to `WAR_16` | `VK10:0:258` | 3 | Read: verified |
| 0x212A bit 5 | At least 108 characters had been recruited | `VK26` | `VK26:0:13` | 9 | Verified |
| 0x213B bit 1 | The puzzle on screens 10 and 11 of the cave is under way | `VD06` | `VD06:10:25` | 3 | Verified |
| 0x213D bit 4 | The program ran to its end | `SHUGO` | `VK29:0:63` | 53 | Verified |
| 0x213E bit 1 | The puzzle on screen 11 of the cave was solved | `VD06` | `VD06:11:2` | 1 | Hypothesized |
| 0x213F bit 0 | A fact from the imported save | `G1LOAD` | None | 2 | Verified ([E021](evidence-log.md#e021-import-a-save-of-suikoden-into-a-new-game)) |
| 0x213F bit 1 | A fact from the imported save | `G1LOAD` | None | 28 | Verified ([E021](evidence-log.md#e021-import-a-save-of-suikoden-into-a-new-game)) |
| 0x213F bit 2 | A fact from the imported save | `G1LOAD` | None | 79 | Verified ([E021](evidence-log.md#e021-import-a-save-of-suikoden-into-a-new-game)) |
| 0x213F bit 3 | A fact from the imported save | `G1LOAD` | None | 11 | Verified ([E021](evidence-log.md#e021-import-a-save-of-suikoden-into-a-new-game)) |
| 0x213F bit 4 | A fact from the imported save | `G1LOAD` | None | 0 | Verified ([E021](evidence-log.md#e021-import-a-save-of-suikoden-into-a-new-game)) |
| 0x2140 bit 7 | The party came back to the world map while 0x218F bit 2 was set | The main program | None | 10 | Hypothesized |
| 0x2144 bit 2 | The party passed the check that the area makes when it is entered | `VD01` | `VD01:0:26` | 3 | Verified |
| 0x2144 bit 5 | The hero won enough at dice, in the third version of the game | `CHIN`, `CHIN2` | `VD16:0:42` | 0 | Unknown |
| 0x2146 bit 2 | The program ran to its end | `IPRG_D2` | `VD02:0:52` | 0 | Verified, helped |
| 0x2147 bit 4 | A dance was danced without a mistake, and well in time | `ODORIKO` | `VK09:0:21` | 0 | Unknown |
| 0x214D bit 4 | The danger on the pass was over | `KI1` | `VB08:4:7` | 8 | Verified |
| 0x2152 bit 6 | The outcome of army battle 1 | `WAR_01` to `WAR_16` | `VB02:0:46` | 6 | Verified, helped |
| 0x2153 bit 1 | The outcome of army battle 2 | `WAR_01` to `WAR_16` | `VB02:0:59` | 21 | Verified, helped |
| 0x2180 bit 3 | The battle was won | `EB_VE02` | `VE02:0:14` | 18 | Verified, helped |
| 0x2184 bit 5 | The hero won at least 5,000 potch at dice | `CHIN`, `CHIN2` | `VH02:1:42` | 2 | Verified, helped |
| 0x2184 bit 6 | The hero opened the dice game with less than 100 potch | `CHIN`, `CHIN2` | `VH02:1:42` | 3 | Verified |
| 0x218E bit 6 | The ending ran | `ENDING` | `VC20:0:9` | 9 | Read: verified |

## Flags that nothing was found to set

The scripts test or clear these, but nothing on the disc sets them. Two searches covered every script, those of the world map included, and the code of every program. Of the 45 flags that programs were known to set, one of the searches found 39, and it found none of these ([E035](evidence-log.md#e035-find-what-sets-the-rest-of-the-event-flags-and-run-the-programs)). So a flag here can only be on in a save that something else edited, and the events that need it never run.

| Flag | Use | Tests | Status |
| --- | --- | --- | --- |
| 0x20AC bit 6 | `VA04:0:10` runs only when it's clear | 18 | Verified |
| 0x20AC bit 7 | `VA02:0:8` runs only when it's set | 3 | Verified |
| 0x20BB bit 5 | `VI01:0:23` runs only when it's clear | 2 | Verified |
| 0x20D1 bit 5 | `VA11:3:2` runs only when it's clear | 5 | Verified |
| 0x20D6 bit 3 | `VK08:1:2` tests it | 2 | Hypothesized |
| 0x20D6 bit 7 | `VK01:0:10` tests it | 4 | Hypothesized |
| 0x20D7 bit 4 | `VK08:0:0` tests it | 4 | Hypothesized |
| 0x20D7 bit 5 | `VK04:0:2` tests it | 3 | Hypothesized |
| 0x20E5 bit 2 | `VA12:0:19` clears it | 2 | Hypothesized |
| 0x20E5 bit 5 | `VI11:0:7` runs only when it's clear | 1 | Verified |
| 0x20E5 bit 6 | `VC01:1:46` runs only when it's clear | 1 | Verified |
| 0x20E7 bit 7 | `VF05:0:48` clears it | 0 | Unknown |
| 0x20E9 bit 1 | `VF05:1:17` runs only when it's clear | 6 | Verified |
| 0x20F2 bit 0 | `VD20:1:0` clears it | 0 | Unknown |
| 0x20F2 bit 1 | `VD20:1:0` clears it | 0 | Unknown |
| 0x20F2 bit 2 | `VD20:1:0` clears it | 0 | Unknown |
| 0x20F2 bit 3 | `VD20:1:0` clears it | 0 | Unknown |
| 0x20F3 bit 0 | `VD20:1:0` clears it | 0 | Unknown |
| 0x20F3 bit 1 | `VD20:1:0` clears it | 0 | Unknown |
| 0x20F3 bit 5 | `VD20:1:0` clears it | 0 | Unknown |
| 0x20F3 bit 6 | `VD20:1:0` clears it | 0 | Unknown |
| 0x2102 bit 6 | `VD03:0:44` runs only when it's set | 2 | Verified |
| 0x2103 bit 1 | `VJ14:0:1` runs only when it's clear | 2 | Verified |
| 0x2139 bit 1 | `VK29:0:59` tests it | 2 | Hypothesized |
| 0x214C bit 2 | `VB11:0:43` runs only when it's clear | 4 | Verified |
| 0x214C bit 3 | `VB11:0:43` runs only when it's clear | 4 | Verified |
| 0x214D bit 0 | `VB11:0:10` tests it | 5 | Hypothesized |
| 0x214D bit 7 | `VB08:0:7` tests it | 2 | Hypothesized |
| 0x2151 bit 7 | `VB04:0:26` runs only when it's clear | 3 | Verified |
| 0x2163 bit 7 | `VE13:0:11` runs only when it's clear | 2 | Verified |
| 0x2164 bit 3 | `VE08:3:9` runs only when it's clear | 2 | Verified |
| 0x218A bit 1 | `VJ08:0:3` clears it | 0 | Unknown |
