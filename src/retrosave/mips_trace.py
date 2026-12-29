"""Trace addresses through MIPS machine code, to find what loads and stores reach.

The tracer follows each register over a whole routine, through its branches,
loops, jump tables, and stack slots. It knows a register's value when the code
builds it from constants, or loads it from an address that is known to hold a
pointer. When the code adds something unknown to a known address, such as an
index, it keeps the known part, as an indexed address. It starts afresh in
each routine, and collects the calls that pass an address in chosen ranges, so
that the script can trace the called routine with it.
"""

from __future__ import annotations

import re
import struct
from bisect import bisect_right
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass

LOADS = {0x20: ("lb", 1), 0x21: ("lh", 2), 0x22: ("lwl", 4), 0x23: ("lw", 4), 0x24: ("lbu", 1),
         0x25: ("lhu", 2), 0x26: ("lwr", 4), 0x32: ("lwc2", 4)}
STORES = {0x28: ("sb", 1), 0x29: ("sh", 2), 0x2A: ("swl", 4), 0x2B: ("sw", 4), 0x2E: ("swr", 4),
          0x3A: ("swc2", 4)}
V0, GP, SP, RA = 2, 28, 29, 31
ARGUMENTS = (4, 5, 6, 7)
KEPT_BY_CALLS = (0, *range(16, 24), 26, 27, GP, SP, 30)
JR_RA = b"\x08\x00\xe0\x03"
MASK = 0xFFFFFFFF
VISITS = 12  # after this many changes, a loop's address counts as unknown
TABLE_LIMIT = 64  # the cases of a switch, when the code's own check of its number isn't found
TABLE_CHECK = 24  # how many instructions before the jump that check can be
BACKTRACK = 8  # how many returns to look back over for a routine's start

# A register's value: (kind, number). "c" is a constant; "i" a constant plus an
# unknown index; "t" a word loaded from a table in the program at that address.
Value = tuple[str, int]
Arguments = tuple[tuple[int, Value], ...]  # an argument's register, and its value
State = dict  # register number, or ("s", stack offset), to Value


@dataclass(frozen=True)
class Program:
    """A program file: its code, and the address it runs at, if that is known."""

    name: str
    data: bytes
    base: int | None = None
    executable: bool = False  # it stays in memory, so its pointers hold for the others


@dataclass(frozen=True)
class Reach:
    """One instruction that reaches an address, or passes it to a routine."""

    offset: int  # in the program's data
    name: str  # the instruction, or "pass" for a call's argument
    address: int
    width: int
    indexed: bool  # the address is only where an unknown index starts
    store: bool = False


def signed(value: int) -> int:
    return value - 0x10000 if value & 0x8000 else value


def join(a: Value, b: Value) -> Value | None:
    """The value where two paths meet: equal, or the start that both go on from."""
    if a == b:
        return a
    # A pointer or an index that a loop moves, or one of two pointers into one block.
    if "t" in (a[0], b[0]) or abs(a[1] - b[1]) > 0x8000:
        return None
    return "i", min(a[1], b[1])


def add(a: Value | None, b: Value | None) -> Value | None:
    if a is None and b is None or "t" in ((a or b)[0], (b or a)[0]):
        return None
    if a is None or b is None:
        return "i", (a or b)[1]
    return ("c" if a[0] == b[0] == "c" else "i"), (a[1] + b[1]) & MASK


def infer_base(data: bytes, limit: int = 4000) -> int | None:
    """The address a program runs at, from where its calls would meet its routines' starts."""
    count = len(data) // 4
    words = struct.unpack_from(f"<{count}I", data)
    starts = [i * 4 for i, word in enumerate(words) if word >> 16 == 0x27BD and word & 0x8000][:limit]
    targets = {0x80000000 | (word & 0x3FFFFFF) << 2 for word in words if word >> 26 == 3}
    calls = sorted(target for target in targets if 0x80010000 <= target < 0x80200000)[:limit]
    votes = Counter(target - start for target in calls for start in starts)
    best = votes.most_common(2)
    if not best or best[0][1] < 4 or (len(best) > 1 and best[0][1] < 2 * best[1][1]):
        return None
    return best[0][0]


class Tracer:
    """Traces one program. `cells` maps an address to the pointer it is known to hold,
    and `getters` maps a routine to the address it is known to return."""

    def __init__(self, program: Program, cells: Mapping[int, int] | None = None, gp: int | None = None,
                 follow: Iterable[tuple[int, int]] = (), getters: Mapping[int, Value] | None = None) -> None:
        self.program = program
        self.getters = getters or {}
        self.returned: list[Value | None] = []  # what the last routine left in v0, at each return
        self.base = program.base
        self.cells = cells or {}
        self.gp = gp
        self.follow = tuple(follow)  # the ranges whose addresses are worth following into a call
        self.calls: set[tuple[int, Arguments]] = set()  # each called address, with what it gets
        self.count = len(program.data) // 4
        self.words = memoryview(program.data[: self.count * 4]).cast("I")
        self.states: dict[int, State] = {}
        self.visits: Counter = Counter()
        self.unresolved: list[tuple[int, State]] = []  # jumps whose targets aren't known
        returns = (match.start() for match in re.finditer(re.escape(JR_RA), program.data))
        self.starts = [0]
        for at in returns:
            if at % 4 == 0:
                start = at // 4 + 2
                while start < self.count and self.words[start] == 0:
                    start += 1
                if start < self.count and start != self.starts[-1]:
                    self.starts.append(start)

    # Values.

    def _step(self, state: State, word: int, emit: Callable[[str, Value, int, bool, Value | None], None] | None) -> None:
        """Run one instruction that isn't a jump."""
        op, rs, rt, rd = word >> 26, word >> 21 & 31, word >> 16 & 31, word >> 11 & 31
        immediate = word & 0xFFFF
        result: Value | None = None
        target = rt
        if op == 0x0F:
            result = "c", immediate << 16
        elif op in (8, 9):
            if rt == SP:
                for key in [key for key in state if isinstance(key, tuple)]:
                    del state[key]
                return
            result = add(state.get(rs), ("c", signed(immediate) & MASK)) if rs in state else None
        elif op == 0x0D:
            value = state.get(rs)
            result = ("c", value[1] | immediate) if value and value[0] == "c" else None
        elif op in LOADS or op in STORES:
            name, width = LOADS.get(op) or STORES[op]
            address = add(state.get(rs), ("c", signed(immediate) & MASK)) if rs in state else None
            store = op in STORES
            if address and emit:
                emit(name, address, width, store, state.get(rt))
            if store:
                if rs == SP and op == 0x2B:
                    self._set(state, ("s", immediate), state.get(rt))
                return
            if op in (0x22, 0x26, 0x32):
                if op != 0x32:
                    state.pop(rt, None)
                return
            if op == 0x23:
                if rs == SP:
                    result = state.get(("s", immediate))
                elif address and address[0] == "c" and address[1] in self.cells:
                    result = "c", self.cells[address[1]]
                elif address and self.base is not None and 0 <= address[1] - self.base < len(self.program.data):
                    result = "t", address[1]
        elif op == 0:
            function = word & 63
            target = rd
            a, b = state.get(rs), state.get(rt)
            if function in (0x20, 0x21):
                result = b if rs == 0 else a if rt == 0 else add(a, b) if a or b else None
            elif function == 0x25 and 0 in (rs, rt):
                result = b if rs == 0 else a
            elif function == 0x00 and b and b[0] == "c":
                result = "c", b[1] << (word >> 6 & 31) & MASK
            elif function in (0x11, 0x13, 0x18, 0x19, 0x1A, 0x1B):
                return  # these write no general register
        elif op in (0x0A, 0x0B, 0x0C, 0x0E) or op in (0x10, 0x12) and rs in (0, 2):
            pass  # an unknown result in rt
        else:
            return
        self._set(state, target, result)

    @staticmethod
    def _set(state: State, key, value: Value | None) -> None:
        if key == 0 or key in (GP, SP):
            return
        if value is None:
            state.pop(key, None)
        else:
            state[key] = value

    # Paths.

    def _index(self, address: int) -> int | None:
        """The word index of a code address in this program."""
        if self.base is None or address % 4 or not 0 <= address - self.base < self.count * 4:
            return None
        return (address - self.base) // 4

    def _table(self, address: int, jump: int) -> list[int]:
        """The code that a jump table at this address leads to, from the jump that reads it."""
        limit = TABLE_LIMIT
        for index in range(jump - 1, max(0, jump - TABLE_CHECK), -1):
            if self.words[index] >> 26 == 0x0B:  # sltiu, which checks the case's number
                limit = self.words[index] & 0xFFFF
                break
        found = []
        at = self._index(address)
        while at is not None and at < self.count and len(found) < limit:
            target = self._index(self.words[at])
            if target is None:
                break
            found.append(target)
            at += 1
        return found

    def _merge(self, index: int, state: State) -> bool:
        """Bring a state to an address; True when what is known there changes."""
        old = self.states.get(index)
        if old is None:
            self.states[index] = dict(state)
            return True
        self.visits[index] += 1
        new = {}
        for key, value in old.items():
            joined = join(value, state[key]) if key in state else None
            if joined is not None and (joined == value or self.visits[index] <= VISITS):
                new[key] = joined
        self.states[index] = new
        return new != old

    def _call(self, target: int, state: State) -> None:
        """Note a call that passes an address in the followed ranges."""
        passed = tuple((register, state[register]) for register in ARGUMENTS if register in state
                       and state[register][0] != "t"
                       and any(low <= state[register][1] < high for low, high in self.follow))
        if passed:
            self.calls.add((target, passed))

    def _walk(self, start: int, emit: Callable | None = None) -> list[tuple[int, State]]:
        """Run from a path's start until it ends or meets another; return where it leads."""
        state = dict(self.states[start])
        index = start
        words = self.words
        while index < self.count:
            if index != start and index in self.states:
                return [(index, state)]
            word = words[index]
            op, function = word >> 26, word & 63
            jump = op in (1, 2, 3, 4, 5, 6, 7) or op == 0 and function in (8, 9) or word >> 21 == 0x248
            if not jump:
                if emit:
                    self._step(state, word, lambda *found, at=index: emit(at, *found))
                else:
                    self._step(state, word, None)
                index += 1
                continue
            rs, rt = word >> 21 & 31, word >> 16 & 31
            through = state.get(rs)  # read before the delay slot can change it
            if index + 1 < self.count:
                slot = index + 1
                self._step(state, words[slot], (lambda *found: emit(slot, *found)) if emit else None)
            after, branch = index + 2, index + 1 + signed(word & 0xFFFF)
            if op == 3 or op == 0 and function == 9 or op == 1 and rt in (0x10, 0x11):
                if emit:
                    for register in ARGUMENTS:
                        if register in state:
                            emit(index, "pass", state[register], 1, False, None)
                    if op == 3:
                        self._call(0x80000000 | (word & 0x3FFFFFF) << 2, state)
                    elif op == 1 and self.base is not None:
                        self._call(self.base + branch * 4, state)
                    elif through and through[0] == "c":
                        self._call(through[1], state)
                state = {key: value for key, value in state.items()
                         if isinstance(key, tuple) or key in KEPT_BY_CALLS}
                called = 0x80000000 | (word & 0x3FFFFFF) << 2 if op == 3 else None
                if called in self.getters:
                    state[V0] = self.getters[called]
                index = after
                continue
            if op == 0:
                if rs == RA:
                    self.returned.append(state.get(V0))
                    return []
                targets = self._table(through[1], index) if through and through[0] == "t" else []
                if not targets:
                    self.unresolved.append((index, state))
                return [(target, state) for target in targets]
            if op == 2:
                address = 0x80000000 | (word & 0x3FFFFFF) << 2
                target = self._index(address)
                if target is None:
                    if emit:  # a routine that ends by jumping to another one
                        self._call(address, state)
                    self.unresolved.append((index, state))
                    return []
                return [(target, state)]
            ends = [(branch, state)] if 0 <= branch < self.count else []
            return ends if op == 4 and rs == rt else [*ends, (after, state)]
        return []

    def _routine(self, start: int, state: State, emit: Callable, covered: set[int]) -> None:
        """Trace one routine on its own, then emit what it reaches.

        Data that looks like code can seem to jump into a real routine. If the
        routines shared their states, such a jump would erase what is known there.
        """
        self.states, self.visits = {start: state}, Counter()
        self._flow(start)
        self.returned = []
        jumps = len(self.unresolved)
        for index in sorted(self.states):
            self._walk(index, emit)
        del self.unresolved[jumps:]  # the second walk found the same ones
        self._cover(covered)

    def _flow(self, start: int) -> None:
        todo = [start]
        while todo:
            while todo:
                for target, arriving in self._walk(todo.pop()):
                    if target < self.count and self._merge(target, arriving):
                        todo.append(target)
            # A jump can land in the middle of a path that was walked before, so
            # walk every path again until none brings anything new.
            for index in list(self.states):
                for target, arriving in self._walk(index):
                    if target < self.count and self._merge(target, arriving):
                        todo.append(target)

    def _entry(self) -> State:
        state: State = {0: ("c", 0)}
        if self.gp is not None:
            state[GP] = "c", self.gp
        return state

    def trace(self, spots: Iterable[int], emit: Callable) -> None:
        """Trace the routines that hold these word indexes, and emit what each load and store reaches.

        `emit` gets the word index, the instruction's name, the address's value,
        its width, whether it stores, and the value of the register it uses.
        """
        spots = sorted(set(spots))
        entries = set()
        for spot in spots:
            at = bisect_right(self.starts, spot) - 1
            entries.add(self.starts[at])
            for back in range(1, BACKTRACK):
                # A routine with a stack frame can return in its middle.
                if self._has_frame(self.starts[at - back + 1]) or at - back < 0:
                    break
                entries.add(self.starts[at - back])
        covered: set[int] = set()
        for entry in sorted(entries):
            self._routine(entry, self._entry(), emit, covered)
        for spot in spots:
            if spot in covered:
                continue
            # No known path leads here: a case of a switch whose table wasn't
            # found, or a jump in a program whose address isn't known.
            start = max((entry for entry in self.starts if entry <= spot), default=0)
            leader = self._orphan(start, spot)
            arriving = [state for at, state in self.unresolved if start <= at < leader]
            self._routine(leader, dict(arriving[-1]) if arriving else self._entry(), emit, covered)

    def trace_call(self, address: int, arguments: Arguments, emit: Callable) -> None:
        """Trace the routine at this address with the arguments that a call gives it."""
        start = self._index(address)
        if start is not None:
            self._routine(start, self._entry() | dict(arguments), emit, set())

    def result(self, address: int) -> Value | None:
        """The address that the routine returns, if it's the same one, or the same
        start for an index, on every path. A path that returns 0 doesn't count."""
        start = self._index(address)
        if start is None:
            return None
        self._routine(start, self._entry(), lambda *found: None, set())
        values = [value for value in self.returned if value != ("c", 0)]
        if not values or None in values:
            return None
        found = values[0]
        for value in values[1:]:
            found = join(found, value) if found else None
        return found

    def callees(self) -> list[int]:
        """The addresses of this program's routines that it calls."""
        called = {0x80000000 | (word & 0x3FFFFFF) << 2 for word in self.words if word >> 26 == 3}
        return sorted(address for address in called if self._index(address) is not None)

    def routine_end(self, address: int) -> int:
        """The word index where the next routine starts."""
        at = bisect_right(self.starts, self._index(address))
        return self.starts[at] if at < len(self.starts) else self.count

    def _has_frame(self, start: int) -> bool:
        return any(word >> 16 == 0x27BD and word & 0x8000 for word in self.words[start : start + 8])

    def _cover(self, covered: set[int]) -> None:
        """Add the words that the paths found so far run through."""
        for start in self.states:
            index = start
            while index < self.count and index not in covered:
                covered.add(index)
                word = self.words[index]
                if word >> 26 == 2 or word >> 26 == 0 and word & 63 == 8 or word >> 16 == 0x1000:
                    covered.add(index + 1)
                    break
                index += 1

    def _orphan(self, start: int, spot: int) -> int:
        """The first word after the last jump that never falls through, before the spot."""
        for index in range(spot - 1, start, -1):
            word = self.words[index - 1]
            if word >> 26 == 2 or word >> 26 == 0 and word & 63 == 8 or word >> 16 == 0x1000:
                return index + 1 if index + 1 <= spot else index
        return start


def lui_spots(data: bytes, highs: Iterable[int]) -> list[int]:
    """The word indexes of the lui instructions that load one of these upper halves."""
    choices = b"|".join(re.escape(struct.pack("<H", high)) for high in sorted(set(highs)))
    if not choices:
        return []
    pattern = re.compile(b"(?:" + choices + rb")[\x00-\x1f]\x3c", re.DOTALL)
    return [at // 4 for at in _aligned(pattern, data)]


def gp_spots(data: bytes, gp: int, pointers: Iterable[int]) -> list[int]:
    """The word indexes of the lw instructions that read one of these addresses through gp."""
    offsets = [pointer - gp for pointer in pointers if -0x8000 <= pointer - gp < 0x8000]
    if not offsets:
        return []
    choices = b"|".join(re.escape(struct.pack("<h", offset)) for offset in sorted(offsets))
    pattern = re.compile(b"(?:" + choices + rb")[\x80-\x9f]\x8f", re.DOTALL)
    return [at // 4 for at in _aligned(pattern, data)]


def call_spots(data: bytes, addresses: Iterable[int]) -> list[int]:
    """The word indexes of the calls to these routines."""
    choices = b"|".join(re.escape(struct.pack("<I", 3 << 26 | (at & 0xFFFFFFF) >> 2)) for at in sorted(addresses))
    return [at // 4 for at in _aligned(re.compile(choices, re.DOTALL), data)] if choices else []


def _aligned(pattern: re.Pattern, data: bytes) -> Iterable[int]:
    at = 0
    while match := pattern.search(data, at):
        if match.start() % 4 == 0:
            yield match.start()
        at = match.start() + 1


def highs_for(start: int, end: int) -> set[int]:
    """The upper halves that code can load to reach addresses from start to end."""
    return set(range(start >> 16, (end + 0x8000 >> 16) + 1))


def find_gp(program: Program) -> int | None:
    """The value that a program's start code gives gp: lui, then addiu or ori."""
    words = memoryview(program.data[: len(program.data) // 4 * 4]).cast("I")
    for match in _aligned(re.compile(rb"..\x1c\x3c", re.DOTALL), program.data):
        index = match // 4
        for word in words[index + 1 : index + 8]:
            if word >> 16 in (0x279C, 0x379C):
                high, low = (words[index] & 0xFFFF) << 16, word & 0xFFFF
                return (high + signed(low)) & MASK if word >> 16 == 0x279C else high | low
    return None
