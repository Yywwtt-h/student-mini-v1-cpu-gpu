#!/usr/bin/env python3
"""Analyze the full 1000-case before/after CPU routed-netlist gate replay.

Reads the two raw STUDENT_CPU console transcripts captured from the final A2
routed netlist (`6_final.v`, zero-delay Verilator functional gate simulation
with the final routed SRAM/ROM macro behavioral models and SDRAM init images),
verifies every output/status/primitive/selection bit against the frozen golden
vectors, cross-checks all cycles/instructions/bus counters against the RTL
1000-case replay, and computes the per-case/per-operator cycle speedups.

The routed netlist is identical for both arms; only the firmware program in
the 13 ROM-bank behavioral models and the SDRAM input-image init files change
(the same arrangement used by `run_cpu_1000_rtl.sh` for the RTL runs).
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import statistics
from pathlib import Path

from analyze_cpu_1000_rtl import geomean, parse_transcript, sha256

ROOT = Path(__file__).resolve().parents[3]


def category_of(case_id: str, scenario: str) -> str:
    digits = "".join(ch for ch in case_id if ch.isdigit())
    if digits:
        n = int(digits[-2:]) if len(digits) >= 2 else int(digits)
        if 1 <= n <= 12:
            return "A2.1_basic_01_12"
        if 13 <= n <= 24:
            return "A2.2_boundary_13_24"
        if 25 <= n <= 30:
            return "A2.3_layout_illegal_25_30"
        if n >= 31:
            return "A2.4_protocol_31_plus"
    if scenario in {"minimum", "maximum", "half"}:
        return "A2.2_boundary_13_24"
    return "unclassified"


def op_summary(rows):
    ratios = [r["ratio"] for r in rows]
    bc = sum(r["baseline_cycles"] for r in rows)
    oc = sum(r["optimized_cycles"] for r in rows)
    bi = sum(r["baseline_instructions"] for r in rows)
    oi = sum(r["optimized_instructions"] for r in rows)
    bib = sum(r["baseline_ibus_bytes"] for r in rows)
    oib = sum(r["optimized_ibus_bytes"] for r in rows)
    bdb = sum(r["baseline_dbus_bytes"] for r in rows)
    odb = sum(r["optimized_dbus_bytes"] for r in rows)
    return {
        "cases": len(rows),
        "case_weighted_geomean_speedup": geomean(ratios),
        "geomean_speedup_pct": (geomean(ratios) - 1.0) * 100.0,
        "arith_mean_speedup_pct": statistics.fmean(r["speedup_pct"] for r in rows),
        "median_speedup_pct": statistics.median(r["speedup_pct"] for r in rows),
        "min_speedup_pct": min(r["speedup_pct"] for r in rows),
        "max_speedup_pct": max(r["speedup_pct"] for r in rows),
        "baseline_cycles_sum": bc,
        "optimized_cycles_sum": oc,
        "total_cycles_speedup_pct": (bc / oc - 1.0) * 100.0,
        "baseline_instructions_sum": bi,
        "optimized_instructions_sum": oi,
        "instructions_change_pct": (oi / bi - 1.0) * 100.0,
        "baseline_ibus_bytes_sum": bib,
        "optimized_ibus_bytes_sum": oib,
        "ibus_change_pct": (oib / bib - 1.0) * 100.0,
        "baseline_dbus_bytes_sum": bdb,
        "optimized_dbus_bytes_sum": odb,
        "dbus_change_pct": (odb / bdb - 1.0) * 100.0,
    }


def rel(p: Path, root: Path) -> str:
    try:
        return p.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(p)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--baseline-log", type=Path, required=True)
    ap.add_argument("--optimized-log", type=Path, required=True)
    ap.add_argument("--rtl-json", type=Path, required=True)
    ap.add_argument("--metadata", type=Path, default=None)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    root = args.root.resolve()
    baseline = parse_transcript(args.baseline_log)
    optimized = parse_transcript(args.optimized_log)
    goldens = [json.loads(line) for line in
               (root / "cpu/assets/data/golden/vectors.jsonl").read_text(encoding="utf-8").splitlines()
               if line.strip()]
    records = [json.loads(line) for line in
               (root / "cpu/assets/data/records/cpu.jsonl").read_text(encoding="utf-8").splitlines()
               if line.strip()]
    rtl = json.loads(args.rtl_json.read_text(encoding="utf-8"))
    rtl_cases = {r["ordinal"]: r for r in rtl["cases"]}
    if not (len(baseline) == len(optimized) == len(goldens) == len(records) == 1000):
        raise ValueError("row count mismatch")

    mismatches = {"baseline_vs_golden": [], "optimized_vs_golden": [],
                  "optimized_vs_frozen_baseline_record": []}
    gate_rtl_diff = []
    category = {"baseline_pass": collections.Counter(), "optimized_pass": collections.Counter(),
                "total": collections.Counter()}
    per_case = []
    by_operator = collections.defaultdict(list)
    for i, (b, o, g, rec) in enumerate(zip(baseline, optimized, goldens, records)):
        case = g["case"]
        cid, seed, op = case["id"], g["seed"], case["operator"]
        cat = category_of(cid, case.get("scenario", ""))
        category["total"][cat] += 1
        exp_status = g["golden"]["expected_status"]
        exp_bits = g["golden"].get("output_bits", [])
        exp_sel = [x for ids in g["golden"].get("selected_token_ids", []) for x in ids]
        exp_prim = g["golden"].get("primitive_witness_result", 0)
        for label, row, arm in (("baseline_vs_golden", b, "baseline"),
                                ("optimized_vs_golden", o, "optimized")):
            ok = row["actual_status"] == exp_status and row["actual_bits"] == exp_bits
            if op == "p1":
                ok = ok and row["selected"] == exp_sel
            if "primitive_witness_result" in g["golden"]:
                ok = ok and row["primitive"] == exp_prim
            if ok:
                category[arm + "_pass"][cat] += 1
            else:
                mismatches[label].append({
                    "ordinal": i, "case_id": cid, "seed": seed,
                    "expected_status": exp_status, "actual_status": row["actual_status"],
                })
        fr = rec["observation"]
        if (o["actual_status"] != fr["actual_status"] or
                o["actual_bits"] != fr["actual_bits"] or
                o["selected"] != fr["selected"] or o["primitive"] != fr["primitive"]):
            mismatches["optimized_vs_frozen_baseline_record"].append(
                {"ordinal": i, "case_id": cid, "seed": seed})
        ratio = b["cycles"] / o["cycles"]
        row = {
            "ordinal": i, "case_id": cid, "seed": seed, "operator": op,
            "scenario": case.get("scenario"),
            "category": cat,
            "baseline_cycles": b["cycles"], "optimized_cycles": o["cycles"],
            "ratio": ratio, "speedup_pct": (ratio - 1.0) * 100.0,
            "baseline_instructions": b["instructions"],
            "optimized_instructions": o["instructions"],
            "baseline_ibus_bytes": b["ibus_bytes"],
            "optimized_ibus_bytes": o["ibus_bytes"],
            "baseline_dbus_bytes": b["dbus_bytes"],
            "optimized_dbus_bytes": o["dbus_bytes"],
            "baseline_dma_bytes": b["dma_bytes"],
            "optimized_dma_bytes": o["dma_bytes"],
            "status": o["actual_status"],
        }
        per_case.append(row)
        by_operator[op].append(row)
        rc = rtl_cases.get(i)
        if rc is None:
            gate_rtl_diff.append({"ordinal": i, "reason": "missing RTL case"})
        else:
            fields = [
                ("baseline_cycles", b["cycles"], rc["baseline_cycles"]),
                ("optimized_cycles", o["cycles"], rc["optimized_cycles"]),
                ("baseline_instructions", b["instructions"], rc["baseline_instructions"]),
                ("optimized_instructions", o["instructions"], rc["optimized_instructions"]),
                ("baseline_ibus_bytes", b["ibus_bytes"], rc["baseline_ibus_bytes"]),
                ("optimized_ibus_bytes", o["ibus_bytes"], rc["optimized_ibus_bytes"]),
                ("baseline_dbus_bytes", b["dbus_bytes"], rc["baseline_dbus_bytes"]),
                ("optimized_dbus_bytes", o["dbus_bytes"], rc["optimized_dbus_bytes"]),
            ]
            for field, gv, rv in fields:
                if gv != rv:
                    gate_rtl_diff.append({"ordinal": i, "field": field,
                                          "gate": gv, "rtl": rv})

    ratios = [r["ratio"] for r in per_case]
    slower = sorted([r for r in per_case if r["ratio"] < 1.0], key=lambda r: r["ratio"])
    faster = [r for r in per_case if r["ratio"] > 1.0]
    equal = [r for r in per_case if r["ratio"] == 1.0]
    all_summary = op_summary(per_case)
    meta = json.loads(args.metadata.read_text(encoding="utf-8")) if args.metadata and args.metadata.is_file() else {}
    out = {
        "schema_version": 1,
        "scope": "CPU 1000-case scalar operator kernel on the final A2 routed gate netlist "
                 "(6_final.v, zero-delay Verilator functional gate simulation with final router-"
                 "connected SRAM/ROM macro behavioral models and SDRAM input-image init files); "
                 "baseline and optimized firmware images rebuilt with the same scratch BIOS/scaffold",
        "gate_engine": "Verilator 5.032 --binary -O2 zero-delay functional cells_timing.v + "
                       "macro_sim_model.v + sdram_model.v + 13 ROM-bank behavioral models + "
                       "router netlist 6_final.v; UART console capture testbench tb_scalar.sv",
        "inputs": {
            "baseline_log": rel(args.baseline_log, root),
            "optimized_log": rel(args.optimized_log, root),
            "baseline_log_sha256": sha256(args.baseline_log),
            "optimized_log_sha256": sha256(args.optimized_log),
            "metadata": rel(args.metadata, root) if args.metadata else None,
            "metadata_sha256": sha256(args.metadata) if args.metadata and args.metadata.is_file() else None,
        },
        "netlist_sha256": meta.get("netlist_sha256") or sha256(
            root / "cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/final-2026-12-16/6_final.v.gz"),
        "golden_vectors_sha256": sha256(root / "cpu/assets/data/golden/vectors.jsonl"),
        "frozen_cpu_records_sha256": sha256(root / "cpu/assets/data/records/cpu.jsonl"),
        "rtl_reference": {
            "path": rel(args.rtl_json, root),
            "sha256": sha256(args.rtl_json),
            "scope": rtl.get("scope"),
        },
        "all_1000": {
            **all_summary,
            "cases": 1000,
            "faster_cases": len(faster), "equal_cases": len(equal), "slower_cases": len(slower),
            "slower_list": slower,
            "mismatches": mismatches,
            "output_match_baseline_vs_golden": not mismatches["baseline_vs_golden"],
            "output_match_optimized_vs_golden": not mismatches["optimized_vs_golden"],
            "output_match_optimized_vs_frozen_record": not mismatches["optimized_vs_frozen_baseline_record"],
            "by_checklist_category_pass": {
                cat: {"total": category["total"][cat],
                      "baseline_pass": category["baseline_pass"][cat],
                      "optimized_pass": category["optimized_pass"][cat]}
                for cat in sorted(category["total"])
            },
        },
        "gate_vs_rtl": {
            "note": "All gate cycles/instructions/ibus/dbus counters must equal the fresh same-scaffold RTL replay case by case.",
            "differing_fields": gate_rtl_diff,
            "all_1000_identical": not gate_rtl_diff,
            "gate_geomean_speedup": all_summary["case_weighted_geomean_speedup"],
            "rtl_geomean_speedup": rtl["all_1000"]["case_weighted_geomean_speedup"],
            "gate_baseline_cycles_sum": all_summary["baseline_cycles_sum"],
            "rtl_baseline_cycles_sum": rtl["all_1000"]["baseline_cycles_sum"],
            "gate_optimized_cycles_sum": all_summary["optimized_cycles_sum"],
            "rtl_optimized_cycles_sum": rtl["all_1000"]["optimized_cycles_sum"],
        },
        "arms": meta.get("arms", {}),
        "by_operator": {op: op_summary(by_operator[op]) for op in ("p1", "p2", "p3")},
        "cases": per_case,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(args.out), "all_1000": {k: v for k, v in out["all_1000"].items()
                       if k not in ("slower_list", "mismatches")},
                      "gate_vs_rtl": out["gate_vs_rtl"]}, indent=2))
    return 0 if (all(out["all_1000"][k] for k in (
        "output_match_baseline_vs_golden", "output_match_optimized_vs_golden",
        "output_match_optimized_vs_frozen_record")) and out["gate_vs_rtl"]["all_1000_identical"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
