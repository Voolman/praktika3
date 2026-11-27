"""Command-line frontend for the educational VM assembler."""

import argparse
import sys
from pathlib import Path

from assembler import assemble
from codec import encode_program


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
        machine_code = encode_program(instructions)
        Path(args.output).write_bytes(machine_code)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    if args.test:
        print(" ".join(f"0x{byte:02X}" for byte in machine_code))
    print(f"Assembled {len(instructions)} instructions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
