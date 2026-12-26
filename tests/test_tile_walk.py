"""Tests for the walk over tiles, on a made-up map."""

from retrosave.tile_walk import DIRECTIONS, find_way, walk

MAP = """
.....#...
.###.#.#.
.#...#.#.
.#.###.#.
.#.....#.
""".strip().splitlines()


class Room:
    """A character on MAP, who loses the presses named in `lost`."""

    def __init__(self, at, lost=()):
        self.at, self.lost, self.holds = at, set(lost), 0

    def position(self):
        return self.at

    def hold(self, name, tiles):
        self.holds += 1
        if self.holds in self.lost:
            return
        for _ in range(tiles):
            x, y = self.at[0] + DIRECTIONS[name][0], self.at[1] + DIRECTIONS[name][1]
            if 0 <= y < len(MAP) and 0 <= x < len(MAP[0]) and MAP[y][x] == ".":
                self.at = x, y


def test_find_way_goes_around_walls():
    assert find_way((0, 0), [(2, 0)], {(1, 0)}) == ["DOWN", "RIGHT", "RIGHT", "UP"]
    assert find_way((0, 0), [(2, 0)], {(1, 0), (0, 1)}) is None
    assert find_way((3, 3), [(3, 3)], set()) == []


def test_walk_learns_the_walls():
    room, walls = Room((0, 4)), set()
    assert walk(room.position, room.hold, [(8, 4)], walls)
    assert room.at == (8, 4)
    assert all(MAP[y][x] == "#" for x, y in walls if y < len(MAP) and x < len(MAP[0]))


def test_a_lost_press_makes_no_wall():
    room, walls = Room((0, 0), lost=[1]), set()
    assert walk(room.position, room.hold, [(4, 0)], walls)
    assert walls == set()


def test_walk_stops_when_told_or_when_there_is_no_way():
    room = Room((0, 0))
    assert not walk(room.position, room.hold, [(4, 0)], set(), stop=lambda: True)
    assert room.at == (0, 0)
    assert not walk(room.position, room.hold, [(5, 0)], {(5, 0)})


def test_a_slide_around_a_corner_does_not_repeat_for_ever():
    """Whoever walks right into 3, 1 ends up at 2, 0, from where the way leads back."""
    at = [(2, 1)]

    def hold(name, tiles):
        for _ in range(tiles):
            after = at[0][0] + DIRECTIONS[name][0], at[0][1] + DIRECTIONS[name][1]
            at[0] = (at[0][0], 0) if after == (3, 1) else after

    walls = {(3, 0)}
    assert walk(lambda: at[0], hold, [(3, 2)], walls, moves=20)
    assert (3, 1) in walls
