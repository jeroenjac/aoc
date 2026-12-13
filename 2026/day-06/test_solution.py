import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))  # repo root, for check_input.py

from check_input import read_lines  # noqa: E402
from solution import (  # noqa: E402
    find_middle_light,
    find_orientation,
    parse_connections,
    reconstruct_coords,
    solve_part1,
)

# A hand-built 3x3 grid, independent from the official example, with an
# easy-to-eyeball layout so the expected centre can be checked by hand:
#   a b c
#   d e f
#   g h i
CUSTOM_GRID_LINES = [
    "a-b", "b-c", "d-e", "e-f", "g-h", "h-i",
    "a-d", "d-g", "b-e", "e-h", "c-f", "f-i",
]

# The same grid, but with the d-g edge left out of the manual, like the
# real puzzle input turned out to have a handful of missing connections.
INCOMPLETE_GRID_LINES = [
    "a-b", "b-c", "d-e", "e-f", "g-h", "h-i",
    "a-d", "b-e", "e-h", "c-f", "f-i",
]


class TestParseConnections(unittest.TestCase):
    def test_single_target(self):
        adjacency = parse_connections(["7-8"])
        self.assertEqual(adjacency, {"7": {"8"}, "8": {"7"}})

    def test_multiple_targets_on_one_line(self):
        adjacency = parse_connections(["5-7,6,2"])
        self.assertEqual(adjacency["5"], {"7", "6", "2"})
        self.assertEqual(adjacency["7"], {"5"})

    def test_connections_merge_across_lines(self):
        adjacency = parse_connections(["1-4,6", "3-1"])
        self.assertEqual(adjacency["1"], {"4", "6", "3"})


class TestReconstructCoords(unittest.TestCase):
    def test_official_example_forms_a_3x3_square(self):
        adjacency = parse_connections(
            ["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"]
        )
        coords = reconstruct_coords(adjacency)
        self.assertEqual(len(coords), 9)
        xs = [x for x, _ in coords.values()]
        ys = [y for _, y in coords.values()]
        self.assertEqual(max(xs) - min(xs), 2)
        self.assertEqual(max(ys) - min(ys), 2)


class TestFindMiddleLight(unittest.TestCase):
    def test_official_example(self):
        adjacency = parse_connections(
            ["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"]
        )
        self.assertEqual(find_middle_light(adjacency), "6")

    def test_custom_3x3_grid(self):
        adjacency = parse_connections(CUSTOM_GRID_LINES)
        self.assertEqual(find_middle_light(adjacency), "e")

    def test_custom_grid_with_a_missing_connection(self):
        # The real puzzle input had a few connections missing from the
        # manual (one light, degree 1, only reachable through a single
        # other light). This checks the reconstruction still finds the
        # correct centre when that happens, instead of only working on a
        # perfectly complete grid.
        adjacency = parse_connections(INCOMPLETE_GRID_LINES)
        self.assertEqual(len(adjacency), 9)
        self.assertEqual(len(adjacency["g"]), 1)  # g only reachable via h
        self.assertEqual(find_middle_light(adjacency), "e")


class TestFindOrientation(unittest.TestCase):
    def test_official_example_orientation(self):
        # From the Part Two text: placing lights 1, 2, 3 at these smaller
        # example coordinates should put light 7 at (12, 22).
        adjacency = parse_connections(
            ["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"]
        )
        coords = reconstruct_coords(adjacency)
        anchors = {"1": (11, 20), "2": (10, 22), "3": (12, 20)}
        matrix, translation = find_orientation(coords, anchors)

        def place(light: str) -> tuple[int, int]:
            a, b, c, d = matrix
            x, y = coords[light]
            return (a * x + b * y + translation[0], c * x + d * y + translation[1])

        self.assertEqual(place("1"), (11, 20))
        self.assertEqual(place("2"), (10, 22))
        self.assertEqual(place("3"), (12, 20))
        self.assertEqual(place("7"), (12, 22))


class TestSolution(unittest.TestCase):
    def test_example_part1(self):
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(solve_part1(lines), 6)


if __name__ == "__main__":
    unittest.main()
