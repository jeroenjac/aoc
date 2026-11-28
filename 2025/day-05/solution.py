import sys
from pathlib import Path
from typing import List, Tuple

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent


def parse(lines: List[str]) -> Tuple[List[Tuple[int, int]], List[int]]:
    splitline = lines.index("")
    ranges = [(int(start), int(end)) for start, end in (p.split("-") for p in lines[:splitline])]
    ids = [int(idt) for idt in lines[splitline + 1:]]
    return ranges, ids


def solve_part1(ranges: List[Tuple[int, int]], ids: List[int]) -> int:
    fresh = 0
    for ingredient in ids:
        for start, end in ranges:
            if (start <= ingredient <= end):
                fresh = fresh + 1
                break
    return fresh


def solve_part2(ranges: List[Tuple[int, int]]) -> int:
    total = 0
    last_end = -1
    for start, end in sorted(ranges):
        start = max(start, last_end + 1)
        if end >= start:
            total += end - start + 1
            last_end = end
    return total


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    ranges, ids = parse(lines)
    print(f"Part 1: {solve_part1(ranges, ids)}")
    print(f"Part 2: {solve_part2(ranges)}")


if __name__ == "__main__":
    main()
