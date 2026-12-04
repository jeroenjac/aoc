import sys
from pathlib import Path
from typing import List

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent


def min_instructions(barcode: str) -> int:
    """Smallest period whose residue classes each hold at most one known color."""
    for period in range(1, len(barcode) + 1):
        if all(len(set(barcode[start::period]) - {"?"}) <= 1 for start in range(period)):
            return period
    return 0  # empty barcode


def solve_part1(barcodes: list[str]) -> int:
    return sum(min_instructions(barcode) for barcode in barcodes)


def solve_part2(barcodes: list[str]) -> int:
    return min_instructions("".join(barcodes))


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")

if __name__ == "__main__":
    main()
