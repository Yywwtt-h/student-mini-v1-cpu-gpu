#!/bin/bash
ROOT=/home/ywt/gpu-resignoff/sources
echo "== partition completions"
find "$ROOT/build/student-mini/gpu-quadrant-partition" -name completion.json -maxdepth 3 2>/dev/null | while read f; do
  python3 - "$f" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print(sys.argv[1], d.get('status'), d.get('cut_nets'))
PY
done
echo "== top integration tcls"
ls -l "$ROOT"/integration/student-mini/gpu_top_pdn.tcl "$ROOT"/integration/student-mini/gpu_top_pdn_bridge.tcl "$ROOT"/integration/student-mini/gpu_top_clock_pin_buffers.tcl "$ROOT"/integration/student-mini/gpu_fullchip_sta.tcl "$ROOT"/integration/student-mini/gpu_constraint.sdc 2>&1
echo "== block config keys"
grep -E 'MAX_ROUTING_LAYER|DIE_AREA|CORE_AREA|MACRO_PLACEMENT|ADDITIONAL_LEFS|PLACE_DENSITY' "$ROOT/build/student-mini/gpu-blocks-v1/common.mk" "$ROOT/build/student-mini/gpu-blocks-v1/q1_LR/config.mk" 2>/dev/null | head -20
