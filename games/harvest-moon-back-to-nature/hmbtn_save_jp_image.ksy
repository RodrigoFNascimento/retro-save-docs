# Written by japanese-spec from hmbtn_save_image.ksy. Don't edit it.
meta:
  id: hmbtn_save_jp_image
  title: Harvest Moon - Back to Nature save image (SLPS-02489), version 8
  license: CC0-1.0
  ks-version: '0.11'
  endian: le
doc: |
  The save image of the Japanese release, SLPS-02489, both revisions: the 127
  data bytes of each chunk from 5 to 255 of the save, joined in order. Parse
  the save with hmbtn_save_jp first.

  The fields are the North American release's, in the same order, with names
  of 7 values instead of 9. The regions, the names, money, and the fields that
  a converted save showed are verified (E075). That every other field keeps
  its meaning is hypothesized, so this spec gives no status of its own. Read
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
  - id: last_byte
    type: u1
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
      - id: dog
        type: pet
      - id: horse
        type: pet
      - id: field_actions
        type: field_action
        repeat: expr
        repeat-expr: 6
      - id: extra_chickens
        size: 176
        repeat: expr
        repeat-expr: 3
      - id: mode_slots
        type: mode_slot
        repeat: expr
        repeat-expr: 4
      - id: spawn_gate
        type: u2
      - id: move_speeds
        type: s2
        repeat: expr
        repeat-expr: 5
      - id: fish_count
        type: s2
      - id: pending_track
        type: s2
  actor:
    seq:
      - id: kind
        type: u2
        enum: animal_kind
      - id: target_index
        type: u2
      - id: name
        type: u2
        repeat: expr
        repeat-expr: 7
      - id: hearts
        type: u2
      - id: wait_timer
        type: s2
      - id: birthday
        type: birthday
      - id: facing
        type: u2
      - id: action
        type: u2
      - id: task_no
        type: s2
      - id: task_id
        type: s2
      - id: task_time
        type: s2
      - id: interrupt_time
        type: s2
      - id: place
        type: place
      - id: unused_32
        type: u2
      - id: flags
        type: u4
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
      - id: cue
        type: cue
  chicken:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: grazing_time
        type: u2
      - id: days_sick
        type: u2
      - id: age_days
        type: u2
      - id: unused_b2
        type: s2
  livestock:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: graze_count
        type: u2
      - id: days_sick
        type: u2
      - id: growth_days
        type: u2
      - id: pregnancy
        type: u2
      - id: days_since_shearing
        type: u2
      - id: helper_number
        type: s2
  pet:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: training
        type: s2
      - id: pad_ae
        size: 50
      - id: sprite_places
        size: 16
  field_action:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: countdown
        type: s2
      - id: pad_ae
        size: 2
  helper:
    seq:
      - id: actor
        type: actor
        size: 168
      - id: number
        type: u2
      - id: harvest_skill
        type: u2
      - id: water_skill
        type: u2
      - id: animal_skill
        type: u2
      - id: job_days
        type: u2
      - id: item
        type: u2
        enum: item
      - id: flags
        type: u2
      - id: target_animal
        type: s2
      - id: idle_count
        type: s2
      - id: saved_task
        type: u2
        repeat: expr
        repeat-expr: 3
      - id: pair_c4
        size: 4
      - id: item_sprite
        size: 48
  pond:
    seq:
      - id: fish
        type: fish
        repeat: expr
        repeat-expr: 99
      - id: fed
        type: u2
  fish:
    seq:
      - id: item
        type: u2
      - id: days
        type: u2
  mode_slot:
    seq:
      - id: value
        type: s2
      - id: animal
        type: s2
  villager:
    seq:
      - id: birthday
        type: s2
        repeat: expr
        repeat-expr: 2
      - id: friendship
        type: u2
      - id: affection
        type: u2
      - id: flags
        type: u2
      - id: place_flags
        type: u2
      - id: step
        type: u2
  estate_record:
    seq:
      - id: location
        type: s2
      - id: item_id
        type: u2
      - id: record_flags
        type: u2
      - id: unused_6
        type: u2
      - id: position
        type: vector
  state_head:
    seq:
      - id: save_id
        size: 8
      - id: frame_count
        type: u4
      - id: global_flags
        type: u4
      - id: debug_flags
        type: u4
      - id: last_caller
        type: u4
  table_pointers:
    seq:
      - id: item_info
        type: u4
      - id: picture_grids
        type: u4
      - id: tile_rules
        type: u4
      - id: crop_table
        type: u4
      - id: request
        type: u4
      - id: picture_codes
        type: u4
  event_flags:
    seq:
      - id: words
        type: u4
        repeat: expr
        repeat-expr: 37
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
      - id: entry_sub_step
        type: u4
      - id: entry_args
        type: s4
        repeat: expr
        repeat-expr: 5
      - id: entry_args_2
        type: s4
        repeat: expr
        repeat-expr: 5
      - id: clock
        type: clock
      - id: estate
        type: estate
  clock:
    seq:
      - id: year
        type: u2
      - id: season
        type: u2
        enum: season
      - id: day
        type: u2
      - id: weekday
        type: u2
        enum: weekday
      - id: hour
        type: s2
      - id: minute
        type: s2
      - id: elapsed_hours
        type: s2
      - id: elapsed_minutes
        type: u2
      - id: unused_10
        type: s2
      - id: minute_of_day
        type: s2
  birthday:
    seq:
      - id: year
        type: s2
      - id: season
        type: s2
      - id: day
        type: s2
      - id: weekday
        type: s2
  date:
    seq:
      - id: year
        type: s2
      - id: season
        type: s2
      - id: day
        type: s2
      - id: weekday
        type: s2
        enum: weekday
  selection_date:
    seq:
      - id: year
        type: s2
      - id: season
        type: s2
      - id: day
        type: s2
      - id: weekday
        type: s2
        enum: weekday
  estate:
    seq:
      - id: utensils
        type: u1
      - id: discard_count
        type: u1
      - id: house_level
        type: u2
      - id: barn_level
        type: u2
      - id: coop_level
        type: u2
      - id: greenhouse_level
        type: u2
      - id: pending_request
        type: u2
        enum: item
      - id: stamp_timer
        type: s2
      - id: order_timer
        type: s2
      - id: shipment_total
        type: s2
      - id: lumber_deliveries
        type: s2
      - id: farm_name
        type: u2
        repeat: expr
        repeat-expr: 7
      - id: pad_26
        size: 6
      - id: estate_flags
        type: u4
      - id: notices_seen
        type: s4
      - id: lumber
        type: u2
      - id: fodder
        type: u2
      - id: pond_fish
        type: s2
      - id: fish_food
        type: u2
      - id: chicken_feed
        type: u2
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
      - id: shipped
        type: u2
        repeat: expr
        repeat-expr: 21
      - id: shipped_fish
        type: u2
      - id: shipped_blue_grass
        type: u2
      - id: shipped_red_grass
        type: u2
      - id: shipped_green_grass
        type: u2
      - id: pad_4f2
        size: 2
      - id: shipped_value
        type: s4
      - id: earnings
        type: u4
      - id: expenses
        type: u4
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
      - id: event_bits
        type: u2
      - id: basket
        type: basket
      - id: barn_feed_bins
        type: u1
        repeat: expr
        repeat-expr: 22
      - id: coop_feed_bins
        type: u1
        repeat: expr
        repeat-expr: 10
      - id: recipes
        type: recipe
        repeat: expr
        repeat-expr: 80
      - id: status_flags
        type: u4
      - id: rucksack_timer
        type: s2
      - id: carpenter_order
        type: s2
  stored_item:
    seq:
      - id: item_id
        type: u2
      - id: modifier
        type: s2
      - id: count
        type: s2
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
      - id: expenses
        type: s4
  message:
    seq:
      - id: message
        type: s2
      - id: kind
        type: s1
      - id: timer
        type: s1
  basket:
    seq:
      - id: count
        type: u2
      - id: items
        type: u2
        repeat: expr
        repeat-expr: 25
      - id: contents_value
        type: s4
  recipe:
    seq:
      - id: id
        type: u2
        enum: item
      - id: value
        type: s2
      - id: options
        type: u2
      - id: values
        type: u2
        repeat: expr
        repeat-expr: 8
  player:
    seq:
      - id: name
        type: u2
        repeat: expr
        repeat-expr: 7
      - id: stamina
        type: s2
      - id: max_stamina
        type: s2
      - id: fatigue
        type: s2
      - id: tool_charge
        type: s2
      - id: idle_frames
        type: s2
      - id: mode_state
        type: s2
      - id: rucksack_level
        type: s2
      - id: item_slots
        type: s2
      - id: talk_villager
        type: s2
      - id: talk_animal
        type: s2
      - id: script_running
        type: s2
      - id: current_action
        type: s2
      - id: woke_at
        type: u2
      - id: slept_at
        type: u2
      - id: countdown
        type: s2
      - id: facing_index
        type: s2
      - id: chick_toy
        type: s2
      - id: cow_reins
        type: s2
      - id: latches
        type: u2
      - id: facing
        type: u2
      - id: previous_facing
        type: u2
      - id: mode
        type: u2
      - id: previous_mode
        type: s2
      - id: tool_skill
        type: u2
        repeat: expr
        repeat-expr: 5
      - id: pad_4a
        size: 2
      - id: script_steps
        type: u4
      - id: target
        type: u4
      - id: target_flags
        type: s4
      - id: happiness
        type: s4
      - id: money
        type: u4
      - id: medals
        type: u4
      - id: script_held
        type: s4
      - id: script_pressed
        type: s4
      - id: state_flags
        type: u4
      - id: confession_counts
        type: s2
        repeat: expr
        repeat-expr: 6
      - id: sound_sequence
        size: 2
      - id: birthday
        type: s2
        repeat: expr
        repeat-expr: 2
      - id: pad_82
        size: 2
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
      - id: pad_f6
        size: 6
      - id: place
        type: place
      - id: position
        type: saved_position
      - id: velocity
        type: s4
        repeat: expr
        repeat-expr: 3
      - id: pad_11c
        size: 4
      - id: trail
        type: vector
        repeat: expr
        repeat-expr: 10
      - id: slow_trail
        type: vector
        repeat: expr
        repeat-expr: 10
      - id: second_sprite
        size: 48
      - id: sprite
        size: 48
      - id: wedding
        type: wedding
      - id: cue
        type: cue
      - id: toys
        size: 52
        repeat: expr
        repeat-expr: 5
      - id: trail_poses
        type: u2
        repeat: expr
        repeat-expr: 20
  field_tile:
    seq:
      - id: value
        type: u2
        enum: item
      - id: ground
        type: u2
        enum: item
      - id: stage
        type: u1
      - id: days_watered
        type: u1
      - id: growth_flags
        type: u2
  requests:
    seq:
      - id: state
        type: u4
        enum: request_state
      - id: items
        type: request
        repeat: expr
        repeat-expr: 5
  request:
    seq:
      - id: value
        type: s2
      - id: args
        type: s2
        repeat: expr
        repeat-expr: 5
  runs:
    seq:
      - id: records
        type: u4
        repeat: expr
        repeat-expr: 19
      - id: counts
        type: s2
        repeat: expr
        repeat-expr: 19
      - id: pad_72
        size: 2
  world:
    seq:
      - id: weather
        type: s2
      - id: weather_tomorrow
        type: s2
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
      - id: vibration
        type: s2
      - id: stereo
        type: s2
      - id: status_latch
        type: s2
      - id: unused
        type: s2
        repeat: expr
        repeat-expr: 2
  wedding:
    seq:
      - id: date
        type: date
      - id: groom
        type: s2
      - id: bride
        type: s2
  day_counts:
    seq:
      - id: counters
        type: u1
        repeat: expr
        repeat-expr: 128
      - id: counters_2
        type: u1
        repeat: expr
        repeat-expr: 8
      - id: values
        type: u1
        repeat: expr
        repeat-expr: 128
  sky_tint:
    seq:
      - id: color
        type: s4
        repeat: expr
        repeat-expr: 3
      - id: step
        type: s4
        repeat: expr
        repeat-expr: 3
      - id: steps_taken
        type: s4
      - id: steps_to_take
        type: s4
      - id: index
        type: s4
  family:
    seq:
      - id: address_mode
        type: u2
      - id: child_growth_days
        type: u2
      - id: pregnancy_days
        type: u2
      - id: wife_requests
        type: u2
      - id: pregnancy_ticks
        type: s2
      - id: wife_index
        type: s2
      - id: wife_villager
        type: s2
      - id: wife_ignored_days
        type: s2
      - id: child_level
        type: s2
      - id: pad_12
        size: 2
      - id: child_named
        type: s4
      - id: child_name
        type: u2
        repeat: expr
        repeat-expr: 7
      - id: selection
        type: selection_date
      - id: pad_32
        size: 2
  ending:
    seq:
      - id: route
        type: u2
      - id: offers
        type: u1
        repeat: expr
        repeat-expr: 9
      - id: pad_b
        size: 1
      - id: book_stages
        type: u1
        repeat: expr
        repeat-expr: 10
      - id: book_9_visits
        type: u1
        repeat: expr
        repeat-expr: 2
  saved_position:
    seq:
      - id: x
        type: s4
      - id: y
        type: s4
      - id: z
        type: s4
      - id: pad
        type: s4
  vector:
    seq:
      - id: x
        type: s4
      - id: y
        type: s4
      - id: z
        type: s4
      - id: pad
        type: s4
  place:
    seq:
      - id: map
        type: s2
      - id: area
        type: s2
  cue:
    seq:
      - id: id
        type: s2
      - id: phase
        type: s2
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
    339: item_153
    340: visitor
    341: item_155
    342: item_156
    343: item_157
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
    376: blue_magic_red_plant
    377: red_magic_red_plant
    378: item_17a
    379: item_17b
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
