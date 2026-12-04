"""Encode and decode instructions using the variant 6 bit layout."""

from isa import Instruction, SPECS


MIN_BYTE_VALUE = 0
MAX_BYTE_VALUE = 255


FIELD_SHIFTS = {
    "load_const": (5, 8),
    "read_mem": (5, 15, 18),
    "store_mem": (5, 8),
    "xor": (5, 8, 11),
}


def encode_instruction(instruction: Instruction) -> bytes:
    """Encode one validated instruction as little-endian bytes."""
    value = instruction.opcode
    for (_, operand), shift in zip(
        instruction.operands, FIELD_SHIFTS[instruction.operation]
    ):
        value |= operand << shift
    return value.to_bytes(instruction.size, byteorder="little")


def encode_program(instructions: list[Instruction]) -> bytes:
    """Encode a list of instructions into a binary program."""
    return b"".join(encode_instruction(item) for item in instructions)


def decode_header(first_byte: int) -> tuple[str, int]:
    """Identify an operation and its encoded size from its opcode."""
    opcode = first_byte & 0x1F
    for operation, spec in SPECS.items():
        if spec.opcode == opcode:
            return operation, spec.size
    raise ValueError(f"Unknown opcode {opcode}")


def decode_instruction(data: bytes, position: int) -> tuple[dict, int]:
    """Decode one instruction and return its fields and next offset."""
    operation, size = decode_header(data[position])
    if position + size > len(data):
        raise ValueError("Truncated instruction at end of program")
    value = int.from_bytes(data[position:position + size], "little")
    shifts = FIELD_SHIFTS[operation]
    spec = SPECS[operation]
    fields = {"A": spec.opcode}
    for index, (name, width) in enumerate(spec.fields):
        fields[chr(66 + index)] = (value >> shifts[index]) & ((1 << width) - 1)
    return {"op": operation, **fields}, position + size
