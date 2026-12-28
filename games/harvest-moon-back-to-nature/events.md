# Events: Harvest Moon: Back to Nature

This page lists the game's 451 events, numbered 0 to 450, and says when each starts, what it shows, and what it changes. Event `n` has the done flag 0xFB + `n` among the save's [event flags](save-layout.md#event-flags), so the page gives the flags 0xFB to 0x2BD their meanings. The [story flags](#story-flags) come first. The page gives away the whole story.

The North American and Japanese releases hold the same event scripts ([E083](evidence-log.md#e083-play-the-remaining-moments-on-the-japanese-release)), so the page serves both. [E084](evidence-log.md#e084-play-every-event-and-read-what-it-shows) and [E086](evidence-log.md#e086-play-the-events-that-e084-only-read) say how it was made, and [`disc-data`](../../docs/tooling.md) prints any event's script from your disc.

Read the tables this way:

- **Done flag:** the flag that the game sets when the event starts. A set flag keeps the event from starting again. "Stays clear" marks an event whose triggers all start it without setting the flag, so that it can play again.
- **Starts:** what the disc's trigger tables ask for. Separate conditions are joined by semicolons, and all must hold. A place on its own means that you enter it. "Leaving the house" means from the house onto the farm. "On waking" is the morning, in the house. An event without a trigger is queued by another event, or started by the game's code. Year 1 is stored as 0.
- **What it shows:** the scene, in this project's words.
- **What it changes:** the parts of the save that the script writes, by the names that [the write-up](save-layout.md) uses. Affection is a girl's or your wife's, and friendship everyone else's. "Day counter `n`" is a byte of the first bank of [day counters](save-layout.md#day-counters), "second-set day counter `n`" of the second, and "day value `n`" one of the values that follow them. A counter that starts goes to 0, and grows by 1 a night.
- **Basis:** *Played* means that the event ran in the game and showed its script's messages, or set its flag. Only the branch that the farmer's answers led to was seen, and the other branches come from the script. *Not an event* marks two entries of the script table that repeat other bytes. Asking the game for one stops it.

Some conditions need more words than the tables have room for:

- **"Affection below its limit",** in the rival couples' events: you aren't courting that girl, and her affection is below 20,000 in year 1, 40,000 in year 2, and 60,000 later. Ann's limit in year 1 is 30,000, and Popuri's from year 3 is 50,000.
- **"Below its limit" with "sun", "rain", or "snow":** today's weather.
- **"The planned day":** the day of a rival wedding. The event that says "plans their wedding" stores its date, in the [weddings' records](save-layout.md#weather-options-and-weddings).
- **"The day after a storm":** event flag 0x73.

- **"The wife's requests":** the [family's counter](save-layout.md#family-and-ending) of the nights on which her affection was at most 15,000. At 1, you wake up and she's gone, event 99.

On a family date, your wife asks what day it is. The done flag of her childbirth event, 235 to 239, adds the child's birthday to the answers. If you edit a save, don't set that flag without a named child, because the question then stops the game ([E086](evidence-log.md#e086-play-the-events-that-e084-only-read)).

## Story flags

Scripts set the story flags 0xC9 to 0xFA to remember a choice or a stage. An event's trigger can need one of them set and one clear.

| Flag | What it records | Set by | Used by |
| --- | --- | --- | --- |
| 0xC9 | You told Rick where Popuri and Kai are | Event 35 | Events 38 and 67, and the game's code |
| 0xCA | You promised Ellen to look for the flower of happiness | Event 373, a talk with Ellen | Event 107 |
| 0xCB | You agreed to deliver the apple pie | Event 128 | Events 129 and 133 |
| 0xCC | The Kappa gave you its treasure | Event 197 | Event 197, which needs it clear |
| 0xCD | You agreed to pick grapes | Event 140 | Event 148, and event 371, Duke's talk |
| 0xCE | You talked to Won as he rested at the farm | Events 198 and 146 | Event 282 needs it set, and event 284 clear |
| 0xCF | You delivered the eggs seven times | Event 154 | Event 155 |
| 0xD0 | You listened to Harris about Aja | Event 179 | Event 180 |
| 0xD1 | You took Rick's chickens | Event 137 | Events 138 and 139; event 307 needs it clear |
| 0xD5 | You told Manna about Harris and Aja | Event 180 | Event 180, which needs it clear |
| 0xD6 | Barley has spoken about the last puppy once | Event 268 | Event 268, for its text |
| 0xD7 | The old cedar has spoken | Event 279 | Event 279, and the ax in the game's code |
| 0xD8 | You talked to Won in Rose Square | Event 282 | Event 283 |
| 0xD9 | You promised the Mayor the ingredients for the Cooking Festival | Event 288, which can also clear it; event 289 clears it | Event 289 |
| 0xDA | You talked to Popuri when she was sad about the hen | Event 9 | Event 9, which needs it clear |
| 0xDB | Popuri and Kai's party has begun | Events 67 and 68 | The same events. The couple's marriage has [its own flag](save-layout.md#event-flags) |
| 0xDD, 0xDE, 0xDF | The parties of Karen and Rick, Elli and the Doctor, and Mary and Gray have begun | Events 70, 71, and 72 | The same events |
| 0xE0 to 0xE4 | Karen's, Ann's, Elli's, Mary's, or Popuri's affection has passed 1,500 | The night | The first meetings, events 4, 5, 6, 10, and 8, need them clear |
| 0xE6 | You told Cliff about the grape harvest | Event 361, a talk with Cliff | Events 42, 148, and 151, and the talks with others in the first year's events; events 46 and 306 need it clear |
| 0xE7 | Greg offered you a rod | Event 382, a talk with Greg | Event 106 |
| 0xE8 | You promised Kai to come to the fireworks | Event 375, a talk with Kai | Events 304 and 136 |
| 0xE9 to 0xF5 | A recipe from Sasha, Saibara, Doug, the Doctor, Carter, Basil, Barley, Lillia, Manna, Ellen, Gotz, Kai, and Zack, in this order | The talk with each | The same talk |
| 0xF7, 0xF8, 0xF9 | A recipe from Harris, Louis, and Greg | The talk with each | The same talk |
| 0xFA | Ann and Cliff's party has begun | Event 69 | The same event |

The flags 0xD2 to 0xD4, 0xDC, 0xE5, and 0xF6 are spare: nothing in the scripts, the triggers, or the code sets or tests them ([E085](evidence-log.md#e085-find-what-the-unnamed-story-flags-animal-kinds-and-item-ids-are-for)).

## Events 0 to 99: courtship, rival couples, and weddings

| Event | Done flag | Starts | What it shows | What it changes | Basis |
| --- | --- | --- | --- | --- | --- |
| 1 | 0xFC | The Yodel Ranch; year 1; 8:00 to 18:59; Spring; not on Mon; sun; day counter 8 not from 0 to 3; no horse; you come from Rose Square or the Poultry Farm | Barley and May ask you to raise a pony. If you agree, you name it | Barley's and May's friendship +30 and the pony, or −30 each if you refuse | Played |
| 2 | 0xFD | Leaving the house; 6:00 to 11:59; the horse's hearts value 180 or less; after event 1; not after events 3 or 73; the pony is grown | A year later, Barley checks the horse, finds that you don't care for it well, and takes it back | The horse; Barley's and May's friendship −30 | Played |
| 3 | 0xFE | Leaving the house; 6:00 to 11:59; the horse's hearts value 180 or more; after event 1; not after events 2 or 73; the pony is grown | A year later, Barley checks the horse, is pleased, and lets you keep it | Barley's and May's friendship +30 | Played |
| 4 | 0xFF | The supermarket; year 1; 11:00 to 16:59; Spring; not on Sun or Tue; `0xE0` clear | Jeff lets the Doctor and Duke buy on credit, and Karen is upset that he can't ask for the money. You can speak up to Duke, and you meet Karen | Karen's affection +2,000 if you speak up | Played |
| 5 | 0x100 | The inn; year 1; 11:00 to 18:59; Spring; `0xE1` clear | Doug introduces Ann and asks what you think of her | — | Played |
| 6 | 0x101 | The clinic; year 1; 9:00 to 18:59; Spring; not on Wed; `0xE2` clear | Elli treats a small cut of yours and gives you a bandage | Elli's affection +2,000 | Played |
| 7 | 0x102 | The street by the library; year 1; 9:00 to 18:59; not on Wed; you have the bandage | Elli's brother Stu has fallen. You give him your bandage, and Elli asks why you didn't use it | Elli's affection +500 or +2,000, by your answer | Played |
| 8 | 0x103 | The Poultry Farm's yard; coming from the shop; year 1; 11:00 to 19:59; Spring; not on Sun; `0xE4` clear | Popuri and Rick quarrel, because a stray dog killed a hen that she forgot to shut in | Day counter 0 starts | Played |
| 9 | 0x104, stays clear | The hot spring; 10:00 to 20:59; day counter 0 at 0; `0xDA` clear | Popuri is alone and sad about the hen. You can comfort her, or tell her that it's over | `0xDA` set; Popuri's affection +2,000 or −1,000 | Played |
| 10 | 0x105 | The library; year 1; 10:00 to 17:59; Spring; not on Mon; `0xE3` clear | You meet Mary, who looks after the library and is writing a novel | Mary's affection +2,000 by your answer | Played |
| 11 | 0x106 | The street by the farm and the vineyard; coming from the farm; year 1; day 30; 9:00 to 18:59; Spring | Kai arrives in the village for the summer and introduces himself | Kai's friendship +10 | Played |
| 12 | 0x107 | The farm; year 1; day 2; Spring | The Mayor offers to show you around the village, and then Zack explains the shipping bin | — | Played |
| 13 | 0x108 | Nothing found starts it | Zack explains the shipping bin, as at the end of event 12 | — | Played |
| 15 | 0x10A | Leaving the house; 6:00 to 11:59; Summer or Winter; Popuri's affection 15,000 or more; day counter 14 not running; fewer than 10 chickens | Popuri brings you an egg to hatch | Popuri's affection +2,000 | Played |
| 16 | 0x10B | Leaving the house; 6:00 to 11:59; her chick has hatched, and is named Popuri | Popuri comes to see the chick from her egg, and finds that it has her name | Popuri's affection +2,000 | Played |
| 17 | 0x10C | Leaving the house; 6:00 to 11:59; her chick has hatched, and has another name | Popuri comes to see the chick from her egg, which you gave another name | Popuri's affection +3,000 | Played |
| 18 | 0x10D | Leaving the house; days 1 to 20; 6:00 to 11:59; Spring; Karen's affection 15,000 or more | Karen brings you moondrop seeds | Karen's affection +2,000; the seeds | Played |
| 19 | 0x10E | Leaving the house; 6:00 to 11:59; moondrop flowers in bloom | Karen comes to see the moondrop flowers in bloom | Karen's affection +2,000 | Played |
| 20 | 0x10F | Leaving the house; 14:00 to 16:59; Mary's affection 15,000 or more | Mary lends you a book, one of two that you choose from | The book | Played |
| 21 | 0x110 | The library; 10:00 to 17:59; not on Mon; you have Mary's book | You give Mary's book back and tell her what you thought of it | Mary's affection +2,000 for one of the two books | Played |
| 22 | 0x111 | The inn; 11:00 to 17:59; Ann's birthday; you have this year's invitation | Ann's birthday party at the inn, to which you have an invitation. She opens your present | Ann's affection +2,000, and then from −4,800 to +3,000 by the present, and by whether you gave it before | Played |
| 23 | 0x112 | The farm, at any moment; 12:00 to 12:59; Elli's affection 15,000 or more | Elli brings you a lunch that she cooked, which isn't good yet | You eat the dish; second-set day counter 0 starts | Played |
| 24 | 0x113 | The farm, at any moment; 12:00 to 12:59; second-set day counter 0 at 1 | Elli brings a second lunch, a little better | You eat the dish | Played |
| 25 | 0x114 | The farm, at any moment; 12:00 to 12:59; second-set day counter 0 at 2; after event 24 | Elli brings a third lunch, and this one is good | You eat the dish; Elli's affection +2,000 | Played |
| 26 | 0x115 | The hot spring; 6:00 to 12:59; not on Tue; sun; Karen's affection 5,000 or more | Karen, near the hot spring, asks what troubles you | Karen's affection +2,000 if it's the farm. If it's love, 2,000 goes to Barley's affection field, which nothing uses | Played |
| 27 | 0x116 | The street by the inn; coming from the inn; 11:00 to 23:59; Ann's affection 5,000 or more | Ann has run out of the inn after a quarrel with Doug, who wants her to marry | Ann's affection +2,000 by your answer | Played |
| 28 | 0x117 | The street by the supermarket; coming from the clinic; 9:00 to 18:59; not on Wed; Elli's affection 5,000 or more | Elli asks how the farm is | Elli's affection −2,000 if it's hard, or +2,000 if it's fun | Played |
| 29 | 0x118 | The Poultry Farm's yard; 10:00 to 18:59; not in Fall; not on Sun; Popuri's affection 5,000 or more; day counter 0 at 1 or more | Popuri is bored and dreams of leaving the village one day | Popuri's affection +2,000 if you like the idea, or −2,000 | Played |
| 30 | 0x119 | The library; coming from the street; 10:00 to 17:59; not on Mon; Mary's affection 5,000 or more | Mary asks whether you came to read | Mary's affection +2,000, or −2,000 if you say no twice | Played |
| 31 | 0x11A | The Poultry Farm's yard; coming from the shop; 10:00 to 18:59; Summer; not on Sun or Tue; sun; Popuri's affection below its limit | Rick quarrels with Kai, who has come to see Popuri | — | Played |
| 32 | 0x11B | The beach; days 10 to 19; 9:00 to 18:59; Summer; not on Sun; sun; after event 31; Popuri's affection below its limit | Popuri and Kai talk on the beach about the world outside the village | — | Played |
| 33 | 0x11C | The beach; year 2 or later; days 5 to 20; 9:00 to 18:59; Summer; Mon, Wed, Fri; sun; after event 32; Popuri's affection below its limit | Popuri and Kai quarrel, because he leaves each fall | — | Played |
| 34 | 0x11D | The beach; year 2 or later; days 5 to 25; 9:00 to 18:59; Summer; Tue, Thu, Sat; sun; after event 33; Popuri's affection below its limit | Kai apologizes to Popuri, and they make up | — | Played |
| 35 | 0x11E | Leaving the house; year 2 or later; day 1; 6:00 to 12:59; Fall; Kai's friendship 200 or more; after event 34; not after event 37; Popuri's affection below 50,000 | Popuri has left with Kai, and Rick asks whether you know where she went | If you tell him, `0xC9` set, Rick's friendship +40, and Kai's −100; day counters 2 and 48 start | Played |
| 37 | 0x120 | Queued by event 170 | Rick is looking for Popuri | — | Played |
| 38 | 0x121 | Leaving the house; day 2; 6:00 to 11:59; Fall; day counter 2 at 1; after event 35; `0xC9` set | Rick thanks you for telling him about Popuri | — | Played |
| 39 | 0x122 | On waking; the planned day of Popuri and Kai's wedding | Kai comes to invite you to his wedding with Popuri, today | Queues event 85 | Played |
| 40 | 0x123 | The church; days 6 to 30; 9:00 to 15:59; not in Summer; not on Sat; day counter 7 not running; not after event 46; Ann's affection below its limit; with Cliff there, unless event 151 is done | Ann finds Cliff at the church, where he spends his days, and asks him to come back to the inn | — | Played |
| 41 | 0x124 | The inn; leaving; days 6 to 30; 16:00 to 18:59; not in Summer; not on Sat; day counter 7 not running; after event 40; not after events 46 or 151; Ann's affection below its limit; with Cliff there, unless event 151 is done. Or: The inn; leaving; days 6 to 30; 11:00 to 12:59; not in Summer; Tue, Thu, Sat; day counter 7 not running; after events 40 and 151; not after event 46; Ann's affection below its limit; with Cliff there, unless event 151 is done | Ann gives Cliff a free lunch at the inn | — | Played |
| 42 | 0x125 | The inn; year 2 or later; days 6 to 30; 16:00 to 20:59; not in Summer; not on Sat; day counter 7 not running; after event 41; Ann's affection below its limit; `0xE6` set | Ann and Cliff talk about whether he'll stay in the village | — | Played |
| 43 | 0x126 | The street by the farm and the vineyard; year 2 or later; days 6 to 30; 10:00 to 15:59; not in Summer; Sun, Mon, Wed, Fri; day counter 7 not running; after event 42; Ann's affection below its limit | Ann brings Cliff a snack on the street, on Doug's orders | — | Played |
| 44 | 0x127 | The inn; leaving; year 3 or later; days 6 to 30; 8:00 to 12:59; not in Summer; Tue, Thu, Sat; day counter 7 not running; after event 43; Ann's affection below 60,000 | Doug asks Cliff to marry Ann | Plans their wedding | Played |
| 45 | 0x128 | On waking; the planned day; Ann's affection below 60,000 | Cliff invites you to his wedding with Ann, today | Queues event 89 | Played |
| 46 | 0x129 | The beach; year 1; day 30; Winter; `0xE6` clear | Cliff leaves the village for good, and Doug sees him off | — | Played |
| 47 | 0x12A | The church's yard; 6:00 to 12:59; sun; day counter 14 not running; Karen's affection below its limit | Karen and Rick remember their childhood at the church | — | Played |
| 48 | 0x12B | The Poultry Farm's yard; coming from the shop; 13:00 to 15:59; not on Tue; sun; day counter 14 not running; after event 47; Karen's affection below its limit | Karen and Rick quarrel about Popuri and Kai | — | Played |
| 49 | 0x12C | The Poultry Farm's yard; coming from the shop; year 2 or later; 10:00 to 18:59; not on Tue; sun; day counter 14 not running; after event 48; Karen's affection below its limit | Lillia asks Karen whether she's looking for Rick, and teases her | — | Played |
| 50 | 0x12D | The street by the supermarket; coming from the supermarket; year 2 or later; 16:00 to 21:59; sun; day counter 14 not running; after event 49; you're engaged to another, or Karen's affection below 40,000 in year 2, or below 60,000 later once Popuri is getting married | Karen waits outside the store at night, because her parents are arguing, and Rick finds her | — | Played |
| 51 | 0x12E | The Poultry Farm's yard; coming from the shop; year 3 or later; days 1 to 29; not in Summer; sun; day counter 14 not running; after event 50; Popuri is married to you, or to Kai while Karen's affection is below 60,000 | Rick has stopped working since Popuri left. Karen scolds him and helps with the Poultry Farm | Plans their wedding | Played |
| 53 | 0x130 | On waking; not after event 162; the planned day; Karen's affection below 60,000 | Rick invites you to his wedding with Karen, today | Queues event 87 | Played |
| 54 | 0x131 | On waking; after event 162; the planned day of Karen and Rick's wedding | As event 53, when you're married to Popuri | Sets the wife's affection to 16,000; queues event 90 | Played |
| 55 | 0x132 | The clinic; 13:00 to 18:59; not on Sun or Wed; Elli's affection below its limit | Elli and the Doctor talk about a baby who has left the clinic | — | Played |
| 56 | 0x133 | The clinic; 9:00 to 12:59; not on Wed; after event 55; Elli's affection below its limit | Elli has a cold and works anyway, and the Doctor's answer hurts her | — | Played |
| 57 | 0x134 | The beach; year 2 or later; not in Summer; sun; after event 56; Elli's affection below its limit | The Doctor thanks Elli for her help, and she's afraid that he means to leave | — | Played |
| 58 | 0x135 | The church; year 2 or later; 9:00 to 19:59; Wed; after event 57; Elli's affection below its limit | You overhear the Doctor in the confessional, telling Carter that he doubts himself and may leave to study | — | Played |
| 59 | 0x136 | The clinic; year 3 or later; 9:00 to 18:59; not on Sun or Wed; after event 58; Elli's affection below 60,000 | The Doctor thinks of going back to the city to study, and Elli says that she'll stay by his side | Plans their wedding | Played |
| 60 | 0x137 | On waking; the planned day; Elli's affection below 60,000 | The Doctor invites you to his wedding with Elli, today | Queues event 88 | Played |
| 61 | 0x138 | Rose Square; 13:00 to 21:59; not in Fall; Mon, Tue, Wed, Thu; sun; Mary's affection below its limit | Mary talks to Gray, who spends his time in Rose Square and not at the smithy | — | Played |
| 62 | 0x139 | The street by the library; coming from the library; 17:00 to 19:59; not in Fall; Sun, Fri, Sat; after event 61; Mary's affection below its limit | Gray gives back a book that Mary lent him | — | Played |
| 63 | 0x13A | The smithy; year 2 or later; not in Fall; not on Mon; after event 62; Mary's affection below its limit | Gray has burned himself at the smithy. Mary worries, and Saibara scolds him and then gives him ointment | — | Played |
| 64 | 0x13B | The library; year 2 or later; 14:00 to 15:59; not in Fall; not on Mon; after event 63; Mary's affection below its limit | Mary lets Gray read the novel that she's writing | — | Played |
| 65 | 0x13C | The library; year 3 or later; 14:00 to 15:59; not on Mon; after event 64; Mary's affection below 60,000 | Gray may do real work at last, and proposes to Mary | Plans their wedding | Played |
| 66 | 0x13D | On waking; the planned day; Mary's affection below 60,000 | Gray invites you to his wedding with Mary, today | Queues event 86 | Played |
| 67 | 0x13E, stays clear | The church; `0xC9` set; their wedding day | The party at the church after Popuri and Kai's wedding, when Kai holds a grudge because you told Rick where they were | `0xDB` set; if you stay, Kai's friendship rises to 200 when it's lower, and the guests gain friendship 20 or affection 1,000. If you don't, Carter's friendship −10 | Played |
| 68 | 0x13F, stays clear | The church; after event 37; their wedding day | The party at the church after Popuri and Kai's wedding | `0xDB` set; if you stay, Kai's friendship rises to 200 when it's lower, and the guests gain friendship 20 or affection 1,000. If you don't, Carter's friendship −10 | Played |
| 69 | 0x140, stays clear | The church; their wedding day | The party at the church after Ann and Cliff's wedding | `0xFA` set; if you stay, Cliff's friendship rises to 200 when it's lower, and the guests gain friendship 20 or affection 1,000. If you don't, Carter's friendship −10 | Played |
| 70 | 0x141, stays clear | The church; their wedding day | The party at the church after Karen and Rick's wedding | `0xDD` set; if you stay, Rick's friendship rises to 200 when it's lower, and the guests gain friendship 20 or affection 1,000. If you don't, Carter's friendship −10 | Played |
| 71 | 0x142, stays clear | The church; their wedding day | The party at the church after Elli and the Doctor's wedding | `0xDE` set; if you stay, the Doctor's friendship rises to 200 when it's lower, and the guests gain friendship 20 or affection 1,000. If you don't, Carter's friendship −10 | Played |
| 72 | 0x143, stays clear | The church; their wedding day | The party at the church after Mary and Gray's wedding | `0xDF` set; if you stay, Gray's friendship rises to 200 when it's lower, and the guests gain friendship 20 or affection 1,000. If you don't, Carter's friendship −10 | Played |
| 73 | 0x144 | Leaving the house; 6:00 to 11:59; day counter 8 not from 0 to 3; no horse; 200 tiles of grown grass | Barley sees your grown pasture and offers you a horse again | Barley's friendship +30 and the pony, or −30 | Played |
| 74 | 0x145 | On waking; years 1 and 2; days 1 to 27; Fall; Gray's friendship 100 or more; after event 61; the house at level 0, and no building under way | Gray has left the smithy, because Saibara won't let him make tools, and wants to stay with you | Day counter 5 starts | Played |
| 75 | 0x146 | Leaving the house; day counter 5 at 1 or more; after event 74 | Gray has weeded your fields | — | Played |
| 76 | 0x147 | On waking; no storm; after event 75 | Gray shows you a tool that he made, and Mary finds him on your farm | Day counter 5 starts again | Played |
| 77 | 0x148 | Rose Square; day counter 5 at 0; after event 76 | You overhear Mary and Gray in Rose Square, and Gray decides to go home | Gray's friendship +30 | Played |
| 78 | 0x149 | Leaving the house; 6:00 to 12:59; day counter 5 at 1 or more; after event 76; not after event 77 | Gray comes to thank you | Gray's friendship +20 | Played |
| 79 | 0x14A | The beach; Summer; Kai's friendship 120 or more; flag 0x73, the day after a storm | A letter from overseas has washed up on the beach. Kai swaps it for a love potion, or gives it to you, by your answer | Kai's friendship +30 if you may leave the village; the item | Played |
| 80 | 0x14B | Queued by event 164 | Karen, just married to you, asks what to call you | The wife's name for you | Played |
| 81 | 0x14C | Queued by event 163 | Ann, just married to you, asks what to call you | The wife's name for you | Played |
| 82 | 0x14D | Queued by event 165 | Elli, just married to you, asks what to call you | The wife's name for you | Played |
| 83 | 0x14E | Queued by event 166 | Mary, just married to you, asks what to call you | The wife's name for you | Played |
| 84 | 0x14F | Queued by event 162 | Popuri, just married to you, asks what to call you | The wife's name for you | Played |
| 85 | 0x150 | Queued by event 39 | The wedding of Popuri and Kai | — | Played |
| 86 | 0x151 | Queued by event 66 | The wedding of Mary and Gray | — | Played |
| 87 | 0x152 | Queued by event 53 | The wedding of Karen and Rick | — | Played |
| 88 | 0x153 | Queued by event 60 | The wedding of Elli and the Doctor | — | Played |
| 89 | 0x154 | Queued by event 45 | The wedding of Ann and Cliff | — | Played |
| 90 | 0x155 | Queued by event 54 | The wedding of Karen and Rick, when you're married to Popuri | — | Played |
| 95 | 0x15A, stays clear | The farm, at any moment; days 15 to 29; 6:00 to 12:59; Summer; day counter 6 at 30 or more; you have corn, in store or grown, or a grown dog | Kai asks to buy corn, and you name the price | 50 G or 100 G; at 200 G, he doesn't buy. Day counter 6 starts again | Played |
| 96 | 0x15B | Rose Square; year 1; days 1 to 26; 10:00 to 14:59; Winter; snow | Cliff, new in the village, collapses in the snow in Rose Square, and the villagers get him to the clinic | Friendship of Cliff +30, and of Doug, Carter, and the Doctor +20; Ann's affection +1,000; day counter 7 starts | Played |
| 97 | 0x15C, stays clear | The clinic; day counter 7 running | You visit Cliff at the clinic. You can give him back a photograph of his family | Cliff's friendship +20 | Played |
| 98 | 0x15D | On waking; day counter 7 running | The morning that ends Cliff's stay at the clinic | Day counter 7 ends, at 255; item 0x87 in your hand | Played |
| 99 | 0x15E, stays clear | On waking; the wife's requests at 1 | You wake up, and your wife is gone | — | Played |

## Events 100 to 209: the villagers' stories, the opening, and married life

| Event | Done flag | Starts | What it shows | What it changes | Basis |
| --- | --- | --- | --- | --- | --- |
| 100 | 0x15F | Leaving the house; years 1 and 2; days 2 to 27; 6:00 to 12:59; not in Spring; sun; May's friendship 100 or more; no rival wedding today | Barley tells you that May is missing | Day counter 8 starts | Played |
| 101 | 0x160 | The farm, at any moment; 13:00 to 15:59; day counter 8 at 0; not after event 103 | The Mayor asks whether you've heard about May | The Mayor's friendship −30 if you knew and weren't looking | Played |
| 102 | 0x161, stays clear | The Yodel Ranch; day counter 8 running; not after events 104 or 105 | Barley, waiting for May, tells you about her mother, Joanna | — | Played |
| 103 | 0x162 | Gotz's yard; day counter 8 running; not after events 104 or 105 | Gotz and the Mayor are searching for May | — | Played |
| 104 | 0x163 | The beach; 18:00 to 21:59; day counter 8 at 0 | You find May on the beach, where she misses her mother, and take her home | May's and Barley's friendship +30 | Played |
| 105 | 0x164 | The farm, at any moment; 6:00 to 11:59; day counter 8 at 1 or more; not after event 104 | Barley tells you that May has come home by herself | — | Played |
| 106 | 0x165, stays clear | Leaving the house; 12:00 to 14:59; sun; day counter 21 at 30 or more; 500 G; `0xE7` set; you have no fishing rod | Won offers you a fishing rod, and you can bargain | The rod and its price; day counter 21 starts again | Played |
| 107 | 0x166 | The mountain top; 18:00 to 4:59; Winter; `0xCA` set | The white flower of happiness, which blooms only on snowy days, stands on the mountain | Day counter 17 starts | Played |
| 110 | 0x169 | The inn; 17:00 to 23:59; Duke's friendship 130 or more | Duke, drunk at the inn, falls over, and you help him home to Manna | — | Played |
| 111 | 0x16A | The inn; year 1; 17:00 to 23:59; Summer; Kai's friendship 80 or less | Duke quarrels with Kai at the inn, and you can take a side or keep out | — | Played |
| 112 | 0x16B | The farm, at any moment; 6:00 to 12:59; Spring or Summer; the dog's hearts value 200 or more; day counter 8 not from 0 to 3; a grown dog | Barley asks to bring your dog together with his dog, Hana | The dog's hearts value +70, or −20 if you refuse; day counter 9 starts | Played |
| 114 | 0x16D | Leaving the house; 6:00 to 11:59; day counter 9 at 14 or more; May isn't missing | May tells you that Hana has had puppies, and your dog comes home | Day counter 10 starts | Played |
| 115 | 0x16E | The Yodel Ranch; day counter 10 at 7 or more; May isn't missing | Barley shows you the puppies, and asks you to find a home for one | Day counter 11 starts; the puppy's place is Barley's house | Played |
| 116 | 0x16F | A new game, from the code | The opening: the Mayor shows you your grandfather's old farm, and you remember the summer when your family's trip was called off and you were sent there | Queues event 117 | Played |
| 117 | 0x170 | Queued by event 116 | The opening: your grandfather welcomes you, and tells you to play with the village's children | Queues event 118 | Played |
| 118 | 0x171 | Queued by event 117 | The opening: you wander about the mountain; no text | Queues event 119 | Played |
| 119 | 0x172 | Queued by event 118 | The opening: you meet a girl who plays alone, like you, and tell her stories | Queues event 120 | Played |
| 120 | 0x173 | Queued by event 119 | The opening: at the end of the summer, you promise the girl that you'll come back | Queues event 121 | Played |
| 121 | 0x174 | Queued by event 120 | The opening: the Mayor gives you three years to restore the farm | — | Played |
| 123 | 0x176, stays clear | The harvest sprites' hut; 15:00 to 15:59; Spring; day counter 12 at 31 or more; all seven sprites are at home, and one has 80 hearts value | The harvest sprites have a tea party, and you can bring something to it | You drink item 0xFC, relaxation tea, or eat 0xE1, cake; day counter 12 starts, at 0, or at 30 if you leave | Played |
| 124 | 0x177, stays clear | The harvest sprites' hut; Spring; day counter 12 at 30 | You come to the harvest sprites after the tea party has ended | — | Played |
| 125 | 0x178, stays clear | The mountain top; day 5; Fall; day counter 44 at 1 or more; Ann isn't your wife | Doug remembers Ann's mother: it's the anniversary of her death | — | Played |
| 127 | 0x17A | Leaving the house; 12:00 to 14:59; 90 flowers in bloom | Anna admires your 90 flowers. You can let her take all that she wants, or one | A power berry, bit 7 of the event bits, and 50 of the flowers gone; or one flower gone, and Anna's friendship +10 | Played |
| 128 | 0x17B | The farm, at any moment; up to year 3; days 6 to 27; 6:00 to 17:59; not in Spring; Sun; the Mayor's friendship 100 or more; day counter 8 not from 0 to 3 | The Mayor asks you to take an apple pie from the inn to Ellen | `0xCB` set, the Mayor's friendship +20, and day counter 13 starts; −20 if you refuse | Played |
| 129 | 0x17C | The inn; at the counter; Sun; day counter 13 at 0; `0xCB` set | Doug gives you the pie to deliver | Doug's friendship +20; the pie | Played |
| 130 | 0x17D | Ellen's house; talk; Sun; day counter 13 at 0; after event 129; you have the pie | You bring Ellen the pie | The pie; Ellen's friendship +20; 300 G | Played |
| 131 | 0x17E | The farm, at any moment; 6:00 to 11:59; day counter 13 at 1 or more; after event 130 | The Mayor thanks you for delivering the pie | You eat item 0xE1, cake | Played |
| 132 | 0x17F | The farm, at any moment; 6:00 to 11:59; day counter 13 at 1 or more; after event 129; not after event 130 | The Mayor scolds you: you took the pie, but didn't deliver it | Friendship of Doug and the Mayor −30, and of Ellen −20 | Played |
| 133 | 0x180 | The farm, at any moment; 6:00 to 11:59; day counter 13 at 1 or more; not after event 129; `0xCB` set | The Mayor scolds you: you never fetched the pie | Friendship of the Mayor −30, and of Ellen −20 | Played |
| 135 | 0x182 | Nothing found starts it | An earlier form of event 304 | Kai's friendship +30 | Played |
| 136 | 0x183 | The farm, at any moment; year 2; days 25 to 30; 6:00 to 12:59; Summer; not after event 304; `0xE8` set | Kai is angry that you didn't come to the fireworks | Kai's friendship −20 | Played |
| 137 | 0x184 | The farm, at any moment; days 14 to 17; 6:00 to 11:59; Fall; Rick's friendship 80 or more; room for five chickens | Rick asks you to keep five chickens, because Lillia is ill | If you agree, `0xD1` set, the chickens, and chicken feed +50; if not, Rick's friendship −20. Day counter 14 starts | Played |
| 138 | 0x185 | Leaving the house; 6:00 to 11:59; day counter 14 at 4 or more; after event 137; `0xD1` set; each of the chickens has a hearts value of 50 or more | Rick takes the chickens back, and is glad that they're well | Day counter 14 ends, at 255 | Played |
| 139 | 0x186 | Leaving the house; 6:00 to 11:59; day counter 14 at 4 or more; after event 137 | Rick takes the chickens back, and is upset that they were neglected | Rick's friendship −30; day counter 14 ends | Played |
| 140 | 0x187 | The farm; year 1; day 14; 6:00 to 11:59; Fall | Duke invites you to pick grapes, starting tomorrow | `0xCD` set; Duke's friendship −20 if you refuse | Played |
| 146 | 0x18D | Nothing found starts it | An earlier form of event 148 | `0xCE` set | Played |
| 148 | 0x18F, stays clear | The vineyard; year 1; days 15 to 20; 10:00 to 16:59; Fall; day counter 28 not at 0; after event 140; not after event 152; `0xCD` set | You pick grapes at the vineyard until 17:00 and are paid by how many you pick. Cliff joins, if you told him about the work. On the 20th, Manna gives you wine | The pay; Duke's and Manna's friendship by the day; Cliff's +30; you drink item 0xA9 and eat 0x8F; flag 0x193 and Duke's friendship −20 if you're caught hiding grapes; on the last day, event 151's done flag, 0x192, if Cliff worked too | Played |
| 149 | 0x190, stays clear | The street by the farm and the vineyard; day counter 28 at 0 | Duke, on the street after 17:00, talks about the harvest, by the day | — | Played |
| 151 | 0x192 | On waking; year 1; days 20 to 30; Fall; `0xE6` set | The morning after the grape harvest, if you told Cliff about the work | Item 0x98 in your hand | Played |
| 153 | 0x194 | Leaving the house; days 6 to 25; 6:00 to 11:59; not in Fall; Ann's affection 50,000 or less; three grown chickens | Ann asks you to bring the inn three eggs a day | Ann's affection −1,000, whether you agree or not; if you agree, day counter 15 and second-set counter 1 start | Played |
| 154 | 0x195, stays clear | The inn; 11:00 to 16:59; second-set day counter 1 at 1 to 7; three eggs; day counter 1 isn't 0 | You bring the eggs to the inn, or tell Ann that you haven't any | 450 G; day value 0 counts the deliveries, and the seventh sets `0xCF`; Ann's affection +1,000 or −1,000 | Played |
| 155 | 0x196 | The farm, at any moment; 6:00 to 11:59; second-set day counter 1 at 8 or more; `0xCF` set | Ann thanks you for the eggs with a dish | Ann's affection +1,000; you eat item 0xC5, omelet | Played |
| 156 | 0x197 | The street by the farm and the vineyard; coming from the farm; year 5; days 6 to 9; Fall | The villagers offer their food to a man whom they take for the Gourmet, a famous critic, and he enjoys being taken for him | Second-set day counter 2 starts | Played |
| 157 | 0x198 | The street by the farm and the vineyard; leaving; 6:00 to 23:59; second-set day counter 2 at 0 | Duke gives the false Gourmet a taste of his wine | — | Played |
| 158 | 0x199 | The street by the farm and the vineyard; leaving; second-set day counter 2 at 1 | Wine has been stolen from the vineyard's cellar, and Harris looks into it | — | Played |
| 159 | 0x19A | The wine cellar; 21:00 to 5:59; Fall; second-set day counter 2 at 1; after event 158 | At night in the cellar, you catch the false Gourmet, whom Harris unmasks | — | Played |
| 160 | 0x19B | The farm, at any moment; 6:00 to 11:59; sun; May's friendship 100 or more; day counter 8 not from 0 to 3 | May is bored. Whichever way you take her, she ends up at the church, where she and Stu play house | — | Played |
| 161 | 0x19C | The church's yard; talk; 14:00 to 14:59; not on Mon; sun; May's friendship 200 or more; day counter 8 not from 0 to 3; after event 160 | May says that she'll marry you one day, and Stu is jealous | May's friendship +30 and Stu's −30, or the reverse, by your answer | Played |
| 162 | 0x19D | On waking; the day of your wedding | Your wedding with Popuri | The marriage; queues event 84 | Played |
| 163 | 0x19E | On waking; the day of your wedding | Your wedding with Ann | The marriage; queues event 81 | Played |
| 164 | 0x19F | On waking; the day of your wedding | Your wedding with Karen | The marriage; queues event 80 | Played |
| 165 | 0x1A0 | On waking; the day of your wedding | Your wedding with Elli | The marriage; queues event 82 | Played |
| 166 | 0x1A1 | On waking; the day of your wedding | Your wedding with Mary | The marriage; queues event 83 | Played |
| 167 | 0x1A2 | Gotz's yard; coming from the street; 10:00 to 15:59; snow | Gotz warns you that a blizzard is coming | Day counter 18 starts | Played |
| 168 | 0x1A3 | The lake; 10:00 to 17:59; day counter 18 at 0 | The blizzard catches you at the lake, and Gotz brings you to safety | Gotz's friendship +20 | Played |
| 169 | 0x1A4 | The farm, at any moment; year 2 or later; day 30; 6:00 to 11:59; Spring; day counter 2 isn't 89 | Kai is back for the summer and says hello | — | Played |
| 170 | 0x1A5 | The farm, at any moment; day 1; 6:00 to 11:59; Fall; day counter 48 isn't 0 | Kai says goodbye at the end of the summer. If his courtship of Popuri has reached event 34 and his friendship with you is below 200, she's gone too | Queues event 37 in that case; day counters 2 and 48 start | Played |
| 171 | 0x1A6 | Leaving the house; 6:00 to 11:59; day counter 19 at 1 or more | Louis finds that the bees on your farm are a rare species | Estate flag bit 22, honey's bonus | Played |
| 172 | 0x1A7, stays clear | On waking; no storm; day counter 8 not from 0 to 3; an animal died in the night | Carter holds a funeral for an animal of yours that died | After an illness, friendship −20 and affection −1,000 for everyone; clears the death | Played |
| 177 | 0x1AC | Leaving the house; 6:00 to 11:59; 50 fish in the pond | Greg sees your 50 fish and gives you a better rod | Greg's friendship +20; the fishing pole; flag 0x66 | Played |
| 178 | 0x1AD | The farm; all six fish marks; you come from the hot spring or the street | Greg congratulates you on catching all six kings of fish | Greg's friendship +30 | Played |
| 179 | 0x1AE | Leaving the house; 18:00 to 19:59; Harris's friendship 120 or more | Harris comes at night to tell you that he loves Aja, Duke and Manna's daughter, who lives in the city | `0xD0` set if you listen; Harris's friendship −20 if you don't | Played |
| 180 | 0x1AF, stays clear | The vineyard; not on Sat; after event 179; `0xD0` set; `0xD5` clear | You tell Manna about Harris and Aja | `0xD5` set; Manna's friendship +20; day counter 20 starts | Played |
| 181 | 0x1B0 | Leaving the house; day counter 20 at 1 or more | Harris takes back what he told you, and then Zack brings him a letter from Aja | Harris's friendship +30 | Played |
| 182 | 0x1B1, stays clear | The hot spring; an offering; 6:00 to 20:59; sun | The Harvest Goddess thanks you for an offering. On later visits, she gives you a power berry, or offers to help you with your sweetheart. On the way back, Gotz may ask for your lumber | Day value 1 counts the offerings; the power berry, and bit 8 of the event bits; 1,000 G for the lumber; can queue events 185 to 193 | Played |
| 185 | 0x1B4 | Queued by event 182 | On the way from the Harvest Goddess, you meet Popuri, who wants to bathe in the hot spring | Popuri's affection +2,000 in one of the two forms of the scene | Played |
| 187 | 0x1B6 | Queued by event 182 | On the way from the Harvest Goddess, you meet Ann, who wants to bathe in the hot spring | Ann's affection +2,000 in one of the two forms of the scene | Played |
| 189 | 0x1B8 | Queued by event 182 | On the way from the Harvest Goddess, you meet Elli, who wants to bathe in the hot spring | Elli's affection +2,000 in one of the two forms of the scene | Played |
| 191 | 0x1BA | Queued by event 182 | On the way from the Harvest Goddess, you meet Karen, who wants to bathe in the hot spring | Karen's affection +2,000 in one of the two forms of the scene | Played |
| 193 | 0x1BC | Queued by event 182 | On the way from the Harvest Goddess, you meet Mary, who wants to bathe in the hot spring | Mary's affection +2,000 in one of the two forms of the scene | Played |
| 197 | 0x1C0, stays clear | The lake; a cucumber thrown in; 11:00 to 4:59; `0xCC` clear | The Kappa comes out of the lake for your cucumbers, and at the end gives you a mystic berry to be left alone | `0xCC` set; the berry | Played |
| 198 | 0x1C1 | Leaving the house; year 1; day 3; 6:00 to 11:59; Spring | Harris warns you of a stranger, and Won, a traveling peddler, asks to rest at your farm | `0xCE` set when you talk to him as he rests | Played |
| 199 | 0x1C2 | The inn; year 2; 10:00 to 15:59; not in Fall; Doug's friendship 201 or more; day counter 8 not from 0 to 3 | Food disappears at the inn, and Harris questions everyone. The thief is a cat | Harris's friendship +10 | Played |
| 200 | 0x1C3 | Gotz's yard; year 3; 13:00 to 15:59; sun | Villagers have been attacked at night near Gotz's house, and Harris questions them. It was a monkey | Harris's friendship +10 | Played |
| 201 | 0x1C4 | The church's yard; year 4; 17:00 to 23:59; Winter; sun | Harris looks into a strange light at the church at night. It's the lantern of a harvest sprite who fears the dark | Harris's friendship +10 | Played |
| 202 | 0x1C5 | Nothing found starts it | Karen teaches you the New Year's dance, as in event 305 | Karen's affection +1,000 | Played |
| 203 | 0x1C6 | The supermarket; year 2 or later; 8:00 to 17:59; not on Sun or Tue | One of Jeff's pictures has been chosen, and he and Sasha hold a sale to celebrate | — | Played |
| 204 | 0x1C7 | The supermarket; year 2 or later; 8:00 to 17:59; not on Sun or Tue; after event 203 | Everyone takes the sale for the end of the store, and comes to pay their debts | — | Played |
| 205 | 0x1C8 | The inn; 19:00 to 21:59; after event 164; she isn't pregnant, and has no request | Your wife Karen has drunk too much at the inn, and Ann has you take her home | Karen's affection +3,000 | Played |
| 206 | 0x1C9 | The old cedar; 7:00 to 9:59; Spring; sun; after event 163; she has no request | Your wife Ann has fallen asleep on the mountain. You can wake her, or sleep too | Ann's friendship field +3,000, where the other wives' scenes add affection | Played |
| 207 | 0x1CA | On waking; 6:00 to 7:59; sun; after event 162; she has no request | Your wife Popuri has found a hurt bird, and you heal it | Popuri's affection +3,000; you eat item 0x99, rice ball | Played |
| 208 | 0x1CB | Leaving the house; at 6:00; Fall; sun; after event 165; she has no request | Stu brings crickets for you to give to your wife Elli, who hates insects | The crickets; Elli's affection −2,000 if you give them as yours, or +3,000 if you say that they're Stu's | Played |
| 209 | 0x1CC | The library; 9:00 to 18:59; Sun; after event 166; she has no request | Your wife Mary's novel has you as its hero | Mary's affection +3,000 | Played |

## Events 210 to 307: the family, peddlers, and deliveries

| Event | Done flag | Starts | What it shows | What it changes | Basis |
| --- | --- | --- | --- | --- | --- |
| 210 | 0x1CD, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 162; the day of the year that you married | Your wife Popuri cooks and asks what day it is: your wedding day | Popuri's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 211 | 0x1CE, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 163; the day of the year that you married | Your wife Ann cooks and asks what day it is: your wedding day | Ann's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 212 | 0x1CF, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 165; the day of the year that you married | Your wife Elli cooks and asks what day it is: your wedding day | Elli's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 213 | 0x1D0, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 164; the day of the year that you married | Your wife Karen cooks and asks what day it is: your wedding day | Karen's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 214 | 0x1D1, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 166; the day of the year that you married | Your wife Mary cooks and asks what day it is: your wedding day | Mary's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 215 | 0x1D2, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 162; the wife's birthday | Your wife Popuri cooks and asks what day it is: her birthday | Popuri's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 216 | 0x1D3, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 163; the wife's birthday | Your wife Ann cooks and asks what day it is: her birthday | Ann's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 217 | 0x1D4, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 165; the wife's birthday | Your wife Elli cooks and asks what day it is: her birthday | Elli's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 218 | 0x1D5, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 164; the wife's birthday | Your wife Karen cooks and asks what day it is: her birthday | Karen's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 219 | 0x1D6, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 166; the wife's birthday | Your wife Mary cooks and asks what day it is: her birthday | Mary's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 220 | 0x1D7, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 162; the child's birthday | Your wife Popuri cooks and asks what day it is: your child's birthday | Popuri's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 221 | 0x1D8, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 163; the child's birthday | Your wife Ann cooks and asks what day it is: your child's birthday | Ann's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 222 | 0x1D9, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 165; the child's birthday | Your wife Elli cooks and asks what day it is: your child's birthday | Elli's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 223 | 0x1DA, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 164; the child's birthday | Your wife Karen cooks and asks what day it is: your child's birthday | Karen's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 224 | 0x1DB, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 166; the child's birthday | Your wife Mary cooks and asks what day it is: your child's birthday | Mary's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 225 | 0x1DC, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 162; your birthday | Your wife Popuri cooks for your birthday, and asks what day it is | Popuri's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 226 | 0x1DD, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 163; your birthday | Your wife Ann cooks for your birthday, and asks what day it is | Ann's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 227 | 0x1DE, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 165; your birthday | Your wife Elli cooks for your birthday, and asks what day it is | Elli's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 228 | 0x1DF, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 164; your birthday | Your wife Karen cooks for your birthday, and asks what day it is | Karen's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 229 | 0x1E0, stays clear | The house; 11:00 to 17:59; day counter 22 at 1 or more; after event 166; your birthday | Your wife Mary cooks for your birthday, and asks what day it is | Mary's affection +3,000 for the right answer, or −3,000; day counter 22 starts again | Played |
| 230 | 0x1E1 | The clinic; after event 162; pregnancy days 1 to 7 | At the clinic, you learn that Popuri is pregnant | — | Played |
| 231 | 0x1E2 | The clinic; after event 163; pregnancy days 1 to 7 | At the clinic, you learn that Ann is pregnant | — | Played |
| 232 | 0x1E3 | The clinic; after event 165; pregnancy days 1 to 7 | At the clinic, you learn that Elli is pregnant | — | Played |
| 233 | 0x1E4 | The clinic; after event 164; pregnancy days 1 to 7 | At the clinic, you learn that Karen is pregnant | — | Played |
| 234 | 0x1E5 | The clinic; after event 166; pregnancy days 1 to 7 | At the clinic, you learn that Mary is pregnant | — | Played |
| 235 | 0x1E6 | On waking; after event 162; pregnancy days 60 or more, on nobody's birthday | Popuri has a baby boy, and you name him | The child | Played |
| 236 | 0x1E7 | On waking; after event 163; pregnancy days 60 or more, on nobody's birthday | Ann has a baby boy, and you name him | The child | Played |
| 237 | 0x1E8 | On waking; after event 165; pregnancy days 60 or more, on nobody's birthday | Elli has a baby boy, and you name him | The child | Played |
| 238 | 0x1E9 | On waking; after event 164; pregnancy days 60 or more, on nobody's birthday | Karen has a baby boy, and you name him | The child | Played |
| 239 | 0x1EA | On waking; after event 166; pregnancy days 60 or more, on nobody's birthday | Mary has a baby boy, and you name him | The child | Played |
| 240 | 0x1EB, stays clear | Lillia's house; after event 162; the wife's requests at 1 or 2 | Popuri has gone back to her family at the Poultry Farm. You fetch her home soon | Sets the wife's affection to 30,000 | Played |
| 241 | 0x1EC, stays clear | The inn's upstairs; after event 163; the wife's requests at 1 or 2 | Ann has gone back to her family at the inn. You fetch her home soon | Sets the wife's affection to 30,000 | Played |
| 242 | 0x1ED, stays clear | Ellen's house; after event 165; the wife's requests at 1 or 2 | Elli has gone back to her family at Ellen's house. You fetch her home soon | Sets the wife's affection to 30,000 | Played |
| 243 | 0x1EE, stays clear | Karen's house; after event 164; the wife's requests at 1 or 2 | Karen has gone back to her family at the supermarket. You fetch her home soon | Sets the wife's affection to 30,000 | Played |
| 244 | 0x1EF, stays clear | Mary's house; after event 166; the wife's requests at 1 or 2 | Mary has gone back to her family at her parents' house. You fetch her home soon | Sets the wife's affection to 30,000 | Played |
| 245 | 0x1F0, stays clear | Lillia's house; after event 162; the wife's requests at 3 or more | As event 240, but late: she has waited for you | Sets the wife's affection to 25,000 | Played |
| 246 | 0x1F1, stays clear | The inn's upstairs; after event 163; the wife's requests at 3 or more | As event 241, but late: she has waited for you | Sets the wife's affection to 25,000 | Played |
| 247 | 0x1F2, stays clear | Ellen's house; after event 165; the wife's requests at 3 or more | As event 242, but late: she has waited for you | Sets the wife's affection to 25,000 | Played |
| 248 | 0x1F3, stays clear | Karen's house; after event 164; the wife's requests at 3 or more | As event 243, but late: she has waited for you | Sets the wife's affection to 25,000 | Played |
| 249 | 0x1F4, stays clear | Mary's house; after event 166; the wife's requests at 3 or more | As event 244, but late: she has waited for you | Sets the wife's affection to 25,000 | Played |
| 250 | 0x1F5, stays clear | On waking; after event 162; 30 days ignored, without a child or a pregnancy | Popuri, whom you've ignored for 30 days, falls down and stays in bed for the rest of the day | — | Played |
| 251 | 0x1F6, stays clear | On waking; after event 163; 30 days ignored, without a child or a pregnancy | Ann, whom you've ignored for 30 days, falls down and stays in bed for the rest of the day | — | Played |
| 252 | 0x1F7, stays clear | On waking; after event 165; 30 days ignored, without a child or a pregnancy | Elli, whom you've ignored for 30 days, falls down and stays in bed for the rest of the day | — | Played |
| 253 | 0x1F8, stays clear | On waking; after event 164; 30 days ignored, without a child or a pregnancy | Karen, whom you've ignored for 30 days, falls down and stays in bed for the rest of the day | — | Played |
| 254 | 0x1F9, stays clear | On waking; after event 166; 30 days ignored, without a child or a pregnancy | Mary, whom you've ignored for 30 days, falls down and stays in bed for the rest of the day | — | Played |
| 255 | 0x1FA | On waking; after event 235; the child's growth days at 10 or more | The baby has a fever. You watch over him, or take him to the clinic with Popuri | Popuri's affection −2,000 if you wait, or +2,000 if you go at once | Played |
| 256 | 0x1FB | On waking; after event 236; the child's growth days at 10 or more | The baby has a fever. You watch over him, or take him to the clinic with Ann | Ann's affection −2,000 if you wait, or +2,000 if you go at once | Played |
| 257 | 0x1FC | On waking; after event 237; the child's growth days at 10 or more | The baby has a fever. You watch over him, or take him to the clinic with Elli | Elli's affection −2,000 if you wait, or +2,000 if you go at once | Played |
| 258 | 0x1FD | On waking; after event 238; the child's growth days at 10 or more | The baby has a fever. You watch over him, or take him to the clinic with Karen | Karen's affection −2,000 if you wait, or +2,000 if you go at once | Played |
| 259 | 0x1FE | On waking; after event 239; the child's growth days at 10 or more | The baby has a fever. You watch over him, or take him to the clinic with Mary | Mary's affection −2,000 if you wait, or +2,000 if you go at once | Played |
| 268 | 0x207, stays clear | Leaving the house; 6:00 to 11:59; day counter 11 at 1 or more; the puppy is still at Barley's or nowhere; day counter 23 isn't 0 | Barley comes about the puppy that has no home yet, and in the end tells you that Gotz has taken it | `0xD6` set the first time; day counter 23 starts; at the end, day counter 11 stops, and the puppy's place becomes Gotz's house | Played |
| 269 | 0x208 | Nothing found starts it | An earlier form of event 347 | Queues event 270 | Played |
| 270 | 0x209 | Queued by event 269 | An earlier form of event 348 | Queues event 271 | Played |
| 271 | 0x20A | Queued by event 270 | An earlier form of event 349 | Queues event 272 | Played |
| 272 | 0x20B | Queued by event 271 | An earlier form of event 350 | — | Played |
| 273 | 0x20C | Nothing found starts it | Not an event: the data repeats another script's bytes | — | Not an event |
| 274 | 0x20D | Nothing found starts it | As event 273 | — | Not an event |
| 275 | 0x20E | Nothing found starts it | As event 273 | — | Played |
| 277 | 0x210 | Leaving the house; 6:00 to 11:59; a flower in bloom | Bees, drawn by your flowers, settle in the farm's tree | Estate flag bit 10, the beehive | Played |
| 279 | 0x212, stays clear | The old cedar; the ax strikes; 11:00 to 4:59 | The old cedar speaks when you strike it with the ax, the first time. If you go on, Gotz chases you off. If you spare it, it thanks you with a power berry | `0xD7` set; the berry, and bit 9 of the event bits, if you spare it; after that, a strike queues event 301 | Played |
| 281 | 0x214 | Nothing found starts it | An earlier form of event 301 | −10 G; fatigue 100; flag 0x49 | Played |
| 282 | 0x215 | Rose Square; year 1; day 3; Spring; `0xCE` set | Harris looks for the stranger in Rose Square, and Won turns up once he has left | `0xD8` set when you talk to Won | Played |
| 283 | 0x216 | Gotz's yard; year 1; day 3; Spring; `0xD8` set | Harris catches Won, looks in his bag, and finds only things to sell | Harris's friendship +20 | Played |
| 284 | 0x217, stays clear | Leaving the house; sun; day counter 24 at 120 or more; `0xCE` clear; 500 G | Won sells a rare apple, SUGDW | −500 G and the apple; day counter 24 starts again | Played |
| 285 | 0x218 | Leaving the house; sun; 30,000 G; a girl's affection 50,000 or more; estate flag bit 21 clear | Won sells a Blue Feather | −30,000 G and the feather; estate flag bit 21 | Played |
| 286 | 0x219, stays clear | Leaving the house; sun; day counter 16 at 3 or more; 100 G; a grown dog without a ball | Won sells a ball for your dog | −100 G and the ball | Played |
| 287 | 0x21A, stays clear | Leaving the house; sun; day counter 25 at 30 or more; 5,000 G; the house at level 2; day value 2 below 4 | Won sells a flower vase | −5,000 G, the vase, and day value 2; day counter 25 starts again | Played |
| 288 | 0x21B, stays clear | Leaving the house; day 15; 6:00 to 11:59; Spring; sun; day counter 26 not at 0 | The Mayor asks for three of an ingredient for the Cooking Festival, by the 21st | `0xD9` set if you agree; if not, `0xD9` clear and everyone's friendship −20 and affection −1,000; day counter 26 starts | Played |
| 289 | 0x21C, stays clear | The Mayor's house; talk; days 15 to 21; Spring; day counter 26 at 0 to 6; `0xD9` set; you have three of the year's ingredient | You bring the Mayor the ingredients | `0xD9` cleared; the items | Played |
| 290 | 0x21D | Leaving the house; 6:00 to 11:59; Tue, Wed, Thu, Fri; flag 0x67 | Zack delivers the knife that you ordered by phone | The knife; flag 0x67 cleared | Played |
| 291 | 0x21E | Leaving the house; 6:00 to 11:59; Tue, Wed, Thu, Fri; flag 0x68 | Zack delivers the frying pan that you ordered by phone | The frying pan; flag 0x68 cleared | Played |
| 292 | 0x21F | Leaving the house; 6:00 to 11:59; Tue, Wed, Thu, Fri; flag 0x69 | Zack delivers the pot that you ordered by phone | The pot; flag 0x69 cleared | Played |
| 293 | 0x220 | Leaving the house; 6:00 to 11:59; Tue, Wed, Thu, Fri; flag 0x6A | Zack delivers the mixer that you ordered by phone | The mixer; flag 0x6A cleared | Played |
| 294 | 0x221 | Leaving the house; 6:00 to 11:59; Tue, Wed, Thu, Fri; flag 0x6B | Zack delivers the whisk that you ordered by phone | The whisk; flag 0x6B cleared | Played |
| 295 | 0x222 | Leaving the house; 6:00 to 11:59; Tue, Wed, Thu, Fri; flag 0x6C | Zack delivers the rolling pin that you ordered by phone | The rolling pin; flag 0x6C cleared | Played |
| 296 | 0x223 | Leaving the house; 6:00 to 11:59; Tue, Wed, Thu, Fri; flag 0x6D | Zack delivers the oven that you ordered by phone | The oven; flag 0x6D cleared | Played |
| 297 | 0x224 | Leaving the house; 6:00 to 11:59; Tue, Wed, Thu, Fri; flag 0x6E | Zack delivers the seasoning set that you ordered by phone | The seasoning set; flag 0x6E cleared | Played |
| 298 | 0x225 | Leaving the house; 6:00 to 11:59; Tue, Wed, Thu, Fri; flag 0x6F | Zack delivers the power berry that you ordered by phone | The berry, and flag 0x6F cleared | Played |
| 299 | 0x226, stays clear | On waking; no storm; an animal waits for its name | You name each animal that was born or hatched in the night | The animals' names | Played |
| 300 | 0x227, stays clear | You hold the Blue Feather out to someone | You show someone a Blue Feather. A girl whose heart is full accepts, and the others answer in their own way | Plans your wedding | Played |
| 301 | 0x228 | The collapse at fatigue 100, from the code. Or: queued by event 279 | You wake up at the clinic after you collapsed, and the Doctor makes you rest for the day | −10 G; fatigue 100; flag 0x49 | Played |
| 302 | 0x229, stays clear | The Yodel Ranch or Rose Square or the beach; 6:00 to 9:59; the day of that place's festival | The Mayor tells you that a festival is being set up, and to come back at 10:00 | — | Played |
| 303 | 0x22A, stays clear | On waking; the wife's requests aren't 0; a festival day, but not Spring 8 | Your wife, who had left you, comes home for the festival | Sets the wife's affection to 16,000 and her requests to 0; you eat item 0xE2, food fiasco | Played |
| 304 | 0x22B | Rose Square; year 2; day 24; 18:00 to 20:59; Summer; `0xE8` set | Kai meets you in Rose Square before the fireworks. Rick wants him away from Popuri, and you and Kai watch from the mountain | Kai's friendship +30 | Played |
| 305 | 0x22C | The farm, at any moment; year 2; day 1; 12:00 to 14:59; Spring; sun | Karen teaches you the New Year's dance | Karen's affection +1,000 | Played |
| 306 | 0x22D | On waking; year 2 or later; `0xE6` clear | The first morning after the year changes, if you never told Cliff about the grape harvest | Event 46's done flag, 0x129, set; item 0xE2 in your hand | Played |
| 307 | 0x22E | On waking; day counter 14 at 4 or more; after event 137; `0xD1` clear | The morning after the days that Rick's chickens would have stayed, if you refused them | Event 139's done flag, 0x186, set; day counter 14 ends; item 0xD1 in your hand | Played |

## Events 347 to 450: the ending, talks, and festivals

| Event | Done flag | Starts | What it shows | What it changes | Basis |
| --- | --- | --- | --- | --- | --- |
| 347 | 0x256 | On waking; year 4; day 1; Spring | The Mayor comes with the village's verdict after three years: he asks you to come along, or names the condition that you failed, and asks you to leave | The [ending's route](save-layout.md#family-and-ending); queues event 348 | Played |
| 348 | 0x257 | Queued by event 347 | The gathering in Rose Square, where the villagers speak | Queues event 349 | Played |
| 349 | 0x258 | Queued by event 348 | The way up the mountain | Queues event 350 | Played |
| 350 | 0x259 | Queued by event 349 | The last scene, before the staff roll | Flag 0x9D for a moment | Played |
| 351 | 0x25A, stays clear | Talk | Any talk with Jeff, a present, and the reaction to what you hold | Friendship by the present | Played |
| 352 | 0x25B, stays clear | Talk | Any talk with Sasha, a present, and the reaction to what you hold | Friendship by the present; `0xE9` set with a recipe | Played |
| 353 | 0x25C, stays clear | Talk | Any talk with Karen, a present, and the reaction to what you hold | Affection by the present; day counter 35 starts with a present on Spring 14; day counter 40 and day value 5, for the partner at the Goddess Festival | Played |
| 354 | 0x25D, stays clear | Talk | Any talk with Saibara, a present, and the reaction to what you hold; he also takes and hands over the smithy's orders | Friendship by the present; `0xEA` set with a recipe; the finished order | Played |
| 355 | 0x25E, stays clear | Talk | Any talk with Gray, a present, and the reaction to what you hold | Friendship by the present | Played |
| 356 | 0x25F, stays clear | Talk | Any talk with Doug, a present, and the reaction to what you hold | Friendship by the present; `0xEB` set with a recipe | Played |
| 357 | 0x260, stays clear | Talk | Any talk with Ann, a present, and the reaction to what you hold | Affection by the present; day counter 36 starts with a present on Spring 14; day counter 40 and day value 5, for the partner at the Goddess Festival | Played |
| 358 | 0x261, stays clear | Talk | Any talk with the Doctor, a present, and the reaction to what you hold | Friendship by the present; `0xEC` set with a recipe | Played |
| 359 | 0x262, stays clear | Talk | Any talk with Elli, a present, and the reaction to what you hold | Affection by the present; day counter 37 starts with a present on Spring 14; day counter 40 and day value 5, for the partner at the Goddess Festival | Played |
| 360 | 0x263, stays clear | Talk | Any talk with Carter, a present, and the reaction to what you hold | Friendship by the present; `0xED` set with a recipe | Played |
| 361 | 0x264, stays clear | Talk | Any talk with Cliff, a present, and the reaction to what you hold; from Fall 14 to 17 of the first year, you can tell him about the grape harvest | Friendship by the present; `0xE6` set if you tell him | Played |
| 362 | 0x265, stays clear | Talk | Any talk with Basil, a present, and the reaction to what you hold; in winter, he also speaks of the flower of happiness | Friendship by the present; `0xEE` set with a recipe; event 109's done flag, 0x168 | Played |
| 363 | 0x266, stays clear | Talk | Any talk with Anna, a present, and the reaction to what you hold | Friendship by the present | Played |
| 364 | 0x267, stays clear | Talk | Any talk with Mary, a present, and the reaction to what you hold | Affection by the present; day counter 38 starts with a present on Spring 14; day counter 40 and day value 5, for the partner at the Goddess Festival | Played |
| 365 | 0x268, stays clear | Talk | Any talk with Barley, a present, and the reaction to what you hold | Friendship by the present; `0xEF` set with a recipe | Played |
| 366 | 0x269, stays clear | Talk | Any talk with May, a present, and the reaction to what you hold | Friendship by the present | Played |
| 367 | 0x26A, stays clear | Talk | Any talk with the Mayor, a present, and the reaction to what you hold | Friendship by the present | Played |
| 368 | 0x26B, stays clear | Talk | Any talk with Lillia, a present, and the reaction to what you hold | Friendship by the present; `0xF0` set with a recipe | Played |
| 369 | 0x26C, stays clear | Talk | Any talk with Rick, a present, and the reaction to what you hold | Friendship by the present | Played |
| 370 | 0x26D, stays clear | Talk | Any talk with Popuri, a present, and the reaction to what you hold | Affection by the present; day counter 39 starts with a present on Spring 14; day counter 40 and day value 5, for the partner at the Goddess Festival | Played |
| 371 | 0x26E, stays clear | Talk | Any talk with Duke, a present, and the reaction to what you hold | Friendship by the present | Played |
| 372 | 0x26F, stays clear | Talk | Any talk with Manna, a present, and the reaction to what you hold | Friendship by the present; `0xF1` set with a recipe | Played |
| 373 | 0x270, stays clear | Talk | Any talk with Ellen, a present, and the reaction to what you hold; in winter, she also speaks of the flower of happiness, and later asks to hear about it | Friendship by the present; `0xF2` set with a recipe; event 108's done flag, 0x167; `0xCA` set | Played |
| 374 | 0x271, stays clear | Talk | Any talk with Gotz, a present, and the reaction to what you hold; he can also take Hana's puppy | Friendship by the present; `0xF3` set with a recipe; the puppy's place | Played |
| 375 | 0x272, stays clear | Talk | Any talk with Kai, a present, and the reaction to what you hold; in the second summer, up to the 23rd, he asks you to the fireworks | Friendship by the present; `0xF4` set with a recipe; `0xE8` set if you accept | Played |
| 376 | 0x273, stays clear | Talk | Any talk with Zack, a present, and the reaction to what you hold | Friendship by the present; `0xF5` set with a recipe | Played |
| 378 | 0x275, stays clear | Talk | Any talk with Harris, a present, and the reaction to what you hold; he can also take Hana's puppy | Friendship by the present; `0xF7` set with a recipe; the puppy's place | Played |
| 379 | 0x276, stays clear | Talk | Any talk with Kano, a present, and the reaction to what you hold | Friendship by the present | Played |
| 380 | 0x277, stays clear | Talk; after event 164 | Any talk with Karen as your wife | Affection by the present | Played |
| 381 | 0x278, stays clear | Talk | Any talk with Louis, a present, and the reaction to what you hold | Friendship by the present; `0xF8` set with a recipe | Played |
| 382 | 0x279, stays clear | Talk | Any talk with Greg, a present, and the reaction to what you hold; he can also offer you a rod | Friendship by the present; `0xF9` set with a recipe; `0xE7` set and the rod | Played |
| 383 | 0x27A, stays clear | Talk; she has married another | Any talk with Karen once she has married another | Affection by the present | Played |
| 384 | 0x27B, stays clear | Talk | Any talk with Stu, a present, and the reaction to what you hold; he can also take Hana's puppy | Friendship by the present; the puppy's place | Played |
| 385 | 0x27C, stays clear | Talk; after event 163 | Any talk with Ann as your wife | Affection by the present | Played |
| 386 | 0x27D, stays clear | Talk | Any talk with your child, a present, and the reaction to what you hold | Friendship by the present | Played |
| 387 | 0x27E, stays clear | Talk; she has married another | Any talk with Ann once she has married another | Affection by the present | Played |
| 388 | 0x27F, stays clear | Talk; after event 165 | Any talk with Elli as your wife | Affection by the present | Played |
| 389 | 0x280, stays clear | Talk; she has married another | Any talk with Elli once she has married another | Affection by the present | Played |
| 396 | 0x287, stays clear | Talk; after event 166 | Any talk with Mary as your wife | Affection by the present | Played |
| 397 | 0x288, stays clear | Talk; she has married another | Any talk with Mary once she has married another | Affection by the present | Played |
| 398 | 0x289, stays clear | Talk; after event 162 | Any talk with Popuri as your wife | Affection by the present | Played |
| 399 | 0x28A, stays clear | Talk; she has married another | Any talk with Popuri once she has married another | Affection by the present | Played |
| 400 | 0x28B, stays clear | Talk | Any talk with Won, a present, and the reaction to what you hold | Friendship by the present | Played |
| 401 | 0x28C, stays clear | The inn; year 2 or later; day 1; 18:00 to 23:59; Spring | New Year's Festival at the inn: a party with drinks | Everyone there gains friendship 5 | Played |
| 402 | 0x28D, stays clear | Rose Square; year 2 or later; day 1; 18:00 to 23:59; Spring | New Year's dance in Rose Square: you can ask a girl to dance | Everyone there gains friendship 5 or affection 500 | Played |
| 403 | 0x28E, stays clear | The farm; day 8; 6:00 to 16:59; Spring; day counter 40 at 1 to 2 | The girl that you're to escort to the Goddess Festival comes for you | Day counter 40, set to 2 and 3; day value 5; queues event 404 | Played |
| 404 | 0x28F, stays clear | Rose Square; day 8; 10:00 to 17:59; Spring | The Spring Goddess Festival: the girls dance | Everyone there gains friendship 5 or affection 500; one step takes 1,000 from Sasha's affection field, which nothing uses; queues the walk with your partner, 405 to 409 | Played |
| 405 | 0x290 | Queued by event 404 | After the Goddess Festival, Popuri asks you to the beach | Popuri's affection +3,000 if you go, or +1,000 | Played |
| 406 | 0x291 | Queued by event 404 | After the Goddess Festival, Ann asks you to the hot spring | Ann's affection +3,000 if you go, or +1,000 | Played |
| 407 | 0x292 | Queued by event 404 | After the Goddess Festival, Elli asks you to the lake | Elli's affection +3,000 if you go, or +1,000 | Played |
| 408 | 0x293 | Queued by event 404 | After the Goddess Festival, Karen asks you for a drink | Karen's affection +3,000 if you go, or +1,000 | Played |
| 409 | 0x294 | Queued by event 404 | After the Goddess Festival, Mary asks you to the flowers on the mountain | Mary's affection +3,000 if you go, or +1,000 | Played |
| 410 | 0x295, stays clear | Leaving the house; day 17; Spring; day counter 27 not at 0; you have a grown horse | The Mayor asks whether your horse will race tomorrow | Day counter 46 starts if you enter it; day counter 27 starts | Played |
| 411 | 0x296, stays clear | Rose Square; day 18; 10:00 to 17:59; Spring | The Horse Race of Spring 18, with bets and medals | Everyone there gains friendship 5 or affection 500; day counter 46 tracks the races; queues event 443 | Played |
| 412 | 0x297, stays clear | Leaving the house; day 21; Spring; day counter 27 not at 0 | The Mayor invites you to the Cooking Festival tomorrow | Day counter 27 starts | Played |
| 413 | 0x298, stays clear | Rose Square; year 1; day 22; 10:00 to 17:59; Spring | The Cooking Festival of the first year: the Gourmet tastes the dishes and picks one | Everyone there gains friendship 5 or affection 500 | Played |
| 414 | 0x299, stays clear | The beach; day 1; 10:00 to 17:59; Summer | Opening Day at the beach: a swimming race that you can join | Everyone there gains friendship 5 or affection 500; queues event 448 | Played |
| 415 | 0x29A, stays clear | Leaving the house; day 6; Summer; day counter 27 not at 0 | Rick asks whether a hen of yours will fight tomorrow | Day counter 27 starts | Played |
| 416 | 0x29B, stays clear | Rose Square; day 7; 10:00 to 17:59; Summer | The Chicken Festival: hens fight until one is left | Everyone there gains friendship 5; queues itself for the result | Played |
| 417 | 0x29C, stays clear | Rose Square; day 12; 10:00 to 17:59; Summer | The Tomato Festival: you join a team and throw tomatoes | Everyone there gains friendship 5 or affection 500; queues event 449 | Played |
| 418 | 0x29D, stays clear | Leaving the house; day 19; Summer; day counter 27 not at 0 | Barley asks whether a cow of yours will compete tomorrow | Day counter 27 starts | Played |
| 419 | 0x29E, stays clear | The Yodel Ranch; day 20; 10:00 to 17:59; Summer | The Cow Festival at the Yodel Ranch: a judge picks the best cow | Everyone there gains friendship 5 or affection 500 | Played |
| 420 | 0x29F, stays clear | The beach; day 24; 18:00 to 20:59; Summer | The fireworks at the beach: you can watch with a girl | Everyone there gains friendship 5 or affection 500 | Played |
| 421 | 0x2A0, stays clear | Leaving the house; day 2; Fall; day counter 27 not at 0 | Carter asks you to play the ocarina at the Music Festival tomorrow | Day counter 45 starts if you agree; day counter 27 starts | Played |
| 422 | 0x2A1, stays clear | The church; day 3; 18:00 to 17:59; Fall | The Music Festival at the church | Everyone there gains friendship 5 or affection 500 | Played |
| 423 | 0x2A2, stays clear | Leaving the house; day 8; Fall; day counter 27 not at 0 | The Mayor invites you to the Harvest Festival tomorrow | Day counter 27 starts | Played |
| 424 | 0x2A3, stays clear | Rose Square; day 9; 10:00 to 17:59; Fall | The Harvest Festival: everyone puts something in one pot, and eats together | Everyone there gains friendship 5 or affection 500; the item that you give | Played |
| 425 | 0x2A4, stays clear | The mountain top; day 13; 18:00 to 23:59; Fall | Moon viewing on the mountain with the girl who comes, or with your wife | You eat item 0xF6, moon dumplings | Played |
| 426 | 0x2A5, stays clear | Leaving the house; day 20; Fall; day counter 27 not at 0 | Barley asks whether a sheep of yours will compete tomorrow | Day counter 27 starts | Played |
| 427 | 0x2A6, stays clear | The Yodel Ranch; day 21; 10:00 to 17:59; Fall | The Sheep Festival at the Yodel Ranch: a judge picks the best sheep | Everyone there gains friendship 5 or affection 500 | Played |
| 428 | 0x2A7, stays clear | Leaving the house; day 9; Winter; day counter 27 not at 0; a grown dog | Zack asks whether your dog will race tomorrow | Day counter 43 starts if you enter it; day counter 27 starts | Played |
| 429 | 0x2A8, stays clear | Rose Square; day 10; 10:00 to 17:59; Winter | The Dog Race of Winter 10, with bets | Everyone there gains friendship 5 or affection 500; queues itself for the result | Played |
| 430 | 0x2A9, stays clear | The farm, at any moment; day 14; at 6:00; Winter; Popuri's affection 10,000 or more | Winter Thanksgiving: Popuri brings you chocolate, or a cake at affection 30,000 | The present; day counter 34 starts | Played |
| 431 | 0x2AA, stays clear | On waking; day 14; Winter; you're married | Winter Thanksgiving: your wife gives you chocolate | The present | Played |
| 432 | 0x2AB, stays clear | The Poultry Farm's shop; day 24; 18:00 to 23:59; Winter; Popuri's affection 10,000 or more | The Star Night Festival with Popuri, Lillia, and Rick | — | Played |
| 433 | 0x2AC, stays clear | Mary's house; day 24; 18:00 to 23:59; Winter; Mary's affection 10,000 or more | The Star Night Festival with Mary, Basil, and Anna | — | Played |
| 434 | 0x2AD, stays clear | The supermarket; day 24; 18:00 to 23:59; Winter; Karen's affection 10,000 or more | The Star Night Festival with Karen, Jeff, and Sasha | — | Played |
| 435 | 0x2AE, stays clear | Ellen's house; day 24; 18:00 to 23:59; Winter; Elli's affection 10,000 or more | The Star Night Festival with Elli, Ellen, and Stu | — | Played |
| 436 | 0x2AF, stays clear | The inn; day 24; 18:00 to 23:59; Winter; Ann's affection 10,000 or more | The Star Night Festival with Ann and Doug | — | Played |
| 437 | 0x2B0, stays clear | The house; day 24; 18:00 to 23:59; Winter; the wife hasn't left; you're married | The Star Night Festival at home with your wife and child | Day counter 47 starts | Played |
| 438 | 0x2B1, stays clear | The mountain top; day 30; 24:00 to 5:59; Winter | The first sunrise of the year on the mountain, with those who climbed it | Everyone there gains friendship 5 or affection 500; flag 0x08 cleared | Played |
| 439 | 0x2B2, stays clear | The farm, at any moment; day 14; at 8:00; Winter; Ann's affection 10,000 or more | Winter Thanksgiving: Ann brings you chocolate, or a cake at affection 30,000 | The present; day counter 31 starts | Played |
| 440 | 0x2B3, stays clear | The farm, at any moment; day 14; at 10:00; Winter; Elli's affection 10,000 or more | Winter Thanksgiving: Elli brings you chocolate, or a cake at affection 30,000 | The present; day counter 32 starts | Played |
| 441 | 0x2B4, stays clear | The farm, at any moment; day 14; at 13:00; Winter; Karen's affection 10,000 or more | Winter Thanksgiving: Karen brings you chocolate, or a cake at affection 30,000 | The present; day counter 30 starts | Played |
| 442 | 0x2B5, stays clear | The farm, at any moment; day 14; at 15:00; Winter; Mary's affection 10,000 or more | Winter Thanksgiving: Mary brings you chocolate, or a cake at affection 30,000 | The present; day counter 33 starts | Played |
| 443 | 0x2B6 | Queued by event 411 | After the horse race: the prize, a picture, and the medals' exchange | The Mayor's friendship +5; the medals | Played |
| 444 | 0x2B7, stays clear | Rose Square; year 2; day 22; 10:00 to 17:59; Spring | The Cooking Festival of the second year: the Gourmet tastes the dishes and picks one | Everyone there gains friendship 5 or affection 500 | Played |
| 445 | 0x2B8, stays clear | Rose Square; year 3; day 22; 10:00 to 17:59; Spring | The Cooking Festival of the third year: the Gourmet tastes the dishes and picks one | Everyone there gains friendship 5 or affection 500 | Played |
| 446 | 0x2B9, stays clear | Rose Square; year 4; day 22; 10:00 to 17:59; Spring | The Cooking Festival of the fourth year: the Gourmet tastes the dishes and picks one | Everyone there gains friendship 5 or affection 500 | Played |
| 447 | 0x2BA, stays clear | Rose Square; year 5 or later; day 22; 10:00 to 17:59; Spring | The Cooking Festival of the fifth and later years: the Gourmet tastes the dishes and picks one | Everyone there gains friendship 5 or affection 500 | Played |
| 448 | 0x2BB | Queued by event 414 | After the swimming race: the results | For the winner, a power berry and bit 5 of the event bits the first time, and 100 lumber later; everyone there gains friendship 5 or affection 500 | Played |
| 449 | 0x2BC | Queued by event 417 | After the tomato fight: the winning team | Everyone there gains friendship 5 or affection 500 | Played |
| 450 | 0x2BD, stays clear | Leaving the house; day 17; Spring; day counter 27 not at 0 | The Mayor invites you to the Horse Race tomorrow, when you have no horse to enter | Day counter 27 starts | Played |

## Events without a scene

These scripts hold only two steps that end them at once, so nothing can be seen: 14, 36, 91 to 94, 108, 109, 113, 126, 134, 141 to 145, 150, 152, 183, 184, 186, 188, 190, 192, 194 to 196, 260, 262 to 264, 278, 280, 308 to 346, 377, 390 to 395. Their done flags stay clear, except 0x167 and 0x168, of events 108 and 109, which the talks with Ellen and Basil set as marks.

The script table holds no script for these numbers: 0, 52, 122, 147, 173 to 176, 261, 265 to 267, 276.
