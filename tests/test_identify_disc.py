"""Tests for identifying disc images, on synthetic images only."""

from __future__ import annotations

import hashlib
import io
import zlib

import pytest

from retrosave.identify_disc import (
    RAW_SECTOR_SIZE,
    SYNC_PATTERN,
    USER_DATA_SIZE,
    DiscError,
    boot_path,
    checksums,
    detect_format,
    list_directory,
    main,
    serial_from_boot,
)

ROOT_SECTOR = 18
CNF_SECTOR = 19
SECTOR_COUNT = 24


def _record(name: bytes, extent: int, size: int, directory: bool = False) -> bytes:
    """A directory record, with extent and size in both byte orders."""
    body = bytearray(33 + len(name) + (1 - len(name) % 2))
    body[0] = len(body)
    body[2:10] = extent.to_bytes(4, "little") + extent.to_bytes(4, "big")
    body[10:18] = size.to_bytes(4, "little") + size.to_bytes(4, "big")
    body[25] = 0x02 if directory else 0x00
    body[32] = len(name)
    body[33 : 33 + len(name)] = name
    return bytes(body)


def _user_sectors(cnf: bytes, volume: bytes = b"TESTDISC") -> list[bytes]:
    """The 2,048-byte user data of each sector of a small ISO 9660 volume."""
    sectors = [bytes(USER_DATA_SIZE) for _ in range(SECTOR_COUNT)]
    root = _record(b"\x00", ROOT_SECTOR, USER_DATA_SIZE, directory=True)

    pvd = bytearray(USER_DATA_SIZE)
    pvd[0] = 1
    pvd[1:6] = b"CD001"
    pvd[40:72] = volume.ljust(32, b" ")
    pvd[156 : 156 + len(root)] = root
    sectors[16] = bytes(pvd)

    terminator = bytearray(USER_DATA_SIZE)
    terminator[0] = 255
    terminator[1:6] = b"CD001"
    sectors[17] = bytes(terminator)

    directory = (
        root
        + _record(b"\x01", ROOT_SECTOR, USER_DATA_SIZE, directory=True)
        + _record(b"SLUS_999.99;1", 20, 4)
        + _record(b"SYSTEM.CNF;1", CNF_SECTOR, len(cnf))
    )
    sectors[ROOT_SECTOR] = directory.ljust(USER_DATA_SIZE, b"\x00")
    sectors[CNF_SECTOR] = cnf.ljust(USER_DATA_SIZE, b"\x00")
    return sectors


def _raw(sectors: list[bytes], mode: int = 2) -> bytes:
    """Wrap user data in raw 2,352-byte sectors, without real EDC or ECC."""
    out = bytearray()
    for data in sectors:
        header = SYNC_PATTERN + b"\x00\x02\x00" + bytes([mode])
        prefix = header + (bytes(8) if mode == 2 else b"")
        out += (prefix + data).ljust(RAW_SECTOR_SIZE, b"\x00")
    return bytes(out)


CNF = b"BOOT = cdrom:\\\\SLUS_999.99;1\r\nTCB = 4\r\nEVENT = 10\r\n"


def test_detects_raw_mode2_sectors():
    image = _raw(_user_sectors(CNF))
    fmt = detect_format(io.BytesIO(image), len(image))
    assert (fmt.sector_size, fmt.data_offset) == (2352, 24)
    assert "Mode 2" in fmt.description


def test_detects_raw_mode1_sectors():
    image = _raw(_user_sectors(CNF), mode=1)
    fmt = detect_format(io.BytesIO(image), len(image))
    assert (fmt.sector_size, fmt.data_offset) == (2352, 16)


def test_detects_user_data_sectors():
    image = b"".join(_user_sectors(CNF))
    fmt = detect_format(io.BytesIO(image), len(image))
    assert (fmt.sector_size, fmt.data_offset) == (2048, 0)


def test_rejects_a_size_that_fits_no_sector_format():
    with pytest.raises(DiscError):
        detect_format(io.BytesIO(bytes(1000)), 1000)


def test_checksums_cover_the_whole_file():
    data = bytes(range(256)) * 9000
    sums = checksums(io.BytesIO(data))
    assert sums.crc32 == f"{zlib.crc32(data):08x}"
    assert sums.md5 == hashlib.md5(data).hexdigest()
    assert sums.sha1 == hashlib.sha1(data).hexdigest()


def test_directory_skips_padding_to_the_next_sector():
    first = _record(b"A.BIN;1", 30, 10)
    second = _record(b"B.BIN;1", 31, 20)
    data = first.ljust(USER_DATA_SIZE, b"\x00") + second.ljust(USER_DATA_SIZE, b"\x00")
    assert [r.name for r in list_directory(data)] == ["A.BIN;1", "B.BIN;1"]
    assert list_directory(data)[1].extent == 31


def test_boot_path_and_serial():
    path = boot_path(CNF.decode())
    assert path == "cdrom:\\\\SLUS_999.99;1"
    assert serial_from_boot(path) == "SLUS-99999"
    assert serial_from_boot("cdrom:\\MAIN.EXE;1") is None
    assert boot_path("TCB = 4\n") is None


@pytest.mark.parametrize("image", [_raw(_user_sectors(CNF)), b"".join(_user_sectors(CNF))])
def test_command_line_reports_the_disc(tmp_path, capsys, image):
    path = tmp_path / "disc.bin"
    path.write_bytes(image)
    assert main([str(path)]) == 0
    out = capsys.readouterr().out
    assert f"size: {len(image)} bytes" in out
    assert f"crc32: {zlib.crc32(image):08x}" in out
    assert f"sectors: {SECTOR_COUNT}" in out
    assert "volume: TESTDISC" in out
    assert "boot: cdrom:\\\\SLUS_999.99;1" in out
    assert "serial: SLUS-99999" in out


def test_command_line_reports_a_missing_system_cnf(tmp_path, capsys):
    sectors = _user_sectors(CNF)
    sectors[ROOT_SECTOR] = sectors[ROOT_SECTOR].replace(b"SYSTEM.CNF", b"OTHER1.TXT")
    path = tmp_path / "disc.iso"
    path.write_bytes(b"".join(sectors))
    assert main([str(path)]) == 1
    assert "no SYSTEM.CNF" in capsys.readouterr().err
