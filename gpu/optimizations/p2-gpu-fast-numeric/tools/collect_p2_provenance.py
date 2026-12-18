#!/usr/bin/env python3
"""Write provenance.json for the P2 fast-numeric experiment."""
import argparse
import hashlib
import json
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
P2 = REPO / "gpu/optimizations/p2-gpu-fast-numeric"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    build = json.loads((work / "build.json").read_text())
    inputs = json.loads((work / "inputs.json").read_text())
    pred = json.loads((P2 / "prediction.json").read_text())
    data = dict(
        schema_version=1,
        parent_commit=pred["parent_commit"],
        preregistration_commit="73dc085",
        preregistered_before_code_change=pred["registered_before_code_change"],
        patch="gpu/optimizations/p2-gpu-fast-numeric/patches/0003-p2-gpu-fast-numeric.patch",
        patch_sha256=sha(P2 / "patches/0003-p2-gpu-fast-numeric.patch"),
        parent_scalar_sha256=sha(P2 / "parent-student_mini_scalar.c"),
        p2_scalar_sha256=sha(P2 / "student_mini_scalar_p2.c"),
        baseline_records_sha256=pred["baseline_records_sha256"],
        boundary_project_banked_sha256=pred["boundary_project_banked_sha256"],
        build_work=str(work),
        build_status=build.get("status"),
        boundary=build.get("boundary"),
        functional=build.get("functional"),
        input_directory=build.get("input_directory"),
        build_json_sha256=sha(work / "build.json"),
        inputs_json_sha256=sha(work / "inputs.json"),
        build_artifacts=build.get("artifacts"),
        inputs_bindings=inputs.get("bindings"),
        prediction_file_sha256=sha(P2 / "prediction.json"),
    )
    out = P2 / "results"
    out.mkdir(parents=True, exist_ok=True)
    (out / "provenance.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", out / "provenance.json")


if __name__ == "__main__":
    raise SystemExit(main())
