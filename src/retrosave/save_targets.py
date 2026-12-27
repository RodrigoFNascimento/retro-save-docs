"""Turn the save bytes that you name into the RAM addresses where the game keeps them.

For Suikoden, a target is OFFSET or OFFSET:SIZE, a save offset and a number of
bytes, such as 0x2BC:0x38. For Harvest Moon: Back to Nature, it's a field as
card-fields names them, such as player.idle_frames, or @OFFSET:SIZE for bytes
of the save image.
"""

from __future__ import annotations

import re
from bisect import bisect_right
from dataclasses import dataclass

from retrosave.card_fields import GAME as HARVEST_MOON
from retrosave.card_fields import load_spec, ram_address
from retrosave.probe_save import GAMES as SAVE_COPIES

GAMES = (HARVEST_MOON, *sorted(SAVE_COPIES))
OFFSET = re.compile(r"(0x[0-9A-Fa-f]+|\d+)(?::(0x[0-9A-Fa-f]+|\d+))?")


class TargetError(ValueError):
    """The text names no bytes that the game keeps in RAM."""


@dataclass(frozen=True)
class Target:
    """Save bytes: a field's path, or a save offset, and where they are in RAM."""

    address: int
    size: int
    field: str | None = None
    offset: int = 0

    def label(self, address: int) -> str:
        """The name of the byte at a RAM address: its save offset, or its field."""
        inside = address - self.address
        if self.field is None:
            return f"{self.offset + inside:#x}"
        return f"{self.field}+{inside:#x}" if inside else self.field


def _copy_target(game: str, text: str) -> list[Target]:
    copy = SAVE_COPIES[game]
    match = OFFSET.fullmatch(text)
    if not match:
        raise TargetError(f"{text!r} isn't OFFSET or OFFSET:SIZE, such as 0x2BC:0x38")
    offset, size = int(match[1], 0), int(match[2] or "1", 0)
    if size < 1 or offset < copy.offset or offset + size > copy.offset + copy.size:
        raise TargetError(f"{text}: {game} keeps save offsets {copy.offset:#x} to "
                          f"{copy.offset + copy.size - 1:#x} in RAM")
    return [Target(copy.address + offset - copy.offset, size, None, offset)]


def find_targets(game: str, texts: list[str]) -> list[Target]:
    """The save bytes that the texts name, by RAM address."""
    if game in SAVE_COPIES:
        found = [target for text in texts for target in _copy_target(game, text)]
    else:
        spec = load_spec()
        leaves = [leaf for text in texts for leaf in spec.leaves(spec.find(text))]
        found = [Target(ram_address(leaf.offset, leaf.size), leaf.size, leaf.path) for leaf in leaves]
    return sorted(set(found), key=lambda target: (target.address, target.size))


def merge(targets: list[Target]) -> list[tuple[int, int]]:
    """The targets' addresses as (start, size), with neighbors joined."""
    ranges: list[list[int]] = []
    for target in sorted(targets, key=lambda target: target.address):
        end = target.address + target.size
        if ranges and target.address <= ranges[-1][1]:
            ranges[-1][1] = max(ranges[-1][1], end)
        else:
            ranges.append([target.address, end])
    return [(start, end - start) for start, end in ranges]


class Labels:
    """Names RAM addresses by the targets that hold them."""

    def __init__(self, targets: list[Target]) -> None:
        self.targets = sorted(targets, key=lambda target: target.address)
        self.starts = [target.address for target in self.targets]
        self.longest = max((target.size for target in targets), default=0)

    def find(self, address: int, width: int = 1) -> str | None:
        """The name of the first wanted byte of an access, or None if it reaches none."""
        for byte in range(address, address + width):
            at = bisect_right(self.starts, byte) - 1
            while at >= 0 and byte - self.starts[at] < self.longest:
                target = self.targets[at]
                if byte < target.address + target.size:
                    return target.label(byte)
                at -= 1
        return None
