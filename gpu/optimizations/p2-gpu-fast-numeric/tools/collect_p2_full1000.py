#!/usr/bin/env python3
"""Collect single-build full 1000-record GPU RTL metrics on the final P3+P2 source."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--vectors", default="/home/ywt/gpu-resignoff/sources/data/golden/vectors.jsonl")
    ap.add_argument("--records", default=str(REPO / "gpu/assets/data/records/gpu.jsonl"))
    args = ap.parse_args()
    p2 = REPO / "gpu/optimizations/p2-gpu-fast-numeric"
    res = p2 / "results"
    tmp = Path("/home/ywt/gpu-resignoff/p2-full-results")
    tmp.mkdir(parents=True, exist_ok=True)
    collector = REPO / "gpu/optimizations/p3-gpu-fast-numeric/tools/collect_p3_metrics.py"
    cmd = [sys.executable, str(collector), "--operator", "all",
           "--baseline-records", args.records, "--frozen-records", args.records,
           "--optimized-work", args.work, "--vectors", args.vectors, "--out-dir", str(tmp)]
    subprocess.run(cmd, check=True)
    shutil.copyfile(tmp / "metrics.json", res / "full1000-metrics.json")
    shutil.copyfile(tmp / "metrics.csv", res / "full1000-metrics.csv")
    prov = json.loads((res / "provenance.json").read_text(encoding="utf-8"))
    metrics = json.loads((res / "full1000-metrics.json").read_text(encoding="utf-8"))
    data = dict(
        schema_version=1,
        purpose="Single-build full 1000-record GPU RTL replay on the final P3+P2 device scalar source",
        work=prov["build_work"],
        scalar_source="gpu/optimizations/p2-gpu-fast-numeric/student_mini_scalar_p2.c",
        scalar_sha256=prov["p2_scalar_sha256"],
        patch="gpu/optimizations/p2-gpu-fast-numeric/patches/0003-p2-gpu-fast-numeric.patch",
        patch_sha256=prov["patch_sha256"],
        boundary_project_banked_sha256=prov["boundary_project_banked_sha256"],
        baseline_records_sha256=prov["baseline_records_sha256"],
        input_directory=prov["input_directory"],
        functional=prov["functional"],
        build_work_provenance="gpu/optimizations/p2-gpu-fast-numeric/results/provenance.json",
        collector="gpu/optimizations/p3-gpu-fast-numeric/tools/collect_p3_metrics.py --operator all --baseline-records gpu/assets/data/records/gpu.jsonl --frozen-records gpu/assets/data/records/gpu.jsonl",
        metrics_file="gpu/optimizations/p2-gpu-fast-numeric/results/full1000-metrics.json",
        metrics_sha256=sha(res / "full1000-metrics.json"),
        csv_sha256=sha(res / "full1000-metrics.csv"),
        records=metrics["summary"]["records_measured"],
        classes="0/4/7 for all 1000 records (runner CLASSES=(0,4,7))",
        mismatches=len(metrics["summary"]["mismatches"]),
        class_drift=len(metrics["summary"]["class_drift"]),
        summary=dict(
            speedup_geomean_all=metrics["summary"]["speedup_geomean_all"],
            speedup_geomean_valid=metrics["summary"]["speedup_geomean_valid"],
            operators={op: v["speedup_geomean"] for op, v in metrics["summary"]["operators"].items()},
        ),
        note="P1/P3 records were replayed with the P2-patched binary; source-level P1/P3 algorithms are unchanged from the P3 patch. P1 compiler code-generation/inlining shifted relative to the P3-only build (golden outputs unchanged). All 4 shards reported incomplete=0.",
    )
    (res / "full1000-provenance.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", res / "full1000-provenance.json", "records", data["records"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
