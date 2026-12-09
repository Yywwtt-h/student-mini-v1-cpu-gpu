#!/usr/bin/env bash
# Resume the 9000-die GPU-only re-signoff, one checkpoint at a time.
#
#   resume-9000.sh plan      print the plan and preconditions (default)
#   resume-9000.sh gp        flat synth + floorplan + global placement
#   resume-9000.sh split     compute the 9000 quadrant split
#   resume-9000.sh partition cut the placed flat database into four quadrants
#   resume-9000.sh blocks    generate block configs, then run four blocks
#   resume-9000.sh top       assemble and route the hierarchical top
#   resume-9000.sh sta       full-chip sign-off STA
#   resume-9000.sh evidence  assemble the signoff JSON
#   resume-9000.sh all       run the stages in order
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CHIP=$(cd "$HERE/.." && pwd)
REPO=$(cd "$CHIP/.." && pwd)
TOOLS="$CHIP/tools"
ROOT=/home/ywt/gpu-resignoff
FLOW=/home/ywt/src/orfs-clean-aabf2a/flow
OPENROAD=/home/ywt/.local/bin/openroad
FLAT="$FLOW/results/sky130hd/vortex_physical_top/gpu-flat-fault"
SPLIT_FILE="$ROOT/results/split9000.txt"
BLOCKS="$ROOT/sources/build/student-mini/gpu-blocks-v1"

stage=${1:-plan}

check_preconditions() {
  [ -d "$ROOT" ] || { echo "missing $ROOT" >&2; exit 1; }
  [ -x "$OPENROAD" ] || { echo "missing $OPENROAD" >&2; exit 1; }
  [ -d "$FLOW" ] || { echo "missing $FLOW" >&2; exit 1; }
  bash "$REPO/shared/tools/chip-guard.sh" gpu
}

latest_partition() {
  python3 - <<'PY'
import json, pathlib
root = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition')
best = None
for f in root.glob('*/completion.json'):
    try:
        v = json.loads(f.read_text())
    except Exception:
        continue
    if v.get('status') == 'GPU_QUADRANT_PARTITION_STAGE_PASS':
        candidate = (f.stat().st_mtime, f)
        if best is None or candidate[0] > best[0]:
            best = candidate
print(best[1].parent if best else '')
PY
}

case "$stage" in
  plan)
    cat <<'EOF'
9000-die GPU re-signoff plan (all commands run from WSL):
  1. resume-9000.sh gp        -> 3_3_place_gp.odb (STUDENT_MINI_SKIP_FLOORPLAN_REPAIR=1)
  2. resume-9000.sh split     -> results/split9000.txt
  3. resume-9000.sh partition -> gpu-quadrant-partition/<key>/
  4. resume-9000.sh blocks    -> gpu-blocks-v1 + gpu-block-physical/q*/
  5. resume-9000.sh top       -> gpu-top-v1 + platform-physical
  6. resume-9000.sh sta       -> gpu-fullchip-sta
  7. resume-9000.sh evidence  -> results/gpu-physical-signoff.json
Before stage 1: free -g >= 10 GiB, no CPU heavy flow, no wsl --shutdown loop.
Co-resident with CPU requires CO_RESIDENT=1.
EOF
    ;;
  gp)
    check_preconditions
    bash "$TOOLS/gpu_flat_gp.sh"
    test -s "$FLAT/3_3_place_gp.odb"
    echo "gp done: $FLAT/3_3_place_gp.odb"
    ;;
  split)
    check_preconditions
    test -s "$FLAT/3_3_place_gp.odb" || { echo "run 'gp' first" >&2; exit 1; }
    mkdir -p "$ROOT/results"
    "$OPENROAD" -exit -no_splash "$TOOLS/split9000.tcl" 2>&1 | tee "$ROOT/logs/split9000.log"
    split=$(awk '/^SPLIT /{print $2, $3, $4, $5}' "$ROOT/logs/split9000.log" | tail -1)
    [ -n "$split" ] || { echo "SPLIT not found in split9000.log" >&2; exit 1; }
    echo "$split" > "$SPLIT_FILE"
    echo "split saved: $SPLIT_FILE -> $split"
    ;;
  partition)
    check_preconditions
    test -s "$SPLIT_FILE" || { echo "run 'split' first" >&2; exit 1; }
    export SPLIT=$(cat "$SPLIT_FILE")
    DIE=9000 SPLIT="$SPLIT" bash "$TOOLS/gpu_partition3.sh"
    ;;
  blocks)
    check_preconditions
    DIE=9000 bash "$TOOLS/gpu_prepare_blocks.sh"
    bash "$TOOLS/gpu_blocks_all.sh"
    ;;
  top)
    check_preconditions
    part=$(latest_partition)
    [ -n "$part" ] || { echo "no passing partition; run 'partition' first" >&2; exit 1; }
    python3 "$TOOLS/gpu_top.py" "$BLOCKS" "$part/completion.json" 2>&1 | tee "$ROOT/logs/gpu_top.log"
    ;;
  sta)
    check_preconditions
    python3 "$TOOLS/gpu_sta.py" 2>&1 | tee "$ROOT/logs/gpu_sta.log"
    ;;
  evidence)
    check_preconditions
    python3 "$TOOLS/gpu_evidence.py" 2>&1 | tee "$ROOT/logs/gpu_evidence.log"
    ;;
  all)
    "$0" gp
    "$0" split
    "$0" partition
    "$0" blocks
    "$0" top
    "$0" sta
    "$0" evidence
    ;;
  *)
    echo "unknown stage: $stage" >&2
    exit 2
    ;;
esac
