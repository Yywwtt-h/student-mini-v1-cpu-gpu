#!/bin/bash
# Unified GPU-side reproduction entry for the prepared GPU WSL environment.
# Stages:
#   evidence  - rebuild report-side evidence (raw copies, handcalc, figures, report)
#   collect   - re-collect P2 340/full1000 metrics + Native Nano 12/open metrics
#   p2-run    - rebuild and run P2 340 records x classes 0/4/7 (long)
#   nano-build- build Native Nano baseline/optimized kernels for missing prompt lengths (long)
#   nano-run  - run Native Nano 12 + open question on mapped-core RTL (long)
#   all       - evidence + collect
#
# GPU-specific tools (Vortex/chipStar/OpenSTA/v3 physical assets) must already
# be prepared under /home/ywt/gpu-resignoff as documented in gpu/README.md and
# gpu/analysis/README.md.  The upstream installer/runner for APT, pinned
# Python, locked sources and OpenROAD/SKY130 is
# gpu/sources/scripts/install_and_run_p1_p4.sh; this GPU wrapper does not
# reinstall those tools from scratch.
set -euo pipefail
STAGE=${1:-evidence}
REPO=${REPO:-/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu}
cd "$REPO"
PY=${PYTHON:-python3}

run_evidence() {
  bash gpu/analysis/scripts/copy_raw_evidence.sh
  $PY gpu/analysis/scripts/add_run_provenance.py
  if [ "${SKIP_STA_FIELDS:-1}" != "1" ]; then
    bash gpu/analysis/run_sta_fields.sh
  fi
  $PY gpu/analysis/scripts/handcalc.py
  $PY gpu/analysis/scripts/power_abcvf.py
  $PY gpu/analysis/scripts/format_variant_study.py
  $PY gpu/analysis/scripts/generate_figures.py
  $PY gpu/analysis/scripts/build_report.py
}

run_p2_collect() {
  local W
  W=$(cat /home/ywt/gpu-resignoff/p2-gpu-work.txt)
  $PY gpu/optimizations/p2-gpu-fast-numeric/tools/collect_p2_provenance.py --work "$W"
  $PY gpu/optimizations/p2-gpu-fast-numeric/tools/collect_p2_metrics.py \
    --work "$W" --records gpu/assets/data/records/gpu.jsonl \
    --vectors /home/ywt/gpu-resignoff/sources/data/golden/vectors.jsonl \
    --prediction gpu/optimizations/p2-gpu-fast-numeric/prediction.json \
    --out-dir gpu/optimizations/p2-gpu-fast-numeric/results
  $PY gpu/optimizations/p2-gpu-fast-numeric/tools/collect_p2_ablation.py
  if [ -f "$W/runs/0000-c0/record.json" ] && [ -f "$W/runs/0660-c0/record.json" ]; then
    $PY gpu/optimizations/p2-gpu-fast-numeric/tools/collect_p2_full1000.py --work "$W"
  fi
}

run_nano_collect() {
  $PY gpu/optimizations/p3-gpu-fast-numeric/tools/native_collect_full12.py
  $PY gpu/optimizations/p3-gpu-fast-numeric/tools/native_collect_full12_provenance.py
}

case "$STAGE" in
  evidence) run_evidence ;;
  collect) run_p2_collect; run_nano_collect ;;
  p2-run)
    bash gpu/optimizations/p2-gpu-fast-numeric/tools/build_p2_rtl.sh
    for k in 0 1 2 3; do bash gpu/optimizations/p2-gpu-fast-numeric/tools/run_p2_rtl.sh "$k" 4; done
    ;;
  nano-build)
    $PY gpu/optimizations/p3-gpu-fast-numeric/tools/native_build_full12.py
    ;;
  nano-run)
    $PY gpu/optimizations/p3-gpu-fast-numeric/tools/native_run_full12.py
    ;;
  all) run_evidence; run_p2_collect; run_nano_collect ;;
  *) echo "usage: $0 evidence|collect|p2-run|nano-build|nano-run|all" >&2; exit 2 ;;
esac
echo "GPU reproduction stage '$STAGE' complete."
