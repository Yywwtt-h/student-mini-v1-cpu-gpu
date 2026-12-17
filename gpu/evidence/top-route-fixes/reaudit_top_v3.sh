#!/bin/bash
set -euo pipefail
ROOT=/home/ywt/gpu-resignoff/sources
TOP=$ROOT/build/student-mini/gpu-top-v3
PART=$ROOT/build/student-mini/gpu-quadrant-partition/a56e4ac60564c6d727d729a45632511fa6f87a7c655abf880f67f55440c08cd5/completion.json
PRIOR=$ROOT/build/student-mini/platform-physical/794b653968028600ae4d6fc613579fc31d5349e2d85a02fa0f09448f6d589738
python3 "$ROOT/scripts/run_student_mini_platform_physical.py" \
  --platform gpu --config "$TOP/config.mk" --parent "$PART" \
  --expected-macros 4 --timeout 3600 --reaudit "$PRIOR" "$@"
