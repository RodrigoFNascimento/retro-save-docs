"""Run the saves of a card on several emulator copies at once.

Usage:
    run-saves CARD "PICK[/PICK...] STEP..." ... [--game NAME] [--copies N]
              [--first N] [--limit SECONDS]

Each argument after the card names one or more saves by their place in the
list of saves, counted from 1, and the steps to run on each. A save numbered 0
stays at the list. The steps are:

    BUTTON[:FRAMES[:WAIT]]  press a button, by default 4 frames, then wait 20
    w:FRAMES                let the game run
    shot:NAME               save a screenshot as NAME.png
    ram:NAME                save the RAM as NAME.bin
    poke:ADDRESS:HEX        write bytes to RAM
    peek:OFFSET:SIZE        print bytes of the state, by save offset
    diff                    print the bytes of the state that differ from the save
    chg:LABEL               print the bytes that changed since the last chg
    tp:X,Y                  put the hero at a position in pixels (Suikoden II)

Numbers in ADDRESS, OFFSET, and SIZE are hexadecimal. Each save also leaves a
last screenshot, rN.png. Everything goes to local/scratch/GAME/runs/.

Each copy of PCSX-Redux has its own folder, local/emulators/copies/N, and its
own port. A copy keeps a state at the list of saves, so only its first save
waits for the boot. --first is the number of the first copy: a run whose copies
are in use by another run stops at once. The script stops only the copies that
it started.
"""

from __future__ import annotations

import argparse
import json
import os
import queue
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

from retrosave.emulator_link import LinkError, ReduxClient
from retrosave.load_card import (
    EMULATOR_DIR,
    LOCAL,
    PROFILES,
    START_TIMEOUT,
    Driver,
    GameProfile,
    LoadError,
    answers,
    find_card,
    launch_arguments,
)
from retrosave.psx_memcard import CardError, read_card
from retrosave.screen import PngError

COPIES_DIR = LOCAL / "emulators" / "copies"
WEB_PORT, GDB_PORT, LOCK_PORT = 8090, 3340, 8250
STALL_TIMEOUT = 6.0
LIST_STATE = 1
LIST_SETTLE = 30
SPEED = 40
BELOW_NORMAL = 0x4000  # Windows' BELOW_NORMAL_PRIORITY_CLASS
# What one copy can fail with, without a fault in the script.
FAILURES = (LinkError, LoadError, PngError, OSError, ValueError)


@dataclass(frozen=True)
class StateBlock:
    """Where the game keeps the save in RAM."""

    address: int  # the address that save offset 0 would have
    start: int
    end: int
    clocks: tuple[tuple[int, int], ...] = ()  # offsets that change by themselves


STATES = {
    "suikoden-ii": StateBlock(0x80068E2E, 0x280, 0x21D0, ((0x1642, 0x165A), (0x1C24, 0x1C2A))),
}
# Suikoden II: the hero's position in whole pixels. The records of whoever is on
# the screen hold the same position as two 16.16 numbers.
HERO_POSITION = 0x80025968
ACTORS = (0x20000, 0x60000)


@dataclass(frozen=True)
class Job:
    save: int
    steps: tuple[tuple[str, ...], ...]


def parse_step(text: str) -> tuple[str, ...]:
    """Split a step, and raise ValueError when it can't run."""
    name, *args = text.split(":")
    counts = {"w": (1,), "shot": (1,), "ram": (1,), "poke": (2,), "peek": (2,),
              "diff": (0,), "chg": (1,), "tp": (1,)}
    if name in counts:
        if len(args) not in counts[name]:
            raise ValueError(f"wrong number of values in step {text!r}")
        if name == "w":
            int(args[0])
        elif name == "poke":
            int(args[0], 16)
            bytes.fromhex(args[1])
        elif name == "peek":
            int(args[0], 16)
            int(args[1], 16)
        elif name == "tp":
            x, y = args[0].split(",")
            int(x)
            int(y)
    elif name.isupper() and name.isalnum() and len(args) <= 2:
        for arg in args:
            int(arg)
    else:
        raise ValueError(f"unknown step {text!r}")
    return (name, *args)


def parse_jobs(texts: Iterable[str]) -> list[Job]:
    jobs = []
    for text in texts:
        picks, *steps = text.split()
        parsed = tuple(parse_step(step) for step in steps)
        for pick in picks.split("/"):
            if int(pick) < 0:
                raise ValueError(f"no save {pick}")
            jobs.append(Job(int(pick), parsed))
    return jobs


def changes(old: bytes, new: bytes, start: int, skip: Iterable[tuple[int, int]] = ()) -> str:
    """The bytes that differ, as OFFSET:OLD>NEW, with offsets counted from start."""
    ranges = tuple(skip)
    return " ".join(
        f"{offset:x}:{a:02x}>{b:02x}"
        for offset, (a, b) in enumerate(zip(old, new), start)
        if a != b and not any(low <= offset < high for low, high in ranges)
    )


def settings(source: dict, number: int, interpreter: bool = False) -> dict:
    """The settings of a copy: the original's, with its own ports, fast and quiet."""
    made = json.loads(json.dumps(source))
    debug = made.setdefault("emulator", {}).setdefault("Debug", {})
    debug.update(WebServerPort=WEB_PORT + number, GdbServerPort=GDB_PORT + number,
                 GdbServer=False, Debug=False)
    # The recompiler is faster, but lets reads from bad addresses pass.
    made["emulator"]["Dynarec"] = not interpreter
    # The sound's speed limits the game's.
    made.setdefault("SPU", {}).update(Mute=True, Speed=SPEED)
    return made


class Copy:
    """One copy of PCSX-Redux, with its own folder, card, and ports."""

    interpreter = False

    def __init__(self, number: int, game: str, card: Path) -> None:
        self.number, self.game, self.card = number, game, card
        self.profile: GameProfile = PROFILES[game]
        self.folder = COPIES_DIR / str(number)
        self.client = ReduxClient(port=WEB_PORT + number)
        self.driver = Driver(self.client, LOCAL / "games" / game / "screens",
                             stall_timeout=STALL_TIMEOUT, log=lambda *_: None)
        self.process: subprocess.Popen | None = None

    def _prepare(self) -> None:
        if not (self.folder / "pcsx-redux.exe").exists():
            shutil.copytree(EMULATOR_DIR, self.folder, dirs_exist_ok=True, ignore=shutil.ignore_patterns(
                "*.sstate*", "memcards", "*.mcd", "*.log"))
        source = json.loads((EMULATOR_DIR / "pcsx.json").read_text(encoding="utf-8"))
        with (self.folder / "pcsx.json").open("w", encoding="utf-8", newline="\n") as file:
            json.dump(settings(source, self.number, self.interpreter), file)
        (self.folder / "memcards").mkdir(exist_ok=True)
        shutil.copyfile(self.card, self.folder / "memcards" / self.card.name)

    def start(self) -> None:
        """Start the copy, and leave it at the list of saves, with a state there."""
        if answers(self.client) is not None:
            raise LoadError(f"an emulator already answers on port {WEB_PORT + self.number}")
        self._prepare()
        arguments = [*launch_arguments(self.profile, self.game, self.card.name, self.folder), "-no-ui"]
        self.process = subprocess.Popen(
            [str((self.folder / "pcsx-redux.exe").resolve()), *arguments], cwd=self.folder,
            creationflags=BELOW_NORMAL if sys.platform == "win32" else 0,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + START_TIMEOUT
            while answers(self.client) is None:
                if time.monotonic() > deadline:
                    raise LoadError(f"copy {self.number}'s web server didn't answer")
                time.sleep(0.3)
            self.driver.open_list(self.profile)
            self.client.keep_state(LIST_STATE)
        except BaseException:
            self.stop()
            raise

    def stop(self) -> None:
        if self.process is not None:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.process.pid)],
                           capture_output=True, check=False)
            self.process = None

    def to_list(self) -> None:
        self.client.bring_state(LIST_STATE)
        self.driver.wait(LIST_SETTLE)


class CopiesInUse(Exception):
    """Another run uses one of these copies."""


def claim(numbers: Iterable[int]) -> list[socket.socket]:
    """Hold a local port for each copy, so that no other run can use it."""
    held: list[socket.socket] = []
    for number in numbers:
        lock = socket.socket()
        try:
            lock.bind(("127.0.0.1", LOCK_PORT + number))
        except OSError as error:
            lock.close()
            for other in held:
                other.close()
            raise CopiesInUse(f"another run uses copy {number}: wait for it, or give --first") from error
        held.append(lock)
    return held


def run_jobs(jobs: Iterable, copies: list, work: Callable, report: Callable[[str], None],
             limit: float | None = None, stopping: Callable[[], bool] = lambda: False) -> None:
    """Give each job to the next free copy, and report what work(copy, job) returns.

    A copy starts with its first job. After a failure it stops, and starts again
    for its next job. When the time limit passes, every copy stops.
    """
    waiting: queue.Queue = queue.Queue()
    for job in jobs:
        waiting.put(job)
    lock = threading.Lock()
    late = threading.Event()

    def worker(copy) -> None:
        running = False
        try:
            while not late.is_set() and not stopping():
                try:
                    job = waiting.get_nowait()
                except queue.Empty:
                    return
                try:
                    if not running:
                        copy.start()
                        running = True
                    line = work(copy, job)
                except FAILURES as error:
                    line = f"FAIL {str(job)[:120]} {type(error).__name__}: {str(error)[:160]}"
                    copy.stop()
                    running = False
                with lock:
                    report(line)
        finally:
            copy.stop()

    def expire() -> None:
        late.set()
        for copy in copies:
            copy.stop()

    timer = threading.Timer(limit, expire) if limit else None
    if timer:
        timer.daemon = True
        timer.start()
    threads = [threading.Thread(target=worker, args=(copy,)) for copy in copies]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    if timer:
        timer.cancel()
    if late.is_set():
        report(f"time limit of {limit:.0f} s: stopped, with {waiting.qsize()} jobs not started")


def move_hero(copy, x: int, y: int) -> None:
    """Write a position, in pixels, wherever RAM holds the hero's in Suikoden II."""
    ram = copy.client.read_ram()
    hero = struct.unpack_from("<hh", ram, HERO_POSITION & 0x1FFFFF)
    old, new = (struct.pack("<ii", a << 16, b << 16) for a, b in (hero, (x, y)))
    found = ram.find(old, *ACTORS)
    while found >= 0:
        copy.client.write_ram(0x80000000 + found, new)
        found = ram.find(old, found + 1, ACTORS[1])
    copy.driver.wait(4)


def run_save(copy, job: Job, block: StateBlock, saved: bytes | None, out: Path) -> str:
    """Load a save, run its steps, and return a line with what they print."""
    client, driver = copy.client, copy.driver
    shown: list[str] = []
    last: bytes | None = None

    def state() -> bytes:
        base = block.address & 0x1FFFFF
        return client.read_ram()[base + block.start:base + block.end]

    copy.to_list()
    if job.save:
        driver.pick(copy.profile, job.save)
    for name, *args in job.steps:
        if name == "w":
            driver.wait(int(args[0]))
        elif name == "shot":
            (out / f"{args[0]}.png").write_bytes(client.screenshot())
        elif name == "ram":
            (out / f"{args[0]}.bin").write_bytes(client.read_ram())
        elif name == "poke":
            client.write_ram(int(args[0], 16), bytes.fromhex(args[1]))
        elif name == "peek":
            data = client.read(block.address + int(args[0], 16), int(args[1], 16))
            shown.append(f"{args[0]}={data.hex()}")
        elif name == "diff":
            if saved is None:
                raise ValueError("diff needs a save, not the list")
            shown.append("diff " + changes(saved[block.start:block.end], state(), block.start, block.clocks))
        elif name == "chg":
            now = state()
            if last is not None:
                shown.append(f"{args[0]} " + changes(last, now, block.start, block.clocks))
            last = now
        elif name == "tp":
            x, y = args[0].split(",")
            move_hero(copy, int(x), int(y))
        else:
            frames = int(args[0]) if args else 4
            client.press(name, frames)
            driver.wait(frames + (int(args[1]) if len(args) > 1 else 20))
    (out / f"r{job.save}.png").write_bytes(client.screenshot())
    return f"save {job.save}: " + " | ".join(shown)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run-saves", description="Run the saves of a card on several emulator copies at once.")
    parser.add_argument("card", help="a .mcd file, or the name of a card in the game's local folder")
    parser.add_argument("jobs", nargs="+", metavar="JOB", help='saves and their steps, as "1/2 DOWN CROSS diff"')
    parser.add_argument("--game", choices=sorted(STATES), default="suikoden-ii")
    parser.add_argument("--copies", type=int, default=4, help="how many copies to run (default: 4)")
    parser.add_argument("--first", type=int, default=0, help="the number of the first copy (default: 0)")
    parser.add_argument("--limit", type=float, default=100, help="stop after this many seconds (default: 100)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        jobs = parse_jobs(args.jobs)
        card = find_card(args.card, args.game)
        content = read_card(card.read_bytes())
        # The game lists its saves by the number that ends their filename.
        saves = [content.save_bytes(save)
                 for save in sorted(content.saves, key=lambda save: save.filename)]
    except (OSError, ValueError, LoadError, CardError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if any(job.save > len(saves) for job in jobs):
        print(f"error: the card has {len(saves)} saves", file=sys.stderr)
        return 1
    numbers = range(args.first, args.first + max(1, min(args.copies, len(jobs))))
    try:
        locks = claim(numbers)
    except CopiesInUse as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    out = LOCAL / "scratch" / args.game / "runs"
    out.mkdir(parents=True, exist_ok=True)
    failed = False

    def work(copy: Copy, job: Job) -> str:
        return run_save(copy, job, STATES[args.game], saves[job.save - 1] if job.save else None, out)

    def report(line: str) -> None:
        nonlocal failed
        failed = failed or line.startswith(("FAIL", "time limit"))
        print(line, flush=True)

    run_jobs(jobs, [Copy(number, args.game, card) for number in numbers], work, report, args.limit)
    for lock in locks:
        lock.close()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
