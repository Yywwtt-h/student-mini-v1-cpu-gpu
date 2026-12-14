#!/bin/bash
# Full-chip sign-off STA over the assembled GPU (top 6_final.v + four block 6_final.v).
set -euo pipefail
ROOT=/home/ywt/gpu-resignoff/sources
TOP=$(python3 - <<'PY'
import json, pathlib
root = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical')
best = None
for f in root.glob('*/completion.json'):
    try:
        d = json.loads(f.read_text())
    except Exception:
        continue
    if d.get('platform') == 'gpu' and d.get('status') == 'PLATFORM_PHYSICAL_ROUTE_STAGE_PASS':
        best = f
print(best)
PY
)
[ -n "$TOP" ] || { echo "no passing top-level run" >&2; exit 1; }
BLOCKS=(
  "$ROOT/build/student-mini/gpu-block-physical/q0_LL/accept.json"
  "$ROOT/build/student-mini/gpu-block-physical/q1_LR/accept.json"
  "$ROOT/build/student-mini/gpu-block-physical/q2_UL/accept.json"
  "$ROOT/build/student-mini/gpu-block-physical/q3_UR/accept.json"
)
LIBS=$(ls "$ROOT"/build/openram/vortex-banked/*/*_TT_1p8V_25C.lib)
echo "TOP=$TOP"
python3 "$ROOT/scripts/run_student_mini_gpu_fullchip_sta.py" \
  --top "$TOP" --blocks "${BLOCKS[@]}" --sram-libs $LIBS
