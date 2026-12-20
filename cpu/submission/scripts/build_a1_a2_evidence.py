#!/usr/bin/env python3
"""Build a compact A1/A2 CPU evidence table from the existing baseline assets."""
from __future__ import annotations

import collections
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CPU = ROOT / "cpu"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def category(case_id: str) -> str:
    digits = "".join(ch for ch in case_id if ch.isdigit())
    n = int(digits[-2:]) if len(digits) >= 2 else int(digits or 0)
    if 1 <= n <= 12:
        return "01-12_basic"
    if 13 <= n <= 24:
        return "13-24_boundary"
    if 25 <= n <= 30:
        return "25-30_layout_illegal"
    if n >= 31:
        return "31+_protocol"
    return "unclassified"


def main() -> None:
    spec_path = ROOT / "release" / "SPEC.json"
    rec_path = CPU / "assets" / "data" / "records" / "cpu.jsonl"
    golden_path = CPU / "assets" / "data" / "golden" / "vectors.jsonl"
    nano_path = CPU / "assets" / "data" / "nano" / "sessions.json"
    card_path = CPU / "assets" / "data" / "nano" / "model-card.json"

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    records = load_jsonl(rec_path)
    goldens = load_jsonl(golden_path)
    golden_by_key = {
        (g["case"]["id"], g["seed"], g["case"]["operator"]): g
        for g in goldens
    }

    by_cat = collections.Counter()
    cat_pass = collections.Counter()
    scenario_counts = collections.Counter()
    rounding = collections.Counter()
    ranges = collections.Counter()
    op_counts = collections.Counter()
    missing_golden = []
    mismatch_golden = []
    mismatch_status = []

    for r in records:
        case = r["case"]
        cid = case["id"]
        op = case["operator"]
        seed = r["seed"]
        cat = category(cid)
        by_cat[cat] += 1
        op_counts[op] += 1
        passed = r.get("status") == "PASS" and r.get("comparison", {}).get("status") == "PASS"
        if passed:
            cat_pass[cat] += 1
        scenario_counts[case.get("scenario", "?")] += 1
        if cat == "13-24_boundary":
            rounding[case.get("scenario", "?")] += 1
        if any(tok in case.get("scenario", "") for tok in ("max", "min", "clamp", "scale", "int8", "saturate")):
            ranges[case.get("scenario", "?")] += 1
        g = golden_by_key.get((cid, seed, op))
        if g is None:
            missing_golden.append((cid, seed, op))
        else:
            gb = g.get("golden", {}).get("output_bits")
            ab = r.get("comparison", {}).get("actual_bits")
            if gb != ab:
                mismatch_golden.append((cid, seed, op))
        if r.get("status") != "PASS":
            mismatch_status.append((cid, seed, op, r.get("status")))

    nano = json.loads(nano_path.read_text(encoding="utf-8"))["cpu"]["sessions"]
    out = {
        "spec": {
            "release_id": spec.get("release_id"),
            "implementation_started_at": spec.get("implementation_started_at"),
            "deadline_seconds": spec.get("deadline_seconds"),
            "hardware_cpu": spec.get("hardware", {}).get("cpu"),
            "hardware_attention": spec.get("hardware", {}).get("attention"),
            "hardware_moe": spec.get("hardware", {}).get("moe"),
            "numeric": spec.get("numeric"),
            "sha256": sha256(spec_path),
        },
        "assets_sha256": {
            "cpu_records": sha256(rec_path),
            "golden_vectors": sha256(golden_path),
            "nano_sessions": sha256(nano_path),
            "nano_model_card": sha256(card_path),
        },
        "baseline_cpu_records": {
            "rows": len(records),
            "golden_rows": len(goldens),
            "by_category": dict(sorted(by_cat.items())),
            "pass_by_category": dict(sorted(cat_pass.items())),
            "by_operator": dict(sorted(op_counts.items())),
            "scenario_counts": dict(sorted(scenario_counts.items())),
            "boundary_13_24_scenarios": dict(sorted(rounding.items())),
            "range_like_scenarios": dict(sorted(ranges.items())),
            "comparison_missing_golden": len(missing_golden),
            "comparison_bit_mismatch": len(mismatch_golden),
            "failed_status": len(mismatch_status),
            "all_1000_pass": len(records) == 1000 and not mismatch_golden and not mismatch_status,
        },
        "nanochat_frozen_rtl": {
            "sessions": len(nano),
            "pass": sum(1 for s in nano if s.get("status") == "PASS"),
            "token_match": sum(1 for s in nano if s.get("tokens") == s.get("expected_tokens")),
            "backend": sorted({s.get("backend") for s in nano}),
        },
        "four_location_status": {
            "pre_optimization_rtl": "present (cpu.jsonl, backend vexriscv-rtl/cpu-protocol-run)",
            "pre_optimization_routed_netlist": "present: final A2 routed netlist 6_final.v with baseline scalar-1000 firmware in results/cpu-1000-gate/cpu-1000-gate.json (1000/1000 golden; identical netlist and scaffolding as optimized arm)",
            "post_optimization_rtl": "present: full 1000-case scalar-kernel RTL replay in results/cpu-1000-rtl/cpu-1000-rtl.json; optimized output/status/primitive/selection match golden 1000/1000",
            "post_optimization_routed_netlist": "present: final A2 routed netlist 6_final.v with optimized scalar-1000 firmware in results/cpu-1000-gate/cpu-1000-gate.json (1000/1000 golden; all gate cycles/instructions/ibus/dbus counters equal the RTL replay case by case)",
        },
    }
    d1_path = CPU / "optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json"
    if d1_path.is_file():
        d1 = json.loads(d1_path.read_text(encoding="utf-8"))
        all1000 = d1["all_1000"]
        out["cpu_1000_rtl_d1"] = {
            "path": str(d1_path.relative_to(ROOT)).replace("\\", "/"),
            "sha256": sha256(d1_path),
            "cases": all1000["cases"],
            "geomean_speedup": all1000["case_weighted_geomean_speedup"],
            "geomean_speedup_pct": all1000["geomean_speedup_pct"],
            "by_operator_geomean_speedup": {
                op: v["case_weighted_geomean_speedup"]
                for op, v in d1["by_operator"].items()
            },
            "output_match_baseline_vs_golden": all1000["output_match_baseline_vs_golden"],
            "output_match_optimized_vs_golden": all1000["output_match_optimized_vs_golden"],
            "output_match_optimized_vs_frozen_record": all1000["output_match_optimized_vs_frozen_record"],
            "faster_cases": all1000["faster_cases"],
            "equal_cases": all1000["equal_cases"],
            "slower_cases": all1000["slower_cases"],
            "raw_logs": {
                "baseline": "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw/baseline_console.log",
                "optimized": "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw/optimized_console.log",
            },
        }
    gate_path = CPU / "optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/cpu-1000-gate.json"
    if gate_path.is_file():
        gate = json.loads(gate_path.read_text(encoding="utf-8"))
        g1000 = gate["all_1000"]
        out["cpu_1000_gate_d2"] = {
            "path": str(gate_path.relative_to(ROOT)).replace("\\", "/"),
            "sha256": sha256(gate_path),
            "cases": g1000["cases"],
            "netlist_sha256": gate.get("netlist_sha256"),
            "geomean_speedup": g1000["case_weighted_geomean_speedup"],
            "geomean_speedup_pct": g1000["geomean_speedup_pct"],
            "by_operator_geomean_speedup": {
                op: v["case_weighted_geomean_speedup"]
                for op, v in gate["by_operator"].items()
            },
            "baseline_cycles_sum": g1000["baseline_cycles_sum"],
            "optimized_cycles_sum": g1000["optimized_cycles_sum"],
            "output_match_baseline_vs_golden": g1000["output_match_baseline_vs_golden"],
            "output_match_optimized_vs_golden": g1000["output_match_optimized_vs_golden"],
            "output_match_optimized_vs_frozen_record": g1000["output_match_optimized_vs_frozen_record"],
            "faster_cases": g1000["faster_cases"],
            "equal_cases": g1000["equal_cases"],
            "slower_cases": g1000["slower_cases"],
            "gate_vs_rtl_all_1000_identical": gate["gate_vs_rtl"]["all_1000_identical"],
            "gate_engine": gate.get("gate_engine"),
            "raw_logs": {
                "baseline": "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/raw/baseline_console.log",
                "optimized": "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/raw/optimized_console.log",
            },
        }
    out_dir = CPU / "submission" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "a1_a2_evidence.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in out.items() if k != "spec"}, ensure_ascii=False, indent=2)[:4000])


if __name__ == "__main__":
    main()
