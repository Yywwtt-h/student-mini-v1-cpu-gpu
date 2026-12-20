#!/usr/bin/env python3
"""Prepare the corrected replay top and compile the gatesim program.

The frozen routed top netlist declares the per-memory-port vectors [1:0] while
the RTL top declares them [0:MEM_PORTS-1] = [0:1].  The port trace is MSB-first
in RTL port order, so the replay copy must flip all six per-memory-port vector
declarations, including mem_rsp_error_i (an earlier copy missed that one and
swapped response error bits against valid/ready; see prepare_gate_replay_netlist.py
and raw gate-replay port-fix evidence).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
TOOLS = REPO / "gpu/optimizations/p3-gpu-fast-numeric/tools"
ROOT = Path("/home/ywt/gpu-resignoff")
GATE = ROOT / "gate-replay"
LIBS = Path("/home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib")
MACRO_MODELS = [
    ROOT / "openram/out/vortex_sp_32x256_w1/vortex_sp_32x256_w1.v",
    ROOT / "openram/out/vortex_sp_32x512_w4/vortex_sp_32x512_w4.v",
    ROOT / "openram/out/vortex_sp_32x1024_w4/vortex_sp_32x1024_w4.v",
    ROOT / "openram/out/vortex_sp_64x128_w8/vortex_sp_64x128_w8.v",
    ROOT / "openram/out/vortex_sp_128x128_w16/vortex_sp_128x128_w16.v",
    ROOT / "openram/out/vortex_dp_80x64_w4/vortex_dp_80x64_w4.v",
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--netlists", type=Path, default=GATE / "netlists")
    ap.add_argument("--program-out", type=Path, default=GATE / "program-fixed")
    ap.add_argument("--compile", action="store_true", help="also compile the gatesim program")
    args = ap.parse_args()
    netlists = args.netlists.resolve()
    top = netlists / "top.v"
    if not top.is_file():
        raise SystemExit(f"missing frozen routed top netlist: {top}")
    replay = netlists / "replay-top.v"
    receipt_path = netlists / "replay-top.receipt.json"
    subprocess.check_call([
        sys.executable, str(TOOLS / "prepare_gate_replay_netlist.py"),
        "--source", str(top), "--out", str(replay), "--receipt", str(receipt_path),
    ])
    print(receipt_path.read_text())
    if args.compile:
        sys.path.insert(0, str(ROOT / "sources"))
        cmd = [
            sys.executable, str(ROOT / "sources/scripts/student_mini_gatesim.py"), "compile",
            "--liberty", str(LIBS), "--netlist", str(replay),
            "--top", "vortex_physical_top", "--out", str(args.program_out),
        ]
        for model in MACRO_MODELS:
            cmd += ["--macro-model", str(model)]
        for q in range(4):
            cmd += ["--module-netlist", f"vortex_physical_top_q{q}={netlists / f'q{q}.v'}"]
        subprocess.check_call(cmd)
        print(json.dumps({"program_dir": str(args.program_out)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
