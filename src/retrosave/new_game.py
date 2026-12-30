"""Start a game: create its pages, its roadmap section, and later its spec.

Usage:
    new-game start GAME --title TITLE
    new-game spec GAME --size SIZE --release SERIAL [--endian le|be]

GAME is the name of the game's folder, such as wild-arms.

start creates games/GAME/ with a README.md and an evidence-log.md, adds a
section to docs/roadmap.md with the items that every game needs, and creates
the game's folders in local/games/. It prints the game's lines in
docs/candidate-games.md: move what they say into the README, and delete them.
Fill in each TODO of the README; finish-check lists those that are left.

spec creates the game's Kaitai Struct spec once the first save has shown its
size. The spec holds one field, unmapped, that covers the whole save as
unknown. Compile it with compile-specs, then split the field as experiments
map its parts.

The script checks everything before it writes, and never overwrites a file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from retrosave.finish_check import ROADMAP, game_title
from retrosave.markdown_links import slugify

ROOT = Path(__file__).resolve().parents[2]
CANDIDATES = "docs/candidate-games.md"
LAST_SECTION = "## Later candidates\n"
FOLDER = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
LOCAL_FOLDERS = ("disc", "cards", "states", "dumps")

README = """\
# {title}

TODO: say in a few sentences what this folder documents, and for which platform. The [roadmap](../../docs/roadmap.md#{anchor}) lists what is left.

## Versions

Record the release each experiment uses.

| Release | Serial | Database entry | Used in experiments |
| --- | --- | --- | --- |
| TODO | TODO | TODO | None |

TODO: give the size and the checksums of the image that the experiments use.

## Sources

Nothing from a source counts as verified until this project's own experiments confirm it; see [Rules for claims](../../AGENTS.md#rules-for-claims).

### Published offsets

TODO: list the save layouts, editors, cheat codes, and memory maps that were found, or say what was searched and when.

### Mechanics

TODO: list the guides that were read.

### Facts from the guides

This table says where the save records each fact that the guides mention.

| Fact | Where the save records it |
| --- | --- |
| TODO | TODO |

## Evidence

See [the evidence log](evidence-log.md).
"""

EVIDENCE_LOG = """\
# Evidence log: {title}

This log records every experiment on this game's save. The spec and write-up cite entries by ID. For the entry format, see [Methodology](../../docs/methodology.md#evidence-log-format).

Add entries newest first, in this form:

```markdown
## E001: SHORT_TITLE

- **Date:** YYYY-MM-DD
- **Release:** RELEASE
- **Starting point:** SAVE_OR_SAVE_STATE
- **Change:** THE_SINGLE_CHANGE
- **Bytes changed:** OFFSETS_OLD_AND_NEW_VALUES
- **Conclusion:** WHAT_IT_SHOWS (status: STATUS)
```
"""

SECTION = """\
## {title}

The goal is a map of every byte of the save. [When a game is finished](working-on-a-game.md#when-a-game-is-finished) says what that takes.

- [ ] Routine: identify the release, and list the others.
- [ ] Routine: collect the published offsets, cheat codes, and memory maps, and list them as hypotheses to test.
- [ ] Routine: read the guides, and list the facts that the save has to record.
- [ ] Make a first save, isolate it, and compare it with RAM.
- [ ] Find the checksum, or show that the save has none.
- [ ] Create the spec with [`new-game spec`](tooling-docs.md#start-a-game), and map `unmapped`, the part of the save that has no field yet.
- [ ] Find out whether the game's event scripts can be read from its data. If they can, list the flags and fields that they use before testing the rest of the save.
- [ ] Routine: test the published offsets with edited saves.
- [ ] Publish the spec and write-up, once every byte has a field, and add the game to the README's status table and to [Progress in detail](progress.md).
- [ ] Verify the flags and values inside the fields, which the count of verified bytes doesn't show ([Fields first, then flags](working-on-a-game.md#fields-first-then-flags)).
- [ ] Compare the other releases. This needs an image of each.
- [ ] Check the game with [`finish-check`](tooling-docs.md#check-whether-a-game-is-finished), and add an item for whatever is missing. Then [close it](working-on-a-game.md#close-a-game).

"""

SPEC = """\
meta:
  id: {id}
  title: {title} save ({release})
  license: CC0-1.0
  ks-version: '0.11'
  endian: {endian}
doc: |
  One {title} save, {size:,} bytes, from the release {release}.

  Statuses and evidence are in save-layout.md, next to this spec.
seq:
  - id: unmapped
    size: 0x{size:X}
    -status: unknown
    doc: |
      The part of the save that has no field yet.
"""


class NewGameError(Exception):
    """The game can't be started as asked."""


def write(path: Path, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(text)


def candidate_lines(page: str, title: str) -> list[tuple[int, str]]:
    """The lines of the candidate games' tables and lists about this game."""
    starts = (f"| {title} |", f"- {title} (")
    return [
        (number, line)
        for number, line in enumerate(page.splitlines(), start=1)
        if line.lower().startswith(tuple(s.lower() for s in starts))
    ]


def start(root: Path, game: str, title: str) -> list[str]:
    """Create the game's pages and roadmap section. Returns what to do next."""
    if not FOLDER.fullmatch(game):
        raise NewGameError(f"{game!r} must be lowercase words joined by hyphens, such as wild-arms")
    title = title.strip()
    if not title or "\n" in title:
        raise NewGameError("the title must be one line of text")
    folder = root / "games" / game
    if folder.exists():
        raise NewGameError(f"games/{game}/ already exists")
    roadmap = (root / ROADMAP).read_text(encoding="utf-8")
    if f"\n## {title}\n" in roadmap:
        raise NewGameError(f"{ROADMAP} already has a section for {title}")
    if roadmap.count(LAST_SECTION) != 1:
        raise NewGameError(f"{ROADMAP} must have one {LAST_SECTION.strip()!r} heading")
    candidates = candidate_lines((root / CANDIDATES).read_text(encoding="utf-8"), title)

    folder.mkdir(parents=True)
    write(folder / "README.md", README.format(title=title, anchor=slugify(title)))
    write(folder / "evidence-log.md", EVIDENCE_LOG.format(title=title))
    write(root / ROADMAP, roadmap.replace(LAST_SECTION, SECTION.format(title=title) + LAST_SECTION))
    for name in LOCAL_FOLDERS:
        (root / "local" / "games" / game / name).mkdir(parents=True, exist_ok=True)

    steps = [
        f"Created games/{game}/, its section in {ROADMAP}, and local/games/{game}/.",
        f"Put the game's image in local/games/{game}/disc/, and fill in the README's TODO lines.",
    ]
    if candidates:
        steps.append(f"Move what these lines of {CANDIDATES} say into the README, and delete them:")
        steps += [f"  {number}: {line}" for number, line in candidates]
    return steps


def create_spec(root: Path, game: str, size: int, release: str, endian: str) -> list[str]:
    """Create the game's spec, with one unknown field that covers the save."""
    folder = root / "games" / game
    if not (folder / "README.md").exists():
        raise NewGameError(f"games/{game}/ has no README.md; run new-game start first")
    existing = sorted(p.name for p in folder.glob("*.ksy"))
    if existing:
        raise NewGameError(f"games/{game}/ already has a spec: {', '.join(existing)}")
    if size <= 0:
        raise NewGameError("the size must be more than 0")
    # An id can't start with a digit.
    name = re.sub(r"^(?=\d)", "game_", game.replace("-", "_")) + "_save"
    # YAML reads ": " as a key, so the specs write "Harvest Moon - Back to Nature".
    title = game_title(folder).replace(": ", " - ")
    text = SPEC.format(id=name, title=title, release=release, endian=endian, size=size)
    write(folder / f"{name}.ksy", text)
    return [f"Created games/{game}/{name}.ksy. Run compile-specs to make its parser."]


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(
        prog="new-game", description="Start a game: its pages, its roadmap section, and its spec."
    )
    actions = parser.add_subparsers(dest="action", required=True)
    first = actions.add_parser("start", help="create the game's pages and roadmap section")
    first.add_argument("game", help="the folder's name, such as wild-arms")
    first.add_argument("--title", required=True, help="the game's title, such as 'Wild Arms'")
    second = actions.add_parser("spec", help="create the spec, once the save's size is known")
    second.add_argument("game", help="the game's folder in games/")
    second.add_argument("--size", required=True, type=lambda s: int(s, 0), help="the save's size, such as 0x4000")
    second.add_argument("--release", required=True, help="the serial of the release, such as SLUS-00958")
    second.add_argument("--endian", choices=("le", "be"), default="le", help="the byte order (default: le)")
    args = parser.parse_args(argv)
    try:
        if args.action == "start":
            lines = start(root, args.game, args.title)
        else:
            lines = create_spec(root, args.game, args.size, args.release, args.endian)
    except (OSError, NewGameError) as error:
        print(f"new-game: {error}", file=sys.stderr)
        return 2
    print("\n".join(lines).encode("ascii", "replace").decode("ascii"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
