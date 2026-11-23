"""Run an Advent of Code solution by year and day, or set up a new day.

Usage:
    python3 run.py 2025 12          # uses 2025/day-12/input.txt
    python3 run.py 2025 12 --test   # uses 2025/day-12/test_input.txt
    python3 run.py 2025 13 --new    # creates 2025/day-13/ with starter files

Every run starts with a line saying whether it runs the PUZZLE or the TEST.
"""
import argparse
import subprocess
import sys
from pathlib import Path
from typing import Optional, Sequence

ROOT = Path(__file__).resolve().parent

SOLUTION_TEMPLATE = '''import sys
from pathlib import Path
from typing import List

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent


def solve_part1(lines: List[str]) -> int:
    raise NotImplementedError


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")


if __name__ == "__main__":
    main()
'''


def create_day(day_dir: Path) -> int:
    """Create the day folder and starter files. Never overwrites anything."""
    day_dir.mkdir(parents=True, exist_ok=True)
    starter_files = {
        "solution.py": SOLUTION_TEMPLATE,
        "test_input.txt": "",  # paste the puzzle example here
        "input.txt": "",  # paste your personal puzzle input here (git-ignored)
    }
    for name, content in starter_files.items():
        path = day_dir / name
        if path.exists():
            print(f"skipped (already exists): {path}")
        else:
            path.write_text(content, encoding="utf-8")
            print(f"created: {path}")
    print("next: paste the example into test_input.txt and your input into input.txt")
    return 0


def run_day(day_dir: Path, use_test: bool) -> int:
    solution = day_dir / "solution.py"
    input_file = day_dir / ("test_input.txt" if use_test else "input.txt")

    if not solution.is_file():
        print(f"error: no solution found: {solution}", file=sys.stderr)
        return 1
    if not input_file.is_file():
        print(f"error: input file not found: {input_file}", file=sys.stderr)
        return 1

    if not input_file.read_text(encoding="utf-8").strip():
        print(f"error: {input_file.name} is empty, paste the input first", file=sys.stderr)
        return 1

    label = "TEST" if use_test else "PUZZLE"
    print(f"[{label}] {day_dir.parent.name} {day_dir.name} - {input_file.name}", flush=True)
    # Each solution stays a standalone script; we just hand it the input path.
    return subprocess.run([sys.executable, str(solution), str(input_file)]).returncode


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run or set up an Advent of Code day.")
    parser.add_argument("year", type=int, help="for example 2025")
    parser.add_argument("day", type=int, help="1 to 25")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "-t", "--test", action="store_true",
        help="use test_input.txt instead of input.txt",
    )
    mode.add_argument(
        "-n", "--new", action="store_true",
        help="create the day folder with a starter solution.py and test_input.txt",
    )
    args = parser.parse_args(argv)
    if not 1 <= args.day <= 25:
        parser.error("day must be between 1 and 25")

    day_dir = ROOT / str(args.year) / f"day-{args.day:02d}"
    if args.new:
        return create_day(day_dir)
    return run_day(day_dir, args.test)


if __name__ == "__main__":
    sys.exit(main())
