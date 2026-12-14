import sys
from pathlib import Path

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent


def parse_report(line: str) -> list[int]:
    return [int(level) for level in line.split()]


def is_safe(report: list[int]) -> bool:
    diffs = [b - a for a, b in zip(report, report[1:])]
    return all(1 <= d <= 3 for d in diffs) or all(-3 <= d <= -1 for d in diffs)


def is_safe_with_dampener(report: list[int]) -> bool:
    if is_safe(report):
        return True
    return any(is_safe(report[:i] + report[i + 1 :]) for i in range(len(report)))


def solve_part1(lines: list[str]) -> int:
    reports = [parse_report(line) for line in lines]
    return sum(is_safe(report) for report in reports)


def solve_part2(lines: list[str]) -> int:
    reports = [parse_report(line) for line in lines]
    return sum(is_safe_with_dampener(report) for report in reports)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
