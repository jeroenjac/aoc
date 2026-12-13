import sys
from pathlib import Path
from typing import List, Tuple

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

OUTLET_JOLTAGE = 0
DEVICE_JOLTAGE_OFFSET = 3
HERE = Path(__file__).resolve().parent


def parse_adapters(lines: List[str]) -> List[int]:
    """Convert puzzle input lines to adapter joltages."""
    return [int(line) for line in lines]


def count_jolt_differences(adapters: List[int]) -> Tuple[int, int]:
    """Return (count of 1-jolt gaps, count of 3-jolt gaps) across the full chain."""
    device_joltage = max(adapters, default=OUTLET_JOLTAGE) + DEVICE_JOLTAGE_OFFSET
    chain = [OUTLET_JOLTAGE] + sorted(adapters) + [device_joltage]

    ones = threes = 0
    for lower, higher in zip(chain, chain[1:]):
        difference = higher - lower
        if difference == 1:
            ones += 1
        elif difference == 3:
            threes += 1

    return ones, threes


def solve_part1(lines: List[str]) -> int:
    ones, threes = count_jolt_differences(parse_adapters(lines))
    return ones * threes


def count_arrangements(adapters: List[int]) -> int:
    """Count distinct valid arrangements of adapters from outlet to device.

    Bottom-up DP: ways[j] is the number of ways to reach joltage j from the
    outlet. Each joltage can only be reached from a predecessor that is 1,
    2 or 3 jolts lower and that is actually part of the chain, so ways[j]
    is the sum of ways[j-1], ways[j-2] and ways[j-3] for those that exist.
    """
    device_joltage = max(adapters, default=OUTLET_JOLTAGE) + DEVICE_JOLTAGE_OFFSET
    chain = [OUTLET_JOLTAGE] + sorted(adapters) + [device_joltage]

    ways = {OUTLET_JOLTAGE: 1}
    for joltage in chain[1:]:
        ways[joltage] = sum(ways.get(joltage - diff, 0) for diff in (1, 2, 3))

    return ways[device_joltage]


def solve_part2(lines: List[str]) -> int:
    return count_arrangements(parse_adapters(lines))


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
