import struct

import pytest

from retrosave.emulator_link import RAM_SIZE
from retrosave.show_code import main

# addiu v0, zero, 5; nop; sb v0, 0x10(a0); jr ra
CODE = struct.pack("<4I", 0x24020005, 0, 0xA0820010, 0x03E00008)
SHOWN = "010000 addiu v0, zero, 5 | 010008 sb v0, 0x10(a0) | 01000c jr ra\n"


def executable() -> bytes:
    header = bytearray(0x800)
    header[:8] = b"PS-X EXE"
    header[0x18:0x1C] = struct.pack("<I", 0x80010000)
    return bytes(header) + CODE


def dump() -> bytes:
    ram = bytearray(RAM_SIZE)
    ram[0x10000 : 0x10000 + len(CODE)] = CODE
    return bytes(ram)


@pytest.mark.parametrize(("data", "extra"), [
    (executable(), []), (dump(), []), (CODE, ["--base", "80010000"]),
])
def test_shows_the_same_code_from_each_kind_of_file(tmp_path, capsys, data, extra):
    source = tmp_path / "code.bin"
    source.write_bytes(data)
    assert main([str(source), "80010000-80010010", *extra]) == 0
    assert capsys.readouterr().out == SHOWN


def test_a_file_without_a_known_address_needs_a_base(tmp_path, capsys):
    source = tmp_path / "code.bin"
    source.write_bytes(CODE)
    assert main([str(source), "80010000-80010010"]) == 1
    assert "--base" in capsys.readouterr().err


def test_a_window_outside_the_file_is_an_error(tmp_path, capsys):
    source = tmp_path / "code.bin"
    source.write_bytes(executable())
    assert main([str(source), "80010000-80020000"]) == 1
    assert "outside the file" in capsys.readouterr().err
