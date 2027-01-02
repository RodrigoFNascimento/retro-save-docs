# This is a generated file! Please edit source .ksy file and use kaitai-struct-compiler to rebuild
# type: ignore

import kaitaistruct
from kaitaistruct import KaitaiStruct, KaitaiStream, BytesIO
from enum import IntEnum


if getattr(kaitaistruct, 'API_VERSION', (0, 9)) < (0, 11):
    raise Exception("Incompatible Kaitai Struct Python API: 0.11 or later is required, but you have %s" % (kaitaistruct.__version__))

class SuikodenSave(KaitaiStruct):
    """One Suikoden save, as extract-save writes it: the save's two memory card
    blocks, 16,384 bytes, from the North American release, Rev 1. The first
    release has the same layout (E027). The second block is a copy of the
    first. Offsets in this spec count from the start of a copy.
    
    The checksum at 0x210 is the low 16 bits of the sum of the bytes from
    0x0 to 0x1FE3, with the checksum's own two bytes counted as 0. The game
    loads the first copy when its sum matches. When it doesn't, the game
    loads the second copy, if the second copy's sum matches the checksum
    stored in the first. After an edit, change both copies and both
    checksums (E004, E006).
    
    From 0x284 to 0x1FE3, the save is a copy of RAM from 0x801B8000 (E003).
    
    This spec reads the layout only; it doesn't compute the checksum.
    Statuses and evidence are in save-layout.md, next to this spec, and the
    event flags in event-flags.md.
    
    .. seealso::
       Source - https://web.save-editor.com/bbs/patchcode/ps1/bbs.cgi?list=pickup&num=1295
    
    
    .. seealso::
       Source - https://github.com/ak505188/Suikoden-Bizhawk-HUD
    """

    class Character(IntEnum):
        eileen = 0
        cleo = 1
        gremio = 2
        camille = 3
        kirkis = 4
        mose = 5
        pahn = 6
        liukan = 7
        hero = 8
        sylvina = 9
        sonya_shulen = 10
        anji = 11
        varkas = 12
        ronnie_bell = 13
        kuromimi = 14
        krin = 15
        kasim_hazil = 16
        flik = 17
        fukien = 18
        futch = 19
        gen = 20
        humphrey = 21
        kage = 22
        kasumi = 23
        kun_to = 24
        kwanda_rosman = 25
        luc = 26
        mathiu = 27
        milich_oppenheimer = 28
        milia = 29
        lepant = 30
        sydonia = 31
        tai_ho = 32
        tengaar = 33
        tesla = 34
        viktor = 35
        valeria = 36
        warren = 37
        yam_koo = 38
        juppo = 39
        kessler = 40
        leonardo = 41
        griffith = 42
        kanak = 43
        giovanni = 44
        kimberly = 45
        marie = 46
        lorelai = 47
        alen = 48
        grenseal = 49
        vincent_de_boule = 50
        rubi = 51
        morgan = 52
        clive = 53
        sarah = 54
        fuma = 55
        lotte = 56
        esmeralda = 57
        templeton = 58
        hellion = 59
        apple = 60
        mina = 61
        sheena = 62
        hix = 63
        crowley = 64
        fu_su_lu = 65
        eikei = 66
        kamandol = 67
        quincy = 68
        meese = 69
        maas = 70
        mace = 71
        moose = 72
        blackman = 73
        kreutz = 74
        stallion = 75
        meg = 76
        joshua = 77
        ledon = 78
        taggart = 79
        gon = 80
        kirke = 81
        max = 82
        sancho = 83
        georges = 84
        rock = 85
        melodye = 86
        window = 87
        gaspar = 88
        onil = 89
        zen = 90
        kai = 91
        sergei = 92
        hugo = 93
        ivanov = 94
        sansuke = 95
        jabba = 96
        viki = 97
        qlon = 98
        jeane = 99
        kasios = 100
        antonio = 101
        lester = 102
        marco = 103
        chapman = 104
        chandler = 105
        leon_silverberg = 106
        pesmerga = 107
        ted = 108
        odessa = 109
        none = 255

    class Item(IntEnum):
        none = 0
        bandanna = 1
        headband = 2
        pointed_hat = 3
        half_helmet = 4
        head_gear = 5
        full_helmet = 6
        silver_hat = 7
        horned_helmet = 8
        robe = 9
        tunic = 10
        leather_coat = 11
        brass_armor = 12
        guard_robe = 13
        karate_uniform = 14
        leather_armor = 15
        half_armor = 16
        magic_robe = 17
        ninja_suit = 18
        dragon_armor = 19
        master_robe = 20
        full_armor = 21
        taikioku_wear = 22
        master_garb = 23
        windspun_armor = 24
        medicine = 25
        antitoxin = 26
        wooden_shoes = 27
        boots = 28
        toe_shoes = 29
        wing_boots = 30
        earth_boots = 31
        gloves = 32
        gauntlet = 33
        silverlet = 34
        goldlet = 35
        mangosh = 36
        power_gloves = 37
        cape = 38
        fur_cape = 39
        cape_of_darkness = 40
        crimson_cape = 41
        circlet = 42
        blue_ribbon = 43
        feather = 44
        silver_ring = 45
        leggings = 46
        shoulder_pads = 47
        emblem = 48
        star_earrings = 49
        rose_brooch = 50
        guard_ring = 51
        speed_ring = 52
        power_ring = 53
        necklace = 54
        silver_necklace = 55
        gold_necklace = 56
        fire_rune_piece = 57
        water_rune_piece = 58
        wind_rune_piece = 59
        thunder_rune_piece = 60
        earth_rune_piece = 61
        fire_crystal = 62
        water_crystal = 63
        wind_crystal = 64
        lightning_crystal = 65
        earth_crystal = 66
        wooden_shield = 67
        steel_shield = 68
        chaos_shield = 69
        earth_shield = 70
        needle = 71
        mega_medicine = 72
        escape_talisman = 73
        power_rune_piece = 74
        skill_rune_piece = 75
        defense_rune_piece = 76
        magic_rune_piece = 77
        speed_rune_piece = 78
        fortune_rune_piece = 79
        dragon_seal_incense = 80
        blinking_mirror = 81
        suiko_map = 82
        sacrificial_buddha = 83
        astral_conclusions = 84
        earrings = 85
        running_water_root = 86
        fake_orders = 87
        fire_spear = 88
        moonlight_grass = 89
        mathius_letter = 90
        sound_setting_0 = 91
        sound_setting_1 = 92
        sound_setting_2 = 93
        sound_setting_3 = 94
        window_setting_0 = 95
        window_setting_1 = 96
        window_setting_2 = 97
        window_setting_3 = 98
        red_paint = 99
        blue_paint = 100
        yellow_paint = 101
        green_paint = 102
        white_paint = 103
        black_paint = 104
        pink_paint = 105
        old_book_vol_1 = 106
        old_book_vol_2 = 107
        old_book_vol_3 = 108
        old_book_vol_4 = 109
        old_book_vol_5 = 110
        old_book_vol_6 = 111
        old_book_vol_7 = 112
        old_book_vol_8 = 113
        failure_urn = 114
        octopus_urn = 115
        vase = 116
        wide_urn = 117
        persian_lamp = 118
        blue_dragon_urn = 119
        celadon_urn = 120
        black_urn = 121
        fine_bone_china = 122
        hex_doll = 123
        japanese_dish = 124
        chinese_dish = 125
        peeing_boy = 126
        bonsai = 127
        knight_statue = 128
        goddess_statue = 129
        graffiti = 130
        flower_painting = 131
        lovers_garden = 132
        landscape_painting = 133
        beauties_of_nature = 134
        boar_crystal = 135
        shrike_crystal = 136
        falcon_crystal = 137
        flame_crystal = 138
        trick_crystal = 139
        clone_crystal = 140
        double_beat_crystal = 141
        killer_crystal = 142
        counter_crystal = 143
        spark_crystal = 144
        hazy_crystal = 145
        gale_crystal = 146
        sunbeam_crystal = 147
        holy_crystal = 148
        fortune_crystal = 149
        prosperity_crystal = 150
        champions_crystal = 151
        turtle_crystal = 152
        phero_crystal = 153
        nameless_urn = 154
        opal = 155
        soap = 156
        soy_sauce = 157
        salt = 158
        yardstick = 159
        sugar = 160
        red_flower_seeds = 161
        blue_flower_seeds = 162
        yellow_flower_seeds = 163
        resurrection_crystal = 164
        rage_crystal = 165
        flowing_crystal = 166
        cyclone_crystal = 167
        mother_earth_crystal = 168
        thunder_crystal = 169
        junk = 170
        sound_crystal = 171
        window_crystal = 172
        war_scroll = 173
        binoculars = 174
        kirinji = 175
        prodigy = 176
        blueprint = 177
        copper_axe = 178
        mathius_letter_2 = 179

    class MenuSound(IntEnum):
        normal = 0
        voice = 1
        animal = 2
        wind = 3
        percussion = 4

    class MessageSpeed(IntEnum):
        fast = 0
        normal = 1
        slow = 2

    class Rune(IntEnum):
        none = 0
        soul_eater = 1
        fire = 2
        water = 3
        wind = 4
        lightning = 5
        earth = 6
        resurrection = 7
        boar = 8
        shrike = 9
        falcon = 10
        hate = 11
        trick = 12
        clone = 13
        double_beat = 14
        killer = 15
        counter = 16
        spark = 17
        hazy = 18
        gale = 19
        sunbeam = 20
        holy = 21
        fortune = 22
        prosperity = 23
        champions = 24
        turtle = 25
        phero = 26
        rage = 27
        flowing = 28
        cyclone = 29
        mother_earth = 30
        thunder = 31
        unnamed_32 = 32
        true_holy = 33
    def __init__(self, _io, _parent=None, _root=None):
        super(SuikodenSave, self).__init__(_io)
        self._parent = _parent
        self._root = _root or self
        self._read()

    def _read(self):
        self._raw_copies = []
        self.copies = []
        for i in range(2):
            self._raw_copies.append(self._io.read_bytes(8192))
            _io__raw_copies = KaitaiStream(BytesIO(self._raw_copies[i]))
            self.copies.append(SuikodenSave.SaveCopy(_io__raw_copies, self, self._root))



    def _fetch_instances(self):
        pass
        for i in range(len(self.copies)):
            pass
            self.copies[i]._fetch_instances()


    class CharacterRecord(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenSave.CharacterRecord, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.id = KaitaiStream.resolve_enum(SuikodenSave.Character, self._io.read_u4le())
            self.hp_max = self._io.read_u2le()
            self.hp = self._io.read_u2le()
            self.magic_uses_0 = self._io.read_u1()
            self.magic_uses = []
            for i in range(4):
                self.magic_uses.append(self._io.read_u1())

            self.level = self._io.read_u1()
            self.experience = self._io.read_u2le()
            self.power = self._io.read_u1()
            self.skill = self._io.read_u1()
            self.defense = self._io.read_u1()
            self.speed = self._io.read_u1()
            self.magic = self._io.read_u1()
            self.luck = self._io.read_u1()
            self.status = self._io.read_u2le()
            self.growth = []
            for i in range(6):
                self.growth.append(self._io.read_u1())

            self.unused_1e = self._io.read_bytes(1)
            self.item_count = self._io.read_u1()
            self._raw_items = []
            self.items = []
            for i in range(9):
                self._raw_items.append(self._io.read_bytes(4))
                _io__raw_items = KaitaiStream(BytesIO(self._raw_items[i]))
                self.items.append(SuikodenSave.ItemSlot(_io__raw_items, self, self._root))

            self.weapon_type = self._io.read_u1()
            self.weapon_level = self._io.read_u1()
            self.rune_piece_type = self._io.read_u1()
            self.rune_pieces = []
            for i in range(5):
                self.rune_pieces.append(self._io.read_u1())

            self.rune = KaitaiStream.resolve_enum(SuikodenSave.Rune, self._io.read_u1())
            self.rune_locked = self._io.read_u1()
            self.unused_4e = self._io.read_bytes(2)


        def _fetch_instances(self):
            pass
            for i in range(len(self.magic_uses)):
                pass

            for i in range(len(self.growth)):
                pass

            for i in range(len(self.items)):
                pass
                self.items[i]._fetch_instances()

            for i in range(len(self.rune_pieces)):
                pass



    class ItemSlot(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenSave.ItemSlot, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.item = KaitaiStream.resolve_enum(SuikodenSave.Item, self._io.read_u2le())
            self.worn_at = self._io.read_u1()
            self.quantity = self._io.read_u1()


        def _fetch_instances(self):
            pass


    class ProgramState(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenSave.ProgramState, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.party_pointers = []
            for i in range(6):
                self.party_pointers.append(self._io.read_u4le())

            self.enemies_pointer = self._io.read_u4le()
            self.came_from = self._io.read_u4le()
            self.running = self._io.read_u4le()
            self.program_number = self._io.read_u4le()
            self.routines_pointer = self._io.read_u4le()
            self.tasks_pointer = self._io.read_u4le()
            self.fade_squares = []
            for i in range(10):
                self.fade_squares.append(self._io.read_bytes(40))

            self.fade_depth = self._io.read_s2le()
            self.fade_on = self._io.read_u1()
            self.fade_brightness = self._io.read_u1()


        def _fetch_instances(self):
            pass
            for i in range(len(self.party_pointers)):
                pass

            for i in range(len(self.fade_squares)):
                pass



    class Recruitment(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenSave.Recruitment, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.value = self._io.read_u1()


        def _fetch_instances(self):
            pass

        @property
        def fell_in_battle(self):
            if hasattr(self, '_m_fell_in_battle'):
                return self._m_fell_in_battle

            self._m_fell_in_battle = self.value >> 4
            return getattr(self, '_m_fell_in_battle', None)

        @property
        def is_active(self):
            """The game counts these characters."""
            if hasattr(self, '_m_is_active'):
                return self._m_is_active

            self._m_is_active = self.value & 3 == 1
            return getattr(self, '_m_is_active', None)

        @property
        def is_gone(self):
            if hasattr(self, '_m_is_gone'):
                return self._m_is_gone

            self._m_is_gone = self.value & 2 != 0
            return getattr(self, '_m_is_gone', None)

        @property
        def is_recruited(self):
            if hasattr(self, '_m_is_recruited'):
                return self._m_is_recruited

            self._m_is_recruited = self.value & 1 != 0
            return getattr(self, '_m_is_recruited', None)


    class SaveCopy(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(SuikodenSave.SaveCopy, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.title_frame = self._io.read_bytes(128)
            self.icons = self._io.read_bytes(384)
            self.menu_name = []
            for i in range(8):
                self.menu_name.append(self._io.read_u1())

            self.menu_level = self._io.read_u1()
            self.menu_zone = self._io.read_u1()
            self.menu_area = self._io.read_u1()
            self.leftover_20b = self._io.read_bytes(1)
            self.menu_play_time = self._io.read_u4le()
            self.checksum = self._io.read_u2le()
            self.zeros_212 = self._io.read_bytes(111)
            self.leftover_281 = self._io.read_bytes(3)
            self.area = self._io.read_u1()
            self.screen = self._io.read_u1()
            self.zone = self._io.read_u1()
            self.party_size = self._io.read_u1()
            self.position_x = self._io.read_u2le()
            self.position_y = self._io.read_u2le()
            self.party_characters = []
            for i in range(6):
                self.party_characters.append(KaitaiStream.resolve_enum(SuikodenSave.Character, self._io.read_u1()))

            self.formation = []
            for i in range(6):
                self.formation.append(self._io.read_u1())

            self.unused_298 = self._io.read_bytes(6)
            self.companion = KaitaiStream.resolve_enum(SuikodenSave.Character, self._io.read_u1())
            self.unused_29f = self._io.read_bytes(1)
            self.money = self._io.read_u4le()
            self.party_item_count = self._io.read_u1()
            self.party_items = []
            for i in range(7):
                self.party_items.append(KaitaiStream.resolve_enum(SuikodenSave.Item, self._io.read_u1()))

            self.must_stay = []
            for i in range(6):
                self.must_stay.append(KaitaiStream.resolve_enum(SuikodenSave.Character, self._io.read_u1()))

            self.on_world_map = self._io.read_u1()
            self.unused_2b3 = self._io.read_bytes(1)
            self.last_script_sound = self._io.read_u2le()
            self.unused_2b6 = self._io.read_bytes(2)
            self.castle_level = self._io.read_u1()
            self.books_given = self._io.read_u1()
            self.paints_before = self._io.read_u1()
            self.paints_given = self._io.read_u1()
            self.unused_2bc = self._io.read_bytes(56)
            self.shop_items = []
            for i in range(32):
                self.shop_items.append(self._io.read_u1())

            self.unused_314 = self._io.read_bytes(1)
            self.vault = []
            for i in range(179):
                self.vault.append(self._io.read_u1())

            self.unused_3c8 = self._io.read_bytes(76)
            self.event_flags = []
            for i in range(236):
                self.event_flags.append(self._io.read_u1())

            self.unused_500 = self._io.read_bytes(4)
            self.temporary_flags = []
            for i in range(20):
                self.temporary_flags.append(self._io.read_u1())

            self._raw_characters = []
            self.characters = []
            for i in range(78):
                self._raw_characters.append(self._io.read_bytes(80))
                _io__raw_characters = KaitaiStream(BytesIO(self._raw_characters[i]))
                self.characters.append(SuikodenSave.CharacterRecord(_io__raw_characters, self, self._root))

            self._raw_recruitment = []
            self.recruitment = []
            for i in range(110):
                self._raw_recruitment.append(self._io.read_bytes(1))
                _io__raw_recruitment = KaitaiStream(BytesIO(self._raw_recruitment[i]))
                self.recruitment.append(SuikodenSave.Recruitment(_io__raw_recruitment, self, self._root))

            self.unused_1de6 = self._io.read_bytes(18)
            self.hero_name = []
            for i in range(8):
                self.hero_name.append(self._io.read_u1())

            self.window_type = self._io.read_u1()
            self.window_color = self._io.read_u1()
            self.menu_sound = KaitaiStream.resolve_enum(SuikodenSave.MenuSound, self._io.read_u1())
            self.unused_1e03 = self._io.read_bytes(5)
            self.castle_name = []
            for i in range(8):
                self.castle_name.append(self._io.read_u1())

            self.play_time = self._io.read_u4le()
            self.message_speed = KaitaiStream.resolve_enum(SuikodenSave.MessageSpeed, self._io.read_u1())
            self.window_opaque = self._io.read_u1()
            self.sound_mono = self._io.read_u1()
            self.soul_eater_spells = self._io.read_u1()
            self.card_game_times = []
            for i in range(4):
                self.card_game_times.append(self._io.read_u2le())

            self._raw_program_state = self._io.read_bytes(452)
            _io__raw_program_state = KaitaiStream(BytesIO(self._raw_program_state))
            self.program_state = SuikodenSave.ProgramState(_io__raw_program_state, self, self._root)
            self.leftover_1fe4 = self._io.read_bytes(28)


        def _fetch_instances(self):
            pass
            for i in range(len(self.menu_name)):
                pass

            for i in range(len(self.party_characters)):
                pass

            for i in range(len(self.formation)):
                pass

            for i in range(len(self.party_items)):
                pass

            for i in range(len(self.must_stay)):
                pass

            for i in range(len(self.shop_items)):
                pass

            for i in range(len(self.vault)):
                pass

            for i in range(len(self.event_flags)):
                pass

            for i in range(len(self.temporary_flags)):
                pass

            for i in range(len(self.characters)):
                pass
                self.characters[i]._fetch_instances()

            for i in range(len(self.recruitment)):
                pass
                self.recruitment[i]._fetch_instances()

            for i in range(len(self.hero_name)):
                pass

            for i in range(len(self.castle_name)):
                pass

            for i in range(len(self.card_game_times)):
                pass

            self.program_state._fetch_instances()



