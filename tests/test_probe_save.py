"""Tests for watching a save's copy in RAM, with a fake emulator."""

from __future__ import annotations

from retrosave.probe_save import Probe, SaveCopy, changes
from retrosave.screen import contact_sheet, decode_png, encode_png
from test_screen import make_png

COPY = SaveCopy(0x80100000, 0x200, 0x1800, ((0x210, 0x21F),))


class FakeClient:
    """Each tap adds 1 to a byte that counts and to a byte that is noise."""

    def __init__(self) -> None:
        self.ram = bytearray(COPY.size)

    def read(self, address: int, size: int = 4) -> bytes:
        assert size <= 0x1000
        start = address - COPY.address
        return bytes(self.ram[start : start + size])

    def tap(self, button: str, frames: int = 10, settle: int = 2) -> None:
        self.ram[0x1700] += 1
        self.ram[0x10] += 1

    def screenshot(self) -> bytes:
        return make_png([[(1, 2, 3, 255)] * 2] * 2)


def test_changes_leave_out_the_noise_unless_asked():
    old, new = bytes(0x20), bytes([1] + [0] * 0xF + [2] + [0] * 0xF)
    assert changes(COPY, old, new) == [(0x200, 0, 1)]
    assert changes(COPY, old, new, noise=True) == [(0x200, 0, 1), (0x210, 0, 2)]


def test_talk_reports_each_change_by_save_offset_and_takes_shots():
    lines: list[str] = []
    probe = Probe(FakeClient(), COPY, log=lines.append)
    probe.run("talk:10")
    probe.run("shot")
    assert lines[0] == "talk 1: 0x1900:00>01"
    assert lines[-1] == "talk 10: 0x1900:09>0a"
    assert len(probe.shots) == 2


def test_a_contact_sheet_survives_a_round_trip_through_png():
    red = decode_png(make_png([[(255, 0, 0, 255)] * 3] * 2))
    blue = decode_png(make_png([[(0, 0, 255)] * 2] * 2, color_type=2))
    sheet = decode_png(encode_png(contact_sheet([red, blue, red], columns=2)))
    assert (sheet.width, sheet.height) == (6, 4)
    assert sheet.rgb(2, 1) == (255, 0, 0)
    assert sheet.rgb(3, 0) == (0, 0, 255)
    assert sheet.rgb(5, 0) == (0, 0, 0)
    assert sheet.rgb(0, 3) == (255, 0, 0)
