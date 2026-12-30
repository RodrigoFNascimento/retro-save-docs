"""Check what a game still needs before it can be called finished.

Usage:
    finish-check GAME [--all]

GAME is the name of the game's folder in games/, such as suikoden-ii. The
script gathers what docs/working-on-a-game.md asks about a finished game, in
two parts.

Open work, which means that the game isn't finished:

- fields of its specs that aren't verified and have no `-why` key, and bytes
  with no field or no status
- open items in its sections of the roadmap
- lines of its pages that still say TODO

Pages to read, because only a reader can judge them:

- table rows whose Status cell says hypothesized or unknown. Bytes are
  counted as verified whole, so a flag or a value can still be open in a save
  that is 100% verified.
- commits to its pages and specs since the version line of its save-layout.md
  last changed. When they changed what a field means or its status, publish a
  new version.
- lines of other pages and specs that name the game, which can describe it as
  it was before. Evidence logs and checked roadmap items are left out.

Long lists are cut to ten lines; --all shows them whole. The script exits
with status 1 when there is open work. Status 0 doesn't mean that the game is
finished: the second part still needs a reader.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from retrosave.evidence_log import ascii_text
from retrosave.markdown_links import outside_fences
from retrosave.spec_coverage import MISSING, UNDESCRIBED, SpecError, gap_sizes, measure

ROOT = Path(__file__).resolve().parents[2]
# Its sizes are expressions, which spec-coverage can't lay out. The fields it
# joins are in hmbtn_save_image.ksy. The Japanese image's spec is derived from
# that one and gives no statuses, which its doc explains.
NOT_MEASURED = {"hmbtn_save.ksy", "hmbtn_save_jp.ksy"}
LOG = "evidence-log.md"
ROADMAP = "docs/roadmap.md"
OPEN_STATUS = re.compile(r"\b(hypothesized|unknown)\b", re.I)
LINK_TARGET = re.compile(r"\]\([^)]*\)")
TODO = re.compile(r"\bTODO\b")
SHOWN = 10
WIDTH = 110


def game_title(folder: Path) -> str:
    """The game's title: the heading of its README."""
    return (folder / "README.md").read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")


def open_items(roadmap: str, game: str) -> str:
    """The open items in the game's sections: "## GAME" and "## GAME, ..."."""
    items = []
    for section in re.split(r"^## ", roadmap, flags=re.M)[1:]:
        title, _, body = section.partition("\n")
        if title == game or title.startswith(f"{game}, "):
            items += [line for line in body.splitlines() if line.startswith("- [ ] ")]
    return "\n".join(items)


def spec_problems(name: str, text: str) -> list[str]:
    """What a spec leaves open: gaps with no reason, and bytes with no status."""
    coverage = measure(text)
    counts = coverage.count()
    problems = [
        f"{name}: {counts[kind]} bytes with {what}"
        for kind, what in ((UNDESCRIBED, "no field"), (MISSING, "no status"))
        if counts[kind]
    ]
    problems += [f"{name}: {path}, {size} bytes" for path, size, why in gap_sizes(coverage) if not why]
    return problems


def cells(line: str) -> list[str]:
    """The cells of a table row, whose own pipes are escaped."""
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def status_rows(text: str) -> tuple[int, list[tuple[int, str, str]]]:
    """How many rows have a Status cell, and each open one: line, first cell, status."""
    total, rows = 0, []
    column: int | None = None
    in_table = False
    for number, line in outside_fences(text):
        if not line.startswith("|"):
            in_table = False
            continue
        row = cells(line)
        if not in_table:
            in_table = True
            column = row.index("Status") if "Status" in row else None
            continue
        if column is None or column >= len(row) or re.fullmatch(r":?-+:?", row[column]):
            continue
        total += 1
        status = LINK_TARGET.sub("]", row[column])
        if OPEN_STATUS.search(status):
            rows.append((number, row[0], status))
    return total, rows


def mentions(text: str, title: str, others: list[str]) -> list[int]:
    """The lines that name the game, but not only a game with a longer title."""
    longer = sorted((t for t in others if t != title and title in t), key=len, reverse=True)
    pattern = re.compile(rf"(?<!\w){re.escape(title)}(?!\w)")
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        for other in longer:
            line = re.sub(rf"(?<!\w){re.escape(other)}(?!\w)", "", line)
        if pattern.search(line) and not line.startswith("- [x] "):
            found.append(number)
    return found


def tracked_pages(root: Path) -> list[str]:
    """The Markdown files and specs that git tracks, as paths from the root."""
    result = subprocess.run(
        ["git", "ls-files", "-z", "--", "*.md", "*.ksy"], cwd=root, capture_output=True, check=True
    )
    return [name for name in result.stdout.decode("utf-8").split("\0") if name]


def commits_since_version(root: Path, game: str) -> list[str]:
    """The commits to a game's pages and specs, but not its log, since its last version."""
    folder = f"games/{game}"

    def log(*args: str) -> list[str]:
        result = subprocess.run(["git", "log", *args], cwd=root, capture_output=True, check=True)
        return result.stdout.decode("utf-8").splitlines()

    version = log("-1", "--format=%h", "-G", "^Version [0-9]+, ", "--", f"{folder}/save-layout.md")
    if not version:
        return []
    return log("--format=%h %s", f"{version[0]}..HEAD", "--", folder, f":(exclude){folder}/{LOG}")


def open_rows(folder: Path) -> tuple[list[str], list[str]]:
    """The open rows of a game's pages, and a count of them for each page with a Status column."""
    found, counts = [], []
    for page in sorted(folder.glob("*.md")):
        if page.name == LOG:
            continue
        total, rows = status_rows(page.read_text(encoding="utf-8"))
        if total:
            counts.append(f"{page.name}: {len(rows)} of {total} rows")
        found += [f"{page.name}:{number}: {first} - {status}" for number, first, status in rows]
    return found, counts


@dataclass
class Result:
    """What a game's check found."""

    title: str
    coverage: list[str] = field(default_factory=list)
    fields: list[str] = field(default_factory=list)
    items: list[str] = field(default_factory=list)
    todos: list[str] = field(default_factory=list)
    rows: list[str] = field(default_factory=list)
    row_counts: list[str] = field(default_factory=list)
    commits: list[str] = field(default_factory=list)
    mentions: list[str] = field(default_factory=list)

    @property
    def open(self) -> bool:
        return bool(self.fields or self.items or self.todos)


def check(root: Path, game: str, pages: list[str]) -> Result:
    """Check one game. Pages are the files to search for its title."""
    folder = root / "games" / game
    title = game_title(folder)
    titles = [game_title(p.parent) for p in (root / "games").glob("*/README.md")]
    result = Result(title)
    specs = [p for p in sorted(folder.glob("*.ksy")) if p.name not in NOT_MEASURED]
    for spec in specs:
        text = spec.read_text(encoding="utf-8")
        coverage = measure(text)
        verified = coverage.count()["verified"]
        reasons = sum(1 for why in coverage.gaps.values() if why)
        result.coverage.append(
            f"{spec.name}: {verified} of {coverage.size} bytes verified, {reasons} fields with a -why key"
        )
        result.fields += spec_problems(spec.name, text)
    if not specs:
        result.fields.append("the game has no spec")
    if not (folder / "save-layout.md").exists():
        result.fields.append("the game has no save-layout.md")
    roadmap = (root / ROADMAP).read_text(encoding="utf-8")
    result.items = open_items(roadmap, title).splitlines()
    for page in sorted(folder.glob("*.md")):
        text = page.read_text(encoding="utf-8")
        if page.name == LOG:
            continue
        result.todos += [
            f"{page.name}:{number}: {line.strip()}"
            for number, line in outside_fences(text)
            if TODO.search(line)
        ]
    result.rows, result.row_counts = open_rows(folder)
    for page in pages:
        if page.endswith(LOG):
            continue
        lines = mentions((root / page).read_text(encoding="utf-8"), title, titles)
        if lines:
            result.mentions.append(f"{page}: {', '.join(map(str, lines))}")
    return result


def section(heading: str, lines: list[str], show_all: bool) -> list[str]:
    """A heading with its count, then its lines, cut short unless show_all."""
    shown = lines if show_all else lines[:SHOWN]
    out = [f"{heading}: {len(lines)}"]
    for line in shown:
        line = ascii_text(line)
        out.append(f"  {line if show_all or len(line) <= WIDTH else line[:WIDTH - 3] + '...'}")
    if len(shown) < len(lines):
        out.append(f"  and {len(lines) - len(shown)} more; --all lists them")
    return out


def report(result: Result, show_all: bool = False) -> list[str]:
    out = [ascii_text(result.title), *(f"  {line}" for line in result.coverage), "", "OPEN WORK"]
    out += section("Fields that need work", result.fields, show_all)
    out += section("Open roadmap items", result.items, show_all)
    out += section("TODO lines", result.todos, show_all)
    out += ["", "TO READ"]
    out += section("Table rows still hypothesized or unknown", result.rows, show_all)
    out += [f"  ({line})" for line in result.row_counts]
    out += section("Commits since the last version", result.commits, show_all)
    # Whole, because each line is a page that the reader has to open.
    out += section("Pages that name the game, by line", result.mentions, True)
    out.append("")
    if result.open:
        out.append("Not finished: there is open work.")
    else:
        out.append("No open work found. Read the rows and the pages above before you call it finished.")
    return out


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(
        prog="finish-check",
        description="Check what a game still needs before it can be called finished.",
    )
    parser.add_argument("game", help="the game's folder in games/, such as suikoden-ii")
    parser.add_argument("--all", action="store_true", help="show every line of long lists")
    args = parser.parse_args(argv)
    games = sorted(p.parent.name for p in (root / "games").glob("*/README.md"))
    if args.game not in games:
        print(f"finish-check: no game {args.game!r}; choose from {', '.join(games)}", file=sys.stderr)
        return 2
    try:
        result = check(root, args.game, tracked_pages(root))
        result.commits = commits_since_version(root, args.game)
    except (OSError, subprocess.CalledProcessError, yaml.YAMLError, SpecError) as error:
        print(f"finish-check: {error}", file=sys.stderr)
        return 2
    print("\n".join(report(result, args.all)))
    return 1 if result.open else 0


if __name__ == "__main__":
    sys.exit(main())
