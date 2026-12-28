# Written by japanese-spec from hmbtn_save_image.ksy. Don't edit it.
meta:
  id: hmbtn_save_jp_image
  title: Harvest Moon - Back to Nature save image (SLPS-02489), version 9
  license: CC0-1.0
  ks-version: '0.11'
  endian: le
doc: |
  The save image of the Japanese release, SLPS-02489, both revisions: the 127
  data bytes of each chunk from 5 to 255 of the save, joined in order. Parse
  the save with hmbtn_save_jp first.

  The fields are the North American release's, in the same order, with names
  of 7 values instead of 9 (E075). Each -status is the Japanese release's: the
  same edited saves, loaded and slept with on both releases, left every field
  in the same state, but for random values and RAM addresses (E077). Read
  what each field does in hmbtn_save_image, whose offsets don't apply here.
seq:
  - id: animals
    type: animals
    size: 7824
  - id: villagers
    type: villager
    size: 14
    repeat: expr
    repeat-expr: 37
  - id: pad_213a
    size: 2
    -status: verified
  - id: estate_run_16
    type: estate_record
    repeat: expr
    repeat-expr: 10
  - id: stamps
    type: estate_record
    repeat: expr
    repeat-expr: 2
  - id: state_head
    type: state_head
  - id: table_pointers
    type: table_pointers
  - id: event_flags
    type: event_flags
    size: 148
  - id: clock_and_farm
    type: clock_and_farm
    size: 3388
  - id: player
    type: player
    size: 1016
  - id: field_tiles
    type: field_tile
    repeat: expr
    repeat-expr: 1125
  - id: greenhouse_tiles
    type: field_tile
    repeat: expr
    repeat-expr: 49
  - id: requests
    type: requests
  - id: runs
    type: runs
  - id: harvest_sprites
    type: helper
    size: 244
    repeat: expr
    repeat-expr: 7
  - id: world
    type: world
  - id: pad_60d4
    size: 300
    -status: verified
  - id: days
    type: day_counts
  - id: sky_tint
    type: sky_tint
  - id: family
    type: family
  - id: ending
    type: ending
  - id: padding
    size: 6616
    -status: verified
  - id: last_byte
    type: u1
    -status: verified
types:
  animals:
    seq:
      - id: chickens
        type: chicken
        repeat: expr
        repeat-expr: 10
      - id: livestock
        type: livestock
        repeat: expr
        repeat-expr: 20
      - id: pond
        type: pond
      - id: pad_16f6
        size: 2
        -status: verified
      - id: dog
        type: pet
      - id: horse
        type: pet
      - id: field_actions
        type: field_action
        repeat: expr
        repeat-expr: 6
        -status: verified
      - id: extra_chickens
        size: 176
        repeat: expr
        repeat-expr: 3
        -status: verified
      - id: mode_slots
        type: mode_slot
        repeat: expr
        repeat-expr: 4
      - id: spawn_gate
        type: u2
        -status: verified
      - id: move_speeds
        type: s2
        repeat: expr
        repeat-expr: 5
        -status: verified
      - id: fish_count
        type: s2
        -status: verified
      - id: pending_track
        type: s2
        -status: verified
  actor:
    seq:
      - id: kind
        type: u2
        enum: animal_kind
        -status: verified
      - id: target_index
        type: u2
        -status: verified
      - id: name
        type: u2
        repeat: expr
        repeat-expr: 7
        -status: verified
      - id: hearts
        type: u2
        -status: verified
      - id: wait_timer
        type: s2
        -status: verified
      - id: birthday
        type: birthday
      - id: facing
        type: u2
        -status: verified
      - id: action
        type: u2
        -status: verified
      - id: task_no
        type: s2
        -status: verified
      - id: task_id
        type: s2
        -status: verified
      - id: task_time
        type: s2
        -status: verified
      - id: interrupt_time
        type: s2
        -status: verified
      - id: place
        type: place
      - id: unused_32
        type: u2
        -status: verified
      - id: flags
        type: u4
        -status: hypothesized
        -why: The untested bits serve moments that a save made at the diary doesn't hold (E071).
      - id: position
        type: vector
      - id: speed
        type: vector
      - id: destination
        type: vector
      - id: target
        type: vector
      - id: sprite
        size: 48
        -status: verified
      - id: cue
        type: cue
  chicken:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: grazing_time
        type: u2
        -status: verified
      - id: days_sick
        type: u2
        -status: verified
      - id: age_days
        type: u2
        -status: verified
      - id: unused_b2
        type: s2
        -status: verified
  livestock:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: graze_count
        type: u2
        -status: verified
      - id: days_sick
        type: u2
        -status: verified
      - id: growth_days
        type: u2
        -status: verified
      - id: pregnancy
        type: u2
        -status: verified
      - id: days_since_shearing
        type: u2
        -status: verified
      - id: helper_number
        type: s2
        -status: verified
  pet:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: training
        type: s2
        -status: verified
      - id: pad_ae
        size: 50
        -status: verified
      - id: sprite_places
        size: 16
        -status: verified
  field_action:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: countdown
        type: s2
        -status: verified
      - id: pad_ae
        size: 2
        -status: verified
  helper:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: number
        type: u2
        -status: verified
      - id: harvest_skill
        type: u2
        -status: verified
      - id: water_skill
        type: u2
        -status: verified
      - id: animal_skill
        type: u2
        -status: verified
      - id: job_days
        type: u2
        -status: verified
      - id: item
        type: u2
        enum: item
        -status: verified
      - id: flags
        type: u2
        -status: verified
      - id: target_animal
        type: s2
        -status: verified
      - id: idle_count
        type: s2
        -status: verified
      - id: saved_task
        type: u2
        repeat: expr
        repeat-expr: 3
        -status: verified
      - id: pair_c4
        size: 4
        -status: verified
      - id: item_sprite
        size: 48
        -status: verified
  pond:
    seq:
      - id: fish
        type: fish
        repeat: expr
        repeat-expr: 99
      - id: fed
        type: u2
        -status: verified
  fish:
    seq:
      - id: item
        type: u2
        -status: verified
      - id: days
        type: u2
        -status: verified
  mode_slot:
    seq:
      - id: value
        type: s2
        -status: verified
      - id: animal
        type: s2
        -status: verified
  villager:
    seq:
      - id: birthday
        type: s2
        repeat: expr
        repeat-expr: 2
        -status: verified
      - id: friendship
        type: u2
        -status: verified
      - id: affection
        type: u2
        -status: verified
      - id: flags
        type: u2
        -status: verified
      - id: place_flags
        type: u2
        -status: verified
      - id: step
        type: u2
        -status: verified
  estate_record:
    seq:
      - id: location
        type: s2
        -status: verified
      - id: item_id
        type: u2
        -status: verified
      - id: record_flags
        type: u2
        -status: verified
      - id: unused_6
        type: u2
        -status: verified
      - id: position
        type: vector
        -status: verified
  state_head:
    seq:
      - id: save_id
        size: 8
        -status: verified
      - id: frame_count
        type: u4
        -status: verified
      - id: global_flags
        type: u4
        -status: verified
      - id: debug_flags
        type: u4
        -status: verified
      - id: last_caller
        type: u4
        -status: verified
  table_pointers:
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
      - id: picture_codes
        type: u4
        -status: verified
  event_flags:
    seq:
      - id: words
        type: u4
        repeat: expr
        repeat-expr: 37
        -status: verified
    instances:
      weekday_mask:
        value: (words[0] >> 11) & 0x7f
      weather_mask:
        value: (words[0] >> 18) & 0x1f
      season_mask:
        value: (words[0] >> 23) & 0xf
      single:
        value: ((words[0] >> 27) & 1) == 1
      dated_event_today:
        value: ((words[1] >> 11) & 1) == 1
      day_mask:
        value: ((words[3] >> 24) & 0xff) | ((words[4] & 0x3fffff) << 8)
      first_year:
        value: ((words[4] >> 22) & 1) == 1
      girls_affection_mask:
        value: words[7] & 0x1f
  clock_and_farm:
    seq:
      - id: entry_step
        type: u4
        -status: verified
      - id: entry_sub_step
        type: u4
        -status: verified
      - id: entry_args
        type: s4
        repeat: expr
        repeat-expr: 5
        -status: verified
      - id: entry_args_2
        type: s4
        repeat: expr
        repeat-expr: 5
        -status: verified
      - id: clock
        type: clock
      - id: estate
        type: estate
  clock:
    seq:
      - id: year
        type: u2
        -status: verified
      - id: season
        type: u2
        enum: season
        -status: verified
      - id: day
        type: u2
        -status: verified
      - id: weekday
        type: u2
        enum: weekday
        -status: verified
      - id: hour
        type: s2
        -status: verified
      - id: minute
        type: s2
        -status: verified
      - id: elapsed_hours
        type: s2
        -status: verified
      - id: elapsed_minutes
        type: u2
        -status: verified
      - id: unused_10
        type: s2
        -status: verified
      - id: minute_of_day
        type: s2
        -status: verified
  birthday:
    seq:
      - id: year
        type: s2
        -status: verified
      - id: season
        type: s2
        -status: verified
      - id: day
        type: s2
        -status: verified
      - id: weekday
        type: s2
        -status: verified
  date:
    seq:
      - id: year
        type: s2
        -status: verified
      - id: season
        type: s2
        -status: verified
      - id: day
        type: s2
        -status: verified
      - id: weekday
        type: s2
        enum: weekday
        -status: verified
  selection_date:
    seq:
      - id: year
        type: s2
        -status: verified
      - id: season
        type: s2
        -status: verified
      - id: day
        type: s2
        -status: verified
      - id: weekday
        type: s2
        enum: weekday
        -status: verified
  estate:
    seq:
      - id: utensils
        type: u1
        -status: verified
      - id: animals_died
        type: u1
        -status: verified
      - id: house_level
        type: u2
        -status: verified
      - id: barn_level
        type: u2
        -status: verified
      - id: coop_level
        type: u2
        -status: verified
      - id: greenhouse_level
        type: u2
        -status: verified
      - id: pending_request
        type: u2
        enum: item
        -status: verified
      - id: stamp_timer
        type: s2
        -status: verified
      - id: order_timer
        type: s2
        -status: verified
      - id: shipment_total
        type: s2
        -status: verified
      - id: lumber_deliveries
        type: s2
        -status: verified
      - id: farm_name
        type: u2
        repeat: expr
        repeat-expr: 7
        -status: verified
      - id: pad_26
        size: 6
        -status: verified
      - id: estate_flags
        type: u4
        -status: verified
      - id: notices_seen
        type: s4
        -status: verified
      - id: lumber
        type: u2
        -status: verified
      - id: fodder
        type: u2
        -status: verified
      - id: pond_fish
        type: s2
        -status: verified
      - id: fish_food
        type: u2
        -status: verified
      - id: chicken_feed
        type: u2
        -status: verified
      - id: icebox
        type: stored_item
        repeat: expr
        repeat-expr: 64
      - id: toolbox
        type: stored_item
        repeat: expr
        repeat-expr: 64
      - id: cabinet
        type: stored_item
        repeat: expr
        repeat-expr: 64
      - id: pad_4be
        size: 2
        -status: verified
      - id: shipped
        type: u2
        repeat: expr
        repeat-expr: 21
        -status: verified
      - id: shipped_fish
        type: u2
        -status: verified
      - id: shipped_blue_grass
        type: u2
        -status: verified
      - id: shipped_red_grass
        type: u2
        -status: verified
      - id: shipped_green_grass
        type: u2
        -status: verified
      - id: pad_4f2
        size: 2
        -status: verified
      - id: shipped_value
        type: s4
        -status: verified
      - id: earnings
        type: u4
        -status: verified
      - id: expenses
        type: u4
        -status: verified
      - id: past_ledgers
        type: ledger
        repeat: expr
        repeat-expr: 3
      - id: message_queues
        type: message
        repeat: expr
        repeat-expr: 40
      - id: power_berries
        type: s2
        -status: verified
      - id: event_bits
        type: u2
        -status: verified
      - id: basket
        type: basket
      - id: barn_feed_bins
        type: u1
        repeat: expr
        repeat-expr: 22
        -status: verified
      - id: coop_feed_bins
        type: u1
        repeat: expr
        repeat-expr: 10
        -status: verified
      - id: recipes
        type: recipe
        repeat: expr
        repeat-expr: 80
      - id: status_flags
        type: u4
        -status: verified
      - id: rucksack_timer
        type: s2
        -status: verified
      - id: blacksmith_order
        type: s2
        -status: verified
  stored_item:
    seq:
      - id: item_id
        type: u2
        -status: verified
      - id: modifier
        type: s2
        -status: verified
      - id: count
        type: s2
        -status: verified
    instances:
      item:
        enum: item
        value: item_id
      is_farm_tool:
        value: item_id >= 1 and item_id <= 25
      tool_kind:
        enum: tool_kind
        value: (item_id - 1) / 5
      tool_tier:
        enum: tool_tier
        value: (item_id - 1) % 5
  ledger:
    seq:
      - id: earnings
        type: s4
        -status: verified
      - id: expenses
        type: s4
        -status: verified
  message:
    seq:
      - id: message
        type: s2
        -status: verified
      - id: kind
        type: s1
        -status: verified
      - id: timer
        type: s1
        -status: verified
  basket:
    seq:
      - id: count
        type: u2
        -status: verified
      - id: items
        type: u2
        repeat: expr
        repeat-expr: 25
        -status: verified
      - id: contents_value
        type: s4
        -status: verified
  recipe:
    seq:
      - id: id
        type: u2
        enum: item
        -status: verified
      - id: value
        type: s2
        -status: verified
      - id: options
        type: u2
        -status: verified
      - id: values
        type: u2
        repeat: expr
        repeat-expr: 8
        -status: verified
  player:
    seq:
      - id: name
        type: u2
        repeat: expr
        repeat-expr: 7
        -status: verified
      - id: stamina
        type: s2
        -status: verified
      - id: max_stamina
        type: s2
        -status: verified
      - id: fatigue
        type: s2
        -status: verified
      - id: tool_charge
        type: s2
        -status: verified
      - id: idle_frames
        type: s2
        -status: verified
      - id: mode_state
        type: s2
        -status: verified
      - id: rucksack_level
        type: s2
        -status: verified
      - id: item_slots
        type: s2
        -status: verified
      - id: talk_villager
        type: s2
        -status: verified
      - id: talk_animal
        type: s2
        -status: verified
      - id: script_running
        type: s2
        -status: verified
      - id: current_action
        type: s2
        -status: verified
      - id: woke_at
        type: u2
        -status: verified
      - id: slept_at
        type: u2
        -status: verified
      - id: countdown
        type: s2
        -status: verified
      - id: facing_index
        type: s2
        -status: verified
      - id: chick_toy
        type: s2
        -status: verified
      - id: cow_reins
        type: s2
        -status: verified
      - id: latches
        type: u2
        -status: verified
      - id: facing
        type: u2
        -status: verified
      - id: previous_facing
        type: u2
        -status: verified
      - id: mode
        type: u2
        -status: verified
      - id: previous_mode
        type: s2
        -status: verified
      - id: tool_skill
        type: u2
        repeat: expr
        repeat-expr: 5
        -status: verified
      - id: pad_4a
        size: 2
        -status: verified
      - id: script_steps
        type: u4
        -status: verified
      - id: target
        type: u4
        -status: verified
      - id: target_flags
        type: s4
        -status: verified
      - id: happiness
        type: s4
        -status: hypothesized
        -why: Nothing in the game changes it (E067).
      - id: money
        type: u4
        -status: verified
      - id: medals
        type: u4
        -status: verified
      - id: script_held
        type: s4
        -status: verified
      - id: script_pressed
        type: s4
        -status: verified
      - id: state_flags
        type: u4
        -status: verified
      - id: confession_counts
        type: s2
        repeat: expr
        repeat-expr: 6
        -status: verified
      - id: sound_sequence
        size: 2
        -status: hypothesized
        -why: Only a new game reads it, so a loaded save never uses it (E045).
      - id: birthday
        type: s2
        repeat: expr
        repeat-expr: 2
        -status: verified
      - id: pad_82
        size: 2
        -status: verified
      - id: held
        type: stored_item
        repeat: expr
        repeat-expr: 2
      - id: tools
        type: stored_item
        repeat: expr
        repeat-expr: 8
      - id: items
        type: stored_item
        repeat: expr
        repeat-expr: 8
      - id: shown
        type: stored_item
        -status: verified
      - id: pad_f6
        size: 6
        -status: verified
      - id: place
        type: place
        -status: verified
      - id: position
        type: saved_position
      - id: velocity
        type: s4
        repeat: expr
        repeat-expr: 3
        -status: verified
      - id: pad_11c
        size: 4
        -status: verified
      - id: trail
        type: vector
        repeat: expr
        repeat-expr: 10
        -status: verified
      - id: slow_trail
        type: vector
        repeat: expr
        repeat-expr: 10
        -status: verified
      - id: second_sprite
        size: 48
        -status: verified
      - id: sprite
        size: 48
        -status: verified
      - id: wedding
        type: wedding
        -status: verified
      - id: cue
        type: cue
        -status: verified
      - id: toys
        size: 52
        repeat: expr
        repeat-expr: 5
        -status: verified
      - id: trail_poses
        type: u2
        repeat: expr
        repeat-expr: 20
        -status: verified
  field_tile:
    seq:
      - id: value
        type: u2
        enum: item
        -status: verified
      - id: ground
        type: u2
        enum: item
        -status: verified
      - id: stage
        type: u1
        -status: verified
      - id: days_watered
        type: u1
        -status: verified
      - id: growth_flags
        type: u2
        -status: verified
  requests:
    seq:
      - id: state
        type: u4
        enum: request_state
        -status: verified
      - id: items
        type: request
        repeat: expr
        repeat-expr: 5
  request:
    seq:
      - id: value
        type: s2
        -status: verified
      - id: args
        type: s2
        repeat: expr
        repeat-expr: 5
        -status: verified
  runs:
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
  world:
    seq:
      - id: weather
        type: s2
        -status: verified
      - id: weather_tomorrow
        type: s2
        -status: verified
      - id: options
        type: settings
      - id: rival_weddings
        type: wedding
        repeat: expr
        repeat-expr: 5
  settings:
    seq:
      - id: message_type
        type: s2
        -status: verified
      - id: vibration
        type: s2
        -status: verified
      - id: stereo
        type: s2
        -status: verified
      - id: status_latch
        type: s2
        -status: verified
      - id: unused
        type: s2
        repeat: expr
        repeat-expr: 2
        -status: verified
  wedding:
    seq:
      - id: date
        type: date
      - id: groom
        type: s2
        -status: verified
      - id: bride
        type: s2
        -status: verified
  day_counts:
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
      - id: values
        type: u1
        repeat: expr
        repeat-expr: 128
        -status: verified
  sky_tint:
    seq:
      - id: color
        type: s4
        repeat: expr
        repeat-expr: 3
        -status: verified
      - id: step
        type: s4
        repeat: expr
        repeat-expr: 3
        -status: verified
      - id: steps_taken
        type: s4
        -status: verified
      - id: steps_to_take
        type: s4
        -status: verified
      - id: index
        type: s4
        -status: verified
  family:
    seq:
      - id: address_mode
        type: u2
        -status: verified
      - id: child_growth_days
        type: u2
        -status: verified
      - id: pregnancy_days
        type: u2
        -status: verified
      - id: wife_requests
        type: u2
        -status: verified
      - id: pregnancy_ticks
        type: s2
        -status: verified
      - id: wife_index
        type: s2
        -status: verified
      - id: wife_villager
        type: s2
        -status: verified
      - id: wife_ignored_days
        type: s2
        -status: verified
      - id: child_level
        type: s2
        -status: verified
      - id: pad_12
        size: 2
        -status: verified
      - id: child_named
        type: s4
        -status: verified
      - id: child_name
        type: u2
        repeat: expr
        repeat-expr: 7
        -status: verified
      - id: selection
        type: selection_date
      - id: pad_32
        size: 2
        -status: verified
  ending:
    seq:
      - id: route
        type: u2
        -status: verified
      - id: offers
        type: u1
        repeat: expr
        repeat-expr: 9
        -status: verified
      - id: pad_b
        size: 1
        -status: verified
      - id: book_stages
        type: u1
        repeat: expr
        repeat-expr: 10
        -status: verified
      - id: book_9_visits
        type: u1
        repeat: expr
        repeat-expr: 2
        -status: verified
  saved_position:
    seq:
      - id: x
        type: s4
        -status: verified
      - id: y
        type: s4
        -status: verified
      - id: z
        type: s4
        -status: verified
      - id: pad
        type: s4
        -status: verified
  vector:
    seq:
      - id: x
        type: s4
        -status: verified
      - id: y
        type: s4
        -status: verified
      - id: z
        type: s4
        -status: verified
      - id: pad
        type: s4
        -status: verified
  place:
    seq:
      - id: map
        type: s2
        -status: verified
      - id: area
        type: s2
        -status: verified
  cue:
    seq:
      - id: id
        type: s2
        -status: verified
      - id: phase
        type: s2
        -status: verified
enums:
  animal_kind:
    0: none
    262: adult_dog
    263: dog
    265: chicken
    266: chick
    350: pony
    351: horse
    352: calf
    353: young_cow
    354: cow
    355: visiting_cow
    356: lamb
    357: sheep
    358: visiting_sheep
  villager_index:
    0: unnamed_0
    1: jeff
    2: sasha
    3: karen
    4: saibara
    5: gray
    6: doug
    7: ann
    8: doctor
    9: elli
    10: pastor_carter
    11: cliff
    12: basil
    13: anna
    14: mary
    15: barley
    16: may
    17: mayor_thomas
    18: lillia
    19: rick
    20: popuri
    21: duke
    22: manna
    23: ellen
    24: gotz
    25: kai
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
  request_state:
    0: start
    1: run
    2: finish
    3: load_wait
  item:
    0: nothing
    1: sickle
    2: copper_sickle
    3: silver_sickle
    4: gold_sickle
    5: mystrile_sickle
    6: hoe
    7: copper_hoe
    8: silver_hoe
    9: gold_hoe
    10: mystrile_hoe
    11: ax
    12: copper_ax
    13: silver_ax
    14: gold_ax
    15: mystrile_ax
    16: hammer
    17: copper_hammer
    18: silver_hammer
    19: gold_hammer
    20: mystrile_hammer
    21: watering_can
    22: copper_watering_can
    23: silver_watering_can
    24: gold_watering_can
    25: mystrile_watering_can
    26: milker
    27: clippers
    28: brush
    29: bell
    30: animal_medicine
    31: cow_miracle_potion
    32: sheep_miracle_potion
    33: blue_feather
    34: turnip_seeds
    35: potato_seeds
    36: cucumber_seeds
    37: strawberry_seeds
    38: cabbage_seeds
    39: tomato_seeds
    40: corn_seeds
    41: onion_seeds
    42: pumpkin_seeds
    43: pineapple_seeds
    44: eggplant_seeds
    45: carrot_seeds
    46: sweet_potato_seeds
    47: spinach_seeds
    48: green_pepper_seeds
    49: moondrop_seeds
    50: pink_cat_seeds
    51: magic_red_seeds
    52: toy_flower_seeds
    53: orange_cup_seeds
    54: grass_seeds
    55: ocarina
    56: fishing_rod
    57: fishing_pole
    58: stone
    59: big_stone
    60: rock
    61: stump
    62: branch
    63: lumber
    64: weeds
    65: turnip
    66: potato
    67: cucumber
    68: strawberry
    69: cabbage
    70: tomato
    71: corn
    72: onion
    73: pumpkin
    74: pineapple
    75: eggplant
    76: carrot
    77: sweet_potato
    78: spinach
    79: green_pepper
    80: grass
    81: moon_drop_flower
    82: pink_cat_flower
    83: blue_magic_red_flower
    84: red_magic_red_flower
    85: toy_flower
    86: orange_cup_fruit
    87: apple
    88: bamboo_shoot
    89: wild_grape
    90: mushroom
    91: poisonous_mushroom
    92: truffle
    93: blue_grass
    94: red_grass
    95: green_grass
    96: mystrile
    97: orichalcum
    98: adamantite
    99: ketchup_recipe
    100: basket
    101: dog_ball
    102: coin
    103: power_berry
    104: fodder
    105: chicken_feed
    106: fodder_06a
    107: chicken_feed_06b
    108: fish_food_06c
    109: rucksack_level_2
    110: rucksack_level_3
    111: pocketstation
    112: gift_wrap
    113: vase
    114: knife
    115: frying_pan
    116: pot
    117: mixer
    118: whisk
    119: rolling_pin
    120: oven
    121: seasoning_set
    122: gold_ore
    123: silver_ore
    124: copper_ore
    125: carp_print
    126: char_print
    127: catfish_print
    128: squid_print
    129: angler_print
    130: sea_bream_print
    131: beehive
    132: fish_food
    133: orange_cup_fruit_edible
    134: egg
    135: spa_boiled_egg
    136: mayonnaise_s
    137: mayonnaise_m
    138: mayonnaise_l
    139: milk_s
    140: milk_m
    141: milk_l
    142: cheese_s
    143: cheese_m
    144: cheese_l
    145: wool_s
    146: wool_m
    147: wool_l
    148: yarn_ball_s
    149: yarn_ball_m
    150: yarn_ball_l
    151: honey
    152: sugdw_apple
    153: rice_ball
    154: bread
    155: bodigizer
    156: bodigizer_xl
    157: turbojolt
    158: turbojolt_xl
    159: wine
    160: grape_juice
    161: large_fish
    162: medium_fish
    163: small_fish
    164: gift
    165: oil
    166: flour
    167: curry_powder
    168: set_meal
    169: wild_grape_wine
    170: milk
    171: water
    172: snowcone
    173: veggie_pancake
    174: fried_rice
    175: stir_fry
    176: miso_soup
    177: stew
    178: curry
    179: salad
    180: fruit_juice
    181: vegetable_juice
    182: mixed_juice
    183: sandwich
    184: pickled_turnips
    185: fries
    186: pickles
    187: strawberry_jam
    188: strawberry_milk
    189: tomato_juice
    190: popcorn
    191: pumpkin_pudding
    192: happy_eggplant
    193: sweet_potato_dish
    194: roasted_potatoes
    195: greens
    196: scrambled_eggs
    197: omelet
    198: boiled_egg
    199: hot_milk
    200: butter
    201: cheesecake
    202: cheese_fondue
    203: apple_jam
    204: apple_pie
    205: bamboo_rice
    206: mushroom_rice
    207: truffle_rice
    208: grape_jam
    209: sushi
    210: chirashi_sushi
    211: jam_bun
    212: raisin_bread
    213: dinner_roll
    214: sashimi
    215: grilled_fish
    216: pizza
    217: pasta
    218: noodles
    219: curry_noodles
    220: tempura_noodles
    221: fried_noodles
    222: tempura
    223: cookie
    224: ice_cream
    225: cake
    226: food_fiasco
    227: milk_g
    228: cheese_g
    229: mayonnaise_g
    230: yarn_g
    231: wool_g
    232: golden_egg
    233: can
    234: fries_recipe
    235: boot
    236: dead_fish
    237: carp
    238: char
    239: catfish
    240: squid
    241: angler
    242: sea_bream
    243: chocolate
    244: chocolate_cookies
    245: chocolate_cake
    246: moonview_dumplings
    247: bracelet
    248: necklace
    249: earrings
    250: bandage
    251: relaxation_tea_leaves
    252: relaxation_tea
    253: fruit_latte
    254: veggie_latte
    255: mixed_latte
    256: perfume
    257: cliffs_photo
    258: letter
    259: invitation
    260: woodcutter_book
    261: picturebook_of_people
    262: adult_dog
    263: young_dog
    264: cat
    265: chicken
    266: chick
    267: white_rabbit
    268: brown_rabbit
    269: squirrel
    270: fox
    271: monkey
    272: snake
    273: crab
    274: butterfly
    275: butterfly_2
    276: beetle
    277: stag_beetle
    278: cicada
    279: dragonfly
    280: cricket
    281: lady_bug
    282: grasshopper
    283: triangle_sandwich
    284: deluxe_sandwich
    285: riceball
    286: red_bean_bun
    287: pizza_11f
    288: meat
    289: toast
    290: normal_egg
    291: good_egg
    292: excellent_egg
    293: popuris_egg
    294: mystic_berry
    295: empty_bottle
    296: spring_seeds
    297: summer_seeds
    298: spring_seeds_12a
    299: toy_chick
    300: cow_reins
    301: god_map
    302: ketchup
    303: rice_omelet
    304: salad_130
    305: apple_pie_131
    306: cheese_cake
    307: cookie_133
    308: water_134
    309: roasted_corn
    310: pasta_136
    311: pizza_137
    312: junk_ore
    313: aja_grapes
    314: dead_weed
    315: winter_stone
    316: winter_branch
    317: winter_lumber
    318: water_13e
    319: mayonnaise_maker
    320: cheese_maker
    321: yarn_maker
    339: item_153
    340: sparrow
    341: item_155
    342: frog
    343: mole
    345: item_159
    347: stray_dog
    350: pony
    351: horse
    352: calf
    353: young_cow
    354: cow
    355: visiting_cow
    356: lamb
    357: sheep
    358: visiting_sheep
    359: soil
    360: tilled_soil
    361: watered_soil
    362: sown_soil
    363: watered_sown_soil
    364: big_stone_right
    365: big_stone_bottom_right
    366: big_stone_bottom_left
    367: rock_right
    368: rock_bottom_right
    369: rock_bottom_left
    370: stump_right
    371: stump_bottom_right
    372: stump_bottom_left
    373: field_lumber
    374: harvest_sprite
    375: gift_wrapping
    376: blue_magic_red_plant
    377: red_magic_red_plant
    378: puppy_of_barleys_dog
    379: barleys_dog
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
