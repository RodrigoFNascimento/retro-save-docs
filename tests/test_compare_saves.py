"""Tests for comparing saves, on synthetic bytes only."""

from __future__ import annotations

from retrosave.compare_saves import Run, changed_runs, count_changed, main
from retrosave.psx_memcard import BLOCK_SIZE
from test_psx_memcard import add_save, blank_card


def test_identical_inputs_have_no_runs():
    data = bytes(range(256))
    assert changed_runs(data, data) == []
    assert count_changed(data, data) == 0


def test_groups_adjacent_changes_into_runs():
    old = bytes(32)
    new = bytearray(old)
    new[3] = 1
    new[4] = 2
    new[5] = 3
    new[10] = 9
    new[31] = 7
    assert changed_runs(old, bytes(new)) == [Run(3, 6), Run(10, 11), Run(31, 32)]
    assert count_changed(old, bytes(new)) == 5


def test_gap_joins_nearby_runs():
    old = bytes(16)
    new = bytearray(old)
    new[2] = 1
    new[5] = 1
    new[9] = 1
    assert changed_runs(old, bytes(new), gap=2) == [Run(2, 6), Run(9, 10)]
    assert changed_runs(old, bytes(new), gap=3) == [Run(2, 10)]


def test_compares_only_the_common_length():
    assert changed_runs(b"\x00\x01", b"\x00\x02\x03\x04") == [Run(1, 2)]


def test_command_line_lists_runs_with_offsets(tmp_path, capsys):
    old = bytearray(0x400)
    new = bytearray(old)
    new[0x39E:0x3A2] = b"\x2c\x01\x00\x00"
    old[0x39E:0x3A2] = b"\xf4\x01\x00\x00"
    (tmp_path / "old.bin").write_bytes(bytes(old))
    (tmp_path / "new.bin").write_bytes(bytes(new))

    assert main([str(tmp_path / "old.bin"), str(tmp_path / "new.bin")]) == 0
    out = capsys.readouterr().out
    assert "0x0039e\t    1 bytes\tF4 -> 2C" in out
    assert "1 of 1024 bytes differ, in 1 run" in out


def test_command_line_start_and_length(tmp_path, capsys):
    old = bytes(0x100)
    new = bytearray(old)
    new[0x10] = 1
    new[0x80] = 1
    (tmp_path / "old.bin").write_bytes(old)
    (tmp_path / "new.bin").write_bytes(bytes(new))

    args = [str(tmp_path / "old.bin"), str(tmp_path / "new.bin")]
    assert main(args + ["--start", "0x40", "--length", "0x80"]) == 0
    out = capsys.readouterr().out
    assert "0x00080\t" in out
    assert "0x00010" not in out
    assert "1 of 128 bytes differ" in out
    assert "from offset 0x40 to 0xbf" in out


def test_command_line_shortens_long_runs(tmp_path, capsys):
    (tmp_path / "old.bin").write_bytes(bytes(40))
    (tmp_path / "new.bin").write_bytes(b"\xff" * 40)
    assert main([str(tmp_path / "old.bin"), str(tmp_path / "new.bin"), "--max-bytes", "4"]) == 0
    assert "00 00 00 00 ... (+36) -> FF FF FF FF ... (+36)" in capsys.readouterr().out


def test_command_line_reads_the_save_from_card_images(tmp_path, capsys):
    old_card = blank_card()
    add_save(old_card, "SAVE", [5, 2])
    new_card = bytearray(old_card)
    new_card[2 * BLOCK_SIZE + 0x10] ^= 0xFF
    (tmp_path / "old.mcd").write_bytes(bytes(old_card))
    (tmp_path / "new.mcd").write_bytes(bytes(new_card))
    args = [str(tmp_path / "old.mcd"), str(tmp_path / "new.mcd")]

    assert main(args) == 0
    out = capsys.readouterr().out
    assert "card image, save SAVE (16384 bytes)" in out
    assert f"{BLOCK_SIZE + 0x10:#07x}\t" in out

    assert main(args + ["--raw"]) == 0
    assert f"{2 * BLOCK_SIZE + 0x10:#07x}\t" in capsys.readouterr().out


def test_command_line_warns_on_different_sizes(tmp_path, capsys):
    (tmp_path / "old.bin").write_bytes(bytes(8))
    (tmp_path / "new.bin").write_bytes(bytes(12))
    assert main([str(tmp_path / "old.bin"), str(tmp_path / "new.bin")]) == 0
    captured = capsys.readouterr()
    assert "differ in size" in captured.err
    assert "0 of 8 bytes differ, in 0 runs" in captured.out


def test_command_line_errors(tmp_path, capsys):
    (tmp_path / "a.bin").write_bytes(bytes(8))
    args = [str(tmp_path / "a.bin"), str(tmp_path / "a.bin")]
    assert main(args + ["--start", "0x10"]) == 1
    assert "no bytes to compare" in capsys.readouterr().err
    assert main([str(tmp_path / "a.bin"), str(tmp_path / "missing.bin")]) == 1
