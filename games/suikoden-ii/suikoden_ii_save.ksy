meta:
  id: suikoden_ii_save
  title: Suikoden II save (SLUS-00958), version 1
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
    -status: hypothesized
    doc: |
      The title frame of the memory card format: "SC", 0x13 for three icon
      frames, and 2 for the block count. The title reads SUIKODEN2, the file's
      number, the hero's level, and the play time, in full-width characters.
      The palette is at 0x60 (E002, E003).
  - id: icons
    size: 0x180
    -status: hypothesized
    doc: |
      Three icon frames. The code has a second set for some saves (E003).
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
    -status: hypothesized
    doc: |
      A copy of convoy. The load menu doesn't show it (E003).
  - id: unknown_214
    size: 0x2
    -status: unknown
    doc: |
      0 in the first save.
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
    -status: hypothesized
    doc: |
      A copy of the name of Suikoden's hero (E003).
  - id: leftover_225
    size: 0x5b
    -status: verified
    doc: |
      Means nothing: the game never writes it, so it holds what the memory
      held before (E003, E004).
  - id: unknown_280
    size: 0x7e4
    -status: unknown
    doc: |
      The first bytes of the copy of RAM. Most of it holds tables that look
      like fixed data (E003).
  - id: characters
    type: character_record
    repeat: expr
    repeat-expr: 83
    doc: |
      The record of each character ID from 1 (E003, E004, E005).
  - id: unknown_1610
    size: 0x27
    -status: unknown
    doc: |
      Partly nonzero from the first save on.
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
    -status: hypothesized
    doc: |
      The character IDs in the convoy (E003).
  - id: unknown_163f
    size: 0x3
    -status: unknown
    doc: |
      0 in the first save.
  - id: party_pointers
    type: u4
    repeat: expr
    repeat-expr: 6
    -status: hypothesized
    doc: |
      A RAM address for each party member. The game set the addresses again
      after a save was loaded (E004).
  - id: unknown_165a
    size: 0x26
    -status: unknown
    doc: |
      0 in the first save.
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
  - id: unknown_16c6
    size: 0x4
    -status: unknown
    doc: |
      0 in the first save.
  - id: money
    type: u4
    -status: verified
    doc: |
      Money, in potch (E004).
  - id: minute_marks
    type: u2
    repeat: expr
    repeat-expr: 3
    -status: hypothesized
    doc: |
      Three times in minutes of play. Loading a save with a later play time
      set the third to that time (E004).
  - id: unknown_16d4
    size: 0x33e
    -status: unknown
    doc: |
      0 in the first save.
  - id: hero_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: verified
    doc: |
      The hero's name (E004).
  - id: names
    type: name
    repeat: expr
    repeat-expr: 6
    doc: |
      More 9-byte names. The guide says that three are the names used in
      Greenhill (E003).
  - id: unknown_1a51
    size: 0x45
    -status: unknown
    doc: |
      Partly nonzero in the first save.
  - id: mcdohl_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: hypothesized
    doc: |
      The name of Suikoden's hero (E003).
  - id: castle_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: hypothesized
    doc: |
      The name of the castle.
  - id: old_castle_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: hypothesized
    doc: |
      The name of the castle in Suikoden.
  - id: army_name
    type: u1
    repeat: expr
    repeat-expr: 9
    -status: hypothesized
    doc: |
      The name of the army.
  - id: unknown_1aba
    size: 0x95
    -status: unknown
    doc: |
      Partly nonzero in the first save.
  - id: storehouse
    type: untested_item
    repeat: expr
    repeat-expr: 60
    doc: |
      The items in the castle's storehouse.
  - id: unknown_1bc7
    size: 0x49
    -status: unknown
    doc: |
      0 in the first save.
  - id: zone
    type: u2
    -status: hypothesized
    doc: |
      The zone. The world map is 12 (E003).
  - id: area
    type: u2
    -status: verified
    doc: |
      The area within the zone (E004).
  - id: unknown_1c14
    size: 0x2
    -status: unknown
    doc: |
      0 in the first save.
  - id: screen
    type: u2
    -status: verified
    doc: |
      The screen within the area (E004).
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
  - id: unknown_1c1c
    size: 0x8
    -status: unknown
    doc: |
      0 in the first save, and 1 at 0x1C1C after some changes of area.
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
  - id: unknown_1c2a
    size: 0xb
    -status: unknown
    doc: |
      Partly nonzero in the first save.
  - id: file_index
    type: u1
    -status: verified
    doc: |
      The game sets it to the place of the loaded file in the list, from 0
      (E003, E004).
  - id: unknown_1c36
    size: 0x36e
    -status: unknown
    doc: |
      Partly nonzero in the first save.
  - id: unknown_1fa4
    size: 0x4
    -status: unknown
    doc: |
      Two numbers that the game writes when it saves and loads (E003).
  - id: unknown_1fa8
    size: 0x3b
    -status: unknown
    doc: |
      0 in the first save.
  - id: recruitment
    type: u1
    repeat: expr
    repeat-expr: 122
    -status: hypothesized
    doc: |
      One byte for each character ID from 1 (E003).
  - id: unknown_205d
    size: 0x4c
    -status: unknown
    doc: |
      Partly nonzero in the first save.
  - id: event_flags
    size: 0x127
    -status: hypothesized
    doc: |
      Flag byte N of the scripts is at 0x20A9 + N (E003).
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
        -status: hypothesized
        doc: |
          The ID of the head's rune. The status page didn't show it at level 2
          (E005).
      - id: right_rune
        type: u1
        -status: verified
        doc: |
          The ID of the right hand's rune (E005).
      - id: left_rune
        type: u1
        -status: hypothesized
        doc: |
          See head_rune.
      - id: helmet
        type: u1
        -status: hypothesized
        doc: |
          The ID of the helmet.
      - id: armor
        type: u1
        -status: hypothesized
        doc: |
          The ID of the armor.
      - id: shield
        type: u1
        -status: hypothesized
        doc: |
          The ID of the shield.
      - id: items
        type: untested_item
        repeat: expr
        repeat-expr: 3
        doc: |
          What the character carries or wears in the three free places.
      - id: unknown_21
        size: 0x3
        -status: unknown
        doc: |
          Differs between characters, and not 0 in most.
  item:
    doc: |
      An item: its ID, then its category and its quantity (E004).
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
  untested_item:
    doc: |
      An item: its ID, then its category and its quantity.
    seq:
      - id: item_id
        type: u1
        -status: hypothesized
        doc: |
          The ID within the category, 0 for an empty place.
      - id: kind
        type: u1
        -status: hypothesized
        doc: |
          The high 4 bits pick the category, such as 0 for medicine and 1 for
          helmets. For medicine, the low 4 bits hold the quantity.
  name:
    seq:
      - id: letters
        type: u1
        repeat: expr
        repeat-expr: 9
        -status: hypothesized
        doc: |
          Coded as hero_name is.
