"""Talk to a running emulator: DuckStation's GDB server or PCSX-Redux's web server.

Both clients read and write the PlayStation's 2 MiB of main RAM. The PCSX-Redux
client also presses buttons and counts frames, through the fixed endpoints that
the control script `lua/pcsx_redux_control.lua` adds to its web server.
"""

from __future__ import annotations

import re
import socket
import time
import urllib.parse
import urllib.request
import uuid

RAM_BASE = 0x80000000
RAM_SIZE = 0x200000

DUCKSTATION_GDB_PORT = 2345
REDUX_WEB_PORT = 8080

# Button names are checked by the control script against PCSX-Redux's own
# PCSX.CONSTS.PAD.BUTTON table. These were confirmed to work.
TESTED_BUTTONS = ("START", "CROSS", "CIRCLE", "SQUARE", "TRIANGLE", "UP", "DOWN", "LEFT", "RIGHT")


class LinkError(Exception):
    """The emulator refused a request or didn't answer as expected."""


def ram_offset(address: int) -> int:
    """Turn a RAM address, such as 0x80071A5C, into an offset in a 2 MiB dump."""
    offset = address & 0x1FFFFFFF
    if offset >= RAM_SIZE:
        raise ValueError(f"address {address:#x} is outside main RAM")
    return offset


def parse_number(text: str) -> int:
    """Read a decimal or 0x hexadecimal number from the command line."""
    return int(text, 0)


class GdbClient:
    """A minimal client for the GDB remote serial protocol.

    Connecting to DuckStation's GDB server pauses the game. Call resume()
    before closing to let it run again.
    """

    CHUNK = 0x800

    def __init__(self, host: str = "127.0.0.1", port: int = DUCKSTATION_GDB_PORT,
                 timeout: float = 5.0) -> None:
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._buffer = b""

    def close(self) -> None:
        self._sock.close()

    def __enter__(self) -> GdbClient:
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    @staticmethod
    def frame(data: bytes) -> bytes:
        """Wrap a command in a packet: $data#checksum."""
        return b"$" + data + b"#" + b"%02x" % (sum(data) & 0xFF)

    def _send(self, data: bytes) -> None:
        self._sock.sendall(self.frame(data))

    def _receive(self) -> bytes:
        while True:
            start = self._buffer.find(b"$")
            end = self._buffer.find(b"#", start + 1) if start >= 0 else -1
            if start >= 0 and end >= 0 and len(self._buffer) >= end + 3:
                data = self._buffer[start + 1 : end]
                checksum = self._buffer[end + 1 : end + 3]
                self._buffer = self._buffer[end + 3 :]
                if int(checksum, 16) != sum(data) & 0xFF:
                    self._sock.sendall(b"-")
                    raise LinkError("a reply's checksum doesn't match")
                self._sock.sendall(b"+")
                return data
            chunk = self._sock.recv(65536)
            if not chunk:
                raise LinkError("the GDB server closed the connection")
            self._buffer += chunk

    def command(self, text: str) -> bytes:
        """Send one command and return the reply's data."""
        self._send(text.encode("ascii"))
        return self._receive()

    def halt_reason(self) -> bytes:
        return self.command("?")

    @staticmethod
    def _is_error(reply: bytes) -> bool:
        # An error reply is E followed by two hex digits. Memory data can also
        # start with E, so check the length too.
        return len(reply) == 3 and reply[:1] == b"E"

    def read(self, address: int, size: int) -> bytes:
        out = bytearray()
        while size:
            count = min(size, self.CHUNK)
            reply = self.command(f"m{address:x},{count:x}")
            if self._is_error(reply) or len(reply) != count * 2:
                raise LinkError(f"reading {count} bytes at {address:#x} failed: {reply[:8]!r}")
            out += bytes.fromhex(reply.decode("ascii"))
            address += count
            size -= count
        return bytes(out)

    def write(self, address: int, data: bytes) -> None:
        reply = self.command(f"M{address:x},{len(data):x}:{data.hex()}")
        if reply != b"OK":
            raise LinkError(f"writing at {address:#x} failed: {reply!r}")

    def read_ram(self) -> bytes:
        return self.read(RAM_BASE, RAM_SIZE)

    def resume(self) -> None:
        """Let the game run again. The server doesn't reply until it stops."""
        self._send(b"c")


class ReduxClient:
    """A client for PCSX-Redux's web server and the control script's endpoints."""

    def __init__(self, host: str = "127.0.0.1", port: int = REDUX_WEB_PORT,
                 timeout: float = 10.0) -> None:
        self.base = f"http://{host}:{port}/api/v1"
        self.timeout = timeout

    def _request(self, path: str, data: bytes | None = None,
                 headers: dict[str, str] | None = None, method: str | None = None) -> bytes:
        request = urllib.request.Request(self.base + path, data=data, headers=headers or {},
                                         method=method)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return response.read()
        except OSError as error:
            raise LinkError(f"{path}: {error}") from error

    def read_ram(self) -> bytes:
        ram = self._request("/cpu/ram/raw")
        if len(ram) < RAM_SIZE:
            raise LinkError(f"expected {RAM_SIZE} bytes of RAM, got {len(ram)}")
        return ram[:RAM_SIZE]

    def write_ram(self, address: int, data: bytes) -> None:
        boundary = uuid.uuid4().hex
        body = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
            f"filename=\"data.bin\"\r\nContent-Type: application/octet-stream\r\n\r\n"
        ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
        query = urllib.parse.urlencode({"offset": ram_offset(address), "size": len(data)})
        self._request(f"/cpu/ram/raw?{query}", body,
                      {"Content-Type": f"multipart/form-data; boundary={boundary}"}, "POST")

    def screenshot(self) -> bytes:
        return self._request("/screen/still")

    def save_state(self, slot: int) -> str:
        return self._request(f"/state/save?slot={slot}").decode()

    def load_state(self, slot: int) -> str:
        return self._request(f"/state/load?slot={slot}").decode()

    def reset(self, hard: bool = True) -> None:
        kind = "hard" if hard else "soft"
        self._request(f"/execution-flow?function=reset&type={kind}", b"", method="POST")

    def frames(self) -> int:
        """Frames counted by the control script since it loaded."""
        return int(self._request("/lua/frames"))

    def press(self, button: str, frames: int = 10) -> str:
        """Hold a pad 1 button for this many frames. Returns at once."""
        button = button.upper()
        if not re.fullmatch(r"[A-Z0-9_]+", button):
            raise ValueError(f"not a button name: {button!r}")
        reply = self._request(f"/lua/press?button={button}&frames={frames}").decode()
        if reply.startswith("ERR"):
            raise LinkError(reply)
        return reply

    def wait_frames(self, count: int, poll: float = 0.02) -> int:
        """Wait until the game has run this many more frames."""
        end = self.frames() + count
        while (now := self.frames()) < end:
            time.sleep(poll)
        return now

    def tap(self, button: str, frames: int = 10, settle: int = 2) -> None:
        """Press a button and wait until it's released, plus a few frames."""
        self.press(button, frames)
        self.wait_frames(frames + settle)


def read_ram(emulator: str, port: int | None = None) -> bytes:
    """Read main RAM from 'duckstation' or 'pcsx-redux', and leave the game running."""
    if emulator == "duckstation":
        with GdbClient(port=port or DUCKSTATION_GDB_PORT) as gdb:
            gdb.halt_reason()
            ram = gdb.read_ram()
            gdb.resume()
            return ram
    if emulator == "pcsx-redux":
        return ReduxClient(port=port or REDUX_WEB_PORT).read_ram()
    raise ValueError(f"unknown emulator {emulator}")
