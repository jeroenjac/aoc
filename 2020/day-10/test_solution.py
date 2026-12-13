import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))  # repo root, for check_input.py

from check_input import read_lines  # noqa: E402
from solution import (  # noqa: E402
    count_arrangements,
    count_jolt_differences,
    parse_adapters,
    solve_part1,
    solve_part2,
)

LARGER_EXAMPLE = [
    28, 33, 18, 42, 31, 14, 46, 20, 48, 47, 24, 23, 49, 45, 19,
    38, 39, 11, 1, 32, 25, 35, 8, 17, 7, 9, 4, 2, 34, 10, 3,
]


class TestSolution(unittest.TestCase):
    def test_small_example_from_file(self):
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(solve_part1(lines), 35)

    def test_small_example_differences(self):
        adapters = parse_adapters(read_lines(HERE / "test_input.txt"))
        self.assertEqual(count_jolt_differences(adapters), (7, 5))

    def test_larger_example_differences(self):
        self.assertEqual(count_jolt_differences(LARGER_EXAMPLE), (22, 10))

    def test_larger_example_part1(self):
        self.assertEqual(count_jolt_differences(LARGER_EXAMPLE)[0]
                          * count_jolt_differences(LARGER_EXAMPLE)[1], 220)

    def test_empty_adapter_list(self):
        # No adapters: chain is just outlet (0) -> device (0 + 3).
        self.assertEqual(count_jolt_differences([]), (0, 1))

    def test_small_example_part2_from_file(self):
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(solve_part2(lines), 8)

    def test_larger_example_part2(self):
        self.assertEqual(count_arrangements(LARGER_EXAMPLE), 19208)

    def test_custom_small_example_part2(self):
        # Adapters {1, 2, 3}, device joltage = 3 + 3 = 6.
        # Every valid chain from 0 to 3 can be found by hand:
        #   0-1-2-3, 0-1-3, 0-2-3, 0-3  -> 4 chains.
        # The final hop 3 -> 6 (diff 3) is always allowed and adds no
        # branching, so the total number of arrangements is also 4.
        self.assertEqual(count_arrangements([1, 2, 3]), 4)


if __name__ == "__main__":
    unittest.main()
