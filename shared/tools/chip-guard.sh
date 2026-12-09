#!/usr/bin/env bash
# Check whether the *other* chip is running and whether there is enough RAM to
# co-host both flows.  Usage: chip-guard.sh cpu|gpu
set -uo pipefail

chip=${1:?usage: chip-guard.sh cpu|gpu}
case "$chip" in
  cpu)
    own='cpu_close_timing\.sh|cpu-resignoff|student_mini_cpu_rom_bank|orfs-flow/flow/scripts'
    other='gpu_block_run\.py|gpu_flat_gp\.sh|gpu_flat_place\.sh|gpu_blocks_all\.sh|gpu_partition_stage\.py|gpu_top\.py|gpu_sta\.py|vortex_physical_top.*student-mini-gpu-block|run_student_mini_gpu_platform_rtl\.py'
    ;;
  gpu)
    own='gpu_block_run\.py|gpu_flat_gp\.sh|gpu_flat_place\.sh|gpu_blocks_all\.sh|gpu_partition_stage\.py|gpu_top\.py|gpu_sta\.py|vortex_physical_top.*student-mini-gpu-block|run_student_mini_gpu_platform_rtl\.py'
    other='cpu_close_timing\.sh|cpu-resignoff|student_mini_cpu_rom_bank|orfs-flow/flow/scripts'
    ;;
  *)
    echo "unknown chip: $chip" >&2
    exit 2
    ;;
esac

free_gib=$(free -g | awk '/^Mem:/{print $7}')
min_free=${MIN_FREE_GIB:-3}
echo "[chip-guard] chip=$chip free_mem=${free_gib}GiB min=${min_free}GiB"

if [ "$free_gib" -lt "$min_free" ]; then
  echo "[chip-guard] REFUSE: free memory below ${min_free} GiB; stop the other flow first" >&2
  exit 1
fi

if pgrep -af "$own" 2>/dev/null | grep -v 'chip-guard\.sh' | grep -q .; then
  echo "[chip-guard] NOTE: a $chip flow already appears to be running:" >&2
  pgrep -af "$own" 2>/dev/null | grep -v 'chip-guard\.sh' | head -5 >&2
  if [ "${FORCE:-0}" != 1 ]; then
    echo "[chip-guard] REFUSE duplicate start (set FORCE=1 to override)" >&2
    exit 3
  fi
fi

if pgrep -af "$other" 2>/dev/null | grep -v 'chip-guard\.sh' | grep -q .; then
  echo "[chip-guard] WARN: the other chip is active; co-resident mode." >&2
  echo "[chip-guard] Keep each flow at NUM_CORES=2 and watch free memory (target >= 3 GiB)." >&2
  pgrep -af "$other" 2>/dev/null | grep -v 'chip-guard\.sh' | head -5 >&2
  if [ "${CO_RESIDENT:-0}" != 1 ]; then
    echo "[chip-guard] REFUSE co-resident start (set CO_RESIDENT=1 to allow)." >&2
    exit 4
  fi
fi

exit 0
