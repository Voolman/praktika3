"""Tests for JSON assembly parsing and field validation."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from assembler import assemble


class AssemblerTests(unittest.TestCase):
    """Check supported operations and invalid operands."""

    def assemble_data(self, data):
        """Write temporary source and return assembled instructions."""
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "program.json"
            source.write_text(json.dumps(data), encoding="utf-8")
            return assemble(source)

    def test_all_specification_operations(self):
        data = [
            {"op": "load_const", "register": 6, "constant": 615},
            {"op": "read_mem", "offset": 244, "destination": 2, "base": 2},
            {"op": "store_mem", "source": 1, "address_register": 0},
            {"op": "xor", "base": 0, "destination": 7, "offset": 29},
        ]
        result = self.assemble_data(data)
        self.assertEqual([item.opcode for item in result], [20, 31, 0, 25])
        self.assertEqual([item.size for item in result], [3, 3, 2, 3])

    def test_rejects_out_of_range_value(self):
        with self.assertRaisesRegex(ValueError, "range"):
            self.assemble_data([
                {"op": "load_const", "register": 8, "constant": 1}
            ])

    def test_rejects_missing_field(self):
        with self.assertRaisesRegex(ValueError, "fields mismatch"):
            self.assemble_data([{"op": "xor", "base": 0}])


if __name__ == "__main__":
    unittest.main()
