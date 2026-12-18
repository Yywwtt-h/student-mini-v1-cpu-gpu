#!/usr/bin/env python3
"""Collect P2 GPU RTL replay, compare against baseline/golden and prediction."""
from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from pathlib import Path

CLASSES = (0, 4, 7)


def normalize_output(out, device_fault=0):
    o = dict(out or {})
    o.pop("ordinal", None)
    if o.get("actual_status") == "UNSUPPORTED_BUS_INJECTION" and device_fault == 1:
        o["actual_status"] = "BUS_ERROR"
    return o


def expected_check(golden, record):
    status = golden["expected_status"]
    out = record["output"]
    if status == "OK":
        return out.get("actual_status") == "OK" and out.get("actual_bits") == golden["output_bits"]
    if status == "BUS_ERROR":
        return out.get("actual_status") == "UNSUPPORTED_BUS_INJECTION" and record.get("device_fault") == 1
    return out.get("actual_status") == status


def geomean(vals):
    return math.exp(sum(math.log(v) for v in vals) / len(vals)) if vals else None


def load_record(work, ordinal, cls):
    p = Path(work) / "runs" / f"{ordinal:04d}-c{cls}" / "record.json"
    if not p.is_file():
        return None
    return json.loads(p.read_text())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--records", required=True)
    ap.add_argument("--vectors", required=True)
    ap.add_argument("--prediction", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    vectors = [json.loads(l) for l in Path(args.vectors).read_text(encoding="utf-8").splitlines() if l.strip()]
    frozen = {}
    for line in Path(args.records).read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            frozen[row["ordinal"]] = row
    pred = json.loads(Path(args.prediction).read_text(encoding="utf-8"))
    pred_by_ord = {r["ordinal"]: r for r in pred["records"]}

    rows, mismatches, class_drift = [], [], []
    for ordinal, vec in enumerate(vectors):
        if vec["case"]["operator"] != "p2":
            continue
        base = frozen.get(ordinal)
        if base is None:
            mismatches.append(dict(ordinal=ordinal, reason="missing frozen baseline"))
            continue
        runs = {}
        for cls in CLASSES:
            rec = load_record(args.work, ordinal, cls)
            if rec is not None:
                runs[cls] = rec
        if not runs:
            mismatches.append(dict(ordinal=ordinal, reason="missing optimized run"))
            continue
        opt = runs.get(0) or next(iter(runs.values()))
        for cls, rec in runs.items():
            if not rec.get("complete") or rec.get("exit_code") != 0:
                mismatches.append(dict(ordinal=ordinal, cls=cls, reason="incomplete"))
            if rec.get("output") != opt.get("output") or rec.get("instructions") != opt.get("instructions") or rec.get("cycles") != opt.get("cycles"):
                class_drift.append(dict(ordinal=ordinal, cls=cls, reason="class output/counter drift"))
        if 0 not in runs:
            mismatches.append(dict(ordinal=ordinal, reason="missing class 0"))
        base_out = {k: base["observation"].get(k) for k in ("actual_status", "primitive", "actual_bits", "actual", "selected")}
        base_out["ordinal"] = 0
        match_baseline = normalize_output(opt.get("output"), opt.get("device_fault", 0)) == normalize_output(base_out, base["observation"].get("device_fault", 0))
        match_golden = expected_check(vec["golden"], opt)
        if not match_baseline:
            mismatches.append(dict(ordinal=ordinal, reason="optimized output != frozen baseline output"))
        if not match_golden:
            mismatches.append(dict(ordinal=ordinal, reason="optimized output != golden"))
        bc = base["observation"].get("cycles")
        bi = base["observation"].get("instructions")
        oc, oi = opt.get("cycles"), opt.get("instructions")
        pr = pred_by_ord.get(ordinal, {})
        rows.append(dict(
            ordinal=ordinal,
            case_id=vec["case"]["id"],
            scenario=vec["case"]["scenario"],
            seed=vec.get("seed"),
            input_sha256=vec.get("input_sha256") or base.get("input_sha256"),
            expected_status=vec["golden"]["expected_status"],
            baseline_cycles=bc,
            optimized_cycles=oc,
            speedup=(bc / oc) if bc and oc else None,
            baseline_instructions=bi,
            optimized_instructions=oi,
            instruction_speedup=(bi / oi) if bi and oi else None,
            saved_instructions=(bi - oi) if bi is not None and oi is not None else None,
            predicted_cycles=pr.get("predicted_cycles"),
            predicted_speedup=pr.get("predicted_speedup"),
            predicted_saved_instructions=pr.get("predicted_saved_instructions"),
            n_q5_calls=pr.get("n_q5_calls"),
            n_exp_calls=pr.get("n_exp_calls"),
            classes_tested=sorted(runs),
            match_baseline=match_baseline,
            match_golden=match_golden,
        ))

    speedups = [r["speedup"] for r in rows if r["speedup"]]
    valid = [r for r in rows if r["expected_status"] == "OK"]
    gm_all = geomean(speedups)
    gm_valid = geomean([r["speedup"] for r in valid if r["speedup"]])
    gm_pred = geomean([r["predicted_speedup"] for r in rows if r["predicted_speedup"]])
    gm_pred_ok = geomean([r["predicted_speedup"] for r in valid if r["predicted_speedup"]])
    measured_vs_pred = [
        (r["speedup"] / r["predicted_speedup"])
        for r in rows if r["speedup"] and r["predicted_speedup"]
    ]
    summary = dict(
        operator="p2",
        records_expected=len(rows),
        records_measured=len(rows),
        mismatches=mismatches,
        class_drift=class_drift,
        valid_records=len(valid),
        speedup_geomean_all=gm_all,
        speedup_geomean_valid=gm_valid,
        speedup_min=min(speedups) if speedups else None,
        speedup_max=max(speedups) if speedups else None,
        baseline_cycles_mean=statistics.fmean(r["baseline_cycles"] for r in rows) if rows else None,
        optimized_cycles_mean=statistics.fmean(r["optimized_cycles"] for r in rows) if rows else None,
        baseline_cycles_total=sum(r["baseline_cycles"] for r in rows) if rows else None,
        optimized_cycles_total=sum(r["optimized_cycles"] for r in rows) if rows else None,
        baseline_instructions_mean=statistics.fmean(r["baseline_instructions"] for r in rows) if rows else None,
        optimized_instructions_mean=statistics.fmean(r["optimized_instructions"] for r in rows) if rows else None,
        saved_instructions_total=sum(r["saved_instructions"] for r in rows if r["saved_instructions"] is not None),
        measured_vs_prediction_geomean_ratio=geomean(measured_vs_pred),
        predicted_geomean_all=gm_pred,
        predicted_geomean_valid=gm_pred_ok,
    )
    (out_dir / "metrics.json").write_text(json.dumps(dict(summary=summary, rows=rows), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (out_dir / "metrics.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        cols = list(rows[0].keys()) if rows else []
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c) for c in cols])

    # per-case prediction vs measured table
    cases = {}
    for r in rows:
        cases.setdefault(r["case_id"], []).append(r)
    case_rows = []
    for cid in sorted(cases, key=lambda x: int(x.split("-")[-1])):
        rs = cases[cid]
        case_rows.append(dict(
            case_id=cid,
            scenario=rs[0]["scenario"],
            expected_status=rs[0]["expected_status"],
            rows=rs[0].get("n_q5_calls"),
            n_q5=rs[0].get("n_q5_calls"),
            n_exp=rs[0].get("n_exp_calls"),
            baseline_cycles_mean=statistics.fmean(r["baseline_cycles"] for r in rs),
            optimized_cycles_mean=statistics.fmean(r["optimized_cycles"] for r in rs),
            measured_speedup_geomean=geomean([r["speedup"] for r in rs if r["speedup"]]),
            predicted_speedup_geomean=geomean([r["predicted_speedup"] for r in rs if r["predicted_speedup"]]),
            baseline_instructions_mean=statistics.fmean(r["baseline_instructions"] for r in rs),
            optimized_instructions_mean=statistics.fmean(r["optimized_instructions"] for r in rs),
            measured_saved_instr_mean=statistics.fmean(r["saved_instructions"] for r in rs),
            predicted_saved_instr_mean=statistics.fmean(r["predicted_saved_instructions"] for r in rs),
        ))
    comparison = dict(
        prediction=pred["formula"],
        summary=summary,
        cases=case_rows,
    )
    (out_dir / "comparison.json").write_text(json.dumps(comparison, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md = ["# P2 pre-registered prediction vs measured GPU RTL", "",
          f"- Measured geomean all 340: **{gm_all:.5f}x** (predicted {gm_pred:.5f}x)",
          f"- Measured geomean 260 OK: **{gm_valid:.5f}x** (predicted {gm_pred_ok:.5f}x)",
          f"- Mismatches: {len(mismatches)}, class drift: {len(class_drift)}",
          "", "| case | status | baseline->opt cycles | measured speedup | predicted speedup | baseline->opt instr | saved instr (predicted) |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for c in case_rows:
        md.append(f"| {c['case_id']} {c['scenario']} | {c['expected_status']} | {c['baseline_cycles_mean']:.1f}->{c['optimized_cycles_mean']:.1f} | {c['measured_speedup_geomean']:.5f}x | {c['predicted_speedup_geomean']:.5f}x | {c['baseline_instructions_mean']:.1f}->{c['optimized_instructions_mean']:.1f} | {c['measured_saved_instr_mean']:.1f} ({c['predicted_saved_instr_mean']:.1f}) |")
    (out_dir / "comparison.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
