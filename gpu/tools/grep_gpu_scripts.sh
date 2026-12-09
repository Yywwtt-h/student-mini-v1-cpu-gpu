#!/bin/bash
cd /home/ywt/gpu-resignoff/sources/scripts
for f in prepare_student_mini_gpu_quadrants.py continue_student_mini_gpu_initial_physical.py prepare_student_mini_gpu_top.py run_student_mini_gpu_fullchip_sta.py student_mini_gpu_path_budgets.py; do
  echo "=== $f"
  grep -n 'add_argument\|^def \|status\|FLOW_VARIANT\|block' "$f" | head -40
done
