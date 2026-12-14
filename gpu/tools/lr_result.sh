#!/bin/bash
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
R=$FLOW/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
L=$FLOW/logs/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
P=$FLOW/reports/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
echo "== stage mtimes"
ls -l --time-style=+%m-%d_%H:%M "$R"/*.odb 2>/dev/null | awk '{print $6,$7,$5,$8}'
echo "== route metrics"
python3 - "$L/5_2_route.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
for k in sorted(d):
    if 'drc' in k or 'antenna' in k:
        print(k,'=',d[k])
PY
echo "== reports dir"
ls -l "$P" 2>/dev/null
echo "== drc report"
for f in "$P"/5_route_drc.rpt "$P"/*drc*.rpt; do
  [ -f "$f" ] || continue
  echo "-- $f"; sed -n '1,60p' "$f"; break
done
echo "== antenna report"
ls -l "$P"/drt_antennas.log 2>/dev/null && tail -5 "$P"/drt_antennas.log 2>/dev/null
date +%H:%M
