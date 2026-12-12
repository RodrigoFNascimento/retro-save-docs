# This is a generated file! Please edit source .ksy file and use kaitai-struct-compiler to rebuild
# type: ignore

import kaitaistruct
from kaitaistruct import KaitaiStruct, KaitaiStream, BytesIO
from retrosave.parsers import psx_memcard


if getattr(kaitaistruct, 'API_VERSION', (0, 9)) < (0, 11):
    raise Exception("Incompatible Kaitai Struct Python API: 0.11 or later is required, but you have %s" % (kaitaistruct.__version__))

class HmbtnSave(KaitaiStruct):
    """One Harvest Moon: Back to Nature save, as extract-save writes it: the
    save's four memory card blocks, 32,768 bytes, from the North American
    release, SLUS-01115. Offsets count from the save's title frame.
    
    The save is 256 chunks of 128 bytes. Chunks 0 to 3 are the title frame
    and three icon frames. Chunk 4 is the slot record. Chunks 5 to 255 each
    hold 127 bytes of game data and a checksum byte. Join the data bytes of
    chunks 5 to 255, in order, to get the 31,877-byte save image, and parse
    it with hmbtn_save_image. Image offset i is at save offset
    0x280 + 128 * (i div 127) + (i mod 127).
    
    The game refuses to load a save when any checksum is wrong (E009). To fix
    the checksums after an edit, recompute each data chunk's checksum, then
    the combined checksum, then the slot record's checksum.
    
    This spec reads the layout only; it doesn't compute the checksums.
    Statuses and evidence are in save-layout.md, next to this spec.
    
    .. seealso::
       Source - https://github.com/coalslav/hmbtn-decomp
    """
    def __init__(self, _io, _parent=None, _root=None):
        super(HmbtnSave, self).__init__(_io)
        self._parent = _parent
        self._root = _root or self
        self._read()

    def _read(self):
        self.title = psx_memcard.PsxMemcard.TitleFrame(self._io)
        self.icons = []
        for i in range(3):
            self.icons.append(self._io.read_bytes(128))

        self._raw_slot_record = self._io.read_bytes(128)
        _io__raw_slot_record = KaitaiStream(BytesIO(self._raw_slot_record))
        self.slot_record = HmbtnSave.SlotRecord(_io__raw_slot_record, self, self._root)
        self._raw_data_chunks = []
        self.data_chunks = []
        for i in range(251):
            self._raw_data_chunks.append(self._io.read_bytes(128))
            _io__raw_data_chunks = KaitaiStream(BytesIO(self._raw_data_chunks[i]))
            self.data_chunks.append(HmbtnSave.DataChunk(_io__raw_data_chunks, self, self._root))



    def _fetch_instances(self):
        pass
        self.title._fetch_instances()
        for i in range(len(self.icons)):
            pass

        self.slot_record._fetch_instances()
        for i in range(len(self.data_chunks)):
            pass
            self.data_chunks[i]._fetch_instances()


    class DataChunk(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSave.DataChunk, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.data = self._io.read_bytes(127)
            self.checksum = self._io.read_u1()


        def _fetch_instances(self):
            pass


    class SlotRecord(KaitaiStruct):
        """The decompilation's slot record. The game zeroes it, fills its first
        0x38 bytes when it saves, then writes the two checksums. Every save
        seen fits this (E024). The diary list reads only this record, and
        edited records test what it shows and when a load fails (E025).
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(HmbtnSave.SlotRecord, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.date = []
            for i in range(4):
                self.date.append(self._io.read_s2le())

            self.farm_name = []
            for i in range(9):
                self.farm_name.append(self._io.read_u2le())

            self.player_name = []
            for i in range(9):
                self.player_name.append(self._io.read_u2le())

            self.save_id = self._io.read_bytes(8)
            self.tag = self._io.read_u4le()
            self.combined_checksum = self._io.read_u1()
            self.pad_39 = self._io.read_bytes(3)
            self.pad_3c = self._io.read_bytes(67)
            self.checksum = self._io.read_u1()


        def _fetch_instances(self):
            pass
            for i in range(len(self.date)):
                pass

            for i in range(len(self.farm_name)):
                pass

            for i in range(len(self.player_name)):
                pass




