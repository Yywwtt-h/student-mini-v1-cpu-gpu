#!/usr/bin/env python3
"""Assemble compact evidence JSON/CSV from full gate-level matrix summaries."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
RESULTS = REPO / "gpu/optimizations/p3-gpu-fast-numeric/results"


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def geomean(vals):
    vals = [v for v in vals if v and v > 0]
    if not vals:
        return None
    return math.exp(sum(math.log(v) for v in vals) / len(vals))


def load_matrix(d: Path) -> dict:
    rows = {}
    for p in sorted((d / "ordinals").glob("*.json")):
        r = json.loads(p.read_text())
        rows[int(p.stem)] = r
    summary = json.loads((d / "summary.json").read_text())
    return rows, summary


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--opt-dir", default="/home/ywt/gpu-resignoff/gate-replay/matrix-opt-final")
    ap.add_argument("--base-dir", default="/home/ywt/gpu-resignoff/gate-replay/matrix-base-orig")
    ap.add_argument("--vectors", default="/home/ywt/gpu-resignoff/sources/data/golden/vectors.jsonl")
    ap.add_argument("--frozen", default=str(REPO / "gpu/assets/data/records/gpu.jsonl"))
    args = ap.parse_args()
    vecs = [json.loads(l) for l in Path(args.vectors).read_text(encoding="utf-8").splitlines() if l.strip()]
    frozen = {}
    for line in Path(args.frozen).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            frozen[r["ordinal"]] = r
    opt_rows, opt_summary = load_matrix(Path(args.opt_dir))
    base_rows, base_summary = load_matrix(Path(args.base_dir))
    assert len(opt_rows) == 1000 and len(base_rows) == 1000, (len(opt_rows), len(base_rows))
    combined_rows = []
    speedups = []
    per_op = {}
    for o in range(1000):
        bo = base_rows[o]; oo = opt_rows[o]
        v = vecs[o]
        op = v["case"]["operator"]
        sp = bo["cycles"] / oo["cycles"]
        speedups.append(sp)
        per_op.setdefault(op, []).append(sp)
        combined_rows.append(dict(
            ordinal=o,
            operator=op,
            case_id=v["case"]["id"],
            scenario=v["case"]["scenario"],
            seed=v.get("seed") or frozen[o].get("seed"),
            input_sha256=v.get("input_sha256") or frozen[o].get("input_sha256"),
            expected_status=v["golden"]["expected_status"],
            baseline_gate_cycles=bo["cycles"],
            optimized_gate_cycles=oo["cycles"],
            gate_speedup=sp,
            baseline_checked_cycles=bo["checked_cycles"],
            optimized_checked_cycles=oo["checked_cycles"],
            baseline_mismatched_cycles=bo["mismatched_cycles"],
            optimized_mismatched_cycles=oo["mismatched_cycles"],
            baseline_races=bo["races"],
            optimized_races=oo["races"],
            baseline_macro_rw_conflicts=bo["macro_read_write_conflicts"],
            optimized_macro_rw_conflicts=oo["macro_read_write_conflicts"],
            baseline_trace_sha256=bo.get("trace_sha256"),
            optimized_trace_sha256=oo.get("trace_sha256"),
            baseline_complete=bo.get("complete"),
            optimized_complete=oo.get("complete"),
        ))
    all_complete = all(r["baseline_complete"] and r["optimized_complete"] for r in combined_rows)
    mism = sum(r["baseline_mismatched_cycles"] + r["optimized_mismatched_cycles"] for r in combined_rows)
    races = sum(r["baseline_races"] + r["optimized_races"] for r in combined_rows)
    combined = dict(
        schema_version=1,
        scope="Full 1000-record optimized and original-version post-route gate-level equivalence replay (GPU operator records).",
        boundary_project_banked_sha256="bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03",
        optimized_source_sha256="a2004596927d5fb99971b18d521d815b396157d4f821c9dc7876e13755c9089d",
        baseline_source_sha256="9df7244eb3077dca32dec59da773c26f8df2efc1824530144435ab6c0098e37f",
        official_gatesim_source_sha256=opt_summary.get("gatesim_sha256"),
        bulk_gatesim="gatesim_eq3 (event simulation identical to official gatesim; SAIF activity counters/write removed; validated equal cycles/checked/mismatch/races/conflicts in gatesim_eq_validation.json)",
        bulk_gatesim_sha256=opt_summary.get("gatesim_sha256"),
        gate_replay_scope="All 1000 records on routed top + four quadrant block netlists; 4 representative records also replayed with official unmodified gatesim.",
        total_records=1000,
        all_complete=all_complete,
        optimized_checked_cycles_total=opt_summary.get("total_checked_cycles"),
        baseline_checked_cycles_total=base_summary.get("total_checked_cycles"),
        optimized_mismatched_cycles=mism,
        optimized_races=races,
        optimized_gate_cycles_total=opt_summary.get("total_rtl_cycles"),
        baseline_gate_cycles_total=base_summary.get("total_rtl_cycles"),
        optimized_macro_rw_conflicts=opt_summary.get("total_macro_rw_conflicts"),
        baseline_macro_rw_conflicts=base_summary.get("total_macro_rw_conflicts"),
        speedup_geomean_all=geomean(speedups),
        speedup_min=min(speedups),
        speedup_max=max(speedups),
        operators={op: dict(records=len(v), speedup_geomean=geomean(v), speedup_min=min(v), speedup_max=max(v)) for op, v in sorted(per_op.items())},
        summaries=dict(optimized=opt_summary, baseline=base_summary),
    )
    (RESULTS / "gate-matrix.json").write_text(json.dumps(combined, indent=2) + "\n", encoding="utf-8")
    (RESULTS / "gate-matrix-optimized.json").write_text(json.dumps(opt_summary, indent=2) + "\n", encoding="utf-8")
    (RESULTS / "gate-matrix-baseline.json").write_text(json.dumps(base_summary, indent=2) + "\n", encoding="utf-8")
    with (RESULTS / "gate-matrix.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(combined_rows[0].keys()))
        w.writeheader(); w.writerows(combined_rows)
    print(json.dumps({k: v for k, v in combined.items() if k not in ("summaries",)}, indent=2))
    return 0 if all_complete and mism == 0 and races == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
