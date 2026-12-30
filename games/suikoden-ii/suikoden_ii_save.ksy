meta:
  id: suikoden_ii_save
  title: Suikoden II save (SLUS-00958), version 2
  license: CC0-1.0
  ks-version: '0.11'
  endian: le
doc: |
  One Suikoden II save, as extract-save writes it: the save's two memory
  card blocks, 16,384 bytes, from the North American release. It has no
  checksum and no second copy (E004).

  From 0x280 to 0x21CF, the save is a copy of RAM from 0x800690AE (E003).

  Statuses and evidence are in save-layout.md, next to this spec.
doc-ref:
  - https://gamefaqs.gamespot.com/ps/198844-suikoden-ii/faqs/7234
seq:
  - id: title_frame
    size: 0x80
    -status: verified
    doc: |
      The title frame of the memory card format: "SC", 0x13 for three icon
      frames, and 2 for the block count. The title reads SUIKODEN2, the file's
      number, the hero's level, and the play time, in full-width characters.
      The palette is at 0x60. The game writes it and ignores it when it loads
      (E002, E003, E010).
  - id: icons
    size: 0x180
    -status: verified
    doc: |
      Three icon frames. The game writes another set, with its own palette,
      when the characters 0x30 and 0x4B to 0x4E are recruited. It ignores them
      when it loads (E007, E010).
  - id: menu_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: verified
    doc: |
      The hero's name in the load menu only, coded as hero_name is (E004).
  - id: menu_level
    type: u1
    -status: verified
    doc: |
      The hero's level in the load menu only (E004).
  - id: menu_zone
    type: u1
    -status: verified
    doc: |
      A copy of zone. With menu_area, it picks the area's name in the load
      menu (E005).
  - id: menu_area
    type: u1
    -status: verified
    doc: |
      A copy of area (E004).
  - id: menu_party
    type: u1
    repeat: expr
    repeat-expr: 6
    -status: verified
    doc: |
      The characters in the load menu, 0 for an empty place (E004).
  - id: menu_convoy
    type: u1
    repeat: expr
    repeat-expr: 2
    -status: verified
    doc: |
      A copy of convoy. The load menu doesn't show it (E003, E025).
  - id: unused_214
    size: 0x2
    -status: verified
    doc: |
      Not used (E010).
  - id: menu_hours
    type: u2
    -status: verified
    doc: |
      The play time in the load menu (E004).
  - id: menu_minutes
    type: u2
    -status: verified
    doc: |
      See menu_hours (E004).
  - id: menu_seconds
    type: u2
    -status: verified
    doc: |
      See menu_hours (E004).
  - id: menu_mcdohl_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: verified
    doc: |
      The name of Suikoden's hero, for a party in the load menu only (E010).
  - id: leftover_225
    size: 0x5b
    -status: verified
    doc: |
      Means nothing: the game never writes it, so it holds what the memory
      held before (E003, E004).
  - id: unused_280
    size: 0x1a
    -status: verified
    doc: |
      Not used (E022).
  - id: war_units
    type: s1
    repeat: expr
    repeat-expr: 44
    -status: verified
    doc: |
      The unit of each person in army battles, from 0, or -1 for none. The
      first 16 bytes stay 0. The other 28, from 0x2AA, start with Shu, Apple,
      and Klaus. The game fills empty ones (E020, E029).
  - id: character_flags
    type: u2
    repeat: expr
    repeat-expr: 128
    -status: verified
    doc: |
      Two bytes for each character ID from 0. In the second byte, the low half
      is the kind of person, and 0x60 the size: 0x60 takes two places in the
      party. See Character records (E020, E024, E032).
  - id: character_data
    type: character_data
    repeat: expr
    repeat-expr: 85
    doc: |
      What stays the same for each fighter, by character ID from 0 (E020).
  - id: friendship
    type: s1
    repeat: expr
    repeat-expr: 128
    -status: verified
    doc: |
      One signed number for each character ID from 0. It grows when a stone is
      used on the character (E020).
  - id: unused_a40
    size: 0x24
    -status: verified
    doc: |
      Not used. The character record of ID 0, which stands for no one (E025).
  - id: characters
    type: character_record
    repeat: expr
    repeat-expr: 83
    doc: |
      The record of each character ID from 1 (E003, E004, E005).
  - id: unused_1610
    size: 0x26
    -status: verified
    doc: |
      Not used. The record of character ID 84 would be here, but no one has
      that ID (E022).
  - id: party_locks
    type: u1
    -status: verified
    doc: |
      One bit for each place of the party, from the low bit: the member can't
      be taken out (E014).
  - id: party
    type: u1
    repeat: expr
    repeat-expr: 6
    -status: verified
    doc: |
      The character IDs in the party, 0 for an empty place (E004).
  - id: convoy
    type: u1
    repeat: expr
    repeat-expr: 2
    -status: verified
    doc: |
      The character IDs in the convoy. The Formation page doesn't show them
      (E003, E010, E025).
  - id: unused_163f
    size: 0x3
    -status: verified
    doc: |
      Not used (E008).
  - id: party_pointers
    type: u4
    repeat: expr
    repeat-expr: 8
    -status: verified
    doc: |
      A RAM address for each filled place of the party and the convoy, or 0.
      The game sets them again when it loads a save (E004, E010, E025).
  - id: ailments
    type: u1
    repeat: expr
    repeat-expr: 6
    -status: verified
    doc: |
      One byte for each of the six members in battle: 0x01 one balloon, 0x02
      two balloons, 0x04 poison, and 0x08 healing after a bath (E019).
  - id: poison_steps
    type: u2
    repeat: expr
    repeat-expr: 6
    -status: verified
    doc: |
      The steps until each member's poison ends (E019).
  - id: healing_seconds
    type: u2
    repeat: expr
    repeat-expr: 6
    -status: verified
    doc: |
      The seconds until each member's healing after a bath ends (E019).
  - id: bag
    type: item
    repeat: expr
    repeat-expr: 30
    doc: |
      The party's items. The game sorts them (E004).
  - id: special_items
    type: u1
    repeat: expr
    repeat-expr: 10
    -status: verified
    doc: |
      The IDs of the special items, 0 for none (E004).
  - id: unused_16c6
    size: 0x4
    -status: verified
    doc: |
      Not used (E022).
  - id: money
    type: u4
    -status: verified
    doc: |
      Money, in potch (E004).
  - id: event_number
    type: u1
    -status: verified
    doc: |
      The event that changes the prices of trade goods now, or 0. Some scripts
      test it, too (E018).
  - id: unused_16cf
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: event_start
    type: u2
    -status: verified
    doc: |
      The minutes of play when the event started (E018).
  - id: event_check
    type: u2
    -status: verified
    doc: |
      The minutes of play when the game last checked for a new event (E018).
  - id: item_shops
    type: rare_finds
    repeat: expr
    repeat-expr: 33
    doc: |
      The rare finds of the item shops (E018).
  - id: armor_shops
    type: rare_finds
    repeat: expr
    repeat-expr: 14
    doc: |
      The rare finds of the armor shops (E018).
  - id: rune_shops
    type: rare_finds
    repeat: expr
    repeat-expr: 17
    doc: |
      The rare finds of the rune shops (E018).
  - id: trading_posts
    type: trading_post
    repeat: expr
    repeat-expr: 14
    doc: |
      The goods of the trading posts (E018).
  - id: rumors
    type: rumor
    repeat: expr
    repeat-expr: 19
    doc: |
      What each person who sells rumors told last (E018).
  - id: restart_music
    type: u1
    -status: verified
    doc: |
      1 to start the music again when a program of the castle ends. Eleven
      programs set it, and the main program clears it (E022, E025).
  - id: unused_1a0d
    size: 0x5
    -status: verified
    doc: |
      Not used (E022).
  - id: hero_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: verified
    doc: |
      The hero's name (E004).
  - id: other_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: verified
    doc: |
      A 9-byte name that messages can show. The game never asks for it, and no
      readable message uses it (E012, E026).
  - id: long_names
    type: long_name
    repeat: expr
    repeat-expr: 6
    doc: |
      Six 19-byte names that messages can show: the hero's, Nanami's, and
      Flik's in Greenhill, and three that the game never asks for (E012, E026).
      See Names.
  - id: mcdohl_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: verified
    doc: |
      The name of Suikoden's hero (E010).
  - id: castle_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: verified
    doc: |
      The name of the castle (E012).
  - id: old_castle_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: verified
    doc: |
      The name of the castle in Suikoden (E012).
  - id: army_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: verified
    doc: |
      The name of the army (E012).
  - id: unused_1aba
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: saved_party
    type: u1
    repeat: expr
    repeat-expr: 8
    -status: verified
    doc: |
      The party and convoy before the player had to pick others (E020, E026).
  - id: unused_1ac3
    size: 0x3
    -status: verified
    doc: |
      Not used (E022).
  - id: message_number
    type: u4
    -status: verified
    doc: |
      A number that messages show. After the inn's messages it held the price,
      210 for three people and 280 for four (E007, E010).
  - id: castle_level
    type: u1
    -status: verified
    doc: |
      The castle's size, 0 to 4. It grows when the hero enters the hall with
      32, 63, and 101 recruited characters, if the story allows it. The bath's
      looks and the restaurant's menu depend on it (E015, E016).
  - id: unused_1acb
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: people_minute
    type: u1
    -status: verified
    doc: |
      The minutes of play when the castle's people last moved. They move again
      after more than 5 minutes (E016).
  - id: unused_1acd
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: people_hour
    type: u2
    -status: verified
    doc: |
      The hours of play when the castle's people last moved (E016).
  - id: people_places
    type: u1
    repeat: expr
    repeat-expr: 29
    -status: verified
    doc: |
      Random bits that pick the place where each person in the castle stands
      (E016).
  - id: unused_1aed
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: farm_shown
    type: u1
    repeat: expr
    repeat-expr: 4
    -status: verified
    doc: |
      The plants and animals that the farm shows: 3 bits for each kind from
      the low bit, but 4 for the seventh (E017).
  - id: unused_1af2
    size: 0x12
    -status: verified
    doc: |
      Not used. A new game puts 1 at 0x1AFA and 0x1AFD (E022).
  - id: letters_hour
    type: u2
    -status: verified
    doc: |
      The hours of play when letters last came to the suggestion box (E017).
  - id: letters_minute
    type: u2
    -status: verified
    doc: |
      The minutes of play when letters last came. New ones can come after 10
      minutes (E017).
  - id: unused_1b08
    size: 0x4
    -status: verified
    doc: |
      Not used (E022).
  - id: investigations
    type: u1
    repeat: expr
    repeat-expr: 61
    -status: verified
    doc: |
      The detective's results, 4 bits for each character ID from 0, the high
      half first: the low three bits count the results, and 0x08 marks a case
      that runs (E017).
  - id: unused_1b49
    size: 0x4
    -status: verified
    doc: |
      Not used (E022).
  - id: case_character
    type: u1
    -status: verified
    doc: |
      The ID of the character that the detective investigates, or 0. Timer 11
      holds the time, and he returns after 600 seconds (E017).
  - id: unused_1b4e
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: storehouse
    type: item
    repeat: expr
    repeat-expr: 60
    doc: |
      The items in the castle's storehouse (E013).
  - id: bath_items
    type: item
    repeat: expr
    repeat-expr: 8
    doc: |
      The items that decorate the castle's bath, four for each side (E013).
  - id: other_items
    type: item
    repeat: expr
    repeat-expr: 8
    doc: |
      Eight places for items that nothing in the game fills. An area loads
      their data along with the bag's (E015).
  - id: unused_1be7
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: bath_style
    type: u2
    -status: verified
    doc: |
      The bath's look in the low three bits: 0 barrels, 1 wood, 2 marble, 3
      plants. Bit 0x08 makes a fifth look available (E013, E015).
  - id: bath_count
    type: u2
    -status: verified
    doc: |
      How many baths the hero took since four looks are available, up to 255.
      At 21, bit 0x08 of bath_style is set (E015).
  - id: restaurant_menu
    type: u1
    repeat: expr
    repeat-expr: 7
    -status: verified
    doc: |
      The dishes on the restaurant's menu: 6 times the recipe, plus the
      seasoning, plus 1, or 0 for an empty place (E017).
  - id: unused_1bf3
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: restaurant_hour
    type: u2
    -status: verified
    doc: |
      The hours of play at the last visit to the restaurant (E017).
  - id: restaurant_minute
    type: u2
    -status: verified
    doc: |
      The minutes of play at the last visit to the restaurant (E017).
  - id: recipes
    type: u1
    repeat: expr
    repeat-expr: 5
    -status: verified
    doc: |
      One bit for each recipe that the cook knows, from the low bit (E017).
  - id: ingredients
    type: u1
    repeat: expr
    repeat-expr: 12
    -status: verified
    doc: |
      The numbers of the 12 ingredients, in the order of the cook's window:
      four plants, four from animals, and four from fishing (E017).
  - id: unused_1c09
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: books
    type: u2
    -status: verified
    doc: |
      The castle library's books: bit N - 1 for Old Book, volume N, from 1 to
      12 (E013).
  - id: statue_plans
    type: u1
    repeat: expr
    repeat-expr: 2
    -status: verified
    doc: |
      Plans for the Guardian Deity, one bit for each: head, then body, in the
      first byte, and legs, then tail, in the second, from the low bits
      (E013).
  - id: statue_parts
    type: u1
    -status: verified
    doc: |
      The built statue's plans, two bits each from the top: head, body, legs,
      and tail (E015).
  - id: statue_built
    type: u1
    -status: verified
    doc: |
      1 when the statue is built (E015).
  - id: zone
    type: u1
    -status: verified
    doc: |
      The zone, from 0 to 10, or 12 for the world map. See Places (E003,
      E009).
  - id: escape_zone
    type: u1
    -status: verified
    doc: |
      The zone where an escape from a dungeon leads. The game sets the
      escape's place when the hero enters one (E009).
  - id: area
    type: u1
    -status: verified
    doc: |
      The area within the zone (E004, E009).
  - id: escape_area
    type: u1
    -status: verified
    doc: |
      The area where an escape leads (E009).
  - id: unused_1c14
    size: 0x2
    -status: verified
    doc: |
      Not used (E008).
  - id: screen
    type: u1
    -status: verified
    doc: |
      The screen within the area (E004, E009).
  - id: escape_screen
    type: u1
    -status: verified
    doc: |
      The screen where an escape leads (E009).
  - id: position_x
    type: u2
    -status: verified
    doc: |
      The hero's position from left to right, in pixels (E004).
  - id: position_y
    type: u2
    -status: verified
    doc: |
      The hero's position from top to bottom, in pixels (E004).
  - id: area_slot
    type: u1
    -status: verified
    doc: |
      Which address the area's file is loaded at: 0 for 0x8010DC50, 1 for
      0x8015DC50, and 2 on the world map. Each area's file fits one address,
      and the wrong value stops the game (E008, E009, E011).
  - id: unused_1c1d
    size: 0x1
    -status: verified
    doc: |
      Not used (E008).
  - id: escape_blocked
    type: u2
    -status: verified
    doc: |
      Bit 0 forbids an escape. No use of the other bits was found (E009).
  - id: escape_x
    type: u2
    -status: verified
    doc: |
      The position from left to right where an escape leads, in units of 8
      pixels (E009).
  - id: escape_y
    type: u2
    -status: verified
    doc: |
      The position from top to bottom where an escape leads, in units of 8
      pixels (E009).
  - id: hours
    type: u2
    -status: verified
    doc: |
      The play time (E004).
  - id: minutes
    type: u2
    -status: verified
    doc: |
      See hours (E004).
  - id: seconds
    type: u2
    -status: verified
    doc: |
      See hours (E002, E003).
  - id: message_speed
    type: u1
    -status: verified
    doc: |
      The Settings page's message speed: 0 fast, 1 normal, and 2 slow by its
      place on the page (E009).
  - id: window_frame
    type: u1
    -status: verified
    doc: |
      Which window set draws the frames of the menus, 0 for the first (E010).
  - id: unused_1c2c
    size: 0x1
    -status: verified
    doc: |
      Not used (E010).
  - id: window_color
    type: u1
    -status: verified
    doc: |
      The color of the windows. 0 is black and 3 is green (E010).
  - id: window_opaque
    type: u1
    -status: verified
    doc: |
      1 when the Settings page says "Not Transparent" (E009, E010).
  - id: sound_set
    type: u1
    -status: verified
    doc: |
      The sound of the menus: 0 for the first, and 1 to 7 for those that the
      bits of 0x20F7 unlock (E022).
  - id: mono
    type: u1
    -status: verified
    doc: |
      1 for mono, 0 for stereo (E009).
  - id: music_volume
    type: u1
    -status: verified
    doc: |
      The music's volume, up to 7 (E009).
  - id: effect_volume
    type: u1
    -status: verified
    doc: |
      The sound effects' volume, up to 7 (E009).
  - id: card_slot
    type: u1
    -status: verified
    doc: |
      The memory card slot chosen last in the save menu, 0 or 1, where the
      menu opens (E010, E022).
  - id: unused_1c34
    size: 0x1
    -status: verified
    doc: |
      Not used (E010).
  - id: file_index
    type: u1
    -status: verified
    doc: |
      The game sets it to the place of the loaded file in the list, from 0
      (E003, E004).
  - id: unused_1c36
    size: 0x2
    -status: verified
    doc: |
      Not used (E022).
  - id: music
    type: u1
    -status: verified
    doc: |
      The song that plays in place of the area's, or 255. Loading a save sets
      255 (E020, E025).
  - id: unused_1c39
    type: u1
    -status: verified
    doc: |
      Not used (E022).
  - id: average_prices
    type: u2
    repeat: expr
    repeat-expr: 52
    -status: verified
    doc: |
      The average price that the party paid for the trade good with the ID N,
      or 0 when the party has none (E018).
  - id: trade_prices
    type: u2
    repeat: expr
    repeat-expr: 336
    -status: verified
    doc: |
      The prices of the 14 trading posts, 24 for each, in the post's own order
      of goods (E018).
  - id: timers
    type: timer
    repeat: expr
    repeat-expr: 20
    doc: |
      The 20 timers that scripts and programs start. Timer 11 is the
      detective's. The seconds of timer 9 hold the profit from trade, up to
      65,535, instead of a time (E016, E017, E027).
  - id: imported_recruits
    type: u1
    -status: verified
    doc: |
      How many characters the imported Suikoden save had recruited, or 0
      (E021).
  - id: escapes
    type: u1
    -status: verified
    doc: |
      How often the party ran away from a battle, up to 99. Stallion wants 50
      (E026).
  - id: unused_1f94
    size: 0x2
    -status: verified
    doc: |
      Not used (E022).
  - id: saved_money
    type: u4
    -status: verified
    doc: |
      The money that was put aside for a time (E020, E026).
  - id: star_tenman
    type: u1
    -status: verified
    doc: |
      The character of the star Tenman: the first of 0x31, 0x32, and 0x48 to
      join, or 0 (E014).
  - id: star_tentai
    type: u1
    -status: verified
    doc: |
      The character of the star Tentai: the second of the three to join, or 0
      (E014).
  - id: seasonings
    type: u1
    -status: verified
    doc: |
      The cook's seasonings, one bit each: none, sugar, salt, soy sauce,
      mayonnaise, and red pepper (E017).
  - id: seeds_found
    type: u1
    -status: verified
    doc: |
      One bit for each seed or animal of the farm that an enemy dropped. An
      enemy drops each only once (E026).
  - id: unused_1f9e
    size: 0x4
    -status: verified
    doc: |
      Not used (E022).
  - id: enemy_hp
    type: s2
    -status: verified
    doc: |
      Luca's HP, which each of the three battles in VD07 leaves for the next
      (E020, E028).
  - id: loaded_hours
    type: u2
    -status: verified
    doc: |
      The load menu's hours, which the game copies here when it loads (E022).
  - id: loaded_minutes
    type: u2
    -status: verified
    doc: |
      The load menu's minutes, which the game copies here when it loads (E004,
      E007).
  - id: letters_sent
    type: u1
    repeat: expr
    repeat-expr: 32
    -status: verified
    doc: |
      How many letters each character put in the suggestion box, up to 3: 2
      bits for each character ID from 0, from the low bits (E017).
  - id: fish_records
    type: fish_record
    repeat: expr
    repeat-expr: 8
    doc: |
      The fishing records of salmon, whitefish, squid, stonefish, shellfish,
      blowfish, boot, and shrimp (E017).
  - id: mole_record
    type: s2
    -status: verified
    doc: |
      The best score in the mole game's Ultimate Mode (E017).
  - id: mole_prizes
    type: u2
    -status: verified
    doc: |
      Prizes won in the mole game: 2 bits for each of the first three modes,
      and the high byte for Ultimate Mode (E017, E026).
  - id: unused_1fdc
    size: 0x7
    -status: verified
    doc: |
      Not used (E022).
  - id: recruitment
    type: u1
    repeat: expr
    repeat-expr: 122
    -status: verified
    doc: |
      One byte for each character ID, from 1. See Recruitment and event flags
      (E013, E014).
  - id: unused_205d
    size: 0x5
    -status: verified
    doc: |
      Not used (E022).
  - id: town_flags
    size: 0x30
    -status: verified
    doc: |
      One byte for each town: 0x80 when the party has been there, and 0x40 to
      keep it off Viki's list. See Places (E013, E022).
  - id: unused_2092
    size: 0x17
    -status: verified
    doc: |
      Not used. Town numbers 0x30 to 0x46 would be here, but no area has one
      (E022).
  - id: event_flags
    size: 0x100
    -status: verified
    doc: |
      Flags of the story and the talks, one bit each. Flag byte N of the
      scripts is at 0x20A9 + N (E003, E030). The last byte carries signals
      between messages and scripts (E033).
  - id: unused_21a9
    size: 0x8
    -status: verified
    doc: |
      Not used (E022, E030).
  - id: chest_flags
    size: 0x1b
    -status: verified
    doc: |
      A second list of flags, most of them for opened chests, one bit each.
      Byte N is at 0x21B1 + N (E030).
  - id: unused_21cc
    size: 0x4
    -status: verified
    doc: |
      Not used (E022, E030).
  - id: leftover_21d0
    size: 0x1e30
    -status: verified
    doc: |
      Means nothing: the game wrote no state here, and ignored other values
      (E003, E004).
types:
  character_record:
    doc: |
      One character, 0x24 bytes. The record of ID N is at 0xA40 + 0x24 * N.
    seq:
      - id: level
        type: u2
        -status: verified
        doc: |
          Level (E004).
      - id: exp
        type: u2
        -status: verified
        doc: |
          Experience (E004).
      - id: hp
        type: u2
        -status: verified
        doc: |
          HP (E004).
      - id: max_hp
        type: u2
        -status: verified
        doc: |
          Maximum HP (E004).
      - id: mp
        type: u1
        repeat: expr
        repeat-expr: 4
        -status: verified
        doc: |
          MP of each level, 1 to 4: what is left in the high 4 bits, and the
          maximum in the low 4 (E005).
      - id: strength
        type: u1
        -status: verified
        doc: |
          STR (E005).
      - id: magic
        type: u1
        -status: verified
        doc: |
          MAGIC (E005).
      - id: protection
        type: u1
        -status: verified
        doc: |
          PROT (E005).
      - id: magic_defense
        type: u1
        -status: verified
        doc: |
          M DEF (E005).
      - id: technique
        type: u1
        -status: verified
        doc: |
          TECH (E005).
      - id: speed
        type: u1
        -status: verified
        doc: |
          SPEED. The status page showed 29 for 26, with the edited equipment
          (E005).
      - id: luck
        type: u1
        -status: verified
        doc: |
          LUCK (E005).
      - id: weapon_level
        type: u1
        -status: verified
        doc: |
          The weapon's level (E005).
      - id: weapon_rune
        type: u1
        -status: verified
        doc: |
          The ID of the weapon's rune (E005).
      - id: head_rune
        type: u1
        -status: verified
        doc: |
          The ID of the head's rune (E008).
      - id: right_rune
        type: u1
        -status: verified
        doc: |
          The ID of the right hand's rune (E005).
      - id: left_rune
        type: u1
        -status: verified
        doc: |
          The ID of the left hand's rune (E008).
      - id: helmet
        type: u1
        -status: verified
        doc: |
          The ID of the helmet (E008).
      - id: armor
        type: u1
        -status: verified
        doc: |
          The ID of the armor (E008).
      - id: shield
        type: u1
        -status: verified
        doc: |
          The ID of the shield (E008).
      - id: items
        type: item
        repeat: expr
        repeat-expr: 3
        doc: |
          What the character carries or wears in the three free places (E008).
      - id: unused_21
        size: 0x1
        -status: verified
        doc: |
          Not used (E008).
      - id: defeats
        type: u2
        -status: verified
        doc: |
          How many enemies the character has defeated (E007, E011, E024).
  character_data:
    doc: |
      What stays the same for one fighter (E020).
    seq:
      - id: growth
        type: u1
        repeat: expr
        repeat-expr: 4
        -status: verified
        doc: |
          How fast eight attributes grow, 4 bits each, the high half first:
          STR, MAGIC, PROT, M DEF, TECH, SPEED, LUCK, and HP (E023).
      - id: special_runes
        size: 4
        -status: verified
        doc: |
          One bit for each rune that only some can bear: bits 1 to 4 for runes
          11, 13, 14, and 18, and bits 5 to 20 for runes 39 to 54 (E023).
      - id: rune_affinity
        type: u1
        repeat: expr
        repeat-expr: 4
        -status: verified
        doc: |
          How well the character uses eight kinds of runes, 4 bits each, the
          high half first: fire, water, wind, earth, lightning, Resurrection,
          Darkness, and Blue Gate. 0 keeps the character from bearing them
          (E023).
      - id: item_limits
        type: u1
        -status: verified
        doc: |
          What can't be taken off: the helmet (0x01), armor (0x02), shield
          (0x04), and the runes of the head (0x08), right hand (0x10), and
          left hand (0x20). Bits 0xC0 give how many of the other things
          (E023).
      - id: armor_types
        type: u1
        -status: verified
        doc: |
          What the character can wear: the type of helmets in the low 2 bits,
          of armor in the next 3, and of shields in bit 0x20.
      - id: head_level
        type: u1
        -status: verified
        doc: |
          The level that opens the head's rune slot. 100 never does.
      - id: right_level
        type: u1
        -status: verified
        doc: |
          The level that opens the right hand's rune slot.
      - id: left_level
        type: u1
        -status: verified
        doc: |
          The level that opens the left hand's rune slot.
      - id: temper
        size: 1
        -status: verified
        doc: |
          How the character bears battle. The high half is the kind of temper,
          from 0 to 5, which says how fast anger grows when hit; 5 never gets
          angry. The low half is how many turns the ailment with the sign "!?"
          lasts, and 0 is immune (E024).
  rare_finds:
    doc: |
      The rare finds of one shop (E018).
    seq:
      - id: visited
        type: u2
        -status: verified
        doc: |
          The minutes of play at the last visit.
      - id: remaining
        type: u1
        repeat: expr
        repeat-expr: 4
        -status: verified
        doc: |
          How many of each rare find remain, or 0xFF after a find that comes
          only once was sold.
  trading_post:
    doc: |
      The goods of one trading post (E018).
    seq:
      - id: visited
        type: u2
        -status: verified
        doc: |
          The minutes of play at the last visit.
      - id: in_stock
        type: u1
        repeat: expr
        repeat-expr: 24
        -status: verified
        doc: |
          How many of each good the post has, in its own order.
  rumor:
    doc: |
      What one person told last (E018).
    seq:
      - id: told_event
        type: u1
        -status: verified
        doc: |
          The number of the event that the rumor was about (E025).
      - id: unused_1
        size: 1
        -status: verified
        doc: |
          Not used (E025).
      - id: told_at
        type: u2
        -status: verified
        doc: |
          The minutes of play when it was told (E025).
  timer:
    doc: |
      One of the 20 timers (E016).
    seq:
      - id: running
        type: u2
        -status: verified
        doc: |
          Not 0 while the timer counts.
      - id: timer_seconds
        type: u2
        -status: verified
        doc: |
          The seconds counted so far.
  fish_record:
    doc: |
      The fishing record for one kind of catch (E017).
    seq:
      - id: caught
        type: u1
        -status: verified
        doc: |
          How many were caught.
      - id: max_weight
        type: u1
        -status: verified
        doc: |
          The greatest weight, in steps of 0.05.
  item:
    doc: |
      An item: its ID, then its category and its quantity (E004, E008).
    seq:
      - id: item_id
        type: u1
        -status: verified
        doc: |
          The ID within the category, 0 for an empty place.
      - id: kind
        type: u1
        -status: verified
        doc: |
          The high 4 bits pick the category, such as 0 for medicine and 1 for
          helmets. For medicine, the low 4 bits hold the quantity.
  long_name:
    seq:
      - id: letters
        type: u1
        repeat: expr
        repeat-expr: 19
        -status: verified
        doc: |
          Coded as hero_name is (E012).
