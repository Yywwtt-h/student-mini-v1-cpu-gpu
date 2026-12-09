#!/bin/bash
cd /home/ywt/gpu-resignoff/sources
ls integration/student-mini/gpu_constraint.sdc integration/student-mini/gpu_top_pdn.tcl integration/student-mini/gpu_top_pdn_bridge.tcl 2>&1
echo ===
grep -n "gpu-block\|block_timing" scripts/run_student_mini_platform_physical.py | head -20
