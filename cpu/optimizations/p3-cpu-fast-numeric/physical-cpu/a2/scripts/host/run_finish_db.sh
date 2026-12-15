#!/usr/bin/env bash
set -x
ROOT=/home/ywt/cpu-resignoff/a2
FLOW=/home/ywt/cpu-resignoff/orfs-flow/flow
R=$ROOT/work/results/sky130hd/cpu_student_mini_physical_top_asic/a2host
cp "$ROOT/backup_base2/6_final.sdc" "$R/5_1_grt.sdc"
cp "$1" "$R/5_2_route.odb"
cp "$ROOT/backup_base2/6_final.sdc" "$R/5_route.sdc"
rm -f "$R/5_3_fillcell.odb" "$R/5_3_fillcell.sdc" "$R/5_route.odb" \
      "$R/6_1_fill.odb" "$R/6_1_fill.sdc" "$R/6_final.odb" "$R/6_final.sdc" \
      "$R/6_final.sdf" "$R/6_final.spef" "$R/6_final.v" "$R/6_final.def"
cd "$FLOW"
export OPENROAD_EXE=/home/ywt/.local/bin/openroad
export YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys
export PWR_NETS_VOLTAGES=
export GND_NETS_VOLTAGES=
export SKIP_ANTENNA_REPAIR_POST_DRT=1
make DESIGN_CONFIG="$ROOT/cfg/config_top.mk" FLOW_VARIANT=a2host \
  WORK_HOME="$ROOT/work" NUM_CORES=8 finish > "$2.log" 2>&1
rc=$?
echo "MAKE_RC=$rc" >> "$2.log"
exit 0
