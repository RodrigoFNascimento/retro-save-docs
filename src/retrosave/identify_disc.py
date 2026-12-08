"""Identify a PlayStation disc image, for matching against Redump.

Usage:
    identify-disc IMAGE

Reports the image's size, its sector format, its CRC-32, MD5, and SHA-1 over
the whole file, the volume identifier, and the serial that its SYSTEM.CNF
boots. Hash the track file as it is: Redump lists checksums of raw tracks, and
a converted image won't match.

The sector layout follows the psx-spx CDROM disk format chapter, and the file
system follows its ISO 9660 volume and directory descriptor sections:
https://psx-spx.consoledev.net/cdromformat/
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

RAW_SECTOR_SIZE = 2352
USER_DATA_SIZE = 2048
SYNC_PATTERN = b"\x00" + b"\xff" * 10 + b"\x00"
MODE_OFFSET = 15
MODE1_DATA_OFFSET = 16
MODE2_FORM1_DATA_OFFSET = 24

PRIMARY_VOLUME_SECTOR = 16
VOLUME_TYPE_PRIMARY = 1
VOLUME_TYPE_TERMINATOR = 255
STANDARD_ID = b"CD001"
VOLUME_ID = slice(40, 72)
ROOT_RECORD_OFFSET = 156

FLAG_DIRECTORY = 0x02
HASH_CHUNK = 1 << 20


class DiscError(Exception):
    """The image can't be read as a disc with an ISO 9660 file system."""


@dataclass(frozen=True)
class SectorFormat:
    """How the image stores each sector."""

    sector_size: int
    data_offset: int
    description: str


@dataclass(frozen=True)
class Checksums:
    crc32: str
    md5: str
    sha1: str


@dataclass(frozen=True)
class DirectoryRecord:
    name: str
    extent: int
    size: int
    is_directory: bool


def detect_format(image: BinaryIO, size: int) -> SectorFormat:
    """Tell raw 2,352-byte sectors from 2,048-byte user data sectors.

    A raw image divides evenly by 2,352 and its first sector starts with the
    CD sync pattern. The mode byte of that sector says where user data starts.
    """
    image.seek(0)
    first = image.read(RAW_SECTOR_SIZE)
    if size % RAW_SECTOR_SIZE == 0 and first.startswith(SYNC_PATTERN):
        mode = first[MODE_OFFSET]
        if mode == 1:
            return SectorFormat(RAW_SECTOR_SIZE, MODE1_DATA_OFFSET, "raw 2352-byte sectors, Mode 1")
        if mode == 2:
            return SectorFormat(
                RAW_SECTOR_SIZE, MODE2_FORM1_DATA_OFFSET, "raw 2352-byte sectors, Mode 2"
            )
        raise DiscError(f"the first sector has mode {mode}, not 1 or 2")
    if size % USER_DATA_SIZE == 0:
        return SectorFormat(USER_DATA_SIZE, 0, "2048-byte user data sectors, no sync or headers")
    raise DiscError(
        f"the size, {size} bytes, divides evenly by neither {RAW_SECTOR_SIZE} "
        f"nor {USER_DATA_SIZE}"
    )


def checksums(image: BinaryIO) -> Checksums:
    """CRC-32, MD5, and SHA-1 over the whole file, as Redump lists them."""
    image.seek(0)
    crc = 0
    md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    while chunk := image.read(HASH_CHUNK):
        crc = zlib.crc32(chunk, crc)
        md5.update(chunk)
        sha1.update(chunk)
    return Checksums(f"{crc:08x}", md5.hexdigest(), sha1.hexdigest())


def read_sector(image: BinaryIO, fmt: SectorFormat, lba: int) -> bytes:
    """The 2,048 bytes of user data in logical sector `lba`."""
    image.seek(lba * fmt.sector_size + fmt.data_offset)
    data = image.read(USER_DATA_SIZE)
    if len(data) != USER_DATA_SIZE:
        raise DiscError(f"sector {lba} is past the end of the image")
    return data


def read_extent(image: BinaryIO, fmt: SectorFormat, extent: int, size: int) -> bytes:
    """The `size` bytes of a file or directory that starts at sector `extent`."""
    sectors = -(-size // USER_DATA_SIZE)
    data = b"".join(read_sector(image, fmt, extent + n) for n in range(sectors))
    return data[:size]


def parse_record(record: bytes) -> DirectoryRecord:
    """Read a directory record's extent, size, flags, and name.

    The extent and size are stored in both byte orders; this reads the
    little-endian copy. A file name ends with its version, such as ";1".
    """
    if len(record) < 34:
        raise DiscError("a directory record is shorter than 34 bytes")
    name_length = record[32]
    raw_name = record[33 : 33 + name_length]
    if raw_name in (b"\x00", b"\x01"):
        name = "." if raw_name == b"\x00" else ".."
    else:
        name = raw_name.decode("ascii", errors="replace")
    return DirectoryRecord(
        name=name,
        extent=int.from_bytes(record[2:6], "little"),
        size=int.from_bytes(record[10:14], "little"),
        is_directory=bool(record[25] & FLAG_DIRECTORY),
    )


def list_directory(data: bytes) -> list[DirectoryRecord]:
    """The records in a directory's data.

    Records don't cross sector boundaries: a length byte of 0 means the rest
    of the sector is padding.
    """
    records = []
    offset = 0
    while offset < len(data):
        length = data[offset]
        if length == 0:
            offset = (offset // USER_DATA_SIZE + 1) * USER_DATA_SIZE
            continue
        records.append(parse_record(data[offset : offset + length]))
        offset += length
    return records


def read_primary_volume(image: BinaryIO, fmt: SectorFormat) -> tuple[str, DirectoryRecord]:
    """The volume identifier and root directory record of sector 16."""
    descriptor = read_sector(image, fmt, PRIMARY_VOLUME_SECTOR)
    if descriptor[1:6] != STANDARD_ID:
        raise DiscError(f"sector {PRIMARY_VOLUME_SECTOR} isn't an ISO 9660 volume descriptor")
    if descriptor[0] != VOLUME_TYPE_PRIMARY:
        raise DiscError(
            f"sector {PRIMARY_VOLUME_SECTOR} has descriptor type {descriptor[0]}, "
            f"not a primary volume descriptor"
        )
    volume_id = descriptor[VOLUME_ID].decode("ascii", errors="replace").rstrip(" ")
    root = parse_record(descriptor[ROOT_RECORD_OFFSET : ROOT_RECORD_OFFSET + 34])
    return volume_id, root


def find_file(records: list[DirectoryRecord], name: str) -> DirectoryRecord | None:
    """The file named `name`, ignoring case and the version suffix."""
    for record in records:
        if record.is_directory:
            continue
        if record.name.split(";")[0].upper() == name.upper():
            return record
    return None


def boot_path(system_cnf: str) -> str | None:
    """The path on the BOOT line, such as cdrom:\\SLUS_011.15;1."""
    for line in system_cnf.splitlines():
        match = re.match(r"\s*BOOT\s*=\s*(\S+)", line, re.IGNORECASE)
        if match:
            return match.group(1)
    return None


def serial_from_boot(path: str) -> str | None:
    """Turn a boot file name such as SLUS_011.15 into a serial, SLUS-01115.

    The disc's serial is not stored as such; this reads the usual naming of
    the boot file, so check the result against the disc database.
    """
    name = re.split(r"[\\/:]", path)[-1].split(";")[0]
    match = re.fullmatch(r"([A-Za-z]{4})_(\d{3})\.(\d{2})", name)
    if not match:
        return None
    prefix, first, second = match.groups()
    return f"{prefix.upper()}-{first}{second}"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="identify-disc",
        description="Identify a PlayStation disc image, for matching against Redump.",
    )
    parser.add_argument(
        "image", type=Path, help="the disc image's data track, such as a .bin or .iso file"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        size = args.image.stat().st_size
        with args.image.open("rb") as image:
            print(f"file: {args.image}")
            print(f"size: {size} bytes")
            sums = checksums(image)
            print(f"crc32: {sums.crc32}")
            print(f"md5: {sums.md5}")
            print(f"sha1: {sums.sha1}")

            fmt = detect_format(image, size)
            print(f"format: {fmt.description}")
            print(f"sectors: {size // fmt.sector_size}")

            volume_id, root = read_primary_volume(image, fmt)
            print(f"volume: {volume_id}")
            records = list_directory(read_extent(image, fmt, root.extent, root.size))
            cnf = find_file(records, "SYSTEM.CNF")
            if cnf is None:
                raise DiscError("the root directory has no SYSTEM.CNF")
            text = read_extent(image, fmt, cnf.extent, cnf.size).decode("ascii", errors="replace")
            path = boot_path(text)
            if path is None:
                raise DiscError("SYSTEM.CNF has no BOOT line")
            print(f"boot: {path}")
            serial = serial_from_boot(path)
            if serial is None:
                print(
                    "warning: the boot file name doesn't follow the usual "
                    "serial pattern, such as SLUS_011.15",
                    file=sys.stderr,
                )
            else:
                print(f"serial: {serial}")
        return 0
    except (DiscError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
