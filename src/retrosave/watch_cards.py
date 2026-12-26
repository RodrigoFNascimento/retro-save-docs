"""Watch an emulator's memory card folder and keep a labeled copy of each change.

Usage:
    watch-cards MEMCARDS DEST [--card PATTERN] [--label LABEL] [--settle SECONDS]

Each time a card file in MEMCARDS changes, the script waits until the file has
been quiet for --settle seconds, then copies it to DEST as NNN-LABEL.mcd, with
the next free number. It copies every change, because one save can reach the
file in more than one write. A change only to the last directory frame, which
games rewrite when they check the card, makes no copy. Type a new label and press Enter at any time to
set the label for the next copies. Each copy is also recorded in
DEST/watch-log.tsv.
"""

from __future__ import annotations

import argparse
import fnmatch
import queue
import re
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from retrosave.compare_saves import count_changed
from retrosave.psx_memcard import BLOCK_SIZE, CARD_SIZE, FRAME_SIZE

LOG_NAME = "watch-log.tsv"
LOG_HEADER = "time\tcopy\tsource\tbytes\tchanged_from_previous\n"
_NUMBERED = re.compile(r"^(\d{3,})-")


def without_last_frame(data: bytes) -> bytes:
    """The card's bytes without the last frame of its directory block.

    Harvest Moon and Suikoden rewrite this frame, card offsets 0x1F80 to
    0x1FFF, when they check a card. It holds no save.
    """
    return data[: BLOCK_SIZE - FRAME_SIZE] + data[BLOCK_SIZE:]


def clean_label(text: str) -> str:
    """Turn free text into a filename label, such as shipped-one-turnip."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return "-".join(words)


def next_number(folder: Path) -> int:
    """The number after the highest NNN- prefix in the folder, starting at 1."""
    numbers = [
        int(match.group(1))
        for path in folder.iterdir()
        if (match := _NUMBERED.match(path.name))
    ]
    return max(numbers, default=0) + 1


class CardCopier:
    """Copy card files to a folder when their bytes change.

    The copier remembers the last bytes it saw for each source file, so a
    write that leaves the card unchanged makes no copy. Nor does a write that
    changes only the last directory frame.
    """

    def __init__(self, dest: Path, label: str = "unlabeled", out=None) -> None:
        self.dest = dest
        self._label = clean_label(label) or "unlabeled"
        self._lock = threading.Lock()
        self._last: dict[Path, bytes] = {}
        self._out = out or sys.stdout

    @property
    def label(self) -> str:
        with self._lock:
            return self._label

    def set_label(self, text: str) -> str | None:
        """Set the label for the next copies; return it, or None if empty."""
        label = clean_label(text)
        if not label:
            return None
        with self._lock:
            self._label = label
        return label

    def remember(self, source: Path) -> None:
        """Record the source's current bytes without copying them."""
        self._last[source] = source.read_bytes()

    def copy_if_changed(self, source: Path) -> Path | None:
        """Copy the source if its bytes differ from the last ones seen.

        Returns the copy's path, or None when nothing changed.
        """
        data = source.read_bytes()
        previous = self._last.get(source)
        if previous == data:
            return None
        if (
            previous is not None
            and len(previous) == len(data)
            and without_last_frame(previous) == without_last_frame(data)
        ):
            self._last[source] = data
            return None

        self.dest.mkdir(parents=True, exist_ok=True)
        copy = self.dest / f"{next_number(self.dest):03d}-{self.label}{source.suffix}"
        copy.write_bytes(data)
        self._last[source] = data

        if previous is None:
            changed = "no earlier copy"
        else:
            changed = f"{count_changed(previous, data)} bytes"
            if len(previous) != len(data):
                changed += f" (size {len(previous)} -> {len(data)})"
        stamp = datetime.now().isoformat(timespec="seconds")
        self._log(f"{stamp}\t{copy.name}\t{source.name}\t{len(data)}\t{changed}\n")
        print(
            f"{stamp} copied {source.name} to {copy.name} "
            f"({changed if previous is None else changed + ' changed'})",
            file=self._out,
            flush=True,
        )
        if len(data) != CARD_SIZE:
            print(
                f"warning: {source.name} is {len(data)} bytes, not {CARD_SIZE}",
                file=self._out,
                flush=True,
            )
        return copy

    def _log(self, line: str) -> None:
        log = self.dest / LOG_NAME
        new = not log.exists()
        with log.open("a", encoding="ascii", newline="\n") as handle:
            if new:
                handle.write(LOG_HEADER)
            handle.write(line)


def _watch(args: argparse.Namespace, copier: CardCopier) -> None:
    # Imported here so the copier can be tested without watchdog's threads.
    from watchdog.events import FileSystemEventHandler
    from watchdog.observers import Observer

    events: queue.Queue[Path] = queue.Queue()

    def matches(path: str) -> bool:
        return fnmatch.fnmatch(Path(path).name.lower(), args.card.lower())

    class Handler(FileSystemEventHandler):
        def on_any_event(self, event) -> None:
            if event.is_directory:
                return
            for path in (event.src_path, getattr(event, "dest_path", "")):
                if path and matches(path):
                    events.put(Path(path).resolve())

    def read_labels() -> None:
        for line in sys.stdin:
            label = copier.set_label(line)
            if label:
                print(f"label set to {label}", flush=True)

    for card in sorted(args.memcards.iterdir()):
        if card.is_file() and matches(card.name):
            copier.remember(card.resolve())
            print(f"watching {card.name}")

    observer = Observer()
    observer.schedule(Handler(), str(args.memcards), recursive=False)
    observer.start()
    threading.Thread(target=read_labels, daemon=True).start()
    print(
        f"copying changes to {args.dest} with the label {copier.label}. Type a "
        "new label and press Enter to change it. Press Ctrl+C to stop.",
        flush=True,
    )

    pending: dict[Path, float] = {}
    try:
        while True:
            try:
                path = events.get(timeout=0.2)
                pending[path] = time.monotonic()
                continue
            except queue.Empty:
                pass
            now = time.monotonic()
            for path, last in list(pending.items()):
                if now - last < args.settle:
                    continue
                del pending[path]
                if not path.is_file():
                    continue
                try:
                    copier.copy_if_changed(path)
                except PermissionError:
                    # The emulator still has the file open; try again later.
                    pending[path] = now
    except KeyboardInterrupt:
        pass
    finally:
        observer.stop()
        observer.join()


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="watch-cards",
        description="Watch a memory card folder and keep a labeled copy of "
        "each change.",
    )
    parser.add_argument(
        "memcards", type=Path, help="the emulator's memory card folder"
    )
    parser.add_argument(
        "dest", type=Path, help="the folder for the copies, such as the game's cards/"
    )
    parser.add_argument(
        "--card",
        default="*.mcd",
        help="a filename pattern for the cards to watch, such as "
        "\"Harvest Moon*.mcd\" (default: *.mcd)",
    )
    parser.add_argument(
        "--label",
        default="unlabeled",
        help="the label for the first copies (default: unlabeled)",
    )
    parser.add_argument(
        "--settle",
        type=float,
        default=2.0,
        help="seconds a card must stay unchanged before it's copied (default: 2)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if not args.memcards.is_dir():
        print(f"error: {args.memcards} is not a folder", file=sys.stderr)
        return 1
    if args.settle < 0:
        print("error: --settle can't be negative", file=sys.stderr)
        return 1
    try:
        copier = CardCopier(args.dest, args.label)
        _watch(args, copier)
        return 0
    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
