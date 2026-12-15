#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
python3 "$ROOT/cpu/submission/scripts/audit_cpu_evidence.py" >/dev/null
python3 "$ROOT/cpu/submission/scripts/summarize_cpu_power.py" >/dev/null
python3 "$ROOT/cpu/submission/scripts/build_a1_a2_evidence.py" >/dev/null
python3 "$ROOT/cpu/submission/scripts/verify_submission.py"
