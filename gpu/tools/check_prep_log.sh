#!/bin/bash
L=/home/ywt/gpu-resignoff/logs/gpu_prepare_blocks.log
grep -E 'pins vert|moved|GPU_PREPARE|Error|ValueError' "$L" | tail -10
echo === tail
tail -4 "$L"
echo === blocks
ls /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/ 2>/dev/null
echo === summary
python3 - <<'EOF'
import json
p='/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/summary.json'
try:
    d=json.load(open(p))
    for n,b in d['blocks'].items():
        print(n, 'cells', b['cells'], 'macros', b['macros'], 'v', b['vertical_edge_pins'], 'h', b['horizontal_edge_pins'], 'chip', b['chip_edge_pins'], 'budgets', b['budgets'])
except Exception as e:
    print('no summary', e)
EOF
