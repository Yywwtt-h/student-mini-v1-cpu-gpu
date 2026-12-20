#!/usr/bin/env python3
"""Collect and verify 1000-record RTL port-trace matrices for gate replay."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
RESULTS = REPO / "gpu/optimizations/p3-gpu-fast-numeric/results"
LINE = re.compile(r"^STUDENT_GPU ordinal=(\d+) status=(\d+) primitive=(-?\d+) bits=([0-9a-f,]*) selected=([0-9,]*)")
PERF = re.compile(r"PERF: instrs=(\d+), cycles=(\d+), IPC=([0-9.]+)")
CODE_MAP = {"BAD_DESCRIPTOR": 1, "BAD_LENGTH": 2, "NUMERIC_ERROR": 4}


def geomean(vals):
    return math.exp(sum(math.log(v) for v in vals) / len(vals))


def collect(work: Path, vecs, label: str) -> dict:
    rows = []
    for o in range(1000):
        d = work / "runs" / f"{o:04d}-c0"
        tr = d / "port-trace.txt"
        txt = (d / "transcript.log").read_text(errors="replace")
        m = LINE.search(next((l for l in txt.splitlines() if l.startswith(f"STUDENT_GPU ordinal={o} ")), ""))
        pm = PERF.search(txt)
        v = vecs[o]
        golden = v["golden"]
        exp = golden["expected_status"]
        status = int(m.group(2)) if m else None
        bits = [int(x, 16) for x in m.group(4).split(",") if x] if m else None
        selected = [int(x) for x in m.group(5).split(",") if x] if m else None
        if exp == "OK":
            match = status == 0 and bits == golden["output_bits"]
        elif exp == "BUS_ERROR":
            match = status in (5, 6)
        else:
            match = status == CODE_MAP.get(exp, -1)
        lines = tr.read_text(errors="replace").splitlines() if tr.is_file() else []
        end_ok = bool(lines and lines[-1].startswith("E "))
        rows.append(dict(
            ordinal=o, operator=v["case"]["operator"], case_id=v["case"]["id"],
            scenario=v["case"]["scenario"], seed=v.get("seed"), input_sha256=v.get("input_sha256"),
            expected_status=exp,
            rtl_cycles=int(pm.group(2)) if pm else None,
            rtl_instructions=int(pm.group(1)) if pm else None,
            trace_bytes=tr.stat().st_size if tr.is_file() else None,
            trace_sha256=hashlib.sha256(tr.read_bytes()).hexdigest() if tr.is_file() else None,
            trace_end_ok=end_ok,
            output_status=status,
            output_bits=bits,
            selected=selected,
            output_matches_golden=match,
        ))
    complete = sum(1 for r in rows if r["trace_end_ok"] and r["rtl_cycles"] is not None)
    matched = sum(1 for r in rows if r["output_matches_golden"])
    sp = [rows[o]["rtl_cycles"] for o in range(1000) if rows[o]["rtl_cycles"]]
    summary = dict(
        schema_version=1,
        matrix=label,
        work=str(work),
        records=len(rows),
        complete_traces=complete,
        output_matches_golden=matched,
        total_rtl_cycles=sum(r["rtl_cycles"] for r in rows if r["rtl_cycles"]),
        mean_rtl_cycles=sum(r["rtl_cycles"] for r in rows if r["rtl_cycles"]) / len(sp),
        total_instructions=sum(r["rtl_instructions"] for r in rows if r["rtl_instructions"]),
        boundary_project_banked_sha256="77865a9f6bb178749cf04ae9ae8e3000fffedc8c35a2c166a7d4c84f4389c64d",
        note=("Port traces recorded on the final release-equivalent mapped boundary reconstructed by "
              "tools/reconstruct_final_boundary.py (class 0) with the same activity-trace producer used for gate replay; "
              "the earlier boundary-icache-timing traces are stale and are not used."),
    )
    return dict(summary=summary, rows=rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--opt-work-file", default="/home/ywt/gpu-resignoff/p2-gate-trace-work.txt")
    ap.add_argument("--base-work-file", default="/home/ywt/gpu-resignoff/baseline-gate-trace-work.txt")
    ap.add_argument("--vectors", default="/home/ywt/gpu-resignoff/sources/data/golden/vectors.jsonl")
    args = ap.parse_args()
    vecs = [json.loads(l) for l in Path(args.vectors).read_text(encoding="utf-8").splitlines() if l.strip()]
    opt = collect(Path(Path(args.opt_work_file).read_text().strip()), vecs, "optimized-final")
    base = collect(Path(Path(args.base_work_file).read_text().strip()), vecs, "baseline-original")
    for name, data in (("trace-matrix-optimized.json", opt), ("trace-matrix-baseline.json", base)):
        (RESULTS / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(name, json.dumps(data["summary"], indent=2))
    # RTL-boundary speedup from traces (also exposes baseline protocol-case difference vs frozen).
    sp = {}
    per_op = {}
    for o in range(1000):
        bo = base["rows"][o]["rtl_cycles"]; oo = opt["rows"][o]["rtl_cycles"]
        v = bo / oo
        sp[str(o)] = v
        per_op.setdefault(opt["rows"][o]["operator"], []).append(v)
    cmp = dict(
        schema_version=1,
        scope="RTL port-trace cycles from the gate-replay boundary (class 0) for all 1000 GPU operator records",
        speedup_geomean_all=geomean(list(sp.values())),
        operators={op: dict(records=len(v), speedup_geomean=geomean(v)) for op, v in sorted(per_op.items())},
        note="Baseline is original scalar source 9df7244e... on boundary; optimized is final P3+P2 source a2004596.... 90 protocol-case records differ slightly from frozen baseline cycles (~0.5%) while instructions and outputs match.",
    )
    (RESULTS / "trace-matrix-comparison.json").write_text(json.dumps(cmp, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(cmp, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
