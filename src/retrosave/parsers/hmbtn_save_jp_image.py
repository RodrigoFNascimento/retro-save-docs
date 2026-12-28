# This is a generated file! Please edit source .ksy file and use kaitai-struct-compiler to rebuild
# type: ignore

import kaitaistruct
from kaitaistruct import KaitaiStruct, KaitaiStream, BytesIO
from enum import IntEnum


if getattr(kaitaistruct, 'API_VERSION', (0, 9)) < (0, 11):
    raise Exception("Incompatible Kaitai Struct Python API: 0.11 or later is required, but you have %s" % (kaitaistruct.__version__))

class HmbtnSaveJpImage(KaitaiStruct):
    """The save image of the Japanese release, SLPS-02489, both revisions: the 127
    data bytes of each chunk from 5 to 255 of the save, joined in order. Parse
    the save with hmbtn_save_jp first.
    
    The fields are the North American release's, in the same order, with names
    of 7 values instead of 9 (E075). Each -status is the Japanese release's: the
    same edited saves, loaded and slept with on both releases, left every field
    in the same state, but for random values and RAM addresses (E077). Read
    what each field does in hmbtn_save_image, whose offsets don't apply here.
    """

    class AnimalKind(IntEnum):
        none = 0
        adult_dog = 262
        dog = 263
        chicken = 265
        chick = 266
        pony = 350
        horse = 351
        calf = 352
        young_cow = 353
        cow = 354
        visiting_cow = 355
        lamb = 356
        sheep = 357
        visiting_sheep = 358

    class Item(IntEnum):
        nothing = 0
        sickle = 1
        copper_sickle = 2
        silver_sickle = 3
        gold_sickle = 4
        mystrile_sickle = 5
        hoe = 6
        copper_hoe = 7
        silver_hoe = 8
        gold_hoe = 9
        mystrile_hoe = 10
        ax = 11
        copper_ax = 12
        silver_ax = 13
        gold_ax = 14
        mystrile_ax = 15
        hammer = 16
        copper_hammer = 17
        silver_hammer = 18
        gold_hammer = 19
        mystrile_hammer = 20
        watering_can = 21
        copper_watering_can = 22
        silver_watering_can = 23
        gold_watering_can = 24
        mystrile_watering_can = 25
        milker = 26
        clippers = 27
        brush = 28
        bell = 29
        animal_medicine = 30
        cow_miracle_potion = 31
        sheep_miracle_potion = 32
        blue_feather = 33
        turnip_seeds = 34
        potato_seeds = 35
        cucumber_seeds = 36
        strawberry_seeds = 37
        cabbage_seeds = 38
        tomato_seeds = 39
        corn_seeds = 40
        onion_seeds = 41
        pumpkin_seeds = 42
        pineapple_seeds = 43
        eggplant_seeds = 44
        carrot_seeds = 45
        sweet_potato_seeds = 46
        spinach_seeds = 47
        green_pepper_seeds = 48
        moondrop_seeds = 49
        pink_cat_seeds = 50
        magic_red_seeds = 51
        toy_flower_seeds = 52
        orange_cup_seeds = 53
        grass_seeds = 54
        ocarina = 55
        fishing_rod = 56
        fishing_pole = 57
        stone = 58
        big_stone = 59
        rock = 60
        stump = 61
        branch = 62
        lumber = 63
        weeds = 64
        turnip = 65
        potato = 66
        cucumber = 67
        strawberry = 68
        cabbage = 69
        tomato = 70
        corn = 71
        onion = 72
        pumpkin = 73
        pineapple = 74
        eggplant = 75
        carrot = 76
        sweet_potato = 77
        spinach = 78
        green_pepper = 79
        grass = 80
        moon_drop_flower = 81
        pink_cat_flower = 82
        blue_magic_red_flower = 83
        red_magic_red_flower = 84
        toy_flower = 85
        orange_cup_fruit = 86
        apple = 87
        bamboo_shoot = 88
        wild_grape = 89
        mushroom = 90
        poisonous_mushroom = 91
        truffle = 92
        blue_grass = 93
        red_grass = 94
        green_grass = 95
        mystrile = 96
        orichalcum = 97
        adamantite = 98
        ketchup_recipe = 99
        basket = 100
        dog_ball = 101
        coin = 102
        power_berry = 103
        fodder = 104
        chicken_feed = 105
        fodder_06a = 106
        chicken_feed_06b = 107
        fish_food_06c = 108
        rucksack_level_2 = 109
        rucksack_level_3 = 110
        pocketstation = 111
        gift_wrap = 112
        vase = 113
        knife = 114
        frying_pan = 115
        pot = 116
        mixer = 117
        whisk = 118
        rolling_pin = 119
        oven = 120
        seasoning_set = 121
        gold_ore = 122
        silver_ore = 123
        copper_ore = 124
        carp_print = 125
        char_print = 126
        catfish_print = 127
        squid_print = 128
        angler_print = 129
        sea_bream_print = 130
        beehive = 131
        fish_food = 132
        orange_cup_fruit_edible = 133
        egg = 134
        spa_boiled_egg = 135
        mayonnaise_s = 136
        mayonnaise_m = 137
        mayonnaise_l = 138
        milk_s = 139
        milk_m = 140
        milk_l = 141
        cheese_s = 142
        cheese_m = 143
        cheese_l = 144
        wool_s = 145
        wool_m = 146
        wool_l = 147
        yarn_ball_s = 148
        yarn_ball_m = 149
        yarn_ball_l = 150
        honey = 151
        sugdw_apple = 152
        rice_ball = 153
        bread = 154
        bodigizer = 155
        bodigizer_xl = 156
        turbojolt = 157
        turbojolt_xl = 158
        wine = 159
        grape_juice = 160
        large_fish = 161
        medium_fish = 162
        small_fish = 163
        gift = 164
        oil = 165
        flour = 166
        curry_powder = 167
        set_meal = 168
        wild_grape_wine = 169
        milk = 170
        water = 171
        snowcone = 172
        veggie_pancake = 173
        fried_rice = 174
        stir_fry = 175
        miso_soup = 176
        stew = 177
        curry = 178
        salad = 179
        fruit_juice = 180
        vegetable_juice = 181
        mixed_juice = 182
        sandwich = 183
        pickled_turnips = 184
        fries = 185
        pickles = 186
        strawberry_jam = 187
        strawberry_milk = 188
        tomato_juice = 189
        popcorn = 190
        pumpkin_pudding = 191
        happy_eggplant = 192
        sweet_potato_dish = 193
        roasted_potatoes = 194
        greens = 195
        scrambled_eggs = 196
        omelet = 197
        boiled_egg = 198
        hot_milk = 199
        butter = 200
        cheesecake = 201
        cheese_fondue = 202
        apple_jam = 203
        apple_pie = 204
        bamboo_rice = 205
        mushroom_rice = 206
        truffle_rice = 207
        grape_jam = 208
        sushi = 209
        chirashi_sushi = 210
        jam_bun = 211
        raisin_bread = 212
        dinner_roll = 213
        sashimi = 214
        grilled_fish = 215
        pizza = 216
        pasta = 217
        noodles = 218
        curry_noodles = 219
        tempura_noodles = 220
        fried_noodles = 221
        tempura = 222
        cookie = 223
        ice_cream = 224
        cake = 225
        food_fiasco = 226
        milk_g = 227
        cheese_g = 228
        mayonnaise_g = 229
        yarn_g = 230
        wool_g = 231
        golden_egg = 232
        can = 233
        fries_recipe = 234
        boot = 235
        dead_fish = 236
        carp = 237
        char = 238
        catfish = 239
        squid = 240
        angler = 241
        sea_bream = 242
        chocolate = 243
        chocolate_cookies = 244
        chocolate_cake = 245
        moonview_dumplings = 246
        bracelet = 247
        necklace = 248
        earrings = 249
        bandage = 250
        relaxation_tea_leaves = 251
        relaxation_tea = 252
        fruit_latte = 253
        veggie_latte = 254
        mixed_latte = 255
        perfume = 256
        cliffs_photo = 257
        letter = 258
        invitation = 259
        woodcutter_book = 260
        picturebook_of_people = 261
        adult_dog = 262
        young_dog = 263
        cat = 264
        chicken = 265
        chick = 266
        white_rabbit = 267
        brown_rabbit = 268
        squirrel = 269
        fox = 270
        monkey = 271
        snake = 272
        crab = 273
        butterfly = 274
        butterfly_2 = 275
        beetle = 276
        stag_beetle = 277
        cicada = 278
        dragonfly = 279
        cricket = 280
        lady_bug = 281
        grasshopper = 282
        triangle_sandwich = 283
        deluxe_sandwich = 284
        riceball = 285
        red_bean_bun = 286
        pizza_11f = 287
        meat = 288
        toast = 289
        normal_egg = 290
        good_egg = 291
        excellent_egg = 292
        popuris_egg = 293
        mystic_berry = 294
        empty_bottle = 295
        spring_seeds = 296
        summer_seeds = 297
        spring_seeds_12a = 298
        toy_chick = 299
        cow_reins = 300
        god_map = 301
        ketchup = 302
        rice_omelet = 303
        salad_130 = 304
        apple_pie_131 = 305
        cheese_cake = 306
        cookie_133 = 307
        water_134 = 308
        roasted_corn = 309
        pasta_136 = 310
        pizza_137 = 311
        junk_ore = 312
        aja_grapes = 313
        dead_weed = 314
        winter_stone = 315
        winter_branch = 316
        winter_lumber = 317
        water_13e = 318
        mayonnaise_maker = 319
        cheese_maker = 320
        yarn_maker = 321
        item_153 = 339
        sparrow = 340
        item_155 = 341
        frog = 342
        mole = 343
        item_159 = 345
        stray_dog = 347
        pony = 350
        horse = 351
        calf = 352
        young_cow = 353
        cow = 354
        visiting_cow = 355
        lamb = 356
        sheep = 357
        visiting_sheep = 358
        soil = 359
        tilled_soil = 360
        watered_soil = 361
        sown_soil = 362
        watered_sown_soil = 363
        big_stone_right = 364
        big_stone_bottom_right = 365
        big_stone_bottom_left = 366
        rock_right = 367
        rock_bottom_right = 368
        rock_bottom_left = 369
        stump_right = 370
        stump_bottom_right = 371
        stump_bottom_left = 372
        field_lumber = 373
        harvest_sprite = 374
        gift_wrapping = 375
        blue_magic_red_plant = 376
        red_magic_red_plant = 377
        puppy_of_barleys_dog = 378
        barleys_dog = 379

    class RequestState(IntEnum):
        start = 0
        run = 1
        finish = 2
        load_wait = 3

    class Season(IntEnum):
        spring = 0
        summer = 1
        fall = 2
        winter = 3

    class ToolKind(IntEnum):
        sickle = 0
        hoe = 1
        ax = 2
        hammer = 3
        watering_can = 4

    class ToolTier(IntEnum):
        basic = 0
        copper = 1
        silver = 2
        gold = 3
        mystrile = 4

    class VillagerIndex(IntEnum):
        unnamed_0 = 0
        jeff = 1
        sasha = 2
        karen = 3
        saibara = 4
        gray = 5
        doug = 6
        ann = 7
        doctor = 8
        elli = 9
        pastor_carter = 10
        cliff = 11
        basil = 12
        anna = 13
        mary = 14
        barley = 15
        may = 16
        mayor_thomas = 17
        lillia = 18
        rick = 19
        popuri = 20
        duke = 21
        manna = 22
        ellen = 23
        gotz = 24
        kai = 25
        unnamed_26 = 26
        unnamed_27 = 27
        harris = 28
        kano = 29
        gourmet = 30
        louis = 31
        greg = 32
        unnamed_33 = 33
        stu = 34
        won = 35
        child = 36

    class Weekday(IntEnum):
        sunday = 0
        monday = 1
        tuesday = 2
        wednesday = 3
        thursday = 4
        friday = 5
        saturday = 6
    def __init__(self, _io, _parent=None, _root=None):
        super(HmbtnSaveJpImage, self).__init__(_io)
        self._parent = _parent
        self._root = _root or self
        self._read()

    def _read(self):
        self._raw_animals = self._io.read_bytes(7824)
        _io__raw_animals = KaitaiStream(BytesIO(self._raw_animals))
        self.animals = HmbtnSaveJpImage.Animals(_io__raw_animals, self, self._root)
        self._raw_villagers = []
        self.villagers = []
        for i in range(37):
            self._raw_villagers.append(self._io.read_bytes(14))
            _io__raw_villagers = KaitaiStream(BytesIO(self._raw_villagers[i]))
            self.villagers.append(HmbtnSaveJpImage.Villager(_io__raw_villagers, self, self._root))

        self.pad_213a = self._io.read_bytes(2)
        self.estate_run_16 = []
        for i in range(10):
            self.estate_run_16.append(HmbtnSaveJpImage.EstateRecord(self._io, self, self._root))

        self.stamps = []
        for i in range(2):
            self.stamps.append(HmbtnSaveJpImage.EstateRecord(self._io, self, self._root))

        self.state_head = HmbtnSaveJpImage.StateHead(self._io, self, self._root)
        self.table_pointers = HmbtnSaveJpImage.TablePointers(self._io, self, self._root)
        self._raw_event_flags = self._io.read_bytes(148)
        _io__raw_event_flags = KaitaiStream(BytesIO(self._raw_event_flags))
        self.event_flags = HmbtnSaveJpImage.EventFlags(_io__raw_event_flags, self, self._root)
        self._raw_clock_and_farm = self._io.read_bytes(3388)
        _io__raw_clock_and_farm = KaitaiStream(BytesIO(self._raw_clock_and_farm))
        self.clock_and_farm = HmbtnSaveJpImage.ClockAndFarm(_io__raw_clock_and_farm, self, self._root)
        self._raw_player = self._io.read_bytes(1016)
        _io__raw_player = KaitaiStream(BytesIO(self._raw_player))
        self.player = HmbtnSaveJpImage.Player(_io__raw_player, self, self._root)
        self.field_tiles = []
        for i in range(1125):
            self.field_tiles.append(HmbtnSaveJpImage.FieldTile(self._io, self, self._root))

        self.greenhouse_tiles = []
        for i in range(49):
            self.greenhouse_tiles.append(HmbtnSaveJpImage.FieldTile(self._io, self, self._root))

        self.requests = HmbtnSaveJpImage.Requests(self._io, self, self._root)
        self.runs = HmbtnSaveJpImage.Runs(self._io, self, self._root)
        self._raw_harvest_sprites = []
        self.harvest_sprites = []
        for i in range(7):
            self._raw_harvest_sprites.append(self._io.read_bytes(244))
            _io__raw_harvest_sprites = KaitaiStream(BytesIO(self._raw_harvest_sprites[i]))
            self.harvest_sprites.append(HmbtnSaveJpImage.Helper(_io__raw_harvest_sprites, self, self._root))

        self.world = HmbtnSaveJpImage.World(self._io, self, self._root)
        self.pad_60d4 = self._io.read_bytes(300)
        self.days = HmbtnSaveJpImage.DayCounts(self._io, self, self._root)
        self.sky_tint = HmbtnSaveJpImage.SkyTint(self._io, self, self._root)
        self.family = HmbtnSaveJpImage.Family(self._io, self, self._root)
        self.ending = HmbtnSaveJpImage.Ending(self._io, self, self._root)
        self.padding = self._io.read_bytes(6616)
        self.last_byte = self._io.read_u1()


    def _fetch_instances(self):
        pass
        self.animals._fetch_instances()
        for i in range(len(self.villagers)):
            pass
            self.villagers[i]._fetch_instances()

        for i in range(len(self.estate_run_16)):
            pass
            self.estate_run_16[i]._fetch_instances()

        for i in range(len(self.stamps)):
            pass
            self.stamps[i]._fetch_instances()

        self.state_head._fetch_instances()
        self.table_pointers._fetch_instances()
        self.event_flags._fetch_instances()
        self.clock_and_farm._fetch_instances()
        self.player._fetch_instances()
        for i in range(len(self.field_tiles)):
            pass
            self.field_tiles[i]._fetch_instances()

        for i in range(len(self.greenhouse_tiles)):
            pass
            self.greenhouse_tiles[i]._fetch_instances()

        self.requests._fetch_instances()
        self.runs._fetch_instances()
        for i in range(len(self.harvest_sprites)):
            pass
            self.harvest_sprites[i]._fetch_instances()

        self.world._fetch_instances()
        self.days._fetch_instances()
        self.sky_tint._fetch_instances()
        self.family._fetch_instances()
        self.ending._fetch_instances()

    class Actor(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Actor, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.kind = KaitaiStream.resolve_enum(HmbtnSaveJpImage.AnimalKind, self._io.read_u2le())
            self.target_index = self._io.read_u2le()
            self.name = []
            for i in range(7):
                self.name.append(self._io.read_u2le())

            self.hearts = self._io.read_u2le()
            self.wait_timer = self._io.read_s2le()
            self.birthday = HmbtnSaveJpImage.Birthday(self._io, self, self._root)
            self.facing = self._io.read_u2le()
            self.action = self._io.read_u2le()
            self.task_no = self._io.read_s2le()
            self.task_id = self._io.read_s2le()
            self.task_time = self._io.read_s2le()
            self.interrupt_time = self._io.read_s2le()
            self.place = HmbtnSaveJpImage.Place(self._io, self, self._root)
            self.unused_32 = self._io.read_u2le()
            self.flags = self._io.read_u4le()
            self.position = HmbtnSaveJpImage.Vector(self._io, self, self._root)
            self.speed = HmbtnSaveJpImage.Vector(self._io, self, self._root)
            self.destination = HmbtnSaveJpImage.Vector(self._io, self, self._root)
            self.target = HmbtnSaveJpImage.Vector(self._io, self, self._root)
            self.sprite = self._io.read_bytes(48)
            self.cue = HmbtnSaveJpImage.Cue(self._io, self, self._root)


        def _fetch_instances(self):
            pass
            for i in range(len(self.name)):
                pass

            self.birthday._fetch_instances()
            self.place._fetch_instances()
            self.position._fetch_instances()
            self.speed._fetch_instances()
            self.destination._fetch_instances()
            self.target._fetch_instances()
            self.cue._fetch_instances()


    class Animals(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Animals, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.chickens = []
            for i in range(10):
                self.chickens.append(HmbtnSaveJpImage.Chicken(self._io, self, self._root))

            self.livestock = []
            for i in range(20):
                self.livestock.append(HmbtnSaveJpImage.Livestock(self._io, self, self._root))

            self.pond = HmbtnSaveJpImage.Pond(self._io, self, self._root)
            self.pad_16f6 = self._io.read_bytes(2)
            self.dog = HmbtnSaveJpImage.Pet(self._io, self, self._root)
            self.horse = HmbtnSaveJpImage.Pet(self._io, self, self._root)
            self.field_actions = []
            for i in range(6):
                self.field_actions.append(HmbtnSaveJpImage.FieldAction(self._io, self, self._root))

            self.extra_chickens = []
            for i in range(3):
                self.extra_chickens.append(self._io.read_bytes(176))

            self.mode_slots = []
            for i in range(4):
                self.mode_slots.append(HmbtnSaveJpImage.ModeSlot(self._io, self, self._root))

            self.spawn_gate = self._io.read_u2le()
            self.move_speeds = []
            for i in range(5):
                self.move_speeds.append(self._io.read_s2le())

            self.fish_count = self._io.read_s2le()
            self.pending_track = self._io.read_s2le()


        def _fetch_instances(self):
            pass
            for i in range(len(self.chickens)):
                pass
                self.chickens[i]._fetch_instances()

            for i in range(len(self.livestock)):
                pass
                self.livestock[i]._fetch_instances()

            self.pond._fetch_instances()
            self.dog._fetch_instances()
            self.horse._fetch_instances()
            for i in range(len(self.field_actions)):
                pass
                self.field_actions[i]._fetch_instances()

            for i in range(len(self.extra_chickens)):
                pass

            for i in range(len(self.mode_slots)):
                pass
                self.mode_slots[i]._fetch_instances()

            for i in range(len(self.move_speeds)):
                pass



    class Basket(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Basket, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.count = self._io.read_u2le()
            self.items = []
            for i in range(25):
                self.items.append(self._io.read_u2le())

            self.contents_value = self._io.read_s4le()


        def _fetch_instances(self):
            pass
            for i in range(len(self.items)):
                pass



    class Birthday(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Birthday, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.year = self._io.read_s2le()
            self.season = self._io.read_s2le()
            self.day = self._io.read_s2le()
            self.weekday = self._io.read_s2le()


        def _fetch_instances(self):
            pass


    class Chicken(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Chicken, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(168)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveJpImage.Actor(_io__raw_actor, self, self._root)
            self.grazing_time = self._io.read_u2le()
            self.days_sick = self._io.read_u2le()
            self.age_days = self._io.read_u2le()
            self.unused_b2 = self._io.read_s2le()


        def _fetch_instances(self):
            pass
            self.actor._fetch_instances()


    class Clock(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Clock, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.year = self._io.read_u2le()
            self.season = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Season, self._io.read_u2le())
            self.day = self._io.read_u2le()
            self.weekday = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Weekday, self._io.read_u2le())
            self.hour = self._io.read_s2le()
            self.minute = self._io.read_s2le()
            self.elapsed_hours = self._io.read_s2le()
            self.elapsed_minutes = self._io.read_u2le()
            self.unused_10 = self._io.read_s2le()
            self.minute_of_day = self._io.read_s2le()


        def _fetch_instances(self):
            pass


    class ClockAndFarm(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.ClockAndFarm, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.entry_step = self._io.read_u4le()
            self.entry_sub_step = self._io.read_u4le()
            self.entry_args = []
            for i in range(5):
                self.entry_args.append(self._io.read_s4le())

            self.entry_args_2 = []
            for i in range(5):
                self.entry_args_2.append(self._io.read_s4le())

            self.clock = HmbtnSaveJpImage.Clock(self._io, self, self._root)
            self.estate = HmbtnSaveJpImage.Estate(self._io, self, self._root)


        def _fetch_instances(self):
            pass
            for i in range(len(self.entry_args)):
                pass

            for i in range(len(self.entry_args_2)):
                pass

            self.clock._fetch_instances()
            self.estate._fetch_instances()


    class Cue(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Cue, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.id = self._io.read_s2le()
            self.phase = self._io.read_s2le()


        def _fetch_instances(self):
            pass


    class Date(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Date, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.year = self._io.read_s2le()
            self.season = self._io.read_s2le()
            self.day = self._io.read_s2le()
            self.weekday = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Weekday, self._io.read_s2le())


        def _fetch_instances(self):
            pass


    class DayCounts(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.DayCounts, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.counters = []
            for i in range(128):
                self.counters.append(self._io.read_u1())

            self.counters_2 = []
            for i in range(8):
                self.counters_2.append(self._io.read_u1())

            self.values = []
            for i in range(128):
                self.values.append(self._io.read_u1())



        def _fetch_instances(self):
            pass
            for i in range(len(self.counters)):
                pass

            for i in range(len(self.counters_2)):
                pass

            for i in range(len(self.values)):
                pass



    class Ending(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Ending, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.route = self._io.read_u2le()
            self.offers = []
            for i in range(9):
                self.offers.append(self._io.read_u1())

            self.pad_b = self._io.read_bytes(1)
            self.book_stages = []
            for i in range(10):
                self.book_stages.append(self._io.read_u1())

            self.book_9_visits = []
            for i in range(2):
                self.book_9_visits.append(self._io.read_u1())



        def _fetch_instances(self):
            pass
            for i in range(len(self.offers)):
                pass

            for i in range(len(self.book_stages)):
                pass

            for i in range(len(self.book_9_visits)):
                pass



    class Estate(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Estate, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.utensils = self._io.read_u1()
            self.animals_died = self._io.read_u1()
            self.house_level = self._io.read_u2le()
            self.barn_level = self._io.read_u2le()
            self.coop_level = self._io.read_u2le()
            self.greenhouse_level = self._io.read_u2le()
            self.pending_request = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Item, self._io.read_u2le())
            self.stamp_timer = self._io.read_s2le()
            self.order_timer = self._io.read_s2le()
            self.shipment_total = self._io.read_s2le()
            self.lumber_deliveries = self._io.read_s2le()
            self.farm_name = []
            for i in range(7):
                self.farm_name.append(self._io.read_u2le())

            self.pad_26 = self._io.read_bytes(6)
            self.estate_flags = self._io.read_u4le()
            self.notices_seen = self._io.read_s4le()
            self.lumber = self._io.read_u2le()
            self.fodder = self._io.read_u2le()
            self.pond_fish = self._io.read_s2le()
            self.fish_food = self._io.read_u2le()
            self.chicken_feed = self._io.read_u2le()
            self.icebox = []
            for i in range(64):
                self.icebox.append(HmbtnSaveJpImage.StoredItem(self._io, self, self._root))

            self.toolbox = []
            for i in range(64):
                self.toolbox.append(HmbtnSaveJpImage.StoredItem(self._io, self, self._root))

            self.cabinet = []
            for i in range(64):
                self.cabinet.append(HmbtnSaveJpImage.StoredItem(self._io, self, self._root))

            self.pad_4be = self._io.read_bytes(2)
            self.shipped = []
            for i in range(21):
                self.shipped.append(self._io.read_u2le())

            self.shipped_fish = self._io.read_u2le()
            self.shipped_blue_grass = self._io.read_u2le()
            self.shipped_red_grass = self._io.read_u2le()
            self.shipped_green_grass = self._io.read_u2le()
            self.pad_4f2 = self._io.read_bytes(2)
            self.shipped_value = self._io.read_s4le()
            self.earnings = self._io.read_u4le()
            self.expenses = self._io.read_u4le()
            self.past_ledgers = []
            for i in range(3):
                self.past_ledgers.append(HmbtnSaveJpImage.Ledger(self._io, self, self._root))

            self.message_queues = []
            for i in range(40):
                self.message_queues.append(HmbtnSaveJpImage.Message(self._io, self, self._root))

            self.power_berries = self._io.read_s2le()
            self.event_bits = self._io.read_u2le()
            self.basket = HmbtnSaveJpImage.Basket(self._io, self, self._root)
            self.barn_feed_bins = []
            for i in range(22):
                self.barn_feed_bins.append(self._io.read_u1())

            self.coop_feed_bins = []
            for i in range(10):
                self.coop_feed_bins.append(self._io.read_u1())

            self.recipes = []
            for i in range(80):
                self.recipes.append(HmbtnSaveJpImage.Recipe(self._io, self, self._root))

            self.status_flags = self._io.read_u4le()
            self.rucksack_timer = self._io.read_s2le()
            self.blacksmith_order = self._io.read_s2le()


        def _fetch_instances(self):
            pass
            for i in range(len(self.farm_name)):
                pass

            for i in range(len(self.icebox)):
                pass
                self.icebox[i]._fetch_instances()

            for i in range(len(self.toolbox)):
                pass
                self.toolbox[i]._fetch_instances()

            for i in range(len(self.cabinet)):
                pass
                self.cabinet[i]._fetch_instances()

            for i in range(len(self.shipped)):
                pass

            for i in range(len(self.past_ledgers)):
                pass
                self.past_ledgers[i]._fetch_instances()

            for i in range(len(self.message_queues)):
                pass
                self.message_queues[i]._fetch_instances()

            self.basket._fetch_instances()
            for i in range(len(self.barn_feed_bins)):
                pass

            for i in range(len(self.coop_feed_bins)):
                pass

            for i in range(len(self.recipes)):
                pass
                self.recipes[i]._fetch_instances()



    class EstateRecord(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.EstateRecord, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.location = self._io.read_s2le()
            self.item_id = self._io.read_u2le()
            self.record_flags = self._io.read_u2le()
            self.unused_6 = self._io.read_u2le()
            self.position = HmbtnSaveJpImage.Vector(self._io, self, self._root)


        def _fetch_instances(self):
            pass
            self.position._fetch_instances()


    class EventFlags(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.EventFlags, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.words = []
            for i in range(37):
                self.words.append(self._io.read_u4le())



        def _fetch_instances(self):
            pass
            for i in range(len(self.words)):
                pass


        @property
        def dated_event_today(self):
            if hasattr(self, '_m_dated_event_today'):
                return self._m_dated_event_today

            self._m_dated_event_today = self.words[1] >> 11 & 1 == 1
            return getattr(self, '_m_dated_event_today', None)

        @property
        def day_mask(self):
            if hasattr(self, '_m_day_mask'):
                return self._m_day_mask

            self._m_day_mask = self.words[3] >> 24 & 255 | (self.words[4] & 4194303) << 8
            return getattr(self, '_m_day_mask', None)

        @property
        def first_year(self):
            if hasattr(self, '_m_first_year'):
                return self._m_first_year

            self._m_first_year = self.words[4] >> 22 & 1 == 1
            return getattr(self, '_m_first_year', None)

        @property
        def girls_affection_mask(self):
            if hasattr(self, '_m_girls_affection_mask'):
                return self._m_girls_affection_mask

            self._m_girls_affection_mask = self.words[7] & 31
            return getattr(self, '_m_girls_affection_mask', None)

        @property
        def season_mask(self):
            if hasattr(self, '_m_season_mask'):
                return self._m_season_mask

            self._m_season_mask = self.words[0] >> 23 & 15
            return getattr(self, '_m_season_mask', None)

        @property
        def single(self):
            if hasattr(self, '_m_single'):
                return self._m_single

            self._m_single = self.words[0] >> 27 & 1 == 1
            return getattr(self, '_m_single', None)

        @property
        def weather_mask(self):
            if hasattr(self, '_m_weather_mask'):
                return self._m_weather_mask

            self._m_weather_mask = self.words[0] >> 18 & 31
            return getattr(self, '_m_weather_mask', None)

        @property
        def weekday_mask(self):
            if hasattr(self, '_m_weekday_mask'):
                return self._m_weekday_mask

            self._m_weekday_mask = self.words[0] >> 11 & 127
            return getattr(self, '_m_weekday_mask', None)


    class Family(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Family, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.address_mode = self._io.read_u2le()
            self.child_growth_days = self._io.read_u2le()
            self.pregnancy_days = self._io.read_u2le()
            self.wife_requests = self._io.read_u2le()
            self.pregnancy_ticks = self._io.read_s2le()
            self.wife_index = self._io.read_s2le()
            self.wife_villager = self._io.read_s2le()
            self.wife_ignored_days = self._io.read_s2le()
            self.child_level = self._io.read_s2le()
            self.pad_12 = self._io.read_bytes(2)
            self.child_named = self._io.read_s4le()
            self.child_name = []
            for i in range(7):
                self.child_name.append(self._io.read_u2le())

            self.selection = HmbtnSaveJpImage.SelectionDate(self._io, self, self._root)
            self.pad_32 = self._io.read_bytes(2)


        def _fetch_instances(self):
            pass
            for i in range(len(self.child_name)):
                pass

            self.selection._fetch_instances()


    class FieldAction(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.FieldAction, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(168)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveJpImage.Actor(_io__raw_actor, self, self._root)
            self.countdown = self._io.read_s2le()
            self.pad_ae = self._io.read_bytes(2)


        def _fetch_instances(self):
            pass
            self.actor._fetch_instances()


    class FieldTile(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.FieldTile, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.value = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Item, self._io.read_u2le())
            self.ground = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Item, self._io.read_u2le())
            self.stage = self._io.read_u1()
            self.days_watered = self._io.read_u1()
            self.growth_flags = self._io.read_u2le()


        def _fetch_instances(self):
            pass


    class Fish(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Fish, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.item = self._io.read_u2le()
            self.days = self._io.read_u2le()


        def _fetch_instances(self):
            pass


    class Helper(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Helper, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(168)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveJpImage.Actor(_io__raw_actor, self, self._root)
            self.number = self._io.read_u2le()
            self.harvest_skill = self._io.read_u2le()
            self.water_skill = self._io.read_u2le()
            self.animal_skill = self._io.read_u2le()
            self.job_days = self._io.read_u2le()
            self.item = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Item, self._io.read_u2le())
            self.flags = self._io.read_u2le()
            self.target_animal = self._io.read_s2le()
            self.idle_count = self._io.read_s2le()
            self.saved_task = []
            for i in range(3):
                self.saved_task.append(self._io.read_u2le())

            self.pair_c4 = self._io.read_bytes(4)
            self.item_sprite = self._io.read_bytes(48)


        def _fetch_instances(self):
            pass
            self.actor._fetch_instances()
            for i in range(len(self.saved_task)):
                pass



    class Ledger(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Ledger, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.earnings = self._io.read_s4le()
            self.expenses = self._io.read_s4le()


        def _fetch_instances(self):
            pass


    class Livestock(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Livestock, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(168)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveJpImage.Actor(_io__raw_actor, self, self._root)
            self.graze_count = self._io.read_u2le()
            self.days_sick = self._io.read_u2le()
            self.growth_days = self._io.read_u2le()
            self.pregnancy = self._io.read_u2le()
            self.days_since_shearing = self._io.read_u2le()
            self.helper_number = self._io.read_s2le()


        def _fetch_instances(self):
            pass
            self.actor._fetch_instances()


    class Message(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Message, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.message = self._io.read_s2le()
            self.kind = self._io.read_s1()
            self.timer = self._io.read_s1()


        def _fetch_instances(self):
            pass


    class ModeSlot(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.ModeSlot, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.value = self._io.read_s2le()
            self.animal = self._io.read_s2le()


        def _fetch_instances(self):
            pass


    class Pet(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Pet, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(168)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveJpImage.Actor(_io__raw_actor, self, self._root)
            self.training = self._io.read_s2le()
            self.pad_ae = self._io.read_bytes(50)
            self.sprite_places = self._io.read_bytes(16)


        def _fetch_instances(self):
            pass
            self.actor._fetch_instances()


    class Place(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Place, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.map = self._io.read_s2le()
            self.area = self._io.read_s2le()


        def _fetch_instances(self):
            pass


    class Player(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Player, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.name = []
            for i in range(7):
                self.name.append(self._io.read_u2le())

            self.stamina = self._io.read_s2le()
            self.max_stamina = self._io.read_s2le()
            self.fatigue = self._io.read_s2le()
            self.tool_charge = self._io.read_s2le()
            self.idle_frames = self._io.read_s2le()
            self.mode_state = self._io.read_s2le()
            self.rucksack_level = self._io.read_s2le()
            self.item_slots = self._io.read_s2le()
            self.talk_villager = self._io.read_s2le()
            self.talk_animal = self._io.read_s2le()
            self.script_running = self._io.read_s2le()
            self.current_action = self._io.read_s2le()
            self.woke_at = self._io.read_u2le()
            self.slept_at = self._io.read_u2le()
            self.countdown = self._io.read_s2le()
            self.facing_index = self._io.read_s2le()
            self.chick_toy = self._io.read_s2le()
            self.cow_reins = self._io.read_s2le()
            self.latches = self._io.read_u2le()
            self.facing = self._io.read_u2le()
            self.previous_facing = self._io.read_u2le()
            self.mode = self._io.read_u2le()
            self.previous_mode = self._io.read_s2le()
            self.tool_skill = []
            for i in range(5):
                self.tool_skill.append(self._io.read_u2le())

            self.pad_4a = self._io.read_bytes(2)
            self.script_steps = self._io.read_u4le()
            self.target = self._io.read_u4le()
            self.target_flags = self._io.read_s4le()
            self.happiness = self._io.read_s4le()
            self.money = self._io.read_u4le()
            self.medals = self._io.read_u4le()
            self.script_held = self._io.read_s4le()
            self.script_pressed = self._io.read_s4le()
            self.state_flags = self._io.read_u4le()
            self.confession_counts = []
            for i in range(6):
                self.confession_counts.append(self._io.read_s2le())

            self.sound_sequence = self._io.read_bytes(2)
            self.birthday = []
            for i in range(2):
                self.birthday.append(self._io.read_s2le())

            self.pad_82 = self._io.read_bytes(2)
            self.held = []
            for i in range(2):
                self.held.append(HmbtnSaveJpImage.StoredItem(self._io, self, self._root))

            self.tools = []
            for i in range(8):
                self.tools.append(HmbtnSaveJpImage.StoredItem(self._io, self, self._root))

            self.items = []
            for i in range(8):
                self.items.append(HmbtnSaveJpImage.StoredItem(self._io, self, self._root))

            self.shown = HmbtnSaveJpImage.StoredItem(self._io, self, self._root)
            self.pad_f6 = self._io.read_bytes(6)
            self.place = HmbtnSaveJpImage.Place(self._io, self, self._root)
            self.position = HmbtnSaveJpImage.SavedPosition(self._io, self, self._root)
            self.velocity = []
            for i in range(3):
                self.velocity.append(self._io.read_s4le())

            self.pad_11c = self._io.read_bytes(4)
            self.trail = []
            for i in range(10):
                self.trail.append(HmbtnSaveJpImage.Vector(self._io, self, self._root))

            self.slow_trail = []
            for i in range(10):
                self.slow_trail.append(HmbtnSaveJpImage.Vector(self._io, self, self._root))

            self.second_sprite = self._io.read_bytes(48)
            self.sprite = self._io.read_bytes(48)
            self.wedding = HmbtnSaveJpImage.Wedding(self._io, self, self._root)
            self.cue = HmbtnSaveJpImage.Cue(self._io, self, self._root)
            self.toys = []
            for i in range(5):
                self.toys.append(self._io.read_bytes(52))

            self.trail_poses = []
            for i in range(20):
                self.trail_poses.append(self._io.read_u2le())



        def _fetch_instances(self):
            pass
            for i in range(len(self.name)):
                pass

            for i in range(len(self.tool_skill)):
                pass

            for i in range(len(self.confession_counts)):
                pass

            for i in range(len(self.birthday)):
                pass

            for i in range(len(self.held)):
                pass
                self.held[i]._fetch_instances()

            for i in range(len(self.tools)):
                pass
                self.tools[i]._fetch_instances()

            for i in range(len(self.items)):
                pass
                self.items[i]._fetch_instances()

            self.shown._fetch_instances()
            self.place._fetch_instances()
            self.position._fetch_instances()
            for i in range(len(self.velocity)):
                pass

            for i in range(len(self.trail)):
                pass
                self.trail[i]._fetch_instances()

            for i in range(len(self.slow_trail)):
                pass
                self.slow_trail[i]._fetch_instances()

            self.wedding._fetch_instances()
            self.cue._fetch_instances()
            for i in range(len(self.toys)):
                pass

            for i in range(len(self.trail_poses)):
                pass



    class Pond(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Pond, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.fish = []
            for i in range(99):
                self.fish.append(HmbtnSaveJpImage.Fish(self._io, self, self._root))

            self.fed = self._io.read_u2le()


        def _fetch_instances(self):
            pass
            for i in range(len(self.fish)):
                pass
                self.fish[i]._fetch_instances()



    class Recipe(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Recipe, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.id = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Item, self._io.read_u2le())
            self.value = self._io.read_s2le()
            self.options = self._io.read_u2le()
            self.values = []
            for i in range(8):
                self.values.append(self._io.read_u2le())



        def _fetch_instances(self):
            pass
            for i in range(len(self.values)):
                pass



    class Request(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Request, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.value = self._io.read_s2le()
            self.args = []
            for i in range(5):
                self.args.append(self._io.read_s2le())



        def _fetch_instances(self):
            pass
            for i in range(len(self.args)):
                pass



    class Requests(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Requests, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.state = KaitaiStream.resolve_enum(HmbtnSaveJpImage.RequestState, self._io.read_u4le())
            self.items = []
            for i in range(5):
                self.items.append(HmbtnSaveJpImage.Request(self._io, self, self._root))



        def _fetch_instances(self):
            pass
            for i in range(len(self.items)):
                pass
                self.items[i]._fetch_instances()



    class Runs(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Runs, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.records = []
            for i in range(19):
                self.records.append(self._io.read_u4le())

            self.counts = []
            for i in range(19):
                self.counts.append(self._io.read_s2le())

            self.pad_72 = self._io.read_bytes(2)


        def _fetch_instances(self):
            pass
            for i in range(len(self.records)):
                pass

            for i in range(len(self.counts)):
                pass



    class SavedPosition(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.SavedPosition, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.x = self._io.read_s4le()
            self.y = self._io.read_s4le()
            self.z = self._io.read_s4le()
            self.pad = self._io.read_s4le()


        def _fetch_instances(self):
            pass


    class SelectionDate(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.SelectionDate, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.year = self._io.read_s2le()
            self.season = self._io.read_s2le()
            self.day = self._io.read_s2le()
            self.weekday = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Weekday, self._io.read_s2le())


        def _fetch_instances(self):
            pass


    class Settings(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Settings, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.message_type = self._io.read_s2le()
            self.vibration = self._io.read_s2le()
            self.stereo = self._io.read_s2le()
            self.status_latch = self._io.read_s2le()
            self.unused = []
            for i in range(2):
                self.unused.append(self._io.read_s2le())



        def _fetch_instances(self):
            pass
            for i in range(len(self.unused)):
                pass



    class SkyTint(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.SkyTint, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.color = []
            for i in range(3):
                self.color.append(self._io.read_s4le())

            self.step = []
            for i in range(3):
                self.step.append(self._io.read_s4le())

            self.steps_taken = self._io.read_s4le()
            self.steps_to_take = self._io.read_s4le()
            self.index = self._io.read_s4le()


        def _fetch_instances(self):
            pass
            for i in range(len(self.color)):
                pass

            for i in range(len(self.step)):
                pass



    class StateHead(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.StateHead, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.save_id = self._io.read_bytes(8)
            self.frame_count = self._io.read_u4le()
            self.global_flags = self._io.read_u4le()
            self.debug_flags = self._io.read_u4le()
            self.last_caller = self._io.read_u4le()


        def _fetch_instances(self):
            pass


    class StoredItem(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.StoredItem, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.item_id = self._io.read_u2le()
            self.modifier = self._io.read_s2le()
            self.count = self._io.read_s2le()


        def _fetch_instances(self):
            pass

        @property
        def is_farm_tool(self):
            if hasattr(self, '_m_is_farm_tool'):
                return self._m_is_farm_tool

            self._m_is_farm_tool =  ((self.item_id >= 1) and (self.item_id <= 25)) 
            return getattr(self, '_m_is_farm_tool', None)

        @property
        def item(self):
            if hasattr(self, '_m_item'):
                return self._m_item

            self._m_item = KaitaiStream.resolve_enum(HmbtnSaveJpImage.Item, self.item_id)
            return getattr(self, '_m_item', None)

        @property
        def tool_kind(self):
            if hasattr(self, '_m_tool_kind'):
                return self._m_tool_kind

            self._m_tool_kind = KaitaiStream.resolve_enum(HmbtnSaveJpImage.ToolKind, (self.item_id - 1) // 5)
            return getattr(self, '_m_tool_kind', None)

        @property
        def tool_tier(self):
            if hasattr(self, '_m_tool_tier'):
                return self._m_tool_tier

            self._m_tool_tier = KaitaiStream.resolve_enum(HmbtnSaveJpImage.ToolTier, (self.item_id - 1) % 5)
            return getattr(self, '_m_tool_tier', None)


    class TablePointers(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.TablePointers, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.item_info = self._io.read_u4le()
            self.picture_grids = self._io.read_u4le()
            self.tile_rules = self._io.read_u4le()
            self.crop_table = self._io.read_u4le()
            self.request = self._io.read_u4le()
            self.picture_codes = self._io.read_u4le()


        def _fetch_instances(self):
            pass


    class Vector(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Vector, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.x = self._io.read_s4le()
            self.y = self._io.read_s4le()
            self.z = self._io.read_s4le()
            self.pad = self._io.read_s4le()


        def _fetch_instances(self):
            pass


    class Villager(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Villager, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.birthday = []
            for i in range(2):
                self.birthday.append(self._io.read_s2le())

            self.friendship = self._io.read_u2le()
            self.affection = self._io.read_u2le()
            self.flags = self._io.read_u2le()
            self.place_flags = self._io.read_u2le()
            self.step = self._io.read_u2le()


        def _fetch_instances(self):
            pass
            for i in range(len(self.birthday)):
                pass



    class Wedding(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.Wedding, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.date = HmbtnSaveJpImage.Date(self._io, self, self._root)
            self.groom = self._io.read_s2le()
            self.bride = self._io.read_s2le()


        def _fetch_instances(self):
            pass
            self.date._fetch_instances()


    class World(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveJpImage.World, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.weather = self._io.read_s2le()
            self.weather_tomorrow = self._io.read_s2le()
            self.options = HmbtnSaveJpImage.Settings(self._io, self, self._root)
            self.rival_weddings = []
            for i in range(5):
                self.rival_weddings.append(HmbtnSaveJpImage.Wedding(self._io, self, self._root))



        def _fetch_instances(self):
            pass
            self.options._fetch_instances()
            for i in range(len(self.rival_weddings)):
                pass
                self.rival_weddings[i]._fetch_instances()




