#!/bin/bash
# Run the P2 fast-numeric mapped-core RTL records (default: all 340 P2
# ordinals) through the official GPU platform runner.  Existing completed
# records are skipped by the runner, so this is resumable.
set -euo pipefail
WORK=${WORK:-$(cat /home/ywt/gpu-resignoff/p2-gpu-work.txt)}
SHARD=${1:-0}
SHARDS=${2:-1}
if [ -n "${ORDINALS:-}" ]; then
  ORDS="$ORDINALS"
else
  ORDS="$(seq 330 659) $(seq 990 999)"
fi
cd /home/ywt/gpu-resignoff/sources
# shellcheck disable=SC2086
python3 scripts/run_student_mini_gpu_platform_rtl.py run \
  --work "$WORK" --shard "$SHARD" --shards "$SHARDS" --ordinals $ORDS
