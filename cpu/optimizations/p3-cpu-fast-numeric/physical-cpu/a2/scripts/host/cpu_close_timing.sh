#!/usr/bin/env bash
# CPU timing closure after the GPU flow is idle.
#  1. rebuild the 13 ROM bank hard macros (LEF/LIB; GDS needs KLayout which the
#     host does not have, and is not needed for timing),
#  2. rebuild the flat CPU top: synth -> floorplan -> place -> CTS with CTS
#     repair enabled,
#  3. iterate repair_timing on the post-CTS database until setup and hold WNS
#     are both >= 0,
#  4. try global/detailed routing and the final report (SDF/SPEF/STA).
# Everything is logged; make checkpoints make the script resumable if the GPU
# controller kills it.
set +e
ROOT=/home/ywt/cpu-resignoff/a2
FLOW=/home/ywt/cpu-resignoff/orfs-flow/flow
CFG=$ROOT/cfg
WORK=$ROOT/work
LOG=$ROOT/status.log
mkdir -p "$ROOT" "$WORK/results" "$WORK/logs" "$WORK/objects" "$WORK/reports"
exec >>"$LOG" 2>&1
echo "===== CPU timing closure start $(date) ====="

export OPENROAD_EXE=/home/ywt/.local/bin/openroad
export YOSYS_EXE=/home/ywt/tools/vortex-tools/yosys/bin/yosys
export SETUP_SLACK_MARGIN=0
export HOLD_SLACK_MARGIN=0
export TNS_END_PERCENT=100
export SKIP_LAST_GASP=0
export SKIP_GATE_CLONING=0
export SKIP_PIN_SWAP=0
export SKIP_BUFFER_REMOVAL=0

mk() { # cfg variant target...
  local cfg=$1 var=$2; shift 2
  nice -n 19 make -C "$FLOW" DESIGN_CONFIG="$cfg" FLOW_VARIANT="$var" \
    WORK_HOME="$WORK" NUM_CORES=2 "$@"
}

bank_dir() { echo "$WORK/results/sky130hd/student_mini_cpu_rom_bank_$1/q$1"; }

bank_build() {
  local b=$1
  local cfg=$CFG/config_bank$b.mk
  local var=q$b
  local d; d=$(bank_dir "$b")
  echo "--- bank $b $(date +%H:%M) ---"
  mk "$cfg" "$var" finish
  echo "bank $b finish rc=$?"
  local stem=6_final
  for s in 6_final 5_route 5_3_fillcell 5_2_route; do
    [ -f "$d/$s.odb" ] && { stem=$s; break; }
  done
  ABSTRACT_SOURCE=$stem mk "$cfg" "$var" do-generate_abstract
  echo "bank $b abstract($stem) rc=$?"
  ls -l "$d/student_mini_cpu_rom_bank_$b.lef" "$d/student_mini_cpu_rom_bank_${b}_typ.lib" 2>/dev/null
}

for b in 00 01 02 03 04 05 06 07 08 09 10 11 12; do
  d=$(bank_dir "$b")
  if [ ! -s "$d/student_mini_cpu_rom_bank_$b.lef" ] || [ ! -s "$d/student_mini_cpu_rom_bank_${b}_typ.lib" ]; then
    bank_build "$b"
  fi
done

TOPCFG=$CFG/config_top.mk
VAR=a2host
TD=$WORK/results/sky130hd/cpu_student_mini_physical_top_asic/$VAR
TLOG=$WORK/logs/sky130hd/cpu_student_mini_physical_top_asic/$VAR

echo "--- top synth $(date +%H:%M) ---"
mk "$TOPCFG" "$VAR" synth
echo "--- top floorplan ---"
mk "$TOPCFG" "$VAR" floorplan
echo "--- top place ---"
mk "$TOPCFG" "$VAR" place
echo "--- top cts (repair enabled) ---"
mk "$TOPCFG" "$VAR" cts
echo "CTS rc=$?"

write_sta_tcl() { # $1 odb stem, $2 sdc, $3 out script
  cat > "$3" <<EOF
set lib_std $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty \$lib_std
read_liberty /home/ywt/cpu-resignoff/a2/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty /home/ywt/cpu-resignoff/a2/work/results/sky130hd/student_mini_cpu_rom_bank_\$b/q\$b/student_mini_cpu_rom_bank_\${b}_typ.lib
}
read_db $1
read_sdc $2
source $FLOW/platforms/sky130hd/setRC.tcl
set_propagated_clock [all_clocks]
estimate_parasitics -placement
if {[catch {worst_slack -max} wsmax]} { set wsmax NA }
if {[catch {worst_slack -min} wsmin]} { set wsmin NA }
puts "WORST_SETUP=$wsmax"
puts "WORST_HOLD=$wsmin"
puts "=== WNS/TNS ==="
report_wns
report_tns
report_check_types -violators -max_slew -max_capacitance -max_fanout
EOF
}

write_repair_tcl() {
  cat > "$1" <<EOF
set lib_std $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty \$lib_std
read_liberty /home/ywt/cpu-resignoff/a2/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty /home/ywt/cpu-resignoff/a2/work/results/sky130hd/student_mini_cpu_rom_bank_\$b/q\$b/student_mini_cpu_rom_bank_\${b}_typ.lib
}
read_db $TD/4_cts.odb
read_sdc $TD/4_cts.sdc
source $FLOW/platforms/sky130hd/setRC.tcl
set_propagated_clock [all_clocks]
estimate_parasitics -placement
repair_design -verbose
repair_timing -setup -hold -setup_margin 0 -hold_margin 0 -repair_tns 100 -verbose
write_db $TD/4_cts.odb
puts "REPAIR_DONE"
if {[catch {worst_slack -max} wsmax2]} { set wsmax2 NA }
if {[catch {worst_slack -min} wsmin2]} { set wsmin2 NA }
puts "WORST_SETUP=$wsmax2"
puts "WORST_HOLD=$wsmin2"
report_wns
report_tns
EOF
}

ws_of() { grep -E "$1=" "$2" 2>/dev/null | tail -1 | cut -d= -f2; }

# Post-CTS repair with best-snapshot tracking: repair_timing's moves are
# non-monotonic, so keep the best database seen (including the untouched CTS
# database) instead of the last one.
if [ -f "$TD/4_cts.odb" ]; then
  cp "$TD/4_cts.odb" "$ROOT/4cts_seed.odb"
  write_sta_tcl "$ROOT/4cts_seed.odb" "$TD/4_cts.sdc" /tmp/sta_seed.tcl
  "$OPENROAD_EXE" -no_init -exit /tmp/sta_seed.tcl > "$ROOT/sta_seed.log" 2>&1
  best_s=$(ws_of WORST_SETUP "$ROOT/sta_seed.log")
  best_h=$(ws_of WORST_HOLD "$ROOT/sta_seed.log")
  echo "seed setup=$best_s hold=$best_h"
  best_db="$ROOT/4cts_seed.odb"
  clean=0
  if [ -n "$best_s" ] && [ -n "$best_h" ] && \
     awk "BEGIN{exit !($best_s >= 0 && $best_h >= 0)}"; then
    clean=1; echo "post-CTS already clean"
  fi
  prev="$ROOT/4cts_seed.odb"
  it=0
  while [ "$clean" -eq 0 ] && [ "$it" -lt 10 ]; do
    it=$((it+1))
    out="$ROOT/4cts_it$it.odb"
    cat > /tmp/repair_cts_it.tcl <<EOF
set lib_std $FLOW/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty \$lib_std
read_liberty $ROOT/top/sky130_sram_2kbyte_1rw1r_32x512_8_TT_1p8V_25C.lib
foreach b {00 01 02 03 04 05 06 07 08 09 10 11 12} {
  read_liberty $ROOT/work/results/sky130hd/student_mini_cpu_rom_bank_\$b/q\$b/student_mini_cpu_rom_bank_\${b}_typ.lib
}
read_db $prev
read_sdc $TD/4_cts.sdc
source $FLOW/platforms/sky130hd/setRC.tcl
set_propagated_clock [all_clocks]
estimate_parasitics -placement
repair_design -verbose
repair_timing -setup -hold -setup_margin 0.1 -hold_margin 0 -repair_tns 100 -verbose
detailed_placement
estimate_parasitics -placement
repair_timing -setup -hold -setup_margin 0.05 -hold_margin 0 -repair_tns 100 -verbose
detailed_placement
estimate_parasitics -placement
repair_timing -setup -hold -setup_margin 0 -hold_margin 0 -repair_tns 100 -verbose
detailed_placement
check_placement
if {[catch {worst_slack -max} a]} { set a NA }
if {[catch {worst_slack -min} b]} { set b NA }
puts "WORST_SETUP=\$a"
puts "WORST_HOLD=\$b"
write_db $out
EOF
    "$OPENROAD_EXE" -no_init -exit /tmp/repair_cts_it.tcl > "$ROOT/repair_cts_it$it.log" 2>&1
    s=$(ws_of WORST_SETUP "$ROOT/repair_cts_it$it.log")
    h=$(ws_of WORST_HOLD "$ROOT/repair_cts_it$it.log")
    echo "repair iter $it setup=$s hold=$h"
    if [ -f "$out" ]; then
      prev="$out"
      if [ -n "$s" ] && awk "BEGIN{exit !($s > $best_s)}"; then best_s=$s; best_db=$out; fi
      if [ -n "$s" ] && [ -n "$h" ] && \
         awk "BEGIN{exit !($s >= 0 && $h >= 0)}"; then
        clean=1; echo "post-CTS clean at iter $it"
      fi
    fi
  done
  cp "$best_db" "$TD/4_cts.odb"
  echo "restored $best_db (setup=$best_s)"
fi

echo "--- top grt $(date +%H:%M) ---"
mk "$TOPCFG" "$VAR" grt
grt_rc=$?
echo "GRT rc=$grt_rc"
if [ -f "$TD/5_1_grt.odb" ]; then
  echo "--- detailed route / final report ---"
  mk "$TOPCFG" "$VAR" finish
  echo "finish rc=$? (KLayout/GDS may be the only failure)"
  ls -l "$TD/6_final.odb" "$TD/6_final.sdf" "$TD/6_final.spef" 2>/dev/null
  [ -f "$TLOG/6_report.json" ] && cp "$TLOG/6_report.json" "$ROOT/6_report.json"
fi

# keep the timing evidence in the repository tree
REPO=/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results
mkdir -p "$REPO/flow-json"
for f in 3_5_place_dp.json 4_1_cts.json 5_1_grt.json 6_report.json; do
  [ -f "$TLOG/$f" ] && cp "$TLOG/$f" "$REPO/flow-json/host_$f"
done
cp "$ROOT/status.log" "$REPO/host-timing-run.log" 2>/dev/null
{
  echo "host timing closure $(date)"
  echo "post-CTS iteration logs:"
  for f in "$ROOT"/sta_cts_it*.log; do [ -f "$f" ] && { echo "== $f"; grep -A3 '=== WNS/TNS ===' "$f" | head -6; }; done
  if [ -f "$TLOG/6_report.json" ]; then
    echo "== 6_report"
    grep -E 'timing__setup__ws|timing__hold__ws|timing__setup__tns|timing__hold__tns|drv__max_slew|drv__max_cap' "$TLOG/6_report.json"
  fi
} > "$REPO/host-timing-summary.txt"

touch "$ROOT/DONE"
echo "===== CPU timing closure end $(date) ====="
