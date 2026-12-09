#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_synth.log 2>&1
set -x
cd /home/ywt/src/orfs-clean-aabf2a/flow
make synth \
  DESIGN_CONFIG=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk \
  COURSE_ROOT=/home/ywt/gpu-resignoff/sources \
  YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys OPENROAD_EXE=/home/ywt/.local/bin/openroad \
  NUM_CORES=2 FLOW_VARIANT=gpu-flat-fault
echo "GPU_SYNTH_DONE $(date -Is)"
