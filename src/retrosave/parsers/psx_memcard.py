# This is a generated file! Please edit source .ksy file and use kaitai-struct-compiler to rebuild
# type: ignore

import kaitaistruct
from kaitaistruct import KaitaiStruct, KaitaiStream, BytesIO
from enum import IntEnum


if getattr(kaitaistruct, 'API_VERSION', (0, 9)) < (0, 11):
    raise Exception("Incompatible Kaitai Struct Python API: 0.11 or later is required, but you have %s" % (kaitaistruct.__version__))

class PsxMemcard(KaitaiStruct):
    """A raw 128 KiB PlayStation memory card image, such as DuckStation's .mcd
    file. The card is 16 blocks of 8 KiB, and each block is 64 frames of
    128 bytes. Block 0 is the directory; blocks 1 to 15 hold the saves.
    
    A save is the chain of blocks that starts at a directory entry with the
    state `first` and follows each entry's `next_block`. Only a save's first
    block starts with a title frame and icon frames; the save's other blocks
    are plain data.
    
    This spec reads the layout only. It doesn't check the frame checksums,
    follow the block chains, or swap in the replacement data for broken
    sectors. The `retrosave.psx_memcard` module does those.
    
    .. seealso::
       Source - https://psx-spx.consoledev.net/controllersandmemorycards/
    """

    class AllocationState(IntEnum):
        first = 81
        middle = 82
        last = 83
        free = 160
        deleted_first = 161
        deleted_middle = 162
        deleted_last = 163

    class IconDisplay(IntEnum):
        one_frame = 17
        two_frames = 18
        three_frames = 19
    def __init__(self, _io, _parent=None, _root=None):
        super(PsxMemcard, self).__init__(_io)
        self._parent = _parent
        self._root = _root or self
        self._read()

    def _read(self):
        self.header = PsxMemcard.HeaderFrame(self._io, self, self._root)
        self.directory = []
        for i in range(15):
            self.directory.append(PsxMemcard.DirectoryFrame(self._io, self, self._root))

        self.broken_sectors = []
        for i in range(20):
            self.broken_sectors.append(PsxMemcard.BrokenSectorFrame(self._io, self, self._root))

        self.replacement_data = []
        for i in range(20):
            self.replacement_data.append(self._io.read_bytes(128))

        self.unused_frames = []
        for i in range(7):
            self.unused_frames.append(self._io.read_bytes(128))

        self.write_test = self._io.read_bytes(128)
        self._raw_blocks = []
        self.blocks = []
        for i in range(15):
            self._raw_blocks.append(self._io.read_bytes(8192))
            _io__raw_blocks = KaitaiStream(BytesIO(self._raw_blocks[i]))
            self.blocks.append(PsxMemcard.DataBlock(i + 1, _io__raw_blocks, self, self._root))



    def _fetch_instances(self):
        pass
        self.header._fetch_instances()
        for i in range(len(self.directory)):
            pass
            self.directory[i]._fetch_instances()

        for i in range(len(self.broken_sectors)):
            pass
            self.broken_sectors[i]._fetch_instances()

        for i in range(len(self.replacement_data)):
            pass

        for i in range(len(self.unused_frames)):
            pass

        for i in range(len(self.blocks)):
            pass
            self.blocks[i]._fetch_instances()


    class BrokenSectorFrame(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(PsxMemcard.BrokenSectorFrame, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.sector = self._io.read_u4le()
            self.garbage = self._io.read_bytes(123)
            self.checksum = self._io.read_u1()


        def _fetch_instances(self):
            pass

        @property
        def is_used(self):
            if hasattr(self, '_m_is_used'):
                return self._m_is_used

            self._m_is_used = self.sector != 4294967295
            return getattr(self, '_m_is_used', None)


    class DataBlock(KaitaiStruct):
        def __init__(self, number, _io, _parent=None, _root=None):
            super(PsxMemcard.DataBlock, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self.number = number
            self._read()

        def _read(self):
            if self.is_first_block:
                pass
                self.title = PsxMemcard.TitleFrame(self._io, self, self._root)

            if self.is_first_block:
                pass
                self.icons = []
                for i in range(self.title.icon_frame_count):
                    self.icons.append(self._io.read_bytes(128))


            self.data = self._io.read_bytes_full()


        def _fetch_instances(self):
            pass
            if self.is_first_block:
                pass
                self.title._fetch_instances()

            if self.is_first_block:
                pass
                for i in range(len(self.icons)):
                    pass



        @property
        def entry(self):
            if hasattr(self, '_m_entry'):
                return self._m_entry

            self._m_entry = self._root.directory[self.number - 1]
            return getattr(self, '_m_entry', None)

        @property
        def is_first_block(self):
            if hasattr(self, '_m_is_first_block'):
                return self._m_is_first_block

            self._m_is_first_block = self.entry.state == PsxMemcard.AllocationState.first
            return getattr(self, '_m_is_first_block', None)


    class DirectoryFrame(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(PsxMemcard.DirectoryFrame, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.state = KaitaiStream.resolve_enum(PsxMemcard.AllocationState, self._io.read_u4le())
            self.save_size = self._io.read_u4le()
            self.next_pointer = self._io.read_u2le()
            self.filename = (KaitaiStream.bytes_terminate(self._io.read_bytes(21), 0, False)).decode(u"ASCII")
            self.unused = self._io.read_u1()
            self.garbage = self._io.read_bytes(95)
            self.checksum = self._io.read_u1()


        def _fetch_instances(self):
            pass

        @property
        def has_next(self):
            if hasattr(self, '_m_has_next'):
                return self._m_has_next

            self._m_has_next = self.next_pointer != 65535
            return getattr(self, '_m_has_next', None)

        @property
        def next_block(self):
            """The number of the save's next block, 1 to 15."""
            if hasattr(self, '_m_next_block'):
                return self._m_next_block

            if self.has_next:
                pass
                self._m_next_block = self.next_pointer + 1

            return getattr(self, '_m_next_block', None)


    class HeaderFrame(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(PsxMemcard.HeaderFrame, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.magic = self._io.read_bytes(2)
            if not self.magic == b"\x4D\x43":
                raise kaitaistruct.ValidationNotEqualError(b"\x4D\x43", self.magic, self._io, u"/types/header_frame/seq/0")
            self.unused = self._io.read_bytes(125)
            self.checksum = self._io.read_u1()


        def _fetch_instances(self):
            pass


    class TitleFrame(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(PsxMemcard.TitleFrame, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.magic = self._io.read_bytes(2)
            if not self.magic == b"\x53\x43":
                raise kaitaistruct.ValidationNotEqualError(b"\x53\x43", self.magic, self._io, u"/types/title_frame/seq/0")
            self.icon_display = KaitaiStream.resolve_enum(PsxMemcard.IconDisplay, self._io.read_u1())
            self.block_count = self._io.read_u1()
            self.title = self._io.read_bytes(64)
            self.reserved = self._io.read_bytes(12)
            self.pocketstation_reserved = self._io.read_bytes(16)
            self.palette = []
            for i in range(16):
                self.palette.append(self._io.read_u2le())



        def _fetch_instances(self):
            pass
            for i in range(len(self.palette)):
                pass


        @property
        def icon_frame_count(self):
            """How many icon frames follow. The BIOS doesn't list a save with
            any other display value, so this spec reads no icon frames then.
            """
            if hasattr(self, '_m_icon_frame_count'):
                return self._m_icon_frame_count

            self._m_icon_frame_count = (1 if self.icon_display == PsxMemcard.IconDisplay.one_frame else (2 if self.icon_display == PsxMemcard.IconDisplay.two_frames else (3 if self.icon_display == PsxMemcard.IconDisplay.three_frames else 0)))
            return getattr(self, '_m_icon_frame_count', None)



