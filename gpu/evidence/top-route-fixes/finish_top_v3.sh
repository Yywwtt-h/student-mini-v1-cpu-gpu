#!/bin/bash
set -euo pipefail
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
W=/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/794b653968028600ae4d6fc613579fc31d5349e2d85a02fa0f09448f6d589738
V=student-mini-gpu-final-794b653968028600
cd "$FLOW"
env STUDENT_MINI_DRT_BATCH_SIZE=64 \
  nice -n 10 make DESIGN_CONFIG="$W/config.mk" FLOW_VARIANT="$V" NUM_CORES=2 \
  OPENROAD_EXE=/home/ywt/.local/bin/openroad-drtbatch \
  YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys \
  COURSE_ROOT=/home/ywt/gpu-resignoff/sources GDS_FINAL_FILE= finish \
  > "$W/make-finish.log" 2>&1
echo FINISH_OK
