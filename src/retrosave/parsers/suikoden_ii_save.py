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
        self.unknown_280 = self._io.read_bytes(2020)
        self.characters = []
        for i in range(83):
            self.characters.append(SuikodenIiSave.CharacterRecord(self._io, self, self._root))

        self.unknown_1610 = self._io.read_bytes(39)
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

        self.unknown_1662 = self._io.read_bytes(30)
        self.bag = []
        for i in range(30):
            self.bag.append(SuikodenIiSave.Item(self._io, self, self._root))

        self.special_items = []
        for i in range(10):
            self.special_items.append(self._io.read_u1())

        self.unknown_16c6 = self._io.read_bytes(4)
        self.money = self._io.read_u4le()
        self.minute_marks = []
        for i in range(3):
            self.minute_marks.append(self._io.read_u2le())

        self.unknown_16d4 = self._io.read_bytes(830)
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

        self.unknown_1aba = self._io.read_bytes(12)
        self.message_number = self._io.read_u4le()
        self.unknown_1aca = self._io.read_bytes(133)
        self.storehouse = []
        for i in range(60):
            self.storehouse.append(SuikodenIiSave.Item(self._io, self, self._root))

        self.bath_items = []
        for i in range(8):
            self.bath_items.append(SuikodenIiSave.Item(self._io, self, self._root))

        self.other_items = []
        for i in range(8):
            self.other_items.append(SuikodenIiSave.UntestedItem(self._io, self, self._root))

        self.unknown_1be7 = self._io.read_bytes(1)
        self.bath_style = self._io.read_u2le()
        self.bath_count = self._io.read_u2le()
        self.unknown_1bec = self._io.read_bytes(30)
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
        self.unknown_1c36 = self._io.read_bytes(878)
        self.loaded_hours = self._io.read_u2le()
        self.loaded_minutes = self._io.read_u2le()
        self.unknown_1fa8 = self._io.read_bytes(59)
        self.recruitment = []
        for i in range(122):
            self.recruitment.append(self._io.read_u1())

        self.unknown_205d = self._io.read_bytes(5)
        self.town_flags = []
        for i in range(48):
            self.town_flags.append(self._io.read_u1())

        self.unknown_2092 = self._io.read_bytes(23)
        self.event_flags = self._io.read_bytes(295)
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

        for i in range(len(self.characters)):
            pass
            self.characters[i]._fetch_instances()

        for i in range(len(self.party)):
            pass

        for i in range(len(self.convoy)):
            pass

        for i in range(len(self.party_pointers)):
            pass

        for i in range(len(self.bag)):
            pass
            self.bag[i]._fetch_instances()

        for i in range(len(self.special_items)):
            pass

        for i in range(len(self.minute_marks)):
            pass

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

        for i in range(len(self.storehouse)):
            pass
            self.storehouse[i]._fetch_instances()

        for i in range(len(self.bath_items)):
            pass
            self.bath_items[i]._fetch_instances()

        for i in range(len(self.other_items)):
            pass
            self.other_items[i]._fetch_instances()

        for i in range(len(self.statue_plans)):
            pass

        for i in range(len(self.recruitment)):
            pass

        for i in range(len(self.town_flags)):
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



    class UntestedItem(KaitaiStruct):
        """An item: its ID, then its category and its quantity.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenIiSave.UntestedItem, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.item_id = self._io.read_u1()
            self.kind = self._io.read_u1()


        def _fetch_instances(self):
            pass



