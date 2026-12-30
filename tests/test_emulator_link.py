"""Tests for the emulator clients, against fake servers on synthetic bytes only."""

from __future__ import annotations

import http.server
import re
import socket
import threading
from pathlib import Path

import pytest

from retrosave.emulator_link import (
    RAM_BASE,
    RAM_SIZE,
    GdbClient,
    LinkError,
    ReduxClient,
    WalkStatus,
    ram_offset,
)

LUA = Path(__file__).parents[1] / "src" / "retrosave" / "lua" / "pcsx_redux_control.lua"


def test_ram_offset():
    assert ram_offset(0x80071A5C) == 0x71A5C
    assert ram_offset(0x00071A5C) == 0x71A5C
    assert ram_offset(0xA0000010) == 0x10
    with pytest.raises(ValueError):
        ram_offset(0x80200000)


def test_gdb_frame():
    assert GdbClient.frame(b"?") == b"$?#3f"
    assert GdbClient.frame(b"m80000000,4") == b"$m80000000,4#" + b"%02x" % (sum(b"m80000000,4") & 0xFF)


class _FakeGdb:
    """Answers m commands from a byte array, with one packet per reply."""

    def __init__(self, memory: bytes, error_at: int | None = None) -> None:
        self.memory = memory
        self.error_at = error_at
        self.commands: list[str] = []
        self.server = socket.create_server(("127.0.0.1", 0))
        self.port = self.server.getsockname()[1]
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self) -> None:
        conn, _ = self.server.accept()
        buffer = b""
        with conn:
            while True:
                match = re.search(rb"\$([^#]*)#[0-9a-f]{2}", buffer)
                if not match:
                    chunk = conn.recv(65536)
                    if not chunk:
                        return
                    buffer += chunk
                    continue
                buffer = buffer[match.end():]
                command = match.group(1).decode()
                self.commands.append(command)
                conn.sendall(b"+" + GdbClient.frame(self._reply(command)))

    def _reply(self, command: str) -> bytes:
        if command == "?":
            return b"S05"
        if command.startswith("m"):
            address, size = (int(part, 16) for part in command[1:].split(","))
            offset = address - RAM_BASE
            if self.error_at is not None and offset <= self.error_at < offset + size:
                return b"E01"
            return self.memory[offset : offset + size].hex().encode()
        if command.startswith("M"):
            return b"OK"
        return b""


def test_gdb_reads_in_chunks():
    memory = bytes(i & 0xFF for i in range(0x2000))
    fake = _FakeGdb(memory)
    with GdbClient(port=fake.port) as gdb:
        assert gdb.halt_reason() == b"S05"
        assert gdb.read(RAM_BASE + 0x10, 0x1800) == memory[0x10:0x1810]
    assert [c for c in fake.commands if c.startswith("m")] == [
        "m80000010,800", "m80000810,800", "m80001010,800"]


def test_gdb_data_starting_with_e_is_not_an_error():
    memory = bytes([0xE8, 0x01, 0x02, 0x03])
    fake = _FakeGdb(memory)
    with GdbClient(port=fake.port) as gdb:
        assert gdb.read(RAM_BASE, 4) == memory


def test_gdb_error_reply_raises():
    fake = _FakeGdb(bytes(16), error_at=4)
    with GdbClient(port=fake.port) as gdb:
        with pytest.raises(LinkError):
            gdb.read(RAM_BASE, 8)


def test_gdb_write():
    fake = _FakeGdb(bytes(16))
    with GdbClient(port=fake.port) as gdb:
        gdb.write(RAM_BASE + 4, b"\x01\x02")
    assert fake.commands == ["M80000004,2:0102"]


class _FakeRedux(http.server.BaseHTTPRequestHandler):
    ram = bytes(RAM_SIZE)
    frames = 0
    requests: list[tuple[str, str, bytes]] = []

    def log_message(self, *args) -> None:
        pass

    def _answer(self, body: bytes) -> None:
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        type(self).requests.append(("GET", self.path, b""))
        if self.path == "/api/v1/cpu/ram/raw":
            self._answer(self.ram)
        elif self.path == "/api/v1/lua/frames":
            type(self).frames += 5
            self._answer(str(self.frames).encode())
        elif self.path.startswith("/api/v1/lua/read"):
            self._answer(b"ERR size must be 1 to 4096" if "size=0" in self.path else b"fe00ffff")
        elif self.path.startswith("/api/v1/lua/walk?"):
            self._answer(b"walking -5 7 0")
        elif self.path == "/api/v1/lua/walkstatus":
            self._answer(b"overshot -590 12 61")
        elif self.path == "/api/v1/lua/gathered":
            self._answer(b"0180ff")
        elif self.path == "/api/v1/lua/registers":
            self._answer(b"pc 80012345 r0 00000000 cause 00000028")
        elif self.path == "/api/v1/lua/bringstate?slot=9":
            self._answer(b"ERR no state in slot 9")
        elif self.path.startswith("/api/v1/lua/press"):
            reply = b"ERR unknown button NOPE" if "NOPE" in self.path else b"pressed"
            self._answer(reply)
        else:
            self._answer(b"ok")

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        type(self).requests.append(("POST", self.path, self.rfile.read(length)))
        self._answer(b"")


@pytest.fixture
def redux():
    _FakeRedux.requests = []
    _FakeRedux.frames = 0
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _FakeRedux)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield ReduxClient(port=server.server_address[1])
    server.shutdown()
    server.server_close()


def test_redux_read_ram(redux):
    assert redux.read_ram() == bytes(RAM_SIZE)


def test_redux_write_ram_sends_multipart(redux):
    redux.write_ram(0x80071A5C, b"\xAA\xBB")
    method, path, body = _FakeRedux.requests[-1]
    assert method == "POST"
    assert path == "/api/v1/cpu/ram/raw?offset=465500&size=2"
    assert b'name="file"' in body
    assert b"\r\n\r\n\xAA\xBB\r\n--" in body


def test_redux_press_and_wait(redux):
    assert redux.press("cross", 4) == "pressed"
    assert _FakeRedux.requests[-1][1] == "/api/v1/lua/press?button=CROSS&frames=4"
    assert redux.wait_frames(8, poll=0) >= 13


def test_redux_press_rejects_bad_names(redux):
    with pytest.raises(ValueError):
        redux.press("CROSS&frames=1")
    with pytest.raises(LinkError):
        redux.press("NOPE")


def test_redux_read_values(redux):
    assert redux.read(0x80071B00, 4) == bytes.fromhex("fe00ffff")
    assert _FakeRedux.requests[-1][1] == "/api/v1/lua/read?address=0x80071b00&size=4"
    assert redux.read_i32(0x80071B00) == int.from_bytes(bytes.fromhex("fe00ffff"), "little",
                                                         signed=True)
    with pytest.raises(ValueError):
        redux.read(0x801FFFFE, 4)  # runs past the end of RAM
    with pytest.raises(ValueError):
        redux.read(0x80071B00, 0)


def test_redux_walk_sends_options(redux):
    status = redux.walk(0x80071B00, 0x80071B08, -1100, 135, tolerance=21, run=True,
                        zplus="up")
    assert status == WalkStatus("walking", -5, 7, 0)
    assert _FakeRedux.requests[-1][1] == (
        "/api/v1/lua/walk?xaddr=0x80071b00&zaddr=0x80071b08&x=-1100&z=135"
        "&tolerance=21&run=1&zplus=UP")
    assert redux.walk_status() == WalkStatus("overshot", -590, 12, 61)
    redux.walk(0x80071B00, 0x80071B08, 0, 0, watch=0x8009F790)
    assert _FakeRedux.requests[-1][1].endswith("&watch=2148136848")


def test_redux_walk_rejects_bad_options(redux):
    with pytest.raises(ValueError):
        redux.walk(0x80071B00, 0x80071B08, 0, 0, speed=2)
    with pytest.raises(ValueError):
        redux.walk(0x80071B00, 0x80071B08, 0, 0, xplus="UP&x=1")


def test_redux_keeps_states_in_memory(redux):
    redux.keep_state(2)
    redux.bring_state(2)
    assert [path for _, path, _ in _FakeRedux.requests] == [
        "/api/v1/lua/keepstate?slot=2", "/api/v1/lua/bringstate?slot=2"]
    with pytest.raises(LinkError, match="no state"):
        redux.bring_state(9)


def test_redux_gathers_bits_and_reads_registers(redux):
    redux.gather(0x8006AED7, 3)
    assert _FakeRedux.requests[-1][1] == "/api/v1/lua/gather?address=0x8006aed7&size=3"
    assert redux.gathered() == b"\x01\x80\xff"
    with pytest.raises(ValueError):
        redux.gather(0x801FFFFE, 4)
    assert redux.registers() == {"pc": 0x80012345, "r0": 0, "cause": 0x28}


def test_redux_reset_posts(redux):
    redux.reset()
    assert _FakeRedux.requests[-1][:2] == ("POST", "/api/v1/execution-flow?function=reset&type=hard")


def test_redux_unreachable_raises_link_error():
    with socket.create_server(("127.0.0.1", 0)) as probe:
        port = probe.getsockname()[1]
    with pytest.raises(LinkError):
        ReduxClient(port=port, timeout=1).frames()


def test_lua_script_runs_no_received_code():
    source = LUA.read_text(encoding="utf-8")
    code = "\n".join(line.split("--")[0] for line in source.splitlines())
    for word in ("loadstring", "load(", "dofile", "require", "os.", "io."):
        assert word not in code
    assert set(re.findall(r'Handlers\["(\w+)"\]', code)) == {
        "frames", "press", "read", "walk", "walkstatus", "stopwalk",
        "keepstate", "bringstate", "gather", "gathered", "registers"}


def test_lua_watch_script_runs_no_received_code():
    source = LUA.with_name("pcsx_redux_watch.lua").read_text(encoding="utf-8")
    code = "\n".join(line.split("--")[0] for line in source.splitlines())
    assert code.count("dofile") == 1 and 'dofile(here .. "pcsx_redux_control.lua")' in code
    for word in ("loadstring", "load(", "require", "os.", "io."):
        assert word not in code
    assert set(re.findall(r'Handlers\["(\w+)"\]', code)) == {"watchadd", "watchlog", "watchclear"}
