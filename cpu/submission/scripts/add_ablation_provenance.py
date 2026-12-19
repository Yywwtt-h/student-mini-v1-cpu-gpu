#!/usr/bin/env python3
"""Attach per-run seed/input metadata to the CPU interactive ablation records.

The 2026-12-17 ablation transcripts were run with the frozen sqrt5-image
(image.bin SHA-256 ac09f07c...) and deterministic argmax decoding (seed 0).
This script adds explicit metadata without changing any measured cycle counts
or transcripts, and writes a separate run_provenance.json with log hashes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    import os
    ap.add_argument("--image-dir",
                    default=os.environ.get("CPU_SQRT5_IMAGE_DIR",
                                           "/home/ywt/cpu-resignoff/mini/sqrt5-image"))
    args = ap.parse_args()
    img = Path(args.image_dir)
    if not (img / "image.bin").is_file():
        raise SystemExit(
            "frozen sqrt5-image not found at "
            f"{img}; pass --image-dir or set CPU_SQRT5_IMAGE_DIR")
    image_sha = sha(img / "image.bin")
    manifest_sha = sha(img / "manifest.json")
    header_sha = sha(img / "student_mini_native_image.h")
    metrics_path = ROOT / "cpu/optimizations/p3-cpu-fast-numeric/results/metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    if image_sha != metrics.get("image_sha256"):
        raise SystemExit("image hash differs from metrics.json")
    abl_dir = ROOT / "cpu/optimizations/p3-cpu-fast-numeric/results/ablations-2026-12-17"
    abl_path = abl_dir / "interactive_ablations.json"
    data = json.loads(abl_path.read_text(encoding="utf-8"))
    for name, row in data.items():
        row.update(
            seed=0,
            seed_semantics="deterministic argmax decoding; no RNG",
            input_sha256=image_sha,
            image_sha256=image_sha,
            image_manifest_sha256=manifest_sha,
            image_header_sha256=header_sha,
            image_directory=str(img),
            image_bytes=(img / "image.bin").stat().st_size,
            question="根号5=？",
            prompt_tokens=[1, 2, 5, 5, 5, 5, 111, 3],
            model="NanoChat 11344 int8 params (frozen ptq.npz deployed image)",
        )
    abl_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Also add seed/input metadata to main one-shot metrics.json.
    metrics.update(seed=0, seed_semantics="deterministic argmax decoding; no RNG",
                   input_sha256=image_sha)
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prov = dict(
        schema_version=1,
        purpose="Per-run seed/input provenance for CPU interactive ablations (2026-12-17)",
        image_directory=str(img),
        image_bytes=(img / "image.bin").stat().st_size,
        image_sha256=image_sha,
        image_manifest_sha256=manifest_sha,
        image_header_sha256=header_sha,
        seed=0,
        seed_semantics="deterministic argmax decoding; no RNG",
        question="根号5=？",
        prompt_tokens=[1, 2, 5, 5, 5, 5, 111, 3],
        variants={},
    )
    for name in sorted(data):
        log = abl_dir / f"{name}_chat.log"
        prov["variants"][name] = dict(
            record_source=f"cpu/optimizations/p3-cpu-fast-numeric/results/ablations-2026-12-17/interactive_ablations.json#{name}",
            transcript=str(log),
            transcript_sha256=sha(log) if log.is_file() else None,
            cycles=data[name].get("cycles"),
            instructions=data[name].get("instructions"),
            tokens=data[name].get("tokens"),
        )
    (abl_dir / "run_provenance.json").write_text(json.dumps(prov, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("updated", abl_path, "and wrote", abl_dir / "run_provenance.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
