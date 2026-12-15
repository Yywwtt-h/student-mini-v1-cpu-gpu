#!/bin/bash
# Reproduce the GPU P3 fast-numeric RTL build and 330-record replay.
# Run inside WSL from the prepared GPU source mirror (not the frozen release):
#   bash tools/reproduce_gpu_p3.sh /home/ywt/gpu-resignoff/sources
# The script applies the versioned patch, regenerates the input image hash
# binding, rebuilds the mapped-core RTL kernel, and runs P3 ordinals 660..989.
set -euo pipefail
SRC=${1:-/home/ywt/gpu-resignoff/sources}
REPO=${REPO:-/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu}
PATCH="$REPO/gpu/optimizations/p3-gpu-fast-numeric/patches/0001-p3-gpu-fast-numeric.patch"
BOUNDARY=${BOUNDARY:-/home/ywt/gpu-resignoff/gate-replay/boundary-icache-timing}
if [ ! -d "$BOUNDARY" ]; then
  BOUNDARY="$SRC/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary"
fi
VECTORS="$SRC/data/golden/vectors.jsonl"

cd "$SRC"
if ! grep -q "GPU P3 fast-numeric path" software/student_mini_scalar.c; then
  patch -p1 --forward < "$PATCH"
fi
INPUT=$(python3 scripts/export_student_mini_input.py --vectors "$VECTORS" \
  --output build/student-mini/input-images | python3 -c 'import json,sys; print(json.load(sys.stdin)["work"])')
FUNC=$(python3 scripts/prepare_student_mini_gpu_fault.py --input-dir "$INPUT" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["work"])')
python3 scripts/run_student_mini_gpu_platform_rtl.py build \
  --boundary "$BOUNDARY" --functional "$FUNC" | tee /tmp/gpu_p3_build.json
WORK=$(python3 -c 'import json; print(json.load(open("/tmp/gpu_p3_build.json"))["work"])')
python3 scripts/run_student_mini_gpu_platform_rtl.py run --work "$WORK" \
  --ordinals $(seq 660 989) | tee /tmp/gpu_p3_run.log
echo "WORK=$WORK"
