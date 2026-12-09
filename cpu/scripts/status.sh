#!/usr/bin/env bash
# Concise CPU status: processes, work roots, recent logs, resource headroom.
set -uo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CHIP=$(cd "$HERE/.." && pwd)
REPO=$(cd "$CHIP/.." && pwd)

echo "== time =="
date -Is
echo "== resources =="
free -g | head -2
df -h / /mnt/c 2>/dev/null | tail -2
echo "== CPU processes =="
pgrep -af 'cpu_close_timing\.sh|cpu-resignoff|student_mini_cpu_rom_bank|orfs-flow/flow/scripts' 2>/dev/null | grep -v 'cpu/scripts/status' || echo '(none)'
echo "== GPU processes (for awareness) =="
pgrep -af 'gpu_block_run\.py|gpu_flat_gp\.sh|gpu_flat_place\.sh|gpu_blocks_all\.sh|gpu_partition_stage\.py|vortex_physical_top.*student-mini-gpu-block|run_student_mini_gpu_platform_rtl\.py' 2>/dev/null | grep -v 'cpu/scripts/status' || echo '(none)'
echo "== /home/ywt/cpu-resignoff/a2 =="
ls -la /home/ywt/cpu-resignoff/a2 2>/dev/null | head -25 || echo '(missing)'
echo "== last CPU status.log =="
tail -25 /home/ywt/cpu-resignoff/a2/status.log 2>/dev/null || echo '(none)'
echo "== partial A2 result databases =="
find /home/ywt/cpu-resignoff/a2/work/results -maxdepth 4 -name '*.odb' 2>/dev/null | tail -12
echo "== repo A2 results =="
ls -la "$CHIP/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results" 2>/dev/null | head -20
echo "== frozen CPU evidence =="
ls "$CHIP/assets/physical" 2>/dev/null | head -6
ls "$CHIP/assets/power" 2>/dev/null | head -6
