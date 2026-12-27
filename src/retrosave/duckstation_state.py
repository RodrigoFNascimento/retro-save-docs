"""Read the PlayStation's main RAM from a DuckStation save state file.

A state file starts with DUCC and its version. The header's words at 0xC8 give
the state data's compression, its compressed and full sizes, and where it
starts. Inside the data, the section named Bus holds the size of RAM, 15 more
words, and then RAM itself. The layout comes from comparing state files with
RAM dumps of the same games, on version 109 only, so other versions are refused.
"""

from __future__ import annotations

import struct

from retrosave.emulator_link import RAM_SIZE

MAGIC = b"DUCC"
TESTED_VERSIONS = (109,)  # DuckStation 0.1-13119
DATA_HEADER = 0xC8  # compression, compressed size, full size, file offset
ZSTANDARD = 2
BUS_TAG = b"\x03\0\0\0Bus" + struct.pack("<I", RAM_SIZE)
RAM_AFTER_TAG = 7 + 16 * 4  # the tag, the size of RAM, and 15 more words


class StateError(ValueError):
    """The file isn't a save state that this module can read."""


def _decompress(data: bytes) -> bytes:
    try:
        from compression import zstd
    except ImportError as error:
        raise StateError("reading a save state needs Python 3.14 or later, for its "
                         "compression.zstd module") from error
    try:
        return zstd.decompress(data)
    except zstd.ZstdError as error:
        raise StateError(f"the state data doesn't decompress: {error}") from error


def state_ram(state: bytes) -> bytes:
    """The 2 MiB of main RAM in a DuckStation save state file's bytes."""
    if not state.startswith(MAGIC) or len(state) < DATA_HEADER + 16:
        raise StateError("not a DuckStation save state")
    version, = struct.unpack_from("<I", state, 4)
    if version not in TESTED_VERSIONS:
        raise StateError(f"state version {version} wasn't tested, only "
                         f"{', '.join(map(str, TESTED_VERSIONS))}: check where RAM starts in it first")
    compression, packed, size, start = struct.unpack_from("<4I", state, DATA_HEADER)
    if compression != ZSTANDARD:
        raise StateError(f"the state data has compression {compression}, not {ZSTANDARD}, Zstandard")
    if start + packed > len(state):
        raise StateError("the file ends before its state data does")
    data = _decompress(state[start : start + packed])
    if len(data) != size:
        raise StateError(f"the state data has {len(data)} bytes, not the {size} that the header gives")
    tag = data.find(BUS_TAG)
    ram = data[tag + RAM_AFTER_TAG :][:RAM_SIZE] if tag >= 0 else b""
    if len(ram) != RAM_SIZE:
        raise StateError("the state data has no whole copy of RAM")
    return ram
