# This is a generated file! Please edit source .ksy file and use kaitai-struct-compiler to rebuild
# type: ignore

import kaitaistruct
from kaitaistruct import KaitaiStruct, KaitaiStream, BytesIO


if getattr(kaitaistruct, 'API_VERSION', (0, 9)) < (0, 11):
    raise Exception("Incompatible Kaitai Struct Python API: 0.11 or later is required, but you have %s" % (kaitaistruct.__version__))

class SuikodenIiSave(KaitaiStruct):
    """One Suikoden II save, as extract-save writes it: the save's two memory
    card blocks, 16,384 bytes, from the North American release. It has no
    checksum and no second copy (E004).
    
    From 0x280 to 0x21CF, the save is a copy of RAM from 0x800690AE (E003).
    
    Statuses and evidence are in save-layout.md, next to this spec.
    
    .. seealso::
       Source - https://gamefaqs.gamespot.com/ps/198844-suikoden-ii/faqs/7234
    """
    def __init__(self, _io, _parent=None, _root=None):
        super(SuikodenIiSave, self).__init__(_io)
        self._parent = _parent
        self._root = _root or self
        self._read()

    def _read(self):
        self.title_frame = self._io.read_bytes(128)
        self.icons = self._io.read_bytes(384)
        self.menu_name = []
        for i in range(9):
            self.menu_name.append(self._io.read_u1())

        self.menu_level = self._io.read_u1()
        self.menu_zone = self._io.read_u1()
        self.menu_area = self._io.read_u1()
        self.menu_party = []
        for i in range(6):
            self.menu_party.append(self._io.read_u1())

        self.menu_convoy = []
        for i in range(2):
            self.menu_convoy.append(self._io.read_u1())

        self.unused_214 = self._io.read_bytes(2)
        self.menu_hours = self._io.read_u2le()
        self.menu_minutes = self._io.read_u2le()
        self.menu_seconds = self._io.read_u2le()
        self.menu_mcdohl_name = []
        for i in range(9):
            self.menu_mcdohl_name.append(self._io.read_u1())

        self.leftover_225 = self._io.read_bytes(91)
        self.unused_280 = self._io.read_bytes(26)
        self.war_units = []
        for i in range(44):
            self.war_units.append(self._io.read_s1())

        self.character_flags = []
        for i in range(128):
            self.character_flags.append(self._io.read_u2le())

        self.character_data = []
        for i in range(85):
            self.character_data.append(SuikodenIiSave.CharacterData(self._io, self, self._root))

        self.friendship = []
        for i in range(128):
            self.friendship.append(self._io.read_s1())

        self.unused_a40 = self._io.read_bytes(36)
        self.characters = []
        for i in range(83):
            self.characters.append(SuikodenIiSave.CharacterRecord(self._io, self, self._root))

        self.unused_1610 = self._io.read_bytes(38)
        self.party_locks = self._io.read_u1()
        self.party = []
        for i in range(6):
            self.party.append(self._io.read_u1())

        self.convoy = []
        for i in range(2):
            self.convoy.append(self._io.read_u1())

        self.unused_163f = self._io.read_bytes(3)
        self.party_pointers = []
        for i in range(8):
            self.party_pointers.append(self._io.read_u4le())

        self.ailments = []
        for i in range(6):
            self.ailments.append(self._io.read_u1())

        self.poison_steps = []
        for i in range(6):
            self.poison_steps.append(self._io.read_u2le())

        self.healing_seconds = []
        for i in range(6):
            self.healing_seconds.append(self._io.read_u2le())

        self.bag = []
        for i in range(30):
            self.bag.append(SuikodenIiSave.Item(self._io, self, self._root))

        self.special_items = []
        for i in range(10):
            self.special_items.append(self._io.read_u1())

        self.unused_16c6 = self._io.read_bytes(4)
        self.money = self._io.read_u4le()
        self.event_number = self._io.read_u1()
        self.unused_16cf = self._io.read_u1()
        self.event_start = self._io.read_u2le()
        self.event_check = self._io.read_u2le()
        self.item_shops = []
        for i in range(33):
            self.item_shops.append(SuikodenIiSave.RareFinds(self._io, self, self._root))

        self.armor_shops = []
        for i in range(14):
            self.armor_shops.append(SuikodenIiSave.RareFinds(self._io, self, self._root))

        self.rune_shops = []
        for i in range(17):
            self.rune_shops.append(SuikodenIiSave.RareFinds(self._io, self, self._root))

        self.trading_posts = []
        for i in range(14):
            self.trading_posts.append(SuikodenIiSave.TradingPost(self._io, self, self._root))

        self.rumors = []
        for i in range(19):
            self.rumors.append(SuikodenIiSave.Rumor(self._io, self, self._root))

        self.restart_music = self._io.read_u1()
        self.unused_1a0d = self._io.read_bytes(5)
        self.hero_name = []
        for i in range(9):
            self.hero_name.append(self._io.read_u1())

        self.other_name = []
        for i in range(9):
            self.other_name.append(self._io.read_u1())

        self.long_names = []
        for i in range(6):
            self.long_names.append(SuikodenIiSave.LongName(self._io, self, self._root))

        self.mcdohl_name = []
        for i in range(9):
            self.mcdohl_name.append(self._io.read_u1())

        self.castle_name = []
        for i in range(9):
            self.castle_name.append(self._io.read_u1())

        self.old_castle_name = []
        for i in range(9):
            self.old_castle_name.append(self._io.read_u1())

        self.army_name = []
        for i in range(9):
            self.army_name.append(self._io.read_u1())

        self.unused_1aba = self._io.read_u1()
        self.saved_party = []
        for i in range(8):
            self.saved_party.append(self._io.read_u1())

        self.unused_1ac3 = self._io.read_bytes(3)
        self.message_number = self._io.read_u4le()
        self.castle_level = self._io.read_u1()
        self.unused_1acb = self._io.read_u1()
        self.people_minute = self._io.read_u1()
        self.unused_1acd = self._io.read_u1()
        self.people_hour = self._io.read_u2le()
        self.people_places = []
        for i in range(29):
            self.people_places.append(self._io.read_u1())

        self.unused_1aed = self._io.read_u1()
        self.farm_shown = []
        for i in range(4):
            self.farm_shown.append(self._io.read_u1())

        self.unused_1af2 = self._io.read_bytes(18)
        self.letters_hour = self._io.read_u2le()
        self.letters_minute = self._io.read_u2le()
        self.unused_1b08 = self._io.read_bytes(4)
        self.investigations = []
        for i in range(61):
            self.investigations.append(self._io.read_u1())

        self.unused_1b49 = self._io.read_bytes(4)
        self.case_character = self._io.read_u1()
        self.unused_1b4e = self._io.read_u1()
        self.storehouse = []
        for i in range(60):
            self.storehouse.append(SuikodenIiSave.Item(self._io, self, self._root))

        self.bath_items = []
        for i in range(8):
            self.bath_items.append(SuikodenIiSave.Item(self._io, self, self._root))

        self.other_items = []
        for i in range(8):
            self.other_items.append(SuikodenIiSave.Item(self._io, self, self._root))

        self.unused_1be7 = self._io.read_u1()
        self.bath_style = self._io.read_u2le()
        self.bath_count = self._io.read_u2le()
        self.restaurant_menu = []
        for i in range(7):
            self.restaurant_menu.append(self._io.read_u1())

        self.unused_1bf3 = self._io.read_u1()
        self.restaurant_hour = self._io.read_u2le()
        self.restaurant_minute = self._io.read_u2le()
        self.recipes = []
        for i in range(5):
            self.recipes.append(self._io.read_u1())

        self.ingredients = []
        for i in range(12):
            self.ingredients.append(self._io.read_u1())

        self.unused_1c09 = self._io.read_u1()
        self.books = self._io.read_u2le()
        self.statue_plans = []
        for i in range(2):
            self.statue_plans.append(self._io.read_u1())

        self.statue_parts = self._io.read_u1()
        self.statue_built = self._io.read_u1()
        self.zone = self._io.read_u1()
        self.escape_zone = self._io.read_u1()
        self.area = self._io.read_u1()
        self.escape_area = self._io.read_u1()
        self.unused_1c14 = self._io.read_bytes(2)
        self.screen = self._io.read_u1()
        self.escape_screen = self._io.read_u1()
        self.position_x = self._io.read_u2le()
        self.position_y = self._io.read_u2le()
        self.area_slot = self._io.read_u1()
        self.unused_1c1d = self._io.read_bytes(1)
        self.escape_blocked = self._io.read_u2le()
        self.escape_x = self._io.read_u2le()
        self.escape_y = self._io.read_u2le()
        self.hours = self._io.read_u2le()
        self.minutes = self._io.read_u2le()
        self.seconds = self._io.read_u2le()
        self.message_speed = self._io.read_u1()
        self.window_frame = self._io.read_u1()
        self.unused_1c2c = self._io.read_bytes(1)
        self.window_color = self._io.read_u1()
        self.window_opaque = self._io.read_u1()
        self.sound_set = self._io.read_u1()
        self.mono = self._io.read_u1()
        self.music_volume = self._io.read_u1()
        self.effect_volume = self._io.read_u1()
        self.card_slot = self._io.read_u1()
        self.unused_1c34 = self._io.read_bytes(1)
        self.file_index = self._io.read_u1()
        self.unused_1c36 = self._io.read_bytes(2)
        self.music = self._io.read_u1()
        self.unused_1c39 = self._io.read_u1()
        self.average_prices = []
        for i in range(52):
            self.average_prices.append(self._io.read_u2le())

        self.trade_prices = []
        for i in range(336):
            self.trade_prices.append(self._io.read_u2le())

        self.timers = []
        for i in range(20):
            self.timers.append(SuikodenIiSave.Timer(self._io, self, self._root))

        self.imported_recruits = self._io.read_u1()
        self.escapes = self._io.read_u1()
        self.unused_1f94 = self._io.read_bytes(2)
        self.saved_money = self._io.read_u4le()
        self.star_tenman = self._io.read_u1()
        self.star_tentai = self._io.read_u1()
        self.seasonings = self._io.read_u1()
        self.seeds_found = self._io.read_u1()
        self.unused_1f9e = self._io.read_bytes(4)
        self.enemy_hp = self._io.read_s2le()
        self.loaded_hours = self._io.read_u2le()
        self.loaded_minutes = self._io.read_u2le()
        self.letters_sent = []
        for i in range(32):
            self.letters_sent.append(self._io.read_u1())

        self.fish_records = []
        for i in range(8):
            self.fish_records.append(SuikodenIiSave.FishRecord(self._io, self, self._root))

        self.mole_record = self._io.read_s2le()
        self.mole_prizes = self._io.read_u2le()
        self.unused_1fdc = self._io.read_bytes(7)
        self.recruitment = []
        for i in range(122):
            self.recruitment.append(self._io.read_u1())

        self.unused_205d = self._io.read_bytes(5)
        self.town_flags = self._io.read_bytes(48)
        self.unused_2092 = self._io.read_bytes(23)
        self.event_flags = self._io.read_bytes(256)
        self.unused_21a9 = self._io.read_bytes(8)
        self.chest_flags = self._io.read_bytes(27)
        self.unused_21cc = self._io.read_bytes(4)
        self.leftover_21d0 = self._io.read_bytes(7728)


    def _fetch_instances(self):
        pass
        for i in range(len(self.menu_name)):
            pass

        for i in range(len(self.menu_party)):
            pass

        for i in range(len(self.menu_convoy)):
            pass

        for i in range(len(self.menu_mcdohl_name)):
            pass

        for i in range(len(self.war_units)):
            pass

        for i in range(len(self.character_flags)):
            pass

        for i in range(len(self.character_data)):
            pass
            self.character_data[i]._fetch_instances()

        for i in range(len(self.friendship)):
            pass

        for i in range(len(self.characters)):
            pass
            self.characters[i]._fetch_instances()

        for i in range(len(self.party)):
            pass

        for i in range(len(self.convoy)):
            pass

        for i in range(len(self.party_pointers)):
            pass

        for i in range(len(self.ailments)):
            pass

        for i in range(len(self.poison_steps)):
            pass

        for i in range(len(self.healing_seconds)):
            pass

        for i in range(len(self.bag)):
            pass
            self.bag[i]._fetch_instances()

        for i in range(len(self.special_items)):
            pass

        for i in range(len(self.item_shops)):
            pass
            self.item_shops[i]._fetch_instances()

        for i in range(len(self.armor_shops)):
            pass
            self.armor_shops[i]._fetch_instances()

        for i in range(len(self.rune_shops)):
            pass
            self.rune_shops[i]._fetch_instances()

        for i in range(len(self.trading_posts)):
            pass
            self.trading_posts[i]._fetch_instances()

        for i in range(len(self.rumors)):
            pass
            self.rumors[i]._fetch_instances()

        for i in range(len(self.hero_name)):
            pass

        for i in range(len(self.other_name)):
            pass

        for i in range(len(self.long_names)):
            pass
            self.long_names[i]._fetch_instances()

        for i in range(len(self.mcdohl_name)):
            pass

        for i in range(len(self.castle_name)):
            pass

        for i in range(len(self.old_castle_name)):
            pass

        for i in range(len(self.army_name)):
            pass

        for i in range(len(self.saved_party)):
            pass

        for i in range(len(self.people_places)):
            pass

        for i in range(len(self.farm_shown)):
            pass

        for i in range(len(self.investigations)):
            pass

        for i in range(len(self.storehouse)):
            pass
            self.storehouse[i]._fetch_instances()

        for i in range(len(self.bath_items)):
            pass
            self.bath_items[i]._fetch_instances()

        for i in range(len(self.other_items)):
            pass
            self.other_items[i]._fetch_instances()

        for i in range(len(self.restaurant_menu)):
            pass

        for i in range(len(self.recipes)):
            pass

        for i in range(len(self.ingredients)):
            pass

        for i in range(len(self.statue_plans)):
            pass

        for i in range(len(self.average_prices)):
            pass

        for i in range(len(self.trade_prices)):
            pass

        for i in range(len(self.timers)):
            pass
            self.timers[i]._fetch_instances()

        for i in range(len(self.letters_sent)):
            pass

        for i in range(len(self.fish_records)):
            pass
            self.fish_records[i]._fetch_instances()

        for i in range(len(self.recruitment)):
            pass


    class CharacterData(KaitaiStruct):
        """What stays the same for one fighter (E020).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.CharacterData, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.growth = []
            for i in range(4):
                self.growth.append(self._io.read_u1())

            self.special_runes = self._io.read_bytes(4)
            self.rune_affinity = []
            for i in range(4):
                self.rune_affinity.append(self._io.read_u1())

            self.item_limits = self._io.read_u1()
            self.armor_types = self._io.read_u1()
            self.head_level = self._io.read_u1()
            self.right_level = self._io.read_u1()
            self.left_level = self._io.read_u1()
            self.temper = self._io.read_bytes(1)


        def _fetch_instances(self):
            pass
            for i in range(len(self.growth)):
                pass

            for i in range(len(self.rune_affinity)):
                pass



    class CharacterRecord(KaitaiStruct):
        """One character, 0x24 bytes. The record of ID N is at 0xA40 + 0x24 * N.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.CharacterRecord, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.level = self._io.read_u2le()
            self.exp = self._io.read_u2le()
            self.hp = self._io.read_u2le()
            self.max_hp = self._io.read_u2le()
            self.mp = []
            for i in range(4):
                self.mp.append(self._io.read_u1())

            self.strength = self._io.read_u1()
            self.magic = self._io.read_u1()
            self.protection = self._io.read_u1()
            self.magic_defense = self._io.read_u1()
            self.technique = self._io.read_u1()
            self.speed = self._io.read_u1()
            self.luck = self._io.read_u1()
            self.weapon_level = self._io.read_u1()
            self.weapon_rune = self._io.read_u1()
            self.head_rune = self._io.read_u1()
            self.right_rune = self._io.read_u1()
            self.left_rune = self._io.read_u1()
            self.helmet = self._io.read_u1()
            self.armor = self._io.read_u1()
            self.shield = self._io.read_u1()
            self.items = []
            for i in range(3):
                self.items.append(SuikodenIiSave.Item(self._io, self, self._root))

            self.unused_21 = self._io.read_bytes(1)
            self.defeats = self._io.read_u2le()


        def _fetch_instances(self):
            pass
            for i in range(len(self.mp)):
                pass

            for i in range(len(self.items)):
                pass
                self.items[i]._fetch_instances()



    class FishRecord(KaitaiStruct):
        """The fishing record for one kind of catch (E017).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.FishRecord, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.caught = self._io.read_u1()
            self.max_weight = self._io.read_u1()


        def _fetch_instances(self):
            pass


    class Item(KaitaiStruct):
        """An item: its ID, then its category and its quantity (E004, E008).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.Item, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.item_id = self._io.read_u1()
            self.kind = self._io.read_u1()


        def _fetch_instances(self):
            pass


    class LongName(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.LongName, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.letters = []
            for i in range(19):
                self.letters.append(self._io.read_u1())



        def _fetch_instances(self):
            pass
            for i in range(len(self.letters)):
                pass



    class RareFinds(KaitaiStruct):
        """The rare finds of one shop (E018).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.RareFinds, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.visited = self._io.read_u2le()
            self.remaining = []
            for i in range(4):
                self.remaining.append(self._io.read_u1())



        def _fetch_instances(self):
            pass
            for i in range(len(self.remaining)):
                pass



    class Rumor(KaitaiStruct):
        """What one person told last (E018).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.Rumor, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.told_event = self._io.read_u1()
            self.unused_1 = self._io.read_bytes(1)
            self.told_at = self._io.read_u2le()


        def _fetch_instances(self):
            pass


    class Timer(KaitaiStruct):
        """One of the 20 timers (E016).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.Timer, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.running = self._io.read_u2le()
            self.timer_seconds = self._io.read_u2le()


        def _fetch_instances(self):
            pass


    class TradingPost(KaitaiStruct):
        """The goods of one trading post (E018).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.TradingPost, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.visited = self._io.read_u2le()
            self.in_stock = []
            for i in range(24):
                self.in_stock.append(self._io.read_u1())



        def _fetch_instances(self):
            pass
            for i in range(len(self.in_stock)):
                pass




