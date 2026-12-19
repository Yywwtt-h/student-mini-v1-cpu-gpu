#!/usr/bin/env python3
"""Drive a list of open-ended questions through the CPU interactive RTL sim.

Records the complete console transcript and a JSON summary (tokens, text,
cycles, status) for each question.  The questions are not part of the frozen
12-question set; they are additional A3.2 probes, kept separate.
"""
import argparse
import json
import select
import subprocess
import sys
import time
from pathlib import Path

DEFAULT_QUESTIONS = [
    "根号5=？",
    "根号5等于几？",
    "你好吗？",
    "你是谁",
    "3+4是多少？",
    "一加一？",
]


def read_until(process, marker, timeout, log):
    start = time.time()
    lines = []
    while time.time() - start < timeout:
        ready, _, _ = select.select([process.stdout], [], [], 0.5)
        if not ready:
            if process.poll() is not None:
                break
            continue
        line = process.stdout.readline()
        if not line:
            break
        text = line.decode("utf-8", "replace")
        lines.append(text)
        if log is not None:
            log.write(text)
            log.flush()
        sys.stdout.write(text)
        sys.stdout.flush()
        if marker in text:
            return True, lines
    return False, lines


def parse_block(lines):
    tokens = []
    text = None
    status = None
    cycles = None
    instructions = None
    for line in lines:
        s = line.strip()
        if s.startswith("STUDENT_CHAT_TOKEN "):
            tokens.append(int(s.split("token=", 1)[1]))
        elif s.startswith("STUDENT_CHAT_TEXT "):
            text = s.split("STUDENT_CHAT_TEXT ", 1)[1]
        elif s.startswith("STUDENT_CHAT_STATUS "):
            status = s
            for part in s.split():
                if part.startswith("cycles="):
                    hi, lo = part.split("=", 1)[1].split(":")
                    cycles = (int(hi) << 32) | int(lo)
                if part.startswith("instructions="):
                    hi, lo = part.split("=", 1)[1].split(":")
                    instructions = (int(hi) << 32) | int(lo)
    return {
        "tokens": tokens,
        "text": text,
        "cycles": cycles,
        "instructions": instructions,
        "status_line": status,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--questions", type=Path)
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()
    questions = DEFAULT_QUESTIONS
    if args.questions:
        questions = json.loads(args.questions.read_text(encoding="utf-8"))
    process = subprocess.Popen(
        [str(args.sim)], cwd=str(args.sim.parent.parent),
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    args.log.parent.mkdir(parents=True, exist_ok=True)
    log = args.log.open("w", encoding="utf-8", buffering=1)
    ready, _ = read_until(process, "STUDENT_CHAT_READY", 180, log)
    if not ready:
        process.kill()
        raise SystemExit("chat BIOS did not become ready")
    results = []
    for question in questions:
        process.stdin.write((question + "\n").encode("utf-8"))
        process.stdin.flush()
        ok, lines = read_until(process, "STUDENT_CHAT_DONE", args.timeout, log)
        row = {"question": question, "done": ok, **parse_block(lines)}
        results.append(row)
    process.stdin.write(b"quit\n")
    process.stdin.flush()
    time.sleep(1)
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
    log.close()
    summary = {"target": "VexRiscv_Full_4k RTL interactive chat (optimized CPU P3 build)",
               "questions": results}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for row in results:
        print(json.dumps({k: row[k] for k in ("question", "tokens", "text", "cycles", "done")},
                         ensure_ascii=True), flush=True)
    return 0 if all(r["done"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
