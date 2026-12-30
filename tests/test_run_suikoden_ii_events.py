"""Tests for building and judging Suikoden II's event runs, on synthetic bytes only."""

from __future__ import annotations

import argparse
import struct

import pytest

from retrosave.run_suikoden_ii_events import (
    BLOCK,
    CASTLE_LEVEL,
    CHARACTER_FLAGS,
    FLAGS_END,
    FLAGS_START,
    HERO,
    MODE,
    MONEY,
    PARTY,
    PEOPLE_POINTER,
    PERSON_FACING,
    PERSON_SIZE,
    POSITION,
    RECRUITED,
    SCREEN,
    SCREEN_BLOCK,
    SLOT_SIZE,
    SLOTS,
    TEMP_POINTER,
    TILE,
    Extras,
    Game,
    Result,
    Runner,
    Slot,
    area_of,
    cast,
    enemies,
    fill_bag,
    could_replace,
    expected_flags,
    failing,
    flags_on,
    helpers,
    make_plan,
    needed_flags,
    normalize,
    parse_bytes,
    parse_flag,
    parse_menus,
    parse_party,
    parse_states,
    place_of,
    party_slots,
    prepare_base,
    read_names,
    read_slots,
    routes,
    set_timers,
    steer,
    tile_ranges,
    tries,
    walk_target,
)
from retrosave.suikoden_ii_events import Event, Step


def _event(conditions=(), script=(), *, screen: int = 0, index: int = 0) -> Event:
    steps, address = [], 0x80110000
    for op, *args in script:
        steps.append(Step(address, op, bytes(args)))
        address += 1 + len(args)
    return normalize(Event(screen, index, tuple((op, bytes(args)) for op, *args in conditions), tuple(steps)))


def _game(**events: Event) -> Game:
    named = {name.replace("_", ":"): event for name, event in events.items()}
    return Game(named, {"VB03": 1}, {("VB03", 0): [(0, 0), (80, 160)]})


def _base() -> bytes:
    save = bytearray(0x2200)
    save[PARTY] = HERO
    return bytes(prepare_base(save))


def test_normalize_turns_states_into_masks():
    event = _event([(0x17, 9, 1), (0x18, 9, 2), (0x13, 0x40)])
    # Recruited, state 1, also asks that the person isn't in the party.
    assert event.conditions == ((0x17, b"\x09\x02"), (0x10, b"\x00\x09"), (0x18, b"\x09\x04"),
                                (0x13, b"\x00\x40"))
    assert needed_flags(event) == {(RECRUITED + 9, 2): True, (RECRUITED + 9, 4): False,
                                   (0x21A8, 0x40): True}


def test_expected_flags_are_single_bits():
    event = _event(script=[(0x09, 0, 0x03), (0x61, 1, 0x80), (0x09, 5, 0xFE), (0x0A, 0, 1)])
    assert expected_flags(event) == {(0x20A9, 1), (0x20A9, 2), (0x21B2, 0x80)}


def test_story_before_follows_only_what_every_way_needs():
    game = _game(
        VB03_0_0=_event([(0x03, 0, 1), (0x03, 9, 1)], [(0x09, 1, 1)]),
        VB03_0_1=_event([(0x03, 0, 1)], [(0x09, 1, 1)], index=1),
        VB03_0_2=_event([(0x03, 7, 1)], [(0x09, 0, 1)], index=2),
    )
    assert game.story_before([(0x20AA, 1)]) == {(0x20AA, 1), (0x20A9, 1), (0x20B0, 1)}


def test_cast_comes_from_the_script_and_the_trigger():
    event = _event([(0x10, 1, 4), (0x10, 0, 5), (0x17, 6, 2), (0x18, 7, 2)],
                   [(0x21, 3, 5, 8, 4), (0x3F, 2, 1, 0x65)])
    # Mode 1 of condition 10 asks for the person, and mode 0 rules the person out.
    assert cast(event) == ([4, 6, 8, 0x65], {5, 7})


def test_the_cast_includes_that_of_the_events_that_a_signal_starts():
    mine = _event([(0x03, 0, 1)], [(0x24, 1), (0x21, 1, 4)])
    first = _event([(0x03, 0, 1), (0x06, 1)], [(0x24, 2), (0x21, 1, 5)], index=1)
    second = _event([(0x06, 2)], [(0x21, 1, 6)], index=2)
    never = _event([(0x04, 0, 1), (0x06, 1)], [(0x21, 1, 7)], index=3)
    unasked = _event([(0x06, 4)], [(0x21, 1, 8)], index=4)
    started = helpers(mine, [never, unasked, second, first])
    assert started == [first, second]
    assert cast(mine, started) == ([4, 5, 6], set())


def test_people_who_do_not_fight_take_the_last_two_slots():
    save = bytearray(_base())
    save[CHARACTER_FLAGS + 2 * 0x65 + 1] = 0xA1
    assert party_slots(save, [3, 0x65]) == bytes([HERO, 3, 0, 0, 0, 0, 0x65, 0])
    assert party_slots(save, [2, 3, 4, 5, 6, 7]) == bytes([HERO, 2, 3, 4, 5, 6, 7, 0])


def test_a_plan_meets_the_trigger():
    trigger = [(0x03, 0, 1), (0x04, 2, 1), (0x01, 10, 14), (0x02, 20, 24), (0x21, 1, 3), (0x12, 1, 50)]
    game = _game(VB03_0_0=_event(trigger, [(0x09, 1, 1), (0x21, 1, 9)]))
    plan = make_plan(game, _base(), "VB03:0:0", "all")
    save = plan.save
    assert (plan.x, plan.y) == (12 * 8, 22 * 8)
    assert struct.unpack_from("<HH", save, POSITION) == (96, 176)
    assert save[0x20A9] == 0xFF
    assert save[0x20AA] == save[0x20AB] == 0xFE  # the flag it sets, and the one it wants clear
    assert save[CASTLE_LEVEL] == 3
    assert struct.unpack_from("<I", save, MONEY)[0] == 5000
    assert save[PARTY:PARTY + 2] == bytes([HERO, 9])
    assert save[RECRUITED + 9] == 6
    assert save[SCREEN] == 0
    assert failing_flags(make_plan(game, _base(), "VB03:0:0", "none").save) == {(0x20A9, 1)}


def failing_flags(save: bytes) -> set[tuple[int, int]]:
    """The flags that are on in a save."""
    return flags_on(bytes(0x18), save[FLAGS_START:FLAGS_START + 0x18])


def test_a_walk_starts_on_the_grid_near_its_end():
    script = [(0x24, 1), (0x37, 0, 13, 40, 8), (0x09, 1, 1)]
    assert walk_target(_event(script=script)) == (13, 40)
    assert walk_target(_event(script=[(0x04, 9, 13, 40, 8)])) is None
    ranged = _event([(0x01, 10, 14), (0x02, 20, 24)], script)
    game = _game(VB03_0_0=ranged, VB03_0_1=_event(script=script, index=1))
    plan = make_plan(game, _base(), "VB03:0:0", "none")
    assert (plan.x, plan.y) == (13 * 8, 24 * 8)
    # Without a range in the trigger, the hero starts where the walk ends.
    plan = make_plan(game, _base(), "VB03:0:1", "none")
    assert struct.unpack_from("<HH", plan.save, POSITION) == (13 * 8, 40 * 8)


def test_a_talk_starts_beside_the_person():
    game = _game(VB03_0_0=_event([(0x05, 9)], [(0x09, 1, 1)]))
    plan = make_plan(game, _base(), "VB03:0:0", "none")
    assert plan.talk == 9
    assert struct.unpack_from("<HH", plan.save, POSITION) == (96, 184)


def test_rivals_are_switched_off():
    mine = _event([(0x05, 9), (0x03, 0, 1)], [(0x09, 1, 1)])
    rival = _event([(0x05, 9), (0x03, 4, 1)], [(0x49, 1)], index=1)
    other = _event([(0x05, 10), (0x03, 5, 1)], [(0x49, 1)], index=2)
    assert could_replace(mine, rival)
    assert not could_replace(mine, other)
    save = make_plan(_game(VB03_0_0=mine, VB03_0_1=rival, VB03_0_2=other), _base(), "VB03:0:0", "all").save
    assert not save[0x20A9 + 4] & 1
    assert save[0x20A9 + 5] == 0xFF


def test_read_slots_gives_the_scripts_that_run():
    block = bytearray(SLOTS + SLOT_SIZE * 35)
    struct.pack_into("<BBBBHHI", block, SLOTS + SLOT_SIZE * 34, 1, 0, 1, 0xFF, 7, 0, 0x80111234)
    assert read_slots(block) == [Slot(34, 7, 0x80111234)]


def test_failing_lists_the_conditions_that_do_not_hold():
    ram = bytearray(0x200000)
    people, temps = 0x1000, 0x2000
    struct.pack_into("<I", ram, PEOPLE_POINTER & 0x1FFFFF, 0x80000000 + people)
    struct.pack_into("<I", ram, TEMP_POINTER & 0x1FFFFF, 0x80000000 + temps)
    struct.pack_into("<hh", ram, (SCREEN_BLOCK & 0x1FFFFF) + TILE, 12, 22)
    base = BLOCK.address & 0x1FFFFF
    ram[base + PARTY:base + PARTY + 8] = bytes([HERO, 4, 0, 0, 0, 0, 0x65, 0])
    ram[people + PERSON_FACING] = 1
    good = [(0x01, 10, 12), (0x0B, 22), (0x0C, 12), (0x10, 1, 0x65), (0x10, 0, 9), (0x09, 1), (0x04, 0, 1)]
    bad = [(0x02, 10, 12), (0x0A, 13), (0x0D, 21), (0x10, 0, 0x65), (0x10, 1, 9), (0x09, 2), (0x03, 0, 1)]
    assert failing(_event(good), bytes(ram)) == []
    assert failing(_event(bad), bytes(ram)) == [
        "02[0a0c]", "0a[0d]", "0d[15]", "10[0065]", "10[0109]", "09[02]", "03[0001]"]
    assert failing(_event([(0x19, 3)]), bytes(ram)) == ["19[03]?"]


def test_a_result_says_how_much_help_it_took():
    first, second = (0x20A9, 1), (0x20AA, 1)
    result = Result("VB03:0:0", "story", {first, second})
    assert result.word() == "MISS"
    result.got[first] = result.help()
    assert result.word() == "PART"
    result.skipped.append("3:05")
    result.got[second] = result.help()
    assert result.word() == "SKIP"
    assert result.line().startswith(
        "SKIP VB03:0:0 story | alone 20a9:01 | stepped 20aa:01 | left - | besides - | ran - | skipped 3:05")
    result.started_by_hand = True
    assert result.help() == "by-hand"


def test_a_script_with_a_question_gets_more_tries():
    plain, asking = _event(script=[(0x49, 1)]), _event(script=[(0x28, 0, 0, 2, 0, 1, 0, 2)])
    assert tries(plain, ["story", "all"]) == [("story", 0), ("all", 0)]
    assert tries(asking, ["story", "all"])[:4] == [("story", 0), ("all", 0), ("story", 1), ("story", 2)]


PEOPLE = 0x1000


class FakeEmulator:
    """Plays a script one command for each wait, except the commands that never end."""

    def __init__(self, event: Event, blocked: set[int], *, starts: bool = True) -> None:
        self.event, self.blocked, self.starts = event, blocked, starts
        self.client = self.driver = self
        self.ram = bytearray(0x200000)
        self.seen = b""
        self.slot = (SCREEN_BLOCK & 0x1FFFFF) + SLOTS
        struct.pack_into("<I", self.ram, PEOPLE_POINTER & 0x1FFFFF, 0x80000000 + PEOPLE)
        for number in range(16):
            self.ram[PEOPLE + PERSON_SIZE * number] = 1  # someone who walks, and isn't shown

    def bring_state(self, slot: int) -> None:
        pass

    def write_ram(self, address: int, data: bytes) -> None:
        start = address & 0x1FFFFF
        self.ram[start:start + len(data)] = data

    def read(self, address: int, size: int) -> bytes:
        start = address & 0x1FFFFF
        return bytes(self.ram[start:start + size])

    def read_ram(self) -> bytes:
        return bytes(self.ram)

    def _flags(self) -> bytes:
        return self.read(BLOCK.address + FLAGS_START, FLAGS_END - FLAGS_START)

    def gather(self, address: int, size: int) -> None:
        self.seen = self._flags()

    def gathered(self) -> bytes:
        return self.seen

    def press(self, button: str, frames: int) -> None:
        if self.starts:
            self.starts = False
            struct.pack_into("<BBBBHHI", self.ram, self.slot, 1, 0, 1, 0xFF, self.event.index, 0,
                             self.event.steps[0].address)

    def wait(self, frames: int) -> None:
        save = self.read(BLOCK.address, BLOCK.end)
        start = SCREEN_BLOCK & 0x1FFFFF
        self.ram[start], self.ram[start + 5] = 2, save[SCREEN]
        x, y = struct.unpack_from("<HH", save, POSITION)
        struct.pack_into("<hh", self.ram, start + TILE, x // 8, y // 8)
        if not self.ram[self.slot]:
            return
        at = struct.unpack_from("<I", self.ram, self.slot + 8)[0]
        number = next((n for n, step in enumerate(self.event.steps) if step.address == at), None)
        if number is None:
            self.ram[self.slot] = 0
        elif number in self.blocked and not (
                self.event.steps[number].op == 0x05
                and self.ram[PEOPLE + PERSON_SIZE * self.event.steps[number].args[0] + 1]):
            self.ram[self.slot + 1] = 1  # the command has begun, and waits
        else:
            if number not in self.blocked:
                assert self.ram[self.slot + 1] == 0, "a command must start at its first step"
            self.ram[self.slot + 1] = 0
            step = self.event.steps[number]
            if step.op == 0x09:
                self.ram[(BLOCK.address & 0x1FFFFF) + 0x20A9 + step.args[0]] |= step.args[1]
                self.seen = bytes(a | b for a, b in zip(self.seen, self._flags(), strict=True))
            struct.pack_into("<I", self.ram, self.slot + 8, at + 1 + len(step.args))


def _play(script, blocked=(), **options) -> Result:
    event = _event([(0x03, 0, 1)], script)
    plan = make_plan(_game(VB03_0_0=event), _base(), "VB03:0:0", "none")
    return Runner(FakeEmulator(event, set(blocked), **options), plan, "none").play()


def test_a_scene_that_plays_through_is_ok():
    result = _play([(0x49, 1), (0x09, 1, 1), (0x09, 2, 1), (0x49, 1)])
    assert result.line().startswith(
        "OK VB03:0:0 none | alone 20aa:01 20ab:01 | left - | besides - | ran 0")


def test_a_command_that_stands_still_is_skipped_and_named():
    result = _play([(0x49, 1), (0x36, 1, 4), (0x49, 1), (0x09, 1, 1)], [1])
    assert result.word() == "SKIP"
    assert result.skipped == ["1:36"]


def test_someone_the_script_waits_for_is_shown():
    result = _play([(0x49, 1), (0x05, 9, 1, 0x1E), (0x49, 1), (0x09, 1, 1)], [1])
    assert result.word() == "SHOW"
    assert result.showed == ["9"]


def test_the_scripts_that_run_together_are_stepped_and_not_their_parent():
    event = _event([(0x03, 0, 1)], [(0x49, 1), (0x05, 9, 1, 0x1E), (0x05, 10, 1, 0x1E), (0x09, 1, 1)])
    plan = make_plan(_game(VB03_0_0=event), _base(), "VB03:0:0", "none")
    runner = Runner(FakeEmulator(event, set()), plan, "none")
    block = bytearray(SLOTS + SLOT_SIZE * 35)
    commands = [event.steps[3].address, event.steps[1].address, event.steps[2].address]
    for number, (index, command) in enumerate(zip((0, 0xFFFF, 0xFFFF), commands, strict=True)):
        struct.pack_into("<BBBBHHI", block, SLOTS + SLOT_SIZE * number, 1, 1, 0, 0xFF, index, 0, command)
    assert [slot.number for slot in runner._waiting(bytes(block))] == [1, 2]


def test_a_command_that_sets_a_flag_is_never_skipped():
    result = _play([(0x49, 1), (0x09, 1, 1), (0x49, 1)], [1])
    assert result.word() == "MISS"
    assert result.stuck.startswith("at 1/3")


def test_the_save_has_the_items_and_the_times_that_a_trigger_asks_for():
    save = bytearray(b"\xEE" * 0x21D0)
    event = Event(0, 0, ((0x1A, bytes([0, 0x10, 5, 2, 0])), (0x1A, bytes([1, 0, 7, 0, 0])),
                         (0x25, bytes([0, 1, 1, 0, 0])), (0x25, bytes([1, 1, 1, 0, 20])),
                         (0x25, bytes([1, 2, 0, 1, 0])), (0x25, bytes([0, 3, 0, 1, 5]))))
    fill_bag(save, event)
    set_timers(save, event)
    assert save[0x1680:0x16BC] == bytes([5, 0x10, 5, 0x10]).ljust(60, b"\0")
    assert [struct.unpack_from("<H", save, 0x1F44 + 4 * timer)[0] for timer in (1, 2, 3)] == [3610, 30, 95]
    before = bytes(save)
    fill_bag(save, Event(0, 0))
    set_timers(save, Event(0, 0))
    assert save == before


def _branching():
    # 100: a question's branch to label 1 or 2; 1: sets a flag; 2: a jump to 3; 3: a branch to 4 or 1; 4: a flag
    steps = (Step(100, 0x29, b"\x02\x01\x02"), Step(106, 0x09, b"\x00\x01"),
             Step(113, 0x33, b"\x03"), Step(119, 0x29, b"\x02\x04\x01"), Step(127, 0x09, b"\x00\x02"))
    return Event(0, 0, (), steps, labels=((106, 1), (113, 2), (119, 3), (127, 4)), branches=(100, 104, 111, 117, 125))


def test_steers_a_script_through_its_branches():
    event = _branching()
    assert steer(event, 100) == {}
    assert steer(event, 106) == {100: 1}
    assert steer(event, 127) == {119: 4, 100: 2}
    assert routes(event, {(0x20A9, 1), (0x20A9, 2)}) == [{100: 1}, {119: 4, 100: 2}]


def test_a_command_after_a_branch_needs_a_label():
    steps = (Step(100, 0x29, b"\x01\x01"), Step(103, 0x49, b"\x01"), Step(107, 0x09, b"\x00\x01"))
    assert steer(Event(0, 0, (), steps, labels=((107, 1),), branches=(100,)), 107) == {100: 1}
    assert steer(Event(0, 0, (), steps, branches=(100,)), 107) is None


def test_a_question_gets_the_answer_of_the_try():
    event = _event([(0x03, 0, 1)], [(0x28, 0, 0, 3, 0, 1, 0, 2, 0, 3), (0x09, 1, 1)])
    plan = make_plan(_game(VB03_0_0=event), _base(), "VB03:0:0", "none")
    for answers, presses in ((0, ["CROSS"]), (1, ["DOWN", "DOWN", "CROSS"])):
        emulator = FakeEmulator(event, set())
        pressed = []
        emulator.press = lambda button, frames, pressed=pressed: pressed.append(button)
        runner = Runner(emulator, plan, "none", None, answers)
        runner.positions.append((event.steps[0].address,))
        assert runner._answer()
        assert pressed == presses
        runner.positions.append((event.steps[1].address,))
        assert not runner._answer()


def test_finds_the_enemies_after_the_party_in_a_battle():
    ram = bytearray(0x200000)
    for n, (who, most, now) in enumerate([(1, 999, 999), (7, 999, 0), (1, 60, 60), (9, 80, 0), (3, 10, 20)]):
        record = 0x180000 + 124 * n
        ram[record] = who
        struct.pack_into("<HH", ram, record + 0x10, most, now)
    assert enemies(bytes(ram), bytes([1, 7, 0, 0, 0, 0])) == [0x180000 + 248, 0x180000 + 372]
    assert enemies(bytes(0x200000), bytes([1, 7])) == []


def test_only_x_is_pressed_in_a_battle(monkeypatch):
    monkeypatch.setattr("retrosave.run_suikoden_ii_events.BATTLE_SECONDS", 0)
    event = _event([(0x03, 0, 1)], [(0x53, 1, 0xF0), (0x09, 1, 1)])
    emulator = FakeEmulator(event, {0})
    pressed = []
    monkeypatch.setattr(emulator, "press", lambda button, frames: pressed.append(button))
    emulator.write_ram(MODE, b"\x2a")
    runner = Runner(emulator, make_plan(_game(VB03_0_0=event), _base(), "VB03:0:0", "none"), "none")
    assert not runner.mash(20)
    assert set(pressed) == {"CROSS"}
    assert runner.result.stuck == "in a battle"


def test_a_script_that_does_not_start_is_started_by_hand():
    result = _play([(0x49, 1), (0x09, 1, 1)], starts=False)
    assert result.word() == "HAND"
    assert result.failing == []


def test_reads_the_arguments(tmp_path):
    path = tmp_path / "events.txt"
    path.write_text("VB03:0:1\nVB03:0:0\n", encoding="utf-8")
    known = {"VB03:0:0": _event(), "VB03:0:1": _event()}
    assert read_names(["VB03:0:0", f"@{path}"], known) == ["VB03:0:0", "VB03:0:1"]
    with pytest.raises(ValueError, match="VB03:9:9"):
        read_names(["VB03:9:9"], known)
    assert parse_flag("20A9:01") == (0x20A9, 1)
    for text in ("20A9", "20A9:03", "x:1"):
        with pytest.raises(argparse.ArgumentTypeError):
            parse_flag(text)
    assert parse_states("all,none") == ("all", "none")
    with pytest.raises(argparse.ArgumentTypeError):
        parse_states("some")


def test_the_base_must_start_with_the_hero():
    with pytest.raises(ValueError):
        prepare_base(bytes(0x2200))


def test_extras_change_the_party_and_the_save():
    plan = make_plan(_game(VB03_0_0=_event([(0x03, 0, 1)], [(0x09, 1, 1)])), _base(), "VB03:0:0", "none")
    save = Extras(party=(1, 0x1C), save=((POSITION, b"\x10\x00\x20\x00"),)).change(plan).save
    assert save[PARTY:PARTY + 8] == b"\x01\x1c\0\0\0\0\0\0"
    assert save[RECRUITED + 0x1C] & 6 == 6
    assert struct.unpack_from("<HH", save, POSITION) == (16, 32)
    assert Extras().change(plan) == plan


def test_reads_the_extras():
    assert parse_party("1,1C") == (1, 0x1C)
    assert parse_bytes("800EB7E4:54A1") == (0x800EB7E4, b"\x54\xa1")
    assert parse_menus("down,CROSS/TRIANGLE") == (("DOWN", "CROSS"), ("TRIANGLE",))
    for parse, text in ((parse_party, "1C,1"), (parse_party, "x"), (parse_bytes, "1C18"), (parse_bytes, "x:00"),
                        (parse_menus, "JUMP")):
        with pytest.raises(argparse.ArgumentTypeError):
            parse(text)


def test_each_menu_gets_its_own_buttons(monkeypatch):
    event = _event([(0x03, 0, 1)], [(0x46, 1), (0x46, 2), (0x09, 1, 1)])
    emulator = FakeEmulator(event, {0})
    pressed = []
    monkeypatch.setattr(emulator, "press", lambda button, frames: pressed.append(button))
    monkeypatch.setattr(emulator, "wait", lambda frames: None)
    emulator.write_ram(MODE, b"\x3a")
    extras = Extras(menus=(("DOWN", "CROSS"), ("TRIANGLE",)))
    runner = Runner(emulator, make_plan(_game(VB03_0_0=event), _base(), "VB03:0:0", "none"), "none", extras=extras)
    for command in (0x80110000, 0x80110000, 0x80110000, 0x80110002, 0x80110002):
        struct.pack_into("<BBBBHHI", emulator.ram, emulator.slot, 1, 1, 1, 0xFF, 0, 0, command)
        assert runner._press_in_menu()
    assert pressed == ["DOWN", "CROSS", "DOWN", "TRIANGLE", "TRIANGLE"]
    emulator.write_ram(MODE, b"\x14")
    assert not runner._press_in_menu()


def test_someone_that_a_started_event_waits_for_is_shown():
    event = _event([(0x03, 0, 1)], [(0x36, 0, 1), (0x09, 1, 1)])
    other = _event([(0x06, 1)], [(0x05, 3, 0, 0)], index=7)
    game = _game(VB03_0_0=event, VB03_0_7=other)
    emulator = FakeEmulator(event, {0})
    runner = Runner(emulator, make_plan(game, _base(), "VB03:0:0", "none"), "none")
    for number, index in ((0, 0), (1, 7)):
        struct.pack_into("<BBBBHHI", emulator.ram, emulator.slot + SLOT_SIZE * number, 1, 1, 1, 0xFF, index, 0,
                         0x80110000)
    block = emulator.read(SCREEN_BLOCK, SLOTS + SLOT_SIZE * 35)
    runner._show_actors(read_slots(block)[:1], block)
    assert runner.result.showed == ["3"]
    assert emulator.ram[PEOPLE + PERSON_SIZE * 3 + 1] == 1


def test_places_an_event_of_a_world_map() -> None:
    assert area_of("WB:0:3") == "WB"
    assert place_of("WB") == (12, 1)
    assert area_of("VJ17:0:3") == "VJ17"
    assert place_of("VJ17") == (9, 16)


def test_reads_a_range_of_tiles_past_255() -> None:
    trigger = ((0x1F, b"\x02\x5b\x02\x60"), (0x02, b"\x10\x12"))
    assert tile_ranges(Event(0, 0, trigger)) == ((0x25B, 0x260), (0x10, 0x12))
    assert tile_ranges(Event(0, 0)) == (None, None)


def test_waits_for_the_flag_of_a_program() -> None:
    event = _event([(0x03, 0, 1)], [(0x1F, 0, 0x0D, 1), (0x09, 1, 1)])
    base = bytearray(_base())
    base[0x20FF] = 0xFF
    plan = make_plan(_game(VB03_0_0=event), bytes(base), "VB03:0:0", "none")
    extras = Extras(until=((0x20FF, 0x40),))
    changed = extras.change(plan)
    assert not changed.save[0x20FF] & 0x40
    runner = Runner(FakeEmulator(event, {0}), changed, "none", extras=extras)
    assert runner.result.wanted == {(0x20AA, 1), (0x20FF, 0x40)}
