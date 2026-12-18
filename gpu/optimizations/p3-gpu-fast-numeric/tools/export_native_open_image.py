#!/usr/bin/env python3
"""Build an input-only Native Nano image for an arbitrary open question.

Uses the deployed ptq.npz checkpoint (reproduces the frozen 12 golden token
sequences) and injects the missing deepseek_v32.Status import required by the
frozen preflight modules.  Does not modify CPU/GPU source files; only writes
the new image directory and its host-reference golden.
"""
from __future__ import annotations

import argparse
import enum
import hashlib
import importlib.util
import json
import struct
import sys
import types
from pathlib import Path

ROOT = "/home/ywt/gpu-resignoff/sources"
PTQ = Path(ROOT) / "build/student-mini/native-nano/876398eac822028468e275044f350988a847429d5c3a2f3aed2be1e74ca47572/ptq.npz"
INPUTS = PTQ.parent / "inputs.json"
PTQ_SHA = "809472c0b65cab930dbf05254f23bf6dd4a13f3b6b6ee76f08e4c086a9446b74"


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--question", default="根号5等于几？")
    ap.add_argument("--out-root", default="/home/ywt/gpu-resignoff/sources/build/student-mini/native-image-open")
    ap.add_argument("--tag", default="sqrt5")
    args = ap.parse_args()
    sys.path.insert(0, ROOT)
    sys.path.insert(0, "/home/ywt/gpu-resignoff/pylibs")
    sys.path.insert(0, ROOT + "/shared/python")
    class Status(enum.IntEnum):
        OK = 0
        ERROR = 1
    stub = types.ModuleType("soc_ai_labs.deepseek_v32")
    stub.Status = Status
    sys.modules["soc_ai_labs.deepseek_v32"] = stub
    from scripts.student_mini import sha as sha_file
    from soc_ai_labs.student_mini_nano_runtime import MiniNanoRuntime
    spec = importlib.util.spec_from_file_location("export_native", ROOT + "/scripts/export_student_mini_native_image.py")
    exp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exp)
    if sha(PTQ) != PTQ_SHA:
        raise SystemExit("ptq.npz hash mismatch")
    inputs = json.loads(INPUTS.read_text(encoding="utf-8"))
    runtime = MiniNanoRuntime.from_npz(PTQ)
    blob, manifest = exp.pack(runtime, inputs["tokenizer"], args.question)
    out = Path(args.out_root) / args.tag
    out.mkdir(parents=True, exist_ok=True)
    (out / "image.bin").write_bytes(blob)
    (out / "student_mini_native_image.h").write_text(exp.header(manifest))
    manifest.update(status="DEVELOPMENT_ONLY", target_execution=False, formal_baseline=False,
                    bindings={"ptq": sha_file(PTQ), "inputs": sha_file(INPUTS)},
                    image_sha256=sha_file(out / "image.bin"), size_bytes=len(blob))
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tokens = runtime.generate(manifest["prompt_tokens"])
    reverse = {value: key for key, value in inputs["tokenizer"]["characters"].items()}
    golden = dict(kind="host-reference-only-never-target-input", tokens=tokens,
                  text="".join(reverse.get(token, "[UNK]") for token in tokens if token != 4),
                  token_sha256=hashlib.sha256(struct.pack("<" + str(len(tokens)) + "I", *tokens)).hexdigest(),
                  image_sha256=manifest["image_sha256"], manifest_sha256=sha_file(out / "manifest.json"))
    (out / "host-golden.json").write_text(json.dumps(golden, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(work=str(out), question=args.question, prompt_tokens=manifest["prompt_tokens"],
                          golden_tokens=tokens, golden_text=golden["text"], image_sha256=manifest["image_sha256"]),
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
