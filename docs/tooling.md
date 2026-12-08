# Tooling

This page records the language and tools for the project's scripts, and why they were chosen. The scripts themselves are planned in [the roadmap](roadmap.md#scripts).

Mark any fact about a tool that this project hasn't checked, such as an install step or a requirement, with `TODO(verify)`. Don't state it from memory. Replace the marker once someone confirms the fact. When you confirm a menu path or other user interface detail, record the version of the tool you checked it in, because menus move between releases.

## Language

Write the project's scripts in Python 3. Python fits the work for these reasons:

- [Kaitai Struct](https://kaitai.io/) can generate Python parsers from a spec, and has a Python runtime library, so the same language reads saves and tests the specs.
- The standard library covers the byte work the method needs: reading card images, slicing blocks, comparing saves, and computing sums and CRCs.
- The scripts are small command-line tools, where a short edit-and-run loop matters more than speed.

## Environment and dependencies

Manage the environment with [uv](https://docs.astral.sh/uv/):

- Declare dependencies and the supported Python version in a `pyproject.toml` at the root of the repository.
- Commit the `uv.lock` file, so everyone runs the same dependency versions.
- Run scripts and tests with `uv run`, which creates the virtual environment when it's missing.
- Keep the virtual environment (`.venv/`) out of the repository.

## Tools

The scripts use these tools:

| Purpose | Tool |
| --- | --- |
| Tests | [pytest](https://docs.pytest.org/) |
| Watching the `memcards` folder | [watchdog](https://github.com/gorakhargosh/watchdog) |
| Compiling specs to Python parsers | The [Kaitai Struct compiler](https://kaitai.io/#download) |
| Reading data through generated parsers | The `kaitaistruct` Python runtime |

### Install the Kaitai Struct compiler

The compiler runs on Java. Install Java 8 or later before the compiler; [Kaitai Struct](https://kaitai.io/#download) recommends Java 21, and either a JDK or a JRE works. On Windows, install the compiler with the `.msi` installer, which adds `kaitai-struct-compiler` to your `PATH`, or unpack the `.zip` build and add it to your `PATH` yourself. In December 2026, the stable release is 0.11.

The `kaitaistruct` runtime doesn't need Java, and uv installs it with the other dependencies. Keep the runtime's version in step with the compiler's, because generated parsers only work with a matching runtime.

To try a spec without installing anything, use the [Kaitai Struct Web IDE](https://ide.kaitai.io/), which runs in the browser.

## Test data

Tests run on synthetic bytes that the tests build themselves, never on real saves or card images. See [the legal and data policy](legal-and-data.md).
