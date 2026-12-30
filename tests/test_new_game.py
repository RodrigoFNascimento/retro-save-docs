"""Tests for new-game, in a made-up repository."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from retrosave import markdown_links
from retrosave.finish_check import check, open_items
from retrosave.new_game import LAST_SECTION, main
from retrosave.spec_coverage import gap_sizes, measure

REPO = Path(__file__).resolve().parents[1]
TITLE = "Game: The 2nd Hero's Tale"
CANDIDATES = f"# Candidate games\n\n| Game | Platform |\n| --- | --- |\n| {TITLE} | PlayStation |\n| Other | GBA |\n"


@pytest.fixture
def root(tmp_path):
    (tmp_path / "games").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/roadmap.md").write_text(f"# Roadmap\n\n{LAST_SECTION}\nSee it.\n", encoding="utf-8", newline="\n")
    (tmp_path / "docs/candidate-games.md").write_text(CANDIDATES, encoding="utf-8", newline="\n")
    return tmp_path


def files(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_start_creates_the_pages_and_the_section(root, capsys):
    assert main(["start", "game", "--title", TITLE], root) == 0
    out = capsys.readouterr().out
    assert f"5: | {TITLE} | PlayStation |" in out and "Other" not in out
    assert (root / "games/game/README.md").read_text(encoding="utf-8").startswith(f"# {TITLE}\n")
    assert (root / "local/games/game/disc").is_dir()
    roadmap = (root / "docs/roadmap.md").read_text(encoding="utf-8")
    assert roadmap.index(f"## {TITLE}\n") < roadmap.index(LAST_SECTION)
    assert len(open_items(roadmap, TITLE).splitlines()) == 12
    assert not any(b"\r" in data for data in files(root).values())
    result = check(root, "game", [])
    assert result.open and result.todos


def test_the_links_of_the_new_pages_resolve(root):
    """The pages link to the real guides, so check them against those."""
    main(["start", "game", "--title", TITLE], root)
    pages = [root / "games/game/README.md", root / "games/game/evidence-log.md", root / "docs/roadmap.md"]
    guides = [p for p in (REPO / "docs").glob("*.md") if not (root / "docs" / p.name).exists()]
    for path in (REPO / "AGENTS.md", *guides):
        (root / path.relative_to(REPO)).write_bytes(path.read_bytes())
    assert markdown_links.check(pages) == []


def test_the_real_roadmap_has_the_heading_that_start_needs():
    assert (REPO / "docs/roadmap.md").read_text(encoding="utf-8").count(LAST_SECTION) == 1


def test_start_changes_nothing_when_it_refuses(root):
    assert main(["start", "game", "--title", TITLE], root) == 0
    before = files(root)
    assert main(["start", "game", "--title", "Another"], root) == 2
    assert main(["start", "game-two", "--title", TITLE], root) == 2
    assert main(["start", "../Game", "--title", "Another"], root) == 2
    assert files(root) == before


def test_spec_covers_the_save_and_its_gap_is_on_the_roadmap(root):
    main(["start", "2nd-game", "--title", TITLE], root)
    assert main(["spec", "2nd-game", "--size", "0x2000", "--release", "SLUS-00000"], root) == 0
    text = (root / "games/2nd-game/game_2nd_game_save.ksy").read_text(encoding="utf-8")
    spec = yaml.safe_load(text)
    assert spec["meta"]["title"] == "Game - The 2nd Hero's Tale save (SLUS-00000), version 1"
    assert re.fullmatch(r"[a-z][a-z0-9_]*", spec["meta"]["id"])
    assert measure(text).count()["unknown"] == 0x2000
    items = open_items((root / "docs/roadmap.md").read_text(encoding="utf-8"), TITLE)
    assert [path for path, _, _ in gap_sizes(measure(text))] == ["unmapped"]
    assert "`unmapped`" in items
    assert main(["spec", "2nd-game", "--size", "0x2000", "--release", "SLUS-00000"], root) == 2


def test_spec_needs_a_started_game_and_a_size(root):
    assert main(["spec", "game", "--size", "16", "--release", "X"], root) == 2
    main(["start", "game", "--title", TITLE], root)
    assert main(["spec", "game", "--size", "0", "--release", "X"], root) == 2
