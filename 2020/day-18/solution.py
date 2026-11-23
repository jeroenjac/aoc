import operator
import re
import sys
from pathlib import Path
from typing import Dict, List

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

HERE = Path(__file__).resolve().parent

OPERATIONS = {"+": operator.add, "*": operator.mul}

# Higher number binds tighter. This is the ONLY difference between the parts.
PART1_PRECEDENCE = {"+": 1, "*": 1}  # equal precedence: strictly left to right
PART2_PRECEDENCE = {"+": 2, "*": 1}  # addition before multiplication


def evaluate(expression: str, precedence: Dict[str, int]) -> int:
    """Evaluate an expression with the given operator precedence (precedence climbing)."""
    tokens = re.findall(r"\d+|[+*()]", expression)
    position = 0

    def parse_operand() -> int:
        nonlocal position
        token = tokens[position]
        position += 1
        if token == "(":
            value = parse(1)
            position += 1  # skip the closing ")"
            return value
        return int(token)

    def parse(min_precedence: int) -> int:
        nonlocal position
        value = parse_operand()
        # ")" is not in the dict, so it gets precedence 0 and ends the loop.
        while position < len(tokens) and precedence.get(tokens[position], 0) >= min_precedence:
            symbol = tokens[position]
            position += 1
            # precedence + 1 on the right-hand side makes operators left-associative
            right = parse(precedence[symbol] + 1)
            value = OPERATIONS[symbol](value, right)
        return value

    return parse(1)


def solve(lines: List[str], precedence: Dict[str, int]) -> int:
    return sum(evaluate(line, precedence) for line in lines if line.strip())


def solve_part1(lines: List[str]) -> int:
    return solve(lines, PART1_PRECEDENCE)


def solve_part2(lines: List[str]) -> int:
    return solve(lines, PART2_PRECEDENCE)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
