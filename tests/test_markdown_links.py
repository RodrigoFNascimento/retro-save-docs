"""Tests for the Markdown link check, and the check of the repository's files."""

from __future__ import annotations

from pathlib import Path

from retrosave.markdown_links import anchors, check, links, markdown_files, slugify

ROOT = Path(__file__).resolve().parents[1]


def test_repository_links_and_anchors_resolve():
    files = markdown_files(ROOT)
    assert files, "git listed no Markdown files"
    problems = check(files)
    assert not problems, "broken links:\n" + "\n".join(problems)


def test_slugify_follows_github():
    assert slugify("E072: Hold the player's wedding, ride a cow") == "e072-hold-the-players-wedding-ride-a-cow"
    assert slugify("Run `extract-save` on a *card*") == "run-extract-save-on-a-card"
    assert slugify("See [the spec](spec.md) here") == "see-the-spec-here"
    assert slugify("snake_case and 2-part") == "snake_case-and-2-part"


def test_anchors_number_repeats_and_skip_fences():
    text = "# Title\n\n## Notes\n\n```markdown\n## Hidden\n```\n\n## Notes\n\n<a id=\"custom\"></a>\n"
    assert anchors(text) == {"title", "notes", "notes-1", "custom"}


def test_links_skip_code():
    text = (
        "See [a](a.md#x) and ![img](pic.png \"title\").\n"
        "Not `[code](skip.md)`.\n"
        "```\n[fenced](skip.md)\n```\n"
        "[ref]: docs/b.md#y\n"
    )
    assert links(text) == [(1, "a.md#x"), (1, "pic.png"), (6, "docs/b.md#y")]


def test_check_reports_missing_files_and_anchors(tmp_path):
    (tmp_path / "other.md").write_text("# Other\n\n## Part two\n", encoding="utf-8")
    source = tmp_path / "source.md"
    source.write_text(
        "# Source\n\n"
        "[ok](other.md#part-two) [self](#source) [web](https://example.com/x.md#nope)\n"
        "[gone](missing.md) [bad](other.md#part-three) [badself](#nope)\n",
        encoding="utf-8",
    )
    problems = check([source])
    assert len(problems) == 3
    assert problems[0].endswith("missing.md: no such file")
    assert problems[1].endswith("other.md#part-three: no heading with this anchor")
    assert problems[2].endswith("#nope: no heading with this anchor")
