meta:
  id: suikoden_save
  title: Suikoden save (SLUS-00292)
  license: CC0-1.0
  ks-version: '0.11'
  endian: le
doc: |
  One Suikoden save, as extract-save writes it: the save's two memory card
  blocks, 16,384 bytes, from the North American release, Rev 1. The first
  release has the same layout (E027). The second block is a copy of the
  first. Offsets in this spec count from the start of a copy.

  The checksum at 0x210 is the low 16 bits of the sum of the bytes from
  0x0 to 0x1FE3, with the checksum's own two bytes counted as 0. The game
  loads the first copy when its sum matches. When it doesn't, the game
  loads the second copy, if the second copy's sum matches the checksum
  stored in the first. After an edit, change both copies and both
  checksums (E004, E006).

  From 0x284 to 0x1FE3, the save is a copy of RAM from 0x801B8000 (E003).

  This spec reads the layout only; it doesn't compute the checksum.
  Statuses and evidence are in save-layout.md, next to this spec, and the
  event flags in event-flags.md.
doc-ref:
  - https://web.save-editor.com/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=1295
  - https://github.com/ak505188/Suikoden-Bizhawk-HUD
seq:
  - id: copies
    type: save_copy
    size: 0x2000
    repeat: expr
    repeat-expr: 2
    doc: The save, then a copy of it (E002).
types:
  save_copy:
    seq:
      - id: title_frame
        size: 0x80
        -status: verified
        doc: |
          The title frame of the memory card format: "SC", 0x13 for three icon
          frames, 2 for the block count, a title that reads SUIKODEN and the
          hero's level, and the palette at 0x60 (E002, E029). The checksum covers
          it.
      - id: icons
        size: 0x180
        -status: verified
        doc: |
          Three icon frames, the same in each save (E029). The checksum covers
          them.
      - id: menu_name
        type: u1
        repeat: expr
        repeat-expr: 8
        -status: verified
        doc: |
          The hero's name in the load menu only, coded as hero_name is (E007).
      - id: menu_level
        type: u1
        -status: verified
        doc: |
          The hero's level in the load menu only (E006).
      - id: menu_zone
        type: u1
        -status: verified
        doc: |
          A copy of zone. With menu_area, it picks the place name in the load
          menu, and nothing else (E009).
      - id: menu_area
        type: u1
        -status: verified
        doc: |
          A copy of area (E009).
      - id: leftover_20b
        size: 1
        -status: verified
        doc: |
          Means nothing: the game never writes it, so it holds what the memory
          held before (E027, E029).
      - id: menu_play_time
        type: u4
        -status: verified
        doc: |
          The play time in the load menu, in frames at 60 a second (E007,
          E013).
      - id: checksum
        type: u2
        -status: verified
        doc: |
          The sum that the spec's head describes (E004, E006).
      - id: zeros_212
        size: 0x6f
        -status: verified
        doc: |
          The game sets it to 0 in each save (E029).
      - id: leftover_281
        size: 3
        -status: verified
        doc: |
          Means nothing, as leftover_20b (E029).
      - id: area
        type: u1
        -status: verified
        doc: |
          The area within the zone. save-layout.md lists them. In the castle, a
          script picks the area by the castle's level (E021).
      - id: screen
        type: u1
        -status: verified
        doc: |
          The screen within the area (E009).
      - id: zone
        type: u1
        -status: verified
        doc: |
          The zone of the world map, 0 to 11 (E007, E012).
      - id: party_size
        type: u1
        -status: verified
        doc: |
          How many are in the party, with the hero (E007).
      - id: position_x
        type: u2
        -status: verified
        doc: |
          The hero's place on the screen, from left to right (E009).
      - id: position_y
        type: u2
        -status: verified
        doc: |
          The hero's place on the screen, from top to bottom (E009).
      - id: party_characters
        type: u1
        enum: character
        repeat: expr
        repeat-expr: 6
        -status: verified
        doc: |
          The characters that the formation points to, 0xFF for an empty
          place. The game sorts the list when it loads a save (E007, E013).
      - id: formation
        type: u1
        repeat: expr
        repeat-expr: 6
        -status: verified
        doc: |
          For each place in the formation, an index into party_characters, or
          0xFF for nobody (E007).
      - id: unused_298
        size: 6
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E032).
      - id: companion
        type: u1
        enum: character
        -status: verified
        doc: |
          The character who walks behind the hero, or 0xFF for none. Scripts
          set only 0x6E, which is Teo, who has no record (E032).
      - id: unused_29f
        size: 1
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E032).
      - id: money
        type: u4
        -status: verified
        doc: |
          Potch. The menu shows its last seven digits. The game caps it at
          999,999 where it adds to it (E006, E009, E017).
      - id: party_item_count
        type: u1
        -status: verified
        doc: |
          How many of party_items are in use (E015).
      - id: party_items
        type: u1
        enum: item
        repeat: expr
        repeat-expr: 7
        -status: verified
        doc: |
          The party's shared items (E015).
      - id: must_stay
        type: u1
        enum: character
        repeat: expr
        repeat-expr: 6
        -status: verified
        doc: |
          The characters who can't be taken out of the party for now, 0xFF for
          an empty place (E018).
      - id: on_world_map
        type: u1
        -status: verified
        doc: |
          1 on the world map, 0 in an area (E018).
      - id: unused_2b3
        size: 1
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E032).
      - id: last_script_sound
        type: u2
        -status: verified
        doc: |
          The number of the last sound or music that a script played (E029). No
          program reads it (E035).
      - id: unused_2b6
        size: 2
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E032).
      - id: castle_level
        type: u1
        -status: verified
        doc: |
          The castle's level, 0 without a castle, up to 4. Recruiting raises
          it to 2 at 25 characters, if flag 0x423 bit 1 is set, to 3 at 45,
          and to 4 at 90 (E018, E021).
      - id: books_given
        type: u1
        -status: verified
        doc: |
          The old books that the library has: bit 0 for Old Book Vol. 1, up to
          bit 7 for Vol. 8 (E020, E034).
      - id: paints_before
        type: u1
        -status: verified
        doc: |
          paints_given as it was when the painting program last started
          (E020).
      - id: paints_given
        type: u1
        -status: verified
        doc: |
          The paints that the painter has: bit 0 for item 0x63, Red paint, up
          to bit 6 for item 0x69, Pink paint. The game sets bit 7 when he has
          all seven (E020, E034).
      - id: unused_2bc
        size: 0x38
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E032).
      - id: shop_items
        type: u1
        repeat: expr
        repeat-expr: 32
        -status: verified
        doc: |
          Items that the castle's shops can offer, one bit each: byte ID div
          8, bit ID mod 8. Opening an item shop sets the bits of what it
          sells (E018, E029, E036).
      - id: unused_314
        size: 1
        -status: verified
        doc: |
          Not used. The vault would count item 0 here, which doesn't exist
          (E032).
      - id: vault
        type: u1
        repeat: expr
        repeat-expr: 179
        -status: verified
        doc: |
          How many of each item the castle's vault holds. Element n is item n
          + 1 (E014). The last one counts item 0xB3, which the vault never
          offers back (E040).
      - id: unused_3c8
        size: 0x4c
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E032).
      - id: event_flags
        type: u1
        repeat: expr
        repeat-expr: 236
        -status: verified
        doc: |
          Flags of the story, the talks, and the treasures, one bit each.
          event-flags.md describes the 699 that the game uses. The other
          1,189 are unused: the game carries them from one save to the next
          (E033).
      - id: unused_500
        size: 4
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E032).
      - id: temporary_flags
        type: u1
        repeat: expr
        repeat-expr: 20
        -status: verified
        doc: |
          Bits that the game clears when the hero enters another screen. Scripts
          use four, in 0x504 and 0x509 (E011, E029).
      - id: characters
        type: character_record
        size: 0x50
        repeat: expr
        repeat-expr: 78
        doc: |
          The record of each character who can fight. The order is the game's
          own: find a record by its ID.
      - id: recruitment
        type: recruitment
        size: 1
        repeat: expr
        repeat-expr: 110
        doc: |
          One byte for each character. Element n belongs to character n. The
          game counts only the first 108 (E032).
      - id: unused_1de6
        size: 0x12
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E032).
      - id: hero_name
        type: u1
        repeat: expr
        repeat-expr: 8
        -status: verified
        doc: |
          The hero's name, ended by 0. 0x10 is a space, 0x11 to 0x2A are a to
          z, and 0x2B to 0x44 are A to Z (E002, E007).
      - id: window_type
        type: u1
        -status: verified
        doc: |
          The menu window's frame, 0 to 4, where 1 to 4 come from the items
          Window setting 0 to 3 (E018, E034). A text that says
          the hero's or the castle's name sets it to 0 in RAM (E021).
      - id: window_color
        type: u1
        -status: verified
        doc: |
          The menu window's color, 0 to 7, in the order that the window menu
          shows them (E018, E034).
      - id: menu_sound
        type: u1
        enum: menu_sound
        -status: verified
        doc: |
          The sound of the menus (E018, E034).
      - id: unused_1e03
        size: 0x5
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E032).
      - id: castle_name
        type: u1
        repeat: expr
        repeat-expr: 8
        -status: verified
        doc: |
          The castle's name, coded as hero_name is (E021). All 0 before the
          castle has one.
      - id: play_time
        type: u4
        -status: verified
        doc: |
          The play time at the last save, in frames at 60 a second. The game
          counts on from it (E013). A text that says the hero's or the
          castle's name sets its lowest byte to 0 in RAM (E021).
      - id: message_speed
        type: u1
        enum: message_speed
        -status: verified
        doc: |
          The message speed (E015, E035).
      - id: window_opaque
        type: u1
        -status: verified
        doc: |
          1 for opaque windows, 0 for transparent ones (E015).
      - id: sound_mono
        type: u1
        -status: verified
        doc: |
          1 for mono, 0 for stereo (E015).
      - id: soul_eater_spells
        type: u1
        -status: verified
        doc: |
          How many spells of rune 1, Soul Eater, are unlocked, 0 to 4. RAM keeps
          the count in the rune's own record, and saving copies it here (E029).
      - id: card_game_times
        type: u2
        repeat: expr
        repeat-expr: 4
        -status: verified
        doc: |
          The card game's best times, in frames at 60 a second, for 5, 7, 10,
          and 15 pairs (E021).
      - id: program_state
        type: program_state
        size: 0x1c4
        doc: |
          What the program was doing at the save, which the copy of RAM carries
          along. Loading rebuilds all but enemies_pointer and program_number
          (E015, E017, E029).
      - id: leftover_1fe4
        size: 0x1c
        -status: verified
        doc: |
          Means nothing, as leftover_20b. The checksum leaves it out (E027,
          E029).
  program_state:
    seq:
      - id: party_pointers
        type: u4
        repeat: expr
        repeat-expr: 6
        -status: verified
        doc: |
          Addresses of the party members' working memory (E029).
      - id: enemies_pointer
        type: u4
        -status: verified
        doc: |
          The address of the region's list of enemy groups, which the last fight
          set (E029, E034).
      - id: came_from
        type: u4
        -status: verified
        doc: |
          What ran before, coded as running is (E029).
      - id: running
        type: u4
        -status: verified
        doc: |
          1 for the world map, 2 for an area, 3 for a fight, 4 for another
          program, such as an army battle, and 5 or 0x63 for the game over. 0
          after loading (E029, E034).
      - id: program_number
        type: u4
        -status: verified
        doc: |
          The number of the last group of enemies, army battle, or other program
          (E017, E029, E034).
      - id: routines_pointer
        type: u4
        -status: verified
        doc: |
          The address of the program's table of routines (E029).
      - id: tasks_pointer
        type: u4
        -status: verified
        doc: |
          The address of the list of running tasks (E029).
      - id: fade_squares
        size: 0x28
        repeat: expr
        repeat-expr: 10
        -status: verified
        doc: |
          Two sets of five squares, drawn over the screen to fade it (E029).
      - id: fade_depth
        type: s2
        -status: verified
        doc: |
          The depth at which the squares are drawn (E029).
      - id: fade_on
        type: u1
        -status: verified
        doc: |
          1 while the squares are drawn (E029).
      - id: fade_brightness
        type: u1
        -status: verified
        doc: |
          The brightness of the fade, 0x80 for full (E015, E029).
  character_record:
    seq:
      - id: id
        type: u4
        enum: character
        -status: verified
        doc: |
          The character that the record is about. The game compares all 4
          bytes (E028).
      - id: hp_max
        type: u2
        -status: verified
        doc: |
          Maximum HP (E007).
      - id: hp
        type: u2
        -status: verified
        doc: |
          Current HP (E007).
      - id: magic_uses_0
        type: u1
        -status: verified
        doc: |
          0. The game writes it before the uses of levels 1 to 4, and never
          reads it (E031).
      - id: magic_uses
        type: u1
        repeat: expr
        repeat-expr: 4
        -status: verified
        doc: |
          Uses left of the rune's magic, levels 1 to 4 (E007).
      - id: level
        type: u1
        -status: verified
        doc: |
          The level (E007).
      - id: experience
        type: u2
        -status: verified
        doc: |
          Experience toward the next level (E007).
      - id: power
        type: u1
        -status: verified
        doc: |
          PWR (E007).
      - id: skill
        type: u1
        -status: verified
        doc: |
          SKL (E007).
      - id: defense
        type: u1
        -status: verified
        doc: |
          DEF (E007).
      - id: speed
        type: u1
        -status: verified
        doc: |
          SPD (E007).
      - id: magic
        type: u1
        -status: verified
        doc: |
          MGC (E007).
      - id: luck
        type: u1
        -status: verified
        doc: |
          LUK (E007).
      - id: status
        type: u2
        -status: verified
        doc: |
          Conditions: bit 0 is poison, and bits 1, 2, and 3 are one, two, and
          three balloons (E028). Bits 5 and 6 keep the character from acting
          in a fight, and the others do nothing. Inns set it to 0 (E041).
      - id: growth
        type: u1
        repeat: expr
        repeat-expr: 6
        -status: verified
        doc: |
          How the six stats grow, in the order above. The first one sets the
          growth of HP too (E028). The values are 0 to 14, and save-layout.md
          gives the gain for each (E038). Don't write more than 14: the game
          reads past the end of its tables.
      - id: unused_1e
        size: 1
        -status: verified
        doc: |
          Not used, although the HUD calls it the growth of HP. The game carries
          it from one save to the next (E028, E031).
      - id: item_count
        type: u1
        -status: verified
        doc: |
          How many of the item slots are in use (E007, E014).
      - id: items
        type: item_slot
        size: 4
        repeat: expr
        repeat-expr: 9
        doc: |
          The items that the character carries.
      - id: weapon_type
        type: u1
        -status: verified
        doc: |
          The kind of weapon, 0x01 to 0x4F (E009, E039). save-layout.md lists
          them.
      - id: weapon_level
        type: u1
        -status: verified
        doc: |
          The weapon's level (E007).
      - id: rune_piece_type
        type: u1
        -status: verified
        doc: |
          The kind of rune piece on the weapon: 0 none, 1 fire, 2 water, 3
          wind, 4 thunder, 5 earth (E028, E034).
      - id: rune_pieces
        type: u1
        repeat: expr
        repeat-expr: 5
        -status: verified
        doc: |
          Fire, water, wind, thunder, and earth pieces on the weapon, up to 9
          of one kind (E028, E034).
      - id: rune
        type: u1
        enum: rune
        -status: verified
        doc: |
          The rune that the character bears (E007, E039).
      - id: rune_locked
        type: u1
        -status: verified
        doc: |
          Not 0 when a rune shop can't take the rune off (E028).
      - id: unused_4e
        size: 2
        -status: verified
        doc: |
          Not used. The game carries it from one save to the next (E031).
  item_slot:
    seq:
      - id: item
        type: u2
        enum: item
        -status: verified
        doc: |
          The item (E007). The high byte is always 0, because no ID is above
          0xFF, but the game reads both bytes (E030).
      - id: worn_at
        type: u1
        -status: verified
        doc: |
          0 when it isn't worn, or the place where it is: 1 for the helmet, 2
          for armor, 3 for the shield, and 4 and 5 for the two others. Bit 7
          is set for an item that can't be taken off (E005, E028).
      - id: quantity
        type: u1
        -status: verified
        doc: |
          The quantity, for items that stack (E007).
  recruitment:
    seq:
      - id: value
        type: u1
        -status: verified
        doc: |
          Bit 0 is set for a character who was recruited, and bit 1 for one
          who is gone for good (E012, E016). Bits 4 to 7 get the number of
          the army battle where the character fell, 0 to 8 (E017, E021,
          E034). Bits 2 and 3 are unused (E034).
    instances:
      is_recruited:
        value: (value & 1) != 0
      is_gone:
        value: (value & 2) != 0
      is_active:
        value: (value & 3) == 1
        doc: The game counts these characters.
      fell_in_battle:
        value: value >> 4
enums:
  message_speed:
    0: fast
    1: normal
    2: slow
  menu_sound:
    0: normal
    1: voice
    2: animal
    3: wind
    4: percussion
  rune:
    0: none
    1: soul_eater
    2: fire
    3: water
    4: wind
    5: lightning
    6: earth
    7: resurrection
    8: boar
    9: shrike
    10: falcon
    11: hate
    12: trick
    13: clone
    14: double_beat
    15: killer
    16: counter
    17: spark
    18: hazy
    19: gale
    20: sunbeam
    21: holy
    22: fortune
    23: prosperity
    24: champions
    25: turtle
    26: phero
    27: rage
    28: flowing
    29: cyclone
    30: mother_earth
    31: thunder
    32: unnamed_32
    33: true_holy
  character:
    0: eileen
    1: cleo
    2: gremio
    3: camille
    4: kirkis
    5: mose
    6: pahn
    7: liukan
    8: hero
    9: sylvina
    10: sonya_shulen
    11: anji
    12: varkas
    13: ronnie_bell
    14: kuromimi
    15: krin
    16: kasim_hazil
    17: flik
    18: fukien
    19: futch
    20: gen
    21: humphrey
    22: kage
    23: kasumi
    24: kun_to
    25: kwanda_rosman
    26: luc
    27: mathiu
    28: milich_oppenheimer
    29: milia
    30: lepant
    31: sydonia
    32: tai_ho
    33: tengaar
    34: tesla
    35: viktor
    36: valeria
    37: warren
    38: yam_koo
    39: juppo
    40: kessler
    41: leonardo
    42: griffith
    43: kanak
    44: giovanni
    45: kimberly
    46: marie
    47: lorelai
    48: alen
    49: grenseal
    50: vincent_de_boule
    51: rubi
    52: morgan
    53: clive
    54: sarah
    55: fuma
    56: lotte
    57: esmeralda
    58: templeton
    59: hellion
    60: apple
    61: mina
    62: sheena
    63: hix
    64: crowley
    65: fu_su_lu
    66: eikei
    67: kamandol
    68: quincy
    69: meese
    70: maas
    71: mace
    72: moose
    73: blackman
    74: kreutz
    75: stallion
    76: meg
    77: joshua
    78: ledon
    79: taggart
    80: gon
    81: kirke
    82: max
    83: sancho
    84: georges
    85: rock
    86: melodye
    87: window
    88: gaspar
    89: onil
    90: zen
    91: kai
    92: sergei
    93: hugo
    94: ivanov
    95: sansuke
    96: jabba
    97: viki
    98: qlon
    99: jeane
    100: kasios
    101: antonio
    102: lester
    103: marco
    104: chapman
    105: chandler
    106: leon_silverberg
    107: pesmerga
    108: ted
    109: odessa
    255: none
  item:
    0: none
    1: bandanna
    2: headband
    3: pointed_hat
    4: half_helmet
    5: head_gear
    6: full_helmet
    7: silver_hat
    8: horned_helmet
    9: robe
    10: tunic
    11: leather_coat
    12: brass_armor
    13: guard_robe
    14: karate_uniform
    15: leather_armor
    16: half_armor
    17: magic_robe
    18: ninja_suit
    19: dragon_armor
    20: master_robe
    21: full_armor
    22: taikioku_wear
    23: master_garb
    24: windspun_armor
    25: medicine
    26: antitoxin
    27: wooden_shoes
    28: boots
    29: toe_shoes
    30: wing_boots
    31: earth_boots
    32: gloves
    33: gauntlet
    34: silverlet
    35: goldlet
    36: mangosh
    37: power_gloves
    38: cape
    39: fur_cape
    40: cape_of_darkness
    41: crimson_cape
    42: circlet
    43: blue_ribbon
    44: feather
    45: silver_ring
    46: leggings
    47: shoulder_pads
    48: emblem
    49: star_earrings
    50: rose_brooch
    51: guard_ring
    52: speed_ring
    53: power_ring
    54: necklace
    55: silver_necklace
    56: gold_necklace
    57: fire_rune_piece
    58: water_rune_piece
    59: wind_rune_piece
    60: thunder_rune_piece
    61: earth_rune_piece
    62: fire_crystal
    63: water_crystal
    64: wind_crystal
    65: lightning_crystal
    66: earth_crystal
    67: wooden_shield
    68: steel_shield
    69: chaos_shield
    70: earth_shield
    71: needle
    72: mega_medicine
    73: escape_talisman
    74: power_rune_piece
    75: skill_rune_piece
    76: defense_rune_piece
    77: magic_rune_piece
    78: speed_rune_piece
    79: fortune_rune_piece
    80: dragon_seal_incense
    81: blinking_mirror
    82: suiko_map
    83: sacrificial_buddha
    84: astral_conclusions
    85: earrings
    86: running_water_root
    87: fake_orders
    88: fire_spear
    89: moonlight_grass
    90: mathius_letter
    91: sound_setting_0
    92: sound_setting_1
    93: sound_setting_2
    94: sound_setting_3
    95: window_setting_0
    96: window_setting_1
    97: window_setting_2
    98: window_setting_3
    99: red_paint
    100: blue_paint
    101: yellow_paint
    102: green_paint
    103: white_paint
    104: black_paint
    105: pink_paint
    106: old_book_vol_1
    107: old_book_vol_2
    108: old_book_vol_3
    109: old_book_vol_4
    110: old_book_vol_5
    111: old_book_vol_6
    112: old_book_vol_7
    113: old_book_vol_8
    114: failure_urn
    115: octopus_urn
    116: vase
    117: wide_urn
    118: persian_lamp
    119: blue_dragon_urn
    120: celadon_urn
    121: black_urn
    122: fine_bone_china
    123: hex_doll
    124: japanese_dish
    125: chinese_dish
    126: peeing_boy
    127: bonsai
    128: knight_statue
    129: goddess_statue
    130: graffiti
    131: flower_painting
    132: lovers_garden
    133: landscape_painting
    134: beauties_of_nature
    135: boar_crystal
    136: shrike_crystal
    137: falcon_crystal
    138: flame_crystal
    139: trick_crystal
    140: clone_crystal
    141: double_beat_crystal
    142: killer_crystal
    143: counter_crystal
    144: spark_crystal
    145: hazy_crystal
    146: gale_crystal
    147: sunbeam_crystal
    148: holy_crystal
    149: fortune_crystal
    150: prosperity_crystal
    151: champions_crystal
    152: turtle_crystal
    153: phero_crystal
    154: nameless_urn
    155: opal
    156: soap
    157: soy_sauce
    158: salt
    159: yardstick
    160: sugar
    161: red_flower_seeds
    162: blue_flower_seeds
    163: yellow_flower_seeds
    164: resurrection_crystal
    165: rage_crystal
    166: flowing_crystal
    167: cyclone_crystal
    168: mother_earth_crystal
    169: thunder_crystal
    170: junk
    171: sound_crystal
    172: window_crystal
    173: war_scroll
    174: binoculars
    175: kirinji
    176: prodigy
    177: blueprint
    178: copper_axe
    179: mathius_letter_2
