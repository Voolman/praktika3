"""Command-line frontend for the educational VM assembler."""

import argparse
import json
import sys
from pathlib import Path

from assembler import assemble


def parse_args() -> argparse.Namespace:
    """Parse assembler command-line arguments."""
    parser = argparse.ArgumentParser(description="Assemble a JSON UVM program")
    parser.add_argument("source", help="JSON assembly source path")
    parser.add_argument("output", help="Output file path")
    parser.add_argument("--test", action="store_true", help="Print IR fields")
    return parser.parse_args()


def main() -> int:
    """Assemble source file and report errors in a user-friendly way."""
    args = parse_args()
    try:
        instructions = assemble(args.source)
        payload = [instruction.as_dict() for instruction in instructions]
        Path(args.output).write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8"
        )
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in instructions:
            fields = {"A": instruction.opcode}
            fields.update(
                {chr(66 + index): value for index, (_, value)
                 in enumerate(instruction.operands)}
            )
            print(fields)
    else:
        print(f"Assembled {len(instructions)} instructions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
