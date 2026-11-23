import sys
from pathlib import Path
from typing import List, Tuple

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent


def parse_ranges(line: str) -> List[Tuple[int, int]]:
    ranges = []
    for rangespec in line.split(","):
        start, end = rangespec.split("-")
        ranges.append((int(start),int(end)))
    return ranges


def check_is_repeated() -> None:
    assert is_repeated(11), "11 should be repeated"
    assert is_repeated(1212)
    assert not is_repeated(111)
    assert not is_repeated(123123123)


def is_repeated(number: int) -> bool:
    digits = str(number)
    if len(digits) % 2 != 0:
        return False
    half = len(digits) // 2
    return digits[:half] == digits[half:]


def solve_part1(ranges: List[Tuple[int, int]]) -> int:
    inval_ids = []
    for rangespec in ranges:
        beg, end = rangespec
        for id in range(beg, end +1):
            if is_repeated(id):
                inval_ids.append(id)
    return sum(inval_ids)


def is_repeated_any(number: int) -> bool:
    digits = str(number)
    length = len(digits)
    for size in range(1, length // 2 + 1):
        if length % size == 0 and digits[:size] * (length // size) == digits:
            return True
    return False


def check_is_repeated_any() -> None:
    for n in (11, 99, 111, 1010, 12341234, 123123123, 1212121212, 1111111):
        assert is_repeated_any(n), f"{n} should be repeated"
    for n in (7, 12, 101, 1213, 123124):
        assert not is_repeated_any(n), f"{n} should not be repeated"


def solve_part2(ranges: List[Tuple[int, int]]) -> int:
    return sum(
        n
        for start, end in ranges
        for n in range(start, end + 1)
        if is_repeated_any(n)
    )


def main() -> None:
    check_is_repeated()
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    ranges = parse_ranges(lines[0])
    print(f"Part 1: {solve_part1(ranges)}")
    print(f"Part 2: {solve_part2(ranges)}")


if __name__ == "__main__":
    main()
