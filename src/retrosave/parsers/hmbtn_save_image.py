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

        self.pad_213a = self._io.read_bytes(2)
        self.estate_run_16 = []
        for i in range(10):
            self.estate_run_16.append(HmbtnSaveImage.EstateRecord(self._io, self, self._root))

        self.stamps = []
        for i in range(2):
            self.stamps.append(HmbtnSaveImage.EstateRecord(self._io, self, self._root))

        self.state_head = HmbtnSaveImage.StateHead(self._io, self, self._root)
        self.table_pointers = HmbtnSaveImage.TablePointers(self._io, self, self._root)
        self._raw_event_flags = self._io.read_bytes(148)
        _io__raw_event_flags = KaitaiStream(BytesIO(self._raw_event_flags))
        self.event_flags = HmbtnSaveImage.EventFlags(_io__raw_event_flags, self, self._root)
        self._raw_clock_and_farm = self._io.read_bytes(3392)
        _io__raw_clock_and_farm = KaitaiStream(BytesIO(self._raw_clock_and_farm))
        self.clock_and_farm = HmbtnSaveImage.ClockAndFarm(_io__raw_clock_and_farm, self, self._root)
        self._raw_player = self._io.read_bytes(1020)
        _io__raw_player = KaitaiStream(BytesIO(self._raw_player))
        self.player = HmbtnSaveImage.Player(_io__raw_player, self, self._root)
        self.field_tiles = []
        for i in range(1125):
            self.field_tiles.append(HmbtnSaveImage.FieldTile(self._io, self, self._root))

        self.greenhouse_tiles = []
        for i in range(49):
            self.greenhouse_tiles.append(HmbtnSaveImage.FieldTile(self._io, self, self._root))

        self.requests = HmbtnSaveImage.Requests(self._io, self, self._root)
        self.runs = HmbtnSaveImage.Runs(self._io, self, self._root)
        self._raw_harvest_sprites = []
        self.harvest_sprites = []
        for i in range(7):
            self._raw_harvest_sprites.append(self._io.read_bytes(248))
            _io__raw_harvest_sprites = KaitaiStream(BytesIO(self._raw_harvest_sprites[i]))
            self.harvest_sprites.append(HmbtnSaveImage.Helper(_io__raw_harvest_sprites, self, self._root))

        self.world = HmbtnSaveImage.World(self._io, self, self._root)
        self.pad_60d4 = self._io.read_bytes(300)
        self.days = HmbtnSaveImage.DayCounts(self._io, self, self._root)
        self.sky_tint = HmbtnSaveImage.SkyTint(self._io, self, self._root)
        self.family = HmbtnSaveImage.Family(self._io, self, self._root)
        self.ending = HmbtnSaveImage.Ending(self._io, self, self._root)
        self.padding = self._io.read_bytes(6412)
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
        """The 0xAC-byte head that every animal, harvest sprite, and farm action
        record starts with, the decompilation's actor record. Its fields keep
        the status that most records give them: kind, name, and hearts were
        confirmed on chickens, cows, sheep, and the horse (E018, E019), and
        hearts on the dog and the harvest sprites (E015).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Actor, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.kind = KaitaiStream.resolve_enum(HmbtnSaveImage.AnimalKind, self._io.read_u2le())
            self.target_index = self._io.read_u2le()
            self.name = []
            for i in range(9):
                self.name.append(self._io.read_u2le())

            self.hearts = self._io.read_u2le()
            self.wait_timer = self._io.read_s2le()
            self.birthday = HmbtnSaveImage.Date(self._io, self, self._root)
            self.facing = self._io.read_u2le()
            self.action = self._io.read_u2le()
            self.task_no = self._io.read_s2le()
            self.task_id = self._io.read_s2le()
            self.task_time = self._io.read_s2le()
            self.interrupt_time = self._io.read_s2le()
            self.place = HmbtnSaveImage.Place(self._io, self, self._root)
            self.unused_32 = self._io.read_u2le()
            self.flags = self._io.read_u4le()
            self.position = HmbtnSaveImage.Vector(self._io, self, self._root)
            self.speed = HmbtnSaveImage.Vector(self._io, self, self._root)
            self.destination = HmbtnSaveImage.Vector(self._io, self, self._root)
            self.target = HmbtnSaveImage.Vector(self._io, self, self._root)
            self.sprite = self._io.read_bytes(48)
            self.cue = HmbtnSaveImage.Cue(self._io, self, self._root)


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
        """The animal region, from RAM 0x800742EC, in the order of the
        decompilation's animal type. E018 and E019 confirmed the first two
        chicken records, the first two cow and sheep records, and the horse.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Animals, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.chickens = []
            for i in range(10):
                self.chickens.append(HmbtnSaveImage.Chicken(self._io, self, self._root))

            self.livestock = []
            for i in range(20):
                self.livestock.append(HmbtnSaveImage.Livestock(self._io, self, self._root))

            self.pond = HmbtnSaveImage.Pond(self._io, self, self._root)
            self.pad_16f6 = self._io.read_bytes(2)
            self.dog = HmbtnSaveImage.Pet(self._io, self, self._root)
            self.horse = HmbtnSaveImage.Pet(self._io, self, self._root)
            self.field_actions = []
            for i in range(6):
                self.field_actions.append(HmbtnSaveImage.FieldAction(self._io, self, self._root))

            self.extra_chickens = []
            for i in range(3):
                self.extra_chickens.append(HmbtnSaveImage.Chicken(self._io, self, self._root))

            self.mode_slots = []
            for i in range(4):
                self.mode_slots.append(HmbtnSaveImage.ModeSlot(self._io, self, self._root))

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
                self.extra_chickens[i]._fetch_instances()

            for i in range(len(self.mode_slots)):
                pass
                self.mode_slots[i]._fetch_instances()

            for i in range(len(self.move_speeds)):
                pass



    class Basket(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Basket, self).__init__(_io)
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



    class Chicken(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Chicken, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(172)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveImage.Actor(_io__raw_actor, self, self._root)
            self.grazing_time = self._io.read_u2le()
            self.days_sick = self._io.read_u2le()
            self.pregnancy = self._io.read_u2le()
            self.unused_b2 = self._io.read_s2le()


        def _fetch_instances(self):
            pass
            self.actor._fetch_instances()


    class Clock(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Clock, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.year = self._io.read_u2le()
            self.season = KaitaiStream.resolve_enum(HmbtnSaveImage.Season, self._io.read_u2le())
            self.day = self._io.read_u2le()
            self.weekday = KaitaiStream.resolve_enum(HmbtnSaveImage.Weekday, self._io.read_u2le())
            self.hour = self._io.read_s2le()
            self.minute = self._io.read_s2le()
            self.elapsed_hours = self._io.read_s2le()
            self.elapsed_minutes = self._io.read_u2le()
            self.unused_10 = self._io.read_s2le()
            self.minute_of_day = self._io.read_s2le()


        def _fetch_instances(self):
            pass


    class ClockAndFarm(KaitaiStruct):
        """The clock and farm region, from RAM 0x80070CC0: the decompilation's
        saved progress.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.ClockAndFarm, self).__init__(_io)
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

            self.clock = HmbtnSaveImage.Clock(self._io, self, self._root)
            self.estate = HmbtnSaveImage.Estate(self._io, self, self._root)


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
            super(HmbtnSaveImage.Cue, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.id = self._io.read_s2le()
            self.phase = self._io.read_s2le()


        def _fetch_instances(self):
            pass


    class Date(KaitaiStruct):
        """A date, in the clock's order."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Date, self).__init__(_io)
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


    class DayCounts(KaitaiStruct):
        """Day counters, in the decompilation. 0xFF stops a counter."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.DayCounts, self).__init__(_io)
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
        """The ending, in the decompilation."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Ending, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.route = self._io.read_u2le()
            self.offers = []
            for i in range(9):
                self.offers.append(self._io.read_u1())

            self.pad_b = self._io.read_bytes(1)
            self.track_stages = []
            for i in range(10):
                self.track_stages.append(self._io.read_u1())

            self.track_9_visits = []
            for i in range(2):
                self.track_9_visits.append(self._io.read_u1())



        def _fetch_instances(self):
            pass
            for i in range(len(self.offers)):
                pass

            for i in range(len(self.track_stages)):
                pass

            for i in range(len(self.track_9_visits)):
                pass



    class Estate(KaitaiStruct):
        """The farm itself, 0xCFC bytes, in the decompilation: its buildings,
        stock, stores, shipments, books, messages, and recipes. Offsets count
        from image offset 0x2364.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Estate, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.utensils = self._io.read_u1()
            self.discard_count = self._io.read_u1()
            self.house_level = self._io.read_u2le()
            self.barn_level = self._io.read_u2le()
            self.coop_level = self._io.read_u2le()
            self.greenhouse_level = self._io.read_u2le()
            self.pending_request = self._io.read_u2le()
            self.stamp_timer = self._io.read_s2le()
            self.order_timer = self._io.read_s2le()
            self.shipment_total = self._io.read_s2le()
            self.lumber_deliveries = self._io.read_s2le()
            self.farm_name = []
            for i in range(9):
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
                self.icebox.append(HmbtnSaveImage.StoredItem(self._io, self, self._root))

            self.toolbox = []
            for i in range(64):
                self.toolbox.append(HmbtnSaveImage.StoredItem(self._io, self, self._root))

            self.cabinet = []
            for i in range(64):
                self.cabinet.append(HmbtnSaveImage.StoredItem(self._io, self, self._root))

            self.pad_4be = self._io.read_bytes(2)
            self.shipped = []
            for i in range(21):
                self.shipped.append(self._io.read_u2le())

            self.shipped_more = []
            for i in range(4):
                self.shipped_more.append(self._io.read_u2le())

            self.pad_4f2 = self._io.read_bytes(2)
            self.shipped_value = self._io.read_s4le()
            self.earnings = self._io.read_u4le()
            self.expenses = self._io.read_u4le()
            self.past_ledgers = []
            for i in range(3):
                self.past_ledgers.append(HmbtnSaveImage.Ledger(self._io, self, self._root))

            self.message_queues = []
            for i in range(40):
                self.message_queues.append(HmbtnSaveImage.Message(self._io, self, self._root))

            self.power_berries = self._io.read_s2le()
            self.event_bits = self._io.read_u2le()
            self.basket = HmbtnSaveImage.Basket(self._io, self, self._root)
            self.barn_feed_bins = []
            for i in range(22):
                self.barn_feed_bins.append(self._io.read_u1())

            self.coop_feed_bins = []
            for i in range(10):
                self.coop_feed_bins.append(self._io.read_u1())

            self.recipes = []
            for i in range(80):
                self.recipes.append(HmbtnSaveImage.Recipe(self._io, self, self._root))

            self.status_flags = self._io.read_u4le()
            self.rucksack_timer = self._io.read_s2le()
            self.carpenter_order = self._io.read_s2le()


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

            for i in range(len(self.shipped_more)):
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
        """One record of an estate run, 0x18 bytes, in the decompilation: an
        item placed in a map.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.EstateRecord, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.location = self._io.read_s2le()
            self.item_id = self._io.read_u2le()
            self.record_flags = self._io.read_u2le()
            self.unknown_6 = self._io.read_u2le()
            self.position = HmbtnSaveImage.Vector(self._io, self, self._root)


        def _fetch_instances(self):
            pass
            self.position._fetch_instances()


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


    class Family(KaitaiStruct):
        """The player's family, in the decompilation."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Family, self).__init__(_io)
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
            for i in range(9):
                self.child_name.append(self._io.read_u2le())

            self.selection = HmbtnSaveImage.Date(self._io, self, self._root)
            self.pad_32 = self._io.read_bytes(2)


        def _fetch_instances(self):
            pass
            for i in range(len(self.child_name)):
                pass

            self.selection._fetch_instances()


    class FieldAction(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.FieldAction, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(172)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveImage.Actor(_io__raw_actor, self, self._root)
            self.countdown = self._io.read_s2le()
            self.pad_ae = self._io.read_bytes(2)


        def _fetch_instances(self):
            pass
            self.actor._fetch_instances()


    class FieldTile(KaitaiStruct):
        """One 8-byte tile of the field or the greenhouse, in the decompilation."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.FieldTile, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.value = self._io.read_u2le()
            self.ground = self._io.read_u2le()
            self.kind = self._io.read_u1()
            self.unused_5 = self._io.read_u1()
            self.growth_flags = self._io.read_u2le()


        def _fetch_instances(self):
            pass


    class Fish(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Fish, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.item = self._io.read_u2le()
            self.days = self._io.read_u2le()


        def _fetch_instances(self):
            pass


    class Helper(KaitaiStruct):
        """A harvest sprite."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Helper, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(172)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveImage.Actor(_io__raw_actor, self, self._root)
            self.number = self._io.read_u2le()
            self.harvest_skill = self._io.read_u2le()
            self.water_skill = self._io.read_u2le()
            self.animal_skill = self._io.read_u2le()
            self.job_days = self._io.read_u2le()
            self.item = self._io.read_u2le()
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
            super(HmbtnSaveImage.Ledger, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.earnings = self._io.read_s4le()
            self.expenses = self._io.read_s4le()


        def _fetch_instances(self):
            pass


    class Livestock(KaitaiStruct):
        """A cow or a sheep."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Livestock, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(172)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveImage.Actor(_io__raw_actor, self, self._root)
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
        """A queued message, in the decompilation."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Message, self).__init__(_io)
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
            super(HmbtnSaveImage.ModeSlot, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.value = self._io.read_s2le()
            self.animal = self._io.read_s2le()


        def _fetch_instances(self):
            pass


    class Pet(KaitaiStruct):
        """The dog or the horse."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Pet, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self._raw_actor = self._io.read_bytes(172)
            _io__raw_actor = KaitaiStream(BytesIO(self._raw_actor))
            self.actor = HmbtnSaveImage.Actor(_io__raw_actor, self, self._root)
            self.training = self._io.read_s2le()
            self.pad_ae = self._io.read_bytes(50)
            self.sprite_places = self._io.read_bytes(16)


        def _fetch_instances(self):
            pass
            self.actor._fetch_instances()


    class Place(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Place, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.map = self._io.read_s2le()
            self.area = self._io.read_s2le()


        def _fetch_instances(self):
            pass


    class Player(KaitaiStruct):
        """The player region, from RAM 0x80071A00, the decompilation's player
        record. Offsets count from image offset 0x3060.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Player, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.name = []
            for i in range(9):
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
            self.day_counts = []
            for i in range(6):
                self.day_counts.append(self._io.read_s2le())

            self.sound_sequence = self._io.read_bytes(2)
            self.birthday = []
            for i in range(2):
                self.birthday.append(self._io.read_s2le())

            self.pad_82 = self._io.read_bytes(2)
            self.held = []
            for i in range(2):
                self.held.append(HmbtnSaveImage.StoredItem(self._io, self, self._root))

            self.tools = []
            for i in range(8):
                self.tools.append(HmbtnSaveImage.StoredItem(self._io, self, self._root))

            self.items = []
            for i in range(8):
                self.items.append(HmbtnSaveImage.StoredItem(self._io, self, self._root))

            self.shown = HmbtnSaveImage.StoredItem(self._io, self, self._root)
            self.pad_f6 = self._io.read_bytes(6)
            self.place = HmbtnSaveImage.Place(self._io, self, self._root)
            self.position = HmbtnSaveImage.Vector(self._io, self, self._root)
            self.velocity = []
            for i in range(3):
                self.velocity.append(self._io.read_s4le())

            self.pad_11c = self._io.read_bytes(4)
            self.trail = []
            for i in range(10):
                self.trail.append(HmbtnSaveImage.Vector(self._io, self, self._root))

            self.slow_trail = []
            for i in range(10):
                self.slow_trail.append(HmbtnSaveImage.Vector(self._io, self, self._root))

            self.second_sprite = self._io.read_bytes(48)
            self.sprite = self._io.read_bytes(48)
            self.wedding = HmbtnSaveImage.Wedding(self._io, self, self._root)
            self.cue = HmbtnSaveImage.Cue(self._io, self, self._root)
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

            for i in range(len(self.day_counts)):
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
        """The pond, in the decompilation."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Pond, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.fish = []
            for i in range(99):
                self.fish.append(HmbtnSaveImage.Fish(self._io, self, self._root))

            self.fed = self._io.read_u2le()


        def _fetch_instances(self):
            pass
            for i in range(len(self.fish)):
                pass
                self.fish[i]._fetch_instances()



    class Recipe(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Recipe, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.id = self._io.read_u2le()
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
            super(HmbtnSaveImage.Request, self).__init__(_io)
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
        """The pending requests, in the decompilation."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Requests, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.state = self._io.read_u4le()
            self.items = []
            for i in range(5):
                self.items.append(HmbtnSaveImage.Request(self._io, self, self._root))



        def _fetch_instances(self):
            pass
            for i in range(len(self.items)):
                pass
                self.items[i]._fetch_instances()



    class Runs(KaitaiStruct):
        """The estate's 19 record runs: a RAM address and a count for each. Every
        save seen held the same table, and entries 16 and 18 point to the
        records copied at image offsets 0x213C and 0x222C (E023).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Runs, self).__init__(_io)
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



    class Settings(KaitaiStruct):
        """The options menu's settings, in the decompilation."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Settings, self).__init__(_io)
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
        """The sky's tint, which moves toward a target color in steps, from the
        weather's table, in the decompilation.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.SkyTint, self).__init__(_io)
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
        """The first 0x18 bytes of the game's state, in the decompilation."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.StateHead, self).__init__(_io)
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
        """One stored item, 6 bytes. The decompilation uses this record for the
        toolbox, the icebox, the cabinet, and the player's rucksack and hands.
        E016 confirmed its item ID in the toolbox; the other records are
        hypothesized, so the item ID is too.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.StoredItem, self).__init__(_io)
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


    class TablePointers(KaitaiStruct):
        """The RAM addresses of six of the game's tables, in the decompilation.
        They were the same in every save seen (E023).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.TablePointers, self).__init__(_io)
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
        """A position or a speed, 16 bytes."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Vector, self).__init__(_io)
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
        """One villager's 14-byte record, which the save code builds from the
        villager's live record.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Villager, self).__init__(_io)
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
        """A wedding, 12 bytes."""
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.Wedding, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.date = HmbtnSaveImage.Date(self._io, self, self._root)
            self.groom = self._io.read_s2le()
            self.bride = self._io.read_s2le()


        def _fetch_instances(self):
            pass
            self.date._fetch_instances()


    class World(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSaveImage.World, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.weather = self._io.read_s2le()
            self.weather_tomorrow = self._io.read_s2le()
            self.options = HmbtnSaveImage.Settings(self._io, self, self._root)
            self.rival_weddings = []
            for i in range(5):
                self.rival_weddings.append(HmbtnSaveImage.Wedding(self._io, self, self._root))



        def _fetch_instances(self):
            pass
            self.options._fetch_instances()
            for i in range(len(self.rival_weddings)):
                pass
                self.rival_weddings[i]._fetch_instances()




