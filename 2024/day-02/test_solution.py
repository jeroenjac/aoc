import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))  # repo root, for check_input.py

from check_input import read_lines  # noqa: E402
from solution import is_safe, is_safe_with_dampener, solve_part1, solve_part2  # noqa: E402


class TestIsSafe(unittest.TestCase):
    def test_all_decreasing_small_steps(self):
        self.assertTrue(is_safe([7, 6, 4, 2, 1]))

    def test_increase_too_large(self):
        self.assertFalse(is_safe([1, 2, 7, 8, 9]))

    def test_direction_changes(self):
        self.assertFalse(is_safe([1, 3, 2, 4, 5]))

    def test_equal_levels_not_safe(self):
        self.assertFalse(is_safe([8, 6, 4, 4, 1]))

    def test_all_increasing_small_steps(self):
        self.assertTrue(is_safe([1, 3, 6, 7, 9]))


class TestIsSafeWithDampener(unittest.TestCase):
    def test_removing_one_level_fixes_it(self):
        self.assertTrue(is_safe_with_dampener([1, 3, 2, 4, 5]))

    def test_still_unsafe_after_any_single_removal(self):
        self.assertFalse(is_safe_with_dampener([1, 2, 7, 8, 9]))


class TestSolution(unittest.TestCase):
    def test_example_part1(self):
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(solve_part1(lines), 2)

    def test_example_part2(self):
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(solve_part2(lines), 4)


if __name__ == "__main__":
    unittest.main()
