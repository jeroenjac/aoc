import argparse
import sys
from pathlib import Path
from typing import List, Optional, Sequence, Union


def read_lines(path: Union[str, Path]) -> List[str]:
    """Return the lines of a text file without line endings.
    Raises ValueError if the file is empty or contains only whitespace.
    FileNotFoundError, IsADirectoryError, PermissionError and
    UnicodeDecodeError are passed through from the standard library.
    """
    text = Path(path).read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError(f"file is empty or contains only whitespace: {path}")
    return text.splitlines()
    #return text.split("\n")

def count_lines(lines: List[str]) -> int:
    """Return the number of lines."""
    return len(lines)


def build_summary(path: Union[str, Path], line_count: int) -> str:
    """Build a human-readable summary. Never includes file content."""
    return f"File: {path}\nLines: {line_count}"


def _fail(message: str) -> int:
    """Print an error message to stderr and return the failure exit code."""
    print(f"error: {message}", file=sys.stderr)
    return 1


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Check an Advent of Code input file.")
    parser.add_argument("path", help="path to the input file")
    args = parser.parse_args(argv)

    # Order matters: specific exceptions before their parent classes.
    try:
        lines = read_lines(args.path)
    except FileNotFoundError:
        return _fail(f"file not found: {args.path}")
    except IsADirectoryError:
        return _fail(f"path is not a file: {args.path}")
    except PermissionError:
        return _fail(f"no permission to read: {args.path}")
    except UnicodeDecodeError:  # subclass of ValueError, so it goes first
        return _fail(f"not a valid UTF-8 text file: {args.path}")
    except ValueError:
        return _fail(f"file is empty or contains only whitespace: {args.path}")
    except OSError as error:  # catch-all for other read problems
        return _fail(f"could not read {args.path}: {error.strerror}")

    print(build_summary(args.path, count_lines(lines)))
    return 0


if __name__ == "__main__":
    sys.exit(main())