#!/usr/bin/env python3
"""Prepare the gate-replay copy of the routed top netlist with RTL port order.

The frozen routed top/partition netlists declare the per-memory-port vectors
(mem_req_valid_o, mem_req_ready_i, mem_req_rw_o, mem_rsp_valid_i,
mem_rsp_error_i, mem_rsp_ready_o) as [1:0], while the RTL top
`vortex_physical_top` declares them `[0:MEM_PORTS-1]` = [0:1].  The port trace
is an MSB-first concatenation of the RTL ports, so the replay copy must use the
RTL declaration direction for every such vector; the internal connections name
each bit by index and therefore remain unchanged.

An earlier replay copy changed only five of the six vectors and left
`mem_rsp_error_i` as [1:0].  That swapped the two memory-response error bits
relative to valid/data on the replay top, so bus-error scenarios set the other
port's fault register (or none) and failed at the status read; see the raw
gate-replay port-fix evidence and the stale-boundary/stale-program failure
record.  This script asserts all six declarations are corrected and writes a
receipt with the original/fixed SHA-256.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

VECTORS = (
    "mem_req_valid_o",
    "mem_req_ready_i",
    "mem_req_rw_o",
    "mem_rsp_valid_i",
    "mem_rsp_error_i",
    "mem_rsp_ready_o",
)
TOP = "vortex_physical_top"
DECL = re.compile(r"^(\s*(?:input|output)\s+)\[(\d+):(\d+)\](\s+)([A-Za-z_]\w*)(\s*;\s*)$")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, required=True,
                    help="frozen routed top netlist (e.g. netlists/top.v or partition-top.v)")
    ap.add_argument("--out", type=Path, required=True,
                    help="corrected replay-top.v")
    ap.add_argument("--receipt", type=Path, default=None)
    ap.add_argument("--ports", type=int, default=2, help="MEM_PORTS (default 2)")
    args = ap.parse_args()
    source = args.source.resolve()
    out = args.out.resolve()
    text = source.read_text()
    lines = text.splitlines(keepends=True)
    in_top = False
    changed = {}
    seen = set()
    for i, line in enumerate(lines):
        if line.startswith("module "):
            in_top = re.match(r"module\s+([^\s(]+)", line).group(1) == TOP
        if not in_top:
            continue
        m = DECL.match(line.rstrip("\n"))
        if not m or m.group(5) not in VECTORS:
            continue
        name = m.group(5)
        seen.add(name)
        hi, lo = int(m.group(2)), int(m.group(3))
        want = (0, args.ports - 1)
        if sorted((hi, lo)) != sorted(want):
            raise ValueError(f"{name}: unexpected width [{hi}:{lo}] (want {want})")
        if (hi, lo) != want:
            new_line = f"{m.group(1)}[{want[0]}:{want[1]}]{m.group(4)}{name}{m.group(6)}"
            if line.endswith("\n"):
                new_line += "\n"
            changed[name] = {"from": [hi, lo], "to": list(want)}
            lines[i] = new_line
    missing = sorted(set(VECTORS) - seen)
    if missing:
        raise ValueError(f"top netlist is missing expected vector ports: {missing}")
    if "mem_rsp_error_i" not in changed:
        raise ValueError("source top already corrected or has unexpected mem_rsp_error_i range")
    out.write_text("".join(lines))
    receipt = {
        "source": str(source),
        "source_sha256": sha(source),
        "out": str(out),
        "out_sha256": sha(out),
        "top": TOP,
        "ports": args.ports,
        "changed": changed,
        "note": ("All six per-memory-port vectors are declared [0:1] like the RTL; "
                 "mem_rsp_error_i must be included (an earlier replay copy left it [1:0], "
                 "swapping the response error bits against valid/ready)."),
    }
    if args.receipt:
        args.receipt.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
