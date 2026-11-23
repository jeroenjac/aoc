import sys
from pathlib import Path
from typing import List

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

DIAL_SIZE = 100
START_POSITION = 50
HERE = Path(__file__).resolve().parent


def parse_rotation(line: str) -> int:
    """Convert 'L68' to -68 and 'R48' to 48."""
    direction, distance = line[0], int(line[1:])
    if direction == "L":
        return -distance
    if direction == "R":
        return distance
    raise ValueError(f"invalid rotation: {line!r}")


def count_zero_stops(rotations: List[int]) -> int:
    """Count how often the dial points at 0 after a rotation."""
    position = START_POSITION
    zeros = 0
    for rotation in rotations:
        position = (position + rotation) % DIAL_SIZE
        if position == 0:
            zeros += 1
    return zeros


def solve_part1(lines: List[str]) -> int:
    return count_zero_stops([parse_rotation(line) for line in lines])

def count_zero_clicks(rotations: List[int]) -> int:
    """Count every click that makes the dial point at 0, during or at the end."""
    position = START_POSITION
    zeros = 0
    for rotation in rotations:
        distance = abs(rotation)
        if rotation > 0:
            # Turning right: a full lap passes 0 once per DIAL_SIZE clicks.
            zeros += (position + distance) // DIAL_SIZE
        else:
            # Turning left from p is the same as turning right from (100 - p).
            zeros += ((DIAL_SIZE - position) % DIAL_SIZE + distance) // DIAL_SIZE
        position = (position + rotation) % DIAL_SIZE
    return zeros


def solve_part2(lines: List[str]) -> int:
    return count_zero_clicks([parse_rotation(line) for line in lines])

def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()