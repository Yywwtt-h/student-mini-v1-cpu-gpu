#!/bin/bash
# Route top on the 10000 um layout aligned to the 27.2 um met5 power stripe grid;
# skip post-route antenna rounds for now so finish/SPEF/STA are produced (antenna residual reported).
set -euo pipefail
ROOT=/home/ywt/gpu-resignoff/sources
TOP=$ROOT/build/student-mini/gpu-top-v3
PART=$ROOT/build/student-mini/gpu-quadrant-partition/a56e4ac60564c6d727d729a45632511fa6f87a7c655abf880f67f55440c08cd5/completion.json
test -s "$TOP/config.mk" || { echo "missing $TOP/config.mk" >&2; exit 1; }
test -s "$PART" || { echo "missing partition $PART" >&2; exit 1; }
python3 "$ROOT/scripts/run_student_mini_platform_physical.py" \
  --platform gpu --config "$TOP/config.mk" --parent "$PART" \
  --expected-macros 4 --timeout 21600 --antenna-rounds 0 "$@"
