"""Read the current area's trigger zones from Harvest Moon: Back to Nature's RAM.

When the farmer enters an area, the game copies the head of the area's file into
one block of RAM: the area's place and scene, fifty trigger zones, the bounds
of the camera, and the area's moving models. It holds no walls or furniture:
those are in the area's ground model. The layout follows the decompilation's
FarmModeScript type (see games/harvest-moon-back-to-nature/README.md); the
block's address was found in RAM, because the block points back at itself.

Two kinds of zone matter for a route:

- An action zone, with flag 0x4000, acts when you press X while a point 224
  units in front of the farmer lies inside its box, and, for most kinds, while
  the farmer has the zone's facing. stand_box() gives where to stand.
- A walk-in zone, without flags 0x4000, 0x2000, or 0x0008, acts when the
  farmer's own position enters its box. An exit zone holds where the farmer
  appears in the next area, and its kind is that area, such as 0x50 for the
  house. With flag 0x1000, the zone acts when you press X inside its box with
  the farmer facing the zone's facing, such as at a closed door.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass

# Harvest Moon: Back to Nature, SLUS_011.15.
AREA_ADDRESS = 0x8009F78C
X_ADDRESS = 0x80071B00
Z_ADDRESS = 0x80071B08
FACING_ADDRESS = 0x80071A38

AREA_SIZE = 0xBDC
HEAD_SIZE = 0x10
ZONE_SIZE = 0x2C
ZONE_COUNT = 50
CLAMP_OFFSET = 0x938
# The pointer to the current area's data, which always points at the block,
# follows the block and a copy of the previous area's head.
SELF_POINTER_OFFSET = AREA_SIZE + HEAD_SIZE
READ_SIZE = SELF_POINTER_OFFSET + 4

FLAG_MARKER = 0x0080
FLAG_TRIGGER = 0x0100
FLAG_FACING = 0x1000
FLAG_ACTIVE = 0x4000
FLAGS_NOT_WALK_IN = 0x0008 | 0x2000 | FLAG_ACTIVE
ID_EMPTY = 0xFFFF
FACING_ANY = 999

# Facing values: 0 down (Z falls), 1 left (X falls), 2 up (Z rises), 3 right (X rises).
FACINGS = ("DOWN", "LEFT", "UP", "RIGHT")
# How far in front of the farmer the game looks for an action zone, by facing.
REACH = 224
REACH_BY_FACING = ((0, -REACH), (-REACH, 0), (0, REACH), (REACH, 0))

# Zone kinds, named after the decompilation's names for them.
ZONE_KINDS = {
    1: "options", 2: "pick_menu", 3: "message_machine", 4: "storage_7", 5: "cooking_menu",
    6: "pending_op", 8: "calendar", 9: "fodder_store", 10: "fish_food_store",
    13: "lumber_stock", 14: "egg_box", 15: "wool_box", 16: "value_menu", 18: "lumber_spot",
    20: "request_box", 21: "fee_desk", 22: "storage_6", 23: "storage_4",
    24: "cooking_records", 26: "chicken_feed_store", 30: "marriage_menu", 31: "day_tier_menu",
    32: "item_check", 33: "milk_box", 34: "shipping_box", 35: "ending_track", 36: "delivery",
    37: "shop_counter", 38: "egg_target", 39: "event_trigger", 40: "coop_feed_bin",
    41: "barn_feed_bin", 44: "gift_target", 45: "pond", 47: "honey", 48: "treasure",
}


def kind_name(kind: int) -> str:
    return ZONE_KINDS.get(kind, f"kind_{kind}")


@dataclass(frozen=True)
class Box:
    """An open box on the X/Z plane: a point is inside when it's strictly between the edges."""

    x_min: int
    z_min: int
    x_max: int
    z_max: int

    def contains(self, x: int, z: int) -> bool:
        return self.x_min < x < self.x_max and self.z_min < z < self.z_max

    def centre(self) -> tuple[int, int]:
        return (self.x_min + self.x_max) // 2, (self.z_min + self.z_max) // 2

    def is_empty(self) -> bool:
        return self.x_min >= self.x_max or self.z_min >= self.z_max

    def shifted(self, dx: int, dz: int) -> Box:
        return Box(self.x_min + dx, self.z_min + dz, self.x_max + dx, self.z_max + dz)


@dataclass(frozen=True)
class Zone:
    index: int
    flags: int
    kind: int
    facing: int
    event: int
    box: Box
    entry: tuple[int, int, int]

    @property
    def name(self) -> str:
        if self.is_exit:
            return f"exit_{self.kind:#x}"
        if self.is_walk_in and self.flags & FLAG_TRIGGER:
            return "trigger"
        if self.is_walk_in and self.flags & FLAG_MARKER:
            return "marker"
        return kind_name(self.kind)

    @property
    def walk_in_facing(self) -> int | None:
        """The facing that a walk-in zone needs, or None."""
        if self.is_walk_in and self.flags & FLAG_FACING and self.facing in range(4):
            return self.facing
        return None

    @property
    def is_action(self) -> bool:
        return bool(self.flags & FLAG_ACTIVE)

    @property
    def is_walk_in(self) -> bool:
        return not self.flags & FLAGS_NOT_WALK_IN

    @property
    def is_exit(self) -> bool:
        return self.is_walk_in and self.entry != (0, 0, 0)

    def stand_box(self, facing: int | None = None) -> Box:
        """Where the farmer must stand, facing `facing`, for the zone to act on X.

        A walk-in zone acts where the farmer stands, so its own box is returned.
        """
        if not self.is_action:
            return self.box
        if facing is None:
            facing = self.facing
        if facing not in range(4):
            raise ValueError(f"zone {self.index} takes any facing: pass one of 0 to 3")
        dx, dz = REACH_BY_FACING[facing]
        return self.box.shifted(-dx, -dz)

    def acts_from(self, x: int, z: int, facing: int) -> bool:
        """Whether pressing X at this position and facing reaches the zone."""
        if not self.is_action:
            return self.box.contains(x, z)
        if self.facing != FACING_ANY and self.facing != facing:
            return False
        dx, dz = REACH_BY_FACING[facing]
        return self.box.contains(x + dx, z + dz)


@dataclass(frozen=True)
class Area:
    address: int
    map: int
    location: int
    scene: int
    flags: int
    zones: tuple[Zone, ...]
    # The bounds that the game clamps the camera's scroll centre to, as the
    # decompilation's two values, first and second, each a (min, max) pair.
    camera_first: tuple[int, int]
    camera_second: tuple[int, int]

    def find(self, key: str | int) -> Zone:
        """Find a zone by index or by kind name, such as 1 or pick_menu."""
        if isinstance(key, int) or str(key).isdigit():
            index = int(key)
            for zone in self.zones:
                if zone.index == index:
                    return zone
            raise KeyError(f"no zone {index} in this area")
        matches = [zone for zone in self.zones if zone.name == key]
        if not matches:
            raise KeyError(f"no {key} zone in this area")
        if len(matches) > 1:
            listed = ", ".join(str(zone.index) for zone in matches)
            raise KeyError(f"{len(matches)} {key} zones in this area ({listed}): give an index")
        return matches[0]

    def zone_acting_from(self, x: int, z: int, facing: int) -> Zone | None:
        for zone in self.zones:
            if zone.is_action and zone.acts_from(x, z, facing):
                return zone
        return None

    def walk_in_zone_at(self, x: int, z: int) -> Zone | None:
        for zone in self.zones:
            if zone.is_walk_in and zone.box.contains(x, z):
                return zone
        return None


def parse_area(block: bytes, address: int = AREA_ADDRESS, check_pointer: bool = True) -> Area:
    """Parse the area block, read from RAM at `address`.

    With check_pointer, the block must be followed by the game's pointer back to
    it, which shows that the address holds the block.
    """
    if len(block) < (READ_SIZE if check_pointer else AREA_SIZE):
        raise ValueError(f"the area block needs {READ_SIZE:#x} bytes, got {len(block):#x}")
    if check_pointer:
        pointer = struct.unpack_from("<I", block, SELF_POINTER_OFFSET)[0]
        if pointer != address:
            raise ValueError(f"no area block at {address:#010x}: the pointer after it holds "
                             f"{pointer:#010x}; is the game in an area?")
    map_, location, scene, flags = struct.unpack_from("<hhiH", block, 0)
    zones = []
    for index in range(ZONE_COUNT):
        offset = HEAD_SIZE + index * ZONE_SIZE
        zone_flags, kind, _param, _story, facing, event, _model = struct.unpack_from(
            "<HHhHhhh", block, offset)
        x_min, _, z_min = struct.unpack_from("<3h", block, offset + 0x0E)
        x_max, _, z_max = struct.unpack_from("<3h", block, offset + 0x14)
        entry = struct.unpack_from("<3h", block, offset + 0x26)
        box = Box(x_min, z_min, x_max, z_max)
        if kind == ID_EMPTY or box.is_empty():
            continue
        zones.append(Zone(index, zone_flags, kind, facing, event, box, entry))
    low = struct.unpack_from("<3h", block, CLAMP_OFFSET)
    high = struct.unpack_from("<3h", block, CLAMP_OFFSET + 8)
    return Area(address, map_, location, scene, flags, tuple(zones),
                camera_first=(low[0], high[0]), camera_second=(high[2], low[2]))


def read_area(client, address: int = AREA_ADDRESS) -> Area:
    """Read and parse the area block from a running game, through a ReduxClient."""
    return parse_area(client.read(address, READ_SIZE), address)


def describe_zone(zone: Zone) -> str:
    box = zone.box
    text = (f"{zone.index:2}  {zone.name:<18} flags {zone.flags:#06x}  "
            f"X {box.x_min}..{box.x_max}  Z {box.z_min}..{box.z_max}")
    if zone.is_action:
        if zone.facing not in range(4):
            return text + f"  press X, facing value {zone.facing}"
        stand = zone.stand_box()
        x, z = stand.centre()
        return (text + f"  press X facing {zone.facing} ({FACINGS[zone.facing]}) from "
                f"X {stand.x_min}..{stand.x_max}, Z {stand.z_min}..{stand.z_max}, such as ({x}, {z})")
    if zone.is_walk_in:
        text += "  walk in"
        if zone.walk_in_facing is not None:
            text += f" and press X facing {zone.facing} ({FACINGS[zone.facing]})"
        if zone.is_exit:
            x, _, z = zone.entry
            text += f": exit to area {zone.kind:#x}, at ({x}, {z})"
        return text
    return text + "  inactive"


def describe_area(area: Area) -> list[str]:
    lines = [f"area block at {area.address:#010x}: map {area.map}, location {area.location}, "
             f"scene {area.scene:#x}, flags {area.flags:#06x}",
             f"camera clamp: first {area.camera_first[0]}..{area.camera_first[1]}, "
             f"second {area.camera_second[0]}..{area.camera_second[1]}"]
    lines += [describe_zone(zone) for zone in area.zones]
    return lines
