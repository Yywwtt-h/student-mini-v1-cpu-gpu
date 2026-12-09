#!/bin/bash
set -e
ROOT=/home/ywt/gpu-resignoff/sources
B=$ROOT/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary
C=$ROOT/build/student-mini/gpu-flat-fault
mkdir -p "$C"
cat > "$C/config.mk" <<EOF
GPU_PROJECT = $B/project-banked.v
GPU_BLACKBOXES = $B/macros-blackboxes.v
export VERILOG_TOP_PARAMS = MEM_PORTS 2 MEM_ADDR_WIDTH 26 MEM_DATA_WIDTH 512 MEM_TAG_WIDTH 10
export DIE_AREA = 0 0 4200 4200
export CORE_AREA = 20 20 4180 4180
export MACRO_PLACEMENT_TCL = $B/macro-placement.tcl
include $ROOT/ppa/designs/gpu-vortex-b0/common.mk
export NUM_CORES = 2
export VERILOG_FILES := \$(filter-out \$(COURSE_ROOT)/shared/rtl/vortex_physical_top.sv,\$(VERILOG_FILES)) $B/vortex_physical_top.sv $B/gpu_status_command_adapter.sv $B/gpu_fault_memory_adapter.sv
EOF
cat "$C/config.mk"
