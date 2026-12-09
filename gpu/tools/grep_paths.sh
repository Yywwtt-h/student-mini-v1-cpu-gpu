#!/bin/bash
cd /home/ywt/gpu-resignoff/sources/scripts
grep -rn "/home/soclab\|/home/ywt" prepare_student_mini_gpu_quadrants.py prepare_student_mini_gpu_top.py run_student_mini_gpu_fullchip_sta.py student_mini_gpu_path_budgets.py run_student_mini_platform_physical.py assemble_student_mini_physical.py run_student_mini_gpu_gate_power.py 2>/dev/null
