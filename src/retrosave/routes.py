"""Record, store, and walk routes in Harvest Moon: Back to Nature, in PCSX-Redux.

Usage:
    route zones
    route go ZONE [--facing FACING]
    route record NAME [--idle SECONDS] [--epsilon UNITS] [--note TEXT]
    route walk NAME [--no-run]
    route list
    route animal RECORD [--button BUTTON] [--reach UNITS] [--tries N]

Each command takes [--file FILE] [--tolerance UNITS] [--port PORT].

`record` logs the farmer's position while a person walks him, and stores the
walk as waypoints under NAME in the routes file. A walk through a door becomes
a step into that exit zone, and a walk that ends where X acts on a zone, such
as the diary, ends with a step to that zone. `walk` walks a stored route with
the control script's walk. `zones` lists the current area's trigger zones, and
`go` walks to one: to where X acts on it, facing it, or into it, for a door.
`animal` walks to an animal by its record in the save image spec, such as
animals.livestock[0], stands beside it on the farmer's side, faces it, and
presses X, walking again while the animal walks off.

PCSX-Redux must run with its web server on and the control script loaded; see
redux-control.
"""

from __future__ import annotations

import argparse
import math
import struct
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import yaml

from retrosave.area_zones import (
    AREA_ADDRESS,
    FACING_ADDRESS,
    FACING_ANY,
    FACINGS,
    REACH_BY_FACING,
    X_ADDRESS,
    Z_ADDRESS,
    Area,
    Zone,
    describe_area,
    read_area,
)
from retrosave.emulator_link import REDUX_WEB_PORT, LinkError, ReduxClient
from retrosave.steer import Controls, steer

DEFAULT_FILE = Path("games/harvest-moon-back-to-nature/routes.yaml")
HEADER = ("# Routes for the route script, which rewrites this file when it records one.\n"
          "# See docs/tooling-emulator.md#record-and-walk-routes.\n")
# The farmer moves 41 units a step from a standstill, so stop within half a step.
DEFAULT_TOLERANCE = 21
# The scene value in the area's head changes when another area loads.
SCENE_ADDRESS = AREA_ADDRESS + 4
# How far back from where X acts the final approach starts, so that the
# farmer ends it walking toward the zone, and so facing it.
APPROACH = 150
# How far from an animal the farmer stands to act on it: X reached a grown cow
# from 330 units (E072).
ANIMAL_REACH = 330
# An animal that has moved this far by the time the farmer faces it has walked
# off, and the walk starts again.
ANIMAL_MOVED = 100
# A jump this large between two reads is the game moving the farmer to the
# next area's entry, not a walk.
JUMP = 400


class RouteError(Exception):
    """A route couldn't be recorded or walked."""


@dataclass
class Pose:
    x: int
    z: int
    facing: int


def read_pose(client) -> Pose:
    return Pose(client.read_i32(X_ADDRESS), client.read_i32(Z_ADDRESS),
                int.from_bytes(client.read(FACING_ADDRESS, 2), "little"))


def facing_button(facing: int, controls: Controls = Controls()) -> str:
    return (controls.z_minus, controls.x_minus, controls.z_plus, controls.x_plus)[facing]


def parse_facing(text: str) -> int:
    text = text.upper()
    if text in FACINGS:
        return FACINGS.index(text)
    value = int(text)
    if value not in range(4):
        raise ValueError(f"a facing is 0 to 3 or one of {', '.join(FACINGS)}")
    return value


# Turning the recorded positions into waypoints.

def _distance_to_segment(point, start, end) -> float:
    (px, pz), (ax, az), (bx, bz) = point, start, end
    dx, dz = bx - ax, bz - az
    if dx == dz == 0:
        return math.hypot(px - ax, pz - az)
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def simplify(points: list[tuple[int, int]], epsilon: float) -> list[tuple[int, int]]:
    """Keep the corners of a path: drop each point within epsilon of the line
    between the points kept around it (the Ramer-Douglas-Peucker method)."""
    unique = [p for i, p in enumerate(points) if i == 0 or p != points[i - 1]]
    if len(unique) < 3:
        return unique
    keep = [False] * len(unique)
    keep[0] = keep[-1] = True
    stack = [(0, len(unique) - 1)]
    while stack:
        first, last = stack.pop()
        worst, worst_index = 0.0, None
        for i in range(first + 1, last):
            distance = _distance_to_segment(unique[i], unique[first], unique[last])
            if distance > worst:
                worst, worst_index = distance, i
        if worst_index is not None and worst > epsilon:
            keep[worst_index] = True
            stack += [(first, worst_index), (worst_index, last)]
    return [p for p, kept in zip(unique, keep) if kept]


def split_diagonals(points: list[tuple[int, int]], step: int = 200,
                    straight: int = 2 * DEFAULT_TOLERANCE) -> list[tuple[int, int]]:
    """Cut each diagonal leg into legs of at most `step` units.

    The walk moves one axis at a time, so a long diagonal leg would become an L
    that can cut a corner the person walked around.
    """
    out = points[:1]
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        dx, dz = bx - ax, bz - az
        if abs(dx) > straight and abs(dz) > straight:
            pieces = math.ceil(math.hypot(dx, dz) / step)
            out += [(ax + round(dx * i / pieces), az + round(dz * i / pieces))
                    for i in range(1, pieces)]
        out.append((bx, bz))
    return out


# The routes file.

def load_routes(path: Path) -> dict:
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return data.get("routes") or {}


def save_route(path: Path, name: str, route: dict) -> None:
    routes = load_routes(path)
    routes[name] = route
    path.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.safe_dump({"routes": routes}, sort_keys=False, default_flow_style=None,
                          allow_unicode=True)
    path.write_text(HEADER + text, encoding="utf-8", newline="\n")


def describe_step(step) -> str:
    if isinstance(step, list):
        return f"({step[0]}, {step[1]})"
    if "zone" in step:
        return f"zone {step['zone']} ({step.get('kind', '?')})"
    if "face" in step:
        return f"face {step['face']} ({FACINGS[step['face']]})"
    raise RouteError(f"unknown step {step!r}")


# Walking.

def wait_for_area(client, old_scene: int | None, timeout: float = 60.0,
                  settle: int = 60) -> Area:
    """Wait until another area has loaded and the farmer stands still in it."""
    deadline = time.monotonic() + timeout
    last = None
    still = 0
    while time.monotonic() < deadline:
        client.wait_frames(10)
        try:
            area = read_area(client)
        except ValueError:
            continue
        if old_scene is not None and area.scene == old_scene:
            continue
        pose = read_pose(client)
        still = still + 1 if (pose.x, pose.z) == last else 0
        last = (pose.x, pose.z)
        if still >= 3:
            client.wait_frames(settle)
            return read_area(client)
    raise RouteError(f"no new area loaded in {timeout:g} s")


# The farmer's step from a standstill, in units.
STEP = 41
# The sidesteps to try when a walk is blocked: one and two steps to either side.
SIDESTEPS = (STEP, -STEP, 2 * STEP, -2 * STEP)


def walk_to(client, x: int, z: int, tolerance: int, run: bool, watch: int | None = None,
            retries: int = 2, sidestep: bool = True):
    """Steer to a point.

    Retry a walk that ends blocked without moving: right after a load, the game
    can ignore the first presses. When a walk ends blocked short of the point,
    step to either side across the way it was going and try again, to slip past
    a corner that a few units' difference catches.
    """
    for _ in range(retries + 1):
        before = read_pose(client)
        status = steer(client, (x, z), X_ADDRESS, Z_ADDRESS, tolerance, run=run, watch=watch)
        if status.state != "blocked" or (status.x, status.z) != (before.x, before.z):
            break
        client.wait_frames(20)
    if not sidestep or status.state != "blocked":
        return status
    for offset in SIDESTEPS:
        across_x = abs(x - status.x) <= abs(z - status.z)
        side = ((status.x + offset, status.z) if across_x else (status.x, status.z + offset))
        steer(client, side, X_ADDRESS, Z_ADDRESS, tolerance, run=False, watch=watch)
        status = steer(client, (x, z), X_ADDRESS, Z_ADDRESS, tolerance, run=run, watch=watch)
        if status.state != "blocked":
            return status
    return status


def turn(client, facing: int, controls: Controls = Controls()) -> None:
    """Face a way without taking a step: a press of 2 or 3 frames turns the
    farmer in place, and one of 4 frames or more moves him."""
    for frames in (2, 3, 2, 3):
        if read_pose(client).facing == facing:
            return
        client.tap(facing_button(facing, controls), frames, settle=6)
    if read_pose(client).facing != facing:
        raise RouteError(f"couldn't turn to face {facing} ({FACINGS[facing]})")


def choose_facing(zone: Zone, pose: Pose) -> int:
    if zone.facing != FACING_ANY:
        return zone.facing
    cx, cz = zone.box.centre()
    dx, dz = cx - pose.x, cz - pose.z
    if abs(dx) > abs(dz):
        return 3 if dx > 0 else 1
    return 2 if dz > 0 else 0


def go_to_zone(client, area: Area, zone: Zone, tolerance: int, run: bool = True,
               facing: int | None = None, out=print) -> Area:
    """Walk to where X acts on an action zone, facing it, or into a walk-in zone.

    Returns the area the farmer is in afterward, which is a new one after an exit.
    """
    if not zone.is_action:
        x, z = zone.box.centre()
        need = zone.walk_in_facing
        if need is not None:
            # A door with a facing opens on X, from inside its box with that
            # facing: walk in along the facing, from just outside the box.
            box = zone.box
            back_x, back_z = {0: (x, box.z_max + 100), 1: (box.x_max + 100, z),
                              2: (x, box.z_min - 100), 3: (box.x_min - 100, z)}[need]
            out(f"walking to ({back_x}, {back_z}), outside zone {zone.index} ({zone.name})")
            walk_to(client, back_x, back_z, tolerance, run)
            run = False
        out(f"walking into zone {zone.index} ({zone.name}) at ({x}, {z})")
        status = walk_to(client, x, z, tolerance, run, watch=SCENE_ADDRESS, sidestep=False)
        cx, cz = zone.box.centre()
        jumped = abs(status.x - cx) + abs(status.z - cz) > JUMP + abs(cx - zone.box.x_min) + abs(
            cz - zone.box.z_min)
        if status.state != "changed" and not (zone.is_exit and jumped):
            # A closed door stops the farmer at the box's edge, and an open
            # doorway can stop him a moment before the next area loads. The game
            # also moves him to the next area's entry before the scene changes.
            if not zone.box.contains(status.x, status.z):
                raise RouteError(f"the walk into zone {zone.index} ended {status.state} "
                                 f"at ({status.x}, {status.z}), outside the zone")
            if need is not None:
                turn(client, need)
                client.tap("CROSS", 3)
            if not zone.is_exit:
                out(f"in zone {zone.index} at ({status.x}, {status.z})")
                return area
        new = wait_for_area(client, area.scene)
        pose = read_pose(client)
        out(f"entered scene {new.scene:#x}, at ({pose.x}, {pose.z})")
        return new

    pose = read_pose(client)
    if facing is None:
        facing = choose_facing(zone, pose)
    stand = zone.stand_box(facing)
    x, z = stand.centre()
    dx, dz = REACH_BY_FACING[facing]
    back_x, back_z = x - dx * APPROACH // abs(dx or dz), z - dz * APPROACH // abs(dx or dz)
    out(f"walking to zone {zone.index} ({zone.name}): from ({back_x}, {back_z}) to ({x}, {z}), "
        f"facing {facing} ({FACINGS[facing]})")
    first = walk_to(client, back_x, back_z, tolerance, run)
    if first.state not in ("reached", "blocked"):
        raise RouteError(f"the approach ended {first.state} at ({first.x}, {first.z})")
    last = walk_to(client, x, z, tolerance, False, sidestep=False)
    if not stand.contains(last.x, last.z):
        raise RouteError(f"the walk ended {last.state} at ({last.x}, {last.z}), outside "
                         f"X {stand.x_min}..{stand.x_max}, Z {stand.z_min}..{stand.z_max}")
    turn(client, facing)
    pose = read_pose(client)
    if not zone.acts_from(pose.x, pose.z, pose.facing):
        raise RouteError(f"at ({pose.x}, {pose.z}) facing {pose.facing}, X doesn't reach "
                         f"zone {zone.index}")
    out(f"at ({pose.x}, {pose.z}) facing {pose.facing}: X acts on zone {zone.index} ({zone.name})")
    return area


def check_area(route: dict, area: Area, out=print) -> None:
    place = [area.map, area.location]
    if route.get("place") and list(route["place"]) != place:
        raise RouteError(f"the route starts in place {route['place']}, and the farmer is in "
                         f"place {place}")
    if route.get("scene") is not None and route["scene"] != area.scene:
        out(f"warning: the route was recorded in scene {route['scene']:#x}, and this is scene "
            f"{area.scene:#x}, such as another season or house level")


def walk_route(client, route: dict, tolerance: int = DEFAULT_TOLERANCE, run: bool = True,
               out=print) -> None:
    area = read_area(client)
    check_area(route, area, out)
    for step in route["steps"]:
        out(f"step: {describe_step(step)}")
        if isinstance(step, list):
            status = walk_to(client, step[0], step[1], tolerance, run)
            out(f"  {status.state} at ({status.x}, {status.z}) after {status.frames} frames")
            # A waypoint is a point to pass: one blocked within a step of it will do.
            near = max(abs(status.x - step[0]), abs(status.z - step[1])) <= tolerance + STEP
            if status.state != "reached" and not (status.state == "blocked" and near):
                raise RouteError(f"the walk to ({step[0]}, {step[1]}) ended {status.state}")
        elif "zone" in step:
            zone = area.find(step["zone"])
            if step.get("kind") and zone.name != step["kind"]:
                raise RouteError(f"zone {zone.index} is {zone.name} here, not {step['kind']}")
            area = go_to_zone(client, area, zone, tolerance, run, step.get("facing"),
                              out=lambda text: out("  " + text))
        else:
            turn(client, step["face"])


# Recording.

def record(client, epsilon: float = 40, idle: float = 5.0, max_seconds: float = 900,
           poll: float = 1 / 30, out=print) -> dict:
    """Log the farmer's position while a person walks him, until he has stood
    still for `idle` seconds after moving, and return the route."""
    area = read_area(client)
    pose = read_pose(client)
    route = {"place": [area.map, area.location], "scene": area.scene,
             "start": [pose.x, pose.z], "steps": []}
    out(f"recording from ({pose.x}, {pose.z}) in scene {area.scene:#x}: walk now")
    path = [(pose.x, pose.z)]
    moved_at = None
    start = time.monotonic()

    def close_path():
        route["steps"] += [list(p) for p in split_diagonals(simplify(path, epsilon))[1:]]

    while time.monotonic() - start < max_seconds:
        time.sleep(poll)
        now = read_pose(client)
        last = path[-1]
        if abs(now.x - last[0]) + abs(now.z - last[1]) > JUMP:
            # The game moved the farmer to the next area's entry.
            exits = [zone for zone in area.zones if zone.is_exit]
            if not exits:
                raise RouteError(f"the farmer jumped from {last} to ({now.x}, {now.z}) "
                                 "without an exit zone in this area")
            exit_zone = min(exits, key=lambda zone: math.dist(zone.box.centre(), last))
            # The zone step walks into the box, and the game walks the farmer
            # through the doorway: keep the path up to where it entered the box.
            inside = [i for i, (x, z) in enumerate(path) if exit_zone.box.contains(x, z)]
            if inside and inside[0] > 0:
                del path[inside[0]:]
            close_path()
            route["steps"].append({"zone": exit_zone.index, "kind": exit_zone.name})
            out(f"exit zone {exit_zone.index}; waiting for the next area")
            area = wait_for_area(client, area.scene, settle=0)
            pose = read_pose(client)
            path = [(pose.x, pose.z)]
            moved_at = time.monotonic()
            out(f"scene {area.scene:#x}, from ({pose.x}, {pose.z})")
            continue
        if (now.x, now.z) != last:
            path.append((now.x, now.z))
            moved_at = time.monotonic()
        elif moved_at is not None and time.monotonic() - moved_at > idle:
            break
    close_path()
    final = read_pose(client)
    zone = area.zone_acting_from(final.x, final.z, final.facing)
    if zone is not None:
        if route["steps"] and isinstance(route["steps"][-1], list):
            route["steps"].pop()
        route["steps"].append({"zone": zone.index, "kind": zone.name, "facing": final.facing})
        out(f"ends where X acts on zone {zone.index} ({zone.name})")
    elif len(path) > 1:
        route["steps"].append({"face": final.facing})
    return route


# Walking to an animal.


@dataclass
class AnimalAddresses:
    x: int
    z: int
    place: int  # the record's place, 4 bytes: map and area


def animal_addresses(record: str) -> AnimalAddresses:
    """Find a record's position and place in RAM from the save image spec."""
    from retrosave.card_fields import FieldError, load_spec, ram_address

    spec = load_spec()
    try:
        leaves = {leaf.path[len(record) + 1:]: leaf for leaf in spec.leaves(spec.find(record))}
    except FieldError as error:
        raise RouteError(str(error)) from error
    names = ("actor.position.x", "actor.position.z", "actor.place.map")
    if not all(name in leaves for name in names):
        raise RouteError(f"{record} isn't a record with an actor's position and place")
    x, z, place = (leaves[name] for name in names)
    try:
        return AnimalAddresses(ram_address(x.offset, 4), ram_address(z.offset, 4),
                               ram_address(place.offset, 4))
    except FieldError as error:
        raise RouteError(str(error)) from error


def player_place_address() -> int:
    from retrosave.card_fields import load_spec, ram_address

    return ram_address(load_spec().find("player.place.map").offset, 4)


def describe_place(data: bytes) -> str:
    """A record's place: its map and area, 2 bytes each."""
    return "map {}, area {}".format(*struct.unpack("<HH", data))


def approach_point(animal: tuple[int, int], farmer: tuple[int, int],
                   reach: int = ANIMAL_REACH) -> tuple[int, int, int]:
    """Where to stand beside an animal, on the farmer's side, and the facing
    toward it: along X or Z, whichever the farmer is further along."""
    ax, az = animal
    dx, dz = farmer[0] - ax, farmer[1] - az
    if abs(dx) >= abs(dz):
        return (ax + reach, az, 1) if dx >= 0 else (ax - reach, az, 3)
    return (ax, az + reach, 0) if dz >= 0 else (ax, az - reach, 2)


def go_to_animal(client, where: AnimalAddresses, button: str = "CROSS",
                 reach: int = ANIMAL_REACH, tolerance: int = DEFAULT_TOLERANCE,
                 run: bool = True, tries: int = 6, out=print) -> Pose:
    """Stand beside an animal, face it, and press a button.

    The animal can walk off while the farmer walks to it, so read where it is
    again once he faces it, and walk again if it moved.
    """
    animal_place = client.read(where.place, 4)
    farmer_place = client.read(player_place_address(), 4)
    if animal_place != farmer_place:
        raise RouteError(f"the animal is in {describe_place(animal_place)}, "
                         f"the farmer in {describe_place(farmer_place)}")
    for attempt in range(1, tries + 1):
        animal = (client.read_i32(where.x), client.read_i32(where.z))
        pose = read_pose(client)
        x, z, facing = approach_point(animal, (pose.x, pose.z), reach)
        status = walk_to(client, x, z, tolerance, run)
        if status.state == "changed":
            raise RouteError("the area changed on the way to the animal")
        if status.state not in ("reached", "overshot"):
            out(f"try {attempt}: the walk ended {status.state} at X {status.x}, Z {status.z}")
            continue
        turn(client, facing)
        now = (client.read_i32(where.x), client.read_i32(where.z))
        if math.dist(animal, now) > ANIMAL_MOVED:
            out(f"try {attempt}: the animal walked from {animal} to {now}")
            continue
        client.tap(button, 10)
        pose = read_pose(client)
        out(f"pressed {button} at X {pose.x}, Z {pose.z}, facing {FACINGS[pose.facing]}, "
            f"beside the animal at X {now[0]}, Z {now[1]}")
        return pose
    raise RouteError(f"didn't reach the animal in {tries} tries")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="route",
        description="Record, store, and walk routes in Harvest Moon: Back to Nature, in PCSX-Redux.",
    )
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--file", type=Path, default=DEFAULT_FILE,
                        help=f"the routes file (default: {DEFAULT_FILE.as_posix()})")
    common.add_argument("--tolerance", type=int, default=DEFAULT_TOLERANCE,
                        help=f"how close counts as there (default: {DEFAULT_TOLERANCE})")
    common.add_argument("--port", type=int, default=REDUX_WEB_PORT,
                        help=f"the web server's port (default: {REDUX_WEB_PORT})")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("zones", parents=[common], help="list the current area's trigger zones")
    go = commands.add_parser("go", parents=[common], help="walk to a zone of the current area")
    go.add_argument("zone", help="the zone's index or kind, such as 1 or pick_menu")
    go.add_argument("--facing", type=parse_facing,
                    help="the facing for a zone that takes any facing")
    go.add_argument("--no-run", action="store_true", help="walk without running")
    rec = commands.add_parser("record", parents=[common], help="record a route a person walks")
    rec.add_argument("name")
    rec.add_argument("--idle", type=float, default=5.0,
                     help="stop after the farmer stands still this many seconds (default: 5)")
    rec.add_argument("--epsilon", type=float, default=40,
                     help="drop points within this many units of a straight leg (default: 40)")
    rec.add_argument("--note", help="a note to store with the route")
    walk = commands.add_parser("walk", parents=[common], help="walk a stored route")
    walk.add_argument("name")
    walk.add_argument("--no-run", action="store_true", help="walk without running")
    commands.add_parser("list", parents=[common], help="list the stored routes")
    animal = commands.add_parser("animal", parents=[common],
                                 help="walk to an animal, face it, and press X")
    animal.add_argument("record", help="the animal's record, such as animals.livestock[0]")
    animal.add_argument("--button", default="CROSS", help="the button to press (default: CROSS)")
    animal.add_argument("--reach", type=int, default=ANIMAL_REACH,
                        help=f"how far from the animal to stand (default: {ANIMAL_REACH})")
    animal.add_argument("--tries", type=int, default=6,
                        help="walks to try while the animal walks off (default: 6)")
    animal.add_argument("--no-run", action="store_true", help="walk without running")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    client = ReduxClient(port=args.port)
    try:
        if args.command == "list":
            for name, route in load_routes(args.file).items():
                steps = ", ".join(describe_step(step) for step in route["steps"])
                print(f"{name}: from {route.get('start')}: {steps}")
            return 0
        if args.command == "zones":
            print("\n".join(describe_area(read_area(client))))
            return 0
        if args.command == "go":
            area = read_area(client)
            go_to_zone(client, area, area.find(args.zone), args.tolerance, not args.no_run,
                       args.facing)
            return 0
        if args.command == "animal":
            go_to_animal(client, animal_addresses(args.record), args.button.upper(), args.reach,
                         args.tolerance, not args.no_run, args.tries)
            return 0
        if args.command == "record":
            route = record(client, args.epsilon, args.idle)
            if args.note:
                route["note"] = args.note
            save_route(args.file, args.name, route)
            print(f"saved {args.name} in {args.file.as_posix()}: "
                  + ", ".join(describe_step(step) for step in route["steps"]))
            return 0
        routes = load_routes(args.file)
        if args.name not in routes:
            print(f"error: no route {args.name} in {args.file.as_posix()}", file=sys.stderr)
            return 1
        walk_route(client, routes[args.name], args.tolerance, not args.no_run)
        print("done")
        return 0
    except (RouteError, KeyError) as error:
        print(f"error: {error.args[0] if error.args else error}", file=sys.stderr)
        return 2
    except (LinkError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
