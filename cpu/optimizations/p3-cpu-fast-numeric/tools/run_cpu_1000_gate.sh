#!/usr/bin/env bash
# Build and replay the CPU 1000-case gate-level matrix on the final routed A2
# netlist (6_final.v) for both scalar kernel arms.
#
# Prerequisites (same prepared WSL/Linux host used by the CPU A2 signoff):
#   - final A2 Verilator build dir with 6_final.v, cells_timing.v,
#     macro_sim_model.v, sdram_model.v (default
#     /home/ywt/cpu-resignoff/a2/verilator_fixed)
#   - the scalar-1000 RTL scratch builds under
#     /home/ywt/cpu-resignoff/scalar-1000/sources/build/student-mini/cpu/<input-sha>/
#     (produced by run_cpu_1000_rtl.sh) for their exact BIOS/ROM/SDRAM inputs
#   - Verilator 5.032 at /usr/bin/verilator
#   - repository checkout at REPO
#
# Usage:
#   bash cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_gate.sh \
#        [--work /home/ywt/cpu-resignoff/scalar-gate-1000] \
#        [--netlist-dir /home/ywt/cpu-resignoff/a2/verilator_fixed] \
#        [--arm both|baseline|optimized] [--prepare-only]
#
# This script does not modify release/, CPU RTL or any frozen asset.
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$SCRIPT_DIR/../../../.." && pwd)
WORK=${GATE_WORK:-/home/ywt/cpu-resignoff/scalar-gate-1000}
NETLIST_DIR=${NETLIST_DIR:-/home/ywt/cpu-resignoff/a2/verilator_fixed}
ARM=both
PREPARE_ONLY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --work) WORK=$2; shift 2 ;;
    --netlist-dir) NETLIST_DIR=$2; shift 2 ;;
    --arm) ARM=$2; shift 2 ;;
    --prepare-only) PREPARE_ONLY=1; shift 1 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

python3 "$SCRIPT_DIR/prepare_cpu_1000_gate.py" \
  --work "$WORK" --netlist-dir "$NETLIST_DIR" --arm "$ARM"
if [ "$PREPARE_ONLY" = 1 ]; then
  exit 0
fi

build_arm() {
  local arm=$1
  local d="$WORK/$arm"
  cd "$d"
  rm -rf obj_dir
  /usr/bin/verilator --binary -O2 -j 8 -Wno-fatal -Wno-lint -Wno-style \
    -Wno-UNOPTFLAT -Wno-WIDTH -Wno-CASEINCOMPLETE \
    --top-module tb_scalar --Mdir obj_dir \
    cells_timing.v macro_sim_model.v sdram_model.v \
    student_mini_cpu_rom_bank_00.v student_mini_cpu_rom_bank_01.v \
    student_mini_cpu_rom_bank_02.v student_mini_cpu_rom_bank_03.v \
    student_mini_cpu_rom_bank_04.v student_mini_cpu_rom_bank_05.v \
    student_mini_cpu_rom_bank_06.v student_mini_cpu_rom_bank_07.v \
    student_mini_cpu_rom_bank_08.v student_mini_cpu_rom_bank_09.v \
    student_mini_cpu_rom_bank_10.v student_mini_cpu_rom_bank_11.v \
    student_mini_cpu_rom_bank_12.v 6_final.v tb_scalar.sv > compile.log 2>&1
}

run_arm() {
  local arm=$1
  local d="$WORK/$arm"
  cd "$d"
  rm -f console.out run.log
  local t0 t1
  t0=$(date +%s.%N)
  set +e
  ./obj_dir/Vtb_scalar > run.log 2>&1
  local rc=$?
  set -e
  t1=$(date +%s.%N)
  echo "RC=$rc" >> run.log
  python3 - "$t0" "$t1" "$rc" <<'PY'
import sys
open("elapsed.json", "w").write(
    '{"elapsed_seconds": %r, "returncode": %d}\n'
    % (float(sys.argv[2]) - float(sys.argv[1]), int(sys.argv[3])))
PY
  echo "$arm rc=$rc elapsed=$(cat elapsed.json)"
}

if [ "$ARM" = both ] || [ "$ARM" = baseline ]; then
  build_arm baseline
  run_arm baseline
fi
if [ "$ARM" = both ] || [ "$ARM" = optimized ]; then
  build_arm optimized
  run_arm optimized
fi
