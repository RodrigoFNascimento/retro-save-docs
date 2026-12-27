"""Tests for reading RAM from a DuckStation save state, on synthetic states."""

from __future__ import annotations

import struct

import pytest

from retrosave.duckstation_state import BUS_TAG, DATA_HEADER, StateError, state_ram
from retrosave.emulator_link import RAM_SIZE
from retrosave.snapshot_ram import main

zstd = pytest.importorskip("compression.zstd")

RAM = bytes(range(256)) * (RAM_SIZE // 256)


def make_state(ram: bytes = RAM, version: int = 109, compression: int = 2, tag: bytes = BUS_TAG,
               size_error: int = 0) -> bytes:
    data = b"\x03\0\0\0CPU" + bytes(100) + tag + bytes(15 * 4) + ram
    data += b"\x03\0\0\0DMA" if len(ram) == RAM_SIZE else b""
    packed = zstd.compress(data)
    header = bytearray(DATA_HEADER + 16)
    header[:8] = b"DUCC" + struct.pack("<I", version)
    picture = b"a screenshot"
    struct.pack_into("<4I", header, DATA_HEADER, compression, len(packed), len(data) + size_error,
                     len(header) + len(picture))
    return bytes(header) + picture + packed


def test_reads_ram_from_a_state():
    assert state_ram(make_state()) == RAM


@pytest.mark.parametrize("state, message", [
    (b"not a state", "not a DuckStation"),
    (make_state(version=110), "version 110 wasn't tested"),
    (make_state(compression=1), "compression 1"),
    (make_state(size_error=1), "the header gives"),
    (make_state()[:-10], "ends before"),
    (make_state(ram=RAM[:-1]), "no whole copy"),
    (make_state(tag=b"\x03\0\0\0Bus\0\0\x80\0"), "no whole copy"),
])
def test_refuses_what_it_cant_read(state, message):
    with pytest.raises(StateError, match=message):
        state_ram(state)


def test_snapshot_ram_takes_a_state_file(tmp_path, capsys):
    (tmp_path / "a.sav").write_bytes(make_state())
    assert main([str(tmp_path / "out"), "first", "--state", str(tmp_path / "a.sav")]) == 0
    assert (tmp_path / "out" / "001-first.bin").read_bytes() == RAM
    (tmp_path / "b.sav").write_bytes(b"junk")
    assert main([str(tmp_path / "out"), "second", "--state", str(tmp_path / "b.sav")]) == 1
    assert "not a DuckStation" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        main([str(tmp_path / "out"), "x", "--state", str(tmp_path / "a.sav"), "--port", "1"])
