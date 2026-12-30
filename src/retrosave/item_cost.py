"""Add up the tokens and the time that a piece of work took in Claude Code.

Usage:
    item-cost [--since WHEN] [--until WHEN] [--session ID | --all-sessions]
              [--record ITEM] [--top N]
    item-cost --review

Claude Code keeps a record of each session as a .jsonl file in a folder for
the project, under ~/.claude/projects/. The script reads the token counts and
the times from the records of this repository, with those of the session's
subagents, and prints them for each model.

WHEN is a git commit, such as HEAD~3 or b039b13, or a local time, such as
"2026-12-30 09:00". Give --since the last commit before the work started. By
default, the script reads the whole of the newest session.

The tokens come in four kinds: new input, input written to the cache, input
read from the cache, and output. The cost weighs them by the API's list
prices, so that two models can be compared. It isn't what a subscription
pays. The active time leaves out each pause of more than five minutes, such
as waiting for the user.

--record adds a row to local/item-costs.md, with ITEM as its name. The table
stays out of the repository, because it shows the user's own usage.

The context line says how large the context was on average, how many calls
had more than 200,000 tokens, and how large it is now, for one session that
is still running.

--top lists the N tool results that put the most text into the context, with
the tool and what it was called for.

A process review is due after every five items, as docs/process-review.md
describes. --record says so when one is, and --review only says whether one
is. A review is a row whose name starts with "Process review: N changes". When
the last two made 0 changes, the next one is due after ten items.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COSTS = "local/item-costs.md"
COSTS_HEAD = """\
# What each item cost

| Date | Item | Models | Output tokens | Cost at list prices | Active time |
| --- | --- | --- | --- | --- | --- |
"""
REVIEW = re.compile(r"^Process review: (\d+) changes?\b")
REVIEW_EVERY = 5
CONTEXT_LIMIT = 200_000
PAUSE = timedelta(minutes=5)
KINDS = ("input", "write_5m", "write_1h", "read", "output")
# US dollars for a million tokens of each kind, by the start of the model's ID,
# from https://platform.claude.com/docs/en/about-claude/pricing on 2026-12-30.
PRICES = {
    "claude-fable-5-2": (8, 10, 16, 0.20, 40),
    "claude-opus-5-6": (4, 5, 8, 0.20, 20),
    "claude-opus-5-5": (4, 5, 8, 0.20, 20),
    "claude-sonnet-5-6": (2, 2.50, 4, 0.10, 10),
    "claude-sonnet-5-5": (2, 2.50, 4, 0.10, 10),
}
# Haiku 5.5 costs five times as much for a prompt of more than 100,000 tokens.
HAIKU = "claude-haiku-5-5"
HAIKU_PRICES = (0.10, 0.125, 0.20, 0.01, 0.50)
HAIKU_LIMIT = 100_000


class CostError(Exception):
    """The records can't be read as asked."""


@dataclass
class Message:
    """One answer of a model: its time, model, and tokens by kind."""

    time: datetime
    model: str
    tokens: tuple[int, ...]

    @property
    def cost(self) -> float | None:
        if self.model.startswith(HAIKU):
            factor = 5 if sum(self.tokens[:4]) > HAIKU_LIMIT else 1
            prices = tuple(price * factor for price in HAIKU_PRICES)
        else:
            prices = next((p for name, p in PRICES.items() if self.model.startswith(name)), None)
            if prices is None:
                return None
        return sum(n * price for n, price in zip(self.tokens, prices)) / 1_000_000


def parse_time(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def read_records(lines: Iterable[str]) -> tuple[dict[str, Message], list[datetime]]:
    """A record's answers by ID, and the time of every line.

    An answer takes several lines, each with the tokens so far, so the last
    line of each kind counts.
    """
    messages: dict[str, Message] = {}
    times = []
    for line in lines:
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue  # The last line of a running session can be cut short.
        if not isinstance(entry, dict) or "timestamp" not in entry:
            continue
        time = parse_time(entry["timestamp"])
        times.append(time)
        message = entry.get("message")
        if entry.get("type") != "assistant" or not isinstance(message, dict) or not message.get("usage"):
            continue
        usage = message["usage"]
        written = usage.get("cache_creation_input_tokens") or 0
        hour = (usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
        tokens = (
            usage.get("input_tokens") or 0,
            max(written - hour, 0),
            hour,
            usage.get("cache_read_input_tokens") or 0,
            usage.get("output_tokens") or 0,
        )
        old = messages.get(message["id"])
        if old:
            tokens = tuple(map(max, tokens, old.tokens))
            time = old.time
        messages[message["id"]] = Message(time, message.get("model") or "unknown", tokens)
    return messages, times


def active_time(times: list[datetime]) -> timedelta:
    """The time from the first to the last, without the pauses."""
    ordered = sorted(times)
    gaps = (b - a for a, b in zip(ordered, ordered[1:]))
    return sum((gap for gap in gaps if gap <= PAUSE), timedelta())


def project_folder(root: Path) -> Path:
    """Where Claude Code keeps the records of the sessions in a folder."""
    config = os.environ.get("CLAUDE_CONFIG_DIR")
    base = Path(config) if config else Path.home() / ".claude"
    return base / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root))


def session_files(folder: Path, session: str | None, every: bool) -> list[Path]:
    """The records to read: a session's own file, and those of its subagents."""
    files = sorted(folder.glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    if session:
        files = [p for p in files if p.stem.startswith(session)]
    if not files:
        raise CostError(f"no session record found in {folder}")
    if not every:
        files = files[-1:]
    return [path for main in files for path in (main, *sorted((folder / main.stem).glob("subagents/*.jsonl")))]


def moment(root: Path, text: str) -> datetime:
    """A local time, or the time of a commit."""
    try:
        return datetime.fromisoformat(text).astimezone()
    except ValueError:
        pass
    result = subprocess.run(
        ["git", "log", "-1", "--format=%cI", text, "--"], cwd=root, capture_output=True, text=True
    )
    if result.returncode or not result.stdout.strip():
        raise CostError(f"{text!r} is neither a commit nor a time such as '2026-12-30 09:00'")
    return parse_time(result.stdout.strip())


@dataclass
class Total:
    """What the work took: tokens by model and kind, cost, and active time."""

    tokens: dict[str, tuple[int, ...]]
    cost: float
    unpriced: set[str]
    active: timedelta


def total(files: list[Path], since: datetime | None, until: datetime | None) -> Total:
    messages: dict[str, Message] = {}
    times: list[datetime] = []
    for path in files:
        with open(path, encoding="utf-8") as lines:
            found, seen = read_records(lines)
        messages.update(found)  # A forked session repeats the messages of the first.
        times += seen

    def inside(time: datetime) -> bool:
        return (since is None or time > since) and (until is None or time <= until)

    tokens: dict[str, tuple[int, ...]] = {}
    cost, unpriced = 0.0, set()
    for message in messages.values():
        if not inside(message.time) or not any(message.tokens):
            continue
        so_far = tokens.get(message.model, (0,) * len(KINDS))
        tokens[message.model] = tuple(a + b for a, b in zip(so_far, message.tokens))
        if message.cost is None:
            unpriced.add(message.model)
        else:
            cost += message.cost
    return Total(tokens, cost, unpriced, active_time([t for t in times if inside(t)]))


def minutes(time: timedelta) -> str:
    whole = round(time.total_seconds() / 60)
    return f"{whole // 60} h {whole % 60:02} min" if whole >= 60 else f"{whole} min"


def report(result: Total) -> list[str]:
    names = ("new input", "cache write", "cache read", "output")
    out = [f"{'model':<24}" + "".join(f"{name:>14}" for name in names)]
    for model, (new, short, hour, read, output) in sorted(result.tokens.items()):
        out.append(f"{model:<24}" + "".join(f"{n:>14,}" for n in (new, short + hour, read, output)))
    out.append(f"Cost at the API's list prices: ${result.cost:.2f}")
    if result.unpriced:
        out.append(f"  without {', '.join(sorted(result.unpriced))}, whose price the script doesn't know")
    out.append(f"Active time: {minutes(result.active)}")
    return out


def row(item: str, result: Total) -> str:
    models = ", ".join(sorted(m.removeprefix("claude-") for m in result.tokens))
    output = sum(tokens[4] for tokens in result.tokens.values())
    cost = f"${result.cost:.2f}" + (" or more" if result.unpriced else "")
    item = item.replace("|", "\\|")
    return f"| {date.today().isoformat()} | {item} | {models} | {output:,} | {cost} | {minutes(result.active)} |"


def record(path: Path, line: str) -> None:
    """Add a row at the end of the page's table, which ends the page. Creates the page."""
    path.parent.mkdir(exist_ok=True)
    text = (path.read_text(encoding="utf-8") if path.exists() else COSTS_HEAD).rstrip("\n")
    if not text.splitlines()[-1].startswith("|"):
        raise CostError(f"{path.name} must end with its table")
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(f"{text}\n{line}\n")


def review_status(table: str) -> str:
    """Whether a process review is due, from the names in the table's rows."""
    names = [line.split(" | ")[1] for line in table.splitlines() if re.match(r"\| \d{4}-\d\d-\d\d \| ", line)]
    reviews = [(i, int(match[1])) for i, name in enumerate(names) if (match := REVIEW.match(name))]
    since = len(names) - (reviews[-1][0] + 1 if reviews else 0)
    idle = len(reviews) >= 2 and not any(changes for _, changes in reviews[-2:])
    every = REVIEW_EVERY * 2 if idle else REVIEW_EVERY
    if since >= every:
        return f"A process review is due: {since} items since the last one. See docs/process-review.md."
    return f"No process review is due: {since} of {every} items since the last one."


def context_lines(files: list[Path], since: datetime | None, until: datetime | None, running: bool) -> list[str]:
    """How large the main sessions' context was, and is now when one is running."""
    messages: dict[str, Message] = {}
    for path in files:
        if path.parent.name != "subagents":
            with open(path, encoding="utf-8") as lines:
                messages.update(read_records(lines)[0])
    ordered = sorted((m for m in messages.values() if any(m.tokens)), key=lambda m: m.time)
    sizes = [
        sum(m.tokens[:4]) for m in ordered if (since is None or m.time > since) and (until is None or m.time <= until)
    ]
    if not sizes:
        return []
    above = sum(size > CONTEXT_LIMIT for size in sizes)
    out = [
        f"Context: {sum(sizes) // len(sizes):,} tokens on average over {len(sizes):,} calls, "
        f"{100 * above / len(sizes):.0f}% of them above {CONTEXT_LIMIT:,}"
    ]
    if running:
        out.append(f"Context now: {sizes[-1]:,} tokens")
        if sizes[-1] > CONTEXT_LIMIT:
            out[-1] += "; change sessions after this item"
    return out


def label(call: dict) -> str:
    """What a tool was called for, in a few words."""
    given = call.get("input") or {}
    keys = ("description", "command", "file_path", "path", "url", "query", "pattern")
    text = " ".join(str(next((given[k] for k in keys if given.get(k)), "")).split())
    return re.sub(r"^cd (\"[^\"]*\"|\S+?) ?(;|&&) ?", "", text)[:80]


def largest_results(files: list[Path], since: datetime | None, until: datetime | None, count: int) -> list[str]:
    """The tool results with the most text: their characters, tool, and purpose."""
    calls: dict[str, dict] = {}
    sizes: dict[str, int] = {}
    for path in files:
        with open(path, encoding="utf-8") as lines:
            for line in lines:
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                message = entry.get("message") if isinstance(entry, dict) else None
                content = message.get("content") if isinstance(message, dict) else None
                if not isinstance(content, list) or "timestamp" not in entry:
                    continue
                time = parse_time(entry["timestamp"])
                for block in content:
                    if not isinstance(block, dict):
                        continue
                    if block.get("type") == "tool_use":
                        calls[block["id"]] = block
                    elif block.get("type") == "tool_result":
                        if (since and time <= since) or (until and time > until):
                            continue
                        body = block.get("content") or ""
                        if isinstance(body, list):
                            body = "".join(b.get("text") or "" for b in body if isinstance(b, dict))
                        sizes[block["tool_use_id"]] = len(body)
    out = [f"Largest tool results, of {len(sizes)} with {sum(sizes.values()):,} characters:"]
    for name, size in sorted(sizes.items(), key=lambda item: -item[1])[:count]:
        call = calls.get(name, {})
        out.append(f"{size:>9,}  {call.get('name', 'unknown')}: {label(call)}")
    return out


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(
        prog="item-cost", description="Add up the tokens and the time that a piece of work took."
    )
    parser.add_argument("--since", help="the commit or local time after which the work started")
    parser.add_argument("--until", help="the commit or local time at which it ended (default: now)")
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--session", help="the start of a session's ID (default: the newest session)")
    which.add_argument("--all-sessions", action="store_true", help="read every session of the project")
    parser.add_argument("--record", metavar="ITEM", help=f"add a row with this name to {COSTS}")
    parser.add_argument("--top", type=int, metavar="N", help="list the N tool results with the most text")
    parser.add_argument("--review", action="store_true", help="only say whether a process review is due")
    args = parser.parse_args(argv)
    costs = root / COSTS
    if args.review:
        print(review_status(costs.read_text(encoding="utf-8") if costs.exists() else ""))
        return 0
    try:
        since = moment(root, args.since) if args.since else None
        until = moment(root, args.until) if args.until else None
        files = session_files(project_folder(root), args.session, args.all_sessions)
        result = total(files, since, until)
        if not result.tokens:
            raise CostError("the sessions have no answers in that time")
        if args.record:
            record(costs, row(args.record, result))
        context = context_lines(files, since, until, not args.all_sessions and until is None)
        top = largest_results(files, since, until, args.top) if args.top else []
    except (OSError, CostError) as error:
        print(f"item-cost: {error}", file=sys.stderr)
        return 2
    lines = report(result) + context + top
    if args.record:
        lines.append(review_status(costs.read_text(encoding="utf-8")))
    print("\n".join(lines).encode("ascii", "replace").decode("ascii"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
