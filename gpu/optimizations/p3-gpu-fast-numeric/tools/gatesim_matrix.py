#!/usr/bin/env python3
"""Run the routed gate-level equivalence replay over a matrix of RTL port traces.

Bulk matrix runs use the event-simulation-only gatesim_eq binary (compiled from
the official gatesim.cpp with SAIF toggle-count/write overhead removed; the
event propagation, flop/macro model, race check and output comparison are
unchanged and validated on representative records).  Each ordinal is
resumable: results are written atomically to <out>/ordinals/<ord>.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path("/home/ywt/gpu-resignoff/sources")
GATE = Path("/home/ywt/gpu-resignoff/gate-replay")
sys.path.insert(0, str(ROOT))
from scripts.student_mini_gate_power import trace_layout, write_qualifiers, gpu_rule, reset_release_cycle  # noqa: E402


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run_one(ordinal: int, args, qualify_path: Path | None) -> dict:
    out_dir = Path(args.out_dir)
    res_dir = out_dir / "ordinals"
    res_path = res_dir / f"{ordinal:04d}.json"
    if res_path.is_file():
        try:
            old = json.loads(res_path.read_text())
            if old.get("mismatched_cycles") == 0 and old.get("races") == 0 and old.get("complete") is True:
                return old
        except Exception:
            pass
    trace = Path(args.work) / "runs" / f"{ordinal:04d}-c0" / "port-trace.txt"
    if not trace.is_file():
        return dict(ordinal=ordinal, complete=False, error="missing trace", trace=str(trace))
    scratch = out_dir / "scratch" / f"{ordinal:04d}"
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(parents=True)
    try:
        if qualify_path is None:
            q = scratch / "qualify.txt"
            write_qualifiers(q, trace_layout(trace), gpu_rule)
        else:
            q = qualify_path
        begin = reset_release_cycle(trace, "rst_ni")
        t0 = time.monotonic()
        cmd = [args.gatesim, str(GATE / "program/program.txt"), str(GATE / "program/saifmap.txt"),
               str(trace), str(scratch), "--begin", str(begin), "--check-from", str(begin),
               "--qualify", str(q), "--mismatch-log", "20"]
        with (scratch / "gatesim.log").open("w") as logf:
            code = subprocess.call(cmd, stdout=logf, stderr=subprocess.STDOUT)
        elapsed = time.monotonic() - t0
        gj = scratch / "gatesim.json"
        result = dict(ordinal=ordinal, complete=False, exit_code=code, seconds=elapsed,
                      trace_sha256=sha(trace), trace_bytes=trace.stat().st_size,
                      begin_cycle=begin, gatesim=args.gatesim,
                      gatesim_sha256=sha(Path(args.gatesim)))
        if gj.is_file():
            g = json.loads(gj.read_text())
            result.update(
                complete=True,
                cycles=g.get("cycles"),
                end_cycle=g.get("end_cycle"),
                checked_cycles=g.get("checked_cycles"),
                mismatched_cycles=g.get("mismatched_cycles"),
                first_mismatch_cycle=g.get("first_mismatch_cycle"),
                first_mismatch_bits=g.get("first_mismatch_bits"),
                races=g.get("races"),
                macro_read_write_conflicts=g.get("macro_read_write_conflicts"),
                nets=g.get("nets"),
                elements=g.get("elements"),
                flops=g.get("flops"),
                macros=g.get("macros"),
            )
            if g.get("mismatched_cycles") or g.get("races") or g.get("first_mismatch_cycle", -1) >= 0:
                result["complete"] = False
        else:
            result["error"] = (scratch / "gatesim.log").read_text(errors="replace")[-1000:]
        res_dir.mkdir(parents=True, exist_ok=True)
        tmp = res_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, indent=2) + "\n")
        os.replace(tmp, res_path)
        return result
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, help="activity-trace work directory")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--gatesim", default="/home/ywt/gpu-resignoff/gate-replay/gatesim_eq3")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--ordinals", nargs="*", type=int, default=list(range(1000)))
    ap.add_argument("--qualify", default="", help="reuse a single qualify file (port layout is identical)")
    args = ap.parse_args()
    out_dir = Path(args.out_dir) if args.out_dir else GATE / f"matrix-{args.tag}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "ordinals").mkdir(exist_ok=True)
    # Derive a reusable qualify file from the first available trace (layout is fixed by the accelerator ports).
    if args.qualify:
        q_reuse = Path(args.qualify)
    else:
        q_reuse = out_dir / "qualify.txt"
        first = next((Path(args.work) / "runs" / f"{o:04d}-c0" / "port-trace.txt" for o in args.ordinals
                      if (Path(args.work) / "runs" / f"{o:04d}-c0" / "port-trace.txt").is_file()), None)
        if first is None:
            raise SystemExit("no traces found")
        write_qualifiers(q_reuse, trace_layout(first), gpu_rule)
    results = []
    started = time.monotonic()
    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = {ex.submit(run_one, o, args, q_reuse): o for o in args.ordinals}
        for fut in as_completed(futures):
            o = futures[fut]
            try:
                r = fut.result()
            except Exception as e:
                r = dict(ordinal=o, complete=False, error=f"{type(e).__name__}: {e}")
                (out_dir / "ordinals" / f"{o:04d}.json").write_text(json.dumps(r, indent=2) + "\n")
            results.append(r)
            done += 1
            if done % 10 == 0 or not r.get("complete"):
                elapsed = time.monotonic() - started
                ok = sum(1 for x in results if x.get("complete"))
                print(json.dumps(dict(done=done, total=len(args.ordinals), ok=ok, elapsed=round(elapsed, 1),
                                      last_ordinal=o, last_complete=r.get("complete"),
                                      last_error=r.get("error"), last_cycles=r.get("cycles"))), flush=True)
    # Build final summary from all ordinal files in the matrix directory.
    all_rows = []
    for p in sorted((out_dir / "ordinals").glob("*.json")):
        all_rows.append(json.loads(p.read_text()))
    complete = [r for r in all_rows if r.get("complete")]
    summary = dict(
        schema_version=1,
        matrix=args.tag,
        work=args.work,
        gatesim=args.gatesim,
        gatesim_sha256=sha(Path(args.gatesim)),
        qualify_sha256=sha(q_reuse),
        total_requested=len(args.ordinals),
        result_files=len(all_rows),
        complete=len(complete),
        failed=[r for r in all_rows if not r.get("complete")],
        total_rtl_cycles=sum(r.get("cycles", 0) for r in complete),
        total_checked_cycles=sum(r.get("checked_cycles", 0) for r in complete),
        total_mismatched_cycles=sum(r.get("mismatched_cycles", 0) for r in complete),
        total_races=sum(r.get("races", 0) for r in complete),
        total_macro_rw_conflicts=sum(r.get("macro_read_write_conflicts", 0) for r in complete),
        cpu_seconds_sum=sum(r.get("seconds", 0) for r in complete),
        wall_seconds=time.monotonic() - started,
        note="Bulk matrix uses gatesim_eq3 (official gatesim event simulation with SAIF recording removed, validated equal cycles/mismatch/races/conflicts on representative records).",
    )
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "failed"}, indent=2), flush=True)
    return 0 if summary["complete"] == len(args.ordinals) and not summary["failed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
