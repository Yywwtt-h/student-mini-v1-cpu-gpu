#!/bin/bash
grep -E 'PARTITION=|pins vert|moved|DONE|Error|ValueError' /home/ywt/gpu-resignoff/logs/gpu_prepare_blocks.log | tail -14
echo === summary
python3 - <<'EOF'
import json
d = json.load(open('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/summary.json'))
print('die', d['die'], 'channel', d['channel'])
for k, v in d['blocks'].items():
    print(k, 'cells', v['cells'], 'macros', v['macros'], 'v', v['vertical_edge_pins'],
          'h', v['horizontal_edge_pins'], 'chip', v['chip_edge_pins'], 'budgets', v['budgets'])
EOF
