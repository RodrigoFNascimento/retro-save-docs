"""Read pixels from an emulator's PNG screenshot, without Pillow.

PCSX-Redux saves its screenshots as 8-bit RGBA PNG files. This module decodes
8-bit RGB and RGBA PNG files that aren't interlaced, which covers them. It
also joins screenshots into one contact sheet.
"""

from __future__ import annotations

import struct
import zlib
from dataclasses import dataclass

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHANNELS = {2: 3, 6: 4}  # PNG color type: bytes per pixel at 8 bits


class PngError(ValueError):
    """The data isn't a PNG file that this module can read."""


@dataclass(frozen=True)
class Image:
    width: int
    height: int
    channels: int
    pixels: bytes  # rows of width * channels bytes, top to bottom

    def rgb(self, x: int, y: int) -> tuple[int, int, int]:
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise PngError(f"pixel ({x}, {y}) is outside the {self.width}x{self.height} image")
        start = (y * self.width + x) * self.channels
        r, g, b = self.pixels[start : start + 3]
        return r, g, b


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def _unfilter(raw: bytes, width: int, height: int, channels: int) -> bytes:
    stride = width * channels
    if len(raw) != height * (stride + 1):
        raise PngError("the image data has the wrong size")
    out = bytearray()
    previous = bytearray(stride)
    for row in range(height):
        start = row * (stride + 1)
        kind = raw[start]
        line = bytearray(raw[start + 1 : start + 1 + stride])
        for i in range(stride):
            left = line[i - channels] if i >= channels else 0
            up = previous[i]
            if kind == 1:
                line[i] = (line[i] + left) & 0xFF
            elif kind == 2:
                line[i] = (line[i] + up) & 0xFF
            elif kind == 3:
                line[i] = (line[i] + (left + up) // 2) & 0xFF
            elif kind == 4:
                upper_left = previous[i - channels] if i >= channels else 0
                line[i] = (line[i] + _paeth(left, up, upper_left)) & 0xFF
            elif kind != 0:
                raise PngError(f"unknown row filter {kind}")
        out += line
        previous = line
    return bytes(out)


def decode_png(data: bytes) -> Image:
    """Decode an 8-bit RGB or RGBA PNG file that isn't interlaced."""
    if not data.startswith(PNG_SIGNATURE):
        raise PngError("not a PNG file")
    position = len(PNG_SIGNATURE)
    header = None
    compressed = bytearray()
    while position + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[position : position + 8])
        body = data[position + 8 : position + 8 + length]
        position += 12 + length
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            compressed += body
        elif kind == b"IEND":
            break
    if header is None:
        raise PngError("the PNG file has no header")
    width, height, depth, color, _, _, interlace = header
    if depth != 8 or color not in CHANNELS or interlace:
        raise PngError(f"unsupported PNG: depth {depth}, color type {color}, interlace {interlace}")
    try:
        raw = zlib.decompress(bytes(compressed))
    except zlib.error as error:
        raise PngError(f"the image data doesn't decompress: {error}") from error
    channels = CHANNELS[color]
    return Image(width, height, channels, _unfilter(raw, width, height, channels))


def encode_png(image: Image) -> bytes:
    """Encode an image as a PNG file, with no row filters."""
    stride = image.width * image.channels
    raw = b"".join(
        b"\0" + image.pixels[row * stride : (row + 1) * stride] for row in range(image.height)
    )
    color = next(kind for kind, count in CHANNELS.items() if count == image.channels)

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    header = struct.pack(">IIBBBBB", image.width, image.height, 8, color, 0, 0, 0)
    return PNG_SIGNATURE + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def contact_sheet(images: list[Image], columns: int = 4) -> Image:
    """Join images in reading order on one RGB sheet, each in a cell of the largest one's size."""
    if not images or columns < 1:
        raise PngError("a contact sheet needs at least one image and one column")
    columns = min(columns, len(images))
    width, height = max(i.width for i in images), max(i.height for i in images)
    rows = -(-len(images) // columns)
    stride = columns * width * 3
    out = bytearray(stride * rows * height)
    for number, image in enumerate(images):
        left, top = number % columns * width * 3, number // columns * height
        size = image.width * image.channels
        for y in range(image.height):
            line = image.pixels[y * size : (y + 1) * size]
            start = (top + y) * stride + left
            for channel in range(3):
                out[start + channel : start + image.width * 3 : 3] = line[channel :: image.channels]
    return Image(columns * width, rows * height, 3, bytes(out))
