"""Check that the roadmap covers everything a game's save layout leaves open.

A game isn't finished because its roadmap items are checked off: Suikoden's
ran out while 14.6% of its save was unknown. So each field that isn't
verified needs a `-why` key, which says why no experiment can settle it, or
an open roadmap item of its game that names it in backticks.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from retrosave.finish_check import NOT_MEASURED, open_items
from retrosave.spec_coverage import MISSING, UNDESCRIBED, gap_sizes, measure

ROOT = Path(__file__).resolve().parents[1]
SPECS = [p for p in sorted((ROOT / "games").glob("*/*.ksy")) if p.name not in NOT_MEASURED]


def uncovered(spec: str, items: str) -> list[str]:
    """The gaps with no reason and no open item that names the field."""
    return [
        path
        for path, _, why in gap_sizes(measure(spec))
        if not why and f"`{path.split('.')[-1].removesuffix('[]')}`" not in items
    ]


@pytest.mark.parametrize("spec", SPECS, ids=lambda p: p.name)
def test_every_gap_has_a_reason_or_an_open_roadmap_item(spec):
    text = spec.read_text(encoding="utf-8")
    counts = measure(text).count()
    assert counts[MISSING] == counts[UNDESCRIBED] == 0
    game = (spec.parent / "README.md").read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
    items = open_items((ROOT / "docs" / "roadmap.md").read_text(encoding="utf-8"), game)
    left = uncovered(text, items)
    assert not left, f"{game}: add a roadmap item or a -why key for: {', '.join(left)}"


def test_uncovered_needs_a_reason_or_the_fields_name():
    spec = "seq:\n- {id: a, size: 1, -status: unknown}\n- {id: b, size: 1, -status: unknown, -why: Unused.}\n- {id: c, size: 1, -status: verified}\n"
    assert uncovered(spec, "") == ["a"]
    assert uncovered(spec, "- [ ] Test `a`.") == []
