from pathlib import Path
from typing import List, Union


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