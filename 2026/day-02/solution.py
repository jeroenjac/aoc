import sys
from pathlib import Path
from typing import List

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent


def solve_part1(line: List[str]) -> int:
    road = "roygbv"
    totalsteps = 0
    newroad = 2 * road
    for step in line:
        stepsize = newroad.index(step, 1)
        totalsteps = totalsteps + stepsize
        newroad = newroad[stepsize:]+road
    return totalsteps


from collections import Counter

ROAD = "roygbv"


def distance(position: int, target: int) -> int:
    return (target - position - 1) % len(ROAD) + 1


def solve_part2(line: str) -> int:
    counts = Counter(ROAD.index(c) for c in line)  # remaining instructions per index
    position = 0
    total = 0
    while counts:
        best = max(counts, key=lambda t: distance(position, t))
        total += distance(position, best)
        counts[best] -= 1
        if counts[best] == 0:
            del counts[best]
        position = best
    return total


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    for l in range(0,len(lines),1):
        print(lines[l])
        print(f"Part 1: {solve_part1(lines[l])}")
        print(f"Part 2: {solve_part2(lines[l])}")


if __name__ == "__main__":
    main()
