meta:
  id: hmbtn_save
  title: Harvest Moon - Back to Nature save (SLUS-01115), version 1
  ks-version: '0.11'
  endian: le
  imports:
    - ../../specs/psx_memcard
doc: |
  One Harvest Moon: Back to Nature save, as extract-save writes it: the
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
doc-ref:
  - https://github.com/coalslav/hmbtn-decomp
seq:
  - id: title
    type: psx_memcard::title_frame
    doc: Chunk 0. The game writes 0x13, three icon frames (E007).
  - id: icons
    size: 0x80
    repeat: expr
    repeat-expr: 3
    doc: Chunks 1 to 3. No game checksum covers them.
  - id: slot_record
    type: slot_record
    size: 0x80
    doc: Chunk 4, save offsets 0x200 to 0x27F.
  - id: data_chunks
    type: data_chunk
    size: 0x80
    repeat: expr
    repeat-expr: 251
    doc: |
      Chunks 5 to 255, save offsets 0x280 to 0x7FFF. Element n is chunk
      n + 5.
types:
  slot_record:
    doc: The record's other bytes are unknown.
    seq:
      - id: unknown_0
        size: 0x38
      - id: combined_checksum
        type: u1
        doc: |
          Save offset 0x238: the XOR of the checksums of chunks 5 to 255.
          Verified (E008, E009).
      - id: unknown_39
        size: 0x46
      - id: checksum
        type: u1
        doc: |
          Save offset 0x27F: the XOR of the record's first 127 bytes, which
          include the combined checksum. Verified (E008, E009).
  data_chunk:
    seq:
      - id: data
        size: 127
        doc: 127 bytes of the save image.
      - id: checksum
        type: u1
        doc: The XOR of the chunk's 127 data bytes. Verified (E008, E009).
