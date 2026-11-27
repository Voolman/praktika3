"""End-to-end vector XOR task verification."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assembler import assemble
from codec import encode_program
from interpreter import VirtualMachine


class VectorTests(unittest.TestCase):
    """Ensure each element is XORed and written into the second vector."""

    def test_eight_element_vectors(self):
        root = Path(__file__).resolve().parents[1]
        instructions = assemble(root / "examples" / "vector_xor.json")
        machine = VirtualMachine(encode_program(instructions))
        machine.run()
        expected = [12 ^ 3, 34 ^ 5, 56 ^ 7, 78 ^ 9,
                    90 ^ 11, 123 ^ 13, 145 ^ 15, 200 ^ 17]
        self.assertEqual(machine.memory[400:408], expected)


if __name__ == "__main__":
    unittest.main()
