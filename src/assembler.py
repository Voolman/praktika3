"""Parse JSON assembly programs into validated instruction objects."""

import json
from pathlib import Path

from isa import Instruction, build_instruction


def assemble(source: str | Path) -> list[Instruction]:
    """Load a JSON program and translate it into instruction objects."""
    try:
        data = json.loads(Path(source).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Cannot read assembly source: {error}") from error
    if not isinstance(data, list):
        raise ValueError("Program must be a JSON array")
    return [build_instruction(item, index) for index, item in enumerate(data)]
