"""Integration tests for memory access instructions."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assembler import assemble
from codec import encode_program
from interpreter import VirtualMachine, write_csv


class InterpreterTests(unittest.TestCase):
    """Check load, read, store, and CSV memory output."""

    def test_copy_array(self):
        root = Path(__file__).resolve().parents[1]
        instructions = assemble(root / "examples" / "copy.json")
        machine = VirtualMachine(encode_program(instructions))
        machine.run()
        self.assertEqual(machine.memory[200:203], [12, 34, 56])

    def test_instruction_is_fetched_from_unified_memory(self):
        root = Path(__file__).resolve().parents[1]
        source = root / "examples" / "specification.json"
        instruction = assemble(source)[0]
        program = encode_program([instruction])
        machine = VirtualMachine(program)
        machine.memory[0] = 0x54
        machine.run()
        self.assertEqual(machine.registers[2], 615)
        self.assertEqual(machine.registers[6], 0)

    def test_csv_dump_has_inclusive_range(self):
        machine = VirtualMachine(b"")
        machine.memory[7:10] = [3, 4, 5]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.csv"
            write_csv(machine.memory, str(path), 7, 9)
            self.assertEqual(path.read_text().splitlines(), [
                "address,value", "7,3", "8,4", "9,5"
            ])

    def test_xor_saves_result_to_memory(self):
        root = Path(__file__).resolve().parents[1]
        instructions = assemble(root / "examples" / "xor.json")
        machine = VirtualMachine(encode_program(instructions))
        machine.run()
        self.assertEqual(machine.memory[230], 255)


if __name__ == "__main__":
    unittest.main()
