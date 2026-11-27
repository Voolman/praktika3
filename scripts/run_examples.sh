#!/usr/bin/env sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
OUT="$ROOT/examples/dumps"
mkdir -p "$OUT"
python3 "$ROOT/src/assemble.py" "$ROOT/examples/copy.json" \
    "$OUT/copy.bin"
python3 "$ROOT/src/interpreter.py" "$OUT/copy.bin" \
    "$OUT/copy.csv" 100 102
python3 "$ROOT/src/assemble.py" "$ROOT/examples/xor.json" \
    "$OUT/xor.bin"
python3 "$ROOT/src/interpreter.py" "$OUT/xor.bin" \
    "$OUT/xor.csv" 230 230
python3 "$ROOT/src/assemble.py" "$ROOT/examples/vector_xor.json" \
    "$OUT/vector_xor.bin"
python3 "$ROOT/src/interpreter.py" "$OUT/vector_xor.bin" \
    "$OUT/vector_xor.csv" 400 407
