"""Tests for item-cost, on made-up session records."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from retrosave import item_cost
from retrosave.item_cost import Message, active_time, main, project_folder, read_records, report, review_status, row, session_files, total

START = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)


def answer(minute, name, output, model="claude-opus-5-6", read=0, hour=0, short=0):
    usage = {
        "input_tokens": 1,
        "cache_creation_input_tokens": hour + short,
        "cache_creation": {"ephemeral_1h_input_tokens": hour, "ephemeral_5m_input_tokens": short},
        "cache_read_input_tokens": read,
        "output_tokens": output,
    }
    time = (START + timedelta(minutes=minute)).isoformat().replace("+00:00", "Z")
    return json.dumps({"type": "assistant", "timestamp": time, "message": {"id": name, "model": model, "usage": usage}})


def test_an_answer_on_several_lines_counts_once():
    messages, times = read_records([answer(0, "a", 5), answer(1, "a", 90, hour=7, short=2), '{"type": "cut'])
    assert [m.tokens for m in messages.values()] == [(1, 2, 7, 0, 90)]
    assert messages["a"].time == START and len(times) == 2


def test_costs_follow_the_price_of_each_kind():
    million = 1_000_000
    assert Message(START, "claude-opus-5-6", (million,) * 5).cost == pytest.approx(4 + 5 + 8 + 0.2 + 20)
    assert Message(START, "claude-haiku-5-5", (0, 0, 0, 0, million)).cost == pytest.approx(0.5)
    assert Message(START, "claude-haiku-5-5", (100_001, 0, 0, 0, million)).cost == pytest.approx(0.0500005 + 2.5)
    assert Message(START, "another", (million,) * 5).cost is None


def test_active_time_leaves_out_long_pauses():
    times = [START + timedelta(minutes=m) for m in (0, 4, 60, 63)]
    assert active_time(times) == timedelta(minutes=7)
    assert active_time([]) == timedelta()


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A repository folder with two sessions, the newer with a subagent."""
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))
    root = tmp_path / "a repo"
    root.mkdir()
    folder = project_folder(root)
    (folder / "new/subagents").mkdir(parents=True)
    (folder / "old.jsonl").write_text(answer(0, "a", 10) + "\n", encoding="utf-8")
    (folder / "new.jsonl").write_text(answer(9, "b", 20) + "\n" + answer(60, "c", 40) + "\n", encoding="utf-8")
    (folder / "new/subagents/agent-1.jsonl").write_text(
        answer(10, "d", 7, model="claude-sonnet-5-6") + "\n", encoding="utf-8"
    )
    item_cost.os.utime(folder / "old.jsonl", (1, 1))
    return root


def test_the_newest_session_counts_with_its_subagents(project):
    folder = project_folder(project)
    assert [p.name for p in session_files(folder, None, False)] == ["new.jsonl", "agent-1.jsonl"]
    result = total(session_files(folder, None, False), None, START + timedelta(minutes=30))
    assert {model: tokens[4] for model, tokens in result.tokens.items()} == {"claude-opus-5-6": 20, "claude-sonnet-5-6": 7}
    result = total(session_files(folder, None, True), None, None)
    assert result.tokens["claude-opus-5-6"][4] == 70
    assert [p.name for p in session_files(folder, "ol", False)] == ["old.jsonl"]


def test_unknown_models_are_named(project):
    path = project_folder(project) / "old.jsonl"
    path.write_text(answer(0, "a", 10, model="another") + "\n", encoding="utf-8")
    result = total([path], None, None)
    assert "without another" in "\n".join(report(result))
    assert "| $0.00 or more |" in row("x", result)


def test_record_adds_a_row_to_the_table(project, capsys):
    assert main(["--until", "2026-01-01T12:30+00:00", "--record", "Test | it"], project) == 0
    text = (project / "local/item-costs.md").read_text(encoding="utf-8")
    assert "| Test \\| it | opus-5-6, sonnet-5-6 | 27 | $0.00 | 1 min |" in text.splitlines()[-1]
    assert main(["--session", "old", "--record", "Second"], project) == 0
    assert len((project / "local/item-costs.md").read_text(encoding="utf-8").splitlines()) == 6
    assert "output" in capsys.readouterr().out


def test_main_refuses_times_it_cant_read_or_fill(project):
    assert main(["--since", "not-a-commit"], project) == 2
    assert main(["--since", "2027-01-01"], project) == 2


def table(*names):
    return item_cost.COSTS_HEAD + "".join(f"| 2026-01-01 | {name} | opus | 1 | $1.00 | 1 min |\n" for name in names)


def test_a_review_is_due_after_five_items():
    assert review_status("") == "No process review is due: 0 of 5 items since the last one."
    assert "4 of 5" in review_status(table(*"abcd"))
    assert "is due: 5 items" in review_status(table(*"abcde"))
    assert "1 of 5" in review_status(table(*"abcde", "Process review: 2 changes", "f"))


def test_reviews_that_change_nothing_come_less_often():
    nothing = "Process review: 0 changes"
    assert "5 of 10" in review_status(table(nothing, nothing, *"abcde"))
    assert "is due" in review_status(table(nothing, nothing, *"abcdefghij"))
    assert "is due" in review_status(table(nothing, "Process review: 1 change", *"abcde"))


def test_top_lists_the_largest_results(project, capsys):
    path = project_folder(project) / "new.jsonl"
    time = START.isoformat()
    calls = [
        {"type": "tool_use", "id": "1", "name": "Bash", "input": {"description": "List it"}},
        {"type": "tool_use", "id": "2", "name": "Read", "input": {"file_path": "a.md"}},
    ]
    results = [
        {"type": "tool_result", "tool_use_id": "1", "content": "x" * 10},
        {"type": "tool_result", "tool_use_id": "2", "content": [{"type": "text", "text": "y" * 2000}]},
    ]
    with open(path, "a", encoding="utf-8") as file:
        for kind, content in (("assistant", calls), ("user", results)):
            file.write(json.dumps({"type": kind, "timestamp": time, "message": {"content": content}}) + "\n")
    assert main(["--top", "1"], project) == 0
    out = capsys.readouterr().out
    assert "of 2 with 2,010 characters" in out and "2,000  Read: a.md" in out and "List it" not in out


def test_review_reads_only_the_table(project, capsys):
    assert main(["--review"], project) == 0
    assert "No process review is due" in capsys.readouterr().out


def test_the_context_line_reads_main_sessions_only(project, capsys):
    path = project_folder(project) / "new.jsonl"
    path.write_text(answer(0, "a", 1, read=99_999) + "\n" + answer(1, "b", 1, read=299_999) + "\n", encoding="utf-8")
    main([], project)
    out = capsys.readouterr().out
    assert "Context: 200,000 tokens on average over 2 calls, 50% of them above 200,000" in out
    assert "Context now: 300,000 tokens; change sessions after this item" in out
    main(["--until", "2026-01-01T12:00:30+00:00"], project)
    assert "Context now" not in capsys.readouterr().out


def test_a_command_without_a_description_names_itself():
    assert item_cost.label({"input": {"command": 'cd "C:/a repo" && uv  run x'}}) == "uv run x"
    assert item_cost.label({"input": {"command": "cd C:/repo; ls\nwc"}}) == "ls wc"
    assert item_cost.label({"input": {"command": "ls", "description": "List files"}}) == "List files"
