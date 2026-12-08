meta:
  id: hmbtn_save_image
  title: Harvest Moon - Back to Nature save image (SLUS-01115), version 2
  ks-version: '0.11'
  endian: le
doc: |
  The save image of a Harvest Moon: Back to Nature save, from the North
  American release, SLUS-01115: the 127 data bytes of each of the save's
  chunks 5 to 255, joined in order, 31,877 bytes. See hmbtn_save for how to
  get it from a save. Image offset i is at save offset
  0x280 + 128 * (i div 127) + (i mod 127).

  The game builds the image by copying fixed regions of RAM and one record
  for each villager (E012, E014). Each region type below is one such copy,
  so an offset inside a region is the field's RAM address minus the
  region's RAM address. The regions' order and sizes are hypothesized; each
  field's own doc gives its status, and save-layout.md gives the evidence.

  Fields marked verified were changed in an edited save and read back on
  the game's screens. Hypothesized fields fit the evidence but weren't
  confirmed that way.
doc-ref:
  - https://github.com/coalslav/hmbtn-decomp
seq:
  - id: animals
    type: animals
    size: 0x1f34
    doc: Image offset 0x0000, from RAM 0x800742EC.
  - id: villagers
    type: villager
    size: 14
    repeat: expr
    repeat-expr: 37
    doc: |
      Image offset 0x1F34. Element n is the villager with index n; see the
      villager_index enum. Not a copy of one RAM region (E012).
  - id: unknown_213a
    -status: unknown
    size: 2
    doc: Image offset 0x213A. Unknown.
  - id: unknown_213c
    -status: unknown
    size: 0xf0
    doc: Image offset 0x213C, from RAM 0x8004FD6C. Unknown.
  - id: unknown_222c
    -status: unknown
    size: 0x30
    doc: Image offset 0x222C, from RAM 0x8004FF4C. Unknown.
  - id: unknown_225c
    -status: unknown
    size: 0x30
    doc: |
      Image offset 0x225C, from RAM 0x8006C840. Part of the region that the
      decompilation calls flags. Unknown.
  - id: event_flags
    type: event_flags
    size: 0x94
    doc: |
      Image offset 0x228C, from RAM 0x8006C870. The event flags (E021,
      E022).
  - id: clock_and_farm
    type: clock_and_farm
    size: 0xd40
    doc: Image offset 0x2320, from RAM 0x80070CC0.
  - id: player
    type: player
    size: 0x3fc
    doc: Image offset 0x3060, from RAM 0x80071A00.
  - id: field_tiles
    -status: unknown
    size: 0x2328
    doc: |
      Image offset 0x345C, from RAM 0x80071DFC. The decompilation calls it
      the field tiles. Unknown.
  - id: unknown_5784
    -status: unknown
    size: 0x188
    doc: Image offset 0x5784, from RAM 0x80074124. Unknown.
  - id: requests
    -status: unknown
    size: 0x40
    doc: |
      Image offset 0x590C, from RAM 0x800742AC. The decompilation calls it
      requests. Unknown.
  - id: unknown_594c
    -status: unknown
    size: 0x74
    doc: Image offset 0x594C, from RAM 0x8007A5C4. Unknown.
  - id: harvest_sprites
    type: harvest_sprite
    size: 0xf8
    repeat: expr
    repeat-expr: 7
    doc: |
      Image offset 0x59C0, from RAM 0x8007A638, in the order Chef, Nappy,
      Timid, Hoggy, Staid, Bold, and Aqua (E015).
  - id: weather_options_weddings
    -status: unknown
    size: 0x178
    doc: |
      Image offset 0x6088, from RAM 0x8007AD00. The decompilation calls it
      weather, options, and rival weddings. Unknown.
  - id: days
    -status: unknown
    size: 0x108
    doc: |
      Image offset 0x6200, from RAM 0x8007AE78. The decompilation calls it
      days. Unknown.
  - id: unknown_6308
    -status: unknown
    size: 0x24
    doc: Image offset 0x6308, from RAM 0x8007AF80. Unknown.
  - id: family
    -status: unknown
    size: 0x34
    doc: |
      Image offset 0x632C, from RAM 0x8007AFA4. The decompilation calls it
      family. Unknown.
  - id: ending
    -status: unknown
    size: 0x18
    doc: |
      Image offset 0x6360, from RAM 0x8007AFD8. The decompilation calls it
      ending. Unknown.
  - id: padding
    -status: unknown
    size: 0x190c
    doc: |
      Image offsets 0x6378 to 0x7C83. Zero in every save seen. Unknown.
  - id: last_byte
    -status: unknown
    type: u1
    doc: |
      Image offset 0x7C84, save offset 0x7FFE. Changed in every new save
      of E004 and E005. Unknown.
types:
  animals:
    doc: |
      The animal region, from RAM 0x800742EC. The record sizes and order
      come from the decompilation; E018 and E019 confirmed the first two
      chicken records, the first two cow and sheep records, and the horse.
    seq:
      - id: chickens
        type: animal
        size: 0xb4
        repeat: expr
        repeat-expr: 10
        doc: Image offset 0x0000. Verified for the first two (E018).
      - id: livestock
        type: animal
        size: 0xb8
        repeat: expr
        repeat-expr: 20
        doc: |
          Cows and sheep, image offset 0x0708. Verified for the first two
          (E019).
      - id: pond
        -status: unknown
        size: 0x190
        doc: |
          Image offset 0x1568. The decompilation puts a pond record here.
          Unknown.
      - id: dog
        type: animal
        size: 0xf0
        doc: Image offset 0x16F8.
      - id: horse
        type: animal
        size: 0xf0
        doc: Image offset 0x17E8. Verified (E019).
      - id: unknown_18d8
        -status: unknown
        size-eos: true
        doc: Image offsets 0x18D8 to 0x1F33. Unknown.
  animal:
    doc: |
      One animal's record. Its first bytes follow the shared actor record
      of the decompilation.
    seq:
      - id: kind
        -status: verified
        type: u2
        enum: animal_kind
        doc: |
          0 for an empty record. Verified for chickens, cows, sheep, and the
          horse (E018, E019).
      - id: unknown_2
        -status: unknown
        type: u2
      - id: name
        -status: verified
        type: u2
        repeat: expr
        repeat-expr: 9
        doc: |
          One 2-byte code per character: capital letters count from 0 for
          A, and small letters from 0x20 for a. 0xFFFF ends the name and
          fills the rest. Verified for chickens, cows, sheep, and the horse
          (E017, E018, E019).
      - id: hearts
        -status: [verified, hypothesized]
        type: u2
        doc: |
          Byte 0x16. The farm status screens show one heart for each 25.
          Verified for chickens, cows, sheep, the horse, and the dog (E015,
          E018, E019). Only values up to 255 were tested, so the high
          byte is hypothesized.
      - id: rest
        -status: unknown
        size-eos: true
        doc: |
          Bytes 0x18 on. The 6 bytes from 0x1A may be a date, and later
          bytes may be a position (E017, E019). Unknown.
  villager:
    seq:
      - id: birthday
        -status: unknown
        type: u2
        repeat: expr
        repeat-expr: 2
        doc: |
          The decompilation calls these 4 bytes the birthday. The values
          fit a season and a day counted from 0 (E012). Unknown.
      - id: friendship
        -status: unknown
        type: u2
        doc: The decompilation calls it friendship. Unknown.
      - id: affection
        -status: hypothesized
        type: u2
        doc: |
          Byte 6. For Karen, Ann, Elli, Mary, and Popuri, the heart in her
          dialogue changes color at 5,000, 20,000, 30,000, 40,000, 50,000,
          and 60,000. Verified for those five (E020); the exact thresholds
          are hypothesized.
      - id: unknown_8
        -status: unknown
        size: 6
        doc: Three more 2-byte values in the decompilation. Unknown.
  event_flags:
    doc: |
      The event flags, from RAM 0x8006C870: 37 words of 32 bits, one bit for
      each of the 1,184 flags. Flag n is bit (n mod 32) of word (n div 32),
      so it is bit (n mod 8) of byte (n div 8). The layout comes from the
      decompilation, and the flags below were checked against saves (E021,
      E022). Each mask instance holds one bit for each flag of its group,
      the group's first flag in bit 0. The game sets the date and weather
      flags at the start of each day, so they can disagree with an edited
      date until the next morning (E021).
    seq:
      - id: words
        -status: hypothesized
        type: u4
        repeat: expr
        repeat-expr: 37
    instances:
      weekday_mask:
        value: (words[0] >> 11) & 0x7f
        doc: |
          Flags 0x0B to 0x11, one for each weekday from Sunday. The game sets
          only today's. Verified for Sunday, Tuesday, Wednesday, Thursday, and
          Saturday (E021, E022).
      weather_mask:
        value: (words[0] >> 18) & 0x1f
        doc: |
          Flags 0x12 to 0x16, one for each kind of weather: sunny, rain, and,
          in the decompilation, snow, storm, and blizzard. The game sets only
          the flag of today's weather value, at image offset 0x6088. Verified
          for values 0 and 1 (E021); their names are hypothesized.
      season_mask:
        value: (words[0] >> 23) & 0xf
        doc: |
          Flags 0x17 to 0x1A, one for each season from Spring. The game sets
          only this season's. Verified for Spring, Fall, and Winter (E021,
          E022).
      single:
        value: ((words[0] >> 27) & 1) == 1
        doc: |
          Flag 0x1B, set while the player isn't married, in the
          decompilation. Set in every save seen. Hypothesized.
      dated_event_today:
        value: ((words[1] >> 11) & 1) == 1
        doc: |
          Flag 0x2B, set on a day with a dated event, in the decompilation.
          It was set on the 1st of Spring (E022). Hypothesized.
      day_mask:
        value: ((words[3] >> 24) & 0xff) | ((words[4] & 0x3fffff) << 8)
        doc: |
          Flags 0x78 to 0x95, one for each day of the season from the 1st.
          The game sets only today's. Verified for the 1st, 3rd to 5th, 11th,
          and 21st (E021, E022).
      first_year:
        value: ((words[4] >> 22) & 1) == 1
        doc: |
          Flag 0x96, set during the first year. The game clears it when the
          year changes, not when you edit the year. Verified (E021, E022).
      girls_affection_mask:
        value: words[7] & 0x1f
        doc: |
          Flags 0xE0 to 0xE4, for Karen, Ann, Elli, Mary, and Popuri. Each
          night, the game sets a girl's flag once her affection is more than
          1,500. Verified (E021, E022).
  clock_and_farm:
    doc: The clock and farm region, from RAM 0x80070CC0.
    instances:
      year:
        -status: verified
        pos: 0x30
        type: u2
        doc: Image offset 0x2350. Counted from 0. Verified (E013, E015).
      season:
        -status: verified
        pos: 0x32
        type: u2
        enum: season
        doc: Image offset 0x2352. Verified (E013, E015).
      day:
        -status: verified
        pos: 0x34
        type: u2
        doc: |
          Image offset 0x2354. The day of the season, counted from 0.
          Verified (E013, E015).
      weekday:
        -status: verified
        pos: 0x36
        type: u2
        enum: weekday
        doc: Image offset 0x2356. Verified (E013, E015).
      lumber:
        -status: verified
        pos: 0x78
        type: u2
        doc: Image offset 0x2398. Verified (E015).
      fodder:
        -status: verified
        pos: 0x7a
        type: u2
        doc: Image offset 0x239A. Verified (E015).
      fish_food:
        -status: verified
        pos: 0x7e
        type: u2
        doc: Image offset 0x239E. Verified (E015).
      chicken_feed:
        -status: verified
        pos: 0x80
        type: u2
        doc: Image offset 0x23A0. Verified (E015).
      toolbox:
        pos: 0x202
        type: stored_item
        repeat: expr
        repeat-expr: 5
        doc: |
          Image offset 0x2522. The toolbox's first five slots, which held the
          five farm tools. Verified for these slots (E016). How many slots
          the toolbox has is unknown.
      shipped:
        -status: verified
        pos: 0x504
        type: u2
        repeat: expr
        repeat-expr: 21
        doc: |
          Image offset 0x2824. How many of each item you shipped, in the
          order the "Amount shipped" page shows them: turnip, potato,
          cucumber, strawberry, cabbage, tomato, corn, onion, pumpkin,
          pineapple, eggplant, carrot, sweet potato, spinach, green pepper,
          egg, milk, wool, mayonnaise, cheese, and yarn. Verified (E014,
          E015); the item names come from the page's icons and are
          hypothesized.
      earnings:
        -status: [verified, verified, hypothesized, hypothesized]
        pos: 0x53c
        type: u4
        doc: |
          Image offset 0x285C. This month's earnings. Verified (E015).
          The values tested fit in 2 bytes, so the size, 4 bytes, comes
          from the cheat codes and is hypothesized.
      expenses:
        -status: hypothesized
        pos: 0x540
        type: u2
        doc: |
          Image offset 0x2860. This month's expenses. Hypothesized (E017);
          the field may be wider than 2 bytes.
  stored_item:
    doc: |
      One stored item, as the toolbox keeps it. The decompilation uses the
      same 6-byte record for the rucksack, boxes, and fridge.
    seq:
      - id: item_id
        -status: verified
        type: u2
        doc: 0 for an empty slot. Verified for the farm tools (E016).
      - id: unknown_2
        -status: unknown
        size: 4
    instances:
      is_farm_tool:
        value: item_id >= 1 and item_id <= 25
      tool_kind:
        value: (item_id - 1) / 5
        enum: tool_kind
        if: is_farm_tool
        doc: Verified (E016).
      tool_tier:
        value: (item_id - 1) % 5
        enum: tool_tier
        if: is_farm_tool
        doc: The upgrade level. Verified (E016).
  player:
    doc: The player region, from RAM 0x80071A00.
    instances:
      tool_skill:
        -status: verified
        pos: 0x40
        type: u2
        repeat: expr
        repeat-expr: 5
        doc: |
          Image offset 0x30A0. Each tool's skill, in tool_kind order: the
          "Level" page shows 6,000 as 100%. Verified (E015).
      money:
        -status: verified
        pos: 0x5c
        type: u4
        doc: |
          Image offset 0x30BC. The farm status screen shows at most
          9,999,999. Verified (E009, E015).
      medals:
        -status: [verified, verified, hypothesized, hypothesized]
        pos: 0x60
        type: u4
        doc: |
          Image offset 0x30C0. The horse race shows the value. Verified
          (E020). The values tested fit in 2 bytes, so the size, 4 bytes,
          comes from the cheat codes and is hypothesized.
      position:
        -status: hypothesized
        pos: 0x100
        type: s4
        repeat: expr
        repeat-expr: 3
        doc: |
          Image offset 0x3160. The farmer's X, height, and Z. Verified in
          live RAM (E010, E011); every save seen holds the position after
          loading, so its meaning in the save is hypothesized.
  harvest_sprite:
    seq:
      - id: unknown_0
        -status: unknown
        size: 0x16
      - id: hearts
        -status: verified
        type: u1
        doc: |
          Byte 0x16. The "Help" page shows one heart for each 25. Verified
          for values up to 255 (E015); its size, 1 byte, is hypothesized.
      - id: rest
        -status: unknown
        size-eos: true
enums:
  animal_kind:
    0: none
    0x107:
      id: dog
      doc: Seen in the dog's record (E019). Hypothesized.
    0x109:
      id: chicken
      doc: Verified (E018).
    0x15e:
      id: pony
      doc: From the decompilation. Hypothesized.
    0x15f:
      id: horse
      doc: Verified (E019).
    0x160:
      id: calf
      doc: From the decompilation. Hypothesized.
    0x161:
      id: young_cow
      doc: From the decompilation. Hypothesized.
    0x162:
      id: cow
      doc: Verified (E019).
    0x164:
      id: lamb
      doc: From the decompilation. Hypothesized.
    0x165:
      id: sheep
      doc: Verified (E019).
  villager_index:
    3: karen
    7: ann
    9: elli
    14: mary
    20: popuri
  season:
    0: spring
    1: summer
    2: fall
    3: winter
  weekday:
    0: sunday
    1: monday
    2: tuesday
    3: wednesday
    4: thursday
    5: friday
    6: saturday
  tool_kind:
    0: sickle
    1: hoe
    2: ax
    3: hammer
    4: watering_can
  tool_tier:
    0: basic
    1: copper
    2: silver
    3: gold
    4: mystrile
