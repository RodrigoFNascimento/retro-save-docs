"""Tests for spec-coverage, on small synthetic specs."""

from __future__ import annotations

from pathlib import Path

import pytest

from retrosave import spec_coverage
from retrosave.spec_coverage import MISSING, UNDESCRIBED, SpecError, measure

ROOT = Path(__file__).resolve().parents[1]

SPEC = """
meta:
  id: sample
  endian: le
seq:
  - id: header
    type: u2
    -status: verified
  - id: records
    type: record
    size: 6
    repeat: expr
    repeat-expr: 2
  - id: block
    type: block
    size: 0x10
  - id: tail
    size: 4
    -status: unknown
types:
  record:
    seq:
      - id: value
        type: u4
        -status: [verified, verified, hypothesized, hypothesized]
      - id: rest
        size-eos: true
        -status: unknown
  block:
    instances:
      known:
        pos: 2
        type: u2
        -status: hypothesized
      flags:
        value: 1
"""


def test_marks_each_byte_with_its_innermost_status():
    coverage = measure(SPEC)
    assert coverage.size == 2 + 12 + 16 + 4
    s = coverage.statuses
    assert s[0:2] == ["verified"] * 2
    record = ["verified", "verified", "hypothesized", "hypothesized", "unknown", "unknown"]
    assert s[2:8] == record
    assert s[8:14] == record
    assert s[14:16] == [UNDESCRIBED] * 2
    assert s[16:18] == ["hypothesized"] * 2
    assert s[18:30] == [UNDESCRIBED] * 12
    assert s[30:34] == ["unknown"] * 4


def test_counts_bytes_by_region():
    coverage = measure(SPEC)
    assert coverage.regions == [("header", 0, 2), ("records", 2, 12), ("block", 14, 16), ("tail", 30, 4)]
    assert coverage.count(14, 30) == {
        "verified": 0, "hypothesized": 2, "unknown": 0, UNDESCRIBED: 14, MISSING: 0,
    }
    assert coverage.count()["verified"] == 2 + 2 * 2


def test_lists_each_repeated_field_once_with_every_range():
    coverage = measure(SPEC)
    assert coverage.fields["records[].value"] == [(2, 4), (8, 4)]
    assert coverage.missing == []


def test_a_status_on_a_typed_field_covers_the_bytes_its_type_leaves():
    spec = SPEC.replace("    type: block\n    size: 0x10\n", "    type: block\n    size: 0x10\n    -status: hypothesized\n")
    s = measure(spec).statuses
    assert s[14:16] == ["hypothesized"] * 2
    assert s[16:18] == ["hypothesized"] * 2


def test_a_status_on_a_typed_field_caps_the_fields_inside_it():
    spec = SPEC.replace("    size: 6\n    repeat: expr\n", "    size: 6\n    -status: hypothesized\n    repeat: expr\n")
    s = measure(spec).statuses
    assert s[2:8] == ["hypothesized"] * 4 + ["unknown"] * 2
    spec = SPEC.replace("    type: block\n    size: 0x10\n", "    type: block\n    size: 0x10\n    -status: unknown\n")
    assert measure(spec).statuses[16:18] == ["unknown"] * 2


def test_a_typed_field_takes_one_status():
    spec = SPEC.replace("    type: block\n    size: 0x10\n", "    type: block\n    size: 0x10\n    -status: [unknown]\n")
    with pytest.raises(SpecError, match="takes one status"):
        measure(spec)


def test_reports_fields_without_a_status():
    spec = SPEC.replace("    -status: unknown\ntypes:", "types:")
    coverage = measure(spec)
    assert coverage.missing == ["tail"]
    assert coverage.statuses[30:34] == [MISSING] * 4


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (("repeat-expr: 2", "repeat-expr: count"), "repeat-expr must be a number"),
        (("-status: unknown\ntypes:", "-status: guessed\ntypes:"), "isn't one of"),
        (("[verified, verified, hypothesized, hypothesized]", "[verified]"), "1 statuses for 4 bytes"),
        (("pos: 2", "pos: 15"), "ends past the type's size"),
        (("type: u2\n    -status: verified", "type: missing\n    -status: verified"), "unknown type"),
    ],
)
def test_stops_on_what_it_cant_lay_out(change, message):
    with pytest.raises(SpecError, match=message):
        measure(SPEC.replace(*change))


def test_main_prints_the_report_and_flags_missing_statuses(tmp_path, capsys):
    spec = tmp_path / "sample.ksy"
    spec.write_text(SPEC, encoding="utf-8")
    assert spec_coverage.main([str(spec)]) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0].split() == [
        "region", "offset", "size", "verified", "hypothesized", "unknown", "undescribed", "no", "status",
    ]
    assert "total" in out
    out.encode("ascii")

    spec.write_text(SPEC.replace("    -status: unknown\ntypes:", "types:"), encoding="utf-8")
    assert spec_coverage.main([str(spec), "--fields"]) == 1
    assert "Fields with no status:\n  tail" in capsys.readouterr().out


def test_gaps_lists_what_is_not_verified_with_its_reason(tmp_path, capsys):
    spec = tmp_path / "sample.ksy"
    text = SPEC.replace("    size: 4\n    -status: unknown\n", "    size: 4\n    -status: unknown\n    -why: Nothing reads it.\n")
    spec.write_text(text, encoding="utf-8")
    assert spec_coverage.gap_sizes(measure(text)) == [
        ("records[].value", 4, None),
        ("records[].rest", 4, None),
        ("tail", 4, "Nothing reads it."),
        ("block.known", 2, None),
    ]
    assert spec_coverage.main([str(spec), "--gaps"]) == 0
    out = capsys.readouterr().out
    assert "tail" in out and "Nothing reads it." in out and "NEEDS WORK" in out
    assert "header" not in out


def test_every_field_of_the_harvest_moon_image_spec_has_a_status():
    spec = ROOT / "games" / "harvest-moon-back-to-nature" / "hmbtn_save_image.ksy"
    coverage = measure(spec.read_text(encoding="utf-8"))
    assert coverage.size == 251 * 127
    assert coverage.missing == []
