"""Tests for evidence-log, on a small synthetic log."""

from __future__ import annotations

from retrosave import evidence_log
from retrosave.evidence_log import parse, shorten, statuses

LOG = """# Evidence log: Sample game

Add entries newest first, in this form:

```markdown
## E001: SHORT_TITLE

- **Conclusion:** CONCLUSION (status: verified | hypothesized | unknown)
```

## E003: Load a save with junk in the player's name

- **Date:** 2026-12-01
- **Change:** edited the name
  - a nested note that isn't the conclusion
- **Conclusion:** the game keeps the name × 2 as saved (status: verified), and its padding (status: hypothesized, no experiment read it)

## E002: Ship one turnip

- **Date:** 2026-11-30
- **Conclusion:**
  - the money rises by the turnip's price (status: verified)
  - the shipping count is unclear (status: unknown)

## E001: Match RAM to the first save

- **Date:** 2026-11-29
- **Conclusion:** the game builds the save in one buffer (status: verified)
"""


def test_parse_reads_entries_and_skips_the_template():
    entries = parse(LOG)
    assert [entry.id for entry in entries] == ["E003", "E002", "E001"]
    assert entries[0].title == "Load a save with junk in the player's name"
    assert entries[0].anchor == "e003-load-a-save-with-junk-in-the-players-name"
    assert entries[1].conclusion.startswith("the money rises")
    assert "shipping count" in entries[1].conclusion
    assert "nested note" not in entries[0].conclusion


def test_statuses_and_shorten():
    entry = parse(LOG)[0]
    assert statuses(entry.conclusion) == ["verified", "hypothesized"]
    assert shorten(entry.conclusion, 0) == "the game keeps the name × 2 as saved, and its padding"
    assert shorten(entry.conclusion, 25) == "the game keeps the..."


def write_log(tmp_path):
    folder = tmp_path / "games" / "sample"
    folder.mkdir(parents=True)
    log = folder / "evidence-log.md"
    log.write_text(LOG, encoding="utf-8", newline="\n")
    return log


def test_main_lists_a_range_in_ascii(tmp_path, capsys):
    log = write_log(tmp_path)
    assert evidence_log.main([str(log), "--from", "E002", "--to", "3"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "E003: Load a save with junk in the player's name"
    assert lines[1] == "  the game keeps the name x 2 as saved, and its padding (status: verified, hypothesized)"
    assert lines[2] == "  [E003](evidence-log.md#e003-load-a-save-with-junk-in-the-players-name)"
    assert lines[3] == "E002: Ship one turnip"
    assert lines[-1] == "2 entries"
    assert all(line.isascii() for line in lines)


def test_main_prints_links_relative_to_another_file(tmp_path, capsys):
    log = write_log(tmp_path)
    other = tmp_path / "docs" / "roadmap.md"
    assert evidence_log.main([str(log), "--from", "2", "--links", "--links-from", str(other)]) == 0
    assert capsys.readouterr().out.strip() == (
        "[E003](../games/sample/evidence-log.md#e003-load-a-save-with-junk-in-the-players-name), "
        "[E002](../games/sample/evidence-log.md#e002-ship-one-turnip)"
    )


def test_main_reports_no_match(tmp_path, capsys):
    log = write_log(tmp_path)
    assert evidence_log.main([str(log), "--from", "E009"]) == 1
    assert "No entries match" in capsys.readouterr().err
