import sys
from pathlib import Path

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

MAX_PRESSES = 3
MAX_DISPLAY_VALUE = 9999  # screen can show at most four digits
HERE = Path(__file__).resolve().parent


def parse_buttons(line: str) -> list[str]:
    """Convert a line like '[9] [*9] [1->9]' to ['9', '*9', '1->9']."""
    return [token.strip("[]") for token in line.split()]


def apply_button(value: int, button: str) -> int:
    """Apply one button press to the displayed value."""
    if button == "oct":
        digits = oct(value)[2:] if value != 0 else "0"
        return int(digits) if digits else 0
    if button == "bksp":
        digits = str(value)[:-1]
        return int(digits) if digits else 0
    if "->" in button:
        source, target = button.split("->")
        digits = str(value).replace(source, target)
        return int(digits) if digits else 0
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    return int(str(value) + button)  # plain number: append its digits


def reachable_numbers(buttons: list[str], max_presses: int = MAX_PRESSES) -> set[int]:
    """All values reachable from 0 with at most max_presses button presses."""
    reachable = {0}
    frontier = {0}
    for _ in range(max_presses):
        frontier = {apply_button(value, button) for value in frontier for button in buttons}
        reachable |= frontier
    return reachable


def solve_part1(lines: list[str]) -> int:
    buttons = parse_buttons(lines[0])
    return sum(reachable_numbers(buttons))


def apply_button_capped(value: int, button: str, max_value: int = MAX_DISPLAY_VALUE) -> int:
    """Apply a button, but a press that would exceed max_value does nothing."""
    new_value = apply_button(value, button)
    return new_value if new_value <= max_value else value


def reachable_numbers_unbounded(
    buttons: list[str], max_value: int = MAX_DISPLAY_VALUE
) -> set[int]:
    """All values reachable from 0 with any number of button presses.

    The display is capped at max_value, so the state space is finite. Keep
    expanding the frontier until a full pass adds no new values.
    """
    reachable = {0}
    frontier = {0}
    while frontier:
        frontier = {
            apply_button_capped(value, button, max_value)
            for value in frontier
            for button in buttons
        } - reachable
        reachable |= frontier
    return reachable


def solve_part2(lines: list[str]) -> int:
    buttons = parse_buttons(lines[0])
    return sum(reachable_numbers_unbounded(buttons))


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
