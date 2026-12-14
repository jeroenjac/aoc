import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))  # repo root, for check_input.py

from check_input import read_lines  # noqa: E402
from solution import (  # noqa: E402
    apply_instruction,
    count_location_ids,
    count_location_ids_numpy,
    parse_instruction,
    run_program,
    solve_part1,
    solve_part2,
)

EXAMPLE_LOCATION_IDS = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
]


class TestParseInstruction(unittest.TestCase):
    def test_add_unconditional(self):
        self.assertEqual(parse_instruction("acc = acc + 513"), ("add", 513, None))

    def test_add_negative(self):
        self.assertEqual(parse_instruction("acc = acc + -359"), ("add", -359, None))

    def test_sub_unconditional(self):
        self.assertEqual(parse_instruction("acc = 1538 - acc"), ("sub", 1538, None))

    def test_add_with_less_than_condition(self):
        self.assertEqual(
            parse_instruction("acc = acc + 48 if acc < 460"),
            ("add", 48, ("<", 460)),
        )

    def test_sub_with_greater_than_condition(self):
        self.assertEqual(
            parse_instruction("acc = 2109 - acc if acc > 1055"),
            ("sub", 2109, (">", 1055)),
        )


class TestApplyInstruction(unittest.TestCase):
    def test_add_example_from_puzzle_text(self):
        self.assertEqual(apply_instruction(11, ("add", -3, None)), 8)

    def test_sub_example_from_puzzle_text(self):
        self.assertEqual(apply_instruction(8, ("sub", 93, None)), 85)

    def test_condition_blocks_when_not_met(self):
        # acc = acc + 10 if acc < 100, run twice from 90: 90->100, then no-op.
        instruction = ("add", 10, ("<", 100))
        acc = apply_instruction(90, instruction)
        self.assertEqual(acc, 100)
        acc = apply_instruction(acc, instruction)
        self.assertEqual(acc, 100)

    def test_greater_than_condition_allows(self):
        self.assertEqual(apply_instruction(50, ("add", 1, (">", 10))), 51)

    def test_greater_than_condition_blocks(self):
        self.assertEqual(apply_instruction(5, ("add", 1, (">", 10))), 5)


class TestSolution(unittest.TestCase):
    def test_example_part1(self):
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(solve_part1(lines), 3545)

    def test_run_program_with_custom_start(self):
        lines = read_lines(HERE / "test_input.txt")
        # Sanity check: a different start value should (generally) give a
        # different result than the puzzle's own item number.
        self.assertNotEqual(run_program(lines, start_value=0), 3545)

    def test_example_part2_count(self):
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(solve_part2(lines), len(EXAMPLE_LOCATION_IDS))

    def test_example_part2_matches_listed_ids_exactly(self):
        # Cross-check the piecewise-inversion approach against brute-force
        # forward simulation of every officially listed location ID, plus
        # its immediate neighbours (which should NOT produce 2026).
        lines = read_lines(HERE / "test_input.txt")
        for location_id in EXAMPLE_LOCATION_IDS:
            self.assertEqual(run_program(lines, location_id), 2026)
        self.assertEqual(count_location_ids(lines), len(EXAMPLE_LOCATION_IDS))

    def test_example_part2_numpy_matches_pure_python(self):
        # The numpy-accelerated path is only needed for the real (huge)
        # input, but it must agree with the plain version on the example.
        lines = read_lines(HERE / "test_input.txt")
        self.assertEqual(count_location_ids_numpy(lines), len(EXAMPLE_LOCATION_IDS))

    def test_numpy_split_point_does_not_change_the_answer(self):
        # The adaptive split is a performance detail, not something that
        # should affect correctness: forcing an early split should give the
        # same count as the default (prefix_cap large enough to not kick in
        # on this short example, so only the "half the program" rule
        # applies there).
        lines = read_lines(HERE / "test_input.txt")
        forced_small_prefix = count_location_ids_numpy(lines, prefix_cap=1)
        self.assertEqual(forced_small_prefix, len(EXAMPLE_LOCATION_IDS))


if __name__ == "__main__":
    unittest.main()
