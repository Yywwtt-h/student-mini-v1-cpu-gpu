#!/usr/bin/env bash
# Stop only GPU-side processes.  Does not touch the CPU work roots.
set -uo pipefail

pkill -TERM -f 'gpu_flat_gp\.sh|gpu_flat_place\.sh|gpu_blocks_all\.sh|gpu_blocks_driver\.py|gpu_block_run\.py|gpu_run_blocks\.py|gpu_partition_stage\.py|gpu_top\.py|gpu_sta\.py|gpu_evidence\.py' 2>/dev/null
pkill -TERM -f 'run_student_mini_gpu_platform_rtl\.py' 2>/dev/null
pkill -TERM -f 'vortex_physical_top.*student-mini-gpu-block' 2>/dev/null
pkill -TERM -f '/home/ywt/src/orfs-clean-aabf2a/flow/scripts/' 2>/dev/null
sleep 3
pkill -KILL -f 'gpu_flat_gp\.sh|gpu_flat_place\.sh|gpu_blocks_all\.sh|gpu_blocks_driver\.py|gpu_block_run\.py|gpu_run_blocks\.py|gpu_partition_stage\.py|gpu_top\.py|gpu_sta\.py|gpu_evidence\.py' 2>/dev/null
pkill -KILL -f 'run_student_mini_gpu_platform_rtl\.py' 2>/dev/null
pkill -KILL -f 'vortex_physical_top.*student-mini-gpu-block' 2>/dev/null
pkill -KILL -f '/home/ywt/src/orfs-clean-aabf2a/flow/scripts/' 2>/dev/null

echo "== remaining GPU processes =="
pgrep -af 'gpu_block_run\.py|gpu_flat|gpu_blocks|gpu_partition_stage|gpu_top\.py|gpu_sta\.py|run_student_mini_gpu_platform_rtl\.py|orfs-clean-aabf2a/flow/scripts' 2>/dev/null | grep -v 'gpu/scripts/stop' || echo '(none)'
free -g | head -2
