"""Tests for reading screenshot pixels and closing text boxes, on synthetic images only."""

from __future__ import annotations

import struct
import zlib

import pytest

from retrosave.redux_control import (
    CloseOptions,
    StepError,
    TextBox,
    _parser,
    close_options,
    parse_color,
    parse_pixel,
    run_step,
)
from retrosave.screen import PngError, _paeth, decode_png

BOX = (246, 205, 139)


def _chunk(kind: bytes, body: bytes) -> bytes:
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))


def _filter(kind: int, line: bytes, previous: bytes, channels: int) -> bytes:
    out = bytearray()
    for i, value in enumerate(line):
        left = line[i - channels] if i >= channels else 0
        up = previous[i]
        upper_left = previous[i - channels] if i >= channels else 0
        guess = (0, left, up, (left + up) // 2, _paeth(left, up, upper_left))[kind]
        out.append((value - guess) & 0xFF)
    return bytes(out)


def make_png(rows: list[list[tuple[int, ...]]], color_type: int = 6) -> bytes:
    """Encode rows of pixels, giving each row the next filter in turn."""
    channels = 4 if color_type == 6 else 3
    width, height = len(rows[0]), len(rows)
    raw = bytearray()
    previous = bytes(width * channels)
    for number, row in enumerate(rows):
        line = bytes(value for pixel in row for value in pixel[:channels])
        kind = number % 5
        raw += bytes([kind]) + _filter(kind, line, previous, channels)
        previous = line
    header = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header)
            + _chunk(b"IDAT", zlib.compress(bytes(raw))) + _chunk(b"IEND", b""))


def _gradient(width: int, height: int) -> list[list[tuple[int, int, int, int]]]:
    return [[((x * 37 + y) & 0xFF, (y * 53) & 0xFF, (x * y) & 0xFF, 255) for x in range(width)]
            for y in range(height)]


@pytest.mark.parametrize("color_type", [2, 6])
def test_decode_png_reverses_every_filter(color_type):
    rows = _gradient(7, 10)
    image = decode_png(make_png(rows, color_type))
    assert (image.width, image.height) == (7, 10)
    for y in range(10):
        for x in range(7):
            assert image.rgb(x, y) == rows[y][x][:3]


def test_decode_png_rejects_other_files():
    with pytest.raises(PngError):
        decode_png(b"GIF89a")
    image = decode_png(make_png(_gradient(2, 2)))
    with pytest.raises(PngError):
        image.rgb(2, 0)


def _screen(open_box: bool) -> bytes:
    rows = [[(0, 0, 0, 255)] * 4 for _ in range(3)]
    if open_box:
        rows[2] = [(*BOX, 255)] * 4
        rows[2][1] = (240, 210, 130, 255)  # within the tolerance
    return make_png(rows)


def test_text_box_needs_every_pixel():
    box = TextBox(((0, 2), (1, 2), (3, 2)), BOX)
    assert box.is_open(_screen(True))
    assert not box.is_open(_screen(False))
    assert not TextBox(((0, 2), (0, 0)), BOX).is_open(_screen(True))


class _FakeClient:
    """Shows an open box until the given number of presses have closed it.

    A second box, of `later` pages, opens `gap` frames after the first closes.
    """

    def __init__(self, pages: int, later: int = 0, gap: int = 0) -> None:
        self.pages, self.later, self.gap = pages, later, gap
        self.presses: list[tuple[str, int]] = []
        self.waits: list[int] = []
        self.closed_for = 0

    def screenshot(self) -> bytes:
        count = len(self.presses)
        if count < self.pages:
            return _screen(True)
        reopened = self.later and self.closed_for >= self.gap
        return _screen(bool(reopened) and count < self.pages + self.later)

    def tap(self, button: str, frames: int = 10) -> None:
        self.presses.append((button, frames))

    def wait_frames(self, count: int) -> None:
        self.waits.append(count)
        if len(self.presses) >= self.pages:
            self.closed_for += count


OPTIONS = CloseOptions(TextBox(((0, 2), (3, 2)), BOX), "CROSS", 3, 120)


def test_close_presses_until_the_box_is_gone():
    client = _FakeClient(pages=3)
    assert run_step(client, "close", OPTIONS) == "text box closed after 3 presses of CROSS"
    assert client.presses == [("CROSS", 3)] * 3
    assert client.waits == [120] * 3


def test_close_takes_no_press_without_a_box():
    client = _FakeClient(pages=0)
    assert run_step(client, "close:5", OPTIONS) == "text box closed after 0 presses of CROSS"
    assert client.presses == []


def test_close_stops_at_its_limit():
    client = _FakeClient(pages=10)
    with pytest.raises(StepError):
        run_step(client, "close:4", OPTIONS)
    assert len(client.presses) == 4


def test_close_settle_waits_out_a_gap_between_boxes():
    options = CloseOptions(OPTIONS.box, "CROSS", 3, 120, settle=600)
    client = _FakeClient(pages=2, later=3, gap=300)
    assert run_step(client, "close", options) == "text box closed after 5 presses of CROSS"
    after_last_press = client.waits[len(client.waits) - client.waits[::-1].index(120):]
    assert after_last_press == [30] * 20  # the last box stayed closed for the settle time
    assert run_step(_FakeClient(pages=2, later=3, gap=300), "close", OPTIONS).endswith(
        "after 2 presses of CROSS")


def test_close_needs_a_box():
    with pytest.raises(ValueError):
        run_step(_FakeClient(pages=1), "close", CloseOptions())


def test_close_options_from_the_command_line():
    args = _parser().parse_args(["close", "--box", "60,222", "--box", "160,222",
                                 "--box-color", "246,205,139", "--close-press", "circle:5"])
    options = close_options(args)
    assert options.box == TextBox(((60, 222), (160, 222)), BOX, 16)
    assert (options.button, options.frames, options.wait, options.settle) == ("CIRCLE", 5, 120, 0)
    with pytest.raises(ValueError):
        close_options(_parser().parse_args(["close", "--box", "60,222"]))
    with pytest.raises(ValueError):
        parse_pixel("60")
    with pytest.raises(ValueError):
        parse_color("246,205,300")
