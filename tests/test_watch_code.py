"""Tests for naming save bytes in RAM and reporting the code that uses them, with a fake emulator."""

from __future__ import annotations

import pytest

from retrosave import watch_code
from retrosave.card_fields import FieldError
from retrosave.emulator_link import LinkError
from retrosave.load_card import EMULATOR_DIR, PROFILES, launch_arguments
from retrosave.save_targets import Labels, Target, TargetError, find_targets, merge
from retrosave.watch_code import parse_log, report

LOG = """R 80012344 801b8038 4 7 80012000 900
W 80012380 801b803a 1 1 80013000 950
R 80012344 801b803c 4 2 80012000 910
R 80020000 801b9000 4 1 80012000 910
dropped 0"""


def test_suikoden_targets_are_save_offsets():
    [target] = find_targets("suikoden", ["0x2BC:0x38"])
    assert (target.address, target.size) == (0x801B8038, 0x38)
    assert target.label(0x801B8039) == "0x2bd"
    assert find_targets("suikoden", ["0x284"])[0].size == 1
    for text in ("money", "0x283", "0x1FE3:2", "0x300:0"):
        with pytest.raises(TargetError):
            find_targets("suikoden", [text])


def test_harvest_moon_targets_are_fields():
    game = "harvest-moon-back-to-nature"
    [target] = find_targets(game, ["villagers[3].affection"])
    assert (target.address, target.size, target.field) == (0x800767A0, 2, "villagers[3].affection")
    assert target.label(0x800767A1) == "villagers[3].affection+0x1"
    assert len(find_targets(game, ["villagers[3]"])) == 6
    with pytest.raises(FieldError):
        find_targets(game, ["@0x213A:1"])


def test_merge_joins_neighbors_and_overlaps():
    targets = [Target(0x80000010, 4), Target(0x80000014, 2), Target(0x80000012, 1), Target(0x80000020, 1)]
    assert merge(targets) == [(0x80000010, 6), (0x80000020, 1)]


def test_labels_name_the_first_wanted_byte_of_an_access():
    labels = Labels([Target(0x80000010, 0x20, None, 0x100), Target(0x80000013, 1, "inner"),
                     Target(0x80000041, 1, None, 0x200)])
    assert labels.find(0x8000002F) == "0x11f"
    assert labels.find(0x80000030) is None
    assert labels.find(0x80000040, 4) == "0x200"
    assert labels.find(0x8000000C, 4) is None


def test_report_groups_the_places_of_each_instruction():
    accesses, dropped = parse_log(LOG)
    assert (len(accesses), dropped) == (4, 0)
    lines = report(accesses, Labels(find_targets("suikoden", ["0x2BC:0x38"])))
    assert lines == [
        "0x80012344 reads 4, 9x, ra 0x80012000, frame 900: 0x2bc 0x2c0",
        "0x80012380 writes 1, 1x, ra 0x80013000, frame 950: 0x2be",
    ]
    many = [accesses[0].__class__("R", 0x80012344, 0x801B8038 + i, 1, 1, 0, 5) for i in range(9)]
    labels = Labels(find_targets("suikoden", ["0x2BC:0x38"]))
    assert report(many, labels)[0].endswith("0x2bc 0x2bd 0x2be 0x2bf 0x2c0 0x2c1 and 3 more")
    assert report(many, labels, every_place=True)[0].endswith("0x2c4")
    with pytest.raises(LinkError):
        parse_log("<html>")


class FakeClient:
    def __init__(self, port: int) -> None:
        self.calls: list[tuple] = []
        FakeClient.last = self

    def watch(self, address: int, size: int) -> bool:
        self.calls.append(("watch", address, size))
        return True

    def watch_clear(self) -> None:
        self.calls.append(("clear",))

    def watch_log(self) -> str:
        return LOG

    def wait_frames(self, count: int) -> None:
        self.calls.append(("wait", count))


def test_command_line_watches_before_the_steps_and_reports_after(monkeypatch, capsys):
    monkeypatch.setattr(watch_code, "ReduxClient", FakeClient)
    assert watch_code.main(["--game", "suikoden", "0x2BC:0x38", "0x2F4", "--clear", "--steps", "wait:5"]) == 0
    assert FakeClient.last.calls == [("clear",), ("watch", 0x801B8038, 0x39), ("wait", 5)]
    assert "0x80012344 reads 4" in capsys.readouterr().out
    assert watch_code.main(["--game", "suikoden", "0x500"]) == 0
    assert "nothing used these bytes" in capsys.readouterr().out


def test_load_card_starts_the_watch_script_with_breakpoints():
    profile = PROFILES["suikoden"]
    plain = launch_arguments(profile, "suikoden", "a.mcd", EMULATOR_DIR)
    watching = launch_arguments(profile, "suikoden", "a.mcd", EMULATOR_DIR, watch=True)
    assert "-debugger" not in plain and not any("watch" in argument for argument in plain)
    assert {"-interpreter", "-debugger"} <= set(watching)
    assert watching[watching.index("-dofile") + 1].endswith("pcsx_redux_watch.lua")
