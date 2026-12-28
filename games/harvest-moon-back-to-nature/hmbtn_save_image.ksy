meta:
  id: hmbtn_save_image
  title: Harvest Moon - Back to Nature save image (SLUS-01115), version 9
  license: CC0-1.0
  ks-version: '0.11'
  endian: le
doc: |
  The save image of a Harvest Moon: Back to Nature save, from the North
  American release, SLUS-01115: the 127 data bytes of each of the save's
  chunks 5 to 255, joined in order, 31,877 bytes. See hmbtn_save for how to
  get it from a save. Image offset i is at save offset
  0x280 + 128 * (i div 127) + (i mod 127).

  The game builds the image by copying fixed regions of RAM and one record
  for each villager (E012, E014). The decompilation's save code gives the
  order and size of every copy, and the type of each region; E023 found
  each region in RAM byte for byte. Each top-level field below is one such
  copy, so a field's RAM address is the RAM address of its copy plus the
  field's offset in it.

  Each field has a -status key: verified, hypothesized, or unknown. Fields
  marked verified were changed in an edited save and read back on the
  game's screens. Most other fields and their names come from the
  decompilation, and stay hypothesized until an experiment confirms them.
  Offsets in a field's doc count from the start of its type, unless the doc
  says image offset.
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
      villager_index enum. The save code builds each record from six values
      of the villager's live record, so this isn't a copy of one RAM region
      (E012). The live records start at RAM 0x80076220, 0x1D4 bytes each,
      with friendship at byte 2 and affection at byte 4 (E027).
  - id: pad_213a
    size: 2
    -status: verified
    doc: |
      Image offset 0x213A. Padding in the decompilation's save type, which
      the save code doesn't write. Zero in every save seen (E023).
      A save with junk in every padding byte loaded normally, no junk was
      anywhere in RAM after the load, and the next save held zero (E037).
  - id: estate_run_16
    type: estate_record
    repeat: expr
    repeat-expr: 10
    doc: |
      Image offset 0x213C, 0xF0 bytes. A copy of the 10 records that the
      runs table's entry 16 points to: RAM 0x8004FD6C in every save seen
      (E012, E023). The eggs laid in the coop, one record for each chicken's
      slot: each night, a chicken fed the day before lays an egg in the
      record of its index, at its place and position. The load and the save
      keep the records as they are, and the egg shows in the coop until the
      farmer picks it up (E051).
  - id: stamps
    type: estate_record
    repeat: expr
    repeat-expr: 2
    doc: |
      Image offset 0x222C, 0x30 bytes. A copy of the 2 records that the runs
      table's entry 18 points to: RAM 0x8004FF4C in every save seen (E012,
      E023). The decompilation calls them the stamps: the shipping basket
      that the farmer sets down, then the ball that he throws for the dog.
      The load and the save keep them as they are, and an enabled record's
      item shows at its place and position (E051).
  - id: state_head
    type: state_head
    doc: |
      Image offset 0x225C, 0x18 bytes, from RAM 0x8006C838, the start of the
      game's state (E023).
  - id: table_pointers
    type: table_pointers
    doc: |
      Image offset 0x2274, 0x18 bytes, from RAM 0x8006C858. The 8 bytes of
      RAM between this copy and the last one aren't saved (E023).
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
    type: field_tile
    repeat: expr
    repeat-expr: 1125
    doc: |
      Image offset 0x345C, 0x2328 bytes, from RAM 0x80071DFC. The farm's
      field, 25 rows of 45 tiles, row by row: tile (row r, column c) is
      tile 45r + c, with its centre at X -4200 + 400c, Z 1400 - 400r
      (E029).
  - id: greenhouse_tiles
    type: field_tile
    repeat: expr
    repeat-expr: 49
    doc: |
      Image offset 0x5784, 0x188 bytes, from RAM 0x80074124. The
      greenhouse, 7 rows of 7 tiles, row by row,
      with the centre of tile (0, 0) at X -1420, Z 1020. Tiles 0, 8, and
      48 grew overnight as field tiles do, with the greenhouse at level 1,
      and rain didn't water them (E029). Crops picked from six tiles
      confirmed the positions (E080).
  - id: requests
    type: requests
    doc: Image offset 0x590C, 0x40 bytes, from RAM 0x800742AC.
  - id: runs
    type: runs
    doc: |
      Image offset 0x594C, 0x74 bytes, from RAM 0x8007A5C4. The table of the
      estate's record runs.
  - id: harvest_sprites
    type: helper
    size: 0xf8
    repeat: expr
    repeat-expr: 7
    doc: |
      Image offset 0x59C0, from RAM 0x8007A638, in the order Chef, Nappy,
      Timid, Hoggy, Staid, Bold, and Aqua (E015). Byte 0x16 of each record,
      its hearts, is verified (E015), and so are the name and the job days,
      on the "Help" page (E037), the kind and the birthday (E038), and the
      fields after the head but byte 0xC4 (E041), so each field keeps its
      own status.
  - id: world
    type: world
    doc: |
      Image offset 0x6088, 0x4C bytes, from RAM 0x8007AD00: the weather,
      the options, and the rival couples' weddings.
  - id: pad_60d4
    size: 0x12c
    -status: verified
    doc: |
      Image offsets 0x60D4 to 0x61FF. Padding in the decompilation's save
      type, which the save code doesn't write: the horse race bets and the
      minigame results that follow the weather in RAM aren't saved. Zero in
      every save seen, though the RAM behind it wasn't (E023).
      A save with junk in every padding byte loaded normally, no junk was
      anywhere in RAM after the load, and the next save held zero (E037).
  - id: days
    type: day_counts
    doc: Image offset 0x6200, 0x108 bytes, from RAM 0x8007AE78.
  - id: sky_tint
    type: sky_tint
    doc: Image offset 0x6308, 0x24 bytes, from RAM 0x8007AF80.
  - id: family
    type: family
    doc: Image offset 0x632C, 0x34 bytes, from RAM 0x8007AFA4.
  - id: ending
    type: ending
    doc: Image offset 0x6360, 0x18 bytes, from RAM 0x8007AFD8.
  - id: padding
    size: 0x190c
    -status: verified
    doc: |
      Image offsets 0x6378 to 0x7C83. Past the end of the decompilation's
      save type, so the game doesn't write it, and the game zeroes the
      whole save buffer before each save, so it's always zero. Zero in every
      complete save seen (E023, E024).
      A save with junk in every padding byte loaded normally, no junk was
      anywhere in RAM after the load, and the next save held zero (E037).
  - id: last_byte
    type: u1
    -status: verified
    doc: |
      Image offset 0x7C84, save offset 0x7FFE. The decompilation writes a
      random value from 0 to 255 here each time it saves, and never reads
      it. It changed in every new save of E004 and E005, and a save with
      0x5A here loaded normally and saved 0xCB next (E037).
types:
  animals:
    doc: |
      The animal region, from RAM 0x800742EC, in the order of the
      decompilation's animal type. E018, E019, and E028 confirmed the first
      four chicken records, the first seven cow and sheep records, the
      horse, and the pond, and E028 the fields that each night updates.
    seq:
      - id: chickens
        type: chicken
        repeat: expr
        repeat-expr: 10
        doc: Image offset 0x0000. Verified for the first four (E018, E028).
      - id: livestock
        type: livestock
        repeat: expr
        repeat-expr: 20
        doc: |
          Cows and sheep, image offset 0x0708. Verified for the first seven
          (E019, E028).
      - id: pond
        type: pond
        doc: Image offset 0x1568. Verified for the first three fish (E028).
      - id: pad_16f6
        size: 2
        -status: verified
        doc: |
          Image offset 0x16F6. Padding, in the decompilation. The game loads
          it and saves it unchanged: junk stayed through a day and a night
          (E052).
      - id: dog
        type: pet
        doc: |
          Image offset 0x16F8. Its hearts and training were verified (E015,
          E028), and its kind and name (E040).
      - id: horse
        type: pet
        doc: Image offset 0x17E8. Verified (E019, E028).
      - id: field_actions
        type: field_action
        repeat: expr
        repeat-expr: 6
        -status: verified
        doc: |
          Image offset 0x18D8. The decompilation's farm actions: the visitors
          and items that the game places in the current area, such as the
          ranch's cows and sheep, kinds 0x162 and 0x165, a stray dog, 0x15B,
          which comes to the farm in the evening, or a bug the farmer
          caught, such as a cricket, 0x118. When the farm starts, the game
          clears every slot without actor flag bit 17, which marks it held
          by the farmer: a saved stray dog was gone when the house showed.
          With the dog walk on, estate flag bit 24, it keeps a stray dog,
          and a saved one stopped the load at "Now Loading" (E040, E052). A
          slot with bit 17 keeps every byte through the load, the farm's
          start, the night, and the save, kind 0 included, so the fields
          that actions don't use, such as the name, the hearts, and the
          birthday, hold whatever was saved. A held cricket with the
          farmer's hand record set to 0x118 kept all its junk; X on the
          farm emptied the hands and zeroed the slot (E071).
      - id: extra_chickens
        size: 0xb4
        repeat: expr
        repeat-expr: 3
        -status: verified
        doc: |
          Image offset 0x1CF8. Three more chicken records in RAM, which the
          save code clears before it writes the save, in the decompilation.
          The game doesn't load them: junk in all three was gone by the time
          the house showed, where the game had put three new chickens with
          no name, and the next save held zero (E023, E040).
      - id: mode_slots
        type: mode_slot
        repeat: expr
        repeat-expr: 4
        doc: |
          Image offset 0x1F14. Slots 0 and 1 hold a coming birth in the barn,
          and slots 2 and 3 an egg in the incubator; the second of each pair
          needs the barn's or the coop's upgrade, in the decompilation. The
          morning after the birth or the hatching, the naming event builds
          the newborn in the slot's record, and sets the slot to -1 once it
          has a name (E028, E053).
      - id: spawn_gate
        type: u2
        -status: verified
        doc: |
          Image offset 0x1F24. A place, which an event sets: entering place
          9, the game adds two items 0x17A, puppies, while the gate is 9,
          beside their mother, the 0x17B it always places there (E085). The game loads the gate and keeps it
          (E052).
      - id: move_speeds
        type: s2
        repeat: expr
        repeat-expr: 5
        -status: verified
        doc: |
          12, 18, 24, 30, and 36 in every save seen (E028). A harvest sprite
          at work on its job walks at twice the entry that its skill picks,
          one entry for each 52 points. The speed sets how often it takes a
          step: with entry 4 at 100, a watering sprite's step counter peaked
          at 6 instead of 16, and it watered 46 tiles where it watered 29
          at 36. Walking to work doesn't use them (E052, E053).
      - id: fish_count
        type: s2
        -status: verified
        doc: |
          Image offset 0x1F30. The number of fish in the pond, which the
          game counts each night (E028).
      - id: pending_track
        type: s2
        -status: verified
        doc: |
          Image offset 0x1F32. A CD track that the game plays once the CD
          and the menu are idle, then sets to 0, in the decompilation, such
          as a cow's praise or the horse's. A saved 13 was 0 by the time the
          house showed (E052).
  actor:
    doc: |
      The 0xAC-byte head that every animal, harvest sprite, and farm action
      record starts with, the decompilation's actor record. Its fields keep
      the status that most records give them: kind, name, and hearts were
      confirmed on chickens, cows, sheep, and the horse (E018, E019), and
      hearts on the dog and the harvest sprites (E015). On the harvest
      sprites, the name (E037), the kind, and the birthday (E038) were
      tested too. The live state, from the wait timer to the cue, was
      tested on a chicken, a cow, a sheep, the dog, the horse, and the
      harvest sprites (E039): the game loads every field of it as saved,
      and then rebuilds some fields while it runs and keeps the others.
    seq:
      - id: kind
        type: u2
        enum: animal_kind
        -status: verified
        doc: |
          0 for an empty record. Verified for chickens, cows, sheep, and the
          horse (E018, E019). A farm action keeps an item kind here. A
          harvest sprite's kind becomes 0x176 as soon as it shares the
          farmer's area, whatever the save held; until then the game keeps
          the loaded value, and saves it (E038).
      - id: target_index
        type: u2
        -status: verified
        doc: |
          A farm action's target: the record of the chicken or the cow it
          goes for. A stray dog with target 0, and 1 in its affection field
          for a chicken, walked to chicken 0's position (E052). The other
          records don't use it.
      - id: name
        type: u2
        repeat: expr
        repeat-expr: 9
        -status: verified
        doc: |
          One 2-byte code per character: capital letters count from 0 for
          A, and small letters from 0x20 for a. 0xFFFF ends the name and
          fills the rest. Verified for chickens, cows, sheep, and the horse
          (E017, E018, E019). The save layout's Names section lists the
          codes of digits and symbols (E035).
      - id: hearts
        type: u2
        -status: verified
        doc: |
          Byte 0x16. The farm status screens show one heart for each 25.
          Verified for chickens, cows, sheep, the horse, the dog, and the
          harvest sprites (E015, E018, E019). The game reads both bytes: a
          chicken and a harvest sprite at 300 each showed 12 hearts (E035).
          The decompilation keeps the value from 0 to 255, so a higher value
          comes only from an edit; that range is hypothesized.
      - id: wait_timer
        type: s2
        -status: verified
        doc: |
          Byte 0x18. The game loads it, and counts it down to 0 while the
          record walks: a cow's 265 and the horse's 267 were 0 outdoors.
          A record that doesn't walk keeps it, and the save keeps it (E039).
      - id: birthday
        type: birthday
        doc: |
          Byte 0x1A. The animal's birthday and age. The game doesn't read a
          harvest sprite's: 0x7FFF in all four fields of every sprite
          changed nothing through a day and a night, and the next save kept
          them (E038).
      - id: facing
        type: u2
        -status: verified
        doc: |
          Byte 0x22, 0 to 3. The game loads it and turns the record as it
          moves. A harvest sprite at home is back at its saved spot and
          facing by the time the house shows, whatever the save held (E039).
      - id: action
        type: u2
        -status: verified
        doc: |
          Byte 0x24. The pose the record is shown in, in the decompilation.
          The game loads it, and the record's task code rewrites it while
          it runs (E039).
      - id: task_no
        type: s2
        -status: verified
        doc: |
          Byte 0x26. The record's task, which picks its handler from a table
          of about 20. The game loads it and uses it at once: 0x30 in the
          chicken's record and 0x31 in the dog's stopped the emulator as the
          house appeared, and the saved values didn't (E039).
      - id: task_id
        type: s2
        -status: verified
        doc: |
          Byte 0x28. The task's step. The game loads it, and the task code
          rewrites it; the night sets a harvest sprite's to 0 (E039).
      - id: task_time
        type: s2
        -status: verified
        doc: |
          Byte 0x2A. The task step's tick count. The game loads it, and the
          task code rewrites it; the night sets a harvest sprite's to 0
          (E039).
      - id: interrupt_time
        type: s2
        -status: verified
        doc: |
          Byte 0x2C. Counts up by 1 each frame while the record runs, and
          picks a new task from 300, in the decompilation. The game loads
          it; the night gives each harvest sprite a new value (E039).
      - id: place
        type: place
        doc: |
          Byte 0x2E. The area the record is in, after a value the game
          rewrites as the record walks.
      - id: unused_32
        type: u2
        -status: verified
        doc: |
          Byte 0x32. The game loads it and saves it unchanged; nothing
          rewrote 0x5A00 to 0x5A0B through a day and a night (E039).
      - id: flags
        type: u4
        -status: hypothesized
        -why: "The untested bits serve moments that a save made at the diary doesn't hold (E071)."
        doc: |
          Byte 0x34. The actor flags. E028 verified bit 0 fed today, bit 1
          talked to today, bit 4 fed yesterday, bit 5 trained today, bit 9
          a newborn waits to be named, bit 15 adult, and bit 16 a sheep, as
          the night's update reads and sets them. The decompilation names
          the others. E071 verified bit 2, which gives the dog 2 affection
          overnight; bit 3, a cow milked today, and bit 13, walking to the
          farmer, which the night clears; bit 6, a prize winner, whose
          chicken lays a golden egg; bit 8, died, which brings the morning's
          funeral and clears the record; bit 17, held by the farmer, which
          keeps a farm action through the load; and bit 19, died of old age,
          which hides a dead animal from the death event, so its record
          stays. The field stays hypothesized, because the report counts
          bytes and bits 10 to 12, 14, 18, and 20 to 31 are untested. No
          experiment settles them: the decompilation uses them for moments
          while the game runs, such as an event (bit 10), a cue (bit 11), a
          contest entry (bit 18), or a harvest sprite's walk (bits 26 to
          29), which a save made at the diary doesn't hold, and bits 11, 21,
          23, and 27 appeared in saved records without changing a load.
      - id: position
        type: vector
        doc: |
          Byte 0x38. The game loads it, and an animal walks on from there.
          The night moves each animal to a fixed spot: the chicken in the
          coop to X -760, Z -600, the dog to X -1800, Z 3100, a cow and a
          sheep in the barn to X 1980, and the horse to X 5000, Z 2700. A
          harvest sprite at home is back at its saved spot by the time the
          house shows (E039).
      - id: speed
        type: vector
        doc: |
          Byte 0x48. The game loads it; a record that stands gets 0, and one
          that walks gets its step, which the save keeps (E039).
      - id: destination
        type: vector
        doc: |
          Byte 0x58. The game loads it and saves it unchanged: no record's
          marker changed through a day and a night (E039).
      - id: target
        type: vector
        doc: |
          Byte 0x68. The game loads it, and a walking record sets it 400
          units ahead of its position; otherwise it's kept and saved (E039).
      - id: sprite
        size: 0x30
        -status: verified
        doc: |
          Byte 0x78. The sprite's animation state, which holds RAM
          addresses. The game loads it, and rebuilds it when it draws the
          record or starts its scene: the dog's by the time the house
          showed, a cow's, a sheep's, and the horse's outdoors, and a harvest
          sprite's when it shared the farmer's area. A record the game
          doesn't draw keeps a junk block and saves it, and the night
          rebuilt the chicken's. The save holds 0 in the 4 bytes at byte
          0x8C of the chicken's, the cow's, the sheep's, and the horse's
          records; the decompilation's save code clears them for chickens,
          cows, and sheep (E039).
      - id: cue
        type: cue
        doc: |
          Byte 0xA8. The game loads it. The chicken's and the dog's junk
          cues were back at -1 and 0 by the time the house showed; a harvest
          sprite kept its junk cue and saved it, and its phase counted down
          once the sprite shared the farmer's area (E039).
  chicken:
    seq:
      - id: actor
        type: actor
        size: 0xac
      - id: grazing_time
        type: u2
        -status: verified
        doc: |
          Byte 0xAC. Each hour that the chicken spends on the farm outside
          Winter and out of the rain adds 1, and 5 marks it fed today: a
          saved 4 became 5 at 10:00, with flag bit 0, and the night gave the
          chicken 10 affection. The night sets it to 0 (E040, E052).
      - id: days_sick
        type: u2
        -status: verified
        doc: Byte 0xAE. 0 when healthy; the night adds 1 to any other value (E040).
      - id: age_days
        type: u2
        -status: verified
        doc: |
          Byte 0xB0. The chicken's age in days: the game sets kind chick
          below 10 and chicken from 10, on load and each night (E028). The
          decompilation names it a pregnancy, and treats an age below 3 as
          an egg.
      - id: unused_b2
        type: s2
        -status: verified
        doc: Byte 0xB2. The game loads it and saves it unchanged (E040).
  livestock:
    doc: A cow or a sheep.
    seq:
      - id: actor
        type: actor
        size: 0xac
      - id: graze_count
        type: u2
        -status: verified
        doc: |
          Byte 0xAC. Each sunny hour that the animal spends on the farm
          outside Winter adds 1, in the decompilation. From 5, the night
          adds 1 affection: a calf with 5 lost 9 overnight where a lamb with
          0 lost 10. The night sets it to 0 (E040, E052). The decompilation
          also marks the animal fed from 5 when a grown crop is near it,
          which wasn't tested.
      - id: days_sick
        type: u2
        -status: verified
        doc: Byte 0xAE. 0 when healthy; it grows by 1 each night (E028).
      - id: growth_days
        type: u2
        -status: verified
        doc: Byte 0xB0. It grows by 1 each night, up to 31 (E028).
      - id: pregnancy
        type: u2
        -status: verified
        doc: |
          Byte 0xB2. 0 when not pregnant, then days pregnant. It grows by 1
          each night, and at 21 goes back to 0 and sets flag bit 9 (E028).
      - id: days_since_shearing
        type: u2
        -status: verified
        doc: |
          Byte 0xB4. It grows by 1 each night while flag bit 4 is set, and
          only for a record with flag bit 16, a sheep (E028).
      - id: helper_number
        type: s2
        -status: verified
        doc: |
          The harvest sprite that tends it, or -1. A sprite on the animal
          job writes its number here only while the animal's action runs,
          which gives the milk to that sprite: Timid took a cow's milk while
          the field read -1 in every read. The game set a saved 5 to -1 by
          the time the farmer was outside (E040, E053).
  pet:
    doc: The dog or the horse.
    seq:
      - id: actor
        type: actor
        size: 0xac
      - id: training
        type: s2
        -status: verified
        doc: |
          Byte 0xAC. The dog's intelligence or the horse's stamina, 0 to
          255. It grows each night that flag bit 5 is set (E028).
      - id: pad_ae
        size: 0x32
        -status: verified
        doc: |
          Padding, in the decompilation. The game loads it and saves it
          unchanged: junk in the dog's and the horse's stayed through a day
          and a night (E052).
      - id: sprite_places
        size: 0x10
        -status: verified
        doc: |
          Where the pet's sprite parts are drawn from in video memory. The
          game writes the dog's when it loads the dog's sprite: junk read 0,
          493, 960, and 384, then 16, 493, 992, and 384. No code writes the
          horse's, and its junk stayed through a day and a night (E052).
  field_action:
    seq:
      - id: actor
        type: actor
        size: 0xac
      - id: countdown
        type: s2
        -status: verified
        doc: |
          0xFF when the game places the action (E052). A stray dog at 0
          leaves: one set to 0 in RAM turned to leave and was gone within
          an hour of game time (E053). In the decompilation, the dog's and
          the farmer's actions can take some off.
      - id: pad_ae
        size: 2
        -status: verified
        doc: |
          Kept as saved while the slot is held, and cleared with the rest
          of the slot otherwise (E071).
  helper:
    doc: |
      A harvest sprite. The fields after the head were tested on one card
      through a day and a night (E041).
    seq:
      - id: actor
        type: actor
        size: 0xac
      - id: number
        type: u2
        -status: verified
        doc: |
          0 to 6, the sprite's own number, which picks its spot at home and
          its row at work. Chef given 1 and Nappy given 0 stood at each
          other's spots in the house's RAM, and the night put Chef, on a job,
          at Z 5600 and Nappy at Z 5800, 5800 less 200 per number (E041). In
          the decompilation it also picks the sprite's lines; it indexes
          tables of 7 or 8 entries, so keep it from 0 to 6.
      - id: harvest_skill
        type: u2
        -status: verified
        doc: |
          Each night with job bit 0 set adds 1, up to 255: Chef's 254 became
          255, and a sprite without the bit kept its value (E041). What the
          skill changes in the work, the amount done in the decompilation,
          wasn't tested.
      - id: water_skill
        type: u2
        -status: verified
        doc: |
          Each night with job bit 1 set adds 1, up to 255: Nappy's 300 became
          255 (E041).
      - id: animal_skill
        type: u2
        -status: verified
        doc: |
          Each night with job bit 2 set adds 1, up to 255: Timid's 254 became
          255, and Bold's 77, with no job, stayed 77 (E041).
      - id: job_days
        type: u2
        -status: verified
        doc: |
          The days of work left. The "Help" page shows them beside the job's
          icon, and a night of work takes one away (E037). The decompilation
          asks for 2, 4, or 8.
      - id: item
        type: u2
        enum: item
        -status: verified
        doc: |
          The item the sprite carries. Aqua, given a turnip and moved to the
          farm in RAM, was drawn holding a turnip over its head; Bold, given
          a sickle, which has no farm picture, had 0 at once. The night sets
          it to 0 (E041).
      - id: flags
        type: u2
        -status: verified
        doc: |
          Bits 0 to 2 are the job: harvest, water, and the animals. The "Help"
          page shows a sickle, a watering can, and an animal icon for them
          (E037). Bit 5 draws a white figure on the job icon there, and the
          game skips the sprite: Hoggy kept a junk position, idle count, job
          days, skill, and hearts through a day and a night (E037, E041). The
          game clears bit 11 as soon as the house shows, and the night clears
          bits 3, 4, 6, 8, and 9 and keeps 7 and 10: 0xFD8 became 0x7D8 and
          then 0x480 (E041). Bit 3 toggles with each talk. A gift that gets a
          line sets bit 4, and with bit 4 later gifts move the hearts by a
          smaller table: a turnip gave 3 without it and 1 with it. Bit 11 is
          set while the gift's line shows. Bit 6 is set when the sprite
          starts a task, and bits 9 and 8 mark the animal job's trip to the
          barn and back (E054). Bit 10, in the decompilation Chef's one-time
          reward, wasn't set by a liked gift above 100 hearts with the house
          level at 1 (E054). No code reads or writes bit 7, and the load and
          the night keep it (E041, E072). Bits 12 to 15 weren't set.
      - id: target_animal
        type: s2
        -status: verified
        doc: |
          The livestock record that the sprite's animal job works on; -1 for
          none. Timid's was 0, the cow's record, while it milked the cow,
          and -1 afterward (E054). The game loaded 3 on a sprite without a
          job and kept it through a day and a night (E041). It indexes the
          livestock, so keep it -1 or a record's index.
      - id: idle_count
        type: s2
        -status: verified
        doc: |
          The game sets it to 1 whenever the farmer isn't in the sprites'
          home: Staid's 0x1234 was 1 in the house (E041). In the
          decompilation, talks with the sprite at home count it up.
      - id: saved_task
        type: u2
        repeat: expr
        repeat-expr: 3
        -status: verified
        doc: |
          A task number, step, and time that the game copies back into the
          head's task fields when the interrupt time reaches 300: Bold's 1,
          1, 5 with interrupt time 299 became its task, step, and time once
          the farmer was outside, and its time counted on to 9. The night
          sets the task number to 0 for a sprite whose job ends or that has
          none, and keeps the step and time (E041). Keep the task number 0
          or a handler's index, 0 to 12, as the head's.
      - id: pair_c4
        size: 4
        -status: verified
        doc: |
          A season and a day, 2 bytes each, which the game sets from a table
          for each sprite, in the decompilation. On that date, a gift moves
          the sprite's hearts five times as far: a turnip gave Chef 15 where
          it gave Nappy 3, and a branch took 45 where a bad gift takes 9.
          The day counts from 0, as the clock's does (E054).
      - id: item_sprite
        size: 0x30
        -status: verified
        doc: |
          The animation state of the carried item's picture. The game binds
          it to RAM addresses when it draws a sprite that carries an item,
          and the night sets its 4 bytes at byte 0x14 to 0 and keeps the
          rest. A junk block on a sprite that stayed home lasted the day
          (E041). The save holds whatever RAM held.
  pond:
    doc: The pond, in the decompilation.
    seq:
      - id: fish
        type: fish
        repeat: expr
        repeat-expr: 99
      - id: fed
        type: u2
        -status: verified
        doc: |
          Bit 0 is set once the fish are fed today. Only then do the fish
          age overnight, and the night clears it (E028).
  fish:
    seq:
      - id: item
        type: u2
        -status: verified
        doc: |
          The item ID, 0xA3 for a small fish, 0xA2 for a medium one, and
          0xA1 for a large one; 0 for none (E028).
      - id: days
        type: u2
        -status: verified
        doc: |
          The fish's age in days: from 10 it's medium, and from 20 large
          (E028). In the decompilation, at 30 it goes back to 20 and may
          spawn small fish.
  mode_slot:
    seq:
      - id: value
        type: s2
        -status: verified
        doc: |
          The record that the coming animal takes: in slots 0 and 1, the
          livestock record of a newborn calf or lamb, and in slots 2 and 3,
          the chicken record of a chick hatching from the incubator. -1 for
          an empty slot (E053).
      - id: animal
        type: s2
        -status: verified
        doc: |
          In slots 0 and 1, the mother's livestock record, which the
          naming event's text names; in slots 2 and 3, the egg's kind,
          where 2 gives the chick flag bit 30. -1 for an empty slot (E053).
  villager:
    doc: |
      One villager's 14-byte record, which the save code builds from the
      villager's live record.
    seq:
      - id: birthday
        type: s2
        repeat: expr
        repeat-expr: 2
        -status: verified
        doc: |
          The season and the day, counted from 0, in the decompilation. Every
          save seen holds the birthdays that the decompilation's new game
          sets, for each of the 36 records it names (E027). The game loads
          it: on Popuri's edited birthday, the day was sunny although the
          save forecast rain, and with her birthday put back in RAM, it
          rained. Barley's edited birthday was kept through the night (E046).
          On Barley's edited birthday, a gift moved his friendship 15
          instead of 3, and he spoke of his birthday (E055). Each villager's
          talk script on the disc checks that villager's birthday the same
          way, but those of records 0, 27, 30, and 33 (E055).
      - id: friendship
        type: u2
        -status: verified
        doc: |
          0 to 255, in the decompilation. In the first save, it was 50 for
          most villagers and 0 for the five girls (E023). On the 1st of
          Spring, villagers whose friendship reaches 100, 150, or 200 send a
          New Year letter. Verified for Gray, the doctor, Cliff, Basil, May,
          Mayor Thomas, Rick, Duke, Ellen, and Kai (E027); hypothesized for
          the others.
      - id: affection
        type: u2
        -status: verified
        doc: |
          Byte 6. For Karen, Ann, Elli, Mary, and Popuri, the heart in her
          dialogue changes color at 5,000, 20,000, 30,000, 40,000, 50,000,
          and 60,000: black, purple, blue, green, yellow, orange, and red.
          Verified for those five (E020), and the exact thresholds on Popuri,
          with each threshold and the value below it (E035); the girls'
          entries in villager_index are verified. The game loads and saves
          every villager's value: markers in the 32 records other than the
          girls' were kept through a load and a night (E046). In the
          decompilation, only the girls' affection changes.
      - id: flags
        type: u2
        -status: verified
        doc: |
          The decompilation's villager flags. Zero in every save seen
          (E027). The game loads them. Bit 8 is set while the villager is in
          the farmer's area, bits 11 and 12 during a talk with the farmer,
          bit 9 after one, and bit 10 when the villager takes a gift (E055).
          The
          night adds 200 affection to a girl with bit 10 and 1 friendship to
          anyone else with it; a villager with neither bit 9 nor bit 10 can
          lose 1 friendship, and two did; and it clears both bits. A girl
          with neither bit can lose 200 affection: over eleven nights, the
          girls without them lost 200 in 8 of 44 nights, others 1 friendship
          in 29 of 286, and the girl with bit 9 never lost any (E073). On load,
          the game clears bits 0, 1, 2, 4 to 7, and 13 to 15, and keeps bit
          3, which the decompilation calls a wedding role (E046, E055).
      - id: place_flags
        type: u2
        -status: verified
        doc: |
          Zero in every save seen (E027). On load, the game clears bits 12
          and 13 and keeps bits 0 to 11, 14, and 15, and the night keeps them
          (E046, E055). No code reads bits 0 to 11, in the decompilation.
      - id: step
        type: u2
        -status: verified
        doc: |
          The step of the villager's day schedule. Zero in every save seen
          (E027). The game doesn't load it: an edited 2 read 0 after the
          load (E046).
  estate_record:
    doc: |
      One record of an estate run, 0x18 bytes, in the decompilation: an
      item placed in an area. Verified on the eggs, the basket, and the
      ball (E051).
    seq:
      - id: location
        type: s2
        -status: verified
        doc: |
          The place the item lies in: the game draws it only in the area
          whose place this is, such as 4, the coop (E051).
      - id: item_id
        type: u2
        -status: verified
        doc: |
          The item: 0x122 drew an egg, which went into the farmer's hands,
          0x64 the basket, and 0x65 the ball. A chicken fed the day before
          lays 0x122, a normal egg, below 100 affection, 0x123, a good egg,
          below 200, and from 200 0x124, an excellent egg, or 0xE8, a golden
          egg, if it's a prize winner (E051).
      - id: record_flags
        type: u2
        -status: verified
        doc: |
          Bit 0 shows the item, and picking it up clears the bit. Bits 1 to
          4 let it show in Spring, Summer, Fall, and Winter: an egg with
          another season's bit didn't show. Bit 7 lets the farmer pick it
          up: without it, X did nothing. Bit 8 makes the basket bounce after
          the farmer drops an item in, in the decompilation, and the game
          cleared it soon after the load. No code tests bit 10, set in every
          record seen: an egg without it showed and was picked up (E051).
      - id: unused_6
        type: u2
        -status: verified
        doc: |
          No code reads or writes it. Junk values loaded into RAM, changed
          nothing, and stayed in the next save (E051).
      - id: position
        type: vector
        -status: verified
        doc: |
          Where the item lies: three eggs, the basket, and the ball showed
          in the coop in the order of their X, and a laid egg took the
          chicken's position (E051). The height and the pad weren't edited;
          the load and the save copy the record whole, as byte 6 showed.
  state_head:
    doc: The first 0x18 bytes of the game's state, in the decompilation.
    seq:
      - id: save_id
        size: 8
        -status: verified
        doc: |
          Two words that the decompilation doesn't name, an ID of the farm.
          The game loads them and writes them here and to the slot record
          when it saves. The animal exchange refuses a diary whose ID here
          matches the game's, as a diary of the same farm, and doesn't read
          the slot record's copy: it refused a diary with this ID edited to
          the game's and the slot record's left, and accepted one with this
          ID changed and the slot record's matching (E049). The same in
          every save that the game made (E023).
      - id: frame_count
        type: u4
        -status: verified
        doc: |
          The frames since the game started. The game loads it and counts on
          from it: an edited 1,000,000 read 1,000,073 in RAM soon after the
          load, and the next save held 1,001,406 (E033).
      - id: global_flags
        type: u4
        -status: verified
        doc: |
          The game's state flags, in the decompilation. 0x00800000 in every
          save seen: bit 23, a scene change, which the game clears when the
          farm starts. The game loads the word: bits 0 to 3, which the
          decompilation doesn't name, stayed set through a night and were
          saved, and bit 23 read clear in the house. While the clock runs,
          it sets and clears bits 20 and 30 (E049).
      - id: debug_flags
        type: u4
        -status: verified
        doc: |
          The debug menu's switches, in the decompilation. 0x08000000 in
          every save seen: bit 27, which the farm sets when it starts. The
          game loads the word: with bit 24, fast time, added, the clock ran
          129 minutes in 600 frames, against 17 without it, and the next
          save kept the bit (E049). The other bits' names are the
          decompilation's.
      - id: last_caller
        type: u4
        -status: verified
        doc: |
          A RAM address of the game's code: the caller of the last traced
          sprite draw, in the decompilation. The game loads it and replaces
          it at the next traced draw: an edited 0x33333333 stayed in RAM
          until the diary menu opened, which wrote 0x800C37D8, and the next
          save held that (E049). Its saved value doesn't matter.
  table_pointers:
    doc: |
      The RAM addresses of six of the game's tables, in the decompilation.
      They were the same in every save seen (E023). The game saves the first
      four and doesn't load them: a save with them edited loaded and played
      normally, and the next save held the usual addresses (E033). It loads
      the last two, but sets them again before it uses them, so their saved
      values don't matter either (E049).
    seq:
      - id: item_info
        type: u4
        -status: verified
      - id: picture_grids
        type: u4
        -status: verified
      - id: tile_rules
        type: u4
        -status: verified
      - id: crop_table
        type: u4
        -status: verified
      - id: request
        type: u4
        -status: verified
        doc: |
          The request being run: the address of request slot 0, 0x800742B0.
          The game sets it each frame, so an edited 0x44444444 read
          0x800742B0 by the time the house showed (E049).
      - id: picture_codes
        type: u4
        -status: verified
        doc: |
          The picture codes' table, 0x80054BC8. The game sets it when the
          farm starts, so an edited 0x55555555 read 0x80054BC8 by the time
          the house showed (E049).
  event_flags:
    doc: |
      The event flags, from RAM 0x8006C870: 37 words of 32 bits, one bit for
      each of the 1,184 flags. Flag n is bit (n mod 32) of word (n div 32),
      so it is bit (n mod 8) of byte (n div 8). The layout comes from the
      decompilation, and the flags below were checked against saves (E021,
      E022). Each mask instance holds one bit for each flag of its group,
      the group's first flag in bit 0. The game sets the date and weather
      flags at the start of each day, so they can disagree with an edited
      date until the next morning (E021). Flags 0xC9 to 0xFA are story flags
      that the event scripts on the disc set and that events' triggers
      require (E050). Flags 0xFB to 0x2BD are the done flags of the game's
      451 events: event n sets flag 0xFB + n when it starts, unless its
      trigger is repeatable, and a set done flag stops its triggers from
      starting it again (E034, E050, verified for event 8, flag 0x103, and
      event 20, flag 0x10F, Mary's visit at 15,000 affection). Flags 0xA1
      and 0xA2 record the two treasures picked up, a power berry and a coin
      (E050). The game loads every flag and saves it (E049). No code and no
      data on the disc names flags 0x00, 0x01, 0x06, 0x2D to 0x36, 0x77,
      0xA3 to 0xAC, 0xAE, 0xB1 to 0xC8, 0xD2 to 0xD4, 0xDC, 0xE5, 0xF6, or
      0x2BE to 0x49F, so they're spare (E050, E085). What each event shows
      is on the page events.md (E084). The save layout's event flag table lists every flag that has
      a meaning.
    seq:
      - id: words
        -status: verified
        type: u4
        repeat: expr
        repeat-expr: 37
    instances:
      weekday_mask:
        value: (words[0] >> 11) & 0x7f
        doc: |
          Flags 0x0B to 0x11, one for each weekday from Sunday. The game sets
          only today's. Verified for all seven (E021, E022, E079).
      weather_mask:
        value: (words[0] >> 18) & 0x1f
        doc: |
          Flags 0x12 to 0x16, one for each kind of weather: sunny, rain, and,
          in the decompilation, snow, storm, and blizzard. The game sets only
          the flag of today's weather value, at image offset 0x6088. Verified
          for all five (E021, E079). Storm and blizzard are the
          decompilation's names.
      season_mask:
        value: (words[0] >> 23) & 0xf
        doc: |
          Flags 0x17 to 0x1A, one for each season from Spring. The game sets
          only this season's. Verified for all four (E021, E022,
          E079).
      single:
        value: ((words[0] >> 27) & 1) == 1
        doc: |
          Flag 0x1B, set while the player isn't married. The player's wedding
          clears it. Verified (E048, E072).
      dated_event_today:
        value: ((words[1] >> 11) & 1) == 1
        doc: |
          Flag 0x2B, set on the 14 days of the year with a dated event.
          Verified (E022, E079).
      day_mask:
        value: ((words[3] >> 24) & 0xff) | ((words[4] & 0x3fffff) << 8)
        doc: |
          Flags 0x78 to 0x95, one for each day of the season from the 1st.
          The game sets only today's. Verified for all 30 (E021, E022, E079).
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
    doc: |
      The clock and farm region, from RAM 0x80070CC0: the decompilation's
      saved progress.
    seq:
      - id: entry_step
        type: u4
        -status: verified
        doc: |
          The step that picks the farm code's handler, in the
          decompilation: 2 while the farm runs. Every save seen held 2
          (E023). The game doesn't load it: a save with 3, the step that
          does nothing, loaded and played, and RAM held 2 (E044).
      - id: entry_sub_step
        type: u4
        -status: verified
        doc: |
          A sub-step that the save screens use as their own step. The game
          doesn't load it: after a load RAM held 3, from a save with 2 or
          0x55, and the next save held 2 (E044).
      - id: entry_args
        type: s4
        repeat: expr
        repeat-expr: 5
        -status: verified
        doc: |
          No code in the decompilation reads these words. The game loads
          them and saves them unchanged: markers stayed through a day and a
          night (E044).
      - id: entry_args_2
        type: s4
        repeat: expr
        repeat-expr: 5
        -status: verified
        doc: Verified with the first five (E044).
      - id: clock
        type: clock
        doc: Image offset 0x2350.
      - id: estate
        type: estate
        doc: Image offset 0x2364.
  clock:
    seq:
      - id: year
        type: u2
        -status: verified
        doc: Image offset 0x2350. Counted from 0. Verified (E013, E015).
      - id: season
        type: u2
        enum: season
        -status: verified
        doc: Image offset 0x2352. Verified (E013, E015).
      - id: day
        type: u2
        -status: verified
        doc: |
          Image offset 0x2354. The day of the season, counted from 0.
          Verified (E013, E015).
      - id: weekday
        type: u2
        enum: weekday
        -status: verified
        doc: Image offset 0x2356. Verified (E013, E015).
      - id: hour
        type: s2
        -status: verified
        doc: |
          The hour, 0 to 23. Every save the game made held 6:00, the time
          the day starts (E023, E030): the game saves after the night. An
          edited save at 16:30 loaded at "PM 4:30", the farmer said "I
          overslept...", and the shipper came at 5:00 (E030).
      - id: minute
        type: s2
        -status: verified
        doc: The minute. Verified with the hour (E030).
      - id: elapsed_hours
        type: s2
        -status: verified
        doc: |
          The hours since 6:00, in the decompilation. The game loads it as
          it is and counts it on its own: a save at 6:00 with 7 kept 7, and
          the night sets it to 0 (E044). The decompilation picks the
          day's light from it and times villagers by it; those weren't
          tested.
      - id: elapsed_minutes
        type: u2
        -status: verified
        doc: |
          The minutes into the hour. The game loads it as it is and adds 1
          with each minute: 33 at 6:00 read 41 at 6:08. The night sets it
          to 0 (E044).
      - id: unused_10
        type: s2
        -status: verified
        doc: |
          No code in the decompilation reads it, and a new game sets it to
          0. The game loads it and saves it unchanged: 0x1234 stayed through
          a day and a night (E044).
      - id: minute_of_day
        type: s2
        -status: verified
        doc: |
          The minutes since midnight; 360 is 6:00. The game loads it as it
          is and counts it apart from the hour: 1,100 at 6:00 read 1,108 at
          6:08, and the clock on screen showed 6:00. Entering the farm with
          it at 1,080 or more set event flag 0x40, the evening flag. The
          night sets it to 360 (E044).
  birthday:
    doc: An animal's birthday, in the clock's order.
    seq:
      - id: year
        type: s2
        -status: verified
        doc: |
          The animal's age in years, which the farm status lists show as
          "Age". It grows by 1 on the night that the new date reaches the
          birthday's season and day (E028).
      - id: season
        type: s2
        -status: verified
        doc: |
          0 spring, 1 summer, as the clock counts them. The lists draw its
          icon, and the year grows only when the season matches too: on a
          spring night, a chicken and a sheep born in spring aged, and a
          chicken and a cow born in summer on the same day didn't (E040).
      - id: day
        type: s2
        -status: verified
        doc: |
          Counted from 0. The lists show it as it is for chickens and cows,
          and plus 1 for sheep (E028).
      - id: weekday
        type: s2
        -status: verified
        doc: |
          The game loads it and saves it unchanged: 0x7FFF in four animals
          changed nothing through a day and a night (E040).
  date:
    doc: A date, in the clock's order.
    seq:
      - id: year
        type: s2
        -status: verified
        doc: |
          Counted from 0; -1 for a wedding not planned. The night holds a
          rival wedding once the new date reaches its year, season, and
          day: on the day itself (E047), or later, when a date 3 days past
          was held on the next night (E068). In the decompilation, Popuri
          and Kai's wedding is held only on the day itself.
      - id: season
        type: s2
        -status: verified
      - id: day
        type: s2
        -status: verified
        doc: Counted from 0.
      - id: weekday
        type: s2
        enum: weekday
        -status: verified
        doc: |
          Written when the wedding is held, and read by nothing in the
          decompilation. Holding a rival wedding stamps the whole date with
          the new day's: a wedding set for day 2 with weekday 0x77 read day
          5 and weekday 5, Friday, the next morning, and the save held them
          (E068).
  selection_date:
    doc: |
      The date the bride was chosen, in the clock's order: a copy of the
      clock's date, taken when the bride is set, in the decompilation.
    seq:
      - id: year
        type: s2
        -status: verified
        doc: |
          Read by nothing in the decompilation, which compares only the
          season and the day. The wedding writes it with the rest of the
          date: an edited 0x7777 became 0, the year of the wedding (E072).
      - id: season
        type: s2
        -status: verified
        doc: E048.
      - id: day
        type: s2
        -status: verified
        doc: Counted from 0 (E048).
      - id: weekday
        type: s2
        enum: weekday
        -status: verified
        doc: |
          Read by nothing in the decompilation. The wedding writes it with
          the rest of the date: an edited 0x5555 became 4, the wedding's
          weekday (E072).
  estate:
    doc: |
      The farm itself, 0xCFC bytes, in the decompilation: its buildings,
      stock, stores, shipments, books, messages, and recipes. Offsets count
      from image offset 0x2364.
    seq:
      - id: utensils
        type: u1
        -status: verified
        doc: |
          One bit for each kitchen tool owned, from bit 0: knife, frying
          pan, pot, mixer, whisk, rolling pin, oven, and seasoning set. With
          0x05, a recipe that needs the knife could be cooked, and one that
          needs the frying pan couldn't (E042). With 0x49, recipes that
          need the mixer or the oven could be cooked, and ones that need
          the whisk, the rolling pin, or a seasoning couldn't; with 0x81,
          every seasoning could, and the mixer couldn't (E056).
      - id: animals_died
        type: u1
        -status: verified
        doc: |
          The animals that died, on the fifth row of the list on the first
          farm status page, at most 99 (E030). A dead chicken's event added
          1. From 10, the ending asks the farmer to leave for not caring
          for the animals. The decompilation names it the discard count
          (E078).
      - id: house_level
        type: u2
        -status: verified
        doc: |
          0 to 2. At 1, the game loaded the larger house, with the kitchen,
          the refrigerator, and the cabinet, with event flag 0x3B set (E026)
          and without it (E031). The farmer wakes at X 791, Z 258 in it.
      - id: barn_level
        type: u2
        -status: verified
        doc: |
          0 to 3. The first farm status page shows 20% for each level of
          the house up to 2 and of the barn, the coop, and the greenhouse up
          to 1: with the barn and the coop at 1 it showed 40% (E030). 1 is
          the larger barn. The blacksmith's delivery of the Cheese Maker
          sets 2, and that of the Yarn Maker 3 (E078).
      - id: coop_level
        type: u2
        -status: verified
        doc: |
          0 to 2. Verified with the barn's level (E030). 1 is the larger
          coop, which a finished build sets (E057). The blacksmith's
          delivery of the Mayonnaise Maker sets 2 (E078).
      - id: greenhouse_level
        type: u2
        -status: verified
        doc: |
          0 or 1. The night grows the greenhouse's crops only when it isn't
          0: they grew at 1 (E029, E057), and a sown tile stayed unchanged
          at 0 (E057).
      - id: pending_request
        type: u2
        enum: item
        -status: verified
        doc: |
          The flower placed in the request box, in the decompilation. With
          the pink cat flower, 0x52, X at the house's request box with empty
          hands held up a pink flower and set it to 0. The night clears a
          flower out of its season: the pink cat flower, a summer flower,
          was cleared on a spring night (E044).
      - id: stamp_timer
        type: s2
        -status: verified
        doc: |
          The nights left on a building job, counted down each morning only
          while event flag 0x38, a build in progress, is set. With no build,
          5 stayed 5 through a night (E044). With flag 0x38, 1 became 0 and
          the build went on; 0 finished it: the morning cleared flag 0x38,
          set flag 0x3A, the first clear one of 0x3A to 0x3E, and the coop
          level 1 (E057).
      - id: order_timer
        type: s2
        -status: verified
        doc: |
          The nights left on the blacksmith's order: each night takes 1
          from it, down to 0. 3 became 2 (E044). While event flag 0x37 is
          set, the smithy is locked. The night that finds the timer at 0
          clears the flag (E078).
      - id: shipment_total
        type: s2
        -status: verified
        doc: |
          The fish shipped, of every size. The game kept 199 through a night
          (E044). Each fish shipped at the bin added 1, and grass didn't; at
          200 the game set event flag 0x5F (E058).
      - id: lumber_deliveries
        type: s2
        -status: verified
        doc: |
          The lumber deliveries made today, in the decompilation. The night
          sets it to 0: 7 became 0 (E044).
      - id: farm_name
        type: u2
        repeat: expr
        repeat-expr: 9
        -status: verified
        doc: |
          Byte 0x14. The farm's name, coded as animal names are, which the
          farm status pages show before "Farm" (E030). The slot record
          holds a copy for the diary list (E023, E025).
      - id: pad_26
        size: 6
        -status: verified
        doc: |
          Padding in the decompilation's type. The game loads it and saves
          it unchanged: markers stayed through a day and a night (E044).
      - id: estate_flags
        type: u4
        -status: verified
        doc: |
          The decompilation's estate flags. Bits 2 to 7 each put a fish
          mark at the bottom of the first farm status page: bits 2 and 7
          put two (E030). Bit 1, the vase, lets the request box take a
          flower, and bit 11, the basket, cleared status flag bit 5 on
          load. Bit 16 was set in RAM after a load and clear in the next
          save (E044). The night sets bit 14 and clears bits 15, 17, 18,
          19, and 26, and keeps bit 27; entering the farm clears bit 14,
          and 12:00 on the farm sets bit 18, the noon chime (E057). Bit 23
          brings a stray dog in the evening, and bit 24 is the dog walk
          (E052); the night counts days with bit 27 (E045). At load, bit
          20, the Mayonnaise Maker delivered, bit 8, the Cheese Maker, and
          bit 9, the Yarn Maker, change which of the blacksmith's orders the
          status flags open (E060, E078), and bit 21
          stops the affection status bit. Bit 10 puts the beehive on the
          farm, bit 22 adds 10 G to honey, and the greenhouse's build sets
          bit 13. The night keeps bits 0, 12, 25, and 28 to 31, which
          nothing in the decompilation reads but bit 25, an event's
          condition (E060). Each of bits 3 to 6 alone put one mark, each a
          different picture, and bits 2 to 7 together six (E061).
      - id: notices_seen
        type: s4
        -status: verified
        doc: |
          One bit for each notice the game has posted once. Bit 30 stayed
          set through a day and a night (E044). The night posted message
          56 to the mailbox and set bit 0 once four crops had each shipped
          100 times, and didn't post it with bit 0 already set; it posted
          messages 62 and 63, for blue and green grass, and 64 to 66, for
          a farm with animals and without the brush, the milker, and the
          clippers, and set bits 8 to 10 (E057). The decompilation's notices use bits 0
          to 13; the night kept the high bytes, 0xFFFF (E060).
      - id: lumber
        type: u2
        -status: verified
        doc: Image offset 0x2398. Verified (E015).
      - id: fodder
        type: u2
        -status: verified
        doc: Image offset 0x239A. Verified (E015).
      - id: pond_fish
        type: s2
        -status: verified
        doc: |
          Image offset 0x239C. The fish in the pond, 0 to 63, which the game
          counts from the pond's table as a fish goes in: a fish thrown into
          the pond set an edited 50 to 1 (E058).
      - id: fish_food
        type: u2
        -status: verified
        doc: Image offset 0x239E. Verified (E015).
      - id: chicken_feed
        type: u2
        -status: verified
        doc: Image offset 0x23A0. Verified (E015).
      - id: icebox
        type: stored_item
        repeat: expr
        repeat-expr: 64
        doc: |
          Image offset 0x23A2. The refrigerator, which the game's screen
          calls the icebox: 64 stored items, shown as 8 pages of 8 slots.
          Slot n is on page n div 8 + 1. Verified for slots 0, 9, and 63
          (E026). The house has it from level 1.
      - id: toolbox
        type: stored_item
        repeat: expr
        repeat-expr: 64
        doc: |
          Image offset 0x2522. The toolbox: 64 stored items, shown as 8
          pages of 8 slots. Its first five slots hold the five farm tools
          (E016). Verified for slots 0 to 5, 8, and 63 (E026).
      - id: cabinet
        type: stored_item
        repeat: expr
        repeat-expr: 64
        doc: |
          Image offset 0x26A2. The cabinet: 64 stored items, shown as 8
          pages of 8 slots. Verified for slots 0, 9, and 63 (E026). The
          house has it from level 1.
      - id: pad_4be
        size: 2
        -status: verified
        doc: Padding, verified with pad_26 (E044).
      - id: shipped
        type: u2
        repeat: expr
        repeat-expr: 21
        -status: verified
        doc: |
          Image offset 0x2824. How many of each item you shipped, in the
          order the "Amount shipped" page shows them: turnip, potato,
          cucumber, strawberry, cabbage, tomato, corn, onion, pumpkin,
          pineapple, eggplant, carrot, sweet potato, spinach, green pepper,
          egg, milk, wool, mayonnaise, cheese, and yarn. Verified (E014,
          E015); the item names come from the page's icons and are
          hypothesized.
      - id: shipped_fish
        type: u2
        -status: verified
        doc: |
          Image offset 0x284E. The first of four more shipped counts, after
          the first 21: fish, then blue, red, and green grass. The game kept
          3, 4, 5, and 6 in them through a night (E044). Shipping a large, a
          medium, and a small fish each added 1 here, and shipping each
          grass 1 to its own count, in that order (E058).
      - id: shipped_blue_grass
        type: u2
        -status: verified
        doc: |
          Blue grass shipped: at 51, the night posted message 62 to the
          mailbox, which it didn't at 0 (E057).
      - id: shipped_red_grass
        type: u2
        -status: verified
        doc: Red grass shipped; shipping one added 1 (E058).
      - id: shipped_green_grass
        type: u2
        -status: verified
        doc: |
          Green grass shipped: at 51, the night posted message 63 to the
          mailbox, which it didn't at 0 (E057).
      - id: pad_4f2
        size: 2
        -status: verified
        doc: Padding, verified with pad_26 (E044).
      - id: shipped_value
        type: s4
        -status: verified
        doc: |
          The value of today's shipment. When the shipper comes at 5:00 PM,
          the game adds it to the money and to this month's earnings, and
          clears it (E030). The game reads all 4 bytes: 0x01011170 raised
          the money to its cap and the earnings by 16,847,216 (E036).
      - id: earnings
        type: u4
        -status: verified
        doc: |
          Image offset 0x285C. This month's earnings. Verified (E015). The
          earnings page showed an edited 100,000 in full (E035). The shipper
          adds to them without a cap: they reached 16,847,216, and the page
          showed its cap, 9,999,999, which a 3-byte read wouldn't (E036).
      - id: expenses
        type: u4
        -status: verified
        doc: |
          Image offset 0x2860. This month's expenses. It rose by a chicken's
          price (E017), and the earnings page shows it (E030), in full for
          an edited 70,000 (E035). The page reads all 4 bytes: 0x01000000
          showed its cap, "- 9999999G" (E057).
      - id: past_ledgers
        type: ledger
        repeat: expr
        repeat-expr: 3
        doc: |
          Image offset 0x2864. The three seasons before this one, the last
          first. The earnings page shows four rows from this month back,
          each under its season's icon, with a label from that season's
          earnings and expenses (E030).
      - id: message_queues
        type: message
        repeat: expr
        repeat-expr: 40
        doc: |
          Image offset 0x287C. Two queues of 20 messages: first the mailbox's,
          which Cross at the mailbox reads in order, then the messages still
          waiting, in the decompilation. The game moves a waiting message to
          the mailbox when its timer runs out (E027, E044).
      - id: power_berries
        type: s2
        -status: verified
        doc: |
          Image offset 0x291C. The power berries eaten, which the first
          farm status page shows as red berries (E030).
      - id: event_bits
        type: u2
        -status: verified
        doc: |
          Bits that the event scripts set and test. 0x10 stayed through a
          night (E044). Bit 4, 0x10, records that the power fruit was
          bought from the horse race's medal exchange: buying it set the
          bit, and the exchange then listed 500 lumber in its place
          (E059). The disc's scripts set bits 5, 7, 8, and 9, and the code
          bit 2, and nothing reads them but one script, which tests bit 5
          (E060). Bit 7, 0x80, records the
          flower event: with 90 grown flowers on the field, walking out of
          the house at noon brought a villager who asked for some, and
          letting her take them set the bit; 89 flowers brought no one
          (E062). Bit 8, 0x100, records the goddess's offering: with the
          second day value at 5, a turnip thrown into her spring brought
          her and set the bit (E063). Bit 9, 0x200, records that the
          farmer spared the old cedar when an ax's swing made it speak
          (E064). Only an event command that no script on the disc runs
          sets bit 2, and the power berry's delivery, which the
          decompilation's code ties to it, left it clear (E065). Bit 5,
          0x20, records the first win of the Summer swimming race: the win
          set the bit, and a later win, with the bit set, paid 100 lumber
          instead (E066).
      - id: basket
        type: basket
        doc: |
          Image offset 0x2920. The shipping basket. The game kept an edited
          basket through a day and a night (E044).
      - id: barn_feed_bins
        type: u1
        repeat: expr
        repeat-expr: 22
        -status: verified
        doc: |
          Nonzero for each place in the barn that holds fodder, in the
          decompilation, which feeds cows and sheep from them as it feeds
          chickens from the coop's. The night clears every bin: 22 bins of
          1 were 0 the next day (E044). With bin 0 full, the night fed the
          barn's cow, which got flag bit 4, and not its sheep; with every
          bin empty, it fed neither (E057).
      - id: coop_feed_bins
        type: u1
        repeat: expr
        repeat-expr: 10
        -status: verified
        doc: |
          Nonzero for each place in the coop that holds feed. At night each
          chicken in the coop not fed that day eats from the first full
          bin, which feeds it and clears the bin, and the night then clears
          every bin (E031).
      - id: recipes
        type: recipe
        repeat: expr
        repeat-expr: 80
        doc: |
          Image offset 0x2978. The cooking records, 22 bytes each. Pressing
          X at the kitchen's stove, in the house at level 1, and choosing
          "Follow a recipe" lists them in four pages of 20, two columns of
          10: record 20 is first on page 2. Triangle shows a record's
          utensils and ingredients, and X cooks it (E042). The first farm
          status page counts the records whose ID isn't 0 as recipes (E030).
      - id: status_flags
        type: u4
        -status: verified
        doc: |
          Image offset 0x3058. Among others, which buildings and tools you
          don't have yet, in the decompilation, which works bits 0 to 22
          out from other fields each time the farm starts. The game rebuilds
          those bits on load and keeps bits 24 to 31: a save with
          0xFF00FF00 read 0xFF7C4240 after the load, card copy 010's
          0x7C4260 less bit 5, the basket missing, since the save had
          estate flag bit 11 (E044). Bit 23, which the decompilation never
          sets, was 0 before and after.
      - id: rucksack_timer
        type: s2
        -status: verified
        doc: |
          The nights before the rucksack can be upgraded again: each night
          takes 1 from it, down to 0. 5 became 4 (E044).
      - id: blacksmith_order
        type: s2
        -status: verified
        doc: |
          The item ordered from Saibara, the blacksmith, and 0 for none.
          The game kept 0x123 through a night (E044). With 0x07, the copper
          hoe, the "Level" page showed "Rebuilding" in the hoe's row (E057).
          When the farmer talks to him in the smithy, he hands it over and
          the order becomes 0: a tool, an accessory, 0xF7 to 0xF9, or a
          maker, 0x13F for mayonnaise, 0x140 for cheese, and 0x141 for yarn
          (E078). The decompilation takes the order for the carpenter's.
  stored_item:
    doc: |
      One stored item, 6 bytes. The game uses this record for the toolbox,
      the icebox, the cabinet, and the player's rucksack and hands (E016,
      E026).
    seq:
      - id: item_id
        type: u2
        -status: verified
        doc: |
          0 for an empty slot. The item enum names each ID. Verified for
          the farm tools (E016) and for 13 other items (E026).
      - id: modifier
        type: s2
        -status: verified
        doc: |
          A dish's value, which cooking from a record copies from the
          record, and a farm tool's charge levels: charging stops at 20
          times the modifier, and each level makes a charged hoe till one
          more tile. A silver hoe with 2 tilled 2 tiles after a 60-frame
          charge and 3 after 90. Every swing with a modifier other than the
          tool's upgrade level, a basic hoe with 2 or a silver hoe with 0 or
          1, left the farmer stuck in the swing, so keep a tool's modifier
          at its level, from the item ID. The modifier moves with the item
          between the hands and the rucksack (E042). The basic tools in
          every save hold 0. A gift's, item 0xA4, is the item inside: a
          harvest sprite reacts to a gift holding a turnip as to a turnip,
          plus 2 affection, 100 to 105 against 100 to 103 (E056).
      - id: count
        type: s2
        -status: verified
        doc: |
          How many of a seed or crop the slot holds, up to 99; the store
          screens show it as "x 7" (E026, for an apple in the icebox). For
          the watering can, the water it holds: each use takes 1, from 3 to
          0, and it stays at 0 (E042). A cooked dish holds 1 (E042). 0 for
          the other tools, and 1 for the other items written in E026.
    instances:
      item:
        value: item_id
        enum: item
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
  ledger:
    seq:
      - id: earnings
        type: s4
        -status: verified
        doc: |
          The earnings page labels each season from its earnings and
          expenses: at 5,000 or more and expenses below 2,000, "Hard
          worker" (E030). The game reads all 4 bytes: earnings of 65,536
          and of 0x01000000 each gave "Hard worker" (E036).
      - id: expenses
        type: s4
        -status: verified
        doc: |
          The game reads all 4 bytes: expenses of 0x01000000 with earnings
          of 3,000 gave "Spend too much!" (E036).
  message:
    doc: A queued message, in the decompilation.
    seq:
      - id: message
        type: s2
        -status: verified
        doc: |
          The message's number in its text bank. For kind 2, a letter: the
          New Year letters are 1 to 25, and the number picks the sender
          (E027).
      - id: kind
        type: s1
        -status: verified
        doc: |
          -1 for a free entry, which the night skips and fills. 2 for the
          daily letters (E027). A waiting message keeps its kind when it
          moves to the mailbox: kind 5 stayed 5 (E044).
      - id: timer
        type: s1
        -status: verified
        doc: |
          In the waiting queue, the days left to wait: each night takes 1,
          and at 0 the message moves to the mailbox. The New Year letters
          waited 0 to 4 days, as the decompilation gives (E027). In the
          mailbox, the day of the season it arrived: the night removes a
          message whose timer is the new day, and the messages behind it
          move up. Mailbox timers 9, 4, and 5 on a night into day 5 kept
          the first two and removed the third, and the two messages that
          arrived got timer 5 (E044).
  basket:
    doc: |
      The decompilation adds each item put in the basket to these fields,
      and shipping the basket adds them to the shipped counts and value and
      clears them. An edited basket stayed through a day and a night
      (E044). With the basket taken out of the rucksack with R2 and estate
      flag bit 11 set, Square at the bin shipped 2 turnips and 120 written
      into the basket, and cleared it (E058). Putting an item in the basket
      wasn't tested.
    seq:
      - id: count
        type: u2
        -status: verified
        doc: The items in the basket, at most 30.
      - id: items
        type: u2
        repeat: expr
        repeat-expr: 25
        -status: verified
        doc: How many of each kind, in the order of the shipped counts.
      - id: contents_value
        type: s4
        -status: verified
        doc: |
          The basket's value, which shipping the basket adds to today's
          shipped value (E058).
  recipe:
    seq:
      - id: id
        type: u2
        enum: item
        -status: verified
        doc: |
          The dish's item ID, 0 for a free record: the kitchen's recipe
          list shows its name, such as "Salad" for 0xB3 (E042), and the
          first farm status page counts the others as recipes (E030).
      - id: value
        type: s2
        -status: verified
        doc: |
          The dish's value: cooking from the record puts the dish in the
          farmer's hands with this as its modifier, 77 from 77 (E042).
          Cooking the dish anew compares the new value with this one: a
          salad of 20 against 5 says "Looks better than the one before"
          and against 999 "Looks worse", and both offer to rewrite the
          record, which stores 20; against 20 it says "It's done!" and
          keeps the record (E056).
      - id: options
        type: u2
        -status: verified
        doc: |
          The utensils the dish needs, one bit each in the order of the
          estate's utensils: the record's page draws bit n's utensil in its
          cell n + 1, and cooking needs each utensil it names. A record
          with bit 1, without the frying pan, couldn't be cooked, and its
          page marked the pan (E042). Bits 3 to 6 draw and need the mixer,
          the whisk, the rolling pin, and the oven. Bits 7 to 11, the
          decompilation's sugar, salt, vinegar, soy sauce, and miso, each
          draw the seasoning set in the eighth cell and need it (E056).
      - id: values
        type: u2
        repeat: expr
        repeat-expr: 8
        -status: verified
        doc: |
          The ingredients' item IDs, 0 for none: the record's page draws
          them in order, and cooking needs each in the rucksack or the
          refrigerator, and uses it up. The salad's turnip left refrigerator
          slot 0 (E042).
  player:
    doc: |
      The player region, from RAM 0x80071A00, the decompilation's player
      record. Offsets count from image offset 0x3060.
    seq:
      - id: name
        type: u2
        repeat: expr
        repeat-expr: 9
        -status: verified
        doc: |
          The player's name, coded as animal names are, which the first
          farm status page shows (E030). The slot record holds a copy for
          the diary list (E023, E025).
      - id: stamina
        type: s2
        -status: verified
        doc: |
          The game loads it. Each use of the watering can took 1, and the night adds
          7 for each hour slept plus 50, at most 127, up to max_stamina: a
          save with 40 woke with 167 after 24 hours (E045).
      - id: max_stamina
        type: s2
        -status: verified
        doc: |
          The cap on stamina, 0 to 255 in the decompilation. The game loads
          it and measures stamina's bands against it: 40 of 200 set the
          latch of stamina under 3/10 on load (E045).
      - id: fatigue
        type: s2
        -status: verified
        doc: |
          0 to 100. The game loads it: an edited 75 read 74 once the house
          showed. Each use of the watering can added 1,
          and the night takes 2 for each hour slept plus 5: 74 woke as 21
          after 24 hours. At bedtime, 50 or more makes the farmer oversleep:
          74 added 240 minutes, and he woke at 10:00 and said "I
          overslept..." (E045).
      - id: tool_charge
        type: s2
        -status: verified
        doc: |
          The charge of the tool being swung (E042). The game clears it on
          load: an edited 7 read 0 (E045).
      - id: idle_frames
        type: s2
        -status: verified
        doc: |
          The frames the farmer has stood still. At 101 or more he lies down
          and sleeps where he stands. The game loads it: an edited 291 put
          him to sleep at once, and he lay down again after each button
          woke him until a script wrote 0 (E045).
      - id: mode_state
        type: s2
        -status: verified
        doc: |
          The frames left in a timed mode, or -2 when there's none, in the
          decompilation. -2 in every save seen. The game rebuilds it on
          load: an edited 100 read -2 once the house showed (E067).
      - id: rucksack_level
        type: s2
        -status: verified
        doc: |
          0 to 2. The rucksack holds 2 << rucksack_level tools and as many
          items: at 1, the toolbox screen showed 4 tool slots, where it
          showed 2 at 0 (E026, E030).
      - id: item_slots
        type: s2
        -status: verified
        doc: |
          The rucksack's item slots, which the game sets with
          rucksack_level: every save seen holds 2 << rucksack_level. The game
          loads it, and puts a carried item away only while the slot
          before it, item_slots - 1, is empty. With rucksack_level 1 and
          item_slots 2, R2 took the tomato out of slot 0 but couldn't put it
          back while slots 2 and 3 were empty; with 4 written from the same
          state, R2 put it in slot 2 (E067).
      - id: talk_villager
        type: s2
        -status: verified
        doc: |
          The villager talked to, or -1, in the decompilation. The game
          loads it, and the night sets it to -1 (E045).
      - id: talk_animal
        type: s2
        -status: verified
        doc: |
          The animal talked to, in the decompilation. The game loads it, and
          the night sets it to 0 (E045).
      - id: script_running
        type: s2
        -status: verified
        doc: |
          1 while a harvest sprite's script holds the farmer, in the
          decompilation. While it's 0, the game clears state flag bit 23,
          the scripted input, at once: from the same state, bit 23 written
          alone was cleared, and with this set to 1 the script's buttons
          moved the farmer. The game clears it on load: an edited 1 read 0
          (E067).
      - id: current_action
        type: s2
        -status: verified
        doc: |
          The item being used, in the decompilation. The game clears it
          when an area loads: an edited 0x77 read 0 after the load (E045).
      - id: woke_at
        type: u2
        -status: verified
        doc: |
          The minute of the day when the night ended, which the morning
          sets: 360, 6:00, even when the farmer overslept to 10:00. The game
          loads it and doesn't read it (E045).
      - id: slept_at
        type: u2
        -status: verified
        doc: |
          The minute of the day when the farmer went to bed: 1062, 5:42 PM,
          when he slept a little after 5:20 PM (E030), and 360 for a bed
          at 6:00. The night counts the hours slept from it and woke_at.
          The game loads it, and the bedtime replaces it (E045).
      - id: countdown
        type: s2
        -status: verified
        doc: |
          The frames left of a walk the game takes on its own, while state
          flag bits 1 and 3 are set. The game loads it: with 60 and the two
          bits, the farmer walked from X -90 to -2509 as the house showed,
          and the game cleared the bits when it ran out (E067). Without the
          bits, the game kept an edited 0x33 through a load and a night
          (E045).
      - id: facing_index
        type: s2
        -status: verified
        doc: |
          The direction of that walk, as the index of a table of D-pad
          buttons: 0 Up, 1 Right, 2 Down, and 3 Left. From one state, a walk
          of 30 frames with each index moved the farmer 1,189 units that way
          and left him facing it. The game loads it (E045, E067).
      - id: chick_toy
        type: s2
        -status: verified
        doc: The game clears it on load; an edited 1 read 0 (E045).
      - id: cow_reins
        type: s2
        -status: verified
        doc: |
          0 in every save seen. While it's set, X on a grown cow mounts it,
          and the farmer rides it, with state flag bits 7 and 8 set; with it
          at 0, X pets the cow. The game kept an edited 1 through a load
          (E067, E072).
      - id: latches
        type: u2
        -status: verified
        doc: |
          States that stay set until cleared. The game loads them, and sets
          the stamina and fatigue bands from the loaded values: stamina 40 of
          200 and fatigue 74 set bits 14 and 11. While bit 3 is set, a use of
          the watering can adds no fatigue and no skill; with it clear, each
          use added 1 fatigue and 40 skill. The night clears every bit
          (E045). The other bits' meanings are the decompilation's.
      - id: facing
        type: u2
        -status: verified
        doc: |
          Byte 0x38, image offset 0x3098: 0 Down, 1 Left, 2 Up, and 3 Right
          (E010). The game loads it: an edited 2 held after the load. The
          night sets it to 0, so every save the game makes holds 0 (E030).
      - id: previous_facing
        type: u2
        -status: verified
        doc: |
          Last frame's facing. The game rebuilds it: an edited 2 read the
          facing, 0, after the load (E045).
      - id: mode
        type: u2
        -status: verified
        doc: |
          What the farmer is doing: 1 in every save seen, and 0x54 then 0x2D
          while he lay down and slept (E045). The game rebuilds it on load:
          an edited 0x2C, falling asleep, read 1, and the farmer stood
          (E067).
      - id: previous_mode
        type: s2
        -status: verified
        doc: |
          The game rebuilds it: an edited 0x31 read 1 after the load
          (E045).
      - id: tool_skill
        type: u2
        repeat: expr
        repeat-expr: 5
        -status: verified
        doc: |
          Image offset 0x30A0. Each tool's skill, in tool_kind order: the
          "Level" page shows 6,000 as 100%. Verified (E015).
      - id: pad_4a
        size: 2
        -status: verified
        doc: Kept through a load and a night, and saved as it was (E045).
      - id: script_steps
        type: u4
        -status: verified
        doc: |
          The RAM address of an event's list of steps for the farmer, in
          the decompilation. 0 in every save seen. The game clears it on
          load: an edited 0x80012340 read 0 (E067).
      - id: target
        type: u4
        -status: verified
        doc: |
          The RAM address of the record the farmer last picked up. The game
          loads it: an edited 0x80012350 held. X on the dog wrote
          0x800759E4, the dog's record (E067).
      - id: target_flags
        type: s4
        -status: verified
        doc: |
          The kind of that record, a bit each, in the decompilation: 0x100
          the dog. The game loads it: an edited 0x5555 held, and the night
          kept it (E045). X on the dog wrote 0x2100 (E067).
      - id: happiness
        type: s4
        -status: hypothesized
        -why: "Nothing in the game changes it (E067)."
        doc: |
          0 to 0xFFFF, in the decompilation. Kept through a load and a night
          (E045). It stays hypothesized because nothing in the game changes
          it: the decompilation's only writers are a new game, which sets
          0, and the developers' debug window, and no call of the function
          that adds to it passes a change (E067).
      - id: money
        type: u4
        -status: verified
        doc: |
          Image offset 0x30BC. The farm status screen shows at most
          9,999,999. Verified (E009, E015).
      - id: medals
        type: u4
        -status: verified
        doc: |
          Image offset 0x30C0. The horse race shows the value. Verified
          (E020). The game reads all 4 bytes: the race's bets board showed
          65,536 and 70,000 as they are, and 100,000 and 0x01000000 as
          99,999, its cap (E036). After a race the game writes the capped
          total back through a signed 2-byte value: 100,000 became -31,073
          (E077).
      - id: script_held
        type: s4
        -status: verified
        doc: |
          The buttons a script holds for the farmer, which replace the pad
          while state flag bit 23 is set. Kept through a load and a night
          (E045). With 0x2000, Right, the farmer walked Right from X -90 to
          30701 in 120 frames once a write set bit 23 and script_running
          (E067).
      - id: script_pressed
        type: s4
        -status: verified
        doc: |
          The buttons a script presses for the farmer, as script_held is
          for the buttons held. Kept through a load and a night (E045). With
          0x800, Start, the game opened the farm status screen's background
          within 60 frames, as Start on the pad opens the screen (E067).
      - id: state_flags
        type: u4
        -status: verified
        doc: |
          What the farmer is doing, a bit each, in the decompilation. On
          load, the game cleared bit 18 and kept bits 16, 19, 24, and 31, and
          the night kept them too. Sleeping where he stood set bits 12, 22,
          and 29, and every save holds bits 2 and 26 (E045).
      - id: confession_counts
        type: s2
        repeat: expr
        repeat-expr: 6
        -status: verified
        doc: |
          What the farmer can confess at the church, each count at most 15,
          in the decompilation: littered, razzed villager, didn't feed
          animal, let animal die, was mean to animal, and overslept. The
          confessional box lists the two highest counts, with a third line
          that no count backs, and confessing one takes 1 off its count and
          forgives it: loaded counts of 5 and 3 were listed, and went down
          when confessed (E074).
          An item thrown on the ground in the village's map, 19, adds 1 to
          the first and takes 1 friendship from every villager. A gift that
          a villager hates adds 1 to the second (E074). Each night adds 1
          to the third while estate flag bit 27 is set (E045). Each animal
          that died adds 1 to the fourth, at its funeral (E067). A tool that
          hits an animal adds 1 to the fifth (E074). Nothing seen raises the
          sixth: the decompilation adds the hours past 8:00 at the morning's
          step, which runs at 6:00, before oversleeping moves the clock, and
          a night that overslept until 10:00 left it at 8 (E045).
      - id: sound_sequence
        size: 2
        -status: hypothesized
        -why: "Only a new game reads it, so a loaded save never uses it (E045)."
        doc: |
          Kept through a load and a night (E045). In the decompilation,
          only a new game reads it, to play the voice after the name is
          entered, so a loaded save never uses it.
      - id: birthday
        type: s2
        repeat: expr
        repeat-expr: 2
        -status: verified
        doc: |
          Image offset 0x30DE. The season and the day, counted from 0. On
          the morning that the date matches, the game sets event flag 0x97,
          and Popuri, at 40,000 affection, sent letter 41 (E045).
      - id: pad_82
        size: 2
        -status: verified
        doc: Kept through a load and a night, and saved as it was (E045).
      - id: held
        type: stored_item
        repeat: expr
        repeat-expr: 2
        doc: |
          Image offset 0x30E4. The tool in hand, then the item carried. R1
          and R2 swap them with the rucksack's slots (E026).
      - id: tools
        type: stored_item
        repeat: expr
        repeat-expr: 8
        doc: |
          Image offset 0x30F0. The tool slots of the rucksack. The toolbox
          screen shows 2 << rucksack_level of them. Verified for slots 0
          and 1 (E026), and at rucksack_level 2 for all 8: R1 brought each
          tool into the hand in turn (E067).
      - id: items
        type: stored_item
        repeat: expr
        repeat-expr: 8
        doc: |
          Image offset 0x3120. The item slots of the rucksack. The icebox
          and cabinet screens show 2 << rucksack_level of them. Verified
          for slots 0 and 1 (E026), and at rucksack_level 2 for all 8: R2
          brought each item into the farmer's arms in turn (E067).
      - id: shown
        type: stored_item
        -status: verified
        doc: |
          The item being shown or used. The game rebuilds it on load: an
          edited 0x1C read 0x11B, and other loads read 0x11C to 0x11E
          (E045).
      - id: pad_f6
        size: 6
        -status: verified
        doc: Kept through a load and a night, and saved as it was (E045).
      - id: place
        type: place
        -status: verified
        doc: |
          Image offset 0x315C. The game rebuilds it from the area on load:
          an edited 0x7FFF and 0x7FFE read 0 and 2 in the house (E045).
      - id: position
        type: saved_position
        doc: |
          Image offset 0x3160. The farmer's X, height, and Z (E010, E011).
          The game saves after the night, so every save holds where the
          farmer wakes, X -90, Z 541 in the first house. The game doesn't
          keep it: an edited X 300, Z -300 loaded, and within 1,200 frames
          the game moved the farmer to the house's wake spot (E030), which
          is X 791, Z 258 in the house at level 1 (E031).
      - id: velocity
        type: s4
        repeat: expr
        repeat-expr: 3
        -status: verified
        doc: |
          This frame's step, in the decompilation. 0 in every save seen. The
          game clears it on load: an edited 111, 222, and 333 read 0 (E067).
      - id: pad_11c
        size: 4
        -status: verified
        doc: Kept through a load and a night, and saved as it was (E045).
      - id: trail
        type: vector
        repeat: expr
        repeat-expr: 10
        -status: verified
        doc: |
          The farmer's last positions, in the decompilation. The game
          rebuilds them on load: every point, with its fourth word, read
          the position and 0 (E045).
      - id: slow_trail
        type: vector
        repeat: expr
        repeat-expr: 10
        -status: verified
        doc: Rebuilt on load, as trail is (E045).
      - id: second_sprite
        size: 0x30
        -status: verified
        doc: |
          The animation block of the farmer's body, with RAM addresses. The
          game rebuilds it on load: markers 0xA0 to 0xCF read the RAM
          addresses that card copy 010 holds (E067).
      - id: sprite
        size: 0x30
        -status: verified
        doc: |
          The animation block that an event binds for the farmer, with RAM
          addresses. The game loads it and keeps it: markers 0x50 to 0x7F
          held through the load, a walk outside, and a funeral, and the
          farmer was drawn as usual. The game draws the farmer from it while
          state flag bit 20 is set: setting the bit with the markers in place
          stopped the game, and with the body's block copied in, the game ran
          on and drew a garbled farmer (E067).
      - id: wedding
        type: wedding
        -status: verified
        doc: |
          Image offset 0x3320. The player's own wedding, with groom 41, the
          player. On the first morning in the house on or after its date,
          while event flag 0x1B is set, the wedding plays at the church; it
          stamps the date, weekday included, with the day's, sets the wife
          and the bride's married flag, and copies the date into the
          family's selection date. A record dated day 2 for Karen, loaded
          on day 4, held the wedding and read day 4 and weekday 4 (E072).
      - id: cue
        type: cue
        -status: verified
        doc: |
          An icon over the farmer, drawn while the phase counts down. The
          game loads it: icon 0x4444 with phase 85 kept the game on "Now
          Loading" for more than 7,800 frames (E045).
      - id: toys
        size: 0x34
        repeat: expr
        repeat-expr: 5
        -status: verified
        doc: |
          Five records of 4 bytes, then the animation block of a toy that
          the farmer carries, with RAM addresses. The game draws the first
          while the chick's toy is set, in the decompilation. It keeps each
          record's first 4 bytes and rebuilds the block on load: markers
          read the blocks that card copy 010 holds, while the first 4 bytes
          kept theirs through a load and a night, and were saved (E069).
      - id: trail_poses
        type: u2
        repeat: expr
        repeat-expr: 20
        -status: verified
        doc: |
          An animation and a facing for each point of slow_trail. The game
          rebuilds them on load (E045).
  field_tile:
    doc: |
      One 8-byte tile of the field or the greenhouse. The night's update,
      planting, watering, and harvesting read and set every field as the
      decompilation's field code does (E029).
    seq:
      - id: value
        type: u2
        -status: verified
        doc: |
          What the tile holds: soil (0x167 to 0x169, as in ground), the item
          ID of the seed of a crop growing there, or an object, such as a
          stone (0x3A), a branch (0x3E), or weeds (0x40). A 2-by-2 object
          holds its item ID in its top-left tile and 0x16C to 0x174 in the
          other three; the item enum names these. Verified for six crops,
          tilled and watered soil, and the stones, branches, and weeds seen
          on screen (E029).
        enum: item
      - id: ground
        type: u2
        -status: verified
        doc: |
          The soil under the tile: 0x167 untilled, 0x168 tilled, 0x169
          watered, 0x16A sown, and 0x16B watered and sown. The night dries
          0x169 to 0x168 and 0x16B to 0x16A, and rain the next morning waters
          the field's tilled and sown tiles; a crop that reaches its next
          stage goes back to 0x168 (E029).
        enum: item
      - id: stage
        type: u1
        -status: verified
        doc: |
          A crop's growth stage, from 0 when sown to the crop's grown stage,
          when it can be picked. The screen draws a crop by its value and
          stage (E029). Leftover values on tiles without a crop, which the
          game doesn't read there.
      - id: days_watered
        type: u1
        -status: verified
        doc: |
          The days a crop has been watered at its stage. Each night on
          watered ground adds 1, and the stage moves on, with this back at
          0, once it reaches the crop's days for that stage (E029). The
          decompilation names it unused_5 in the type, but its code reads
          it as the days. Leftover values on tiles without a crop.
      - id: growth_flags
        type: u2
        -status: verified
        doc: |
          Bit 15 skips one day's growth: the night clears it instead of
          adding a day, and a harvest that leaves a regrowing crop sets it
          (E029). The low 4 bits pick grown grass's look among its
          neighbours: at 0 each grass tile draws as a separate square, and
          other values join it to the next. Bits 4 to 14 changed nothing
          drawn, and a night kept them (E037).
  requests:
    doc: |
      The pending requests: the events waiting to run, first slot first. A
      trigger or a script queues an event in the first free slot, and the
      game runs the first slot until its script ends, then moves the next
      slots up (E047, E068).
    seq:
      - id: state
        type: u4
        enum: request_state
        -status: verified
        doc: |
          The first request's step. The game loads it and runs that step:
          with 0, a request for event 287 started its script, set the
          event's done flag, and moved to 1 while the script ran; with 3,
          it read the script and ran it without the start, so the done flag
          stayed clear and the arguments kept their values. With 1 or 2 and
          that request queued, the load stayed on "Now Loading" for more
          than 5,000 frames. With 1 or 2 and the queue free, the game loaded
          normally and kept the value. A finished script sets it back to 0,
          and every save the game made held 0 (E068).
      - id: items
        type: request
        repeat: expr
        repeat-expr: 5
  request:
    seq:
      - id: value
        type: s2
        -status: verified
        doc: |
          The event request's ID, -1 for an empty slot. The game loads the
          queue and runs its first slot: a request with ID 0 for another
          place was dropped at once, and the next slot moved up with its
          arguments (E047). Every request seen had ID 0, the event script
          request, which is the only entry of the decompilation's handler
          table (E068).
      - id: args
        type: s2
        repeat: expr
        repeat-expr: 5
        -status: verified
        doc: |
          The event, the place, whether to skip the done flag, and two
          values that the start clears. The first is the event whose
          script runs: 287 ran event 287's offer in the house, where its
          trigger never fires, and its script wrote day value 2. The
          second is the place the request is for: the game dropped a
          request whose second argument, 0x7E, wasn't the house (E047),
          and ran one with 2, the house. When 1 is the third, the start
          leaves the event's done flag clear; with 0, it set flag 0x21A,
          event 287's. A repeatable trigger queued event 287 with 1. The
          start clears the second, the fourth, and the fifth: markers
          0x3333 and 0x4444 read 0 while the script ran (E068). A free
          slot's arguments were kept as they moved up (E047).
  runs:
    doc: |
      The estate's 19 record runs: a RAM address and a count for each. Every
      save seen held the same table, and entries 16 and 18 point to the
      records copied at image offsets 0x213C and 0x222C (E023). The game
      saves the table and doesn't load it: a save with it zeroed loaded and
      played normally, RAM kept the usual table, and the next save held it
      again (E033).
    seq:
      - id: records
        type: u4
        repeat: expr
        repeat-expr: 19
        -status: verified
      - id: counts
        type: s2
        repeat: expr
        repeat-expr: 19
        -status: verified
      - id: pad_72
        size: 2
        -status: verified
        doc: |
          Padding, saved from RAM with the table, which the game doesn't
          load: an edited 0xA5 0x5A read 0 in RAM, and the next save held
          0 (E072).
  world:
    seq:
      - id: weather
        type: s2
        -status: verified
        doc: |
          Image offset 0x6088. Today's weather: 0 sunny and 1 rain, then
          snow, storm, and blizzard, in the decompilation. The game sets
          event flag 0x12 plus this value each morning (E021). A morning
          with 1 waters the field (E029). Verified for 0 and 1.
      - id: weather_tomorrow
        type: s2
        -status: verified
        doc: |
          Tomorrow's weather, coded as weather. The night moves it to
          weather and rolls a new one (E029). Verified for 0 and 1.
      - id: options
        type: settings
      - id: rival_weddings
        type: wedding
        repeat: expr
        repeat-expr: 5
        doc: |
          Image offset 0x6098. Karen and Rick, Ann and Cliff, Elli and the
          doctor, Mary and Gray, and Popuri and Kai. A wedding planned for
          Karen and Rick, Rick as groom and Karen as bride, set event flags
          0x21, married, and 0x26, the wedding today, on its morning (E047),
          and a wedding whose date had passed was held on the next night
          (E068).
  settings:
    doc: |
      The settings on the Configuration page of the bookshelf's menu. The
      page shows the loaded value of each, and the night keeps them (E032).
    seq:
      - id: message_type
        type: s2
        -status: verified
        doc: |
          "Move main character": 0 to 2 for Type 1 to Type 3. Verified for 0
          and 2.
      - id: vibration
        type: s2
        -status: verified
        doc: 1 when the controller vibrates, "ON". Verified for 0 and 1.
      - id: stereo
        type: s2
        -status: verified
        doc: 1 for stereo, 0 for mono. Verified for 0 and 1.
      - id: status_latch
        type: s2
        -status: verified
        doc: |
          "Show clock": 1 for Yes, 0 for No. The decompilation calls it the
          status latch. Verified for 0 and 1.
      - id: unused
        type: s2
        repeat: expr
        repeat-expr: 2
        -status: verified
        doc: |
          The game keeps them and doesn't read them: 0x1234 and 0x5678 came
          through a load and a night, and were saved (E047).
  wedding:
    doc: A wedding, 12 bytes.
    seq:
      - id: date
        type: date
      - id: groom
        type: s2
        -status: verified
        doc: |
          A villager index, or -1. On a rival wedding's day, the game set
          flag bit 3 of the groom's and the bride's records (E047).
      - id: bride
        type: s2
        -status: verified
        doc: A villager index, or -1 (E047).
  day_counts:
    doc: |
      Day counters. Each night adds 1 to every counter that isn't 0xFF, up
      to 120; 0xFF stops a counter (E032). Events read and reset them, in
      the decompilation.
    seq:
      - id: counters
        type: u1
        repeat: expr
        repeat-expr: 128
        -status: verified
      - id: counters_2
        type: u1
        repeat: expr
        repeat-expr: 8
        -status: verified
        doc: |
          Counted like the first ones, but the decompilation skips the night
          on a dated event, while a wedding offer waits, and in a storm or a
          blizzard. Verified on a sunny night (E032), and in a storm, which
          left them as they were while the first bank counted (E047).
      - id: values
        type: u1
        repeat: expr
        repeat-expr: 128
        -status: verified
        doc: |
          Values that event scripts and triggers keep, each by its index.
          Value 2 counts the traveling salesman's flower vase offers: event
          287, as the farmer leaves the house, needs it below 4, and its
          script adds 1 when you don't buy and sets it to 4 when you do. With
          3, the event played; with 4, it didn't. Its script set 4 from
          0x10 on a purchase and 0x11 from 0x10 on a refusal (E068). In the
          decompilation, value 3 is the year of an invitation, plus one, and
          on the disc, scripts 154, 182, 148, and 353 to 404 read or write
          values 0, 1, 4, and 5 the same way; nothing names values 6 to 127.
          Markers in values 64 to 127 were kept through a load and a night
          (E047).
  sky_tint:
    doc: |
      The sky's tint, which moves toward a target color in steps, from the
      weather's table, in the decompilation.
    seq:
      - id: color
        type: s4
        repeat: expr
        repeat-expr: 3
        -status: verified
        doc: |
          Red, green, and blue. The game rebuilds the whole tint on load:
          markers in every field read the first color of the weather's
          table, 245760, 184320, and 30720, with every other field 0 (E047).
      - id: step
        type: s4
        repeat: expr
        repeat-expr: 3
        -status: verified
        doc: Rebuilt on load (E047).
      - id: steps_taken
        type: s4
        -status: verified
        doc: Rebuilt on load (E047).
      - id: steps_to_take
        type: s4
        -status: verified
        doc: Rebuilt on load; 1 in every save seen (E047).
      - id: index
        type: s4
        -status: verified
        doc: Rebuilt on load (E047).
  family:
    doc: The player's family, in the decompilation.
    seq:
      - id: address_mode
        type: u2
        -status: verified
        doc: |
          The name the wife calls the player, which her lines insert: 0 his
          name, 1 "Honey", and 2 "Darling". Values 1 and 2 were kept through
          a load and a night (E048). When Karen asks what to call you, the
          answers "Dear", "Honey", and "Darling" set 0, 1, and 2, and her
          next line began with the player's name, "Honey", and "Darling"
          (E069). A value written after the answer changed the name in that
          line (E078).
      - id: child_growth_days
        type: u2
        -status: verified
        doc: |
          Days since the child was named. Each night adds 1 while the couple
          has a child, up to 300 in the decompilation; at 60 the child
          reaches level 1: 59 read 60, and the child's level and flags
          changed. Without a child, 59 was kept (E048).
      - id: pregnancy_days
        type: u2
        -status: verified
        doc: |
          Each night adds 1 while event flag 0x4E, pregnant, is set: 4 read
          5 (E048).
      - id: wife_requests
        type: u2
        -status: verified
        doc: |
          Each night adds 1, up to 3 in the decompilation, while the wife's
          affection is at most 15,000, and sets event flags 0x4D and 0xAF:
          1 read 2 at 10,000 affection, and stayed 1 at 20,000 (E048).
          Event 303 brings the wife home on a festival morning and sets it to
          0 (E086).
      - id: pregnancy_ticks
        type: s2
        -status: verified
        doc: |
          Each night adds 1 up to 30 while the couple has no child: 12 read
          13. Only at 30 can the pregnancy start, so 65,000 affection
          started none at 12. With a child, 12 was kept (E048).
      - id: wife_index
        type: s2
        -status: verified
        doc: |
          -1 for none, or 0 to 4: Karen, Ann, Elli, Mary, and Popuri, in the
          decompilation. The first farm status page shows the wife's name
          and portrait from it. Verified for -1 and 0 (E032).
      - id: wife_villager
        type: s2
        -status: verified
        doc: |
          The wife's villager index. The night reads her affection from it:
          with index 7, Ann, at 20,000 and Karen at 0, the wife's requests
          didn't count (E048).
      - id: wife_ignored_days
        type: s2
        -status: verified
        doc: |
          Days the wife wasn't talked to. Each night adds 1 unless event
          flag 0x4B is set, which resets it: 7 read 8, and 0 read 1 (E048).
      - id: child_level
        type: s2
        -status: verified
        doc: |
          0 to 2. Set to 1 when the growth days reach 60, with event flag
          0x51 set and 0x50 cleared (E048).
      - id: pad_12
        size: 2
        -status: verified
        doc: |
          Padding. The game keeps it: 0x1212 came through a load and a
          night, and was saved (E069).
      - id: child_named
        type: s4
        -status: verified
        doc: |
          1 once the child is named: the first farm status page then shows
          the child's name (E032). Verified for 0 and 1.
      - id: child_name
        type: u2
        repeat: expr
        repeat-expr: 9
        -status: verified
        doc: The child's name, coded as animal names (E032).
      - id: selection
        type: selection_date
        doc: |
          The date the bride was chosen. On its season and day, the morning
          sets event flag 0x99 while the player is married: Spring 6 set it,
          and Summer 6 didn't (E048).
      - id: pad_32
        size: 2
        -status: verified
        doc: |
          Padding. The game keeps it: 0x3232 came through a load and a
          night, and was saved (E069).
  ending:
    doc: The ending, in the decompilation.
    seq:
      - id: route
        type: u2
        -status: verified
        doc: |
          Two uses. Until the ending, the offers' day stamp: year times 120,
          plus season times 30, plus the day. Turning on the TV on a
          Saturday writes today's stamp, and the offers advance once a day:
          0x1234 read 5 on Spring 6 (E048). Then the ending's route, 0 to
          16: on the morning of Spring 1 in year 3, event 347 writes it from
          the farm, and its script branches on it. Married to Ann, 0x1234
          read 1, the slot of the wife, and the mayor took the farmer to a
          gathering in the square; single, with two villagers' friendship
          at 50 and few shipments, it read 13, and the mayor asked the
          farmer to leave the village for the few crops he sold (E069). The
          route is the wife's slot, 0 to 4, or the first that holds: 10 for
          10 animals that died, 12 for no villager's friendship at 50, 13
          for 10 shipped items or fewer, 14 for a field less than 6%
          planted, 15 for no girl's affection at 500, and 16 for a dog's
          under 6. Otherwise, it's 5 plus the slot of the girl with the most
          affection: with Elli's at 900, 7 (E078).
      - id: offers
        type: u1
        repeat: expr
        repeat-expr: 9
        -status: verified
        doc: |
          Nine offers: 0 free, 1 offered, 2 accepted, 3 paid, and 0xFF
          closed. Turning on the TV on a Saturday, in the house at level 1,
          freed accepted offer 0 and offered offer 1, and left paid offer 3:
          2, 0, 0, 3 read 0, 1, 0, 3. In the house at level 0, nothing
          changed, as in the decompilation (E048).
      - id: pad_b
        size: 1
        -status: verified
        doc: |
          Padding, which nothing reads in the decompilation: 0xAB was kept
          through a load and a night (E048).
      - id: book_stages
        type: u1
        repeat: expr
        repeat-expr: 10
        -status: verified
        doc: |
          The stage of each of the library's ten bookshelves, which the
          decompilation calls the ending's tracks. X at a shelf, a zone of
          kind 35 whose value is the shelf's index, shows the text of the
          stored stage and moves the stage on by the shelf's rule, in the
          decompilation. 0 sets 1. Shelves 4, 5, 7, and 8 count up to 2, 5,
          7, and 3 and go back to 1. Shelves 0 to 2 stay at 1 until a flag
          is set, 0x64, 0x63, and 0x65 in that order, then alternate 1 and
          2; shelf 3 does the same with 10 fish in the pond, and moves
          through texts 3 to 5 once flag 0x66 is set (E078). Shelf 6 shows text 5 in Spring and 2 in Fall
          without moving, and otherwise goes 1, 3, 4. Loaded 0, 2, 1, 2, 1, 3,
          3, 4, 2, and 1, the ten shelves read 1, 1, 1, 1, 2, 4, 3, 5, 3,
          and 5 after one read each, on Spring 5, with Mary at 55,000
          affection. Shelf 5 at 3 showed "Village Festivals - 3 -", and
          shelf 8 at 2 "Creatures of the Mountain - 2 -" (E069). Markers 1
          to 10 were kept through a load and a night (E048).
      - id: book_9_visits
        type: u1
        repeat: expr
        repeat-expr: 2
        -status: verified
        doc: |
          Shelf 9's two counts, up to 2: the first while flag 0x13D or
          0x143 is set, the second while Mary's affection is at least
          55,000. Under 2, a read adds 1 and shows book 3 or 5; at 2, the
          shelf alternates books 3 and 4, or 5 and 6. With neither, it
          alternates books 1 and 2 (E078). With Mary at 55,000,
          0 and 1 read 0 and 2, and the stage 5 (E069). 2 and 1 were kept
          through a load and a night (E048).
  saved_position:
    doc: The farmer's position, laid out as a vector.
    seq:
      - id: x
        type: s4
        -status: verified
      - id: y
        type: s4
        -status: verified
        doc: |
          The height. 0 in every save seen. The load puts the farmer on the
          ground: an edited -50 read 0 when the house showed (E072).
      - id: z
        type: s4
        -status: verified
      - id: pad
        type: s4
        -status: verified
        doc: |
          Padding. The game keeps it: 0x5AA5A55A came through a load and a
          night, and was saved (E072).
  vector:
    doc: |
      A position or a speed, 16 bytes. Verified in the animal records'
      head (E039); its other uses cap it at hypothesized.
    seq:
      - id: x
        type: s4
        -status: verified
      - id: y
        type: s4
        -status: verified
        doc: The height.
      - id: z
        type: s4
        -status: verified
      - id: pad
        type: s4
        -status: verified
        doc: |
          The game loads it and saves it unchanged: no record's marker
          changed through a day and a night (E039).
  place:
    doc: Verified for the animal records' area (E038, E039); the player's is hypothesized.
    seq:
      - id: map
        type: s2
        -status: verified
        doc: |
          For a walking animal, the frames since it chose its last step: the
          game counts it up and sets it back to 0 at the step's limit, so a
          saved 1000 read 62, then 145, 17, and 40 (E052). A chicken that
          stood kept 0x7FFF through a day and a night (E040). The name is
          the decompilation's, which uses the same field as a map for the
          villagers.
      - id: area
        type: s2
        -status: verified
        doc: |
          The area: 1 the farm, 4 the coop, 5 the barn, and 0x28 the harvest
          sprites' home. A harvest sprite given area 1 appears on the farm
          (E038), and the night puts an animal at its area's spot: a chicken
          in area 4 at the coop's, a cow and a sheep in area 5 at the barn's
          (E039).
  cue:
    doc: Verified in the animal records' head (E039); the player's is hypothesized.
    seq:
      - id: id
        type: s2
        -status: verified
        doc: -1 when idle.
      - id: phase
        type: s2
        -status: verified
enums:
  animal_kind:
    0: none
    0x106:
      id: adult_dog
      doc: |
        The game draws the dog as an adult and sets flag bits 15 and 23 on
        load (E040). A night into Fall of the first year makes it from 0x107
        (E080).
    0x107:
      id: dog
      doc: |
        The young dog, seen in the dog's record (E019). Verified: every save so far holds it, and 0x106 gives the
        adult (E040).
    0x109:
      id: chicken
      doc: Verified (E018).
    0x10a:
      id: chick
      doc: Verified (E028).
    0x15e:
      id: pony
      doc: Verified (E028).
    0x15f:
      id: horse
      doc: Verified (E019).
    0x160:
      id: calf
      doc: Verified (E028).
    0x161:
      id: young_cow
      doc: Verified (E028).
    0x162:
      id: cow
      doc: Verified (E019).
    0x163:
      id: visiting_cow
      doc: |
        A cow in the table that places the ranch's animals. The game never
        writes it in a record, but counts it as a cow in one. Verified (E085).
    0x164:
      id: lamb
      doc: Verified (E028).
    0x165:
      id: sheep
      doc: Verified (E019).
    0x166:
      id: visiting_sheep
      doc: A sheep, as 0x163 is a cow. Verified (E085).
  villager_index:
    0: unnamed_0
    1: jeff
    2: sasha
    3:
      id: karen
      doc: Verified for her affection (E020).
    4: saibara
    5:
      id: gray
      doc: Verified for friendship (E027).
    6: doug
    7:
      id: ann
      doc: Verified for her affection (E020).
    8:
      id: doctor
      doc: Verified for friendship (E027).
    9:
      id: elli
      doc: Verified for her affection (E020).
    10: pastor_carter
    11:
      id: cliff
      doc: Verified for friendship (E027).
    12:
      id: basil
      doc: Verified for friendship (E027).
    13: anna
    14:
      id: mary
      doc: Verified for her affection (E020).
    15: barley
    16:
      id: may
      doc: Verified for friendship (E027).
    17:
      id: mayor_thomas
      doc: Verified for friendship (E027).
    18: lillia
    19:
      id: rick
      doc: Verified for friendship (E027).
    20:
      id: popuri
      doc: Verified for her affection (E020).
    21:
      id: duke
      doc: Verified for friendship (E027).
    22: manna
    23:
      id: ellen
      doc: Verified for friendship (E027).
    24: gotz
    25:
      id: kai
      doc: Verified for friendship (E027).
    26: unnamed_26
    27: unnamed_27
    28: harris
    29: kano
    30: gourmet
    31: louis
    32: greg
    33: unnamed_33
    34: stu
    35: won
    36: child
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
  # The event request's step, from the decompilation's farm_state.h (E068).
  request_state:
    0: start
    1: run
    2: finish
    3: load_wait
  # Item IDs, from the decompilation's src/include/items.h. The game
  # explained 1 to 0x13F with texts that fit (E080), so they are verified.
  # From 0x140, those without a status are hypothesized.
  item:
    0x0: nothing
    0x1: sickle
    0x2: copper_sickle
    0x3: silver_sickle
    0x4: gold_sickle
    0x5: mystrile_sickle
    0x6: hoe
    0x7: copper_hoe
    0x8: silver_hoe
    0x9: gold_hoe
    0xa: mystrile_hoe
    0xb: ax
    0xc: copper_ax
    0xd: silver_ax
    0xe: gold_ax
    0xf: mystrile_ax
    0x10: hammer
    0x11: copper_hammer
    0x12: silver_hammer
    0x13: gold_hammer
    0x14: mystrile_hammer
    0x15: watering_can
    0x16: copper_watering_can
    0x17: silver_watering_can
    0x18: gold_watering_can
    0x19: mystrile_watering_can
    0x1a:
      id: milker
      doc: Verified (E026).
    0x1b:
      id: clippers
      doc: Verified (E026).
    0x1c:
      id: brush
      doc: Verified (E026).
    0x1d:
      id: bell
      doc: Verified (E026).
    0x1e: animal_medicine
    0x1f: cow_miracle_potion
    0x20: sheep_miracle_potion
    0x21:
      id: blue_feather
      doc: Verified (E026).
    0x22: turnip_seeds
    0x23: potato_seeds
    0x24: cucumber_seeds
    0x25: strawberry_seeds
    0x26: cabbage_seeds
    0x27: tomato_seeds
    0x28: corn_seeds
    0x29: onion_seeds
    0x2a: pumpkin_seeds
    0x2b: pineapple_seeds
    0x2c: eggplant_seeds
    0x2d: carrot_seeds
    0x2e: sweet_potato_seeds
    0x2f: spinach_seeds
    0x30: green_pepper_seeds
    0x31: moondrop_seeds
    0x32: pink_cat_seeds
    0x33: magic_red_seeds
    0x34: toy_flower_seeds
    0x35: orange_cup_seeds
    0x36: grass_seeds
    0x37:
      id: ocarina
      doc: Verified (E026).
    0x38:
      id: fishing_rod
      doc: Verified (E026).
    0x39: fishing_pole
    0x3a: stone
    0x3b: big_stone
    0x3c: rock
    0x3d: stump
    0x3e: branch
    0x3f: lumber
    0x40: weeds
    0x41: turnip
    0x42: potato
    0x43: cucumber
    0x44: strawberry
    0x45: cabbage
    0x46:
      id: tomato
      doc: Verified (E026).
    0x47: corn
    0x48: onion
    0x49: pumpkin
    0x4a: pineapple
    0x4b: eggplant
    0x4c: carrot
    0x4d: sweet_potato
    0x4e: spinach
    0x4f: green_pepper
    0x50: grass
    0x51: moon_drop_flower
    0x52: pink_cat_flower
    0x53: blue_magic_red_flower
    0x54: red_magic_red_flower
    0x55: toy_flower
    0x56: orange_cup_fruit
    0x57:
      id: apple
      doc: Verified (E026).
    0x58: bamboo_shoot
    0x59: wild_grape
    0x5a: mushroom
    0x5b: poisonous_mushroom
    0x5c: truffle
    0x5d: blue_grass
    0x5e: red_grass
    0x5f: green_grass
    0x60: mystrile
    0x61: orichalcum
    0x62: adamantite
    0x63: ketchup_recipe
    0x64: basket
    0x65: dog_ball
    0x66: coin
    0x67:
      id: power_berry
      doc: Verified (E026).
    0x68: fodder
    0x69: chicken_feed
    0x6a: fodder_06a
    0x6b: chicken_feed_06b
    0x6c: fish_food_06c
    0x6d: rucksack_level_2
    0x6e: rucksack_level_3
    0x6f: pocketstation
    0x70: gift_wrap
    0x71: vase
    0x72: knife
    0x73: frying_pan
    0x74: pot
    0x75: mixer
    0x76: whisk
    0x77: rolling_pin
    0x78: oven
    0x79: seasoning_set
    0x7a: gold_ore
    0x7b: silver_ore
    0x7c: copper_ore
    0x7d: carp_print
    0x7e: char_print
    0x7f: catfish_print
    0x80: squid_print
    0x81: angler_print
    0x82: sea_bream_print
    0x83: beehive
    0x84: fish_food
    0x85: orange_cup_fruit_edible
    0x86:
      id: egg
      doc: Verified (E026).
    0x87: spa_boiled_egg
    0x88: mayonnaise_s
    0x89: mayonnaise_m
    0x8a: mayonnaise_l
    0x8b: milk_s
    0x8c: milk_m
    0x8d:
      id: milk_l
      doc: Verified (E026).
    0x8e: cheese_s
    0x8f: cheese_m
    0x90: cheese_l
    0x91: wool_s
    0x92: wool_m
    0x93: wool_l
    0x94: yarn_ball_s
    0x95: yarn_ball_m
    0x96: yarn_ball_l
    0x97: honey
    0x98: sugdw_apple
    0x99: rice_ball
    0x9a: bread
    0x9b: bodigizer
    0x9c: bodigizer_xl
    0x9d: turbojolt
    0x9e: turbojolt_xl
    0x9f: wine
    0xa0: grape_juice
    0xa1: large_fish
    0xa2: medium_fish
    0xa3: small_fish
    0xa4: gift
    0xa5: oil
    0xa6: flour
    0xa7: curry_powder
    0xa8: set_meal
    0xa9: wild_grape_wine
    0xaa: milk
    0xab: water
    0xac: snowcone
    0xad: veggie_pancake
    0xae: fried_rice
    0xaf: stir_fry
    0xb0: miso_soup
    0xb1: stew
    0xb2: curry
    0xb3: salad
    0xb4: fruit_juice
    0xb5: vegetable_juice
    0xb6: mixed_juice
    0xb7: sandwich
    0xb8: pickled_turnips
    0xb9: fries
    0xba: pickles
    0xbb: strawberry_jam
    0xbc: strawberry_milk
    0xbd: tomato_juice
    0xbe: popcorn
    0xbf: pumpkin_pudding
    0xc0: happy_eggplant
    0xc1: sweet_potato_dish
    0xc2: roasted_potatoes
    0xc3: greens
    0xc4: scrambled_eggs
    0xc5: omelet
    0xc6: boiled_egg
    0xc7: hot_milk
    0xc8: butter
    0xc9: cheesecake
    0xca: cheese_fondue
    0xcb: apple_jam
    0xcc: apple_pie
    0xcd: bamboo_rice
    0xce: mushroom_rice
    0xcf: truffle_rice
    0xd0: grape_jam
    0xd1: sushi
    0xd2: chirashi_sushi
    0xd3: jam_bun
    0xd4: raisin_bread
    0xd5: dinner_roll
    0xd6: sashimi
    0xd7: grilled_fish
    0xd8: pizza
    0xd9: pasta
    0xda: noodles
    0xdb: curry_noodles
    0xdc: tempura_noodles
    0xdd: fried_noodles
    0xde: tempura
    0xdf: cookie
    0xe0: ice_cream
    0xe1:
      id: cake
      doc: Verified (E026).
    0xe2: food_fiasco
    0xe3: milk_g
    0xe4: cheese_g
    0xe5: mayonnaise_g
    0xe6: yarn_g
    0xe7: wool_g
    0xe8: golden_egg
    0xe9: can
    0xea: fries_recipe
    0xeb: boot
    0xec: dead_fish
    0xed: carp
    0xee: char
    0xef: catfish
    0xf0: squid
    0xf1: angler
    0xf2: sea_bream
    0xf3: chocolate
    0xf4: chocolate_cookies
    0xf5: chocolate_cake
    0xf6: moonview_dumplings
    0xf7: bracelet
    0xf8: necklace
    0xf9: earrings
    0xfa: bandage
    0xfb: relaxation_tea_leaves
    0xfc: relaxation_tea
    0xfd: fruit_latte
    0xfe: veggie_latte
    0xff: mixed_latte
    0x100: perfume
    0x101: cliffs_photo
    0x102: letter
    0x103: invitation
    0x104: woodcutter_book
    0x105: picturebook_of_people
    0x106: adult_dog
    0x107: young_dog
    0x108: cat
    0x109: chicken
    0x10a: chick
    0x10b: white_rabbit
    0x10c: brown_rabbit
    0x10d: squirrel
    0x10e: fox
    0x10f: monkey
    0x110: snake
    0x111: crab
    0x112: butterfly
    0x113: butterfly_2
    0x114: beetle
    0x115: stag_beetle
    0x116: cicada
    0x117: dragonfly
    0x118: cricket
    0x119: lady_bug
    0x11a: grasshopper
    0x11b: triangle_sandwich
    0x11c: deluxe_sandwich
    0x11d: riceball
    0x11e: red_bean_bun
    0x11f: pizza_11f
    0x120: meat
    0x121: toast
    0x122: normal_egg
    0x123: good_egg
    0x124: excellent_egg
    0x125: popuris_egg
    0x126: mystic_berry
    0x127: empty_bottle
    0x128: spring_seeds
    0x129: summer_seeds
    0x12a: spring_seeds_12a
    0x12b: toy_chick
    0x12c: cow_reins
    0x12d: god_map
    0x12e: ketchup
    0x12f: rice_omelet
    0x130: salad_130
    0x131: apple_pie_131
    0x132: cheese_cake
    0x133: cookie_133
    0x134: water_134
    0x135: roasted_corn
    0x136: pasta_136
    0x137: pizza_137
    0x138: junk_ore
    0x139: aja_grapes
    0x13a: dead_weed
    0x13b: winter_stone
    0x13c: winter_branch
    0x13d: winter_lumber
    0x13e: water_13e
    0x13f: mayonnaise_maker
    0x140: cheese_maker
    0x141: yarn_maker
    0x153: item_153
    0x154:
      id: sparrow
      doc: Verified (E085).
    0x155: item_155
    0x156:
      id: frog
      doc: Verified (E085).
    0x157:
      id: mole
      doc: Verified (E085).
    0x159: item_159
    0x15b: stray_dog
    0x15e: pony
    0x15f: horse
    0x160: calf
    0x161: young_cow
    0x162: cow
    0x163: visiting_cow
    0x164: lamb
    0x165: sheep
    0x166: visiting_sheep
    0x167: soil
    0x168: tilled_soil
    0x169: watered_soil
    0x16a: sown_soil
    0x16b: watered_sown_soil
    0x16c:
      id: big_stone_right
      doc: |
        A field tile value, not an item: the top-right tile of a big stone.
        0x16D is its bottom-right tile and 0x16E its bottom-left.
        Verified (E080).
    0x16d: big_stone_bottom_right
    0x16e: big_stone_bottom_left
    0x16f:
      id: rock_right
      doc: A field tile value, placed as the big stone's. Verified (E080).
    0x170: rock_bottom_right
    0x171: rock_bottom_left
    0x172:
      id: stump_right
      doc: A field tile value, placed as the big stone's. Verified (E080).
    0x173: stump_bottom_right
    0x174: stump_bottom_left
    0x175:
      id: field_lumber
      doc: |
        A field tile value: lumber splintered by a night into rain, snow,
        a storm, or a blizzard. Verified (E080).
    0x176: harvest_sprite
    0x177:
      id: gift_wrapping
      doc: |
        The paper on the supermarket's counter, which turns the carried item
        into a gift, 0xA4. Verified (E085).
    0x178: blue_magic_red_plant
    0x179: red_magic_red_plant
    0x17a:
      id: puppy_of_barleys_dog
      doc: Verified (E085).
    0x17b:
      id: barleys_dog
      doc: Verified (E085).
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
