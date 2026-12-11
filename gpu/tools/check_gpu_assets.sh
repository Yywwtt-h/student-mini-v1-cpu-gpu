#!/bin/bash
echo "=== time"; date -Is
echo "=== roots"
for p in /home/ywt/gpu-resignoff /home/ywt/gpu-resignoff/sources /home/ywt/gpu-resignoff/results /home/ywt/src/orfs-clean-aabf2a/flow /home/ywt/src/vortex /home/ywt/src/OpenRAM-1.2.50 /home/ywt/tools/vortex-tools /home/ywt/pdk/share/pdk; do
  [ -e "$p" ] && echo "OK   $p" || echo "MISS $p"
done
echo "=== package symlink"
ls -l /home/ywt/gpu-resignoff/package 2>/dev/null
python3 - <<'EOF'
import pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/package/data/records/gpu.jsonl')
print('package gpu.jsonl', p.is_file(), p.stat().st_size if p.is_file() else '')
print('lines', sum(1 for _ in open(p)) if p.is_file() else '')
EOF
echo "=== working tree patch markers"
ROOT=/home/ywt/gpu-resignoff/sources
for f in scripts/prepare_student_mini_gpu_quadrants.py integration/student-mini/gpu_quadrant_partition.tcl integration/student-mini/gpu_pdn_no_macro.tcl integration/student-mini/pre_global_route_calibrated.tcl integration/student-mini/gpu_constraint.sdc; do
  if [ -f "$ROOT/$f" ]; then echo "OK   $f $(stat -c %s "$ROOT/$f")"; else echo "MISS $f"; fi
done
grep -c -- '--fixed-budget' "$ROOT/scripts/prepare_student_mini_gpu_quadrants.py" 2>/dev/null | sed 's/^/fixed-budget: /'
grep -c 'slot_count' "$ROOT/scripts/prepare_student_mini_gpu_quadrants.py" 2>/dev/null | sed 's/^/slot_count: /'
grep -c 'net_fanout' "$ROOT/integration/student-mini/gpu_quadrant_partition.tcl" 2>/dev/null | sed 's/^/net_fanout: /'
grep -c 'STUDENT_MINI_SKIP_FLOORPLAN_REPAIR' /home/ywt/src/orfs-clean-aabf2a/flow/scripts/floorplan.tcl 2>/dev/null | sed 's/^/floorplan_skip: /'
grep -c '/home/ywt/src/orfs-clean-aabf2a' "$ROOT/scripts/run_student_mini_platform_physical.py" 2>/dev/null | sed 's/^/platform_paths: /'
grep -c '/home/ywt/src/vortex' "$ROOT/scripts/run_student_mini_gpu_platform_rtl.py" 2>/dev/null | sed 's/^/vortex_paths: /'
strings /home/ywt/tools/openroad-install/bin/openroad 2>/dev/null | grep -c STUDENT_MINI_DRT_BATCH_SIZE | sed 's/^/openroad_drtbatch_patch: /'
echo "=== flat config"
grep -E 'DIE_AREA|CORE_AREA|MACRO_PLACEMENT|PDN_TCL|PLACE_PINS|GPL_' "$ROOT/build/student-mini/gpu-flat-fault/config.mk" 2>/dev/null
ls -l "$ROOT/build/student-mini/gpu-flat-fault/macro-ring-9000.tcl" 2>/dev/null
echo "=== flat results"
ls -l /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/ 2>/dev/null | tail -6
echo "=== RTL records"
ls /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73/runs 2>/dev/null | wc -l
ls -l /home/ywt/gpu-resignoff/results/gpu-rtl-recheck.json 2>/dev/null
echo "=== partitions"
for d in /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition/*/; do
  s=$(stat -c %s "$d/quad.v" 2>/dev/null)
  st=$(python3 -c "import json;print(json.load(open('$d/completion.json')).get('status'))" 2>/dev/null)
  echo "$(basename "$d") quad=$s status=$st"
done
echo "=== blocks prep"
ls /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/ 2>/dev/null
python3 -c "import json;d=json.load(open('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/summary.json'));print('die',d['die'],'blocks',[(k,v['cells'],v['macros']) for k,v in d['blocks'].items()])" 2>/dev/null
echo "=== openram macros"
ls /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/ 2>/dev/null
grep -l 'PIN_TAB_PROMOTED' /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/*/*.lef 2>/dev/null | wc -l
echo "=== disk/mem"
df -h / | tail -1; free -g | head -2
