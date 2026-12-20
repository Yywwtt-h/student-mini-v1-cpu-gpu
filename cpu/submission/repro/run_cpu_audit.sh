#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
python3 "$ROOT/cpu/submission/scripts/analyze_cpu_1000_rtl.py" \
  --root "$ROOT" \
  --baseline-log "$ROOT/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw/baseline_console.log" \
  --optimized-log "$ROOT/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw/optimized_console.log" \
  --out "$ROOT/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json" >/dev/null
python3 "$ROOT/cpu/submission/scripts/analyze_cpu_1000_gate.py" \
  --root "$ROOT" \
  --baseline-log "$ROOT/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/raw/baseline_console.log" \
  --optimized-log "$ROOT/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/raw/optimized_console.log" \
  --rtl-json "$ROOT/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json" \
  --metadata "$ROOT/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/provenance.json" \
  --out "$ROOT/cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/cpu-1000-gate.json" >/dev/null
python3 "$ROOT/cpu/submission/scripts/audit_cpu_evidence.py" >/dev/null
python3 "$ROOT/cpu/submission/scripts/summarize_cpu_power.py" >/dev/null
python3 "$ROOT/cpu/submission/scripts/build_a1_a2_evidence.py" >/dev/null
python3 "$ROOT/cpu/submission/scripts/verify_submission.py"
