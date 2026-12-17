#!/usr/bin/env python3
"""Add seed/input bindings to the existing GPU result JSON files.

Only metadata is added; existing measured values are left untouched.
Run inside WSL where the prepared GPU image/work directories are readable.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
RESULTS = REPO / "gpu/optimizations/p3-gpu-fast-numeric/results"
RECORDS = REPO / "gpu/assets/data/records/gpu.jsonl"
BOUNDARY_AE31 = Path(
    "/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/"
    "ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary"
)
RECORDS_SHA = "bfb03b3df6b760b400818af8f890701462e971d2e7ecbe38c715cb97925a8fee"
VECTORS_SHA = "b96fc48dc57b6792203c39682dc08c51c65187f03c2e8f54444f32892858b974"
AE31_PROJECT_SHA = "86356ddbbf2491e41676555b9480a95d036cbb9965eb4ebcfe8b51370a09fe57"


def load_records() -> dict[int, dict]:
    rows = {}
    with RECORDS.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                row = json.loads(line)
                rows[int(row["ordinal"])] = row
    return rows


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def add_ablations(records: dict[int, dict]) -> None:
    path = RESULTS / "ablations.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for variant in data.values():
        if not isinstance(variant, dict) or "samples" not in variant:
            continue
        variant.update(
            boundary="ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884",
            boundary_project_banked_sha256=AE31_PROJECT_SHA,
            records_sha256=RECORDS_SHA,
            vectors_sha256=VECTORS_SHA,
        )
        for ordinal_text, sample in variant["samples"].items():
            ordinal = int(ordinal_text)
            rec = records[ordinal]
            sample.update(
                operator=rec["case"]["operator"],
                case_id=rec["case"]["id"],
                seed=rec["seed"],
                input_sha256=rec["input_sha256"],
                prng=rec["prng"],
            )
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def manifest_for(image_dir: str) -> dict:
    manifest = json.loads((Path(image_dir) / "manifest.json").read_text(encoding="utf-8"))
    return dict(
        input_image_sha256=manifest["image_sha256"],
        prompt_tokens=manifest.get("prompt_tokens"),
        question=manifest.get("question"),
    )


def add_native_metrics() -> None:
    path = RESULTS / "native-metrics.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["seed_semantics"] = {
        "seed": 0,
        "note": "No RNG is used: native Nano generation is deterministic greedy/argmax. "
                "seed=0 is recorded as the conventional non-stochastic value; the exact "
                "input binding is input_image_sha256 (SHA-256 of image.bin).",
    }
    seen = {}
    for q in data.get("questions", []):
        for side in ("baseline", "optimized"):
            record = q.get(side)
            if not isinstance(record, dict):
                continue
            info = manifest_for(record["image_directory"])
            record.update(seed=0, **info)
            seen.setdefault(record["image_directory"], info)
        info = seen.get(q["baseline"]["image_directory"], {})
        q.update(seed=0, **info)
    ft = data.get("first_token_measurement", {})
    for side in ("baseline", "optimized"):
        record = ft.get(side)
        if isinstance(record, dict):
            info = manifest_for(record["image_directory"])
            record.update(seed=0, **info)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def add_native_provenance() -> None:
    path = RESULTS / "native-provenance.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["seed_semantics"] = {
        "seed": 0,
        "note": "Deterministic greedy/argmax decoding; runtime uses no RNG. "
                "Input identity is bound by selected image image_sha256 in native-metrics.json.",
    }
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def add_gate_replay(records: dict[int, dict]) -> None:
    path = RESULTS / "gate-replay.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["records_sha256"] = RECORDS_SHA
    data["vectors_sha256"] = VECTORS_SHA
    for row in data.get("records", []):
        ordinal = int(row["ordinal"])
        rec = records[ordinal]
        row.update(
            case_id=rec["case"]["id"],
            seed=rec["seed"],
            input_sha256=rec["input_sha256"],
            prng=rec["prng"],
        )
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    records = load_records()
    add_ablations(records)
    add_native_metrics()
    add_native_provenance()
    add_gate_replay(records)
    print("updated ablation/native/gate provenance metadata")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
