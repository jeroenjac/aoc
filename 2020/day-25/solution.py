import sys
from pathlib import Path
from typing import List, Tuple

# check_input.py lives in the repo root, which is not on sys.path when this
# script runs from its own folder. Add the root (two levels up) first.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from check_input import read_lines  # noqa: E402

MODULUS = 20201227
SUBJECT = 7
HERE = Path(__file__).resolve().parent


def parse_input(lines: List[str]) -> Tuple[int, int]:
    """Return (card public key, door public key)."""
    numbers = [int(line) for line in lines if line.strip()]
    if len(numbers) != 2:
        raise ValueError(f"expected 2 public keys, found {len(numbers)}")
    return numbers[0], numbers[1]


def find_loop_size(public_key: int) -> int:
    """Find the loop size by repeating the transform until we hit the key."""
    value = 1
    for loop_size in range(1, MODULUS):
        value = value * SUBJECT % MODULUS
        if value == public_key:
            return loop_size
    raise ValueError(f"no loop size found for public key {public_key}")


def transform(subject: int, loop_size: int) -> int:
    """Apply the handshake transform: subject ** loop_size mod MODULUS."""
    return pow(subject, loop_size, MODULUS)


def solve_part1(lines: List[str]) -> int:
    card_key, door_key = parse_input(lines)
    # One loop size is enough: the other device's public key does the rest.
    card_loop = find_loop_size(card_key)
    return transform(door_key, card_loop)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input.txt"
    lines = read_lines(path)
    print(f"Part 1: {solve_part1(lines)}")


if __name__ == "__main__":
    main()
