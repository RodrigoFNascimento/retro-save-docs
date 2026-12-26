"""Walk a character on a grid of tiles whose walls aren't known.

`walk` plans the shortest way as if every tile not yet known were free, holds
the pad along it, and reads the position back. A tile that the character
doesn't enter is remembered as a wall, and the way is planned again. It needs
only two functions, one that reads the position and one that holds a direction
for a number of tiles, so that it works for any game that moves by tiles.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable

Tile = tuple[int, int]

# Y grows downward, as on the screen.
DIRECTIONS: dict[str, Tile] = {"UP": (0, -1), "RIGHT": (1, 0), "DOWN": (0, 1), "LEFT": (-1, 0)}
SIZE = 256
LONGEST = 6
# How many moves to make one tile at a time after a slide.
CAREFUL = 8


def find_way(start: Tile, goals: Iterable[Tile], walls: set[Tile], size: int = SIZE) -> list[str] | None:
    """The directions of a shortest way from start to one of the goals, or None."""
    goals = set(goals) - walls
    came: dict[Tile, tuple[Tile, str] | None] = {start: None}
    queue = deque([start])
    while queue:
        tile = queue.popleft()
        if tile in goals:
            way = []
            while (step := came[tile]) is not None:
                tile, name = step
                way.append(name)
            return way[::-1]
        for name, (dx, dy) in DIRECTIONS.items():
            after = tile[0] + dx, tile[1] + dy
            if after not in came and after not in walls and 0 <= min(after) and max(after) < size:
                came[after] = tile, name
                queue.append(after)
    return None


def walk(position: Callable[[], Tile], hold: Callable[[str, int], None], goals: Iterable[Tile],
         walls: set[Tile], stop: Callable[[], bool] = lambda: False, moves: int = 100) -> bool:
    """Walk to one of the goals, and add the walls found on the way to `walls`.

    `hold` takes a direction and how many tiles to hold it for, and returns when
    the character stands still. `stop` ends the walk, such as when an event
    starts. Returns whether the character stands on a goal.
    """
    goals = set(goals)
    misses: dict[Tile, int] = {}
    careful = 0
    for _ in range(moves):
        here = position()
        if here in goals:
            return True
        if stop():
            return False
        way = find_way(here, goals, walls)
        if way is None:
            return False
        length = 1
        while length < min(len(way), LONGEST) and way[length] == way[0] and not careful:
            length += 1
        careful = max(careful - 1, 0)
        hold(way[0], length)
        now = position()
        dx, dy = DIRECTIONS[way[0]]
        if now == (here[0] + length * dx, here[1] + length * dy):
            continue
        gone = (now[0] - here[0]) * dx + (now[1] - here[1]) * dy
        if now != (here[0] + gone * dx, here[1] + gone * dy):
            # The game slid the character around a corner. Only one tile at a time
            # tells which tile it kept them from.
            careful, gone = CAREFUL, 0
            if length > 1:
                continue
        if 0 <= gone < length:
            # The first press after a turn can be lost, so a tile needs two misses.
            ahead = here[0] + (gone + 1) * dx, here[1] + (gone + 1) * dy
            misses[ahead] = misses.get(ahead, 0) + 1
            if misses[ahead] > 1:
                walls.add(ahead)
    return position() in goals
