import bisect
import re
import sys
from pathlib import Path

# numpy is an explicit, discussed exception to this project's "no external
# packages" rule (see README/CLAUDE.md), needed only for Part 2: on the
# real puzzle input the number of pieces reaches tens of millions, and
# pure-Python tuple handling is far too slow at that scale. Install with
# `pip install numpy`. Everything else in this project stays dependency-free.
import numpy as np

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent
ITEM_NUMBER = 2026

INSTRUCTION_RE = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def parse_instruction(line: str) -> tuple:
    """Return (kind, x, condition). kind is 'add' or 'sub'; condition is
    (comparator, y) or None if the instruction is unconditional."""
    match = INSTRUCTION_RE.match(line)
    if not match:
        raise ValueError(f"invalid instruction: {line!r}")
    add_x, sub_x, comparator, y = match.groups()
    kind = "add" if add_x is not None else "sub"
    x = int(add_x if add_x is not None else sub_x)
    condition = (comparator, int(y)) if comparator else None
    return kind, x, condition


def condition_holds(acc: int, condition: tuple) -> bool:
    if condition is None:
        return True
    comparator, y = condition
    return acc < y if comparator == "<" else acc > y


def apply_instruction(acc: int, instruction: tuple) -> int:
    kind, x, condition = instruction
    if not condition_holds(acc, condition):
        return acc
    return acc + x if kind == "add" else x - acc


def run_program(lines: list[str], start_value: int = ITEM_NUMBER) -> int:
    acc = start_value
    for line in lines:
        acc = apply_instruction(acc, parse_instruction(line))
    return acc


def solve_part1(lines: list[str]) -> int:
    return run_program(lines)


# --- Part Two -----------------------------------------------------------
#
# Part Two asks: for how many starting values (location IDs, unbounded
# integers) does running the program forward produce ITEM_NUMBER?
#
# Every instruction is affine in the accumulator: "acc + X" has slope +1,
# "X - acc" has slope -1. So, as a function of the *original* input x, the
# accumulator after any prefix of instructions is always `sign*x + offset`
# with sign in {+1, -1} - a single straight line. A conditional instruction
# only applies on one side of its threshold, so it can split the current
# domain (a set of disjoint integer intervals, each already mapped to its
# own `sign, offset`) into at most two parts: the part where the condition
# holds (which gets the new transform) and the part where it doesn't
# (unchanged). After processing every instruction we have the input domain
# partitioned into pieces, each a straight line; inverting `target =
# sign*x + offset` for x is then trivial per piece, and at most one x per
# piece can land exactly on the target (slope +-1 is injective).

Piece = tuple  # (lo, hi, sign, offset); lo/hi are None for -inf/+inf


def _transform(sign: int, offset: int, instruction: tuple) -> tuple:
    kind, x, _ = instruction
    if kind == "add":
        return sign, offset + x
    return -sign, x - offset  # "acc = x - acc"


def _clip(lo, hi, lo2, hi2):
    new_lo = lo2 if lo is None else (lo if lo2 is None else max(lo, lo2))
    new_hi = hi2 if hi is None else (hi if hi2 is None else min(hi, hi2))
    if new_lo is not None and new_hi is not None and new_lo > new_hi:
        return None
    return new_lo, new_hi


def _split_piece(piece: Piece, instruction: tuple) -> list:
    lo, hi, sign, offset = piece
    kind, x, condition = instruction
    if condition is None:
        return [(lo, hi, *_transform(sign, offset, instruction))]

    comparator, y = condition
    # Condition is "sign*x_in + offset COMPARATOR y"; solve for the
    # threshold on x_in, flipping the comparator when sign is -1.
    if sign == 1:
        threshold, cmp_on_x = y - offset, comparator
    else:
        threshold, cmp_on_x = offset - y, ("<" if comparator == ">" else ">")

    if cmp_on_x == "<":
        satisfies, does_not = (lo, threshold - 1), (threshold, hi)
    else:
        satisfies, does_not = (threshold + 1, hi), (lo, threshold)

    pieces = []
    sat_range = _clip(lo, hi, *satisfies)
    if sat_range is not None:
        pieces.append((*sat_range, *_transform(sign, offset, instruction)))
    unsat_range = _clip(lo, hi, *does_not)
    if unsat_range is not None:
        pieces.append((*unsat_range, sign, offset))
    return pieces


def forward_pieces(lines: list[str]) -> list:
    """Run the full piecewise-interval simulation over `lines`, starting
    from a single unbounded identity piece (acc = 1*x_in + 0)."""
    pieces: list = [(None, None, 1, 0)]
    for line in lines:
        instruction = parse_instruction(line)
        pieces = [new for piece in pieces for new in _split_piece(piece, instruction)]
    return pieces


def count_location_ids(lines: list[str], target: int = ITEM_NUMBER) -> int:
    """Direct version: build every piece for the whole program, then check
    each one against the target. Correct for any input, but the number of
    pieces can grow explosively (each conditional can roughly double the
    piece count), so this is only practical for short programs such as the
    example. See `count_location_ids_meet_in_middle` for the real input.
    """
    pieces = forward_pieces(lines)
    count = 0
    for lo, hi, sign, offset in pieces:
        x = (target - offset) * sign  # inverse of sign*x + offset == target
        if (lo is None or x >= lo) and (hi is None or x <= hi):
            count += 1
    return count


def _output_range(lo, hi, sign, offset):
    """The range of acc values a piece covers, given its own input range."""
    if lo is None or hi is None:
        a = None if lo is None else sign * lo + offset
        b = None if hi is None else sign * hi + offset
        return (a, b) if sign == 1 else (b, a)
    a, b = sign * lo + offset, sign * hi + offset
    return (a, b) if a <= b else (b, a)


def count_location_ids_meet_in_middle(
    lines: list[str], target: int = ITEM_NUMBER, max_prefix_pieces: int = 3_000_000
) -> int:
    """Same question as count_location_ids, but tractable for programs
    where the direct piece count would explode.

    Split the program into a prefix (x -> intermediate value m) and a
    suffix (treated as its own fresh simulation, m -> final value).
    For the suffix, invert each of its (few) pieces directly: at most one
    m per piece can hit the target. For the prefix, each piece covers a
    contiguous *range* of m values. The answer is, for every such
    suffix-required m, how many prefix pieces' ranges contain it - a
    classic sweep-line "how many intervals cover this point" count, done
    once for all query points via a sorted event list, in O(n log n)
    instead of enumerating every combination.
    """
    split = len(lines)
    pieces = [(None, None, 1, 0)]
    for i, line in enumerate(lines):
        instruction = parse_instruction(line)
        new_pieces = [new for piece in pieces for new in _split_piece(piece, instruction)]
        if len(new_pieces) > max_prefix_pieces or i >= len(lines) // 2:
            split = i  # stop *before* this instruction; it starts the suffix
            break
        pieces = new_pieces
    prefix_pieces = pieces
    suffix_pieces = forward_pieces(lines[split:])

    bounded_ranges = []
    unbounded_ranges = []
    for lo, hi, sign, offset in prefix_pieces:
        rng = _output_range(lo, hi, sign, offset)
        (unbounded_ranges if None in rng else bounded_ranges).append(rng)

    events = []
    for lo, hi in bounded_ranges:
        events.append((lo, 1))
        events.append((hi + 1, -1))
    events.sort()

    positions: list = []
    cumulative: list = []
    running = 0
    for pos, delta in events:
        running += delta
        if positions and positions[-1] == pos:
            cumulative[-1] = running
        else:
            positions.append(pos)
            cumulative.append(running)

    def coverage_at(point: int) -> int:
        index = bisect.bisect_right(positions, point) - 1
        total = cumulative[index] if index >= 0 else 0
        for lo, hi in unbounded_ranges:
            if (lo is None or point >= lo) and (hi is None or point <= hi):
                total += 1
        return total

    count = 0
    for lo, hi, sign, offset in suffix_pieces:
        m = (target - offset) * sign
        if (lo is None or m >= lo) and (hi is None or m <= hi):
            count += coverage_at(m)
    return count


def solve_part2(lines: list[str]) -> int:
    return count_location_ids_meet_in_middle(lines)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
