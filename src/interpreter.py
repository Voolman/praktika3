"""Interpreter for the educational VM instruction set."""

import argparse
import csv
import sys
from pathlib import Path

from codec import (
    MAX_BYTE_VALUE,
    MIN_BYTE_VALUE,
    decode_header,
    decode_instruction,
)


MIN_MEMORY_ADDRESS = 0


class VirtualMachine:
    """Execute machine code against one unified byte-addressed memory."""

    def __init__(self, program: bytes, memory_size: int = 65536):
        self.memory = [0] * memory_size
        self.memory[:len(program)] = program
        self.registers = [0] * 8
        self.program = program
        self.pc = 0

    def execute_one(self, operation: str, fields: dict[str, int]) -> None:
        """Execute one decoded instruction and update registers or memory."""
        if operation == "load_const":
            self.registers[fields["B"]] = fields["C"]
        elif operation == "read_mem":
            address = self.registers[fields["D"]] + fields["B"]
            self.registers[fields["C"]] = self.memory[address]
        elif operation == "store_mem":
            address = self.registers[fields["C"]]
            self.memory[address] = self.registers[fields["B"]]
        elif operation == "xor":
            address = self.registers[fields["B"]] + fields["D"]
            self.registers[fields["C"]] ^= self.memory[address]

    def run(self) -> None:
        """Execute instructions until the input bytes are consumed."""
        while self.pc < len(self.program):
            first_byte = self.memory[self.pc]
            if not MIN_BYTE_VALUE <= first_byte <= MAX_BYTE_VALUE:
                raise ValueError("Instruction byte is outside the byte range")
            _, size = decode_header(first_byte)
            instruction = self.memory[self.pc:self.pc + size]
            if any(
                not MIN_BYTE_VALUE <= byte <= MAX_BYTE_VALUE
                for byte in instruction
            ):
                raise ValueError("Instruction byte is outside the byte range")
            fields, _ = decode_instruction(bytes(instruction), 0)
            operation = fields.pop("op")
            self.execute_one(operation, fields)
            self.pc += size


def write_csv(memory: list[int], path: str, start: int, end: int) -> None:
    """Write the inclusive selected memory range as address/value CSV."""
    if start < MIN_MEMORY_ADDRESS or end < start or end >= len(memory):
        raise ValueError("Invalid dump range")
    with Path(path).open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["address", "value"])
        writer.writerows((address, memory[address])
                         for address in range(start, end + 1))


def parse_args() -> argparse.Namespace:
    """Parse input program, dump destination, and inclusive address bounds."""
    parser = argparse.ArgumentParser(description="Run a binary UVM program")
    parser.add_argument("program")
    parser.add_argument("dump")
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    return parser.parse_args()


def main() -> int:
    """Run program and write a CSV memory dump."""
    args = parse_args()
    try:
        program = Path(args.program).read_bytes()
        machine = VirtualMachine(program)
        machine.run()
        write_csv(machine.memory, args.dump, args.start, args.end)
    except (OSError, ValueError, IndexError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Executed {machine.pc} bytes; dump: {args.dump}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
