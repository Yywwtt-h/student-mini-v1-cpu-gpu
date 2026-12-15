#!/usr/bin/env python3
"""Summarize existing CPU power evidence for the course report."""
from __future__ import annotations

import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CSV = ROOT / "cpu" / "assets" / "data" / "summary" / "power_per_seed.csv"
OUT = ROOT / "cpu" / "submission" / "results" / "cpu_power_summary.json"


def main() -> None:
    rows = list(csv.DictReader(CSV.open(encoding="utf-8")))
    by_op = defaultdict(list)
    for r in rows:
        by_op[r["operator"]].append(r)
    summary = {"rows": len(rows), "by_operator": {}}
    for op, op_rows in sorted(by_op.items()):
        def mean_of(field):
            return statistics.fmean(float(r[field]) for r in op_rows)
        summary["by_operator"][op] = {
            "runs": len(op_rows),
            "total_mw_mean": mean_of("total_mw"),
            "dynamic_mw_mean": mean_of("dynamic_mw"),
            "leakage_mw_mean": mean_of("leakage_mw"),
            "energy_j_mean": mean_of("energy_j"),
            "annotation_percent_min": min(float(r["annotation_percent"]) for r in op_rows),
            "annotation_percent_max": max(float(r["annotation_percent"]) for r in op_rows),
            "unannotated_percent_min": min(float(r["unannotated_percent"]) for r in op_rows),
            "unannotated_percent_max": max(float(r["unannotated_percent"]) for r in op_rows),
            "frequency_hz": sorted({r["frequency_hz"] for r in op_rows}),
            "voltage_v": sorted({r["voltage_v"] for r in op_rows}),
            "temperature_c": sorted({r["temperature_c"] for r in op_rows}),
        }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
