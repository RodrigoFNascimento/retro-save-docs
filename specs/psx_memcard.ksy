meta:
  id: psx_memcard
  title: PlayStation memory card image (raw)
  file-extension:
    - mcd
    - mcr
  license: CC0-1.0
  ks-version: '0.11'
  endian: le
doc: |
  A raw 128 KiB PlayStation memory card image, such as DuckStation's .mcd
  file. The card is 16 blocks of 8 KiB, and each block is 64 frames of
  128 bytes. Block 0 is the directory; blocks 1 to 15 hold the saves.

  A save is the chain of blocks that starts at a directory entry with the
  state `first` and follows each entry's `next_block`. Only a save's first
  block starts with a title frame and icon frames; the save's other blocks
  are plain data.

  This spec reads the layout only. It doesn't check the frame checksums,
  follow the block chains, or swap in the replacement data for broken
  sectors. The `retrosave.psx_memcard` module does those.
doc-ref: https://psx-spx.consoledev.net/controllersandmemorycards/
seq:
  - id: header
    type: header_frame
    doc: Block 0, frame 0.
  - id: directory
    type: directory_frame
    repeat: expr
    repeat-expr: 15
    doc: Block 0, frames 1 to 15. Entry N describes data block N + 1.
  - id: broken_sectors
    type: broken_sector_frame
    repeat: expr
    repeat-expr: 20
    doc: Block 0, frames 16 to 35.
  - id: replacement_data
    size: 0x80
    repeat: expr
    repeat-expr: 20
    doc: |
      Block 0, frames 36 to 55. Frame 36 + N holds the data for the
      sector that broken sector entry N names.
  - id: unused_frames
    size: 0x80
    repeat: expr
    repeat-expr: 7
    doc: Block 0, frames 56 to 62. Usually filled with 0xFF.
  - id: write_test
    size: 0x80
    doc: Block 0, frame 63. Usually a copy of the header frame.
  - id: blocks
    type: data_block(_index + 1)
    size: 0x2000
    repeat: expr
    repeat-expr: 15
    doc: Blocks 1 to 15.
types:
  header_frame:
    seq:
      - id: magic
        contents: 'MC'
      - id: unused
        size: 125
        doc: Usually zero.
      - id: checksum
        type: u1
        doc: The XOR of the frame's first 127 bytes.
  directory_frame:
    seq:
      - id: state
        type: u4
        enum: allocation_state
      - id: save_size
        type: u4
        doc: |
          The save's size in bytes, a multiple of 0x2000. Set only in the
          entry for a save's first block; zero in the others.
      - id: next_pointer
        type: u2
        doc: The next block's number minus 1, or 0xFFFF for the last block.
      - id: filename
        type: strz
        size: 21
        encoding: ASCII
        doc: Set only in the entry for a save's first block.
      - id: unused
        type: u1
      - id: garbage
        size: 95
        doc: Usually zero.
      - id: checksum
        type: u1
        doc: The XOR of the frame's first 127 bytes.
    instances:
      has_next:
        value: next_pointer != 0xffff
      next_block:
        value: next_pointer + 1
        if: has_next
        doc: The number of the save's next block, 1 to 15.
  broken_sector_frame:
    seq:
      - id: sector
        type: u4
        doc: |
          The broken sector's number, block * 64 + frame, or 0xFFFFFFFF
          when this entry is empty.
      - id: garbage
        size: 123
      - id: checksum
        type: u1
        doc: The XOR of the frame's first 127 bytes.
    instances:
      is_used:
        value: sector != 0xffffffff
  data_block:
    params:
      - id: number
        type: u1
        doc: The block's number, 1 to 15.
    seq:
      - id: title
        type: title_frame
        if: is_first_block
      - id: icons
        size: 0x80
        repeat: expr
        repeat-expr: title.icon_frame_count
        if: is_first_block
        doc: 16x16 pixels at 4 bits per pixel, drawn with the title's palette.
      - id: data
        size-eos: true
    instances:
      entry:
        value: _root.directory[number - 1]
      is_first_block:
        value: entry.state == allocation_state::first
  title_frame:
    seq:
      - id: magic
        contents: 'SC'
      - id: icon_display
        type: u1
        enum: icon_display
      - id: block_count
        type: u1
        doc: |
          psx-spx names this "icon block count" and gives 1 or 2 as the
          usual values. On the Harvest Moon: Back to Nature card copies of
          E001 to E005, it's 4, the number of blocks the save uses. With
          the BIOS SCPH101.BIN in PCSX-Redux, the memory card screen showed
          a Harvest Moon save with 1 here as it showed the same save with 4
          (games/harvest-moon-back-to-nature, E070).
      - id: title
        size: 64
        doc: Shift-JIS text, up to 32 characters, padded with zeros.
      - id: reserved
        size: 12
      - id: pocketstation_reserved
        size: 16
      - id: palette
        type: u2
        repeat: expr
        repeat-expr: 16
        doc: The icon's 16 colors, 16 bits each.
    instances:
      icon_frame_count:
        value: |
          icon_display == icon_display::one_frame ? 1 :
          icon_display == icon_display::two_frames ? 2 :
          icon_display == icon_display::three_frames ? 3 : 0
        doc: |
          How many icon frames follow. The BIOS doesn't list a save with
          any other display value, so this spec reads no icon frames then.
enums:
  allocation_state:
    0x51: first
    0x52: middle
    0x53: last
    0xa0: free
    0xa1: deleted_first
    0xa2: deleted_middle
    0xa3: deleted_last
  icon_display:
    0x11: one_frame
    0x12: two_frames
    0x13: three_frames
