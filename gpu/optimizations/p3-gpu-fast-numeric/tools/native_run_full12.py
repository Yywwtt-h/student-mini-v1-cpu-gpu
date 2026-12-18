#!/usr/bin/env python3
"""Run all 12 frozen Native Nano questions + one open question on mapped-core RTL.

Reuses the original length-7 baseline/optimized work directories and the
per-prompt-length work directories listed in native-full12-work.json.
Every run record is produced by native_run_gpu_rtl.py (same boundary, PERF=1,
output tokens compared against the image host-golden tokens).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/home/ywt/gpu-resignoff/sources/build/student-mini/selected-native-image")
OLD_BASE = "/home/ywt/gpu-resignoff/native-gpu-rtl/786fc3c74c3e5e03aff1ab10c9b1c79b0d23da9319aca07b4f572d665e984bbb"
OLD_OPT = "/home/ywt/gpu-resignoff/native-gpu-rtl/42f411c03683810e6d12142c029bd498e98754acd0f846c4569412e823822bf9"
TOOL = str(Path(__file__).with_name("native_run_gpu_rtl.py"))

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
OPEN_IMAGE = "/home/ywt/gpu-resignoff/sources/build/student-mini/native-image-open/sqrt5"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work-map", default="/home/ywt/gpu-resignoff/native-full12-work.json")
    ap.add_argument("--log-dir", default="/home/ywt/gpu-resignoff/logs/native-full12")
    ap.add_argument("--max-parallel", type=int, default=4)
    ap.add_argument("--out", default=None,
                    help="write run summary JSON (default: alongside log dir)")
    args = ap.parse_args()
    work_map = json.loads(Path(args.work_map).read_text())
    log_dir = Path(args.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    jobs = []
    for prefix, image_name, is_old in IMAGES:
        img = f"{ROOT}/{image_name}"
        manifest = json.loads((Path(img) / "manifest.json").read_text())
        length = len(manifest["prompt_tokens"])
        if is_old:
            base_work, opt_work = OLD_BASE, OLD_OPT
        else:
            base_work = work_map[f"base-{length}"]["work"]
            opt_work = work_map[f"opt-{length}"]["work"]
        for label, work, tag in (("base", base_work, f"base-{prefix}"), ("opt", opt_work, f"opt-{prefix}")):
            jobs.append((prefix, label, work, img, tag))
    # Open question reuses prompt-length 10 work directories (same compiled kernel).
    open_manifest = json.loads((Path(OPEN_IMAGE) / "manifest.json").read_text())
    open_len = len(open_manifest["prompt_tokens"])
    for label, work, tag in (
        ("base", work_map[f"base-{open_len}"]["work"], "base-open"),
        ("opt", work_map[f"opt-{open_len}"]["work"], "opt-open"),
    ):
        jobs.append(("open", label, work, OPEN_IMAGE, tag))

    pending = list(jobs)
    running = []
    results = {}
    started = time.monotonic()

    def start(job):
        prefix, label, work, img, tag = job
        rec = Path(work) / "runs" / tag / "record.json"
        if rec.is_file():
            j = json.loads(rec.read_text())
            print("already", tag, "complete", j.get("complete"), "tokens_match", j.get("tokens_match"), flush=True)
            results[tag] = {"work": work, "record": j, "elapsed_seconds": j.get("seconds")}
            return None
        logp = log_dir / f"run-{tag}.log"
        f = open(logp, "w")
        cmd = [sys.executable, TOOL, "run", "--work", work, "--image-dir", img, "--tag", tag]
        p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)
        return {"job": job, "proc": p, "log": logp, "file": f}

    for job in list(pending):
        if (Path(job[2]) / "runs" / job[4] / "record.json").is_file():
            pending.remove(job)
            start(job)
    while pending or running:
        while pending and len(running) < args.max_parallel:
            r = start(pending.pop(0))
            if r:
                running.append(r)
                print("started", r["job"][0], r["job"][1], r["job"][4], flush=True)
        time.sleep(2)
        for r in list(running):
            code = r["proc"].poll()
            if code is not None:
                r["file"].close()
                running.remove(r)
                prefix, label, work, img, tag = r["job"]
                rec = Path(work) / "runs" / tag / "record.json"
                ok = False
                if rec.is_file():
                    j = json.loads(rec.read_text())
                    results[tag] = {"work": work, "record": j, "elapsed_seconds": j.get("seconds")}
                    ok = bool(j.get("complete") and j.get("tokens_match"))
                print("done", tag, "exit", code, "ok", ok, flush=True)
    summary = dict(
        schema_version=1,
        elapsed_seconds=time.monotonic() - started,
        runs=results,
        all_complete_match=all(v["record"].get("complete") and v["record"].get("tokens_match") for v in results.values()),
        records=len(results),
    )
    out = Path(args.out) if args.out else log_dir / "native-full12-run-summary.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", out, "records", len(results), "all_ok", summary["all_complete_match"], flush=True)
    return 0 if summary["all_complete_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
