import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))  # repo root, for check_input.py

from check_input import read_lines  # noqa: E402
from solution import (  # noqa: E402
    apply_button,
    apply_button_capped,
    parse_buttons,
    reachable_numbers,
    reachable_numbers_unbounded,
    solve_part1,
    solve_part2,
)

EXAMPLE_BUTTONS = ["9", "*9", "/2", "1->9", "oct", "bksp"]

EXAMPLE_REACHABLE = {
    0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99,
    119, 121, 143, 729, 819, 891, 999,
}


class TestParseButtons(unittest.TestCase):
    def test_parses_example_line(self):
        line = "[9] [*9] [/2] [1->9] [oct] [bksp]"
        self.assertEqual(parse_buttons(line), EXAMPLE_BUTTONS)


class TestApplyButton(unittest.TestCase):
    def test_append_digit(self):
        self.assertEqual(apply_button(9, "9"), 99)

    def test_multiply(self):
        self.assertEqual(apply_button(9, "*9"), 81)

    def test_divide_rounds_down(self):
        self.assertEqual(apply_button(81, "/2"), 40)

    def test_replace_digit(self):
        self.assertEqual(apply_button(119, "1->9"), 999)

    def test_replace_digit_without_match_is_unchanged(self):
        self.assertEqual(apply_button(40, "1->9"), 40)

    def test_oct_of_zero(self):
        self.assertEqual(apply_button(0, "oct"), 0)

    def test_oct_of_nonzero(self):
        self.assertEqual(apply_button(9, "oct"), 11)

    def test_bksp_removes_last_digit(self):
        self.assertEqual(apply_button(99, "bksp"), 9)

    def test_bksp_on_single_digit_gives_zero(self):
        self.assertEqual(apply_button(9, "bksp"), 0)


class TestReachableNumbers(unittest.TestCase):
    def test_example_matches_official_set(self):
        self.assertEqual(reachable_numbers(EXAMPLE_BUTTONS), EXAMPLE_REACHABLE)


class TestApplyButtonCapped(unittest.TestCase):
    def test_multiply_within_cap_applies(self):
        self.assertEqual(apply_button_capped(4096, "*2"), 8192)

    def test_multiply_beyond_cap_is_a_no_op(self):
        self.assertEqual(apply_button_capped(8192, "*2"), 8192)


class TestReachableNumbersUnbounded(unittest.TestCase):
    def test_example_matches_official_sum(self):
        self.assertEqual(sum(reachable_numbers_unbounded(EXAMPLE_BUTTONS)), 35332647)

    def test_custom_small_example(self):
        # Buttons {2, *3}, display capped at 20. Hand-traced:
        #   0 --2--> 2 --2--> (22, capped, no-op) ; 2 --*3--> 6
        #   6 --2--> (62, capped, no-op)          ; 6 --*3--> 18
        #   18 --2--> (182, capped, no-op)        ; 18 --*3--> (54, capped, no-op)
        # Reachable: {0, 2, 6, 18}, sum = 26.
        result = reachable_numbers_unbounded(["2", "*3"], max_value=20)
        self.assertEqual(result, {0, 2, 6, 18})
        self.assertEqual(sum(result), 26)


class TestSolution(unittest.TestCase):
    def test_example_part1(self):
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(solve_part1(lines), 4268)

    def test_example_part2(self):
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(solve_part2(lines), 35332647)


if __name__ == "__main__":
    unittest.main()
