# Events: Harvest Moon: Back to Nature

This page lists the game's 451 events, numbered 0 to 450, and says when each starts, what it shows, and what it changes. Event `n` has the done flag 0xFB + `n` among the save's [event flags](save-layout.md#event-flags), so the page gives the flags 0xFB to 0x2BD their meanings. The [story flags](#story-flags) come first. The page gives away the whole story.

The North American and Japanese releases hold the same event scripts ([E083](evidence-log.md#e083-play-the-remaining-moments-on-the-japanese-release)), so the page serves both. [E084](evidence-log.md#e084-play-every-event-and-read-what-it-shows) says how it was made, and [`disc-data`](../../docs/tooling.md) prints any event's script from your disc.

Read the tables this way:

- **Done flag:** the flag that the game sets when the event starts. A set flag keeps the event from starting again. "Stays clear" marks an event whose triggers all start it without setting the flag, so that it can play again.
- **Starts:** what the disc's trigger tables ask for. Separate conditions are joined by semicolons, and all must hold. A place on its own means that you enter it. "Leaving the house" means from the house onto the farm. "On waking" is the morning, in the house. An event without a trigger is queued by another event, or started by the game's code. Year 1 is stored as 0.
- **What it shows:** the scene, in this project's words.
- **What it changes:** the parts of the save that the script writes, by the names that [the write-up](save-layout.md) uses. Affection is a girl's or your wife's, and friendship everyone else's. "Day counter `n`" is a byte of the first bank of [day counters](save-layout.md#day-counters), "second-set day counter `n`" of the second, and "day value `n`" one of the values that follow them. A counter that starts goes to 0, and grows by 1 a night.
- **Basis:** *Played* means that the event ran in the game and showed its script's messages, or set its flag. *Read* means that the row comes only from the script. In a played event, only the branch that the farmer's answers led to was seen. The other branches come from the script.

Some conditions need more words than the tables have room for:

- **"Affection below its limit",** in the rival couples' events: you aren't courting that girl, and her affection is below 20,000 in year 1, 40,000 in year 2, and 60,000 later. Ann's limit in year 1 is 30,000, and Popuri's from year 3 is 50,000.
- **"Below its limit" with "sun", "rain", or "snow":** today's weather.
- **"The planned day":** the day of a rival wedding. The event that says "plans their wedding" stores its date, in the [weddings' records](save-layout.md#weather-options-and-weddings).
- **"The day after a storm":** event flag 0x73.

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

Nothing in the scripts, the triggers, or the code names 0xD2 to 0xD4, 0xDC, 0xE5, or 0xF6.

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
| 23 | 0x112 | The farm, at any moment; 12:00 to 12:59; Elli's affection 15,000 or more | Elli brings you a lunch that she cooked, which isn't good yet | The dish; second-set day counter 0 starts | Played |
| 24 | 0x113 | The farm, at any moment; 12:00 to 12:59; second-set day counter 0 at 1 | Elli brings a second lunch, a little better | The dish | Played |
| 25 | 0x114 | The farm, at any moment; 12:00 to 12:59; second-set day counter 0 at 2; after event 24 | Elli brings a third lunch, and this one is good | The dish; Elli's affection +2,000 | Played |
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
| 38 | 0x121 | Leaving the house; day 2; 6:00 to 11:59; Fall; day counter 2 at 1; after event 35; `0xC9` set | Rick thanks you for telling him about Popuri | — | Read |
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
| 98 | 0x15D | On waking; day counter 7 running | The morning that ends Cliff's stay at the clinic | Day counter 7 ends, at 255; item 0x87 | Played |
| 99 | 0x15E, stays clear | On waking; the wife's requests at 1 | You wake up, and your wife is gone | — | Played |
