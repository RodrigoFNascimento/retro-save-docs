"""Compile the project's Kaitai Struct specs to Python parsers.

Usage:
    compile-specs [--check] [--compiler PATH]

Compiles every spec in specs/ and games/*/ with the Kaitai Struct compiler,
and writes the parsers to src/retrosave/parsers/, with LF line endings. The
parsers are committed, so the tests run without Java or the compiler.

With --check, the script compiles to a temporary folder instead and reports
any parser that is missing, out of date, or no longer has a spec. It exits
with status 1 when there is one.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARSERS = ROOT / "src" / "retrosave" / "parsers"
PACKAGE = "retrosave.parsers"
COMPILER = "kaitai-struct-compiler"
PACKAGE_INIT = '"""Python parsers generated from the Kaitai Struct specs. Don\'t edit them."""\n'


def find_specs(root: Path = ROOT) -> list[Path]:
    """Return the spec files in specs/ and in each game's folder."""
    specs = sorted((root / "specs").glob("*.ksy"))
    specs += sorted((root / "games").glob("*/*.ksy"))
    return specs


def find_compiler(given: str | None) -> str:
    compiler = shutil.which(given or COMPILER)
    if compiler is None:
        raise FileNotFoundError(
            f"can't find {given or COMPILER}; install it as docs/tooling.md "
            "describes, or pass its path with --compiler"
        )
    return compiler


def compile_to(specs: list[Path], compiler: str, outdir: Path) -> dict[str, bytes]:
    """Compile the specs into outdir and return each parser's bytes, with LF endings."""
    result = subprocess.run(
        [
            compiler,
            "--target", "python",
            "--python-package", PACKAGE,
            "--outdir", str(outdir),
            *(str(spec) for spec in specs),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"the compiler failed:\n{result.stdout}{result.stderr}".rstrip()
        )
    parsers = {
        path.name: path.read_bytes().replace(b"\r\n", b"\n")
        for path in sorted(outdir.glob("*.py"))
    }
    parsers["__init__.py"] = PACKAGE_INIT.encode("ascii")
    return parsers


def check(parsers: dict[str, bytes], folder: Path) -> list[str]:
    """List how the parsers in folder differ from freshly compiled ones."""
    problems = []
    for name, data in parsers.items():
        path = folder / name
        if not path.exists():
            problems.append(f"{name}: missing")
        elif path.read_bytes() != data:
            problems.append(f"{name}: out of date")
    for path in sorted(folder.glob("*.py")):
        if path.name not in parsers:
            problems.append(f"{path.name}: has no spec")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="compile-specs",
        description="Compile the Kaitai Struct specs to Python parsers.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="report parsers that don't match their specs, and change nothing",
    )
    parser.add_argument(
        "--compiler", help=f"the compiler to run (default: {COMPILER} on PATH)"
    )
    args = parser.parse_args(argv)

    specs = find_specs()
    if not specs:
        print("error: no specs found", file=sys.stderr)
        return 2
    try:
        compiler = find_compiler(args.compiler)
        with tempfile.TemporaryDirectory() as tmp:
            parsers = compile_to(specs, compiler, Path(tmp))
    except (FileNotFoundError, RuntimeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if args.check:
        problems = check(parsers, PARSERS)
        for problem in problems:
            print(problem)
        print(f"{len(specs)} specs, {len(problems)} parsers to update")
        return 1 if problems else 0

    PARSERS.mkdir(parents=True, exist_ok=True)
    for path in PARSERS.glob("*.py"):
        if path.name not in parsers:
            path.unlink()
            print(f"removed {path.relative_to(ROOT).as_posix()}")
    for name, data in parsers.items():
        (PARSERS / name).write_bytes(data)
        print(f"wrote {(PARSERS / name).relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
