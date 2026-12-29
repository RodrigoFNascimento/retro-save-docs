"""Tests for tracing addresses through machine code, on small synthetic programs."""

from __future__ import annotations

import struct

import pytest
from test_identify_disc import _record

from retrosave import find_code
from retrosave.emulator_link import RAM_SIZE
from retrosave.find_code import disc_programs, find_pointers, find_uses, main, save_regions
from retrosave.identify_disc import USER_DATA_SIZE
from retrosave.mips_trace import Program, find_gp, infer_base, join
from retrosave.save_targets import Labels, find_targets

BASE = 0x80010000
REGIONS = save_regions("suikoden")  # save offset 0x284 at 0x801B8000
V0, V1, A0, A1, T0, S0, GP, SP, RA = 2, 3, 4, 5, 8, 16, 28, 29, 31
NOP = 0
JR_RA = 0x03E00008
SW_POINTER = 0x8017DB24


@pytest.fixture(autouse=True)
def _own_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(find_code, "CACHE", tmp_path / "find-code")


def i(op: int, rt: int, rs: int, immediate: int) -> int:
    return op << 26 | rs << 21 | rt << 16 | immediate & 0xFFFF


def lui(rt, value): return i(0x0F, rt, 0, value)
def addiu(rt, rs, value): return i(0x09, rt, rs, value)
def ori(rt, rs, value): return i(0x0D, rt, rs, value)
def lw(rt, offset, rs): return i(0x23, rt, rs, offset)
def sw(rt, offset, rs): return i(0x2B, rt, rs, offset)
def lbu(rt, offset, rs): return i(0x24, rt, rs, offset)
def sb(rt, offset, rs): return i(0x28, rt, rs, offset)
def bne(rs, rt, words): return i(0x05, rt, rs, words)
def addu(rd, rs, rt): return rs << 21 | rt << 16 | rd << 11 | 0x21
def jr(rs): return rs << 21 | 8
def jal(address): return 3 << 26 | (address & 0xFFFFFFF) >> 2
def j(address): return 2 << 26 | (address & 0xFFFFFFF) >> 2


def program(*words: int, base: int | None = BASE, name: str = "TEST.BIN") -> Program:
    return Program(name, struct.pack(f"<{len(words)}I", *words), base)


STATE = [lui(V0, 0x801C), addiu(V0, V0, -0x8000)]  # 0x801B8000


def uses(code: Program, *targets: str, cells=None, gp=None, near=0) -> list[tuple]:
    [found], _ = find_uses([code], [cells or {}], Labels(find_targets("suikoden", list(targets))), REGIONS, gp, near)
    return [(use.reach.offset // 4, use.reach.name, use.label, use.reach.indexed) for use in found]


def test_constant_address_in_any_form():
    code = program(*STATE, lbu(V1, 0x14, V0), lui(A0, 0x801B), ori(A0, A0, 0x8014), sb(V1, 0, A0),
                   lui(A1, 0x801C), lbu(V1, -0x7FEC, A1), JR_RA, NOP)
    assert uses(code, "0x298") == [(2, "lbu", "0x298", False), (5, "sb", "0x298", False), (7, "lbu", "0x298", False)]
    assert uses(code, "0x299") == []


def test_wider_access_that_starts_before_the_byte():
    code = program(*STATE, lw(V1, 0x14, V0), JR_RA, NOP)
    assert uses(code, "0x29A") == [(2, "lw", "0x29a", False)]


def test_pointer_from_memory_and_through_gp():
    load = [lui(V0, 0x8018), lw(V0, -0x24DC, V0), sb(0, 0x14, V0), JR_RA, NOP]
    assert uses(program(*load), "0x298", cells={SW_POINTER: 0x801B8000}) == [(2, "sb", "0x298", False)]
    assert uses(program(*load), "0x298") == []
    gp = SW_POINTER - 0x100
    code = program(lw(V0, 0x100, GP), sb(0, 0x14, V0), JR_RA, NOP)
    assert uses(code, "0x298", cells={SW_POINTER: 0x801B8000}, gp=gp) == [(1, "sb", "0x298", False)]


def test_register_kept_over_a_call_and_on_the_stack():
    code = program(addiu(SP, SP, -24), *STATE, addu(S0, V0, 0), sw(V0, 16, SP), jal(0x80100000), NOP,
                   lbu(V1, 0x14, S0), lw(A0, 16, SP), lbu(V1, 0x15, A0), lbu(V1, 0x16, V0), JR_RA, NOP)
    assert uses(code, "0x298:3") == [(7, "lbu", "0x298", False), (9, "lbu", "0x299", False)]


def test_index_and_moving_pointer():
    code = program(*STATE, addu(V1, A0, V0), lbu(V1, 0x14, V1), JR_RA, NOP)
    assert uses(code, "0x298") == [(3, "lbu", "0x298", True)]
    assert uses(code, "0x2A0") == []
    assert uses(code, "0x2A0", near=0x10) == [(3, "lbu", "0x2a0", True)]
    loop = program(*STATE, sb(0, 0x14, V0), bne(V0, A0, -2), addiu(V0, V0, 1), JR_RA, NOP)
    assert uses(loop, "0x298") == [(2, "sb", "0x298", True)]


def test_a_loop_counter_keeps_where_it_starts():
    code = program(*STATE, addiu(T0, 0, 0x100), addu(V1, T0, V0), sb(0, 0, V1), addiu(T0, T0, 4),
                   bne(T0, A0, -4), NOP, JR_RA, NOP)
    assert uses(code, "0x284") == []
    assert uses(code, "0x384") == [(4, "sb", "0x384", True)]


def test_paths_that_disagree_forget_the_address():
    code = program(*STATE, bne(A0, 0, 2), NOP, lui(V0, 0x1234), lbu(V1, 0x14, V0), JR_RA, NOP)
    assert uses(code, "0x298") == []
    assert join(("c", 0x801B8000), ("c", 0x12340000)) is None
    assert join(("c", 0x801B8004), ("i", 0x801B8000)) == ("i", 0x801B8000)


def test_switch_cases_get_the_state_from_the_jump():
    table = BASE + 14 * 4
    code = program(*STATE, i(0x0B, V1, A0, 2), lui(T0, table >> 16), addu(T0, T0, A0), lw(T0, table & 0xFFFF, T0),
                   NOP, jr(T0), NOP, lbu(V1, 0x14, V0), JR_RA, NOP, sb(0, 0x15, V0), j(BASE + 10 * 4),
                   BASE + 9 * 4, BASE + 12 * 4, NOP)
    assert uses(code, "0x298:2") == [(9, "lbu", "0x298", False), (12, "sb", "0x299", False)]


def test_data_that_jumps_into_a_routine_doesnt_hide_its_uses():
    noise = [lui(V0, 0x801C), i(0x04, 0, 0, 4), NOP, JR_RA, NOP]  # a branch to word 6
    code = program(*noise, *STATE, lbu(V1, 0x14, V0), JR_RA, NOP)
    assert (7, "lbu", "0x298", False) in uses(code, "0x298")


def test_reports_an_address_passed_to_a_call():
    code = program(*STATE, jal(0x80100000), addiu(A0, V0, 0x14), JR_RA, NOP)
    assert uses(code, "0x298") == [(2, "pass", "0x298", False)]


def test_follows_an_address_through_calls_in_a_program():
    # The first routine passes the state's address on, the second adds to it, and the third uses it.
    second, third = 8, 14
    code = program(*STATE, addu(A0, V0, 0), jal(BASE + 4 * second), NOP, JR_RA, NOP, NOP,
                   jal(BASE + 4 * third), addiu(A0, A0, 0x10), JR_RA, NOP, NOP, NOP,
                   lbu(V1, 4, A0), JR_RA, sb(0, 5, A0))
    assert uses(code, "0x298:2") == [(14, "lbu", "0x298", False), (16, "sb", "0x299", False)]


def test_follows_calls_into_the_executable_only():
    def words(*code): return struct.pack(f"<{len(code)}I", *code)
    routine = words(lbu(V1, 0x14, A1), JR_RA, NOP)
    exe = Program("MAIN.EXE", routine, 0x800C0800, executable=True)
    overlay = Program("OTHER.BIN", routine, 0x80150000)
    call = [lui(A1, 0x801C), NOP, addiu(A1, A1, -0x8000), JR_RA, NOP]
    callers = [Program(f"{n}.BIN", words(*call[:1], jal(address), *call[2:]), None)
               for n, address in enumerate((0x800C0800, 0x80150000))]
    labels = Labels(find_targets("suikoden", ["0x298"]))
    found, left_out = find_uses([exe, overlay, *callers], [{}] * 4, labels, REGIONS, None, 0)
    assert [len(uses) for uses in found] == [1, 0, 0, 0] and left_out == 0
    assert found[0][0].called
    assert find_code.describe(found[0][0], labels) == "MAIN.EXE+0x0 (0x800c0800): lbu 0x298, from a caller"


def test_a_routine_that_calls_itself_ends(monkeypatch):
    code = program(*STATE, jal(BASE + 24), addu(A0, V0, 0), JR_RA, NOP,
                   lbu(V1, 0, A0), jal(BASE + 24), addiu(A0, A0, 4), JR_RA, NOP)
    monkeypatch.setattr(find_code, "CALL_LIMIT", 5)
    [found], left_out = find_uses([code], [{}], Labels(find_targets("suikoden", ["0x284:0x40"])), REGIONS, None, 0)
    assert [use.label for use in found if use.reach.name == "lbu"] == ["0x284", "0x288", "0x28c", "0x290", "0x294"]
    assert left_out == 1


def test_finds_the_pointers_that_programs_set():
    store = [*STATE, lui(V1, 0x8018), sw(V0, -0x24DC, V1), JR_RA, NOP]
    main_program = Program("MAIN.EXE", struct.pack(f"<{len(store)}I", *store), 0x800C0800, executable=True)
    own = program(*STATE, lui(V1, 0x8002), sw(V0, 0, V1), JR_RA, NOP, name="OWN.BIN")
    pointers = find_pointers([main_program, own, program(NOP, name="OTHER.BIN")], REGIONS, None)
    assert pointers == {"MAIN.EXE": {SW_POINTER: 0x801B8000}, "OTHER.BIN": {SW_POINTER: 0x801B8000},
                        "OWN.BIN": {SW_POINTER: 0x801B8000, 0x80020000: 0x801B8000}}


def test_a_dump_adds_the_pointers_it_holds(tmp_path, capsys):
    code = program(lui(V0, 0x8018), lw(V0, -0x3E9C, V0), NOP, lbu(V1, 1, V0), JR_RA, NOP).data
    (tmp_path / "game.iso").write_bytes(_disc({"SLUS_999.99": _exe(code)}))
    ram = bytearray(RAM_SIZE)
    struct.pack_into("<I", ram, 0x17C164, 0x801B8000)
    struct.pack_into("<I", ram, 0x1B8010, 0x801B8000)  # inside the save's copy, so not a pointer to follow
    (tmp_path / "ram.bin").write_bytes(ram)
    assert find_code.dump_pointers(bytes(ram), REGIONS) == {0x8017C164: 0x801B8000}
    search = [str(tmp_path / "game.iso"), "0x285", "--game", "suikoden"]
    assert main(search) == 0
    assert capsys.readouterr().out == "0 uses in 0 of 1 program files\n"
    assert main([*search, "--pointers", str(tmp_path / "ram.bin")]) == 0
    assert "lbu 0x285" in capsys.readouterr().out
    assert main([*search, "--pointers", str(tmp_path / "game.iso")]) == 1


def test_works_out_a_programs_address_from_its_calls():
    frames = [3, 11, 14, 25, 31]
    words = [NOP] * 40
    for at in frames:
        words[at] = addiu(SP, SP, -24)
        words[at + 1] = jal(0x800B7E20 + 4 * frames[(at * 7) % 5])
    words[35:40] = [jal(0x800B7E20 + 4 * at) for at in frames]
    assert infer_base(program(*words, base=None).data) == 0x800B7E20
    assert infer_base(program(*[NOP] * 40).data) is None


def test_finds_gp_in_the_start_code():
    assert find_gp(program(NOP, lui(GP, 0x8018), addiu(GP, GP, -0x70CC))) == 0x80178F34
    assert find_gp(program(NOP)) is None


def _disc(files: dict[str, bytes]) -> bytes:
    sectors = [bytes(USER_DATA_SIZE) for _ in range(19)]
    listing = _record(b"\x00", 18, USER_DATA_SIZE, directory=True)
    volume = bytearray(USER_DATA_SIZE)
    volume[0:6] = b"\x01CD001"
    volume[156 : 156 + len(listing)] = listing
    sectors[16] = bytes(volume)
    for name, data in files.items():
        listing += _record(name.encode() + b";1", len(sectors), len(data))
        padded = data.ljust(-(-len(data) // USER_DATA_SIZE) * USER_DATA_SIZE, b"\0")
        sectors += [padded[at : at + USER_DATA_SIZE] for at in range(0, len(padded), USER_DATA_SIZE)]
    sectors[18] = listing.ljust(USER_DATA_SIZE, b"\0")
    return b"".join(sectors)


def _exe(code: bytes) -> bytes:
    header = bytearray(0x800)
    header[:8] = b"PS-X EXE"
    struct.pack_into("<I", header, 0x18, BASE)
    return bytes(header) + code


def test_reads_the_program_files_on_a_disc(tmp_path):
    archive = bytes(range(200))
    path = tmp_path / "game.iso"
    path.write_bytes(_disc({"SLUS_999.99": _exe(b"code"), "A_FILE.BIN": archive,
                            "A_FILE.HDT": struct.pack("<3I", 0, 50, 200), "MOVIE.STR": b"film", "V1.BIN": b"area"}))
    found = {program.name: program for program in disc_programs(path)}
    assert set(found) == {"SLUS_999.99", "A_FILE.BIN[0]", "A_FILE.BIN[1]", "V1.BIN"}
    assert (found["SLUS_999.99"].data, found["SLUS_999.99"].base) == (b"code", BASE)
    assert found["A_FILE.BIN[1]"].data == archive[50:]


def test_command_line_on_a_disc_and_a_dump(tmp_path, capsys):
    code = program(*STATE, addu(V1, A0, V0), lbu(V1, 0x14, V1), sb(0, 0x18, V0), JR_RA, NOP).data
    (tmp_path / "game.iso").write_bytes(_disc({"SLUS_999.99": _exe(code)}))
    assert main([str(tmp_path / "game.iso"), "0x29C", "--game", "suikoden"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "SLUS_999.99+0xc (0x8001000c): lbu indexed from 0x298, before 0x29c",
        "SLUS_999.99+0x10 (0x80010010): sb 0x29c",
        "2 uses in 1 of 1 program files"]
    (tmp_path / "ram.bin").write_bytes((bytes(0x10000) + code).ljust(RAM_SIZE, b"\0"))
    assert main([str(tmp_path / "ram.bin"), "0x29C", "--game", "suikoden", "--files"]) == 0
    assert capsys.readouterr().out.splitlines()[0] == "ram.bin: 2 uses of 0x29c"
    assert main([str(tmp_path / "ram.bin"), "money", "--game", "suikoden"]) == 1


def test_known_bases_are_for_suikodens_area_files():
    named = find_code.with_base(program(NOP, base=None, name="VA1.BIN"), "suikoden")
    assert named.base == 0x80010000
    assert find_code.with_base(program(NOP, base=None, name="VA1.BIN"), "harvest-moon-back-to-nature").base is None
    with pytest.raises(SystemExit):
        main(["x", "--game", "nothing", "0x298"])


def test_a_suikoden_ii_overlays_first_pointer_tells_its_address():
    for slot in (0x8010DC50, 0x8015DC50, 0x80171C50):
        data = struct.pack("<I", slot + 0x20) + bytes(0x60)
        assert find_code.with_base(program_from(data), "suikoden-ii").base == slot
        assert find_code.with_base(program_from(data), "suikoden").base is None
    assert find_code.slot_base(struct.pack("<I", 0x8010DC50 + 0x64) + bytes(0x60), (0x8010DC50,)) is None
    assert find_code.slot_base(b"", (0x8010DC50,)) is None


def program_from(data):
    return find_code.Program("DATA.BIN", data)


def test_a_kept_search_answers_for_other_bytes(tmp_path, capsys, monkeypatch):
    dump = bytearray(RAM_SIZE)
    code = program(lui(V0, 0x801C), lbu(V1, -0x8000 + 4, V0), lbu(V1, -0x8000 + 8, V0), JR_RA, NOP)
    dump[0x10000 : 0x10000 + len(code.data)] = code.data
    path = tmp_path / "ram.bin"
    path.write_bytes(dump)
    assert main([str(path), "0x288", "--game", "suikoden", "--near", "0"]) == 0
    assert "lbu 0x288\n" in capsys.readouterr().out
    monkeypatch.setattr(find_code, "find_uses", None)  # it must not search again
    assert main([str(path), "0x28C", "--game", "suikoden", "--near", "0"]) == 0
    out = capsys.readouterr().out
    assert "lbu 0x28c\n" in out and "0x288" not in out


def test_goes_on_from_the_address_that_a_routine_returns():
    getter = BASE + 7 * 4
    code = program(
        addiu(SP, SP, -24), jal(getter), NOP, lbu(V1, 0x10, V0), jal(BASE + 12 * 4), NOP, NOP,
        *STATE, addiu(V0, V0, 4), JR_RA, NOP,  # returns save offset 0x288
        jal(getter), NOP, JR_RA, NOP,  # returns what the getter does
        base=BASE)
    code = Program(code.name, code.data, code.base, executable=True)
    [getters] = find_code.find_getters([code], [{}], REGIONS, None)
    assert getters == {getter: ("c", 0x801B8004), BASE + 12 * 4: ("c", 0x801B8004)}
    labels = Labels(find_targets("suikoden", ["0x298"]))
    [found], _ = find_uses([code], [{}], labels, REGIONS, None, 0, [getters])
    assert [(use.reach.offset // 4, use.label) for use in found] == [(3, "0x298")]
