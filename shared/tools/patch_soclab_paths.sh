#!/bin/bash
set -e
cd /home/ywt/gpu-resignoff/sources/scripts
sed -i "s#/home/soclab/src/orfs-clean-aabf2a/flow#/home/ywt/src/orfs-clean-aabf2a/flow#g" \
  prepare_student_mini_gpu_quadrants.py run_student_mini_platform_physical.py run_student_mini_gpu_fullchip_sta.py
sed -i "s#/home/soclab/.local/bin/sta#/home/ywt/.local/bin/sta#g; s#/home/soclab/.local/bin/openroad-drtbatch#/home/ywt/.local/bin/openroad-drtbatch#g" \
  run_student_mini_platform_physical.py run_student_mini_gpu_fullchip_sta.py
sed -i "s#/home/soclab/tools/oss-cad-suite/bin/yosys#/home/ywt/tools/vortex-tools/yosys/bin/yosys#g" \
  run_student_mini_platform_physical.py
grep -rn "/home/soclab" . 2>/dev/null | head
echo PATCHED
