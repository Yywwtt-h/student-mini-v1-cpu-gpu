#!/usr/bin/env python3
"""Update native-provenance.json with all-12 Native Nano GPU RTL works/runs."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
RESULTS = REPO / "gpu/optimizations/p3-gpu-fast-numeric/results"
OLD_BASE = Path("/home/ywt/gpu-resignoff/native-gpu-rtl/786fc3c74c3e5e03aff1ab10c9b1c79b0d23da9319aca07b4f572d665e984bbb")
OLD_OPT = Path("/home/ywt/gpu-resignoff/native-gpu-rtl/42f411c03683810e6d12142c029bd498e98754acd0f846c4569412e823822bf9")


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def work_info(work: Path, tags: list[str]) -> dict:
    info = dict(
        work=str(work),
        build_json_sha256=sha(work / "build.json"),
        binary_sha256=sha(work / "native_nano"),
        image_directory=json.loads((work / "inputs.json").read_text(encoding="utf-8")).get("image_directory"),
        functional=json.loads((work / "inputs.json").read_text(encoding="utf-8")).get("functional"),
        runs={},
    )
    for tag in tags:
        rec = work / "runs" / tag / "record.json"
        if rec.is_file():
            info["runs"][tag] = dict(record_sha256=sha(rec), transcript_sha256=sha(rec.parent / "transcript.log"))
    return info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work-map", default="/home/ywt/gpu-resignoff/native-full12-work.json")
    ap.add_argument("--out", default=str(RESULTS / "native-provenance.json"))
    args = ap.parse_args()
    prov = json.loads(Path(args.out).read_text(encoding="utf-8"))
    work_map = json.loads(Path(args.work_map).read_text(encoding="utf-8"))
    metrics = json.loads((RESULTS / "native-metrics.json").read_text(encoding="utf-8"))
    base_tags = ["base-" + r["tag"] for r in metrics["questions"] if r["tag"] in ("2f4", "0a7", "823", "bc1")]
    opt_tags = ["opt-" + r["tag"] for r in metrics["questions"] if r["tag"] in ("2f4", "0a7", "823", "bc1")]
    full = dict(
        questions=len(metrics["questions"]),
        prompt_lengths=sorted({len(r.get("prompt_tokens", [])) for r in metrics["questions"]}),
        works={
            "base": {"7": work_info(OLD_BASE, base_tags)},
            "opt": {"7": work_info(OLD_OPT, opt_tags)},
        },
        open_question=dict(
            image_directory=metrics["open_question"]["image_directory"],
            image_sha256=metrics["open_question"]["image_sha256"],
            question=metrics["open_question"]["question"],
            prompt_length=len(metrics["open_question"]["prompt_tokens"]),
            baseline_record_sha256=sha(Path(work_map["base-10"]["work"]) / "runs" / "base-open" / "record.json"),
            optimized_record_sha256=sha(Path(work_map["opt-10"]["work"]) / "runs" / "opt-open" / "record.json"),
            answer_text=metrics["open_question"]["answer_text"],
        ),
        native_metrics_sha256=sha(RESULTS / "native-metrics.json"),
        extra_open_probes=[],
        seed_semantics=prov.get("seed_semantics"),
    )
    for p in metrics.get("extra_open_probes", []):
        tag = p["tag"]
        length = len(p["prompt_tokens"])
        bw = OLD_BASE if length == 7 else Path(work_map[f"base-{length}"]["work"])
        ow = OLD_OPT if length == 7 else Path(work_map[f"opt-{length}"]["work"])
        full["extra_open_probes"].append(dict(
            tag=tag, question=p["question"], answer_text=p["answer_text"],
            image_directory=p["image_directory"], image_sha256=p["image_sha256"],
            baseline_record_sha256=sha(bw / "runs" / f"base-open-{tag}" / "record.json"),
            optimized_record_sha256=sha(ow / "runs" / f"opt-open-{tag}" / "record.json"),
        ))
    for prof in ("base", "opt"):
        for length in (4, 6, 9, 10, 11):
            work = Path(work_map[f"{prof}-{length}"]["work"])
            tags = []
            for row in metrics["questions"]:
                if len(row.get("prompt_tokens", [])) == length:
                    tags.append(f"{'base' if prof == 'base' else 'opt'}-{row['tag']}")
            if prof == "base":
                tags.append("base-open")
            else:
                tags.append("opt-open")
            full["works"][prof][str(length)] = work_info(work, tags)
    prov["full12"] = full
    Path(args.out).write_text(json.dumps(prov, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("updated", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
