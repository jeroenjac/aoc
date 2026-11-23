import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, FrozenSet, List, Set, Tuple

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent

Cell = Tuple[int, int]
Shape = FrozenSet[Cell]
Region = Tuple[int, int, List[int]]  # width, height, count per shape index

SHAPE_HEADER = re.compile(r"^(\d+):$")
REGION_LINE = re.compile(r"^(\d+)x(\d+):\s*(.*)$")


# ---------------------------------------------------------------- parsing

def parse(lines: List[str]) -> Tuple[List[Shape], List[Region]]:
    """Split the input into shapes (as sets of cells) and regions."""
    shape_rows: Dict[int, List[str]] = {}
    regions: List[Region] = []
    current = None  # index of the shape we are reading
    for line in lines:
        line = line.strip()
        header = SHAPE_HEADER.match(line)
        region = REGION_LINE.match(line)
        if header:
            current = int(header.group(1))
            shape_rows[current] = []
        elif region:
            current = None
            counts = [int(n) for n in region.group(3).split()]
            regions.append((int(region.group(1)), int(region.group(2)), counts))
        elif line and current is not None:
            shape_rows[current].append(line)
        else:
            current = None  # blank line ends a shape
    shapes = []
    for index in sorted(shape_rows):
        cells = frozenset(
            (r, c)
            for r, row in enumerate(shape_rows[index])
            for c, char in enumerate(row)
            if char == "#"
        )
        shapes.append(cells)
    return shapes, regions


# ------------------------------------------------------------ orientations

def normalize(cells: Set[Cell]) -> Shape:
    """Shift a shape so its top-left corner is at (0, 0)."""
    min_r = min(r for r, _ in cells)
    min_c = min(c for _, c in cells)
    return frozenset((r - min_r, c - min_c) for r, c in cells)


def orientations(shape: Shape) -> List[Shape]:
    """All distinct rotations and flips of a shape (at most 8)."""
    seen: Set[Shape] = set()
    current = set(shape)
    for _ in range(4):
        current = {(c, -r) for r, c in current}  # rotate 90 degrees
        seen.add(normalize(current))
        seen.add(normalize({(r, -c) for r, c in current}))  # flipped
    return sorted(seen, key=sorted)


# ------------------------------------------------------- exact packing search

def build_placements(
    shapes: List[Shape], width: int, height: int
) -> Dict[int, List[Tuple[int, int]]]:
    """Map anchor bit -> list of (shape index, bitmask).

    A placement is a bitmask over the width*height grid (row-major). Its
    anchor is its lowest set bit, which lets the search always decide the
    first free cell next.
    """
    by_anchor: Dict[int, List[Tuple[int, int]]] = {}
    for index, shape in enumerate(shapes):
        for orient in orientations(shape):
            max_r = max(r for r, _ in orient)
            max_c = max(c for _, c in orient)
            for top in range(height - max_r):
                for left in range(width - max_c):
                    mask = 0
                    for r, c in orient:
                        mask |= 1 << ((top + r) * width + left + c)
                    anchor = (mask & -mask).bit_length() - 1
                    by_anchor.setdefault(anchor, []).append((index, mask))
    return by_anchor


def can_pack(shapes: List[Shape], width: int, height: int, counts: List[int]) -> bool:
    """Exact search: can all listed presents be placed without overlap?"""
    area = width * height
    total_cells = sum(n * len(shapes[i]) for i, n in enumerate(counts))
    if total_cells > area:
        return False
    by_anchor = build_placements(shapes, width, height)
    failed: Set[Tuple[int, int, Tuple[int, ...]]] = set()

    def search(filled: int, pos: int, remaining: Tuple[int, ...], slack: int) -> bool:
        if not any(remaining):
            return True
        while pos < area and (filled >> pos) & 1:
            pos += 1
        if pos >= area:
            return False
        # Bits below pos can never matter again, so the memo key ignores them.
        key = (filled >> pos, pos, remaining)
        if key in failed:
            return False
        for index, mask in by_anchor.get(pos, []):
            if remaining[index] and not mask & filled:
                left = remaining[:index] + (remaining[index] - 1,) + remaining[index + 1:]
                if search(filled | mask, pos + 1, left, slack):
                    return True
        if slack > 0 and search(filled | (1 << pos), pos + 1, remaining, slack - 1):
            return True  # leave this cell empty
        failed.add(key)
        return False

    sys.setrecursionlimit(max(sys.getrecursionlimit(), 20000))
    return search(0, 0, tuple(counts), area - total_cells)


# ------------------------------------------------------------ region verdicts

def classify(shapes: List[Shape], region: Region) -> Tuple[bool, str]:
    """Return (fits, method). Cheap checks first, exact search last."""
    width, height, counts = region
    total_pieces = sum(counts)
    total_cells = sum(n * len(shapes[i]) for i, n in enumerate(counts))
    if total_cells > width * height:
        return False, "too many cells"
    # Every shape fits in a k x k box, so whole k x k blocks always suffice.
    k = max(max(max(r for r, _ in s), max(c for _, c in s)) + 1 for s in shapes)
    if (width // k) * (height // k) >= total_pieces:
        return True, "block fit"
    return can_pack(shapes, width, height, counts), "search"


def solve_part1(lines: List[str]) -> int:
    shapes, regions = parse(lines)
    return sum(classify(shapes, region)[0] for region in regions)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    shapes, regions = parse(lines)
    verdicts = [classify(shapes, region) for region in regions]
    print(f"Part 1: {sum(fits for fits, _ in verdicts)}")
    methods = Counter(method for _, method in verdicts)
    print(f"Regions: {len(regions)}, decided by: {dict(methods)}")


if __name__ == "__main__":
    main()
