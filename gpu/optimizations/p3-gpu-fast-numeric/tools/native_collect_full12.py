#!/usr/bin/env python3
"""Collect all 12 frozen Native Nano GPU RTL questions + open-question probe.

Reads the existing four length-7 question rows from native-metrics.json, the
new eight question records from native-full12-work.json, and the open-question
records from the same prompt-length-10 work directories.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
ROOT = Path("/home/ywt/gpu-resignoff/sources/build/student-mini/selected-native-image")
OPEN_IMAGE = Path("/home/ywt/gpu-resignoff/sources/build/student-mini/native-image-open/sqrt5")
OLD_BASE = Path("/home/ywt/gpu-resignoff/native-gpu-rtl/786fc3c74c3e5e03aff1ab10c9b1c79b0d23da9319aca07b4f572d665e984bbb")
OLD_OPT = Path("/home/ywt/gpu-resignoff/native-gpu-rtl/42f411c03683810e6d12142c029bd498e98754acd0f846c4569412e823822bf9")
IMAGES = [
    ("2f4", "2f4bd781665ca7d91ffb4c45f6c2be5e04a8ae57dd2267a462cb6affd8430e89", True),
    ("0a7", "0a7fb585f83b22a93e9bb9aa61b5583d1c0b2c44d82b9638aefc7a4af7838175", True),
    ("823", "82311220bf7fb0baa0b3dfcb15a21387fc68e9e81f6cd56598f00ded097d9fdf", True),
    ("bc1", "bc17655f548d82a3d211f400968e303c6c304c99ce3243e097fcb1069d11fd91", True),
    ("daf", "daff2462ea9ae84f0685b7430a088df6fcb9d1c20dbfd34b9bb3b4edda219cbe", False),
    ("8df", "8dff2c5cbf0b618d81c1b36919e57ea9279e9f409468ba43075085b02a928da1", False),
    ("ed5", "ed5a20f62d288936ec42a7877ffc5b246ec19a8cfd955627a4ffa40ed4fd2d1b", False),
    ("eb4", "eb4be20e77e4236c4d5ba5614a674bfde80d637496d6c7f2601f4a8bf1fc433f", False),
    ("2cc", "2cc31bf13fb9b88db4c56c9287c44ba8b0362495c98a635bbfe63e2d188c574b", False),
    ("635", "6355661efa3ca254ea866028a319d38f72ff2220f7f427036c0b1484c74741bc", False),
    ("b55", "b5590cc89b90d93b9235c2be0b8369d0f8f3d5ecb29aefe415f68c6b0a729f95", False),
    ("7de", "7de13d49c71d6a6a0b2e816757d1eb8e6a2480d4438c6bd40f5fc84cf50a1a64", False),
]


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def enrich(rec: dict, manifest: dict, image_sha: str) -> dict:
    rec = dict(rec)
    rec.update(
        seed=0,
        input_image_sha256=image_sha,
        prompt_tokens=manifest["prompt_tokens"],
        question=manifest["question"],
    )
    return rec


def make_row(prefix: str, img_dir: Path, base_work: Path, opt_work: Path,
             old_row: dict | None, base_tag: str, opt_tag: str, session: dict | None) -> dict:
    if old_row is not None:
        row = dict(old_row)
    else:
        manifest = json.loads((img_dir / "manifest.json").read_text(encoding="utf-8"))
        image_sha = sha(img_dir / "image.bin")
        golden = json.loads((img_dir / "host-golden.json").read_text(encoding="utf-8"))
        b = enrich(json.loads((base_work / "runs" / base_tag / "record.json").read_text(encoding="utf-8")),
                   manifest, image_sha)
        o = enrich(json.loads((opt_work / "runs" / opt_tag / "record.json").read_text(encoding="utf-8")),
                   manifest, image_sha)
        row = dict(tag=prefix, baseline=b, optimized=o)
        row.update(
            tokens_equal=b.get("tokens") == o.get("tokens"),
            baseline_tokens_match_golden=b.get("tokens_match"),
            optimized_tokens_match_golden=o.get("tokens_match"),
            session_cycles_ratio=b["cycles"] / o["cycles"],
            session_instructions_ratio=b["instructions"] / o["instructions"],
            token_count=len(b.get("tokens") or []),
            baseline_cycles_per_token_mean=b["cycles"] / len(b["tokens"]),
            optimized_cycles_per_token_mean=o["cycles"] / len(o["tokens"]),
            seed=0,
            input_image_sha256=image_sha,
            prompt_tokens=manifest["prompt_tokens"],
            question=manifest["question"],
        )
        # Ensure the optimizer record still sees golden tokens from the image.
        assert row["baseline"].get("golden_tokens") == golden["tokens"]
        assert row["optimized"].get("golden_tokens") == golden["tokens"]
    if session:
        row.update(domain=session.get("domain"), expected_text=session.get("expected_text"),
                   session_index=session.get("index"))
    return row


def decode_tokens(tokens, reverse):
    return "".join(reverse.get(t, "[UNK]") for t in tokens if t != 4)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work-map", default="/home/ywt/gpu-resignoff/native-full12-work.json")
    ap.add_argument("--metrics", default=str(REPO / "gpu/optimizations/p3-gpu-fast-numeric/results/native-metrics.json"))
    ap.add_argument("--sessions", default=str(REPO / "gpu/assets/data/nano/sessions.json"))
    args = ap.parse_args()
    metrics_path = Path(args.metrics)
    old = json.loads(metrics_path.read_text(encoding="utf-8"))
    old_by_q = {r.get("question"): r for r in old.get("questions", [])}
    sessions = json.loads(Path(args.sessions).read_text(encoding="utf-8"))["gpu"]["sessions"]
    session_by_q = {s["question"]: s for s in sessions}
    work_map = json.loads(Path(args.work_map).read_text(encoding="utf-8"))
    rows = []
    for prefix, image_name, is_old in IMAGES:
        img_dir = ROOT / image_name
        manifest = json.loads((img_dir / "manifest.json").read_text(encoding="utf-8"))
        length = len(manifest["prompt_tokens"])
        if is_old:
            base_work, opt_work = OLD_BASE, OLD_OPT
        else:
            base_work = Path(work_map[f"base-{length}"]["work"])
            opt_work = Path(work_map[f"opt-{length}"]["work"])
        row = make_row(prefix, img_dir, base_work, opt_work, old_by_q.get(manifest["question"]),
                       f"base-{prefix}", f"opt-{prefix}", session_by_q.get(manifest["question"]))
        # The existing old rows already carry question text and tags; ensure goldens.
        if row.get("question") != manifest["question"]:
            row["question"] = manifest["question"]
        rows.append(row)
    # order by frozen session index where available
    rows.sort(key=lambda r: (r.get("session_index") is None, r.get("session_index", 0)))
    # open question
    open_manifest = json.loads((OPEN_IMAGE / "manifest.json").read_text(encoding="utf-8"))
    open_golden = json.loads((OPEN_IMAGE / "host-golden.json").read_text(encoding="utf-8"))
    open_len = len(open_manifest["prompt_tokens"])
    open_image_sha = sha(OPEN_IMAGE / "image.bin")
    open_base = Path(work_map[f"base-{open_len}"]["work"]) / "runs" / "base-open" / "record.json"
    open_opt = Path(work_map[f"opt-{open_len}"]["work"]) / "runs" / "opt-open" / "record.json"
    inputs = json.loads(Path("/home/ywt/gpu-resignoff/sources/build/student-mini/native-nano/"
                             "876398eac822028468e275044f350988a847429d5c3a2f3aed2be1e74ca47572/inputs.json").read_text(encoding="utf-8"))
    reverse = {v: k for k, v in inputs["tokenizer"]["characters"].items()}
    ob = enrich(json.loads(open_base.read_text(encoding="utf-8")), open_manifest, open_image_sha)
    oo = enrich(json.loads(open_opt.read_text(encoding="utf-8")), open_manifest, open_image_sha)
    open_rec = dict(
        question=open_manifest["question"],
        prompt_tokens=open_manifest["prompt_tokens"],
        image_directory=str(OPEN_IMAGE),
        image_sha256=open_image_sha,
        golden_tokens=open_golden["tokens"],
        golden_text=open_golden["text"],
        baseline=ob,
        optimized=oo,
        tokens_equal=ob.get("tokens") == oo.get("tokens"),
        baseline_tokens_match_golden=ob.get("tokens_match"),
        optimized_tokens_match_golden=oo.get("tokens_match"),
        answer_text=decode_tokens(oo.get("tokens") or [], reverse),
        baseline_answer_text=decode_tokens(ob.get("tokens") or [], reverse),
        session_cycles_ratio=ob["cycles"] / oo["cycles"] if oo.get("cycles") else None,
        seed=0,
        note="Host reference golden was generated with the deployed ptq.npz runtime (reproduces frozen 12/12 golden tokens); this answer is the measured GPU RTL output, reported verbatim including any off-topic fallback.",
    )
    extra_probes = []
    for tag, length in (("hello_ma", 7), ("who", 6), ("math34", 10)):
        img_dir = Path(f"/home/ywt/gpu-resignoff/sources/build/student-mini/native-image-open/{tag}")
        manifest = json.loads((img_dir / "manifest.json").read_text(encoding="utf-8"))
        golden = json.loads((img_dir / "host-golden.json").read_text(encoding="utf-8"))
        image_sha = sha(img_dir / "image.bin")
        if length == 7:
            base_work, opt_work = OLD_BASE, OLD_OPT
        else:
            base_work = Path(work_map[f"base-{length}"]["work"])
            opt_work = Path(work_map[f"opt-{length}"]["work"])
        ob2 = enrich(json.loads((base_work / "runs" / f"base-open-{tag}" / "record.json").read_text(encoding="utf-8")),
                     manifest, image_sha)
        oo2 = enrich(json.loads((opt_work / "runs" / f"opt-open-{tag}" / "record.json").read_text(encoding="utf-8")),
                     manifest, image_sha)
        extra_probes.append(dict(
            tag=tag, question=manifest["question"], prompt_tokens=manifest["prompt_tokens"],
            image_directory=str(img_dir), image_sha256=image_sha,
            golden_tokens=golden["tokens"], golden_text=golden["text"],
            baseline=ob2, optimized=oo2,
            tokens_equal=ob2.get("tokens") == oo2.get("tokens"),
            baseline_tokens_match_golden=ob2.get("tokens_match"),
            optimized_tokens_match_golden=oo2.get("tokens_match"),
            answer_text=decode_tokens(oo2.get("tokens") or [], reverse),
            session_cycles_ratio=ob2["cycles"] / oo2["cycles"] if oo2.get("cycles") else None,
            seed=0,
        ))
    ratios = [r["session_cycles_ratio"] for r in rows if r.get("session_cycles_ratio")]
    summary = dict(
        questions_measured=sum(1 for r in rows if r.get("tokens_equal")),
        all_tokens_match=all(r.get("tokens_equal") for r in rows),
        baseline_and_optimized_all_match_golden=all(r.get("baseline_tokens_match_golden") and r.get("optimized_tokens_match_golden") for r in rows),
        session_speedup_geomean=math.exp(sum(math.log(x) for x in ratios) / len(ratios)) if ratios else None,
        session_speedup_min=min(ratios) if ratios else None,
        session_speedup_max=max(ratios) if ratios else None,
        first_token_speedup=old.get("summary", {}).get("first_token_speedup"),
        session_speedup_2f4=rows[0].get("session_cycles_ratio") if rows and rows[0].get("tag") == "2f4" else next((r.get("session_cycles_ratio") for r in rows if r.get("tag") == "2f4"), None),
        host_equivalence=old.get("summary", {}).get("host_equivalence"),
        open_question_tokens_match_golden=open_rec["tokens_equal"] and open_rec["optimized_tokens_match_golden"],
        extra_open_probes_measured=len(extra_probes),
        extra_open_probes_all_match_golden=all(p["tokens_equal"] and p["optimized_tokens_match_golden"] for p in extra_probes),
    )
    out = dict(
        schema_version=1,
        operator="native-nano-gpu-rtl",
        questions=rows,
        open_question=open_rec,
        extra_open_probes=extra_probes,
        first_token_measurement=old.get("first_token_measurement"),
        summary=summary,
    )
    metrics_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("open:", open_rec["question"], open_rec["answer_text"], open_rec["optimized"].get("tokens"))
    for p in extra_probes:
        print("extra open:", p["question"], "->", p["answer_text"], "speedup", round(p["session_cycles_ratio"], 5))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
