import sys
from pathlib import Path
from typing import List

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent


def max_joltage(bank: str) -> int:
    dig1 = max(bank[:-1])
    pos = bank.index(dig1)
    dig2 = max(bank[pos + 1:])
    return int(dig1 + dig2)


def solve_part1(lines: List[str]) -> int:
    tot_joltage = 0
    for bank in lines:
        tot_joltage += + max_joltage(bank) 
    return (tot_joltage)


def max_joltage12(bank: str) -> int:
    chosen = ""
    start = 0
    digits = range(12, 0, -1)
    for remaining in digits:
        stop = len(bank) - remaining + 1
        window = bank[start:stop]
        digit = max(window)
        start += window.index(digit) + 1
        chosen += digit
    return int(chosen)


def solve_part2(lines: List[str]) -> int:
    tot_joltage = 0
    for bank in lines:
        tot_joltage += + max_joltage12(bank) 
    return (tot_joltage)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
