meta:
  id: hmbtn_save
  title: Harvest Moon - Back to Nature save (SLUS-01115), version 9
  license: CC0-1.0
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
    doc: |
      Chunk 0. The game builds it from scratch at each save: 0x13, three
      icon frames, then 4, the save's block count (E007); the title
      "HARVEST MOON FILE", the diary's number, "Yr", the year, and the
      season, in full-width Shift JIS, from the slot record's date (E024);
      zeros in the reserved bytes; and the diary number's own palette from
      archive member 16. The game doesn't read the title frame: it listed
      and loaded a save with junk from byte 0x03 on, and its next save
      rebuilt every byte. The BIOS's memory card screen showed a save with
      byte 0x03 set to 1 as it showed one with 4. Verified (E070).
  - id: icons
    size: 0x80
    repeat: expr
    repeat-expr: 3
    -status: verified
    doc: |
      Chunks 1 to 3. No game checksum covers them. The game copies the
      diary number's own three icon frames from archive member 16 of the
      disc: diary n's frames start 0x40 bytes into the images at 0x000,
      0x0C0, and 0x180 of the member, plus 0x240 for each diary after the
      first. Every save the game made held its diary's frames, and the
      game ignored junk frames and replaced them at its next save (E070).
  - id: slot_record
    type: slot_record
    size: 0x80
    doc: |
      Chunk 4, save offsets 0x200 to 0x27F. The diary list reads only this
      record: it shows the date, the farm's name, and the player's name
      from it.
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
    doc: |
      The decompilation's slot record. The game zeroes it, fills its first
      0x38 bytes when it saves, then writes the two checksums. Every save
      seen fits this (E024). The diary list reads only this record, and
      edited records test what it shows and when a load fails (E025).
    seq:
      - id: date
        type: s2
        repeat: expr
        repeat-expr: 4
        -status: verified
        doc: |
          Save offset 0x200. The year, season, day, and weekday when the
          game saved, as in the clock. The diary list shows the year, the
          season, and the day from here, with the year and day counted
          from 0 (E025). Loading takes the date from the save image, not
          from here. Nothing reads the weekday: the game listed and loaded
          a save with weekday 0x5A5A, and its next save wrote the clock's
          weekday (E070).
      - id: farm_name
        type: u2
        repeat: expr
        repeat-expr: 9
        -status: verified
        doc: |
          Save offset 0x208. A copy of the farm's name, which the diary
          list shows with "Farm" after it (E025).
      - id: player_name
        type: u2
        repeat: expr
        repeat-expr: 9
        -status: verified
        doc: |
          Save offset 0x21A. A copy of the player's name, which the diary
          list shows (E025).
      - id: save_id
        size: 8
        -status: verified
        doc: |
          Save offset 0x22C. A copy of the save ID at image offset 0x225C,
          which the game writes when it saves. The animal exchange doesn't
          read it: it compares the image's copy with the game's (E049).
      - id: tag
        type: u4
        -status: verified
        doc: |
          Save offset 0x234. 0x14 in a saved diary. The game refuses to
          load a diary with any other value, as damaged: 0x15 was refused
          (E025).
      - id: combined_checksum
        type: u1
        -status: verified
        doc: |
          Save offset 0x238: the XOR of the checksums of chunks 5 to 255.
          Verified (E008, E009).
      - id: pad_39
        size: 3
        -status: verified
        doc: |
          Save offsets 0x239 to 0x23B, the end of the game's 0x3C-byte
          record. The save carries over what the slot's record held here
          on the card when the save screen read it: junk survived a save
          over its diary (E070). Zero in every save seen otherwise (E024).
          A slot without a diary has no record to carry, and gets zeros, as
          the decompilation resets the records; no experiment can put junk
          there, so that case is hypothesized.
      - id: pad_3c
        size: 0x43
        -status: verified
        doc: |
          Save offsets 0x23C to 0x27E. The game zeroes them at each save,
          and doesn't read them: it listed and loaded a save with junk
          here, and its next save wrote zeros (E070).
      - id: checksum
        type: u1
        -status: verified
        doc: |
          Save offset 0x27F: the XOR of the record's first 127 bytes, which
          include the combined checksum. Verified (E008, E009). A slot
          whose record fails it counts as having no diary (E025).
  data_chunk:
    seq:
      - id: data
        size: 127
        -status: verified
        doc: 127 bytes of the save image.
      - id: checksum
        type: u1
        -status: verified
        doc: The XOR of the chunk's 127 data bytes. Verified (E008, E009).
