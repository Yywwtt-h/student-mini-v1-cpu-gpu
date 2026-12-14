#!/bin/bash
# Prune the internal macro pin shapes from LR's CTS DBs and stage a fresh global+detail route.
set -x
R=/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR
BK=/home/ywt/gpu-resignoff/backup
PRUNE=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/odb_prune_internal_pins.py
mkdir -p "$BK"
for f in 4_1_cts.odb 4_cts.odb; do
  cp -f "$R/$f" "$BK/q1_LR.$f.orig.odb"
  /home/ywt/.local/bin/openroad -python -exit -no_init -no_splash "$PRUNE" "$BK/q1_LR.$f.orig.odb" "$R/$f.pruned" 2>&1 | tail -8
  mv -f "$R/$f.pruned" "$R/$f"
done
ls -l "$R"/{4_cts,4_1_cts}.odb
rm -f "$R"/5_1_grt.odb "$R"/5_1_grt.sdc "$R"/5_2_route.odb "$R"/route.guide
rm -f "$R"/6_1_fill.odb "$R"/6_1_fill.def "$R"/6_1_fill.sdc "$R"/6_final.odb "$R"/6_final.def "$R"/6_final.sdc "$R"/6_final.spef "$R"/6_final.v
rm -f "$R"/vortex_physical_top_q1.lef "$R"/vortex_physical_top_q1_typ.lib
echo PREP_DONE
ls -l "$R" | tail -12
