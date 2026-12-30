"""Check that the pages that state a game's progress agree with its spec.

Suikoden's entry in the candidate games still said "Started" after every byte
of its save was verified. So a started game may not be a candidate, and the
counts in docs/progress.md must match each game's write-up and spec. The
README gives the progress in words, because a count of 100% there read as a
finished game: it may say "Finished" only when the game's full check did.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from retrosave.finish_check import open_items, open_rows, read_records
from retrosave.spec_coverage import measure

ROOT = Path(__file__).resolve().parents[1]
GAMES = sorted(p.parent for p in (ROOT / "games").glob("*/README.md"))
PUBLISHED = [g for g in GAMES if (g / "save-layout.md").exists()]
# The spec that covers the whole save, where a game has more than one.
MAIN_SPEC = {"harvest-moon-back-to-nature": "hmbtn_save_image.ksy"}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def title(game: Path) -> str:
    return read(game / "README.md").splitlines()[0].removeprefix("# ")


def candidates(page: str) -> set[str]:
    """The games in the page's tables and lists, without their platforms."""
    rows = re.findall(r"^\| ([^|]+?) \|", page, flags=re.M)
    items = re.findall(r"^- (.+?) \(", page, flags=re.M)
    return set(rows + items)


def counts_row(page: str, game: str) -> tuple[str, str] | None:
    """The verified share and the open entries that docs/progress.md gives."""
    link = re.escape(f"](../games/{game}/save-layout.md)")
    row = re.search(rf"^\| \[[^\]]+{link} \| ([\d.]+%) \| (\d+) \|$", page, flags=re.M)
    return (row[1], row[2]) if row else None


def progress(readme: str, game: str) -> str | None:
    """The progress that the README's status table gives."""
    link = re.escape(f"](games/{game}/save-layout.md)")
    row = re.search(rf"^\| \[[^\]]+{link} \| [^|]+ \| ([^|]+) \| [^|]+ \|$", readme, flags=re.M)
    return row[1] if row else None


def share(verified: int, size: int) -> str:
    """Rounded as spec-coverage does, but 100% only when every byte is verified."""
    if verified == size:
        return "100%"
    return f"{min(100 * verified / size, 99.9):.1f}%"


def test_no_started_game_is_a_candidate():
    left = candidates(read(ROOT / "docs" / "candidate-games.md")) & {title(g) for g in GAMES}
    assert not left, f"delete from docs/candidate-games.md: {', '.join(sorted(left))}"


@pytest.mark.parametrize("game", PUBLISHED, ids=lambda g: g.name)
def test_progress_counts_match_the_write_up_and_spec(game):
    assert re.search(r"^Last updated: \d{4}-\d\d-\d\d\. ", read(game / "save-layout.md"), flags=re.M)
    specs = sorted(game.glob("*.ksy"))
    main = game / MAIN_SPEC[game.name] if game.name in MAIN_SPEC else specs[0]
    coverage = measure(read(main))
    expected = (share(coverage.count()["verified"], coverage.size), str(len(open_rows(game)[0])))
    assert counts_row(read(ROOT / "docs" / "progress.md"), game.name) == expected


@pytest.mark.parametrize("game", PUBLISHED, ids=lambda g: g.name)
def test_readme_says_finished_only_after_a_full_check(game):
    said = progress(read(ROOT / "README.md"), game.name)
    assert said in ("Usable", "Almost finished", "Finished")
    if said == "Finished":
        assert game.name in read_records(ROOT), "no full check is recorded"
        assert not open_items(read(ROOT / "docs" / "roadmap.md"), title(game)), "the roadmap has open items"


def test_finished_items_are_on_their_own_page():
    """The roadmap held 60 KB of finished items around the few open ones."""
    done = [line[:70] for line in read(ROOT / "docs" / "roadmap.md").splitlines() if line.startswith("- [x]")]
    assert not done, f"move to docs/roadmap-done.md: {done}"
    assert "- [ ]" not in read(ROOT / "docs" / "roadmap-done.md")


def test_candidates_reads_tables_and_lists():
    page = "| Game | Platform |\n| --- | --- |\n| Game II | GBA | See Game. |\n\n- Other (PlayStation)\n"
    assert candidates(page) == {"Game", "---", "Game II", "Other"}


def test_share_is_100_only_for_every_byte():
    assert share(9999, 10000) == "99.9%"
    assert share(31679, 31877) == "99.4%"
    assert share(5, 5) == "100%"
