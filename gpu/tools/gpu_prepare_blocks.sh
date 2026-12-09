#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/gpu_prepare_blocks.log 2>&1
set -x
ROOT=/home/ywt/gpu-resignoff/sources
DIE=${DIE:-7400}
cd "$ROOT"
PART=$(python3 - <<'EOF'
import json, pathlib
root = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition')
best = None
for f in root.glob('*/completion.json'):
    try:
        v = json.loads(f.read_text())
    except Exception:
        continue
    if v.get('status') == 'GPU_QUADRANT_PARTITION_STAGE_PASS' and (f.parent / 'quad.v').stat().st_size > 0:
        m = f.stat().st_mtime
        if best is None or m > best[0]:
            best = (m, f.parent)
print(best[1] if best else '')
EOF
)
echo "PARTITION=$PART"
python3 scripts/prepare_student_mini_gpu_quadrants.py \
  --partition "$PART" \
  --flat-config build/student-mini/gpu-flat-fault/config.mk \
  --out build/student-mini/gpu-blocks-v1 \
  --die "$DIE" \
  --flat-budgets 2.7 \
  --fixed-budget 2.7 \
  --rc-scale 1.1 \
  --setup-margin 0.6 \
  --keepout-reach 120 \
  --timing-gpl-blocks LR UL
echo "GPU_PREPARE_BLOCKS_DONE $(date -Is)"
