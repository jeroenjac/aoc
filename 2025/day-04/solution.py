import sys
from pathlib import Path
from typing import List

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent


def parse_grid(lines: List[str]) -> List[str]:
    width = len(lines[0])
    border = "." * (width + 2)
    return [border] + ["." + line + "." for line in lines] + [border]


def count_neighbours(grid, x, y) -> int:
    boxes = 0
    if (grid[y-1][x-1]) == "@":
        boxes += 1
    if (grid[y-1][x]) == "@":
        boxes += 1
    if (grid[y-1][x+1]) == "@":
        boxes += 1
    if (grid[y][x-1]) == "@":
        boxes += 1
    if (grid[y][x+1]) == "@":
        boxes += 1
    if (grid[y+1][x-1]) == "@":
        boxes += 1
    if (grid[y+1][x]) == "@":
        boxes += 1
    if (grid[y+1][x+1]) == "@":
        boxes += 1
    return boxes


def solve_part1(grid: List[str]) -> int:
    forklift_access = 0
    for y in range(1, len(grid) - 1):
        for x in range(1, len(grid[0]) - 1):
            if grid[y][x] == "@":
                neighbours = count_neighbours(grid, x, y)
                if neighbours < 4:  # voorwaarde uit de puzzeltekst
                    forklift_access += 1
    return forklift_access


def solve_part2(grid: List[str]) -> int:
    cells = [list(row) for row in grid]
    removed = 0
    while True:
        accessible = [
            (x, y)
            for y in range(1, len(cells) - 1)
            for x in range(1, len(cells[0]) - 1)
            if cells[y][x] == "@" and count_neighbours(cells, x, y) < 4
        ]
        if not accessible:
            return removed
        for x, y in accessible:
            cells[y][x] = "."
        removed += len(accessible)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    grid = parse_grid(lines)
    print(f"Part 1: {solve_part1(grid)}")
    print(f"Part 2: {solve_part2(grid)}")


if __name__ == "__main__":
    main()
