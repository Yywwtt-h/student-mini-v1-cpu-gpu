#!/usr/bin/env python3
"""Prepare/build the five missing Native Nano prompt-length RTL work trees.

Builds baseline and optimized mapped-core RTL kernels for prompt lengths
4, 6, 9, 10 and 11 (length 7 work already exists from the earlier run).
Writes native-full12-work.json consumed by native_run_full12.py.

Requires the prepared GPU WSL environment with boundary ae31..., original Nano
source at /home/ywt/gpu-resignoff/native-orig/student_mini_native_nano.c and
the patched source currently in sources/software/student_mini_native_nano.c.
This script temporarily swaps the source for baseline functional preparation
and restores the exact original file immediately; it never touches CPU files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

SRC = Path("/home/ywt/gpu-resignoff/sources")
TOOLS = Path(__file__).resolve().parent
REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
ROOT = SRC / "build/student-mini/selected-native-image"
ORIGINAL = Path("/home/ywt/gpu-resignoff/native-orig/student_mini_native_nano.c")
BOUNDARY = "/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-timing-boundary/ae31e53cebd3abf7c3867547776bc7493fecbd1fc012e754fb97a31e79b12884/boundary"
IMAGES = {
    4: "daff2462ea9ae84f0685b7430a088df6fcb9d1c20dbfd34b9bb3b4edda219cbe",
    6: "ed5a20f62d288936ec42a7877ffc5b246ec19a8cfd955627a4ffa40ed4fd2d1b",
    9: "eb4be20e77e4236c4d5ba5614a674bfde80d637496d6c7f2601f4a8bf1fc433f",
    10: "b5590cc89b90d93b9235c2be0b8369d0f8f3d5ecb29aefe415f68c6b0a729f95",
    11: "7de13d49c71d6a6a0b2e816757d1eb8e6a2480d4438c6bd40f5fc84cf50a1a64",
}


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-root", default="/home/ywt/gpu-resignoff/native-gpu-rtl-full12")
    ap.add_argument("--work-map-out", default="/home/ywt/gpu-resignoff/native-full12-work.json")
    ap.add_argument("--log-dir", default="/home/ywt/gpu-resignoff/logs/native-full12")
    ap.add_argument("--max-parallel", type=int, default=3)
    args = ap.parse_args()
    log_dir = Path(args.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    patched = SRC / "software/student_mini_native_nano.c"
    patched_sha = sha(patched)
    backup = Path("/home/ywt/gpu-resignoff/patched_nano_backup.c")
    shutil.copyfile(patched, backup)
    work_map = {}
    try:
        for prof, source in (("base", ORIGINAL), ("opt", patched)):
            if prof == "base":
                shutil.copyfile(source, patched)
            for length, image in IMAGES.items():
                out = subprocess.check_output(
                    [sys.executable, str(TOOLS / "native_prepare_gpu.py"),
                     "--image-dir", str(ROOT / image)],
                    text=True)
                j = json.loads(out.strip().splitlines()[-1])
                key = f"{prof}-{length}"
                work_map[key] = dict(work=j["work"], functional=j["work"],
                                     image_directory=str(ROOT / image), length=length,
                                     profile=prof)
        shutil.copyfile(backup, patched)
        if sha(patched) != patched_sha:
            raise RuntimeError("patched nano source restore hash mismatch")
    finally:
        if sha(patched) != patched_sha:
            shutil.copyfile(backup, patched)
    # Build the ten work trees.
    pending = list(work_map.items())
    running = []
    started = time.monotonic()
    cmd_tool = str(TOOLS / "native_run_gpu_rtl.py")
    while pending or running:
        while pending and len(running) < args.max_parallel:
            key, info = pending.pop(0)
            log_path = log_dir / f"build-{key}.log"
            f = open(log_path, "w")
            cmd = [sys.executable, cmd_tool, "build", "--boundary", BOUNDARY,
                   "--functional", info["functional"], "--image-dir", info["image_directory"],
                   "--out-root", args.out_root]
            p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)
            running.append(dict(key=key, proc=p, file=f, log=log_path, info=info))
            print("started", key, flush=True)
        time.sleep(2)
        for r in list(running):
            if r["proc"].poll() is not None:
                r["file"].close()
                running.remove(r)
                out = json.loads(r["log"].read_text().strip().splitlines()[-1])
                if out.get("status") != "NATIVE_GPU_RTL_BUILD_STAGE_PASS":
                    raise SystemExit(f"build failed {r['key']}: {out}")
                r["info"]["built_work"] = out["work"]
                print("done", r["key"], out["status"], flush=True)
    result = {}
    for key, info in work_map.items():
        result[key] = dict(work=info["built_work"], functional=info["functional"],
                           image_directory=info["image_directory"], length=info["length"],
                           profile=info["profile"])
    result["_meta"] = dict(boundary=BOUNDARY, out_root=args.out_root,
                           original_nano_sha256=sha(ORIGINAL), patched_nano_sha256=patched_sha,
                           elapsed_seconds=time.monotonic() - started)
    Path(args.work_map_out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("wrote", args.work_map_out, "builds", len(result) - 1, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
