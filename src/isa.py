"""Instruction definitions and field validation for the educational VM."""

from __future__ import annotations

from dataclasses import dataclass


MIN_OPERAND_VALUE = 0


@dataclass(frozen=True)
class OperationSpec:
    """Describe an instruction's opcode, field widths, and byte length."""

    opcode: int
    fields: tuple[tuple[str, int], ...]
    size: int


SPECS = {
    "load_const": OperationSpec(
        20, (("register", 3), ("constant", 15)), 3
    ),
    "read_mem": OperationSpec(
        31, (("offset", 10), ("destination", 3), ("base", 3)), 3
    ),
    "store_mem": OperationSpec(
        0, (("source", 3), ("address_register", 3)), 2
    ),
    "xor": OperationSpec(
        25, (("base", 3), ("destination", 3), ("offset", 10)), 3
    ),
}


@dataclass(frozen=True)
class Instruction:
    """Hold one validated instruction and its ordered operands."""

    operation: str
    opcode: int
    operands: tuple[tuple[str, int], ...]
    size: int

    def as_dict(self) -> dict[str, int | str]:
        """Return a serializable representation for diagnostics."""
        return {"op": self.operation, **dict(self.operands)}


def _require_instruction(raw: object, index: int) -> dict:
    """Return an instruction object or raise a readable validation error."""
    if not isinstance(raw, dict):
        raise ValueError(f"Instruction {index} must be a JSON object")
    operation = raw.get("op")
    if not isinstance(operation, str) or operation not in SPECS:
        message = f"Instruction {index}: unknown operation {operation!r}"
        raise ValueError(message)

    return raw


def _validate_fields(raw: dict, operation: str, index: int) -> None:
    """Ensure the instruction has exactly the fields in its specification."""
    spec = SPECS[operation]
    expected = {name for name, _ in spec.fields} | {"op"}
    actual = set(raw)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        message = f"Instruction {index} fields mismatch; "
        raise ValueError(message + f"missing={missing}, extra={extra}")


def _read_operands(raw: dict, operation: str, index: int) -> tuple:
    """Validate integer operands and return them in specification order."""
    spec = SPECS[operation]
    operands = []
    for name, width in spec.fields:
        value = raw[name]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"Instruction {index}: {name} must be an integer")
        maximum = (1 << width) - 1
        if value < MIN_OPERAND_VALUE or value > maximum:
            raise ValueError(
                f"Instruction {index}: {name} must be in range 0..{maximum}"
            )
        operands.append((name, value))

    return tuple(operands)


def build_instruction(raw: object, index: int) -> Instruction:
    """Validate one decoded JSON object and construct its instruction."""
    raw = _require_instruction(raw, index)
    operation = raw["op"]
    _validate_fields(raw, operation, index)
    operands = _read_operands(raw, operation, index)
    spec = SPECS[operation]
    return Instruction(operation, spec.opcode, operands, spec.size)
