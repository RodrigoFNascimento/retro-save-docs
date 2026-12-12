"""Tests for the area zone reader and the route script, on synthetic bytes only."""

from __future__ import annotations

import struct

import pytest

from retrosave.area_zones import (
    AREA_ADDRESS,
    FACING_ADDRESS,
    HEAD_SIZE,
    READ_SIZE,
    SELF_POINTER_OFFSET,
    X_ADDRESS,
    Z_ADDRESS,
    ZONE_SIZE,
    Box,
    describe_area,
    parse_area,
)
from retrosave.emulator_link import WalkStatus
from retrosave.routes import (
    SCENE_ADDRESS,
    RouteError,
    describe_step,
    load_routes,
    record,
    save_route,
    simplify,
    split_diagonals,
    walk_route,
)


def _zone(flags=0x4000, kind=2, facing=1, event=0x63, box=(0, 0, 100, 100), entry=(0, 0, 0)):
    data = bytearray(ZONE_SIZE)
    struct.pack_into("<HHhHhhh", data, 0, flags, kind, -1, 0xFFFF, facing, event, 0)
    x_min, z_min, x_max, z_max = box
    struct.pack_into("<3h", data, 0x0E, x_min, 0, z_min)
    struct.pack_into("<3h", data, 0x14, x_max, 0, z_max)
    struct.pack_into("<3h", data, 0x26, *entry)
    return bytes(data)


def _block(zones: dict[int, bytes], scene=0x54, place=(0, 2), address=AREA_ADDRESS) -> bytes:
    data = bytearray(READ_SIZE)
    struct.pack_into("<hhiH", data, 0, *place, scene, 0x9000)
    for index in range(50):
        struct.pack_into("<HH", data, HEAD_SIZE + index * ZONE_SIZE, 0, 0xFFFF)
    for index, raw in zones.items():
        data[HEAD_SIZE + index * ZONE_SIZE: HEAD_SIZE + (index + 1) * ZONE_SIZE] = raw
    struct.pack_into("<3h", data, 0x938, -5568, 0, 5472)
    struct.pack_into("<3h", data, 0x940, 4320, 0, -10464)
    struct.pack_into("<I", data, SELF_POINTER_OFFSET, address)
    return bytes(data)


HOUSE = _block({
    0: _zone(flags=0, kind=0, facing=3, box=(3240, -1247, 3363, -232), entry=(-4464, 0, 4032)),
    1: _zone(kind=2, facing=1, box=(-3278, -690, -2891, -403)),
    5: _zone(kind=5, facing=2, box=(-2810, 1000, -1800, 1700)),
    6: _zone(kind=1, facing=2, box=(0, 0, 0, 0)),  # an empty box
    7: _zone(kind=40, facing=999, box=(10, 10, 20, 20)),
})
FARM = _block({
    0: _zone(flags=0x9000, kind=0x50, facing=1, box=(-4944, 3840, -4608, 4228),
             entry=(3035, 0, -842)),
    3: _zone(flags=0x0080, kind=46, box=(3300, 4000, 4900, 5600)),
    8: _zone(kind=16, box=(0, 0, 50, 50)),
    9: _zone(kind=16, box=(60, 60, 90, 90)),
}, scene=8, place=(0, 1))


def test_parse_area_head_and_zones():
    area = parse_area(HOUSE)
    assert (area.map, area.location, area.scene) == (0, 2, 0x54)
    assert area.camera_first == (-5568, 4320) and area.camera_second == (-10464, 5472)
    assert [zone.index for zone in area.zones] == [0, 1, 5, 7]
    door, diary = area.zones[0], area.zones[1]
    assert door.is_exit and door.is_walk_in and not door.is_action
    assert door.name == "exit_0x0" and door.walk_in_facing is None
    assert diary.name == "pick_menu" and diary.is_action and not diary.is_walk_in


def test_parse_area_checks_the_pointer_after_the_block():
    with pytest.raises(ValueError, match="no area block"):
        parse_area(_block({}, address=AREA_ADDRESS + 4))
    assert parse_area(_block({}, address=AREA_ADDRESS + 4), AREA_ADDRESS + 4).zones == ()
    with pytest.raises(ValueError):
        parse_area(HOUSE[:100])


def test_stand_box_steps_back_by_the_reach():
    diary = parse_area(HOUSE).find("pick_menu")
    # Facing left, the game looks 224 units to the left of the farmer.
    assert diary.stand_box() == Box(-3054, -690, -2667, -403)
    assert diary.acts_from(-2735, -603, 1)
    assert not diary.acts_from(-2735, -603, 2)  # the wrong facing
    assert not diary.acts_from(-2600, -603, 1)  # too far away
    stove = parse_area(HOUSE).find(5)
    assert stove.stand_box() == Box(-2810, 776, -1800, 1476)


def test_zone_that_takes_any_facing():
    area = parse_area(HOUSE)
    bin_ = area.find(7)
    assert bin_.acts_from(15 - 224, 15, 3) and bin_.acts_from(15, 15 + 224, 0)
    with pytest.raises(ValueError):
        bin_.stand_box()
    assert bin_.stand_box(3) == Box(10 - 224, 10, 20 - 224, 20)


def test_find_and_lookups():
    area = parse_area(HOUSE)
    assert area.find("1").name == "pick_menu"
    assert area.zone_acting_from(-2735, -603, 1).index == 1
    assert area.zone_acting_from(-2735, -603, 0) is None
    assert area.walk_in_zone_at(3300, -800).index == 0
    with pytest.raises(KeyError):
        area.find("shipping_box")
    with pytest.raises(KeyError, match="give an index"):
        parse_area(FARM).find("value_menu")


def test_walk_in_zone_names_and_facing():
    farm = parse_area(FARM)
    door = farm.find(0)
    assert door.name == "exit_0x50" and door.walk_in_facing == 1
    assert farm.find(3).name == "marker"


def test_describe_area():
    lines = describe_area(parse_area(HOUSE))
    assert lines[0] == ("area block at 0x8009f78c: map 0, location 2, scene 0x54, flags 0x9000")
    assert "walk in: exit to area 0x0, at (-4464, 4032)" in lines[2]
    assert "press X facing 1 (LEFT) from X -3054..-2667, Z -690..-403" in lines[3]
    farm = describe_area(parse_area(FARM))
    assert "walk in and press X facing 1 (LEFT): exit to area 0x50" in farm[2]


def test_simplify_keeps_corners():
    path = [(0, 0), (40, 0), (80, 0), (80, 0), (120, 0), (120, 41), (120, 82), (121, 123)]
    assert simplify(path, 10) == [(0, 0), (120, 0), (121, 123)]
    assert simplify([(5, 5), (5, 5)], 10) == [(5, 5)]


def test_split_diagonals():
    assert split_diagonals([(0, 0), (500, 0)]) == [(0, 0), (500, 0)]
    pieces = split_diagonals([(0, 0), (300, 400)], step=200)
    assert pieces == [(0, 0), (100, 133), (200, 267), (300, 400)]


def test_routes_file_round_trip(tmp_path):
    path = tmp_path / "routes.yaml"
    assert load_routes(path) == {}
    first = {"place": [0, 2], "scene": 84, "steps": [[1, 2], {"zone": 1, "kind": "pick_menu"}]}
    save_route(path, "a", first)
    save_route(path, "b", {"steps": [{"face": 1}]})
    text = path.read_text(encoding="utf-8")
    assert text.startswith("# Routes for the route script")
    assert "\r" not in text
    assert load_routes(path) == {"a": first, "b": {"steps": [{"face": 1}]}}
    assert [describe_step(step) for step in first["steps"]] == ["(1, 2)", "zone 1 (pick_menu)"]


class _FakeGame:
    """A game whose farmer moves at once to where a walk sends him.

    A walk into the house's door loads the farm, and the farmer turns on a tap.
    Each read of X can also take the next pose from a script, for recording.
    """

    def __init__(self, x=0, z=0, facing=0, poses=None):
        self.x, self.z, self.facing = x, z, facing
        self.block = HOUSE
        self.poses = list(poses or [])
        self.walks: list[tuple[int, int, dict]] = []
        self.taps: list[tuple[str, int]] = []
        self.blocked: set[tuple[int, int]] = set()

    def read(self, address, size=4):
        if address == AREA_ADDRESS:
            return self.block[:size]
        if address == FACING_ADDRESS:
            return self.facing.to_bytes(2, "little")
        raise AssertionError(f"unexpected read at {address:#x}")

    def read_i32(self, address):
        if address == X_ADDRESS:
            if self.poses:
                self.x, self.z, self.facing = self.poses.pop(0)
            return self.x
        if address == Z_ADDRESS:
            return self.z
        raise AssertionError(f"unexpected read at {address:#x}")

    def walk(self, x_address, z_address, x, z, **options):
        self.walks.append((x, z, options))
        if (x, z) in self.blocked:
            self.status = WalkStatus("blocked", self.x, self.z, 9)
            return self.status
        self.x, self.z = x, z
        door = parse_area(self.block).walk_in_zone_at(x, z)
        if door is not None and door.is_exit and options.get("watch") == SCENE_ADDRESS:
            self.x, _, self.z = door.entry
            self.block = FARM
            self.status = WalkStatus("changed", self.x, self.z, 9)
        else:
            self.status = WalkStatus("reached", x, z, 9)
        return self.status

    def walk_status(self):
        return self.status

    def stop_walk(self):
        return self.status

    def wait_frames(self, count):
        return 0

    def tap(self, button, frames=10, settle=2):
        self.taps.append((button, frames))
        if frames <= 3:
            self.facing = {"DOWN": 0, "LEFT": 1, "UP": 2, "RIGHT": 3}[button]


def test_walk_route_ends_facing_the_diary():
    game = _FakeGame(x=3035, z=-842, facing=0)
    route = {"place": [0, 2], "scene": 0x54,
             "steps": [[1302, -1202], {"zone": 1, "kind": "pick_menu"}]}
    walk_route(game, route, out=lambda text: None)
    assert [(x, z) for x, z, _ in game.walks] == [(1302, -1202), (-2711, -547), (-2861, -547)]
    assert game.facing == 1 and game.taps == [("LEFT", 2)]


def test_walk_route_through_a_door():
    game = _FakeGame(x=2500, z=-900)
    route = {"steps": [{"zone": 0, "kind": "exit_0x0"}, [-4500, 4000]]}
    walk_route(game, route, out=lambda text: None)
    assert game.block == FARM
    assert (game.x, game.z) == (-4500, 4000)


def test_walk_route_refuses_another_place_and_kind():
    game = _FakeGame()
    with pytest.raises(RouteError, match="place"):
        walk_route(game, {"place": [0, 1], "steps": []}, out=lambda text: None)
    with pytest.raises(RouteError, match="not cooking_menu"):
        walk_route(game, {"steps": [{"zone": 1, "kind": "cooking_menu"}]},
                   out=lambda text: None)


def test_walk_route_stops_at_a_blocked_waypoint():
    game = _FakeGame(x=0, z=0)
    game.blocked = {(1000, 0), (0, 41), (1000, 41), (0, -41), (1000, -41), (0, 82),
                    (1000, 82), (0, -82), (1000, -82)}
    with pytest.raises(RouteError, match="ended blocked"):
        walk_route(game, {"steps": [[1000, 0]]}, out=lambda text: None)
    # The walk tried a step to each side before it gave up.
    assert len(game.walks) > 4


def test_record_ends_at_the_zone_the_farmer_faces():
    poses = [(-1000, -603, 1)] + [(x, -603, 1) for x in range(-1041, -2740, -41)]
    poses += [(-2735, -603, 1)] * 4
    game = _FakeGame(poses=poses)
    route = record(game, epsilon=40, idle=0, poll=0, out=lambda text: None)
    assert route["place"] == [0, 2] and route["start"] == [-1000, -603]
    assert route["steps"] == [{"zone": 1, "kind": "pick_menu", "facing": 1}]


def test_record_marks_an_exit():
    poses = [(3000, -800, 3), (3100, -800, 3), (3200, -800, 3), (3300, -800, 3),
             (-4464, 4032, 1)]
    game = _FakeGame(poses=poses)
    # The game loads the farm while the recorder waits for the next area.
    original = game.read_i32

    def read_i32(address):
        value = original(address)
        if (game.x, game.z) == (-4464, 4032):
            game.block = FARM
        return value

    game.read_i32 = read_i32
    route = record(game, epsilon=40, idle=0, poll=0, out=lambda text: None)
    # The path stops where it entered the door's box, and the step walks in.
    assert route["steps"] == [[3200, -800], {"zone": 0, "kind": "exit_0x0"}]


# Walking to an animal.

from retrosave import routes as routes_module  # noqa: E402
from retrosave.routes import (  # noqa: E402
    AnimalAddresses,
    Pose,
    approach_point,
    go_to_animal,
)

ANIMAL = AnimalAddresses(x=0x1000, z=0x1008, place=0x0FF6)
PLACE = b"\x00\x00\x01\x00"


@pytest.mark.parametrize("farmer, expected", [
    ((900, 0), (330, 0, 1)),     # to the right: stand right, face left
    ((-900, 50), (-330, 0, 3)),  # to the left: stand left, face right
    ((10, 700), (0, 330, 0)),    # above: stand above, face down
    ((10, -700), (0, -330, 2)),  # below: stand below, face up
])
def test_approach_point_stands_on_the_farmers_side(farmer, expected):
    assert approach_point((0, 0), farmer, 330) == expected


class AnimalClient:
    """Fake RAM with an animal whose positions are read in turn."""

    def __init__(self, positions, animal_place=PLACE, farmer_place=PLACE):
        self.positions = list(positions)
        self.reads = 0
        self.places = {ANIMAL.place: animal_place,
                       routes_module.player_place_address(): farmer_place}
        self.taps = []

    def read(self, address, size=4):
        return self.places[address]

    def read_i32(self, address):
        x, z = self.positions[min(self.reads // 2, len(self.positions) - 1)]
        self.reads += 1
        return x if address == ANIMAL.x else z

    def tap(self, button, frames=10, settle=2):
        self.taps.append(button)


def _walks(monkeypatch, states=None):
    walks, turns = [], []
    states = list(states or [])

    def walk_to(client, x, z, tolerance, run, **kwargs):
        walks.append((x, z))
        state = states.pop(0) if states else "reached"
        return WalkStatus(state, x, z, 0)

    monkeypatch.setattr(routes_module, "walk_to", walk_to)
    monkeypatch.setattr(routes_module, "turn", lambda client, facing: turns.append(facing))
    monkeypatch.setattr(routes_module, "read_pose", lambda client: Pose(2000, 0, 1))
    return walks, turns


def test_go_to_animal_presses_beside_a_still_animal(monkeypatch):
    walks, turns = _walks(monkeypatch)
    client = AnimalClient([(-3800, 4262)])
    go_to_animal(client, ANIMAL, out=lambda text: None)
    assert walks == [(-3470, 4262)]
    assert turns == [1]
    assert client.taps == ["CROSS"]


def test_go_to_animal_walks_again_when_the_animal_walks_off(monkeypatch):
    walks, _ = _walks(monkeypatch)
    lines = []
    client = AnimalClient([(-3800, 4262), (-3800, 2606), (-3800, 2606)])
    go_to_animal(client, ANIMAL, out=lines.append)
    assert walks == [(-3470, 4262), (-3470, 2606)]
    assert "walked" in lines[0]
    assert client.taps == ["CROSS"]


def test_go_to_animal_tries_again_after_a_blocked_walk(monkeypatch):
    walks, _ = _walks(monkeypatch, ["blocked", "reached"])
    client = AnimalClient([(0, 0)])
    go_to_animal(client, ANIMAL, out=lambda text: None)
    assert len(walks) == 2
    assert client.taps == ["CROSS"]


def test_go_to_animal_gives_up(monkeypatch):
    _walks(monkeypatch, ["blocked"] * 3)
    with pytest.raises(RouteError, match="3 tries"):
        go_to_animal(AnimalClient([(0, 0)]), ANIMAL, tries=3, out=lambda text: None)


def test_go_to_animal_refuses_an_animal_in_another_place(monkeypatch):
    _walks(monkeypatch)
    client = AnimalClient([(0, 0)], animal_place=b"\x00\x00\x04\x00")
    with pytest.raises(RouteError, match="in map 0, area 4, the farmer in map 0, area 1"):
        go_to_animal(client, ANIMAL, out=lambda text: None)
    assert client.taps == []


def test_animal_addresses_refuses_a_record_without_an_actor():
    with pytest.raises(RouteError, match="actor"):
        routes_module.animal_addresses("player")
