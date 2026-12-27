"""Report how much of a Kaitai Struct spec is verified, byte by byte.

Usage:
    spec-coverage SPEC [--fields | --gaps]

Reads a .ksy spec and gives each byte it describes the status of the
innermost field that covers it. A field's status comes from its `-status`
key, which the Kaitai Struct compiler ignores:

    -status: verified                  every byte of the field
    -status: [verified, hypothesized]  one status for each byte of the field

The statuses are verified, hypothesized, and unknown, as the README defines
them. A status on a field of a user type also caps the fields inside it: a
byte is never more certain than any field that holds it, so a verified
field inside a hypothesized one counts as hypothesized. A byte that no
field covers is undescribed, and a field that covers bytes but has no
`-status` key counts as missing a status.

The report lists each field of the spec's top-level seq with its offset,
size, and byte counts, then the totals. With --fields, it lists each field
that has a status, by path, instead of the top-level summary. With --gaps,
it lists each field whose own status isn't verified, the most bytes first,
with the reason in its `-why` key. A field keeps a `-why` key only when no
experiment can settle it; the others still need work. The report ends with
the fields that have no status, and exits with status 1 when there's one.

The script reads only fixed layouts: sizes, positions, and repeat counts
must be numbers, not expressions. It stops with an error on anything else.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

STATUSES = ("verified", "hypothesized", "unknown")
# From the most certain to the least.
RANK = {status: rank for rank, status in enumerate(STATUSES)}
UNDESCRIBED = "undescribed"
MISSING = "no status"
COLUMNS = (*STATUSES, UNDESCRIBED, MISSING)

PRIMITIVE = re.compile(r"^(?:[us][1248]|f[48])(?:le|be)?$")


class SpecError(Exception):
    """The spec uses something this script can't lay out."""


@dataclass
class Coverage:
    """The status of each byte of a spec's root type."""

    size: int
    statuses: list[str] = field(default_factory=list)
    # The path of each field that has a status, with the bytes it covers.
    fields: dict[str, list[tuple[int, int]]] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)
    # The path of each field whose own status isn't verified, with its -why.
    gaps: dict[str, str | None] = field(default_factory=dict)
    # Each top-level seq field: (id, offset, size).
    regions: list[tuple[str, int, int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.statuses:
            self.statuses = [UNDESCRIBED] * self.size

    def count(self, start: int = 0, end: int | None = None) -> dict[str, int]:
        counts = dict.fromkeys(COLUMNS, 0)
        for status in self.statuses[start:end]:
            counts[status] += 1
        return counts


def as_int(value: object, what: str, where: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise SpecError(f"{where}: {what} must be a number, not {value!r}")
    return value


class Layout:
    """Lays out a spec's types and marks each byte with a status."""

    def __init__(self, spec: dict) -> None:
        self.spec = spec
        self.types: dict = spec.get("types") or {}
        if (spec.get("meta") or {}).get("imports"):
            raise SpecError("specs that import other specs aren't supported")

    def lookup(self, name: str, where: str) -> dict:
        if name not in self.types:
            raise SpecError(f"{where}: unknown type {name!r}")
        return self.types[name]

    def type_size(self, typedef: dict, where: str) -> int:
        """The size of a type that has no size of its own: its seq, laid end to end."""
        total = 0
        for attr in typedef.get("seq") or []:
            path = f"{where}.{attr.get('id')}"
            if attr.get("size-eos"):
                raise SpecError(f"{path}: size-eos needs a size on the field that holds it")
            total += self.element_size(attr, path) * self.repeat(attr, path)
        return total

    def element_size(self, attr: dict, where: str) -> int:
        if "if" in attr:
            raise SpecError(f"{where}: fields with if aren't supported")
        if "size" in attr:
            return as_int(attr["size"], "size", where)
        if "contents" in attr:
            contents = attr["contents"]
            return len(contents) if isinstance(contents, (list, str)) else 1
        kind = attr.get("type")
        if kind is None:
            raise SpecError(f"{where}: the field has no size or type")
        if isinstance(kind, dict) or "(" in str(kind):
            raise SpecError(f"{where}: switch and parameter types aren't supported")
        if PRIMITIVE.match(kind):
            return int(re.sub(r"\D", "", kind))
        return self.type_size(self.lookup(kind, where), where)

    @staticmethod
    def repeat(attr: dict, where: str) -> int:
        mode = attr.get("repeat")
        if mode is None:
            return 1
        if mode != "expr":
            raise SpecError(f"{where}: only repeat: expr is supported")
        return as_int(attr.get("repeat-expr"), "repeat-expr", where)

    def run(self) -> Coverage:
        root = {"seq": self.spec.get("seq") or [], "instances": self.spec.get("instances")}
        size = self.type_size(root, "root")
        coverage = Coverage(size)
        offset = 0
        for attr in root["seq"]:
            path = str(attr.get("id"))
            length = self.element_size(attr, path) * self.repeat(attr, path)
            coverage.regions.append((path, offset, length))
            offset += length
        self.walk(root, 0, size, "", coverage, None)
        return coverage

    def walk(
        self, typedef: dict, start: int, size: int, prefix: str, coverage: Coverage, cap: str | None
    ) -> None:
        """Mark the bytes of one instance of a type, from start, size bytes long.

        No byte gets a status more certain than cap.
        """
        offset = start
        for attr in typedef.get("seq") or []:
            path = f"{prefix}{attr.get('id')}"
            if attr.get("size-eos"):
                length = start + size - offset
                if length < 0:
                    raise SpecError(f"{path}: the fields before it overrun the type")
                count, element = 1, length
            else:
                count, element = self.repeat(attr, path), self.element_size(attr, path)
            self.place(attr, offset, element, count, path, coverage, cap)
            offset += element * count
        if offset > start + size:
            raise SpecError(f"{prefix or 'root'}: the seq is longer than the type's size")
        for name, attr in (typedef.get("instances") or {}).items():
            path = f"{prefix}{name}"
            if "value" in attr:
                continue
            if "io" in attr:
                raise SpecError(f"{path}: instances with io aren't supported")
            pos = as_int(attr.get("pos"), "pos", path)
            count, element = self.repeat(attr, path), self.element_size(attr, path)
            if pos + element * count > size:
                raise SpecError(f"{path}: the instance ends past the type's size")
            self.place(attr, start + pos, element, count, path, coverage, cap)

    def place(
        self, attr: dict, start: int, element: int, count: int, path: str, coverage: Coverage,
        cap: str | None,
    ) -> None:
        """Mark a field's bytes with its status, then its type's fields inside it."""
        if count > 1:
            path += "[]"
        status = attr.get("-status")
        kind = attr.get("type")
        user_type = kind is not None and not PRIMITIVE.match(str(kind))
        if status is None:
            if not user_type and element * count:
                if path not in coverage.missing:
                    coverage.missing.append(path)
                self.mark(coverage, start, element * count, MISSING)
        else:
            if user_type and not isinstance(status, str):
                raise SpecError(f"{path}: a field of a user type takes one status, not a list")
            per_byte = [weaker(s, cap) for s in self.per_byte(status, element, path)]
            ranges = []
            for i in range(count):
                base = start + i * element
                for j, byte_status in enumerate(per_byte):
                    coverage.statuses[base + j] = byte_status
                ranges.append((base, element))
            coverage.fields.setdefault(path, []).extend(ranges)
            if any(s != "verified" for s in self.per_byte(status, element, path)):
                coverage.gaps[path] = attr.get("-why")
        if user_type:
            typedef = self.lookup(kind, path)
            inner = weaker(status, cap) if status is not None else cap
            for i in range(count):
                self.walk(typedef, start + i * element, element, f"{path}.", coverage, inner)

    @staticmethod
    def per_byte(status: object, size: int, where: str) -> list[str]:
        if isinstance(status, str):
            statuses = [status] * size
        elif isinstance(status, list):
            if len(status) != size:
                raise SpecError(f"{where}: -status lists {len(status)} statuses for {size} bytes")
            statuses = status
        else:
            raise SpecError(f"{where}: -status must be a status or a list of them")
        for value in statuses:
            if value not in STATUSES:
                raise SpecError(f"{where}: {value!r} isn't one of {', '.join(STATUSES)}")
        return statuses

    @staticmethod
    def mark(coverage: Coverage, start: int, length: int, status: str) -> None:
        coverage.statuses[start:start + length] = [status] * length


def weaker(status: str, cap: str | None) -> str:
    """The less certain of a status and a cap; no cap leaves the status as it is."""
    if cap is None or RANK.get(status, -1) >= RANK[cap]:
        return status
    return cap


def gap_sizes(coverage: Coverage) -> list[tuple[str, int, str | None]]:
    """Each gap's path, bytes that aren't verified, and reason, the most bytes first."""
    gaps = []
    for path, why in coverage.gaps.items():
        size = sum(
            coverage.statuses[i] != "verified"
            for start, length in coverage.fields[path]
            for i in range(start, start + length)
        )
        gaps.append((path, size, why))
    return sorted(gaps, key=lambda gap: -gap[1])


def measure(spec_text: str) -> Coverage:
    """Lay out a spec, given as YAML text, and return its coverage."""
    spec = yaml.safe_load(spec_text)
    if not isinstance(spec, dict):
        raise SpecError("the spec isn't a YAML mapping")
    return Layout(spec).run()


def format_counts(counts: dict[str, int]) -> str:
    return "".join(f"{counts[name]:>14}" for name in COLUMNS)


def header(first: str) -> str:
    return f"{first:<28}{'offset':>8}{'size':>8}" + "".join(f"{name:>14}" for name in COLUMNS)


def report(coverage: Coverage, fields: bool = False, gaps: bool = False) -> list[str]:
    lines = []
    if gaps:
        lines.append(f"{'field':<52}{'bytes':>8}  why")
        for path, size, why in gap_sizes(coverage):
            lines.append(f"{path:<52}{size:>8}  {why or 'NEEDS WORK'}")
    elif fields:
        lines.append(f"{'field':<52}{'offsets':>24}  status")
        for path, ranges in coverage.fields.items():
            first, size = ranges[0]
            span = f"0x{first:X}+0x{size:X}" + (f" x{len(ranges)}" if len(ranges) > 1 else "")
            seen = sorted(set(coverage.statuses[first:first + size]))
            lines.append(f"{path:<52}{span:>24}  {', '.join(seen)}")
    else:
        lines.append(header("region"))
        for name, offset, size in coverage.regions:
            counts = coverage.count(offset, offset + size)
            lines.append(f"{name:<28}{f'0x{offset:X}':>8}{f'0x{size:X}':>8}{format_counts(counts)}")
    total = coverage.count()
    lines.append("")
    lines.append(f"{'total':<28}{'':>8}{f'0x{coverage.size:X}':>8}{format_counts(total)}")
    if coverage.size:
        shares = "".join(f"{100 * total[name] / coverage.size:>13.1f}%" for name in COLUMNS)
        lines.append(f"{'share':<44}{shares}")
    if coverage.missing:
        lines.append("")
        lines.append("Fields with no status:")
        lines.extend(f"  {path}" for path in coverage.missing)
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="spec-coverage",
        description="Report how many bytes of a Kaitai Struct spec are verified, "
        "hypothesized, unknown, or undescribed.",
    )
    parser.add_argument("spec", type=Path, help="the .ksy spec")
    view = parser.add_mutually_exclusive_group()
    view.add_argument("--fields", action="store_true", help="list each field with a status")
    view.add_argument(
        "--gaps", action="store_true", help="list each field that isn't verified, and why"
    )
    args = parser.parse_args(argv)
    try:
        coverage = measure(args.spec.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError, SpecError) as error:
        print(f"spec-coverage: {error}", file=sys.stderr)
        return 2
    print("\n".join(report(coverage, args.fields, args.gaps)))
    return 1 if coverage.missing else 0


if __name__ == "__main__":
    sys.exit(main())
