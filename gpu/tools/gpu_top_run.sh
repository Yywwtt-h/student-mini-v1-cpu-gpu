#!/bin/bash
# Route the assembled hierarchical top with the four accepted blocks.
set -euo pipefail
ROOT=/home/ywt/gpu-resignoff/sources
TOP=$ROOT/build/student-mini/gpu-top-v1
PART=$ROOT/build/student-mini/gpu-quadrant-partition/a56e4ac60564c6d727d729a45632511fa6f87a7c655abf880f67f55440c08cd5/completion.json
test -s "$TOP/config.mk" || { echo "missing $TOP/config.mk; run gpu_top_prepare.sh first" >&2; exit 1; }
test -s "$PART" || { echo "missing partition $PART" >&2; exit 1; }
python3 "$ROOT/scripts/run_student_mini_platform_physical.py" \
  --platform gpu --config "$TOP/config.mk" --parent "$PART" \
  --expected-macros 4 --timeout 21600
