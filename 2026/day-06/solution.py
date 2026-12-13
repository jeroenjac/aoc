import sys
from pathlib import Path

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent

DIRECTIONS = {(1, 0), (-1, 0), (0, 1), (0, -1)}

Coords = dict[str, tuple[int, int]]


def parse_connections(lines: list[str]) -> dict[str, set[str]]:
    """Build an undirected adjacency map from lines like '5-7,6,2'."""
    adjacency: dict[str, set[str]] = {}
    for line in lines:
        source, targets = line.split("-")
        for target in targets.split(","):
            adjacency.setdefault(source, set()).add(target)
            adjacency.setdefault(target, set()).add(source)
    return adjacency


def _bootstrap_root(adjacency: dict[str, set[str]], root: str) -> Coords:
    """Assign (0, 0) to root and fix the 4 cardinal directions for its
    neighbours. The first neighbour is arbitrarily "east"; the others are
    classified as "perpendicular" (they share a further neighbour with the
    first one, completing a unit square) or, failing that, "opposite".
    """
    neighbours = list(adjacency[root])
    coords: Coords = {root: (0, 0)}
    first = neighbours[0]
    coords[first] = (1, 0)

    perpendicular, opposite = [], None
    for neighbour in neighbours[1:]:
        shares_a_square = (adjacency[neighbour] & adjacency[first]) - {root}
        if shares_a_square:
            perpendicular.append(neighbour)
        else:
            opposite = neighbour

    if perpendicular:
        coords[perpendicular[0]] = (0, 1)
    if opposite is not None:
        coords[opposite] = (-1, 0)
    if len(perpendicular) > 1:
        coords[perpendicular[1]] = (0, -1)
    return coords


def _propagate(adjacency: dict[str, set[str]], coords: Coords) -> Coords:
    """Extend coords to more lights using two local rules, repeated to a
    fixed point:
      - elimination: a light has at most one neighbour per direction, so if
        only one of the 4 directions is still free at a known light, its one
        remaining unresolved neighbour must be in that direction.
      - unit squares: if an unresolved neighbour q of a known light p shares
        a further, already-known neighbour s with another known neighbour r
        of p, then p-r-s-q form a unit square, and direction(p, q) equals
        coords[s] - coords[r].
    """
    changed = True
    while changed:
        changed = False
        for light in list(coords.keys()):
            x, y = coords[light]
            known = {n: coords[n] for n in adjacency[light] if n in coords}
            used_directions = {(nx - x, ny - y) for nx, ny in known.values()}
            for neighbour in adjacency[light]:
                if neighbour in coords:
                    continue
                free_directions = DIRECTIONS - used_directions
                if len(free_directions) == 1:
                    dx, dy = next(iter(free_directions))
                    coords[neighbour] = (x + dx, y + dy)
                    used_directions.add((dx, dy))
                    changed = True
                    continue
                for other, (rx, ry) in known.items():
                    shared = (adjacency[other] & adjacency[neighbour]) - {light}
                    for corner in shared:
                        if corner in coords:
                            dx, dy = coords[corner][0] - rx, coords[corner][1] - ry
                            if (dx, dy) in DIRECTIONS:
                                coords[neighbour] = (x + dx, y + dy)
                                used_directions.add((dx, dy))
                                changed = True
                                break
                    else:
                        continue
                    break
    return coords


def _resolve_boundary_stragglers(adjacency: dict[str, set[str]], coords: Coords) -> Coords:
    """A light on the grid's edge may have one direction with no neighbour
    at all (it points off the grid), which can stall the normal elimination
    rule (2 directions free instead of 1) when one of its other neighbours
    also happens to be missing from the input. Using the bounding box
    already established by the rest of the grid, directions that would
    leave that box can be ruled out too, which is usually enough to finish
    the elimination.
    """
    xs = [x for x, _ in coords.values()]
    ys = [y for _, y in coords.values()]
    x_min, x_max, y_min, y_max = min(xs), max(xs), min(ys), max(ys)

    changed = True
    while changed:
        changed = False
        for light in list(coords.keys()):
            x, y = coords[light]
            used_directions = {
                (coords[n][0] - x, coords[n][1] - y) for n in adjacency[light] if n in coords
            }
            unresolved = [n for n in adjacency[light] if n not in coords]
            if len(unresolved) != 1:
                continue
            in_bounds = {
                (dx, dy)
                for dx, dy in DIRECTIONS - used_directions
                if x_min <= x + dx <= x_max and y_min <= y + dy <= y_max
            }
            if len(in_bounds) == 1:
                dx, dy = next(iter(in_bounds))
                coords[unresolved[0]] = (x + dx, y + dy)
                changed = True
    return coords


def reconstruct_coords(adjacency: dict[str, set[str]]) -> Coords:
    """Place every light on integer (x, y) coordinates, using only the
    wiring (no light knows its own position). An interior light (degree 4)
    is used as the root so both of its axes can be fixed immediately.
    """
    root = next(light for light, neighbours in adjacency.items() if len(neighbours) == 4)
    coords = _bootstrap_root(adjacency, root)
    coords = _propagate(adjacency, coords)
    if len(coords) < len(adjacency):
        coords = _resolve_boundary_stragglers(adjacency, coords)
        coords = _propagate(adjacency, coords)
    return coords


def find_middle_light(adjacency: dict[str, set[str]]) -> str:
    coords = reconstruct_coords(adjacency)
    xs = [x for x, _ in coords.values()]
    ys = [y for _, y in coords.values()]
    middle = (
        min(xs) + (max(xs) - min(xs)) // 2,
        min(ys) + (max(ys) - min(ys)) // 2,
    )
    by_position = {position: light for light, position in coords.items()}
    return by_position[middle]


def solve_part1(lines: list[str]) -> int:
    adjacency = parse_connections(lines)
    return int(find_middle_light(adjacency))


# The puzzle's own coordinate system: these 3 lights must end up exactly
# here once the (arbitrarily oriented) reconstructed grid is flipped and
# rotated into the "real" orientation.
ANCHOR_COORDS = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
TARGET_LIGHT = "2026"

# The 8 symmetries of a square, as 2x2 matrices (a, b, c, d) applied as
# (x, y) -> (a*x + b*y, c*x + d*y): the 4 rotations, each with and without
# a flip.
SYMMETRIES = [
    (1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0),
    (-1, 0, 0, 1), (0, 1, 1, 0), (1, 0, 0, -1), (0, -1, -1, 0),
]


def _apply(matrix: tuple[int, int, int, int], point: tuple[int, int]) -> tuple[int, int]:
    a, b, c, d = matrix
    x, y = point
    return (a * x + b * y, c * x + d * y)


def find_orientation(
    coords: Coords, anchors: dict[str, tuple[int, int]]
) -> tuple[tuple[int, int, int, int], tuple[int, int]]:
    """Find the rotation/flip and translation that places every anchor light
    exactly at its given target coordinates. With 3 non-collinear anchors
    there is exactly one symmetry (out of 8) and one translation that fits
    all of them at once.
    """
    anchor_id, target = next(iter(anchors.items()))
    local = coords[anchor_id]
    for matrix in SYMMETRIES:
        rx, ry = _apply(matrix, local)
        translation = (target[0] - rx, target[1] - ry)
        if all(
            (
                _apply(matrix, coords[light])[0] + translation[0],
                _apply(matrix, coords[light])[1] + translation[1],
            )
            == anchor_target
            for light, anchor_target in anchors.items()
        ):
            return matrix, translation
    raise ValueError("no orientation matches the given anchor lights")


def solve_part2(lines: list[str]) -> str:
    adjacency = parse_connections(lines)
    coords = reconstruct_coords(adjacency)
    matrix, translation = find_orientation(coords, ANCHOR_COORDS)
    x, y = _apply(matrix, coords[TARGET_LIGHT])
    return f"{x + translation[0]},{y + translation[1]}"


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
