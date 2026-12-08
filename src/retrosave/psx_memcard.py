"""Read saves from a raw PlayStation memory card image.

The layout follows the "Memory Card Data Format" section of psx-spx:
https://psx-spx.consoledev.net/controllersandmemorycards/

A raw image (such as DuckStation's .mcd) is 16 blocks of 8 KiB. Block 0 is
the directory; blocks 1 to 15 hold the saves. Each block is 64 frames of
128 bytes. A save is the chain of blocks that starts at a directory entry
marked "first block" and follows each entry's pointer to the next block.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field

CARD_SIZE = 0x20000
BLOCK_SIZE = 0x2000
FRAME_SIZE = 0x80
FRAMES_PER_BLOCK = BLOCK_SIZE // FRAME_SIZE
BLOCK_COUNT = CARD_SIZE // BLOCK_SIZE
DIRECTORY_ENTRIES = BLOCK_COUNT - 1

STATE_FIRST = 0x51
STATE_MIDDLE = 0x52
STATE_LAST = 0x53
STATE_FREE = 0xA0
STATES_DELETED = (0xA1, 0xA2, 0xA3)

NO_NEXT_BLOCK = 0xFFFF

BROKEN_LIST_FIRST_FRAME = 16
BROKEN_LIST_LENGTH = 20
REPLACEMENT_FIRST_FRAME = 36
NO_BROKEN_SECTOR = 0xFFFFFFFF


class CardError(ValueError):
    """The card image can't be read as a PlayStation memory card."""


@dataclass(frozen=True)
class DirectoryEntry:
    """One directory frame: block 0, frames 1 to 15."""

    block: int
    """The data block this entry describes, 1 to 15."""
    state: int
    size: int
    next_block: int | None
    """The next data block of the save, 1 to 15, or None for the last one."""
    filename: str
    checksum_ok: bool


@dataclass
class Save:
    """A save on the card: its name, declared size, and blocks in order."""

    filename: str
    size: int
    blocks: list[int]


@dataclass
class Card:
    data: bytes
    """The card bytes, with any broken sectors replaced by their spare data."""
    entries: list[DirectoryEntry]
    saves: list[Save]
    warnings: list[str] = field(default_factory=list)

    def find_save(self, filename: str | None = None) -> Save:
        """Return the save with this filename, or the only save if none is named."""
        if filename is None:
            if len(self.saves) != 1:
                names = ", ".join(s.filename for s in self.saves) or "none"
                raise CardError(
                    f"the card holds {len(self.saves)} saves ({names}); name one"
                )
            return self.saves[0]
        for save in self.saves:
            if save.filename == filename:
                return save
        raise CardError(f"no save named {filename!r} on the card")

    def save_bytes(self, save: Save) -> bytes:
        """Return the save's blocks joined in chain order.

        Offset 0 is the start of the save's first block, its title frame.
        """
        return b"".join(
            self.data[b * BLOCK_SIZE : (b + 1) * BLOCK_SIZE] for b in save.blocks
        )


def frame_checksum(frame: bytes) -> int:
    """XOR of the frame's first 127 bytes, as stored in its last byte."""
    value = 0
    for byte in frame[: FRAME_SIZE - 1]:
        value ^= byte
    return value


def _frame(data: bytes, block: int, frame: int) -> bytes:
    start = block * BLOCK_SIZE + frame * FRAME_SIZE
    return data[start : start + FRAME_SIZE]


def _replace_broken_sectors(data: bytes, warnings: list[str]) -> bytes:
    result = bytearray(data)
    for n in range(BROKEN_LIST_LENGTH):
        entry = _frame(data, 0, BROKEN_LIST_FIRST_FRAME + n)
        (sector,) = struct.unpack_from("<I", entry, 0)
        if sector == NO_BROKEN_SECTOR:
            continue
        if not FRAMES_PER_BLOCK <= sector < BLOCK_COUNT * FRAMES_PER_BLOCK:
            warnings.append(
                f"broken sector list entry {n} names sector {sector:#x}, "
                "which isn't a data sector; ignored"
            )
            continue
        spare = _frame(data, 0, REPLACEMENT_FIRST_FRAME + n)
        start = sector * FRAME_SIZE
        result[start : start + FRAME_SIZE] = spare
        warnings.append(
            f"sector {sector:#x} is listed as broken; used its spare data from "
            f"block 0, frame {REPLACEMENT_FIRST_FRAME + n}"
        )
    return bytes(result)


def _read_entry(data: bytes, block: int) -> DirectoryEntry:
    frame = _frame(data, 0, block)
    state, size, next_pointer = struct.unpack_from("<IIH", frame, 0)
    raw_name = frame[0x0A:0x1F].split(b"\x00", 1)[0]
    return DirectoryEntry(
        block=block,
        state=state,
        size=size,
        next_block=None if next_pointer == NO_NEXT_BLOCK else next_pointer + 1,
        filename=raw_name.decode("ascii", errors="replace"),
        checksum_ok=frame_checksum(frame) == frame[FRAME_SIZE - 1],
    )


def _follow_chain(
    first: DirectoryEntry, entries: dict[int, DirectoryEntry], warnings: list[str]
) -> list[int]:
    blocks = [first.block]
    entry = first
    while entry.next_block is not None:
        nxt = entry.next_block
        if nxt not in entries:
            raise CardError(
                f"save {first.filename!r}: block {entry.block} points to "
                f"block {nxt}, which doesn't exist"
            )
        if nxt in blocks:
            raise CardError(
                f"save {first.filename!r}: the block chain loops back to block {nxt}"
            )
        entry = entries[nxt]
        if entry.state not in (STATE_MIDDLE, STATE_LAST):
            raise CardError(
                f"save {first.filename!r}: block {nxt} has state "
                f"{entry.state:#x}, not a middle or last block"
            )
        blocks.append(nxt)
    if len(blocks) > 1 and entry.state != STATE_LAST:
        warnings.append(
            f"save {first.filename!r}: its last block, {entry.block}, has state "
            f"{entry.state:#x} instead of {STATE_LAST:#x}"
        )
    if first.size != len(blocks) * BLOCK_SIZE:
        warnings.append(
            f"save {first.filename!r}: the directory gives a size of "
            f"{first.size} bytes, but the chain has {len(blocks)} blocks "
            f"({len(blocks) * BLOCK_SIZE} bytes)"
        )
    return blocks


def read_card(data: bytes) -> Card:
    """Parse a raw 128 KiB card image and list the saves on it.

    Problems that leave the saves readable, such as a wrong frame checksum,
    become warnings. Problems that make a save unreadable raise CardError.
    """
    if len(data) != CARD_SIZE:
        raise CardError(
            f"a raw card image is {CARD_SIZE} bytes, but this file is {len(data)}"
        )
    header = _frame(data, 0, 0)
    if header[:2] != b"MC":
        raise CardError("the card doesn't start with the ID 'MC'")

    warnings: list[str] = []
    if frame_checksum(header) != header[FRAME_SIZE - 1]:
        warnings.append("the header frame's checksum doesn't match")

    data = _replace_broken_sectors(data, warnings)

    entries = [_read_entry(data, block) for block in range(1, BLOCK_COUNT)]
    for entry in entries:
        if not entry.checksum_ok:
            warnings.append(
                f"the directory entry for block {entry.block} has a checksum "
                "that doesn't match"
            )
    by_block = {entry.block: entry for entry in entries}

    saves = [
        Save(entry.filename, entry.size, _follow_chain(entry, by_block, warnings))
        for entry in entries
        if entry.state == STATE_FIRST
    ]
    return Card(data=data, entries=entries, saves=saves, warnings=warnings)
