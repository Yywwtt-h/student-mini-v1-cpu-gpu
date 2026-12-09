#!/bin/bash
echo "=== time"; date -Is
echo "=== host (WSL)"; df -h / | tail -1; free -g | head -2
echo "=== flat results"
ls -l /home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/gpu-flat-fault/ 2>/dev/null | tail -12
echo "=== partitions"
for d in /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition/*/; do
  echo "$d $(stat -c '%y' "$d" 2>/dev/null)"
  python3 -c "import json,sys; v=json.load(open('$d/completion.json')); print('   ', v.get('status'), 'split=', v.get('split'), 'cut_nets=', v.get('cut_nets'))" 2>/dev/null
  ls -l "$d" 2>/dev/null | awk '{print "   ", $5, $9}' | tail -5
done
echo "=== blocks prep"
python3 - <<'EOF'
import json, pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/summary.json')
if p.is_file():
    d = json.loads(p.read_text())
    print('die', d.get('die'), 'channel', d.get('channel'), 'top', d.get('top'))
    for n, b in d['blocks'].items():
        print(n, 'cells', b['cells'], 'macros', b['macros'], 'v', b['vertical_edge_pins'], 'h', b['horizontal_edge_pins'], 'chip', b['chip_edge_pins'])
else:
    print('no summary')
EOF
echo "=== macro tabs"
grep -l 'PIN_TAB_PROMOTED' /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/*/*.lef 2>/dev/null | wc -l
echo "=== flat config tail"
tail -6 /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/config.mk
echo "=== results"
ls -l /home/ywt/gpu-resignoff/results/ 2>/dev/null
echo "=== rtl work"
ls /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73/runs 2>/dev/null | wc -l
echo "=== block physical"
ls /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-block-physical/ 2>/dev/null
echo "=== scripts"
ls /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/*.py /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/*.sh 2>/dev/null | wc -l
