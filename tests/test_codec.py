"""Specification byte-level regression tests."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assembler import assemble
from codec import encode_instruction


class CodecTests(unittest.TestCase):
    """Compare encodings with the four manual reference sequences."""

    def test_all_reference_bytes(self):
        root = Path(__file__).resolve().parents[1]
        instructions = assemble(root / "examples" / "specification.json")
        expected = [b"\xD4\x67\x02", b"\x9F\x1E\x09",
                    b"\x20\x00", b"\x19\xEF\x00"]
        self.assertEqual([encode_instruction(item) for item in instructions],
                         expected)


if __name__ == "__main__":
    unittest.main()
