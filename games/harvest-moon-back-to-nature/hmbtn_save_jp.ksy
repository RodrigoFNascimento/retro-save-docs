meta:
  id: hmbtn_save_jp
  title: Harvest Moon - Back to Nature save (SLPS-02489), version 9
  license: CC0-1.0
  ks-version: '0.11'
  endian: le
  imports:
    - ../../specs/psx_memcard
doc: |
  One save of the Japanese release, SLPS-02489, both revisions, as
  extract-save writes it: the save's four memory card blocks, 32,768 bytes.
  Offsets count from the save's title frame.

  The chunks and their checksums are the North American release's, which
  hmbtn_save describes. The slot record differs: its names hold 7 values
  instead of 9, so the fields after them, and the combined checksum, sit at
  lower offsets (E075). Join the data bytes of chunks 5 to 255, in order, to
  get the 31,877-byte save image, and parse it with hmbtn_save_jp_image.

  To fix the checksums after an edit, recompute each data chunk's checksum,
  then the combined checksum, then the slot record's checksum.
seq:
  - id: title
    type: psx_memcard::title_frame
    doc: |
      Chunk 0. The title holds the diary's number, the year, the season, and
      the day (E075).
  - id: icons
    size: 0x80
    repeat: expr
    repeat-expr: 3
    -status: verified
    doc: Chunks 1 to 3. No game checksum covers them (E075).
  - id: slot_record
    type: slot_record
    size: 0x80
    doc: Chunk 4, save offsets 0x200 to 0x27F, which the diary list reads.
  - id: data_chunks
    type: data_chunk
    size: 0x80
    repeat: expr
    repeat-expr: 251
    doc: Chunks 5 to 255, save offsets 0x280 to 0x7FFF. Element n is chunk n + 5.
types:
  slot_record:
    seq:
      - id: date
        type: s2
        repeat: expr
        repeat-expr: 4
        -status: verified
        doc: |
          Save offset 0x200. The year, season, day, and weekday when the
          game saved. The diary list shows the first three (E075).
      - id: farm_name
        type: u2
        repeat: expr
        repeat-expr: 7
        -status: verified
        doc: Save offset 0x208. The diary list shows it (E075).
      - id: player_name
        type: u2
        repeat: expr
        repeat-expr: 7
        -status: verified
        doc: Save offset 0x216. The diary list shows it (E075).
      - id: save_id
        size: 8
        -status: verified
        doc: Save offset 0x224. A copy of the save ID at image offset 0x21B8 (E075).
      - id: tag
        type: u4
        -status: verified
        doc: |
          Save offset 0x22C. 0x14 in a saved diary. The game refused a diary
          with 0x15 as damaged (E075).
      - id: combined_checksum
        type: u1
        -status: verified
        doc: |
          Save offset 0x230: the XOR of the checksums of chunks 5 to 255. The
          game refused a diary with another value (E075).
      - id: pad_31
        size: 0x4e
        -status: verified
        doc: Save offsets 0x231 to 0x27E. Zero in both saves made (E075).
      - id: checksum
        type: u1
        -status: verified
        doc: Save offset 0x27F. The XOR of the record's first 127 bytes (E075).
  data_chunk:
    seq:
      - id: data
        size: 127
        -status: verified
        doc: 127 bytes of the save image.
      - id: checksum
        type: u1
        -status: verified
        doc: The XOR of the chunk's 127 data bytes (E075).
