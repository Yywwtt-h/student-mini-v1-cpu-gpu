#!/bin/bash
set -euo pipefail
V=student-mini-gpu-final-794b653968028600
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top/$V
P=/home/ywt/src/orfs-clean-aabf2a/flow/reports/sky130hd/vortex_physical_top/$V
W=/home/ywt/gpu-resignoff/sources/build/student-mini/platform-physical/794b653968028600ae4d6fc613579fc31d5349e2d85a02fa0f09448f6d589738
OUT=/home/ywt/gpu-resignoff/sources/build/student-mini/top-v3-ant7
cp -n "$R/5_2_route.odb" "$W/5_2_route.pre-antenna.odb"
cp -f "$OUT/5_2_route.ant.odb" "$R/5_2_route.odb"
cp -f "$OUT/drc.rpt" "$P/5_route_drc.rpt"
cp -f "$OUT/antenna.log" "$P/drt_antennas.log"
cp -f "$OUT/antenna.log.full" "$W/antenna7.log"
echo integrated ant7 into $R
ls -l "$R/5_2_route.odb" "$P/5_route_drc.rpt" "$P/drt_antennas.log"
