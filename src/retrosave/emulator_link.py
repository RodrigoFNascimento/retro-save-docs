"""Talk to a running emulator: DuckStation's GDB server or PCSX-Redux's web server.

Both clients read and write the PlayStation's 2 MiB of main RAM. The PCSX-Redux
client also presses buttons, counts frames, reads single values, and walks a
character, through the fixed endpoints that the control script
`lua/pcsx_redux_control.lua` adds to its web server.
"""

from __future__ import annotations

import re
import socket
import time
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass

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


@dataclass(frozen=True)
class WalkStatus:
    """A walk's state, as the control script reports it, and the character's position.

    The state is "walking", "reached", "blocked", "overshot", "timeout",
    "changed", or "stopped". Frames counts the frames that the walk has run.
    """

    state: str
    x: int
    z: int
    frames: int

    @classmethod
    def parse(cls, reply: str) -> WalkStatus:
        parts = reply.split()
        if len(parts) != 4:
            raise LinkError(f"unexpected walk status: {reply!r}")
        return cls(parts[0], int(parts[1]), int(parts[2]), int(parts[3]))


# The walk options that the control script reads, with the type of each.
WALK_OPTIONS = {
    "tolerance": int, "run": bool, "runmargin": int, "brake": int, "patience": int,
    "detour": int, "frames": int, "xplus": str, "xminus": str, "zplus": str, "zminus": str,
    "runbutton": str, "watch": int,
}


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

    def _state_in_memory(self, action: str, slot: int) -> None:
        reply = self._request(f"/lua/{action}?slot={slot}").decode()
        if reply.startswith("ERR"):
            raise LinkError(reply)

    def keep_state(self, slot: int) -> None:
        """Keep a state in the emulator's memory. This works without a window too."""
        self._state_in_memory("keepstate", slot)

    def bring_state(self, slot: int) -> None:
        """Go back to a state that keep_state kept since the emulator started."""
        self._state_in_memory("bringstate", slot)

    def gather(self, address: int, size: int) -> None:
        """Note from now on every bit of these bytes that is on in any frame."""
        ram_offset(address + size - 1)
        reply = self._request(f"/lua/gather?address={address:#x}&size={size}").decode()
        if reply.startswith("ERR"):
            raise LinkError(reply)

    def gathered(self) -> bytes:
        """The bits noted since gather, also those that went off again."""
        reply = self._request("/lua/gathered").decode()
        if reply.startswith("ERR"):
            raise LinkError(reply)
        return bytes.fromhex(reply)

    def registers(self) -> dict[str, int]:
        """The processor's registers, by "pc" and "r0" to "r31"."""
        words = self._request("/lua/registers").decode().split()
        return {name: int(value, 16) for name, value in zip(words[::2], words[1::2], strict=True)}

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

    def read(self, address: int, size: int = 4) -> bytes:
        """Read up to 4096 bytes of RAM through the control script."""
        if not 1 <= size <= 4096:
            raise ValueError("read 1 to 4096 bytes")
        ram_offset(address)
        ram_offset(address + size - 1)
        reply = self._request(f"/lua/read?address={address:#x}&size={size}").decode()
        if reply.startswith("ERR"):
            raise LinkError(reply)
        data = bytes.fromhex(reply)
        if len(data) != size:
            raise LinkError(f"expected {size} bytes, got {len(data)}")
        return data

    def read_i32(self, address: int) -> int:
        return int.from_bytes(self.read(address, 4), "little", signed=True)

    def walk(self, x_address: int, z_address: int, x: int, z: int, **options) -> WalkStatus:
        """Start walking a character to (x, z); the walk runs in the control script.

        Options are the control script's walk options, in WALK_OPTIONS.
        """
        query = {"xaddr": f"{x_address:#x}", "zaddr": f"{z_address:#x}", "x": int(x), "z": int(z)}
        for key, value in options.items():
            kind = WALK_OPTIONS.get(key)
            if kind is None:
                raise ValueError(f"unknown walk option {key!r}")
            if kind is bool:
                query[key] = 1 if value else 0
            elif kind is int:
                query[key] = int(value)
            else:
                value = str(value).upper()
                if not re.fullmatch(r"[A-Z0-9_]+", value):
                    raise ValueError(f"not a button name: {value!r}")
                query[key] = value
        text = "&".join(f"{key}={value}" for key, value in query.items())
        reply = self._request(f"/lua/walk?{text}").decode()
        if reply.startswith("ERR"):
            raise LinkError(reply)
        return WalkStatus.parse(reply)

    def walk_status(self) -> WalkStatus:
        return WalkStatus.parse(self._request("/lua/walkstatus").decode())

    def stop_walk(self) -> WalkStatus:
        return WalkStatus.parse(self._request("/lua/stopwalk").decode())

    def _watch_request(self, path: str) -> str:
        try:
            reply = self._request(f"/lua/{path}").decode()
        except LinkError as error:
            if "404" in str(error):
                raise LinkError("the watch script isn't loaded: start the emulator with "
                                "load-card --watch") from error
            raise
        if reply.startswith("ERR"):
            raise LinkError(reply)
        return reply

    def watch(self, address: int, size: int) -> bool:
        """Log the code that uses these bytes from now on. False if they're watched already."""
        ram_offset(address)
        ram_offset(address + size - 1)
        return self._watch_request(f"watchadd?address={address:#x}&size={size}") == "watching"

    def watch_log(self) -> str:
        """The watch script's log, in the format that pcsx_redux_watch.lua gives."""
        return self._watch_request("watchlog")

    def watch_clear(self) -> None:
        """Stop watching everything, and forget what was logged."""
        self._watch_request("watchclear")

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
