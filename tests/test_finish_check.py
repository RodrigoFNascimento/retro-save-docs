"""Tests for finish-check, on a made-up game."""

from __future__ import annotations

import subprocess

import pytest

from retrosave import finish_check
from retrosave.finish_check import check, commits_since_version, main, mentions, open_items, report, status_rows

SPEC = "seq:\n- {id: a, size: 3, -status: verified}\n- {id: b, size: 1, -status: unknown, -why: Unused.}\n"
LAYOUT = "# Save layout\n\n| Field | Status |\n| --- | --- |\n| a | Verified |\n"


@pytest.fixture
def root(tmp_path):
    for name, title in (("game", "Game"), ("game-ii", "Game II")):
        folder = tmp_path / "games" / name
        folder.mkdir(parents=True)
        (folder / "README.md").write_text(f"# {title}\n", encoding="utf-8")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "roadmap.md").write_text("# Roadmap\n\n## Game\n\n- [x] Done.\n", encoding="utf-8")
    (tmp_path / "games/game/save-layout.md").write_text(LAYOUT, encoding="utf-8")
    (tmp_path / "games/game/game_save.ksy").write_text(SPEC, encoding="utf-8")
    return tmp_path


def test_nothing_open_still_asks_for_a_reader(root):
    result = check(root, "game", ["games/game/README.md"])
    assert not result.open
    assert result.coverage == ["game_save.ksy: 3 of 4 bytes verified, 1 fields with a -why key"]
    assert report(result)[-1].startswith("No open work found. Read")


def test_each_kind_of_open_work_counts(root):
    spec = root / "games/game/game_save.ksy"
    spec.write_text(SPEC.replace(", -why: Unused.", ""), encoding="utf-8")
    assert check(root, "game", []).fields == ["game_save.ksy: b, 1 bytes"]
    spec.write_text(SPEC + "- {id: c, size: 2}\n", encoding="utf-8")
    assert check(root, "game", []).fields == ["game_save.ksy: 2 bytes with no status"]
    spec.write_text(SPEC, encoding="utf-8")
    (root / "docs/roadmap.md").write_text("## Game\n\n- [ ] Test it.\n", encoding="utf-8")
    assert check(root, "game", []).items == ["- [ ] Test it."]
    (root / "docs/roadmap.md").write_text("", encoding="utf-8")
    (root / "games/game/README.md").write_text("# Game\n\nTODO: the release.\n", encoding="utf-8")
    result = check(root, "game", [])
    assert result.open and result.todos == ["README.md:3: TODO: the release."]


def test_a_game_without_a_spec_or_write_up_is_open(root):
    assert len(check(root, "game-ii", []).fields) == 2


def test_open_rows_are_listed_but_dont_fail_the_check(root):
    layout = LAYOUT + "| b \\| c | Hypothesized |\n"
    (root / "games/game/save-layout.md").write_text(layout, encoding="utf-8")
    result = check(root, "game", [])
    assert result.rows == ["save-layout.md:6: b \\| c - Hypothesized"]
    assert result.row_counts == ["save-layout.md: 1 of 2 rows"]
    assert not result.open


def test_status_rows_reads_only_the_status_column():
    text = (
        "| Meaning | Status |\n| --- | --- |\n| Unknown soldier | Verified |\n"
        "| x | Verified ([E001](log.md#e001-find-the-unknown-byte)) |\n"
        "| y | Verified for one; the rest is hypothesized |\n\n"
        "| Meaning | Notes |\n| --- | --- |\n| z | Unknown |\n\n"
        "```\n| A | Status |\n| - | - |\n| w | Unknown |\n```\n"
    )
    total, rows = status_rows(text)
    assert total == 3
    assert [(number, first) for number, first, _ in rows] == [(5, "y")]


def test_mentions_tells_a_sequel_from_the_first_game():
    text = "Game II is new.\nGame and Game II.\nGame's save.\nGames.\n- [x] Game.\n- [ ] Game.\n"
    titles = ["Game", "Game II"]
    assert mentions(text, "Game", titles) == [2, 3, 6]
    assert mentions(text, "Game II", titles) == [1, 2]


def test_open_items_reads_only_the_games_sections():
    roadmap = "# Roadmap\n\n## Game\n\n- [x] `a`\n- [ ] `b`\n\n## Game, map\n\n- [ ] `c`\n\n## Game II\n\n- [ ] `d`\n"
    assert open_items(roadmap, "Game") == "- [ ] `b`\n- [ ] `c`"


def test_report_cuts_long_lists_unless_asked(root):
    result = check(root, "game", [])
    result.items = [f"- [ ] Item {i}" for i in range(12)]
    assert "  and 2 more; --all lists them" in report(result)
    assert "  - [ ] Item 11" in report(result, show_all=True)


def test_commits_since_version_starts_at_the_last_version_line(root):
    def git(*args):
        subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.com", *args], cwd=root, check=True)

    def commit(name, text, message):
        (root / "games/game" / name).write_text(text, encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", message)

    git("init", "-q")
    commit("save-layout.md", LAYOUT, "no version")
    assert commits_since_version(root, "game") == []
    commit("save-layout.md", LAYOUT + "\nVersion 1, 2026-01-01. A page.\n", "version 1")
    commit("evidence-log.md", "# Log\n", "log only")
    assert commits_since_version(root, "game") == []
    commit("save-layout.md", LAYOUT + "| b | Verified |\n\nVersion 1, 2026-01-01. A page.\n", "a field")
    assert [line.split(" ", 1)[1] for line in commits_since_version(root, "game")] == ["a field"]


def test_main_reads_the_tracked_pages_and_gives_a_status(root, capsys, monkeypatch):
    monkeypatch.setattr(finish_check, "commits_since_version", lambda *_: [])
    monkeypatch.setattr(finish_check, "tracked_pages", lambda _: ["docs/roadmap.md", "games/game/evidence-log.md"])
    assert main(["game"], root) == 0
    assert "docs/roadmap.md: 3" in capsys.readouterr().out
    assert main(["game-ii"], root) == 1
    assert main(["other"], root) == 2
