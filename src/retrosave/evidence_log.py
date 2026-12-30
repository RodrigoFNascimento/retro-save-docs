"""List a game's evidence log entries, for seeing what a block of work found.

Usage:
    evidence-log LOG [--from ID] [--to ID] [--width N] [--links-from FILE]
    evidence-log LOG --links [--from ID] [--to ID] [--links-from FILE]

Reads an evidence log, such as games/GAME_NAME/evidence-log.md, and lists
each entry newest first: its ID and title, the start of its conclusion with
the statuses the conclusion gives, and a Markdown link to the entry.

--from and --to keep only the entries between two IDs, both included, such
as --from E070 for the entries since the last block of work. --width sets how many
characters of the conclusion to show; 0 shows all of it. The links are
relative to the log's folder, which suits the write-up beside it; give
--links-from with another Markdown file to make them relative to that file.
With --links, the script prints only the links, joined by commas, ready to
paste into a Changes entry.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from retrosave.markdown_links import outside_fences, slugify

ENTRY = re.compile(r"^## (E(\d+)): (.+?)\s*$")
CONCLUSION = re.compile(r"^- \*\*Conclusion:\*\*\s*(.*)$")
STATUS = re.compile(r"\s*\(status: ([^)]+)\)")
STATUS_WORD = re.compile(r"\b(verified|hypothesized|unknown)\b")
ID = re.compile(r"^[Ee]?(\d+)$")
# Output stays ASCII, so it can be piped to a file on Windows.
ASCII = str.maketrans({"×": "x", "−": "-", "–": "-", "—": "--", "…": "...", "→": "->"})


def ascii_text(text: str) -> str:
    """Return text with the log's usual symbols spelled in ASCII."""
    return text.translate(ASCII).encode("ascii", "replace").decode("ascii")


@dataclass
class Entry:
    """One evidence log entry."""

    id: str
    number: int
    title: str
    anchor: str
    conclusion: str


def parse(text: str) -> list[Entry]:
    """Return the log's entries in the order the log lists them."""
    entries: list[Entry] = []
    counts: dict[str, int] = {}
    in_conclusion = False
    for _, line in outside_fences(text):
        if line.startswith("#"):
            in_conclusion = False
            heading = line.lstrip("#").strip()
            slug = slugify(heading)
            count = counts.get(slug, 0)
            counts[slug] = count + 1
            match = ENTRY.match(line)
            if match:
                anchor = slug if count == 0 else f"{slug}-{count}"
                entries.append(Entry(match.group(1), int(match.group(2)), match.group(3), anchor, ""))
            continue
        if not entries:
            continue
        match = CONCLUSION.match(line)
        if match:
            entries[-1].conclusion = match.group(1).strip()
            in_conclusion = True
        elif in_conclusion and line.startswith(" ") and line.strip():
            # A conclusion's indented lines continue it.
            text_part = line.strip().removeprefix("- ")
            entries[-1].conclusion = f"{entries[-1].conclusion} {text_part}".strip()
        elif not line.startswith(" ") and line.strip():
            in_conclusion = False
    return entries


def statuses(conclusion: str) -> list[str]:
    """Return the statuses a conclusion gives, each once, in order."""
    found: list[str] = []
    for match in STATUS.finditer(conclusion):
        for status in STATUS_WORD.findall(match.group(1)):
            if status not in found:
                found.append(status)
    return found


def shorten(text: str, width: int) -> str:
    """Return text cut at a word boundary to at most width characters."""
    text = STATUS.sub("", text).strip().rstrip(".;,").strip()
    if width <= 0 or len(text) <= width:
        return text
    cut = text[: width - 3].rsplit(" ", 1)[0].rstrip(".;,")
    return f"{cut}..."


def link(entry: Entry, log: Path, links_from: Path | None) -> str:
    """Return a Markdown link to the entry."""
    base = links_from.resolve().parent if links_from else log.resolve().parent
    target = Path(os.path.relpath(log.resolve(), base)).as_posix()
    return f"[{entry.id}]({target}#{entry.anchor})"


def parse_id(value: str) -> int:
    match = ID.match(value.strip())
    if not match:
        raise argparse.ArgumentTypeError(f"not an entry ID: {value}")
    return int(match.group(1))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="evidence-log",
        description="List evidence log entries with their conclusions and links.",
    )
    parser.add_argument("log", type=Path, help="the evidence log, such as games/GAME_NAME/evidence-log.md")
    parser.add_argument("--from", dest="first", type=parse_id, help="the first entry to list, such as E070")
    parser.add_argument("--to", dest="last", type=parse_id, help="the last entry to list")
    parser.add_argument("--width", type=int, default=160, help="characters of conclusion to show; 0 for all")
    parser.add_argument("--links-from", type=Path, help="make links relative to this Markdown file")
    parser.add_argument("--links", action="store_true", help="print only the links, joined by commas")
    args = parser.parse_args(argv)

    try:
        text = args.log.read_text(encoding="utf-8")
    except OSError as error:
        print(f"error: can't read {args.log}: {error.strerror}", file=sys.stderr)
        return 2
    entries = [
        entry
        for entry in parse(text)
        if (args.first is None or entry.number >= args.first)
        and (args.last is None or entry.number <= args.last)
    ]
    if not entries:
        print("No entries match.", file=sys.stderr)
        return 1

    if args.links:
        print(", ".join(link(entry, args.log, args.links_from) for entry in entries))
        return 0
    for entry in entries:
        print(ascii_text(f"{entry.id}: {entry.title}"))
        found = statuses(entry.conclusion)
        status = f" (status: {', '.join(found)})" if found else ""
        conclusion = shorten(ascii_text(entry.conclusion), args.width) or "no conclusion"
        print(f"  {conclusion}{status}")
        print(f"  {link(entry, args.log, args.links_from)}")
    print(f"{len(entries)} {'entry' if len(entries) == 1 else 'entries'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
