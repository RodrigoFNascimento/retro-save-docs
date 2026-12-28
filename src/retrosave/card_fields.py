"""Edit a save's fields by name on a memory card copy, and show fields from a card or from RAM.

Usage:
    card-fields edit BASE OUT [--diary N] [--from-diary N] [--force]
                    [--set FIELD=VALUE] [--or FIELD=MASK] [--clear FIELD=MASK]
    card-fields show (CARD [--diary N] | ram [--port PORT] [--release R]) FIELD...

A FIELD is a path in the game's save image spec, such as
animals.chickens[1].actor.flags, or @OFFSET:SIZE for raw bytes of the save
image, such as @0x1F24:2. `edit` copies the card BASE, takes the save image
of diary --from-diary (by default --diary), applies the edits in order, puts
the image into diary --diary, recomputes the checksums, and writes OUT. A
VALUE is a number, such as 220, -3800, or 0x15B, which fills the field
little-endian, or x: and hex bytes, such as x:5aa5. --or sets the mask's
bits, and --clear clears them.

`show` prints each field, and every field inside a field of a user type, with
its image offset. From RAM, it reads the field where the game keeps it while
it runs, from the save image's region table, or for the villager records, from
the live records that the save code builds them from.

BASE and CARD are .mcd files, or the names of cards in the game's local
edited or cards folder; OUT is a .mcd file, or a name for the edited folder.
Only Harvest Moon: Back to Nature is supported for now: the North American
release, SLUS-01115, and the Japanese one, SLPS-02489. On a card, the save's
filename tells them apart. RAM doesn't, so give --release for a Japanese
game: japan for its original edition, or japan-rev1.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

from retrosave.emulator_link import LinkError, ReduxClient
from retrosave.load_card import LOCAL, ROOT, LoadError, find_card
from retrosave.psx_memcard import BLOCK_SIZE, CardError, read_card
from retrosave.spec_coverage import PRIMITIVE, Layout, SpecError

GAME = "harvest-moon-back-to-nature"
SPEC = ROOT / "games" / GAME / "hmbtn_save_image.ksy"
JAPANESE_SPEC = SPEC.with_name("hmbtn_save_jp_image.ksy")
SAVE_SIZE = 0x8000
CHUNK = 128
FIRST_DATA_CHUNK = 5
IMAGE_START = FIRST_DATA_CHUNK * CHUNK  # save offset 0x280
COMBINED_CHECKSUM = 0x238  # in the North American release
RECORD = (0x200, 0x27F)  # the slot record and its checksum byte
# Each region of the save image that the game copies from RAM: image offset,
# RAM address, size. From save-layout.md's region table (E023).
RAM_REGIONS = (
    (0x0000, 0x800742EC, 0x1F34),
    (0x213C, 0x8004FD6C, 0xF0),
    (0x222C, 0x8004FF4C, 0x30),
    (0x225C, 0x8006C838, 0x18),
    (0x2274, 0x8006C858, 0x18),
    (0x228C, 0x8006C870, 0x94),
    (0x2320, 0x80070CC0, 0xD40),
    (0x3060, 0x80071A00, 0x3FC),
    (0x345C, 0x80071DFC, 0x2328),
    (0x5784, 0x80074124, 0x188),
    (0x590C, 0x800742AC, 0x40),
    (0x594C, 0x8007A5C4, 0x74),
    (0x59C0, 0x8007A638, 0x6C8),
    (0x6088, 0x8007AD00, 0x4C),
    (0x6200, 0x8007AE78, 0x108),
    (0x6308, 0x8007AF80, 0x24),
    (0x632C, 0x8007AFA4, 0x34),
    (0x6360, 0x8007AFD8, 0x18),
)
# The save code builds each 14-byte villager record from six fields of the
# villager's live record: offset in the save's record, size, offset in the live
# record. From the decompilation's villager.h; E073 used the friendship, the
# affection, and the flags in the running game.
VILLAGER_COUNT = 37
VILLAGER_SIZE = 14
LIVE_VILLAGERS = 0x80076220
LIVE_VILLAGER_SIZE = 0x1D4
VILLAGER_FIELDS = (
    (0, 4, 0x24),  # birthday
    (4, 2, 0x02),  # friendship
    (6, 2, 0x04),  # affection
    (8, 2, 0x1E),  # flags
    (10, 2, 0x20),  # place_flags
    (12, 2, 0x22),  # step
)
RAM_BASE = 0x80000000


@dataclass(frozen=True)
class Release:
    """What differs between the releases' saves, and where each keeps them in RAM."""

    file: str  # the save's filename, without the diary's number
    spec: Path
    combined_checksum: int  # save offset
    villagers: int  # image offset
    live_villagers: int
    ram_regions: tuple[tuple[int, int, int], ...]


# The Japanese Rev 1's regions, from E075. The records of runs 16 and 18 are
# at the addresses that the runs table held in RAM.
JAPAN_REV1_REGIONS = (
    (0x0000, 0x80075424, 0x1E90),
    (0x2098, 0x80051C9C, 0xF0),
    (0x2188, 0x80051E7C, 0x30),
    (0x21B8, 0x8006D978, 0x18),
    (0x21D0, 0x8006D998, 0x18),
    (0x21E8, 0x8006D9B0, 0x94),
    (0x227C, 0x80071E00, 0xD3C),
    (0x2FB8, 0x80072B3C, 0x3F8),
    (0x33B0, 0x80072F34, 0x2328),
    (0x56D8, 0x8007525C, 0x188),
    (0x5860, 0x800753E4, 0x40),
    (0x58A0, 0x8007B658, 0x74),
    (0x5914, 0x8007B6CC, 0x6AC),
    (0x5FC0, 0x8007BD78, 0x4C),
    (0x6138, 0x8007BEF0, 0x108),
    (0x6240, 0x8007BFF8, 0x24),
    (0x6264, 0x8007C01C, 0x30),
    (0x6294, 0x8007C04C, 0x18),
)
JAPAN_SHIFT = 0xDB0  # how much lower the original edition keeps the game's state
JAPAN_RUNS = {0x2098: 0x80052204, 0x2188: 0x800523E4}  # its runs aren't part of the state
RELEASES = {
    "north-america": Release("BASLUS-01115-FARM", SPEC, COMBINED_CHECKSUM, 0x1F34, LIVE_VILLAGERS, RAM_REGIONS),
    "japan": Release(
        "BISLPS-02489-FARM", JAPANESE_SPEC, 0x230, 0x1E90, 0x800772B4 - JAPAN_SHIFT,
        tuple((start, JAPAN_RUNS.get(start, address - JAPAN_SHIFT), size)
              for start, address, size in JAPAN_REV1_REGIONS)),
    "japan-rev1": Release(
        "BISLPS-02489-FARM", JAPANESE_SPEC, 0x230, 0x1E90, 0x800772B4, JAPAN_REV1_REGIONS),
}
NORTH_AMERICA = RELEASES["north-america"]


class FieldError(Exception):
    """A field path, value, or card that the script can't use."""


def diary_file(diary: int, release: Release = NORTH_AMERICA) -> str:
    if not 1 <= diary <= 3:
        raise FieldError(f"no diary {diary}: give 1 to 3")
    return f"{release.file}{diary - 1}"


def card_release(card_bytes: bytes, diary: int) -> Release:
    """The release that made a card's diary, by its filename.

    Both Japanese revisions use one filename and one layout, so either stands
    for both on a card.
    """
    try:
        names = {save.filename for save in read_card(card_bytes).saves}
    except CardError as error:
        raise FieldError(str(error)) from error
    found = {release.file: release for release in RELEASES.values()
             if diary_file(diary, release) in names}
    if len(found) > 1:
        raise FieldError(f"the card holds diary {diary} of more than one release")
    return next(iter(found.values()), NORTH_AMERICA)


def save_offset(image_offset: int) -> int:
    """The save offset of an image offset: 127 data bytes in each 128-byte chunk from chunk 5."""
    return IMAGE_START + CHUNK * (image_offset // (CHUNK - 1)) + image_offset % (CHUNK - 1)


def image_size() -> int:
    return (SAVE_SIZE - IMAGE_START) // CHUNK * (CHUNK - 1)


def fix_checksums(save: bytearray, release: Release = NORTH_AMERICA) -> None:
    """Recompute the chunk checksums, the combined checksum, then the slot record's checksum."""
    combined = 0
    for chunk in range(FIRST_DATA_CHUNK, SAVE_SIZE // CHUNK):
        start = chunk * CHUNK
        value = 0
        for byte in save[start:start + CHUNK - 1]:
            value ^= byte
        save[start + CHUNK - 1] = value
        combined ^= value
    save[release.combined_checksum] = combined
    value = 0
    for byte in save[RECORD[0]:RECORD[1]]:
        value ^= byte
    save[RECORD[1]] = value


def checksums_ok(save: bytes, release: Release = NORTH_AMERICA) -> bool:
    copy = bytearray(save)
    fix_checksums(copy, release)
    return copy == save


def ram_address(image_offset: int, size: int, release: Release = NORTH_AMERICA) -> int:
    for start, address, length in release.ram_regions:
        if start <= image_offset and image_offset + size <= start + length:
            return address + image_offset - start
    index, inside = divmod(image_offset - release.villagers, VILLAGER_SIZE)
    if 0 <= index < VILLAGER_COUNT:
        for start, length, live in VILLAGER_FIELDS:
            if start <= inside and inside + size <= start + length:
                return release.live_villagers + LIVE_VILLAGER_SIZE * index + live + inside - start
    raise FieldError(f"image offset {image_offset:#x} isn't in a region that the game copies "
                     "from RAM, or the bytes span two regions or two fields of a villager")


# Fields.

@dataclass(frozen=True)
class Field:
    path: str
    offset: int  # image offset
    size: int
    kind: str | None  # a primitive type such as u2 or s4, a user type, or None for bytes
    count: int = 1  # the elements of a repeated field without an index

    @property
    def primitive(self) -> bool:
        return self.kind is not None and bool(PRIMITIVE.match(self.kind))


PART = re.compile(r"([A-Za-z_]\w*)(?:\[(\d+)\])?")
RAW = re.compile(r"^@(0x[0-9A-Fa-f]+|\d+):(\d+|0x[0-9A-Fa-f]+)$")


class Spec:
    """Finds fields of a spec by path."""

    def __init__(self, text: str) -> None:
        spec = yaml.safe_load(text)
        self.layout = Layout(spec)
        self.root = {"seq": spec.get("seq") or [], "instances": spec.get("instances")}
        self.size = self.layout.type_size(self.root, "root")

    def _members(self, typedef: dict, start: int, size: int, where: str):
        """Each seq field and instance of a type: (id, attr, offset, element size, count)."""
        offset = start
        for attr in typedef.get("seq") or []:
            name = str(attr.get("id"))
            if attr.get("size-eos"):
                count, element = 1, start + size - offset
            else:
                count = self.layout.repeat(attr, f"{where}{name}")
                element = self.layout.element_size(attr, f"{where}{name}")
            yield name, attr, offset, element, count
            offset += element * count
        for name, attr in (typedef.get("instances") or {}).items():
            if "value" in attr:
                continue
            count = self.layout.repeat(attr, f"{where}{name}")
            element = self.layout.element_size(attr, f"{where}{name}")
            yield name, attr, start + attr["pos"], element, count

    def find(self, path: str) -> Field:
        raw = RAW.match(path)
        if raw:
            offset, size = int(raw.group(1), 0), int(raw.group(2), 0)
            if size <= 0 or offset + size > self.size:
                raise FieldError(f"{path}: past the save image's {self.size:#x} bytes")
            return Field(path, offset, size, None)
        parts = path.split(".")
        typedef, start, size, where = self.root, 0, self.size, ""
        found = None
        for number, part in enumerate(parts):
            match = PART.fullmatch(part)
            if not match:
                raise FieldError(f"{path}: {part!r} isn't a field name, with or without [index]")
            name, index = match.group(1), match.group(2)
            if typedef is None:
                raise FieldError(f"{path}: {where.rstrip('.')} has no fields inside it")
            for member, attr, offset, element, count in self._members(typedef, start, size, where):
                if member == name:
                    break
            else:
                raise FieldError(f"{path}: no field {name!r} in {where.rstrip('.') or 'the save image'}")
            kind = attr.get("type")
            kind = None if kind is None else str(kind)
            if index is not None:
                if count == 1:
                    raise FieldError(f"{path}: {name} isn't repeated, so it takes no index")
                if int(index) >= count:
                    raise FieldError(f"{path}: {name} has {count} elements, 0 to {count - 1}")
                offset, count = offset + int(index) * element, 1
            elif count > 1 and number < len(parts) - 1:
                raise FieldError(f"{path}: {name} has {count} elements: give an index, such as {name}[0]")
            found = Field(path, offset, element * count, kind, count)
            where += part + "."
            if kind is not None and not PRIMITIVE.match(kind):
                typedef, start, size = self.layout.lookup(kind, path), offset, element
            else:
                typedef = None
        return found

    def leaves(self, field: Field) -> list[Field]:
        """The field itself, or every primitive or bytes field inside it."""
        if field.kind is None or field.primitive:
            return [field]
        element = field.size // field.count
        result = []
        for i in range(field.count):
            prefix = f"{field.path}[{i}]" if field.count > 1 else field.path
            typedef = self.layout.lookup(field.kind, prefix)
            for name, attr, offset, size, count in self._members(
                    typedef, field.offset + i * element, element, prefix + "."):
                kind = attr.get("type")
                child = Field(f"{prefix}.{name}", offset, size * count, None if kind is None else str(kind), count)
                result += self.leaves(child)
        return result


def load_spec(path: Path = SPEC) -> Spec:
    try:
        return Spec(path.read_text(encoding="utf-8"))
    except (OSError, SpecError, yaml.YAMLError) as error:
        raise FieldError(f"can't read the spec {path}: {error}") from error


def format_value(field: Field, data: bytes) -> str:
    if field.primitive:
        size = int(re.sub(r"\D", "", field.kind))
        if field.kind.startswith("f"):
            return data.hex()
        signed = field.kind.startswith("s")
        values = [int.from_bytes(data[i:i + size], "big" if field.kind.endswith("be") else "little",
                                 signed=signed) for i in range(0, len(data), size)]
        text = ", ".join(f"{v} ({v & ((1 << 8 * size) - 1):#x})" for v in values)
        return text if field.count == 1 else f"[{text}]"
    if len(data) <= 4:
        return f"{data.hex()} ({int.from_bytes(data, 'little')})"
    return data.hex()


# Images in cards.

def read_image(save: bytes) -> bytes:
    return bytes(save[save_offset(i)] for i in range(image_size()))


def get_image(save: bytes, offset: int, size: int) -> bytes:
    return bytes(save[save_offset(offset + k)] for k in range(size))


def put_image(save: bytearray, offset: int, data: bytes) -> None:
    # Byte by byte: a field can straddle a chunk's checksum byte.
    for k, byte in enumerate(data):
        save[save_offset(offset + k)] = byte


def diary_blocks(card_bytes: bytes, diary: int, release: Release = NORTH_AMERICA) -> list[int]:
    try:
        card = read_card(card_bytes)
        save = card.find_save(diary_file(diary, release))
    except CardError as error:
        raise FieldError(f"diary {diary}: {error}") from error
    if len(save.blocks) * BLOCK_SIZE != SAVE_SIZE:
        raise FieldError(f"diary {diary} has {len(save.blocks)} blocks, not 4")
    return save.blocks


def diary_save(card_bytes: bytes, diary: int, release: Release = NORTH_AMERICA) -> bytearray:
    return bytearray(b"".join(card_bytes[b * BLOCK_SIZE:(b + 1) * BLOCK_SIZE]
                              for b in diary_blocks(card_bytes, diary, release)))


def parse_number(text: str, what: str) -> int:
    try:
        return int(text, 0)
    except ValueError as error:
        raise FieldError(f"{what}: {text!r} isn't a number such as 12, -3800, or 0x15B") from error


def encode(field: Field, value: str) -> bytes:
    if value.lower().startswith("x:"):
        try:
            data = bytes.fromhex(value[2:])
        except ValueError as error:
            raise FieldError(f"{field.path}: {value!r} isn't hex bytes") from error
        if len(data) != field.size:
            raise FieldError(f"{field.path}: {len(data)} bytes given for a {field.size}-byte field")
        return data
    number = parse_number(value, field.path)
    if field.count > 1 or field.size > 8 or (field.kind is not None and not field.primitive):
        raise FieldError(f"{field.path}: give x: and its {field.size} bytes, not a number")
    try:
        return number.to_bytes(field.size, "little", signed=number < 0)
    except OverflowError as error:
        raise FieldError(f"{field.path}: {number} doesn't fit in {field.size} bytes") from error


@dataclass(frozen=True)
class Edit:
    op: str  # "set", "or", or "clear"
    path: str
    value: str


def apply(spec: Spec, save: bytearray, edit: Edit) -> tuple[Field, bytes, bytes]:
    field = spec.find(edit.path)
    if field.kind is not None and not field.primitive and edit.op != "set":
        raise FieldError(f"{edit.path}: --{edit.op} needs a number field, not a {field.kind}")
    old = get_image(save, field.offset, field.size)
    if edit.op == "set":
        new = encode(field, edit.value)
    else:
        if field.size > 8:
            raise FieldError(f"{edit.path}: --{edit.op} needs a field of 8 bytes or fewer")
        mask = parse_number(edit.value, edit.path)
        value = int.from_bytes(old, "little")
        value = value | mask if edit.op == "or" else value & ~mask
        new = (value & ((1 << 8 * field.size) - 1)).to_bytes(field.size, "little")
    put_image(save, field.offset, new)
    return field, old, new


def edit_card(spec: Spec, base: bytes, diary: int, source: int, edits: list[Edit],
              out=print, release: Release = NORTH_AMERICA) -> bytes:
    card = bytearray(base)
    save = diary_save(base, source, release)
    if not checksums_ok(save, release):
        out(f"warning: diary {source}'s checksums don't match its bytes; the edit recomputes them")
    for edit in edits:
        field, old, new = apply(spec, save, edit)
        out(f"{field.path}: image {field.offset:#06x}, save {save_offset(field.offset):#06x}, "
            f"{old.hex()} -> {new.hex()}")
    fix_checksums(save, release)
    for i, block in enumerate(diary_blocks(base, diary, release)):
        card[block * BLOCK_SIZE:(block + 1) * BLOCK_SIZE] = save[i * BLOCK_SIZE:(i + 1) * BLOCK_SIZE]
    return bytes(card)


def show(spec: Spec, paths: list[str], read, out=print) -> None:
    """Print each field, read with read(offset, size)."""
    for path in paths:
        for field in spec.leaves(spec.find(path)):
            out(f"{field.path} @{field.offset:#06x}: {format_value(field, read(field.offset, field.size))}")


def ram_reader(client: ReduxClient, release: Release = NORTH_AMERICA):
    ram = client.read_ram()

    def read(offset: int, size: int) -> bytes:
        address = ram_address(offset, size, release) - RAM_BASE
        return ram[address:address + size]
    return read


# Command line.

def out_path(name: str, force: bool) -> Path:
    path = Path(name)
    if path.suffix.lower() != ".mcd":
        path = LOCAL / "games" / GAME / "edited" / f"{name}.mcd"
    if path.exists() and not force:
        raise FieldError(f"{path} exists: give --force to replace it")
    return path


class _EditAction(argparse.Action):
    def __call__(self, parser, namespace, value, option_string=None):
        if "=" not in value:
            parser.error(f"{option_string} takes FIELD=VALUE, not {value!r}")
        path, number = value.split("=", 1)
        namespace.edits = (namespace.edits or []) + [Edit(option_string.lstrip("-"), path, number)]


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Edit a save's fields by name on a memory card copy, and show fields from a card or RAM."
    )
    actions = parser.add_subparsers(dest="action", required=True)
    edit = actions.add_parser("edit", help="write an edited copy of a card")
    edit.add_argument("base", help="the card to start from")
    edit.add_argument("out", help="the edited card: a .mcd file, or a name for the edited folder")
    edit.add_argument("--diary", type=int, default=1, help="the diary to write, 1 to 3; 1 by default")
    edit.add_argument("--from-diary", type=int, help="the diary to start from; --diary by default")
    for option in ("--set", "--or", "--clear"):
        edit.add_argument(option, action=_EditAction, dest="edits", metavar="FIELD=VALUE")
    edit.add_argument("--force", action="store_true", help="replace OUT if it exists")
    view = actions.add_parser("show", help="print fields from a card's diary or from RAM")
    view.add_argument("source", help='a card, or "ram" for the running game')
    view.add_argument("fields", nargs="+", metavar="FIELD")
    view.add_argument("--diary", type=int, default=1)
    view.add_argument("--port", type=int, default=8080)
    view.add_argument("--release", choices=RELEASES, default="north-america",
                      help="the running game, for ram; north-america by default")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.action == "edit":
            if not args.edits:
                raise FieldError("give at least one --set, --or, or --clear")
            base = find_card(args.base, GAME).read_bytes()
            source = args.from_diary or args.diary
            release = card_release(base, source)
            target = out_path(args.out, args.force)
            card = edit_card(load_spec(release.spec), base, args.diary, source, args.edits, release=release)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(card)
            print(f"wrote {target}")
        elif args.source == "ram":
            release = RELEASES[args.release]
            show(load_spec(release.spec), args.fields, ram_reader(ReduxClient(port=args.port), release))
        else:
            card = find_card(args.source, GAME).read_bytes()
            release = card_release(card, args.diary)
            save = diary_save(card, args.diary, release)
            show(load_spec(release.spec), args.fields, lambda offset, size: get_image(save, offset, size))
    except (FieldError, LoadError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except (LinkError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
