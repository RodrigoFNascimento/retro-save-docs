# This is a generated file! Please edit source .ksy file and use kaitai-struct-compiler to rebuild
# type: ignore

import kaitaistruct
from kaitaistruct import KaitaiStruct, KaitaiStream, BytesIO
from enum import IntEnum


if getattr(kaitaistruct, 'API_VERSION', (0, 9)) < (0, 11):
    raise Exception("Incompatible Kaitai Struct Python API: 0.11 or later is required, but you have %s" % (kaitaistruct.__version__))

class HmbtnSaveImage(KaitaiStruct):
    """The save image of a Harvest Moon: Back to Nature save, from the North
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
    
    .. seealso::
       Source - https://github.com/coalslav/hmbtn-decomp
    """

    class AnimalKind(IntEnum):
        none = 0
        dog = 263
        chicken = 265
        pony = 350
        horse = 351
        calf = 352
        young_cow = 353
        cow = 354
        lamb = 356
        sheep = 357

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
        karen = 3
        ann = 7
        elli = 9
        mary = 14
        popuri = 20

    class Weekday(IntEnum):
        sunday = 0
        monday = 1
        tuesday = 2
        wednesday = 3
        thursday = 4
        friday = 5
        saturday = 6
    def __init__(self, _io, _parent=None, _root=None):
        super(HmbtnSaveImage, self).__init__(_io)
        self._parent = _parent
        self._root = _root or self
        self._read()

    def _read(self):
        self._raw_animals = self._io.read_bytes(7988)
        _io__raw_animals = KaitaiStream(BytesIO(self._raw_animals))
        self.animals = HmbtnSaveImage.Animals(_io__raw_animals, self, self._root)
        self._raw_villagers = []
        self.villagers = []
        for i in range(37):
            self._raw_villagers.append(self._io.read_bytes(14))
            _io__raw_villagers = KaitaiStream(BytesIO(self._raw_villagers[i]))
            self.villagers.append(HmbtnSaveImage.Villager(_io__raw_villagers, self, self._root))

        self.unknown_213a = self._io.read_bytes(2)
        self.unknown_213c = self._io.read_bytes(240)
        self.unknown_222c = self._io.read_bytes(48)
        self.unknown_225c = self._io.read_bytes(48)
        self._raw_event_flags = self._io.read_bytes(148)
        _io__raw_event_flags = KaitaiStream(BytesIO(self._raw_event_flags))
        self.event_flags = HmbtnSaveImage.EventFlags(_io__raw_event_flags, self, self._root)
        self._raw_clock_and_farm = self._io.read_bytes(3392)
        _io__raw_clock_and_farm = KaitaiStream(BytesIO(self._raw_clock_and_farm))
        self.clock_and_farm = HmbtnSaveImage.ClockAndFarm(_io__raw_clock_and_farm, self, self._root)
        self._raw_player = self._io.read_bytes(1020)
        _io__raw_player = KaitaiStream(BytesIO(self._raw_player))
        self.player = HmbtnSaveImage.Player(_io__raw_player, self, self._root)
        self.field_tiles = self._io.read_bytes(9000)
        self.unknown_5784 = self._io.read_bytes(392)
        self.requests = self._io.read_bytes(64)
        self.unknown_594c = self._io.read_bytes(116)
        self._raw_harvest_sprites = []
        self.harvest_sprites = []
        for i in range(7):
            self._raw_harvest_sprites.append(self._io.read_bytes(248))
            _io__raw_harvest_sprites = KaitaiStream(BytesIO(self._raw_harvest_sprites[i]))
            self.harvest_sprites.append(HmbtnSaveImage.HarvestSprite(_io__raw_harvest_sprites, self, self._root))

        self.weather_options_weddings = self._io.read_bytes(376)
        self.days = self._io.read_bytes(264)
        self.unknown_6308 = self._io.read_bytes(36)
        self.family = self._io.read_bytes(52)
        self.ending = self._io.read_bytes(24)
        self.padding = self._io.read_bytes(6412)
        self.last_byte = self._io.read_u1()


    def _fetch_instances(self):
        pass
        self.animals._fetch_instances()
        for i in range(len(self.villagers)):
            pass
            self.villagers[i]._fetch_instances()

        self.event_flags._fetch_instances()
        self.clock_and_farm._fetch_instances()
        self.player._fetch_instances()
        for i in range(len(self.harvest_sprites)):
            pass
            self.harvest_sprites[i]._fetch_instances()


    class Animal(KaitaiStruct):
        """One animal's record. Its first bytes follow the shared actor record
        of the decompilation.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Animal, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.kind = KaitaiStream.resolve_enum(HmbtnSaveImage.AnimalKind, self._io.read_u2le())
            self.unknown_2 = self._io.read_u2le()
            self.name = []
            for i in range(9):
                self.name.append(self._io.read_u2le())

            self.hearts = self._io.read_u2le()
            self.rest = self._io.read_bytes_full()


        def _fetch_instances(self):
            pass
            for i in range(len(self.name)):
                pass



    class Animals(KaitaiStruct):
        """The animal region, from RAM 0x800742EC. The record sizes and order
        come from the decompilation; E018 and E019 confirmed the first two
        chicken records, the first two cow and sheep records, and the horse.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Animals, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_chickens = []
            self.chickens = []
            for i in range(10):
                self._raw_chickens.append(self._io.read_bytes(180))
                _io__raw_chickens = KaitaiStream(BytesIO(self._raw_chickens[i]))
                self.chickens.append(HmbtnSaveImage.Animal(_io__raw_chickens, self, self._root))

            self._raw_livestock = []
            self.livestock = []
            for i in range(20):
                self._raw_livestock.append(self._io.read_bytes(184))
                _io__raw_livestock = KaitaiStream(BytesIO(self._raw_livestock[i]))
                self.livestock.append(HmbtnSaveImage.Animal(_io__raw_livestock, self, self._root))

            self.pond = self._io.read_bytes(400)
            self._raw_dog = self._io.read_bytes(240)
            _io__raw_dog = KaitaiStream(BytesIO(self._raw_dog))
            self.dog = HmbtnSaveImage.Animal(_io__raw_dog, self, self._root)
            self._raw_horse = self._io.read_bytes(240)
            _io__raw_horse = KaitaiStream(BytesIO(self._raw_horse))
            self.horse = HmbtnSaveImage.Animal(_io__raw_horse, self, self._root)
            self.unknown_18d8 = self._io.read_bytes_full()


        def _fetch_instances(self):
            pass
            for i in range(len(self.chickens)):
                pass
                self.chickens[i]._fetch_instances()

            for i in range(len(self.livestock)):
                pass
                self.livestock[i]._fetch_instances()

            self.dog._fetch_instances()
            self.horse._fetch_instances()


    class ClockAndFarm(KaitaiStruct):
        """The clock and farm region, from RAM 0x80070CC0."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.ClockAndFarm, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            pass


        def _fetch_instances(self):
            pass
            _ = self.chicken_feed
            if hasattr(self, '_m_chicken_feed'):
                pass

            _ = self.day
            if hasattr(self, '_m_day'):
                pass

            _ = self.earnings
            if hasattr(self, '_m_earnings'):
                pass

            _ = self.expenses
            if hasattr(self, '_m_expenses'):
                pass

            _ = self.fish_food
            if hasattr(self, '_m_fish_food'):
                pass

            _ = self.fodder
            if hasattr(self, '_m_fodder'):
                pass

            _ = self.lumber
            if hasattr(self, '_m_lumber'):
                pass

            _ = self.season
            if hasattr(self, '_m_season'):
                pass

            _ = self.shipped
            if hasattr(self, '_m_shipped'):
                pass
                for i in range(len(self._m_shipped)):
                    pass


            _ = self.toolbox
            if hasattr(self, '_m_toolbox'):
                pass
                for i in range(len(self._m_toolbox)):
                    pass
                    self._m_toolbox[i]._fetch_instances()


            _ = self.weekday
            if hasattr(self, '_m_weekday'):
                pass

            _ = self.year
            if hasattr(self, '_m_year'):
                pass


        @property
        def chicken_feed(self):
            """Image offset 0x23A0. Verified (E015)."""
            if hasattr(self, '_m_chicken_feed'):
                return self._m_chicken_feed

            _pos = self._io.pos()
            self._io.seek(128)
            self._m_chicken_feed = self._io.read_u2le()
            self._io.seek(_pos)
            return getattr(self, '_m_chicken_feed', None)

        @property
        def day(self):
            """Image offset 0x2354. The day of the season, counted from 0.
            Verified (E013, E015).
            """
            if hasattr(self, '_m_day'):
                return self._m_day

            _pos = self._io.pos()
            self._io.seek(52)
            self._m_day = self._io.read_u2le()
            self._io.seek(_pos)
            return getattr(self, '_m_day', None)

        @property
        def earnings(self):
            """Image offset 0x285C. This month's earnings. Verified (E015).
            The values tested fit in 2 bytes, so the size, 4 bytes, comes
            from the cheat codes and is hypothesized.
            """
            if hasattr(self, '_m_earnings'):
                return self._m_earnings

            _pos = self._io.pos()
            self._io.seek(1340)
            self._m_earnings = self._io.read_u4le()
            self._io.seek(_pos)
            return getattr(self, '_m_earnings', None)

        @property
        def expenses(self):
            """Image offset 0x2860. This month's expenses. Hypothesized (E017);
            the field may be wider than 2 bytes.
            """
            if hasattr(self, '_m_expenses'):
                return self._m_expenses

            _pos = self._io.pos()
            self._io.seek(1344)
            self._m_expenses = self._io.read_u2le()
            self._io.seek(_pos)
            return getattr(self, '_m_expenses', None)

        @property
        def fish_food(self):
            """Image offset 0x239E. Verified (E015)."""
            if hasattr(self, '_m_fish_food'):
                return self._m_fish_food

            _pos = self._io.pos()
            self._io.seek(126)
            self._m_fish_food = self._io.read_u2le()
            self._io.seek(_pos)
            return getattr(self, '_m_fish_food', None)

        @property
        def fodder(self):
            """Image offset 0x239A. Verified (E015)."""
            if hasattr(self, '_m_fodder'):
                return self._m_fodder

            _pos = self._io.pos()
            self._io.seek(122)
            self._m_fodder = self._io.read_u2le()
            self._io.seek(_pos)
            return getattr(self, '_m_fodder', None)

        @property
        def lumber(self):
            """Image offset 0x2398. Verified (E015)."""
            if hasattr(self, '_m_lumber'):
                return self._m_lumber

            _pos = self._io.pos()
            self._io.seek(120)
            self._m_lumber = self._io.read_u2le()
            self._io.seek(_pos)
            return getattr(self, '_m_lumber', None)

        @property
        def season(self):
            """Image offset 0x2352. Verified (E013, E015)."""
            if hasattr(self, '_m_season'):
                return self._m_season

            _pos = self._io.pos()
            self._io.seek(50)
            self._m_season = KaitaiStream.resolve_enum(HmbtnSaveImage.Season, self._io.read_u2le())
            self._io.seek(_pos)
            return getattr(self, '_m_season', None)

        @property
        def shipped(self):
            """Image offset 0x2824. How many of each item you shipped, in the
            order the "Amount shipped" page shows them: turnip, potato,
            cucumber, strawberry, cabbage, tomato, corn, onion, pumpkin,
            pineapple, eggplant, carrot, sweet potato, spinach, green pepper,
            egg, milk, wool, mayonnaise, cheese, and yarn. Verified (E014,
            E015); the item names come from the page's icons and are
            hypothesized.
            """
            if hasattr(self, '_m_shipped'):
                return self._m_shipped

            _pos = self._io.pos()
            self._io.seek(1284)
            self._m_shipped = []
            for i in range(21):
                self._m_shipped.append(self._io.read_u2le())

            self._io.seek(_pos)
            return getattr(self, '_m_shipped', None)

        @property
        def toolbox(self):
            """Image offset 0x2522. The toolbox's first five slots, which held the
            five farm tools. Verified for these slots (E016). How many slots
            the toolbox has is unknown.
            """
            if hasattr(self, '_m_toolbox'):
                return self._m_toolbox

            _pos = self._io.pos()
            self._io.seek(514)
            self._m_toolbox = []
            for i in range(5):
                self._m_toolbox.append(HmbtnSaveImage.StoredItem(self._io, self, self._root))

            self._io.seek(_pos)
            return getattr(self, '_m_toolbox', None)

        @property
        def weekday(self):
            """Image offset 0x2356. Verified (E013, E015)."""
            if hasattr(self, '_m_weekday'):
                return self._m_weekday

            _pos = self._io.pos()
            self._io.seek(54)
            self._m_weekday = KaitaiStream.resolve_enum(HmbtnSaveImage.Weekday, self._io.read_u2le())
            self._io.seek(_pos)
            return getattr(self, '_m_weekday', None)

        @property
        def year(self):
            """Image offset 0x2350. Counted from 0. Verified (E013, E015)."""
            if hasattr(self, '_m_year'):
                return self._m_year

            _pos = self._io.pos()
            self._io.seek(48)
            self._m_year = self._io.read_u2le()
            self._io.seek(_pos)
            return getattr(self, '_m_year', None)


    class EventFlags(KaitaiStruct):
        """The event flags, from RAM 0x8006C870: 37 words of 32 bits, one bit for
        each of the 1,184 flags. Flag n is bit (n mod 32) of word (n div 32),
        so it is bit (n mod 8) of byte (n div 8). The layout comes from the
        decompilation, and the flags below were checked against saves (E021,
        E022). Each mask instance holds one bit for each flag of its group,
        the group's first flag in bit 0. The game sets the date and weather
        flags at the start of each day, so they can disagree with an edited
        date until the next morning (E021).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.EventFlags, self).__init__(_io)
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
            """Flag 0x2B, set on a day with a dated event, in the decompilation.
            It was set on the 1st of Spring (E022). Hypothesized.
            """
            if hasattr(self, '_m_dated_event_today'):
                return self._m_dated_event_today

            self._m_dated_event_today = self.words[1] >> 11 & 1 == 1
            return getattr(self, '_m_dated_event_today', None)

        @property
        def day_mask(self):
            """Flags 0x78 to 0x95, one for each day of the season from the 1st.
            The game sets only today's. Verified for the 1st, 3rd to 5th, 11th,
            and 21st (E021, E022).
            """
            if hasattr(self, '_m_day_mask'):
                return self._m_day_mask

            self._m_day_mask = self.words[3] >> 24 & 255 | (self.words[4] & 4194303) << 8
            return getattr(self, '_m_day_mask', None)

        @property
        def first_year(self):
            """Flag 0x96, set during the first year. The game clears it when the
            year changes, not when you edit the year. Verified (E021, E022).
            """
            if hasattr(self, '_m_first_year'):
                return self._m_first_year

            self._m_first_year = self.words[4] >> 22 & 1 == 1
            return getattr(self, '_m_first_year', None)

        @property
        def girls_affection_mask(self):
            """Flags 0xE0 to 0xE4, for Karen, Ann, Elli, Mary, and Popuri. Each
            night, the game sets a girl's flag once her affection is more than
            1,500. Verified (E021, E022).
            """
            if hasattr(self, '_m_girls_affection_mask'):
                return self._m_girls_affection_mask

            self._m_girls_affection_mask = self.words[7] & 31
            return getattr(self, '_m_girls_affection_mask', None)

        @property
        def season_mask(self):
            """Flags 0x17 to 0x1A, one for each season from Spring. The game sets
            only this season's. Verified for Spring, Fall, and Winter (E021,
            E022).
            """
            if hasattr(self, '_m_season_mask'):
                return self._m_season_mask

            self._m_season_mask = self.words[0] >> 23 & 15
            return getattr(self, '_m_season_mask', None)

        @property
        def single(self):
            """Flag 0x1B, set while the player isn't married, in the
            decompilation. Set in every save seen. Hypothesized.
            """
            if hasattr(self, '_m_single'):
                return self._m_single

            self._m_single = self.words[0] >> 27 & 1 == 1
            return getattr(self, '_m_single', None)

        @property
        def weather_mask(self):
            """Flags 0x12 to 0x16, one for each kind of weather: sunny, rain, and,
            in the decompilation, snow, storm, and blizzard. The game sets only
            the flag of today's weather value, at image offset 0x6088. Verified
            for values 0 and 1 (E021); their names are hypothesized.
            """
            if hasattr(self, '_m_weather_mask'):
                return self._m_weather_mask

            self._m_weather_mask = self.words[0] >> 18 & 31
            return getattr(self, '_m_weather_mask', None)

        @property
        def weekday_mask(self):
            """Flags 0x0B to 0x11, one for each weekday from Sunday. The game sets
            only today's. Verified for Sunday, Tuesday, Wednesday, Thursday, and
            Saturday (E021, E022).
            """
            if hasattr(self, '_m_weekday_mask'):
                return self._m_weekday_mask

            self._m_weekday_mask = self.words[0] >> 11 & 127
            return getattr(self, '_m_weekday_mask', None)


    class HarvestSprite(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.HarvestSprite, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.unknown_0 = self._io.read_bytes(22)
            self.hearts = self._io.read_u1()
            self.rest = self._io.read_bytes_full()


        def _fetch_instances(self):
            pass


    class Player(KaitaiStruct):
        """The player region, from RAM 0x80071A00."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Player, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            pass


        def _fetch_instances(self):
            pass
            _ = self.medals
            if hasattr(self, '_m_medals'):
                pass

            _ = self.money
            if hasattr(self, '_m_money'):
                pass

            _ = self.position
            if hasattr(self, '_m_position'):
                pass
                for i in range(len(self._m_position)):
                    pass


            _ = self.tool_skill
            if hasattr(self, '_m_tool_skill'):
                pass
                for i in range(len(self._m_tool_skill)):
                    pass



        @property
        def medals(self):
            """Image offset 0x30C0. The horse race shows the value. Verified
            (E020). The values tested fit in 2 bytes, so the size, 4 bytes,
            comes from the cheat codes and is hypothesized.
            """
            if hasattr(self, '_m_medals'):
                return self._m_medals

            _pos = self._io.pos()
            self._io.seek(96)
            self._m_medals = self._io.read_u4le()
            self._io.seek(_pos)
            return getattr(self, '_m_medals', None)

        @property
        def money(self):
            """Image offset 0x30BC. The farm status screen shows at most
            9,999,999. Verified (E009, E015).
            """
            if hasattr(self, '_m_money'):
                return self._m_money

            _pos = self._io.pos()
            self._io.seek(92)
            self._m_money = self._io.read_u4le()
            self._io.seek(_pos)
            return getattr(self, '_m_money', None)

        @property
        def position(self):
            """Image offset 0x3160. The farmer's X, height, and Z. Verified in
            live RAM (E010, E011); every save seen holds the position after
            loading, so its meaning in the save is hypothesized.
            """
            if hasattr(self, '_m_position'):
                return self._m_position

            _pos = self._io.pos()
            self._io.seek(256)
            self._m_position = []
            for i in range(3):
                self._m_position.append(self._io.read_s4le())

            self._io.seek(_pos)
            return getattr(self, '_m_position', None)

        @property
        def tool_skill(self):
            """Image offset 0x30A0. Each tool's skill, in tool_kind order: the
            "Level" page shows 6,000 as 100%. Verified (E015).
            """
            if hasattr(self, '_m_tool_skill'):
                return self._m_tool_skill

            _pos = self._io.pos()
            self._io.seek(64)
            self._m_tool_skill = []
            for i in range(5):
                self._m_tool_skill.append(self._io.read_u2le())

            self._io.seek(_pos)
            return getattr(self, '_m_tool_skill', None)


    class StoredItem(KaitaiStruct):
        """One stored item, as the toolbox keeps it. The decompilation uses the
        same 6-byte record for the rucksack, boxes, and fridge.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.StoredItem, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.item_id = self._io.read_u2le()
            self.unknown_2 = self._io.read_bytes(4)


        def _fetch_instances(self):
            pass

        @property
        def is_farm_tool(self):
            if hasattr(self, '_m_is_farm_tool'):
                return self._m_is_farm_tool

            self._m_is_farm_tool =  ((self.item_id >= 1) and (self.item_id <= 25)) 
            return getattr(self, '_m_is_farm_tool', None)

        @property
        def tool_kind(self):
            """Verified (E016)."""
            if hasattr(self, '_m_tool_kind'):
                return self._m_tool_kind

            if self.is_farm_tool:
                pass
                self._m_tool_kind = KaitaiStream.resolve_enum(HmbtnSaveImage.ToolKind, (self.item_id - 1) // 5)

            return getattr(self, '_m_tool_kind', None)

        @property
        def tool_tier(self):
            """The upgrade level. Verified (E016)."""
            if hasattr(self, '_m_tool_tier'):
                return self._m_tool_tier

            if self.is_farm_tool:
                pass
                self._m_tool_tier = KaitaiStream.resolve_enum(HmbtnSaveImage.ToolTier, (self.item_id - 1) % 5)

            return getattr(self, '_m_tool_tier', None)


    class Villager(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Villager, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.birthday = []
            for i in range(2):
                self.birthday.append(self._io.read_u2le())

            self.friendship = self._io.read_u2le()
            self.affection = self._io.read_u2le()
            self.unknown_8 = self._io.read_bytes(6)


        def _fetch_instances(self):
            pass
            for i in range(len(self.birthday)):
                pass




