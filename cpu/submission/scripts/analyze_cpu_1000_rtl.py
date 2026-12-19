#!/usr/bin/env python3
"""Analyze the full 1000-case before/after CPU RTL scalar-kernel replay.

Reads two raw STUDENT_CPU console transcripts (baseline and P3 fast-numeric
scalar kernel) and the frozen golden vectors, verifies every output/status/
primitive/selection bit against golden, and computes per-case and per-operator
cycle speedups (ratio baseline_cycles / optimized_cycles) plus geometric mean.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import re
import statistics
from pathlib import Path

PATTERN = re.compile(
    r"^STUDENT_CPU ordinal=(\d+) status=(\d+) "
    r"cycles=(\d+):(\d+) instructions=(\d+):(\d+) "
    r"ibus_bytes=(\d+):(\d+) dbus_bytes=(\d+):(\d+) "
    r"dma_bytes=(\d+):(\d+) primitive=(-?\d+) "
    r"bits=([\da-f,]*) selected=([\d,]*)$"
)
STATUS = {0: "OK", 1: "BAD_DESCRIPTOR", 2: "BAD_LENGTH", 3: "BAD_PAGE",
          4: "NUMERIC_ERROR", 5: "BUS_ERROR", 6: "UNSUPPORTED_BUS_INJECTION"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_transcript(path: Path, expected_count: int = 1000):
    rows = {}
    terminal = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if line.startswith("STUDENT_CPU_COMPLETE "):
            terminal.append(line)
        if not line.startswith("STUDENT_CPU "):
            continue
        m = PATTERN.fullmatch(line)
        if not m:
            raise ValueError(f"{path}: malformed record: {line[:120]}")
        g = m.groups()
        ordinal = int(g[0])
        if ordinal in rows:
            raise ValueError(f"{path}: duplicate ordinal {ordinal}")
        row = {
            "ordinal": ordinal,
            "status_code": int(g[1]),
            "actual_status": STATUS.get(int(g[1]), "UNKNOWN"),
            "primitive": int(g[12]),
            "actual_bits": [int(x, 16) for x in g[13].split(",") if x],
            "selected": [int(x) for x in g[14].split(",") if x],
        }
        for name, at in (("cycles", 2), ("instructions", 4),
                         ("ibus_bytes", 6), ("dbus_bytes", 8), ("dma_bytes", 10)):
            hi, lo = int(g[at]), int(g[at + 1])
            row[name] = (hi << 32) | lo
        if not row["cycles"] or not row["instructions"]:
            raise ValueError(f"{path}: non-progressing counter ordinal {ordinal}")
        rows[ordinal] = row
    if set(rows) != set(range(expected_count)):
        raise ValueError(f"{path}: incomplete transcript ({len(rows)}/{expected_count})")
    if terminal != [f"STUDENT_CPU_COMPLETE count={expected_count}"]:
        raise ValueError(f"{path}: missing/duplicate completion marker")
    return [rows[i] for i in range(expected_count)]


def geomean(values):
    return math.exp(sum(math.log(v) for v in values) / len(values))


def parse_meta(work: Path):
    comp = json.loads((work / "completion.json").read_text(encoding="utf-8"))
    inputs = json.loads((work / "inputs.json").read_text(encoding="utf-8"))
    return comp, inputs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    ap.add_argument("--baseline-log", type=Path, required=True)
    ap.add_argument("--optimized-log", type=Path, required=True)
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
    if not (len(baseline) == len(optimized) == len(goldens) == len(records) == 1000):
        raise ValueError("row count mismatch")

    mismatches = {"baseline_vs_golden": [], "optimized_vs_golden": [],
                  "optimized_vs_frozen_baseline_record": []}
    per_case = []
    by_operator = collections.defaultdict(list)
    for i, (b, o, g, rec) in enumerate(zip(baseline, optimized, goldens, records)):
        case = g["case"]
        cid, seed, op = case["id"], g["seed"], case["operator"]
        if rec["case"]["id"] != cid or rec["seed"] != seed:
            raise ValueError(f"frozen record order mismatch at {i}")
        exp_status = g["golden"]["expected_status"]
        exp_bits = g["golden"].get("output_bits", [])
        exp_sel = [x for ids in g["golden"].get("selected_token_ids", []) for x in ids]
        exp_prim = g["golden"].get("primitive_witness_result", 0)
        for label, row in (("baseline_vs_golden", b), ("optimized_vs_golden", o)):
            ok = row["actual_status"] == exp_status and row["actual_bits"] == exp_bits
            if op == "p1":
                ok = ok and row["selected"] == exp_sel
            if "primitive_witness_result" in g["golden"]:
                ok = ok and row["primitive"] == exp_prim
            if not ok:
                mismatches[label].append({
                    "ordinal": i, "case_id": cid, "seed": seed,
                    "expected_status": exp_status, "actual_status": row["actual_status"],
                })
        fr = rec["observation"]
        if (o["actual_status"] != fr["actual_status"] or
                o["actual_bits"] != fr["actual_bits"] or
                o["selected"] != fr["selected"] or o["primitive"] != fr["primitive"]):
            mismatches["optimized_vs_frozen_baseline_record"].append({
                "ordinal": i, "case_id": cid, "seed": seed})

        ratio = b["cycles"] / o["cycles"]
        rec_out = {
            "ordinal": i, "case_id": cid, "seed": seed, "operator": op,
            "scenario": case.get("scenario"),
            "baseline_cycles": b["cycles"], "optimized_cycles": o["cycles"],
            "ratio": ratio, "speedup_pct": (ratio - 1.0) * 100.0,
            "baseline_instructions": b["instructions"],
            "optimized_instructions": o["instructions"],
            "baseline_ibus_bytes": b["ibus_bytes"],
            "optimized_ibus_bytes": o["ibus_bytes"],
            "baseline_dbus_bytes": b["dbus_bytes"],
            "optimized_dbus_bytes": o["dbus_bytes"],
            "status": o["actual_status"],
        }
        per_case.append(rec_out)
        by_operator[op].append(rec_out)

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
            "baseline_cycles_sum": bc, "optimized_cycles_sum": oc,
            "total_cycles_speedup_pct": (bc / oc - 1.0) * 100.0,
            "baseline_instructions_sum": bi, "optimized_instructions_sum": oi,
            "instructions_change_pct": (oi / bi - 1.0) * 100.0,
            "baseline_ibus_bytes_sum": bib, "optimized_ibus_bytes_sum": oib,
            "ibus_change_pct": (oib / bib - 1.0) * 100.0,
            "baseline_dbus_bytes_sum": bdb, "optimized_dbus_bytes_sum": odb,
            "dbus_change_pct": (odb / bdb - 1.0) * 100.0,
        }

    ratios = [r["ratio"] for r in per_case]
    frozen_cycles = [rec["observation"]["cycles"] for rec in records]
    frozen_vs_opt_ratios = [fc / r["optimized_cycles"]
                            for fc, r in zip(frozen_cycles, per_case)]
    frozen_vs_fresh_ratios = [fc / r["baseline_cycles"]
                              for fc, r in zip(frozen_cycles, per_case)]
    slow = [r for r in per_case if r["ratio"] < 1.0]
    slow.sort(key=lambda r: r["ratio"])
    faster = [r for r in per_case if r["ratio"] > 1.0]
    equal = [r for r in per_case if r["ratio"] == 1.0]
    def rel(p: Path) -> str:
        try:
            return p.resolve().relative_to(root).as_posix()
        except ValueError:
            return str(p)

    out = {
        "schema_version": 1,
        "scope": "CPU 1000-case scalar operator kernel on full VexRiscv_Full_4k RTL; "
                 "baseline and optimized firmware rebuilt with the same scratch BIOS/scaffold",
        "inputs": {
            "baseline_log": rel(args.baseline_log),
            "optimized_log": rel(args.optimized_log),
            "baseline_log_sha256": sha256(args.baseline_log),
            "optimized_log_sha256": sha256(args.optimized_log),
        },
        "golden_vectors_sha256": sha256(root / "cpu/assets/data/golden/vectors.jsonl"),
        "frozen_cpu_records_sha256": sha256(root / "cpu/assets/data/records/cpu.jsonl"),
        "all_1000": {
            "cases": 1000,
            "case_weighted_geomean_speedup": geomean(ratios),
            "geomean_speedup_pct": (geomean(ratios) - 1.0) * 100.0,
            "arith_mean_speedup_pct": statistics.fmean(r["speedup_pct"] for r in per_case),
            "median_speedup_pct": statistics.median(r["speedup_pct"] for r in per_case),
            "min_speedup_pct": min(r["speedup_pct"] for r in per_case),
            "max_speedup_pct": max(r["speedup_pct"] for r in per_case),
            "baseline_cycles_sum": sum(r["baseline_cycles"] for r in per_case),
            "optimized_cycles_sum": sum(r["optimized_cycles"] for r in per_case),
            "total_cycles_speedup_pct": (sum(r["baseline_cycles"] for r in per_case) /
                                         sum(r["optimized_cycles"] for r in per_case) - 1.0) * 100.0,
            "baseline_instructions_sum": sum(r["baseline_instructions"] for r in per_case),
            "optimized_instructions_sum": sum(r["optimized_instructions"] for r in per_case),
            "instructions_change_pct": (sum(r["optimized_instructions"] for r in per_case) /
                                        sum(r["baseline_instructions"] for r in per_case) - 1.0) * 100.0,
            "baseline_ibus_bytes_sum": sum(r["baseline_ibus_bytes"] for r in per_case),
            "optimized_ibus_bytes_sum": sum(r["optimized_ibus_bytes"] for r in per_case),
            "ibus_change_pct": (sum(r["optimized_ibus_bytes"] for r in per_case) /
                                sum(r["baseline_ibus_bytes"] for r in per_case) - 1.0) * 100.0,
            "baseline_dbus_bytes_sum": sum(r["baseline_dbus_bytes"] for r in per_case),
            "optimized_dbus_bytes_sum": sum(r["optimized_dbus_bytes"] for r in per_case),
            "dbus_change_pct": (sum(r["optimized_dbus_bytes"] for r in per_case) /
                                sum(r["baseline_dbus_bytes"] for r in per_case) - 1.0) * 100.0,
            "faster_cases": len(faster), "equal_cases": len(equal), "slower_cases": len(slow),
            "slower_over_0_1pct": [r for r in slow if r["speedup_pct"] < -0.1],
            "slower_over_5pct": [r for r in slow if r["speedup_pct"] < -5.0],
            "slower_list": slow,
            "mismatches": mismatches,
            "output_match_baseline_vs_golden": not mismatches["baseline_vs_golden"],
            "output_match_optimized_vs_golden": not mismatches["optimized_vs_golden"],
            "output_match_optimized_vs_frozen_record": not mismatches["optimized_vs_frozen_baseline_record"],
        },
        "cross_check_vs_frozen_cpu_records": {
            "note": "The frozen cpu.jsonl was produced by an earlier full BIOS snapshot; "
                    "the fresh pair is rebuilt from the delivered minimal source snapshot with the "
                    "same scratch BIOS package and toolchain for both arms. Outputs/status/primitive/"
                    "selection match frozen records 1000/1000; absolute cycle counts differ because "
                    "the historical BIOS build (including unavailable smoke objects) is not reproducible here.",
            "frozen_cycles_sum": sum(frozen_cycles),
            "fresh_baseline_cycles_sum": sum(r["baseline_cycles"] for r in per_case),
            "optimized_cycles_sum": sum(r["optimized_cycles"] for r in per_case),
            "frozen_over_fresh_baseline_geomean": geomean(frozen_vs_fresh_ratios),
            "frozen_over_fresh_baseline_geomean_pct": (geomean(frozen_vs_fresh_ratios) - 1.0) * 100.0,
            "frozen_over_optimized_geomean_speedup": geomean(frozen_vs_opt_ratios),
            "frozen_over_optimized_geomean_speedup_pct": (geomean(frozen_vs_opt_ratios) - 1.0) * 100.0,
        },
        "by_operator": {op: op_summary(by_operator[op]) for op in ("p1", "p2", "p3")},
        "cases": per_case,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = {k: v for k, v in out["all_1000"].items()
               if k not in ("slower_list", "slower_over_0_1pct", "slower_over_5pct")}
    print(json.dumps({"all_1000": summary, "by_operator": out["by_operator"]},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
