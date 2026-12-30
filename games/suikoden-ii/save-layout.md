# Save layout: Suikoden II

Last updated: 2026-12-30. This page describes the layout of one Suikoden II save, from the North American release, SLUS-00958. No other release has been tested; see [Versions](README.md#versions).

The Kaitai Struct spec [`suikoden_ii_save.ksy`](suikoden_ii_save.ksy) describes the same layout for tools. It counts every byte of the save as verified, as [`spec-coverage`](../../docs/tooling.md) shows. That includes the 7,728 unused bytes at the end. A verified byte can still hold a flag whose meaning was only read from the scripts or the code: see [Event flags](event-flags.md).

Each field has one of the statuses that [How fields are verified](../../README.md#how-fields-are-verified) defines, and cites the [evidence log](evidence-log.md) entries behind it. A field without an entry comes from the [save hacking guide](README.md#published-offsets) only. Numbers of more than one byte are little-endian.

## Read a save

To read or change a save:

1. Extract the save from the memory card with [`extract-save`](../../docs/tooling-saves.md#extract-a-save-from-a-memory-card). Its filename is `BASLUS-00958GS2-1` for the first file, and the last character runs to `F` for the fifteenth ([E002](evidence-log.md#e002-make-the-first-save), [E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)).
1. Read each field at its save offset.
1. To change a field, write the new value. The save has no checksum and no second copy ([E004](evidence-log.md#e004-load-seven-edited-saves)).

## Save file

One save takes two memory card blocks, 16,384 bytes ([E002](evidence-log.md#e002-make-the-first-save)). From 0x280 to 0x21CF it is an unchanged copy of RAM from 0x800690AE ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)), so an address in that range is 0x80068E2E plus the save offset.

The load menu reads the fields from 0x200 to 0x224. Loading takes the values from the state instead, so change both ([E004](evidence-log.md#e004-load-seven-edited-saves)).

| Save offset | Size | Field | Meaning | Status |
| --- | --- | --- | --- | --- |
| 0x0 | 0x80 | `title_frame` | The title frame of the memory card format: "SC", 0x13 for three icon frames, and 2 for the block count. The title reads SUIKODEN2, the file's number, the hero's level, and the play time, in full-width characters. The palette is at 0x60. The game writes it and ignores it when it loads ([E002](evidence-log.md#e002-make-the-first-save), [E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x80 | 0x180 | `icons` | Three icon frames. The game writes another set, with its own palette, when the characters 0x30 and 0x4B to 0x4E are recruited. It ignores them when it loads ([E007](evidence-log.md#e007-read-the-code-that-uses-the-open-blocks), [E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x200 | 0x9 | `menu_name` | The hero's name in the load menu only, coded as `hero_name` is ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x209 | 0x1 | `menu_level` | The hero's level in the load menu only ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x20a | 0x1 | `menu_zone` | A copy of `zone`. With `menu_area`, it picks the area's name in the load menu ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x20b | 0x1 | `menu_area` | A copy of `area` ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x20c | 0x6 | `menu_party` | The characters in the load menu, 0 for an empty place ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x212 | 0x2 | `menu_convoy` | A copy of convoy. The load menu doesn't show it ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E025](evidence-log.md#e025-test-the-convoy-the-music-and-the-rumors)). | Verified |
| 0x214 | 0x2 | `unused_214` | Not used ([E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x216 | 0x2 | `menu_hours` | The play time in the load menu ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x218 | 0x2 | `menu_minutes` | See `menu_hours` ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x21a | 0x2 | `menu_seconds` | See `menu_hours` ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x21c | 0x9 | `menu_mcdohl_name` | The name of Suikoden's hero, for a party in the load menu only ([E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x225 | 0x5b | `leftover_225` | Means nothing: the game never writes it, so it holds what the memory held before ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x280 | 0x1a | `unused_280` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x29a | 0x2c | `war_units` | The unit of each person in army battles, from 0, or -1 for none. The first 16 bytes stay 0. The other 28, from 0x2AA, start with Shu, Apple, and Klaus. The game fills empty ones ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses), [E029](evidence-log.md#e029-arrange-the-armys-units)). | Verified |
| 0x2c6 | 0x100 | `character_flags` | Two bytes for each character ID from 0. In the second byte, the low half is the kind of person, and 0x60 the size: 0x60 takes two places in the party. See [Flags](#flags) ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses), [E024](evidence-log.md#e024-test-the-characters-flags-their-temper-in-battle-and-the-count-of-defeats)). | Verified |
| 0x3c6 | 0x5fa | `character_data` | What stays the same for each fighter, by character ID from 0 ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses)). | See the section |
| 0x9c0 | 0x80 | `friendship` | One signed number for each character ID from 0. It grows when a stone is used on the character ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses)). | Verified |
| 0xa40 | 0x24 | `unused_a40` | Not used. The character record of ID 0, which stands for no one ([E025](evidence-log.md#e025-test-the-convoy-the-music-and-the-rumors)). | Verified |
| 0xa64 | 0xbac | `characters` | The record of each character ID from 1 ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E004](evidence-log.md#e004-load-seven-edited-saves), [E005](evidence-log.md#e005-load-an-edited-character-record)). | See the section |
| 0x1610 | 0x26 | `unused_1610` | Not used. The record of character ID 84 would be here, but no one has that ID ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1636 | 0x1 | `party_locks` | One bit for each place of the party, from the low bit: the member can't be taken out ([E014](evidence-log.md#e014-test-the-recruitment-bits-and-let-characters-join-the-party)). | Verified |
| 0x1637 | 0x6 | `party` | The character IDs in the party, 0 for an empty place ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x163d | 0x2 | `convoy` | The character IDs in the convoy. The Formation page doesn't show them ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game), [E025](evidence-log.md#e025-test-the-convoy-the-music-and-the-rumors)). | Verified |
| 0x163f | 0x3 | `unused_163f` | Not used ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | Verified |
| 0x1642 | 0x20 | `party_pointers` | A RAM address for each filled place of the party and the convoy, or 0. The game sets them again when it loads a save ([E004](evidence-log.md#e004-load-seven-edited-saves), [E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game), [E025](evidence-log.md#e025-test-the-convoy-the-music-and-the-rumors)). | Verified |
| 0x1662 | 0x6 | `ailments` | One byte for each of the six members in battle: 0x01 one balloon, 0x02 two balloons, 0x04 poison, and 0x08 healing after a bath ([E019](evidence-log.md#e019-set-the-partys-ailments)). | Verified |
| 0x1668 | 0xc | `poison_steps` | The steps until each member's poison ends ([E019](evidence-log.md#e019-set-the-partys-ailments)). | Verified |
| 0x1674 | 0xc | `healing_seconds` | The seconds until each member's healing after a bath ends ([E019](evidence-log.md#e019-set-the-partys-ailments)). | Verified |
| 0x1680 | 0x3c | `bag` | The party's items. The game sorts them ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x16bc | 0xa | `special_items` | The IDs of the special items, 0 for none ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x16c6 | 0x4 | `unused_16c6` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x16ca | 0x4 | `money` | Money, in potch ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x16ce | 0x1 | `event_number` | The event that changes the prices of trade goods now, or 0. Some scripts test it, too ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | Verified |
| 0x16cf | 0x1 | `unused_16cf` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x16d0 | 0x2 | `event_start` | The minutes of play when the event started ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | Verified |
| 0x16d2 | 0x2 | `event_check` | The minutes of play when the game last checked for a new event ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | Verified |
| 0x16d4 | 0xc6 | `item_shops` | The rare finds of the item shops ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | See the section |
| 0x179a | 0x54 | `armor_shops` | The rare finds of the armor shops ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | See the section |
| 0x17ee | 0x66 | `rune_shops` | The rare finds of the rune shops ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | See the section |
| 0x1854 | 0x16c | `trading_posts` | The goods of the trading posts ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | See the section |
| 0x19c0 | 0x4c | `rumors` | What each person who sells rumors told last ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | See the section |
| 0x1a0c | 0x1 | `restart_music` | 1 to start the music again when a program of the castle ends. Eleven programs set it, and the main program clears it ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list), [E025](evidence-log.md#e025-test-the-convoy-the-music-and-the-rumors)). | Verified |
| 0x1a0d | 0x5 | `unused_1a0d` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1a12 | 0x9 | `hero_name` | The hero's name ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1a1b | 0x9 | `other_name` | A 9-byte name that messages can show. The game never asks for it, and no readable message uses it ([E012](evidence-log.md#e012-show-every-name-and-letter-in-a-message), [E026](evidence-log.md#e026-run-away-set-the-party-and-the-money-aside-and-open-the-last-two-name-windows)). | Verified |
| 0x1a24 | 0x72 | `long_names` | Six 19-byte names that messages can show: the hero's, Nanami's, and Flik's in Greenhill, and three that the game never asks for ([E012](evidence-log.md#e012-show-every-name-and-letter-in-a-message), [E026](evidence-log.md#e026-run-away-set-the-party-and-the-money-aside-and-open-the-last-two-name-windows)). See Names. | See the section |
| 0x1a96 | 0x9 | `mcdohl_name` | The name of Suikoden's hero ([E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x1a9f | 0x9 | `castle_name` | The name of the castle ([E012](evidence-log.md#e012-show-every-name-and-letter-in-a-message)). | Verified |
| 0x1aa8 | 0x9 | `old_castle_name` | The name of the castle in Suikoden ([E012](evidence-log.md#e012-show-every-name-and-letter-in-a-message)). | Verified |
| 0x1ab1 | 0x9 | `army_name` | The name of the army ([E012](evidence-log.md#e012-show-every-name-and-letter-in-a-message)). | Verified |
| 0x1aba | 0x1 | `unused_1aba` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1abb | 0x8 | `saved_party` | The party and convoy before the player had to pick others ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses), [E026](evidence-log.md#e026-run-away-set-the-party-and-the-money-aside-and-open-the-last-two-name-windows)). | Verified |
| 0x1ac3 | 0x3 | `unused_1ac3` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1ac6 | 0x4 | `message_number` | A number that messages show. After the inn's messages it held the price, 210 for three people and 280 for four ([E007](evidence-log.md#e007-read-the-code-that-uses-the-open-blocks), [E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x1aca | 0x1 | `castle_level` | The castle's size, 0 to 4. It grows when the hero enters the hall with 32, 63, and 101 recruited characters, if the story allows it. The bath's looks and the restaurant's menu depend on it ([E015](evidence-log.md#e015-take-baths-build-the-statue-and-load-the-unused-items), [E016](evidence-log.md#e016-raise-the-castles-level-and-let-its-people-move)). | Verified |
| 0x1acb | 0x1 | `unused_1acb` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1acc | 0x1 | `people_minute` | The minutes of play when the castle's people last moved. They move again after more than 5 minutes ([E016](evidence-log.md#e016-raise-the-castles-level-and-let-its-people-move)). | Verified |
| 0x1acd | 0x1 | `unused_1acd` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1ace | 0x2 | `people_hour` | The hours of play when the castle's people last moved ([E016](evidence-log.md#e016-raise-the-castles-level-and-let-its-people-move)). | Verified |
| 0x1ad0 | 0x1d | `people_places` | Random bits that pick the place where each person in the castle stands ([E016](evidence-log.md#e016-raise-the-castles-level-and-let-its-people-move)). | Verified |
| 0x1aed | 0x1 | `unused_1aed` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1aee | 0x4 | `farm_shown` | The plants and animals that the farm shows: 3 bits for each kind from the low bit, but 4 for the seventh ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1af2 | 0x12 | `unused_1af2` | Not used. A new game puts 1 at 0x1AFA and 0x1AFD ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1b04 | 0x2 | `letters_hour` | The hours of play when letters last came to the suggestion box ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1b06 | 0x2 | `letters_minute` | The minutes of play when letters last came. New ones can come after 10 minutes ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1b08 | 0x4 | `unused_1b08` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1b0c | 0x3d | `investigations` | The detective's results, 4 bits for each character ID from 0, the high half first: the low three bits count the results, and 0x08 marks a case that runs ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1b49 | 0x4 | `unused_1b49` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1b4d | 0x1 | `case_character` | The ID of the character that the detective investigates, or 0. Timer 11 holds the time, and he returns after 600 seconds ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1b4e | 0x1 | `unused_1b4e` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1b4f | 0x78 | `storehouse` | The items in the castle's storehouse ([E013](evidence-log.md#e013-open-the-castles-programs-from-edited-saves)). | See the section |
| 0x1bc7 | 0x10 | `bath_items` | The items that decorate the castle's bath, four for each side ([E013](evidence-log.md#e013-open-the-castles-programs-from-edited-saves)). | See the section |
| 0x1bd7 | 0x10 | `other_items` | Eight places for items that nothing in the game fills. An area loads their data along with the bag's ([E015](evidence-log.md#e015-take-baths-build-the-statue-and-load-the-unused-items)). | See the section |
| 0x1be7 | 0x1 | `unused_1be7` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1be8 | 0x2 | `bath_style` | The bath's look in the low three bits: 0 barrels, 1 wood, 2 marble, 3 plants. Bit 0x08 makes a fifth look available ([E013](evidence-log.md#e013-open-the-castles-programs-from-edited-saves), [E015](evidence-log.md#e015-take-baths-build-the-statue-and-load-the-unused-items)). | Verified |
| 0x1bea | 0x2 | `bath_count` | How many baths the hero took since four looks are available, up to 255. At 21, bit 0x08 of bath_style is set ([E015](evidence-log.md#e015-take-baths-build-the-statue-and-load-the-unused-items)). | Verified |
| 0x1bec | 0x7 | `restaurant_menu` | The dishes on the restaurant's menu: 6 times the recipe, plus the seasoning, plus 1, or 0 for an empty place ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1bf3 | 0x1 | `unused_1bf3` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1bf4 | 0x2 | `restaurant_hour` | The hours of play at the last visit to the restaurant ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1bf6 | 0x2 | `restaurant_minute` | The minutes of play at the last visit to the restaurant ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1bf8 | 0x5 | `recipes` | One bit for each recipe that the cook knows, from the low bit ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1bfd | 0xc | `ingredients` | The numbers of the 12 ingredients, in the order of the cook's window: four plants, four from animals, and four from fishing ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1c09 | 0x1 | `unused_1c09` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1c0a | 0x2 | `books` | The castle library's books: bit N - 1 for Old Book, volume N, from 1 to 12 ([E013](evidence-log.md#e013-open-the-castles-programs-from-edited-saves)). | Verified |
| 0x1c0c | 0x2 | `statue_plans` | Plans for the Guardian Deity, one bit for each: head, then body, in the first byte, and legs, then tail, in the second, from the low bits ([E013](evidence-log.md#e013-open-the-castles-programs-from-edited-saves)). | Verified |
| 0x1c0e | 0x1 | `statue_parts` | The built statue's plans, two bits each from the top: head, body, legs, and tail ([E015](evidence-log.md#e015-take-baths-build-the-statue-and-load-the-unused-items)). | Verified |
| 0x1c0f | 0x1 | `statue_built` | 1 when the statue is built ([E015](evidence-log.md#e015-take-baths-build-the-statue-and-load-the-unused-items)). | Verified |
| 0x1c10 | 0x1 | `zone` | The zone, from 0 to 10, or 12 for the world map. See Places ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c11 | 0x1 | `escape_zone` | The zone where an escape from a dungeon leads. The game sets the escape's place when the hero enters one ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c12 | 0x1 | `area` | The area within the zone ([E004](evidence-log.md#e004-load-seven-edited-saves), [E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c13 | 0x1 | `escape_area` | The area where an escape leads ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c14 | 0x2 | `unused_1c14` | Not used ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | Verified |
| 0x1c16 | 0x1 | `screen` | The screen within the area ([E004](evidence-log.md#e004-load-seven-edited-saves), [E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c17 | 0x1 | `escape_screen` | The screen where an escape leads ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c18 | 0x2 | `position_x` | The hero's position from left to right, in pixels ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c1a | 0x2 | `position_y` | The hero's position from top to bottom, in pixels ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c1c | 0x1 | `area_slot` | Which address the area's file is loaded at: 0 for 0x8010DC50, 1 for 0x8015DC50, and 2 on the world map. Each area's file fits one address, and the wrong value stops the game ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits), [E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings), [E011](evidence-log.md#e011-win-a-battle)). | Verified |
| 0x1c1d | 0x1 | `unused_1c1d` | Not used ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | Verified |
| 0x1c1e | 0x2 | `escape_blocked` | Bit 0 forbids an escape. No use of the other bits was found ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c20 | 0x2 | `escape_x` | The position from left to right where an escape leads, in units of 8 pixels ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c22 | 0x2 | `escape_y` | The position from top to bottom where an escape leads, in units of 8 pixels ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c24 | 0x2 | `hours` | The play time ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c26 | 0x2 | `minutes` | See `hours` ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c28 | 0x2 | `seconds` | See `hours` ([E002](evidence-log.md#e002-make-the-first-save), [E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). | Verified |
| 0x1c2a | 0x1 | `message_speed` | The Settings page's message speed: 0 fast, 1 normal, and 2 slow by its place on the page ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c2b | 0x1 | `window_frame` | Which window set draws the frames of the menus, 0 for the first ([E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x1c2c | 0x1 | `unused_1c2c` | Not used ([E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x1c2d | 0x1 | `window_color` | The color of the windows. 0 is black and 3 is green ([E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x1c2e | 0x1 | `window_opaque` | 1 when the Settings page says "Not Transparent" ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings), [E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x1c2f | 0x1 | `sound_set` | The sound of the menus: 0 for the first, and 1 to 7 for those that the bits of 0x20F7 unlock ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1c30 | 0x1 | `mono` | 1 for mono, 0 for stereo ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c31 | 0x1 | `music_volume` | The music's volume, up to 7 ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c32 | 0x1 | `effect_volume` | The sound effects' volume, up to 7 ([E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). | Verified |
| 0x1c33 | 0x1 | `card_slot` | The memory card slot chosen last in the save menu, 0 or 1, where the menu opens ([E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game), [E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1c34 | 0x1 | `unused_1c34` | Not used ([E010](evidence-log.md#e010-load-junk-in-the-frames-window-sets-and-save-in-the-game)). | Verified |
| 0x1c35 | 0x1 | `file_index` | The game sets it to the place of the loaded file in the list, from 0 ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x1c36 | 0x2 | `unused_1c36` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1c38 | 0x1 | `music` | The song that plays in place of the area's, or 255. Loading a save sets 255 ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses), [E025](evidence-log.md#e025-test-the-convoy-the-music-and-the-rumors)). | Verified |
| 0x1c39 | 0x1 | `unused_1c39` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1c3a | 0x68 | `average_prices` | The average price that the party paid for the trade good with the ID N, or 0 when the party has none ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | Verified |
| 0x1ca2 | 0x2a0 | `trade_prices` | The prices of the 14 trading posts, 24 for each, in the post's own order of goods ([E018](evidence-log.md#e018-buy-rare-finds-trade-and-set-the-running-event)). | Verified |
| 0x1f42 | 0x50 | `timers` | The 20 timers that scripts and programs start. Timer 11 is the detective's. The seconds of timer 9, at 0x1F68, hold the profit from trade instead ([E027](evidence-log.md#e027-test-what-the-guides-count-trade-profit-and-the-hours-of-clives-quest), [E016](evidence-log.md#e016-raise-the-castles-level-and-let-its-people-move), [E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | See the section |
| 0x1f92 | 0x1 | `imported_recruits` | How many characters the imported Suikoden save had recruited, or 0 ([E021](evidence-log.md#e021-import-a-save-of-suikoden-into-a-new-game)). | Verified |
| 0x1f93 | 0x1 | `escapes` | How often the party ran away from a battle, up to 99. Stallion wants 50 ([E026](evidence-log.md#e026-run-away-set-the-party-and-the-money-aside-and-open-the-last-two-name-windows)). | Verified |
| 0x1f94 | 0x2 | `unused_1f94` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1f96 | 0x4 | `saved_money` | The money that was put aside for a time ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses), [E026](evidence-log.md#e026-run-away-set-the-party-and-the-money-aside-and-open-the-last-two-name-windows)). | Verified |
| 0x1f9a | 0x1 | `star_tenman` | The character of the star Tenman: the first of 0x31, 0x32, and 0x48 to join, or 0 ([E014](evidence-log.md#e014-test-the-recruitment-bits-and-let-characters-join-the-party)). | Verified |
| 0x1f9b | 0x1 | `star_tentai` | The character of the star Tentai: the second of the three to join, or 0 ([E014](evidence-log.md#e014-test-the-recruitment-bits-and-let-characters-join-the-party)). | Verified |
| 0x1f9c | 0x1 | `seasonings` | The cook's seasonings, one bit each: none, sugar, salt, soy sauce, mayonnaise, and red pepper ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1f9d | 0x1 | `seeds_found` | One bit for each seed or animal of the farm that an enemy dropped. An enemy drops each only once ([E026](evidence-log.md#e026-run-away-set-the-party-and-the-money-aside-and-open-the-last-two-name-windows)). | Verified |
| 0x1f9e | 0x4 | `unused_1f9e` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1fa2 | 0x2 | `enemy_hp` | Luca's HP, which each of the three battles in VD07 leaves for the next ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses), [E028](evidence-log.md#e028-fight-the-three-battles-that-share-one-enemys-hp)). | Verified |
| 0x1fa4 | 0x2 | `loaded_hours` | The load menu's hours, which the game copies here when it loads ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1fa6 | 0x2 | `loaded_minutes` | The load menu's minutes, which the game copies here when it loads ([E004](evidence-log.md#e004-load-seven-edited-saves), [E007](evidence-log.md#e007-read-the-code-that-uses-the-open-blocks)). | Verified |
| 0x1fa8 | 0x20 | `letters_sent` | How many letters each character put in the suggestion box, up to 3: 2 bits for each character ID from 0, from the low bits ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1fc8 | 0x10 | `fish_records` | The fishing records of salmon, whitefish, squid, stonefish, shellfish, blowfish, boot, and shrimp ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | See the section |
| 0x1fd8 | 0x2 | `mole_record` | The best score in the mole game's Ultimate Mode ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games)). | Verified |
| 0x1fda | 0x2 | `mole_prizes` | Prizes won in the mole game: 2 bits for each of the first three modes, and the high byte for Ultimate Mode ([E017](evidence-log.md#e017-open-the-restaurant-the-suggestion-box-the-detective-and-the-two-games), [E026](evidence-log.md#e026-run-away-set-the-party-and-the-money-aside-and-open-the-last-two-name-windows)). | Verified |
| 0x1fdc | 0x7 | `unused_1fdc` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x1fe3 | 0x7a | `recruitment` | One byte for each character ID, from 1. See Recruitment and event flags ([E013](evidence-log.md#e013-open-the-castles-programs-from-edited-saves), [E014](evidence-log.md#e014-test-the-recruitment-bits-and-let-characters-join-the-party)). | Verified |
| 0x205d | 0x5 | `unused_205d` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x2062 | 0x30 | `town_flags` | One byte for each town: 0x80 when the party has been there, and 0x40 to keep it off Viki's list. See Places ([E013](evidence-log.md#e013-open-the-castles-programs-from-edited-saves), [E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x2092 | 0x17 | `unused_2092` | Not used. Town numbers 0x30 to 0x46 would be here, but no area has one ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). | Verified |
| 0x20a9 | 0x100 | `event_flags` | Flags of the story and the talks, one bit each. Flag byte N of the scripts is at 0x20A9 + N ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E030](evidence-log.md#e030-read-the-event-scripts-and-run-the-events)). The last byte, 0x21A8, carries signals between messages and scripts instead ([E033](evidence-log.md#e033-read-the-branches-of-the-scripts-and-run-the-events-again)). | Verified |
| 0x21a9 | 0x8 | `unused_21a9` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list), [E030](evidence-log.md#e030-read-the-event-scripts-and-run-the-events)). | Verified |
| 0x21b1 | 0x1b | `chest_flags` | A second list of flags, most of them for opened chests, one bit each. Byte N is at 0x21B1 + N ([E030](evidence-log.md#e030-read-the-event-scripts-and-run-the-events)). | Verified |
| 0x21cc | 0x4 | `unused_21cc` | Not used ([E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list), [E030](evidence-log.md#e030-read-the-event-scripts-and-run-the-events)). | Verified |
| 0x21d0 | 0x1e30 | `leftover_21d0` | Means nothing: the game wrote no state here, and ignored other values ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram), [E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |

## Character records

The record of the character with ID N is at 0xA40 + 0x24 * N. IDs run from 1, the hero, to 83. The [guide](README.md#published-offsets) lists them. The experiments met 0x01 the hero, 0x02 Flik, 0x0B Georg, 0x16 Tuta, 0x1C Gengen, and 0x50 Jowy ([E004](evidence-log.md#e004-load-seven-edited-saves)).

| Offset in the record | Size | Field | Meaning | Status |
| --- | --- | --- | --- | --- |
| 0x0 | 0x2 | `level` | Level ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x2 | 0x2 | `exp` | Experience ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x4 | 0x2 | `hp` | HP ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x6 | 0x2 | `max_hp` | Maximum HP ([E004](evidence-log.md#e004-load-seven-edited-saves)). | Verified |
| 0x8 | 0x4 | `mp` | MP of each level, 1 to 4: what is left in the high 4 bits, and the maximum in the low 4 ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0xc | 0x1 | `strength` | STR ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0xd | 0x1 | `magic` | MAGIC ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0xe | 0x1 | `protection` | PROT ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0xf | 0x1 | `magic_defense` | M DEF ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x10 | 0x1 | `technique` | TECH ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x11 | 0x1 | `speed` | SPEED. The status page showed 29 for 26, with the edited equipment ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x12 | 0x1 | `luck` | LUCK ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x13 | 0x1 | `weapon_level` | The weapon's level ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x14 | 0x1 | `weapon_rune` | The ID of the weapon's rune ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x15 | 0x1 | `head_rune` | The ID of the head's rune ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | Verified |
| 0x16 | 0x1 | `right_rune` | The ID of the right hand's rune ([E005](evidence-log.md#e005-load-an-edited-character-record)). | Verified |
| 0x17 | 0x1 | `left_rune` | The ID of the left hand's rune ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | Verified |
| 0x18 | 0x1 | `helmet` | The ID of the helmet ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | Verified |
| 0x19 | 0x1 | `armor` | The ID of the armor ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | Verified |
| 0x1a | 0x1 | `shield` | The ID of the shield ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | Verified |
| 0x1b | 0x6 | `items` | What the character carries or wears in the three free places ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | See the section |
| 0x21 | 0x1 | `unused_21` | Not used ([E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)). | Verified |
| 0x22 | 0x2 | `defeats` | How many enemies the character has defeated ([E007](evidence-log.md#e007-read-the-code-that-uses-the-open-blocks), [E011](evidence-log.md#e011-win-a-battle), [E024](evidence-log.md#e024-test-the-characters-flags-their-temper-in-battle-and-the-count-of-defeats)). | Verified |

### Flags

`character_flags` holds two bytes for each character ID from 0. The bytes of the character with ID N are at 0x2C6 + 2 * N. The experiments are [E024](evidence-log.md#e024-test-the-characters-flags-their-temper-in-battle-and-the-count-of-defeats) and [E032](evidence-log.md#e032-test-the-last-three-bits-of-the-characters-flags-in-battle).

| Byte | Bits | Meaning | Status |
| --- | --- | --- | --- |
| First | 0x40 | 17 large men, such as Viktor. Enemies that choose their target in one of five ways leave them out. | Verified |
| First | 0x80 | Characters with wings: Chaco and Sid. Battle code picks a number for each attack from the range of the weapon, and takes the longest range for them. What the number changes on the screen isn't known. | Verified |
| Second | 0x0F | Kind of person: 0 man, 1 woman, 2 Vincent or Simone, 3 boy, 4 girl, 5 kobold, 6 animal, and 7 someone with wings. It picks the side of the bath. | Verified |
| Second | 0x60 | Size: 0x00 for the smallest, 0x20 for most, 0x40 for the largest, and 0x60 for those who take two places in the party. | Verified |
| Second | 0x80 | Characters who don't fight, from ID 84. It doesn't keep them out of the party, and no code was found to read it. | Verified |

The first byte also has 0x20 and 0x04 for most characters, and the second byte 0x10 for some of the young ones. No use of them was found.

### Fixed data

`character_data` holds 85 records of 0x12 bytes, for the IDs from 0. The record of the character with ID N is at 0x3C6 + 0x12 * N. The game copies them from its own files into a new game, and then uses the save's copy, so editing them changes what the character can do.

| Offset in the record | Size | Field | Meaning | Status |
| --- | --- | --- | --- | --- |
| 0x0 | 0x4 | `growth` | How fast eight attributes grow, 4 bits each, the high half first: STR, MAGIC, PROT, M DEF, TECH, SPEED, LUCK, and HP ([E023](evidence-log.md#e023-test-the-growth-the-rune-affinity-and-the-item-limits-of-the-characters)). | Verified |
| 0x4 | 0x4 | `special_runes` | One bit for each rune that only some can bear: bits 1 to 4 for runes 11, 13, 14, and 18, and bits 5 to 20 for runes 39 to 54. For 11 and 18, the character needs the affinity too ([E023](evidence-log.md#e023-test-the-growth-the-rune-affinity-and-the-item-limits-of-the-characters)). | Verified |
| 0x8 | 0x4 | `rune_affinity` | How well the character uses eight kinds of runes, 4 bits each, the high half first: fire, water, wind, earth, lightning, Resurrection, Darkness, and Blue Gate. 0 keeps the character from bearing them ([E023](evidence-log.md#e023-test-the-growth-the-rune-affinity-and-the-item-limits-of-the-characters)). | Verified |
| 0xc | 0x1 | `item_limits` | What can't be taken off: the helmet (0x01), armor (0x02), shield (0x04), and the runes of the head (0x08), right hand (0x10), and left hand (0x20). Bits 0xC0 give how many of the other things ([E023](evidence-log.md#e023-test-the-growth-the-rune-affinity-and-the-item-limits-of-the-characters)). | Verified |
| 0xd | 0x1 | `armor_types` | What the character can wear: the type of helmets in the low 2 bits, of armor in the next 3, and of shields in bit 0x20 ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses)). | Verified |
| 0xe | 0x1 | `head_level` | The level that opens the head's rune slot. 100 never does ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses)). | Verified |
| 0xf | 0x1 | `right_level` | The level that opens the right hand's rune slot ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses)). | Verified |
| 0x10 | 0x1 | `left_level` | The level that opens the left hand's rune slot ([E020](evidence-log.md#e020-edit-the-characters-fixed-data-and-read-the-last-small-uses)). | Verified |
| 0x11 | 0x1 | `temper` | How the character bears battle. The high half is the kind of temper, from 0 to 5, which says how fast anger grows when hit; 5 never gets angry. The low half is how many turns the ailment with the sign "!?" lasts, and 0 is immune ([E024](evidence-log.md#e024-test-the-characters-flags-their-temper-in-battle-and-the-count-of-defeats)). | Verified |

## Places

`zone` and `area` pick the area's file, and the load menu's name for it. The table comes from the load program, and the nine names that the experiments showed agree with it ([E005](evidence-log.md#e005-load-an-edited-character-record), [E009](evidence-log.md#e009-load-two-places-escape-from-a-cave-and-change-the-settings)). `area` counts from 0, so zone 1, area 4 is `VB05`. The load program's table says "no name" for the rest.

| `zone` | Files | Names, with their `area` |
| --- | --- | --- |
| 0 | `VA01` to `VA26` | Tenzan Pass: 0, 8 to 10, 12, 21 to 24; no name: 1, 5 to 7, 13 to 20, 25; Kyaro: 2 to 4, 11 |
| 1 | `VB01` to `VB21` | no name: 0, 6, 19; Mercenary Fortress: 1, 9, 10, 12 to 14, 18; Toto: 2, 3, 11; Ryube: 4, 5, 15, 17; North Sparrow Pass: 7, 8, 16; Muse: 20 |
| 2 | `VC01` to `VC31` | Muse: 0 to 2, 8 to 10, 14, 15, 20, 23 to 27; White Deer Inn: 3; no name: 4, 7, 19, 22, 28 to 30; Coronet: 5, 16 to 18; Muse-Highland Checkpoint: 6, 21; Sindar Ruins: 11 to 13 |
| 3 | `VD01` to `VD20` | Kuskus: 0, 14, 15; Radat: 1, 4, 7, 17, 18; South Window: 2, 16; North Window: 3, 9 to 13; Cave of the Wind: 5; no name: 6, 8, 19 |
| 4 | `VE01` to `VE17` | Greenhill: 0, 2, 5 to 7, 9, 12 to 14; Forest Village: 1; Path to Matilda: 3; Muse-Greenhill Checkpoint: 4, 8; no name: 10, 11, 15; Rokkaku Hamlet: 16 |
| 5 | `VF01` to `VF07` | Rokkaku Hamlet: 0; Gregminster: 1 to 3; Banner: 4; Banner Pass: 5, 6 |
| 6 | `VG01` to `VG18` | Tinto: 0, 7, 8, 13; Tinto Mine: 1, 9, 10, 14; Crom: 2, 12; Twin Head Pass: 3, 4, 15; Drakemouth Village: 5; Tigermouth Village: 6; no name: 11; Two River: 16; Lakewest: 17 |
| 7 | `VH01` to `VH17` | Two River: 0, 3 to 7, 10; Lakewest: 1; Kobold Village: 2, 8; no name: 9, 11; Rockaxe: 12 to 16 |
| 8 | `VI01` to `VI16` | Rockaxe: 0 to 9, 13; Muse-Matilda Checkpoint: 10; Highway Village: 11; Rakutei Mountain: 12, 14; no name: 15 |
| 9 | `VJ01` to `VJ23` | L'Renouille: 0 to 15, 17, 18; Sajah: 16; no name: 19; Headquarters: 20 to 22 |
| 10 | `VK01` to `VK37` | Headquarters: 0 to 36 |

Each area also belongs to a town number, byte 1 of its record in the main program's table at 0x800EBA70. Entering an area sets bit 0x80 of that number's byte in `town_flags`. Bit 0x40 keeps a town off Viki's list. Scripts set and clear it as the story closes and opens places, and Viki's program sets it for the places that she never lists ([E013](evidence-log.md#e013-open-the-castles-programs-from-edited-saves), [E022](evidence-log.md#e022-fill-the-gaps-with-junk-and-test-the-sound-the-card-slot-and-the-town-list)). The numbers are Tenzan Pass 0x00, Kyaro 0x01, Mercenary Fortress 0x03, Toto 0x04, Ryube 0x05, North Sparrow Pass 0x06, Muse 0x09, White Deer Inn 0x0A, Coronet 0x0C, Kuskus 0x0D, South Window 0x0E, North Window 0x0F, Radat 0x10, Cave of the Wind 0x11, Greenhill 0x12, Crom 0x13, Drakemouth Village 0x14, Tigermouth Village 0x15, Banner 0x17, Gregminster 0x18, Tinto 0x19, Two River 0x1E, Lakewest 0x1F, Kobold Village 0x20, Rokkaku Hamlet 0x21, Rockaxe 0x23, L'Renouille 0x28, Headquarters 0x29, Forest Village 0x2A, Sajah 0x2D, Highway Village 0x2E, and Sindar Ruins 0x2F. 0xFF marks an area without one.

To move the hero to another area, change `area_slot` too. It must fit the area's file: 0 when the file's first four bytes hold an address below 0x8015DC50, and 1 otherwise ([E006](evidence-log.md#e006-find-the-overlays-addresses-and-the-states-base-pointer), [E008](evidence-log.md#e008-load-the-rest-of-a-character-record-and-split-e005s-edits)).

## Items

An item takes two bytes: its ID, then a byte whose high 4 bits pick the category. The low 4 bits hold the quantity of medicine and other items that stack. `02 07` is 7 Mega Medicines, and `02 10` is a Leather Hat ([E004](evidence-log.md#e004-load-seven-edited-saves)). 8 added to the category marks an item that hasn't been appraised: the menu shows "? vase" for an antique and "? ornament" for anything else ([E031](evidence-log.md#e031-put-unappraised-items-in-the-bag)).

The categories are 0 for medicine and other goods, 1 for armor, 2 for runes, 3 for plants and animals for the farm, 4 for antiques, 5 for books, plans, and sets, and 6 for dishes ([E030](evidence-log.md#e030-read-the-event-scripts-and-run-the-events)).

A special item takes one byte, an ID of category 0.

## Names

A name takes 9 bytes, one for each letter, and 0 ends it. The bytes after the 0 can hold anything. The six of `long_names` take 19 bytes, and hold up to 18 letters ([E012](evidence-log.md#e012-show-every-name-and-letter-in-a-message)). These are the letters and signs that a message shows for each byte from 0x10 on:

| From | Letters and signs, in order |
| --- | --- |
| 0x10 | space, a b c d e f g h i j k l m n o |
| 0x20 | p q r s t u v w x y z é à è ù â |
| 0x30 | ê î ô û ä ë ï ö ü ç æ A B C D E |
| 0x40 | F G H I J K L M N O P Q R S T U |
| 0x50 | V W X Y Z É À È Ù Â Ê Î Ô Û Ä Ë |
| 0x60 | Ï Ö Ü Ç & , . ! ? ( ) + - 「 」 · |
| 0x93 | : % # Æ ß 0 1 2 3 4 5 6 7 8 9 : ; |
| 0xA4 | ” ‘ ’ |
| 0xAA | á í ó ú ñ Á Í Ó Ú Ñ ¡ ¿ |

The bytes in the gaps, and those after 0xB5, are pictures or a smaller copy of the alphabet, which starts at 0xD9.

A message shows a name with byte 05 and a number ([E012](evidence-log.md#e012-show-every-name-and-letter-in-a-message)):

| Code | What it shows |
| --- | --- |
| 05 00 | `hero_name` |
| 05 01 | `castle_name` |
| 05 02 | `army_name` |
| 05 03 | `message_number` |
| 05 04 to 05 09 | `long_names`: the hero's, Nanami's, and Flik's in Greenhill, then the three others |
| 05 0A | `mcdohl_name` |
| 05 0B | `old_castle_name` |
| 05 0C | The first letter of `hero_name` |
| 05 0D | `other_name` |

## Recruitment and event flags

`recruitment` holds one byte for each character ID, from ID 1 at 0x1FE3. Its bits were tested in the castle ([E013](evidence-log.md#e013-open-the-castles-programs-from-edited-saves), [E014](evidence-log.md#e014-test-the-recruitment-bits-and-let-characters-join-the-party)). What sets them comes from the main program's code:

| Bit | Meaning | Set by | Cleared by |
| --- | --- | --- | --- |
| 0x01 | The player knows the character's name: the detective shows it in place of question marks | Meeting or joining | |
| 0x02 | Present in the castle | Joining, returning | Leaving, death, absence |
| 0x04 | Recruited: the name is on the stone tablet, and the character can join the party | Joining | Leaving |
| 0x08 | Left after joining | Leaving | Joining |
| 0x10 | Can't join the party | Leaving, death, absence, and events | Returning, and events |
| 0x20 | Absent for a time: can't join the party either | Absence | Returning, death |
| 0x80 | Dead: the name on the tablet is dark | Death | |

A character appears in the list for the party when 0x04 is set and both 0x10 and 0x20 are clear ([E014](evidence-log.md#e014-test-the-recruitment-bits-and-let-characters-join-the-party)).

In the first save, the hero's is 0x07 and Tuta's 0x01, while Gengen, who was in the party too, has 0 ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). The guide lists 00, 01, 06, 07, 94, and 95.

The game's scripts number the event flags by byte and mask. Byte N is at 0x20A9 + N ([E003](evidence-log.md#e003-read-the-save-and-load-code-and-compare-ram)). A second list, `chest_flags`, starts at 0x21B1, and most of it is for opened chests ([E030](evidence-log.md#e030-read-the-event-scripts-and-run-the-events)). [Event flags](event-flags.md) says what each of the 1,542 flags records, which event sets it, and its status.

## Changes

A new entry here is a correction that can break a tool built on an earlier copy of this page or its specs. The entries up to 2026-12-30 also list what was confirmed or added, under version numbers that the project no longer uses.

- **Version 2, 2026-12-30.** 347 more event flags are verified, by running the events that set or test them, and [Event flags](event-flags.md) lists eight more flags. The byte at 0x21A8 carries signals between messages and scripts instead of flags ([E033](evidence-log.md#e033-read-the-branches-of-the-scripts-and-run-the-events-again)). The last three bits of `character_flags` that were read from code only are verified ([E032](evidence-log.md#e032-test-the-last-three-bits-of-the-characters-flags-in-battle)).
- **Version 1, 2026-12-29.** The first version.
