from pathlib import Path
from typing import List, Union


def read_lines(path: Union[str, Path]) -> List[str]:
    """Read a file and return its lines. Raises ValueError if it is empty."""
    raise NotImplementedError