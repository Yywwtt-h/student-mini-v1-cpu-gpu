#!/bin/bash
# Build the P2 fast-numeric GPU mapped-core RTL work tree.
# Run inside WSL from the prepared GPU environment.
set -euo pipefail
REPO=${REPO:-/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu}
SRC=${SRC:-/home/ywt/gpu-resignoff/sources}
BOUNDARY=${BOUNDARY:-/home/ywt/gpu-resignoff/gate-replay/boundary-icache-timing}
P2C="$REPO/gpu/optimizations/p2-gpu-fast-numeric/student_mini_scalar_p2.c"
cp "$SRC/software/student_mini_scalar.c" /home/ywt/gpu-resignoff/p3-parent-student_mini_scalar.c
cp "$P2C" "$SRC/software/student_mini_scalar.c"
cd "$SRC"
sha256sum software/student_mini_scalar.c
INPUT=$(python3 scripts/export_student_mini_input.py --vectors data/golden/vectors.jsonl \
  --output build/student-mini/input-images | python3 -c 'import json,sys; print(json.load(sys.stdin)["work"])')
echo "INPUT=$INPUT"
FUNC=$(python3 scripts/prepare_student_mini_gpu_fault.py --input-dir "$INPUT" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["work"])')
echo "FUNC=$FUNC"
python3 scripts/run_student_mini_gpu_platform_rtl.py build \
  --boundary "$BOUNDARY" --functional "$FUNC" | tee /tmp/gpu_p2_build.json
WORK=$(python3 -c 'import json; print(json.load(open("/tmp/gpu_p2_build.json"))["work"])')
echo "$WORK" > /home/ywt/gpu-resignoff/p2-gpu-work.txt
echo "WORK=$WORK"
