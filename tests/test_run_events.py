"""Tests for building and judging Suikoden's event runs, on synthetic bytes only."""

from __future__ import annotations

import pytest

from retrosave.build_card import GAMES, apply_edits
from retrosave.load_card import LoadError, StoppedError
from retrosave.run_events import (
    HERO,
    UNKNOWN_POSITION,
    Plan,
    Runner,
    SkipError,
    cast,
    changed_bits,
    choose,
    entrances,
    holds,
    logged,
    make_plan,
    map_walls,
    new_recruits,
    person_number,
    read_open_flags,
    read_places,
    reaches,
    report,
    running,
    standing,
    verdict,
)
from retrosave.suikoden_events import Event, Step

PLACES = {"VX1": (2, 5), "VX2": (2, 6), "VX3": (3, 5)}


class FakeArea:
    """An area with events that are already decoded."""

    def __init__(self, name: str, events: list[Event]) -> None:
        self.name = name
        self._events = events

    def events(self):
        return iter(self._events)


def _event(index: int, conditions=(), script=(), *, screen: int = 1, flags: int = 0,
           objects=(), visible=(), position=(0, 0), actor: int = 0) -> Event:
    steps = [Step(n, op, bytes(args)) for n, (op, *args) in enumerate(script)]
    pairs = [[(op, bytes(args)) for op, *args in listed] for listed in (conditions, objects, visible)]
    own = bool(flags & 0x101 and position != (0, 0))
    return Event(screen, index, flags, *pairs, 0, steps, position, actor, own)


def _save() -> bytes:
    save = bytearray(0x2000)
    save[0x287] = 2
    save[0x28C:0x298] = bytes([HERO, 6, *[0xFF] * 4, 0, 1, *[0xFF] * 4])
    return bytes(save)


def _plan(events: list[Event], number: int = 0, side: str = "below") -> tuple[Plan, bytes]:
    area = FakeArea("VX1", events)
    plan = make_plan({"VX1": area}, PLACES, area, events[number], _save(), side)
    edited = bytearray(_save())
    apply_edits(edited, plan.edits, GAMES["suikoden"][1])
    return plan, bytes(edited)


def test_an_event_that_starts_by_position():
    event = _event(
        0,
        [(0x0B, 10, 14), (0x0C, 20, 20), (0x07, 1, 0x10), (0x08, 2, 0x01), (0x10, 0x12), (0x14, 0xFF, 3)],
        [(0x3B, 2, 8, 4), (0x09, 3, 0x81), (0x45, 0x13), (0xFD,)],
    )
    plan, save = _plan([event])
    assert (plan.name, plan.kind, plan.button) == ("VX1:1:0", "auto", None)
    assert plan.want == {(0x417, 0x01), (0x417, 0x80)} and plan.recruits == {0x13}
    assert save[0x284:0x28C] == bytes([5, 1, 2, 2, 12, 0, 20, 0])
    assert save[0x28C:0x298] == bytes([8, 4, 255, 255, 255, 255, 0, 1, 255, 255, 255, 255])
    assert save[0x2B8] == 3
    assert holds(save, event.conditions)


def test_a_chest_is_opened_from_below_and_then_from_the_sides():
    event = _event(0, [(0x08, 4, 0x02), (0x05,)], [(0x09, 4, 0x02)], flags=0x20,
                   objects=[(0x08, 4, 0x02)], position=(30, 12))
    plan, save = _plan([event])
    assert (plan.kind, plan.button) == ("object", "UP")
    assert (save[0x288], save[0x28A]) == (30, 14)
    plan, save = _plan([event], side="left")
    assert plan.button == "RIGHT" and (save[0x288], save[0x28A]) == (28, 12)


def test_a_person_with_several_events_stands_where_the_first_record_says():
    first = _event(0, [(0x07, 1, 0x01), (0x05,)], flags=3, position=(8, 9), actor=7,
                   visible=[(0x07, 9, 0x04)])
    second = _event(1, [(0x08, 2, 0x01), (0x05,)], [(0x09, 2, 0x01)], flags=3, actor=7)
    third = _event(2, [(0x05,)], [(0x09, 3, 0x01)], flags=3, actor=7)
    assert standing([first, second, third], third) == (first, [second, first])
    plan, save = _plan([first, second, third], 2)
    assert (save[0x288], save[0x28A]) == (8, 11)
    assert save[0x41D] & 0x04  # what shows the person
    # The second event's trigger would hold, so its flag is set to keep it quiet.
    assert not holds(save, second.conditions) and holds(save, third.conditions)


def test_a_person_that_a_script_places_is_walked_to():
    spot = _event(0, [(0x05,)], flags=2, position=(1, 1))
    other = _event(1, [(0x05,)], flags=3, position=(4, 4), actor=5)
    event = _event(2, [(0x05,)], [(0x09, 3, 0x01)], flags=3, position=(254, 254), actor=5)
    plan, save = _plan([spot, other, event], 2)
    assert person_number(plan.area, event) == 1
    # The hero starts at the place for a screen that no script sends the party to.
    assert (save[0x288], save[0x28A]) == UNKNOWN_POSITION


def test_a_record_shares_the_person_before_it_and_not_its_figure():
    first = _event(0, [(0x05,)], flags=3, position=(8, 9), actor=6)
    placed = _event(1, [(0x05,)], flags=3, position=(27, 11), actor=6)
    placed.own = False  # as in a record with a position but no person of its own
    trigger = _event(2, [(0x07, 1, 1)])
    last = _event(3, [(0x05,)], [(0x09, 3, 0x01)], flags=3, actor=7)
    assert standing([first, placed, trigger, last], last) == (first, [placed, first])


def test_a_person_placed_by_an_event_that_prepares_the_screen():
    placed = {"flags": 3, "position": (254, 254)}
    spot = _event(0, [(0x05,)], flags=2, position=(1, 1))
    other = _event(1, [(0x05,)], actor=4, **placed)
    person = _event(2, [(0x05,), (0x07, 1, 1)], [(0x09, 3, 1)], actor=5, **placed)
    wrong = _event(3, [(0x08, 1, 1)], [(0x07, 1, 1, 60), (0x07, 1, 2, 61)], flags=0x10)
    right = _event(4, [(0x07, 1, 1), (0x08, 6, 1)],
                   [(0x07, 0, 1, 50), (0x07, 0, 2, 51), (0x07, 1, 1, 20), (0x07, 1, 2, 21)], flags=0x10)
    _, save = _plan([spot, other, person, wrong, right], 2)
    assert (save[0x288], save[0x28A]) == (20, 23)
    assert holds(save, right.conditions)


def test_other_automatic_events_are_kept_from_starting():
    target = _event(0, [(0x07, 1, 0x01)], [(0x09, 2, 0x01)])
    chatty = _event(1, [(0x07, 1, 0x01), (0x08, 5, 0x08)], [(0x09, 5, 0x08)])
    prepares = _event(2, [(0x08, 6, 0x08)], flags=0x10)
    way = _event(3, [(0x0B, 1, 1), (0x0C, 1, 1)], [(0x03, 1, 40, 50)])
    _, save = _plan([target, chatty, prepares, way])
    assert (save[0x288], save[0x28A]) == (40, 50)
    assert holds(save, target.conditions) and not holds(save, chatty.conditions)
    assert holds(save, prepares.conditions)


def test_a_flag_that_the_trigger_needs_set_is_not_expected_to_go_on():
    event = _event(0, [(0x0B, 1, 3), (0x0C, 1, 3), (0x07, 1, 0x01)], [(0x09, 1, 0x03)])
    plan, save = _plan([event])
    assert plan.want == {(0x415, 0x02)} and save[0x415] == 0x01


def test_position_keeps_out_of_an_exit_that_overlaps_the_trigger():
    way_out = _event(0, [(0x0B, 10, 12), (0x0C, 22, 23)], [(0x03, 2, 1, 1)])
    event = _event(1, [(0x0B, 10, 13), (0x0C, 22, 24)], [(0x09, 1, 1)])
    _, save = _plan([way_out, event], 1)
    assert (save[0x288], save[0x28A]) == (11, 24)


def test_unsupported_condition_and_unknown_position():
    with pytest.raises(SkipError, match="0x18"):
        _plan([_event(0, [(0x18, 1)], [(0x09, 1, 1)])])
    _, save = _plan([_event(0, [(0x07, 1, 1)], [(0x09, 2, 1)])])
    assert (save[0x288], save[0x28A]) == (0x17, 0x17)


def test_cast_leaves_out_those_who_join_first():
    event = _event(0, script=[(0x1F, 0xFF, 4), (0x3B, 3, 8, 4, 6), (0x3B, 1, 6)])
    assert cast(event) == [8, 6]
    event = _event(0, script=[(0x34, 0xFF), (0x34, 2, 2, 2, 56, 57, 1, 2, 56, 57)])
    assert cast(event) == [2, 1]


def test_entrances_from_each_form_of_the_command():
    here = FakeArea("VX1", [_event(0, script=[(0x03, 1, 4, 5), (0x03, 2, 6, 7)])])
    near = FakeArea("VX2", [_event(0, script=[(0x03, 0xFC, 5, 1, 8, 9), (0x03, 1, 1, 1)])])
    far = FakeArea("VX3", [_event(0, script=[(0x03, 0xFA, 2, 5, 1, 10, 11), (0x03, 0xFC, 5, 1, 2, 2)])])
    assert entrances([here, near, far], PLACES, "VX1", 1) == [(4, 5), (8, 9), (10, 11)]


def test_choose_by_open_flag_kind_recruit_and_name():
    chest = _event(0, [(0x05,)], [(0x09, 1, 1)], flags=0x20)
    joins = _event(1, script=[(0x45, 3)])
    talk = _event(2, [(0x05,)])
    area = FakeArea("VX1", [chest, joins, talk])
    every = {"auto", "press", "object"}
    flags = {"VX1:1:0": {(0x415, 1)}, "VX1:1:1": {(0x415, 2)}}

    def names(*args) -> list[int]:
        return [event.index for _, event in choose({"VX1": area}, flags, *args)]

    assert names(every, set(), False) == [0, 1]
    assert names({"object"}, set(), False) == [0]
    assert names(every, set(), True) == [1]
    assert names(set(), {"VX1:1:2"}, False) == [2]


def test_read_the_documents_tables():
    places = read_places("| 0 | 0x07 | `VA8` | X |\n| 0 | 0x08 | `VA8` | X |\n| 1 | 0x2A | `VB8` | Y |\n")
    assert places == {"VA8": (0, 7), "VB8": (1, 0x2A)}
    table = (
        "| 0x414 bit 7 | Text | `VA1:2:2` | 3 | Text | Verified ([E012](x)) |\n"
        "| 0x41A bit 2 | Text | `VA1:0:37` | 3 | Text | Hypothesized |\n"
        "| Flag | What | Event | Tests | Basis | Status |\n"
    )
    assert read_open_flags(table) == {"VA1:0:37": {(0x41A, 0x04)}}


def test_verdicts():
    plan = Plan("VX1:1:0", "auto", "", {(0x414, 1), (0x414, 2)}, {5})
    old = bytes(0x2000)

    def after(**changes: int) -> bytes:
        new = bytearray(old)
        for key, value in changes.items():
            new[int(key[1:], 16)] = value
        return bytes(new)

    assert verdict(plan, old, after(x414=3, x1D7D=1)) == "OK"
    assert verdict(plan, old, after(x414=7, x1D7D=1)) == "EXTRA"
    assert verdict(plan, old, after(x414=3)) == "PART"
    assert verdict(plan, old, after(x415=1), ["VX1:1:0"]) == "MISS"
    assert verdict(plan, old, after(x415=1), ["VX1:1:4"]) == "NOSTART"
    assert verdict(plan, old, old) == "NOSTART"
    assert changed_bits(after(x414=3), after(x414=5)) == ({(0x414, 4)}, {(0x414, 2)})
    assert new_recruits(old, after(x1D7D=1, x1D7E=2)) == {5}
    assert "on 414.0,414.1 off - recruits 05 joined - " in report(plan, "PART", old, after(x414=3), 4)


def test_the_log_says_what_to_skip_and_what_to_retry():
    text = "# card c1: A:1:1 B:1:1\nA:1:1 OK want -\nB:1:1 MISS want -\nC:1:1 STOP side -\nC:1:1 EXTRA want -\n"
    assert logged(text, False) == {"A:1:1", "B:1:1", "C:1:1"}
    assert logged(text, True) == {"A:1:1", "C:1:1"}


class FakeRunner(Runner):
    """A runner whose emulator is a list of results."""

    def __init__(self, stops: set[str]) -> None:
        super().__init__(b"", "", None, None, log=lambda _: None)
        self.stops = stops
        self.groups: list[list[str]] = []

    def start(self, plans):
        self.groups.append([plan.name for plan in plans])
        return [b""] * len(plans)

    def load(self, number):
        self.at = self.groups[-1][number - 1]

    def page(self, plan, save):
        if plan.name in self.stops:
            raise StoppedError("stopped")
        return f"{plan.name} OK"

    def stopped(self, plan, save):
        return ""


def test_the_runner_packs_seven_saves_and_starts_again_after_a_stop():
    runner = FakeRunner({"e2"})
    words = runner.run([Plan(f"e{n}", "auto", "", set()) for n in range(9)])
    assert words == {f"e{n}": "STOP" if n == 2 else "OK" for n in range(9)}
    assert runner.groups == [[f"e{n}" for n in range(7)], [f"e{n}" for n in range(3, 9)]]


def test_the_running_event_comes_from_the_script_pointer():
    first, second = _event(0, script=[(0x02,)]), _event(1)
    second.steps = [Step(0x100, 0x09, b"\1\1"), Step(0x103, 0xFD, b"")]
    area = FakeArea("VX1", [first, second])
    assert running(area, 0x102) == "VX1:1:1"
    assert running(area, 0x103) is None  # a script that has ended


class FakeGame:
    """A client and a driver of a game with one event, which starts on UP, then X."""

    def __init__(self, area, save: bytes, lost: int = 0) -> None:
        self.area, self.lost, self.loads = area, lost, 0
        self.ram = bytearray(save[0x284:])
        self.pointer = 0
        self.pressed: list[str] = []

    def load_state(self, slot):
        self.loads += 1

    def pick(self, profile, number):
        self.ram[0x1C:0x20] = (5000 + number - (self.loads <= self.lost)).to_bytes(4, "little")

    def wait(self, count):
        pass

    def press(self, button, wait, frames=10):
        self.pressed.append(button)
        if button == "CROSS" and self.pressed[-2:-1] == ["UP"]:
            self.pointer = 0x100
        elif button == "CROSS" and self.pointer:
            self.ram[0x415 - 0x284] |= 1
            self.pointer = 0

    def read(self, address, size=4):
        if address == 0x8017AF84:
            return self.pointer.to_bytes(4, "little")
        return bytes(self.ram[address - 0x801B8000 :][:size])

    def read_i32(self, address):
        return int.from_bytes(self.read(address), "little")


def _game(want, lost=0):
    event = _event(0)
    event.steps = [Step(0x100, 0x09, b"\1\1"), Step(0x103, 0xFD, b"")]
    area = FakeArea("VX1", [event])
    game = FakeGame(area, _save(), lost)
    plan = Plan("VX1:1:0", "press", "", want, button="UP", area=area)
    return Runner(b"", "", game, game, log=lambda _: None), plan, game


def test_an_event_is_followed_until_its_flags_are_on():
    runner, plan, game = _game({(0x415, 1)})
    assert runner.page(plan, _save()).startswith("VX1:1:0 OK want 415.0 on 415.0 ")
    assert game.pressed == ["UP", "CROSS", "CROSS"]


def test_another_answer_is_picked_while_the_event_runs():
    runner, plan, game = _game({(0x415, 1)})
    choice = Step(0x100, 0x05, b"\0\2\1")
    plan.area = FakeArea("VX1", [_event(0)])
    next(plan.area.events()).steps = [choice, Step(0x104, 0x09, b"\1\1"), Step(0x107, 0xFD, b"")]
    runner.answer = 3
    runner.page(plan, _save())
    assert game.pressed == ["UP", "CROSS", "DOWN", "DOWN", "CROSS"]


def test_no_answer_is_picked_outside_a_choice():
    runner, plan, game = _game({(0x415, 1)})
    runner.answer = 3
    runner.page(plan, _save())
    assert "DOWN" not in game.pressed


def test_the_people_that_a_script_acts_on_are_shown():
    walker = _event(1, flags=1, position=(9, 9), visible=[(0x07, 3, 4)])
    hidden = _event(2, flags=1, position=(5, 5), visible=[(0x08, 1, 1)])
    event = _event(0, [(0x07, 1, 1)], [(0x32, 0, 1, 1, 5), (0x32, 1, 1, 1, 5), (0x09, 2, 1)])
    plan, save = _plan([event, walker, hidden])
    assert save[0x417] & 4  # the first person shows
    assert save[0x415] & 1  # the second would need the trigger's flag clear


def test_money_and_an_item_that_a_trigger_asks_for():
    _, save = _plan([_event(0, [(0x0D, 10), (0x17, 0x6C)], [(0x09, 1, 1)])])
    assert save[0x537] == 1 and save[0x538:0x53C] == bytes([0x6C, 0, 0, 1])
    rich = bytearray(save)
    rich[0x2A0:0x2A4] = (1000).to_bytes(4, "little")
    assert holds(bytes(rich), [(0x0D, b"\x0a"), (0x17, b"\x6c")])
    assert not holds(bytes(rich), [(0x0D, b"\x0b")])
    assert not holds(bytes(rich), [(0x17, b"\x6d")])
    with pytest.raises(SkipError, match="20000"):
        _plan([_event(0, [(0x0D, 200)], [(0x09, 1, 1)])])


def test_an_event_that_leads_to_another_expects_the_others_flags():
    first = _event(0, [(0x07, 1, 1)], [(0x09, 1, 2), (0x03, 2, 9, 9)])
    second = _event(1, [(0x07, 1, 2)], [(0x09, 1, 4)], screen=2)
    area = FakeArea("VX1", [first, second])
    plan = make_plan({"VX1": area}, PLACES, area, first, _save(), goal=(area, second), extra="0x420+0x01")
    assert (plan.name, plan.first, plan.want) == ("VX1:2:1", "VX1:1:0", {(0x415, 4)})
    save = bytearray(_save())
    apply_edits(save, plan.edits, GAMES["suikoden"][1])
    assert save[0x285] == 1 and save[0x415] == 1 and save[0x420] == 1


def test_a_person_that_a_preparing_event_moved_is_met_there():
    person = _event(0, [(0x05,)], [(0x09, 1, 1)], flags=1, position=(9, 9))
    mover = _event(1, [], [(0x07, 0, 1, 20), (0x07, 0, 2, 30)], flags=0x10)
    _, save = _plan([person, mover])
    assert (save[0x288], save[0x28A]) == (20, 32)


def test_a_position_given_by_hand():
    area = FakeArea("VX1", [_event(0, [(0x05,)], [(0x09, 1, 1)], flags=1)])
    event = next(area.events())
    plan = make_plan({"VX1": area}, PLACES, area, event, _save(), at=(13, 19))
    assert "0x288=u16:13 0x28a=u16:21" in plan.edits


def test_an_event_that_waits_for_the_hero_to_face_a_way():
    event = _event(0, [(0x0B, 1, 3), (0x0C, 5, 5), (0x04, 2)], [(0x09, 1, 1)])
    plan, _ = _plan([event])
    assert (plan.kind, plan.button) == ("auto", "DOWN")


def test_an_event_that_ends_without_its_flag_is_a_miss():
    runner, plan, _ = _game({(0x416, 1)})
    line = runner.page(plan, _save())
    assert line.split()[1] == "MISS" and line.endswith("ran VX1:1:0")


def test_a_save_that_a_lost_press_replaced_is_loaded_again():
    runner, _, game = _game(set(), lost=2)
    runner.load(3)
    assert game.loads == 3
    runner, _, game = _game(set(), lost=9)
    with pytest.raises(StoppedError, match="didn't load"):
        runner.load(3)


def test_stopped_is_a_load_error():
    assert issubclass(StoppedError, LoadError)


def test_the_party_that_a_preparing_event_lines_up():
    event = _event(0, [(0x07, 1, 1)], [(0x09, 1, 2)])
    lines_up = _event(1, [(0x07, 1, 1)], [(0x34, 2, 2, 1, 1, 1, 35, 1, 1, 1)], flags=0x10)
    other = _event(2, [(0x08, 1, 1)], [(0x3B, 1, 3)], flags=0x10)
    _, save = _plan([event, lines_up, other])
    assert save[0x28C:0x290] == bytes([HERO, 2, 35, 0xFF])


def test_a_flag_that_a_later_script_clears_still_counts():
    old = _save()
    plan = Plan("VX1:1:0", "auto", "", {(0x415, 1)})
    assert verdict(plan, old, old, ["VX1:1:0"], seen={(0x415, 1)}) == "OK"
    line = report(plan, "OK", old, old, 1, ["VX1:1:0"], {(0x415, 1), (0x416, 1)})
    assert line.endswith("on for a while 415.0")


def test_a_freeze_is_reported_with_the_flags_and_the_script():
    runner, plan, _ = _game({(0x415, 1)})
    ram = bytearray(0x200000)
    ram[0x1B8000 : 0x1B8000 + 0x1B60] = _save()[0x284 : 0x284 + 0x1B60]
    ram[0x1B8000 + 0x415 - 0x284] |= 1
    ram[0x17AF84:0x17AF88] = (0x80011C90).to_bytes(4, "little")
    runner.client.read_ram = lambda: bytes(ram)
    assert runner.stopped(plan, _save()) == "on 415.0 script at 80011c90"


def test_a_chest_whose_script_sets_no_flag_is_still_checked():
    chest = _event(0, [(0x08, 0xB8, 2), (0x05,)], [(0x49, 5)], flags=0x20, position=(9, 9),
                   objects=[(0x08, 0xB8, 2)])
    plan, save = _plan([chest])
    assert plan.want == {(0x4CC, 2)} and not save[0x4CC] & 2
    assert verdict(plan, save, save, [plan.name]) == "MISS"


def test_an_event_with_nothing_to_check_is_skipped():
    with pytest.raises(SkipError, match="nothing to check"):
        _plan([_event(0, [(0x07, 1, 1)], [(0x02,)])])


def test_a_map_closes_the_positions_whose_two_by_two_touch_a_blocked_quarter():
    # One block of 2 by 2 positions, then one whose top left quarter is blocked.
    walls = map_walls(3, 2, (0, 0, 0, 0, 1, 0), b"\x01")
    assert (0, 0) not in walls and (3, 0) not in walls
    assert {(1, 1), (2, 1), (1, 2), (2, 2)} <= walls
    assert (3, 2) not in walls
    assert {(5, 0), (0, 3)} <= walls  # the hero would stick out of the map


def test_the_high_bits_of_a_byte_belong_to_the_even_block():
    assert (0, 0) in map_walls(2, 2, (0, 1, 1, 1), b"\x10")
    assert (0, 0) not in map_walls(2, 2, (0, 1, 1, 1), b"\x00")


@pytest.mark.parametrize(("hero", "facing", "expected"), [
    ((10, 11), "UP", True), ((11, 11), "UP", True), ((12, 11), "UP", False),
    ((10, 8), "DOWN", True), ((10, 9), "DOWN", False),
    ((12, 10), "LEFT", True), ((8, 10), "RIGHT", True), ((8, 10), "LEFT", False),
])
def test_a_press_reaches_a_person_ahead_or_one_position_aside(hero, facing, expected):
    assert reaches(hero, facing, (10, 10)) is expected


def test_the_address_after_a_scripts_end_is_not_part_of_the_next_event():
    first, second = _event(0), _event(1)
    first.steps = [Step(0x100, 0x09, b"\1\1"), Step(0x103, 0xFD, b"")]
    second.steps = [Step(0x104, 0x09, b"\1\2"), Step(0x107, 0xFD, b"")]
    area = FakeArea("VX1", [first, second])
    assert running(area, 0x102) == "VX1:1:0"
    assert running(area, 0x104) is None
    assert running(area, 0x105) == "VX1:1:1"


def test_a_chain_keeps_the_events_after_the_first_in_order():
    events = [_event(n, [(0x07, 1, 1 << n)], [(0x09, 1, 2 << n)]) for n in range(3)]
    area = FakeArea("VX1", events)
    plan = make_plan({"VX1": area}, PLACES, area, events[0], _save(),
                     goal=(area, events[2]), through=((area, events[1]),))
    assert plan.first == "VX1:1:0" and plan.name == "VX1:1:2"
    assert [event.index for _, event in plan.way] == [1, 2]
    assert plan.want == {(0x415, 8)}


def test_a_seed_is_written_before_the_save_is_picked():
    runner, _, game = _game({(0x415, 1)})
    written = []
    game.write_ram = lambda address, data: written.append((address, data, bytes(game.ram[0x1C:0x20])))
    runner.seed = 0x12345678
    runner.load(1)
    assert written == [(0x80009010, bytes.fromhex("78563412"), bytes(_save()[0x2A0:0x2A4]))]


def test_a_chase_turns_to_the_person_and_then_walks_after_them():
    runner, _, game = _game(set())
    hero = [10, 14, 0, 0, 0]  # below the person, facing down
    game.read = lambda address, size=4: bytes(hero[:size])
    held = []

    def hold(button, tiles):
        held.append(button)
        if button == "UP" and hero[1] > 11:
            hero[1] -= tiles
        hero[4] = {"DOWN": 0, "UP": 1, "LEFT": 2, "RIGHT": 3}[button]

    assert runner.chase(lambda: (10, 10), hold, set(), lambda: False)
    assert set(held) == {"UP"} and hero == [10, 11, 0, 0, 1]
    held.clear()
    hero[4] = 0
    assert runner.chase(lambda: (10, 10), hold, set(), lambda: False) and held == ["UP"]
    hero[1] = 20
    assert not runner.chase(lambda: (10, 10), hold, set(), lambda: True)
