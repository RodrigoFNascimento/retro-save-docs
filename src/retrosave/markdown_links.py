"""Check the relative links and heading anchors of the repository's Markdown.

The tests run `check` on every tracked Markdown file, so a broken link fails
them. A link breaks when its file doesn't exist, or when its `#anchor` names
no heading of the file it points to. Links with a scheme, such as `https:`,
aren't checked.

Anchors follow GitHub's rule: the heading's text in lowercase, without
punctuation other than hyphens and underscores, with each space turned into
a hyphen. A repeated heading gets `-1`, `-2`, and so on.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)[ \t]*#*[ \t]*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(`+).+?\1")
# An inline link or image: [text](target "title").
INLINE_LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]*)>?(?:\s+\"[^\"]*\")?\s*\)")
REFERENCE_LINK = re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)")
HTML_ANCHOR = re.compile(r"<a\s+(?:id|name)=\"([^\"]+)\"")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def slugify(heading: str) -> str:
    """Return the anchor GitHub gives a heading's text, before numbering."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = text.replace("`", "").replace("*", "")
    text = re.sub(r"<[^>]+>", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def outside_fences(text: str) -> list[tuple[int, str]]:
    """Return each line outside fenced code blocks, with its line number."""
    lines = []
    fence = None
    for number, line in enumerate(text.splitlines(), start=1):
        match = FENCE.match(line)
        if fence is None and match:
            fence = match.group(1)
        elif fence is not None:
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence):
                fence = None
        else:
            lines.append((number, line))
    return lines


def anchors(text: str) -> set[str]:
    """Return the anchors a Markdown file's headings and HTML anchors give."""
    found: set[str] = set()
    counts: dict[str, int] = {}
    for _, line in outside_fences(text):
        found.update(HTML_ANCHOR.findall(line))
        match = HEADING.match(line)
        if not match:
            continue
        slug = slugify(match.group(2))
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        found.add(slug if count == 0 else f"{slug}-{count}")
    return found


def links(text: str) -> list[tuple[int, str]]:
    """Return each link target outside code, with its line number."""
    found = []
    for number, line in outside_fences(text):
        line = INLINE_CODE.sub("", line)
        found.extend((number, target) for target in INLINE_LINK.findall(line))
        match = REFERENCE_LINK.match(line)
        if match:
            found.append((number, match.group(1)))
    return found


def markdown_files(root: Path) -> list[Path]:
    """Return the Markdown files that git tracks under root."""
    result = subprocess.run(
        ["git", "ls-files", "-z", "--", "*.md"],
        cwd=root,
        capture_output=True,
        check=True,
    )
    names = result.stdout.decode("utf-8").split("\0")
    return [root / name for name in names if name]


def check(files: list[Path]) -> list[str]:
    """Return a line for each broken relative link or anchor in files."""
    cache: dict[Path, set[str]] = {}

    def anchors_of(path: Path) -> set[str]:
        if path not in cache:
            cache[path] = anchors(path.read_text(encoding="utf-8"))
        return cache[path]

    problems = []
    for source in files:
        for number, target in links(source.read_text(encoding="utf-8")):
            if not target or SCHEME.match(target):
                continue
            path_part, _, anchor = target.partition("#")
            path = (source.parent / unquote(path_part)).resolve() if path_part else source.resolve()
            where = f"{source.as_posix()}:{number}: {target}"
            if not path.exists():
                problems.append(f"{where}: no such file")
            elif anchor and path.suffix.lower() == ".md" and unquote(anchor) not in anchors_of(path):
                problems.append(f"{where}: no heading with this anchor")
    return problems
