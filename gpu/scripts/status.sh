#!/usr/bin/env bash
# Concise GPU status: processes, work roots, flat/partition/block results.
set -uo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CHIP=$(cd "$HERE/.." && pwd)
REPO=$(cd "$CHIP/.." && pwd)

echo "== time =="
date -Is
echo "== resources =="
free -g | head -2
df -h / /mnt/c 2>/dev/null | tail -2
echo "== GPU processes =="
pgrep -af 'gpu_block_run\.py|gpu_flat_gp\.sh|gpu_flat_place\.sh|gpu_blocks_all\.sh|gpu_partition_stage\.py|gpu_top\.py|gpu_sta\.py|gpu_evidence\.py|run_student_mini_gpu_platform_rtl\.py|vortex_physical_top.*student-mini-gpu-block' 2>/dev/null | grep -v 'gpu/scripts/status' || echo '(none)'
echo "== CPU processes (for awareness) =="
pgrep -af 'cpu_close_timing\.sh|cpu-resignoff|student_mini_cpu_rom_bank|orfs-flow/flow/scripts' 2>/dev/null | grep -v 'gpu/scripts/status' || echo '(none)'
echo "== flat database =="
ls -l /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/ 2>/dev/null | tail -12 || echo '(missing)'
echo "== 9000 flat config =="
grep -E 'DIE_AREA|CORE_AREA|MACRO_PLACEMENT_TCL' /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk 2>/dev/null || echo '(missing)'
echo "== split =="
cat /home/ywt/gpu-resignoff/results/split9000.txt 2>/dev/null || echo '(not computed)'
echo "== partitions =="
for d in /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition/*/; do
  [ -d "$d" ] || continue
  echo "$d"
  python3 - "$d/completion.json" <<'PY' 2>/dev/null || true
import json, sys
v = json.load(open(sys.argv[1]))
print('  ', v.get('status'), 'split=', v.get('split'), 'cut_nets=', v.get('cut_nets'))
PY
done
echo "== blocks =="
python3 - <<'PY' 2>/dev/null || echo '(no blocks summary)'
import json, pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/summary.json')
if not p.is_file():
    raise SystemExit('(no summary)')
d = json.loads(p.read_text())
print('die', d.get('die'), 'channel', d.get('channel'), 'top', d.get('top'))
for n, b in d['blocks'].items():
    print(n, 'cells', b['cells'], 'macros', b['macros'], 'v', b['vertical_edge_pins'], 'h', b['horizontal_edge_pins'], 'chip', b['chip_edge_pins'])
PY
echo "== block returns =="
ls /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/ 2>/dev/null || echo '(none)'
echo "== full-chip results =="
ls -l /home/ywt/gpu-resignoff/results/ 2>/dev/null | head -20
echo "== frozen GPU evidence =="
ls "$CHIP/assets/physical" 2>/dev/null
