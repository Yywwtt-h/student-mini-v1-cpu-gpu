#!/usr/bin/env bash
# Rebuild and replay the full 1000-case CPU scalar-operator RTL matrix.
#
# Prerequisites (same prepared WSL/Linux host used by the CPU optimization):
#   - LiteX Python venv with LiteX + pythondata CPU/software packages
#     (default /home/ywt/cpu-resignoff/mini/.venv)
#   - riscv64-unknown-elf-gcc and Verilator at /usr/bin/verilator
#   - generated VexRiscv_Full_4k.v and the two generated LUT .mem files from
#     an existing CPU WSL workspace (the minimal repo stores only their hashes)
#   - repository checkout at REPO
#
# Usage:
#   bash cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_rtl.sh \
#        [--work-root /home/ywt/cpu-resignoff/scalar-1000] \
#        [--source-cache /home/ywt/cpu-resignoff/mini/sources] \
#        [--arm both|baseline|optimized]
#
# The script copies cpu/sources into a scratch WSL tree, adds an isolated
# scalar_mini_bios Makefile (the delivered snapshot omits three historical
# smoke-hook C files referenced by the generic bios/Makefile), exports the
# input-only image for each arm, builds/runs VexRiscv_Full_4k RTL, and leaves
# raw console logs in results/cpu-1000-rtl/raw/.
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$SCRIPT_DIR/../../../.." && pwd)
WORK_ROOT=${WORK_ROOT:-/home/ywt/cpu-resignoff/scalar-1000}
SOURCE_CACHE=${SOURCE_CACHE:-/home/ywt/cpu-resignoff/mini/sources}
PY=${PY:-/home/ywt/cpu-resignoff/mini/.venv/bin/python}
ARM=both
while [ $# -gt 0 ]; do
  case "$1" in
    --work-root) WORK_ROOT=$2; shift 2 ;;
    --source-cache) SOURCE_CACHE=$2; shift 2 ;;
    --arm) ARM=$2; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

export PATH="$(dirname "$PY"):$PATH"
export PYTHON="$PY"
SRC="$WORK_ROOT/sources"
export COURSE_ROOT="$SRC"

if [ ! -x "$PY" ]; then
  echo "LiteX venv python not found: $PY" >&2
  exit 1
fi
for f in "$SOURCE_CACHE/build/vexriscv-profiles/VexRiscv_Full_4k.v" \
         "$SOURCE_CACHE/shared/rtl/exp_q15_q6.mem" \
         "$SOURCE_CACHE/shared/rtl/silu_q11_q6.mem"; do
  if [ ! -f "$f" ]; then
    echo "required generated prerequisite missing: $f" >&2
    exit 1
  fi
done

rm -rf "$SRC" "$WORK_ROOT/input-images" "$WORK_ROOT/input-images-opt"
cp -a "$REPO/cpu/sources" "$SRC"
cp -L "$SOURCE_CACHE/build/vexriscv-profiles/VexRiscv_Full_4k.v" \
      "$SRC/build/vexriscv-profiles/VexRiscv_Full_4k.v"
cp -p "$SOURCE_CACHE/shared/rtl/exp_q15_q6.mem" \
      "$SOURCE_CACHE/shared/rtl/silu_q11_q6.mem" "$SRC/shared/rtl/"
mkdir -p "$SRC/grading/student-mini-v1" "$SRC/integration/litex/scalar_mini_bios"
cp "$REPO/cpu/assets/data/golden/vectors.jsonl" \
   "$SRC/grading/student-mini-v1/vectors.jsonl"
cp "$SCRIPT_DIR/scalar_mini_bios.Makefile" \
   "$SRC/integration/litex/scalar_mini_bios/Makefile"
"$PY" - "$SRC/scripts/run_student_mini_cpu.py" "$SRC/integration/litex/soc.py" <<'PY'
import sys
from pathlib import Path
p = Path(sys.argv[1])
text = p.read_text()
old = "tool='/home/soclab/tools/verilator-5.040/bin/verilator'"
if old in text:
    p.write_text(text.replace(old, "tool='/usr/bin/verilator'"))
q = Path(sys.argv[2])
text = q.read_text()
old = 'builder.add_software_package("bios", str(Path(__file__).with_name("bios")))'
if old in text:
    q.write_text(text.replace(
        old,
        'builder.add_software_package("bios", str(Path(__file__).with_name("scalar_mini_bios")))'))
PY

run_arm() {
  local arm=$1
  local src_c
  if [ "$arm" = baseline ]; then
    src_c="$REPO/cpu/sources/software/student_mini_scalar.c"
  else
    src_c="$REPO/cpu/optimizations/p3-cpu-fast-numeric/software/student_mini_scalar.c"
  fi
  cp "$src_c" "$SRC/software/student_mini_scalar.c"
  local imgdir="$WORK_ROOT/input-images"
  [ "$arm" = optimized ] && imgdir="$WORK_ROOT/input-images-opt"
  rm -rf "$imgdir"
  ( cd "$SRC" && "$PY" scripts/export_student_mini_input.py \
      --vectors "$SRC/grading/student-mini-v1/vectors.jsonl" --output "$imgdir" )
  local input
  input=$(ls -d "$imgdir"/*)
  ( cd "$SRC" && "$PY" scripts/run_student_mini_cpu.py --input-dir "$input" | tee "$WORK_ROOT/${arm}_run.json" )
  local out="$REPO/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl"
  mkdir -p "$out/$arm" "$out/raw"
  local work
  work=$(ls -dt "$SRC"/build/student-mini/cpu/* | head -1)
  cp "$work/console.log" "$out/raw/${arm}_console.log"
  cp "$work/completion.json" "$out/$arm/completion.json"
  cp "$work/inputs.json" "$out/$arm/inputs.json"
  cp "$input/manifest.json" "$out/$arm/input-manifest.json"
  cp "$work/build.log" "$out/raw/${arm}_build.log"
  cp "$work/soc/software/bios/bios.bin" "$out/raw/${arm}_bios.bin"
  cp "$work/soc/gateware/sim.v" "$out/raw/${arm}_sim.v"
}

if [ "$ARM" = both ] || [ "$ARM" = baseline ]; then run_arm baseline; fi
if [ "$ARM" = both ] || [ "$ARM" = optimized ]; then run_arm optimized; fi

if [ -f "$REPO/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw/baseline_console.log" ] && \
   [ -f "$REPO/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw/optimized_console.log" ]; then
  "$PY" "$REPO/cpu/submission/scripts/analyze_cpu_1000_rtl.py" \
    --root "$REPO" \
    --baseline-log "$REPO/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw/baseline_console.log" \
    --optimized-log "$REPO/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw/optimized_console.log" \
    --out "$REPO/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json"
fi
