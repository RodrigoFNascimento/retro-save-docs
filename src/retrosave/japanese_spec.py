"""Derive the Japanese save image spec of Harvest Moon: Back to Nature from the North American one.

Usage:
    japanese-spec [--check]

The Japanese release, SLPS-02489, saves the same fields in the same order,
but each name holds 7 values instead of 9 (E075). This script shortens the
names in hmbtn_save_image.ksy, takes 4 bytes for each name off the sizes that
hold it, and writes hmbtn_save_jp_image.ksy beside it. It keeps each field's
status and reason, which the same saves replayed on both releases confirmed for
the Japanese one (E077), and leaves out the docs, whose offsets and values
describe the North American release.

With --check, it changes nothing, and exits with 1 when the Japanese spec
isn't what the North American one gives. Run compile-specs after a change.
"""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

import yaml

from retrosave.spec_coverage import PRIMITIVE, Layout

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "games" / "harvest-moon-back-to-nature" / "hmbtn_save_image.ksy"
TARGET = SOURCE.with_name("hmbtn_save_jp_image.ksy")
NAMES = ("name", "farm_name", "child_name")
LONG, SHORT = 9, 7  # the 2-byte values of a name, with its end mark
# Fields that hold names but give only a size: the names in one element.
OPAQUE = {"extra_chickens": 1}
TAIL = "padding"  # the unused bytes at the end, which take up what the names give back
KEYS = ("id", "type", "enum", "size", "size-eos", "repeat", "repeat-expr", "value", "pos",
        "-status", "-why")
HEADER = """\
# Written by japanese-spec from hmbtn_save_image.ksy. Don't edit it.
"""
DOC = """\
The save image of the Japanese release, SLPS-02489, both revisions: the 127
data bytes of each chunk from 5 to 255 of the save, joined in order. Parse
the save with hmbtn_save_jp first.

The fields are the North American release's, in the same order, with names
of 7 values instead of 9 (E075). Each -status is the Japanese release's: the
same edited saves, loaded and slept with on both releases, left every field
in the same state, but for random values and RAM addresses (E077). Read
what each field does in hmbtn_save_image, whose offsets don't apply here.
"""


class DeriveError(Exception):
    """The North American spec holds something this script doesn't expect."""


def _is_name(attr: dict) -> bool:
    return attr.get("id") in NAMES and attr.get("type") == "u2" and attr.get("repeat-expr") == LONG


def _names(types: dict, attr: dict) -> int:
    """How many names a name field, or one element of another field, holds."""
    if _is_name(attr):
        return 1
    if attr["id"] in OPAQUE:
        return OPAQUE[attr["id"]]
    kind = attr.get("type")
    if kind is None or PRIMITIVE.match(kind):
        return 0
    return sum(_names(types, inner) * (1 if _is_name(inner) else Layout.repeat(inner, kind))
               for inner in types[kind]["seq"])


def _convert(types: dict, attr: dict) -> dict:
    result = {key: attr[key] for key in KEYS if key in attr}
    if _is_name(attr):
        result["repeat-expr"] = SHORT
    elif "size" in attr:
        result["size"] = attr["size"] - 2 * (LONG - SHORT) * _names(types, attr)
    return result


def derive(text: str) -> str:
    """The Japanese spec, as YAML text, from the North American spec's text."""
    spec = yaml.safe_load(text)
    types, seq = spec["types"], spec["seq"]
    if any("pos" in attr for t in types.values() for attr in (t.get("instances") or {}).values()):
        raise DeriveError("a field at a fixed position in a type may need to move")
    before = Layout(spec).type_size({"seq": seq}, "root")
    result = {
        "meta": {
            "id": "hmbtn_save_jp_image",
            "title": spec["meta"]["title"].replace("SLUS-01115", "SLPS-02489"),
            "license": spec["meta"]["license"],
            "ks-version": spec["meta"]["ks-version"],
            "endian": spec["meta"]["endian"],
        },
        "doc": DOC,
        "seq": [_convert(types, attr) for attr in seq],
        "types": {},
        "enums": {},
    }
    for name, typedef in types.items():
        converted = {"seq": [_convert(types, attr) for attr in typedef.get("seq") or []]}
        if typedef.get("instances"):
            converted["instances"] = {
                key: _convert(types, {"id": key, **attr}) for key, attr in typedef["instances"].items()}
            for attr in converted["instances"].values():
                del attr["id"]
        result["types"][name] = converted
    for name, values in (spec.get("enums") or {}).items():
        result["enums"][name] = {
            number: value["id"] if isinstance(value, dict) else value for number, value in values.items()}
    after = Layout(copy.deepcopy(result)).type_size({"seq": result["seq"]}, "root")
    tail = [attr for attr in result["seq"] if attr["id"] == TAIL]
    if len(tail) != 1:
        raise DeriveError(f"the spec needs one field named {TAIL}")
    tail[0]["size"] += before - after
    return HEADER + yaml.dump(result, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=1000)


class _Dumper(yaml.SafeDumper):
    """Writes text of several lines as a block, and lists indented under their key."""

    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


def _text(dumper: yaml.Dumper, value: str) -> yaml.Node:
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style="|" if "\n" in value else None)


_Dumper.add_representer(str, _text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="japanese-spec",
        description="Derive the Japanese save image spec of Harvest Moon: Back to Nature.",
    )
    parser.add_argument("--check", action="store_true",
                        help="report whether the Japanese spec is up to date, and change nothing")
    args = parser.parse_args(argv)
    try:
        text = derive(SOURCE.read_text(encoding="utf-8"))
        if args.check:
            current = TARGET.exists() and TARGET.read_text(encoding="utf-8") == text
            print(f"{TARGET.name}: {'up to date' if current else 'out of date'}")
            return 0 if current else 1
        with TARGET.open("w", encoding="utf-8", newline="\n") as file:
            file.write(text)
    except (OSError, DeriveError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"wrote {TARGET.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
