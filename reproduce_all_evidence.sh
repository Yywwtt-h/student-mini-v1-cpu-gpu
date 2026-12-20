#!/usr/bin/env bash
# Unified CPU + GPU evidence regeneration and audit entry point.
#
# Environment:
#   - CPU audit/hand-calc scripts need Python 3 and the repository tree.
#   - GPU evidence/collect stages need the prepared GPU WSL environment
#     documented in gpu/README.md and gpu/analysis/README.md.
#   - Clean-room tool installation is handled upstream by
#     gpu/sources/scripts/install_and_run_p1_p4.sh for APT/pinned Python/
#     OpenROAD-SKY130; GPU-specific Vortex/chipStar/OpenSTA/v3 assets must be
#     prepared as documented there.  Set SKIP_GPU=1 to run only CPU audits.
#   - Set RUN_HEAVY=1 to additionally replay long P2/Nano RTL matrices.
#   - Set RUN_CPU_1000=1 to rebuild/replay both CPU 1000-case RTL arms (WSL).
#   - Set RUN_CPU_1000_GATE=1 to rebuild/replay the CPU 1000-case final A2
#     routed-netlist gate matrix (Verilator, ~25 min/arm).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
cd "$ROOT"
PY=${PYTHON:-python3}

echo "== CPU evidence audit =="
bash cpu/submission/repro/run_cpu_audit.sh
IMAGE_DIR=${CPU_SQRT5_IMAGE_DIR:-/home/ywt/cpu-resignoff/mini/sqrt5-image}
if [ -f "$IMAGE_DIR/image.bin" ]; then
  CPU_SQRT5_IMAGE_DIR="$IMAGE_DIR" $PY cpu/submission/scripts/add_ablation_provenance.py
else
  echo "frozen sqrt5-image not present; keeping checked-in ablation provenance (set CPU_SQRT5_IMAGE_DIR to regenerate)"
fi
LIBERTY=${LIBERTY:-}
if [ -z "$LIBERTY" ]; then
  for candidate in \
    /home/ywt/cpu-resignoff/orfs-flow/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib \
    /home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib \
    "$ROOT/gpu/sources/third_party/src/openroad-flow-scripts/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib" \
    "$ROOT/third_party/src/openroad-flow-scripts/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib"; do
    if [ -f "$candidate" ]; then LIBERTY=$candidate; break; fi
  done
fi
if [ -n "$LIBERTY" ] && [ -f "$LIBERTY" ]; then
  $PY cpu/submission/scripts/b1_hand_calc.py --liberty "$LIBERTY" >/dev/null
else
  echo "sky130 liberty not found; keeping checked-in b1_hand_calculations.json (set LIBERTY=/path/to/lib)"
fi

if [ "${RUN_CPU_1000:-0}" = "1" ]; then
  echo "== CPU 1000-case RTL replay =="
  bash cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_rtl.sh --arm both
fi
if [ "${RUN_CPU_1000_GATE:-0}" = "1" ]; then
  echo "== CPU 1000-case final A2 routed-netlist gate matrix =="
  bash cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_gate.sh --arm both
fi

if [ "${SKIP_GPU:-0}" = "1" ]; then
  echo "SKIP_GPU=1: skipped GPU evidence stages"
  exit 0
fi

if [ -d /home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl ]; then
  echo "== GPU report evidence =="
  SKIP_STA_FIELDS=${SKIP_STA_FIELDS:-1} bash gpu/analysis/reproduce_gpu_all.sh evidence
  echo "== GPU metric collection =="
  bash gpu/analysis/reproduce_gpu_all.sh collect
else
  echo "Prepared GPU WSL environment (/home/ywt/gpu-resignoff) not found; skipping GPU evidence stages."
fi

if [ "${RUN_HEAVY:-0}" = "1" ]; then
  echo "== Heavy GPU RTL replays =="
  bash gpu/optimizations/p2-gpu-fast-numeric/tools/build_p2_rtl.sh
  for k in 0 1 2 3; do bash gpu/optimizations/p2-gpu-fast-numeric/tools/run_p2_rtl.sh "$k" 4; done
  W=$(cat /home/ywt/gpu-resignoff/p2-gpu-work.txt)
  $PY gpu/optimizations/p2-gpu-fast-numeric/tools/collect_p2_full1000.py --work "$W"
  bash gpu/analysis/reproduce_gpu_all.sh nano-run
fi
echo "All requested evidence stages completed."
