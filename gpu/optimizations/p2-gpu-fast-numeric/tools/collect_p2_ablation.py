#!/usr/bin/env python3
"""Collect post-hoc diagnostic ablation variants for the P2 GPU optimization.

These variants were built *after* the pre-registered prediction/measurement to
explain why measured instruction savings exceeded the conservative prediction.
They are not used to alter the prediction.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ORDINALS = (330, 340, 350, 360, 370, 450, 490, 500, 570, 990)
VARIANTS = {
    "A_q5_only": (
        Path("/home/ywt/gpu-resignoff/p2-diag/variant_A_q5_only.c"),
        Path("/home/ywt/gpu-resignoff/p2-diag/work-A.txt"),
    ),
    "B_um_only": (
        Path("/home/ywt/gpu-resignoff/p2-diag/variant_B_um_only.c"),
        Path("/home/ywt/gpu-resignoff/p2-diag/work-B.txt"),
    ),
    "C_exp_baseline_rne": (
        Path("/home/ywt/gpu-resignoff/p2-diag/variant_C_exp_only.c"),
        Path("/home/ywt/gpu-resignoff/p2-diag/work-C.txt"),
    ),
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def norm_out(out, fault=0):
    o = dict(out or {})
    o.pop("ordinal", None)
    if o.get("actual_status") == "UNSUPPORTED_BUS_INJECTION" and fault == 1:
        o["actual_status"] = "BUS_ERROR"
    return o


def expected_ok(golden, rec):
    out = rec["output"]
    if golden["expected_status"] == "OK":
        return out.get("actual_status") == "OK" and out.get("actual_bits") == golden["output_bits"]
    if golden["expected_status"] == "BUS_ERROR":
        return out.get("actual_status") == "UNSUPPORTED_BUS_INJECTION" and rec.get("device_fault") == 1
    return out.get("actual_status") == golden["expected_status"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
    ap.add_argument("--p2-work-file", default="/home/ywt/gpu-resignoff/p2-gpu-work.txt")
    ap.add_argument("--vectors", default="/home/ywt/gpu-resignoff/sources/data/golden/vectors.jsonl")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    repo = Path(args.repo)
    p2dir = repo / "gpu/optimizations/p2-gpu-fast-numeric"
    out_path = Path(args.out) if args.out else p2dir / "results/posthoc-ablation.json"

    metrics = json.loads((p2dir / "results/metrics.json").read_text(encoding="utf-8"))
    full_rows = {r["ordinal"]: r for r in metrics["rows"]}
    frozen = {}
    for line in (repo / "gpu/assets/data/records/gpu.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            frozen[r["ordinal"]] = r["observation"]
    vectors = [json.loads(l) for l in Path(args.vectors).read_text(encoding="utf-8").splitlines() if l.strip()]
    p2_work = Path(Path(args.p2_work_file).read_text().strip())

    def read_rec(work, o, cls=0):
        p = work / "runs" / f"{o:04d}-c{cls}" / "record.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None

    full_rec = {}
    for o in ORDINALS:
        rec = read_rec(p2_work, o, 0)
        if rec is None:
            raise SystemExit(f"missing final P2 record {o}")
        if not rec.get("complete") or not expected_ok(vectors[o]["golden"], rec):
            raise SystemExit(f"final P2 record {o} failed golden check")
        full_rec[o] = rec

    variants = {}
    for name, (src, work_txt) in VARIANTS.items():
        work = Path(work_txt.read_text().strip())
        rows = {}
        for o in ORDINALS:
            rec = read_rec(work, o, 0)
            if rec is None:
                raise SystemExit(f"missing {name} record {o}")
            ok = expected_ok(vectors[o]["golden"], rec)
            same = norm_out(rec.get("output"), rec.get("device_fault", 0)) == norm_out(
                full_rec[o].get("output"), full_rec[o].get("device_fault", 0)
            )
            if not rec.get("complete") or not ok or not same:
                raise SystemExit(f"{name} record {o} failed complete/golden/full-output check")
            base = frozen[o]
            rows[str(o)] = dict(
                cycles=rec["cycles"],
                instructions=rec["instructions"],
                baseline_cycles=base["cycles"],
                baseline_instructions=base["instructions"],
                saved_cycles=base["cycles"] - rec["cycles"],
                saved_instructions=base["instructions"] - rec["instructions"],
                expected_status=vectors[o]["golden"]["expected_status"],
                complete=True,
                match_golden=True,
                match_final_output=True,
            )
        variants[name] = dict(
            source_sha256=sha(src),
            build_work=str(work),
            records=rows,
        )

    rows_out = {}
    for o in ORDINALS:
        fr = full_rows[o]
        base = frozen[o]
        row = dict(
            ordinal=o,
            case_id=fr["case_id"],
            scenario=fr["scenario"],
            expected_status=fr["expected_status"],
            seed=fr["seed"],
            input_sha256=fr["input_sha256"],
            n_q5_calls=fr["n_q5_calls"],
            n_exp_calls=fr["n_exp_calls"],
            baseline_cycles=base["cycles"],
            baseline_instructions=base["instructions"],
            final_cycles=full_rec[o]["cycles"],
            final_instructions=full_rec[o]["instructions"],
            final_saved_cycles=base["cycles"] - full_rec[o]["cycles"],
            final_saved_instructions=base["instructions"] - full_rec[o]["instructions"],
            variants={},
        )
        for name, v in variants.items():
            vr = v["records"][str(o)]
            row["variants"][name] = dict(
                cycles=vr["cycles"],
                instructions=vr["instructions"],
                saved_cycles=vr["saved_cycles"],
                saved_instructions=vr["saved_instructions"],
            )
        rows_out[str(o)] = row

    data = dict(
        schema_version=1,
        purpose="Post-hoc diagnostic variants to explain prediction deviation; not used to alter pre-registered prediction.",
        final_p2=dict(
            scalar_sha256=sha(p2dir / "student_mini_scalar_p2.c"),
            build_work=str(p2_work),
        ),
        variants=variants,
        tested_ordinals=list(ORDINALS),
        notes={
            "A_q5_only": "P3 4-line fast Q5.11 helper replaces course_int32_scale_to_q5_11; baseline update/merge helpers retained.",
            "B_um_only": "Baseline Q5.11 helper; p2_update/p2_merge (inline exp + shift15 RNE) used.",
            "C_exp_baseline_rne": "Fast Q5.11 + inline exp, but baseline rne(...,32768) retained in p2_update/p2_merge.",
            "all_variant_outputs": "Every tested variant record is complete, matches golden, and is bit-identical to final P2 output.",
        },
        rows=rows_out,
    )
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
