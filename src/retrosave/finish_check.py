"""Check what a game still needs before it can be called finished.

Usage:
    finish-check GAME [--all] [--full] [--record]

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
- lines of its pages and specs that say something wasn't tested, or was only
  read from code.
- commits to its pages and specs since the "Last updated" line of its
  save-layout.md last changed. When they changed what the layout says, set the
  date, and list the corrections that can break a tool under Changes.
- lines of other pages and specs that name the game, which can describe it as
  it was before. Evidence logs and finished roadmap items are left out.

After you read the second part and find nothing wrong, commit, then run the
script with --record. It writes the commit to games/finish-checks.yaml, and
refuses when there is open work or an uncommitted change. Later runs then list
only the lines of other pages that changed since that commit. They list
everything again when the game's own pages or specs changed, because an old
mention can be wrong now, or when the guide's rules for a finished game did.
--full lists everything anyway.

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
from datetime import date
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
FINISHED = "docs/roadmap-done.md"
GUIDE = "docs/working-on-a-game.md"
RULES = "## When a game is finished\n"
RECORDS = "games/finish-checks.yaml"
RECORDS_HEAD = """\
# The commit at which each game last passed a full finish check.
# finish-check --record writes this file.
"""
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", re.M)
OPEN_STATUS = re.compile(r"\b(hypothesized|unknown)\b", re.I)
LINK_TARGET = re.compile(r"\]\([^)]*\)")
TODO = re.compile(r"\bTODO\b")
UNTESTED = re.compile(
    r"\buntested\b|\b(?:wasn't|weren't|isn't|aren't|not|never)(?: been)? (?:tried|tested|loaded|played)\b"
    r"|\b(?:read|only|comes?|taken) (?:only )?(?:from|in) the (?:\w+'s )?(?:code|program|scripts?)\b",
    re.I,
)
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
    return [name for name in git(root, "ls-files", "-z", "--", "*.md", "*.ksy").split("\0") if name]


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, check=True)
    return result.stdout.decode("utf-8")


def read_records(root: Path) -> dict[str, dict[str, str]]:
    """Each game's last full check: its commit and date."""
    path = root / RECORDS
    return (yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path.exists() else {}


def record(root: Path, game: str) -> str:
    """Record that the game passed a full check at the current commit."""
    commit = git(root, "rev-parse", "HEAD").strip()
    records = read_records(root)
    records[game] = {"commit": commit, "date": date.today().isoformat()}
    with open(root / RECORDS, "w", encoding="utf-8", newline="\n") as file:
        file.write(RECORDS_HEAD + yaml.safe_dump(records))
    return commit


def rules(guide: str) -> str:
    """The guide's section on when a game is finished."""
    return guide.partition(RULES)[2].partition("\n## ")[0]


def reasons_to_read_all(root: Path, game: str, commit: str) -> list[str]:
    """What changed since a full check that makes its reading out of date."""
    folder = f"games/{game}"
    changed = git(root, "diff", "--name-only", commit, "--", folder, f":(exclude){folder}/{LOG}")
    reasons = changed.split()
    if rules(git(root, "show", f"{commit}:{GUIDE}")) != rules((root / GUIDE).read_text(encoding="utf-8")):
        reasons.append(f"the rules in {GUIDE}")
    return reasons


def changed_lines(root: Path, commit: str, page: str) -> set[int]:
    """The lines of a page that were added or changed since a commit."""
    lines: set[int] = set()
    for start, count in HUNK.findall(git(root, "diff", "-U0", commit, "--", page)):
        lines.update(range(int(start), int(start) + int(count or 1)))
    return lines


def untested_lines(folder: Path) -> list[str]:
    """The lines of a game's pages and specs that say something wasn't tested."""
    found = []
    for page in sorted([*folder.glob("*.md"), *folder.glob("*.ksy")]):
        if page.name == LOG:
            continue
        for number, line in enumerate(page.read_text(encoding="utf-8").splitlines(), start=1):
            line = LINK_TARGET.sub("]", line)
            match = UNTESTED.search(line)
            if match:
                around = line[max(0, match.start() - 60):match.end() + 25].strip()
                found.append(f"{page.name}:{number}: {around}")
    return found


def commits_since_update(root: Path, game: str) -> list[str]:
    """The commits to a game's pages and specs, but not its log, since its last update."""
    folder = f"games/{game}"

    def log(*args: str) -> list[str]:
        return git(root, "log", *args).splitlines()

    updated = log("-1", "--format=%h", "-G", "^Last updated: ", "--", f"{folder}/save-layout.md")
    if not updated:
        return []
    return log("--format=%h %s", f"{updated[0]}..HEAD", "--", folder, f":(exclude){folder}/{LOG}")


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
    untested: list[str] = field(default_factory=list)
    commits: list[str] = field(default_factory=list)
    mentions: list[str] = field(default_factory=list)
    # What the last full check means for this one, and whether it still counts.
    last_check: str = "No full check is recorded."
    narrowed: bool = False

    @property
    def open(self) -> bool:
        return bool(self.fields or self.items or self.todos)


def check(root: Path, game: str, pages: list[str], since: str | None = None) -> Result:
    """Check one game. Pages are the files to search for its title.

    With since, the commit of a full check that still counts, only the lines
    that changed after it are left to read.
    """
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
    if since is None:
        result.rows, result.row_counts = open_rows(folder)
        result.untested = untested_lines(folder)
    result.narrowed = since is not None
    for page in pages:
        if page.endswith(LOG) or page == FINISHED:
            continue
        lines = mentions((root / page).read_text(encoding="utf-8"), title, titles)
        if lines and since is not None:
            changed = changed_lines(root, since, page)
            lines = [number for number in lines if number in changed]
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
    out = [ascii_text(result.title), *(f"  {line}" for line in result.coverage), "", ascii_text(result.last_check), "", "OPEN WORK"]
    out += section("Fields that need work", result.fields, show_all)
    out += section("Open roadmap items", result.items, show_all)
    out += section("TODO lines", result.todos, show_all)
    out += ["", "TO READ"]
    out += section("Table rows still hypothesized or unknown", result.rows, show_all)
    out += [f"  ({line})" for line in result.row_counts]
    out += section("Lines that say something wasn't tested", result.untested, show_all)
    out += section("Commits since the last update", result.commits, show_all)
    # Whole, because each line is a page that the reader has to open.
    out += section("Pages that name the game, by line", result.mentions, True)
    out.append("")
    if result.open:
        out.append("Not finished: there is open work.")
    elif result.narrowed and not result.mentions:
        out.append("Finished: no open work, and nothing to read since the last full check.")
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
    parser.add_argument("--full", action="store_true", help="list everything, whatever the last check read")
    parser.add_argument(
        "--record", action="store_true", help="record that you read everything and the game is finished"
    )
    args = parser.parse_args(argv)
    games = sorted(p.parent.name for p in (root / "games").glob("*/README.md"))
    if args.game not in games:
        print(f"finish-check: no game {args.game!r}; choose from {', '.join(games)}", file=sys.stderr)
        return 2
    try:
        since = None
        last = read_records(root).get(args.game)
        text = "No full check is recorded."
        if last:
            text = f"Last full check: {last['date']}, commit {last['commit'][:7]}."
            reasons = reasons_to_read_all(root, args.game, last["commit"])
            if reasons:
                text += f" Read everything again: {', '.join(reasons)} changed."
            elif not args.full:
                since = last["commit"]
                text += " Only what changed since is listed."
        result = check(root, args.game, tracked_pages(root), since)
        result.last_check = text
        result.commits = commits_since_update(root, args.game)
        if args.record:
            if result.open:
                print("finish-check: not recorded, because there is open work", file=sys.stderr)
                return 1
            if git(root, "status", "--porcelain", "--untracked-files=no").strip():
                print("finish-check: not recorded; commit your changes first", file=sys.stderr)
                return 1
            print(f"Recorded {args.game} at {record(root, args.game)[:7]} in {RECORDS}. Commit that file.")
            return 0
    except (OSError, subprocess.CalledProcessError, yaml.YAMLError, SpecError) as error:
        print(f"finish-check: {error}", file=sys.stderr)
        return 2
    print("\n".join(report(result, args.all)))
    return 1 if result.open else 0


if __name__ == "__main__":
    sys.exit(main())
