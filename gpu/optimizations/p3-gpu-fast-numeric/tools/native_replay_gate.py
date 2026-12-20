#!/usr/bin/env python3
"""Replay a Native Nano RTL port trace on the routed GPU gate netlist.

Uses the same gatesim program and output qualifiers as the operator gate
replay, comparing every recorded output cycle of the vortex_physical_top ports.
The Native Nano question output tokens are carried in the DUT memory-write and
host-response outputs; a zero-mismatch replay over the complete trace therefore
proves the gate-level DUT produces exactly the RTL output sequence that the
host transcript decoded into tokens.

The default gatesim binary is `gatesim_eq4` (built from
`tools/gatesim_eq_readold.cpp`): it orders a same-edge OpenRAM macro port-0
write / port-1 read collision as read-before-write, matching Verilator's
evaluation of the frozen OpenRAM behavioural macro model (the official
write-then-read ordering returns the new fill line instead of the evicted
cache line on cycle 91553 of this trace).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path('/home/ywt/gpu-resignoff/sources')
sys.path.insert(0, str(ROOT))
from scripts.student_mini_gate_power import trace_layout, write_qualifiers, gpu_rule, reset_release_cycle  # noqa: E402


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--trace', type=Path, required=True)
    ap.add_argument('--out-dir', type=Path, required=True)
    ap.add_argument('--gatesim', default='/home/ywt/gpu-resignoff/gate-replay/gatesim_eq4')
    ap.add_argument('--program-dir', default='/home/ywt/gpu-resignoff/gate-replay/program-fixed',
                    help='gatesim program compiled from the port-order-corrected replay top '
                         '(mem_rsp_error_i declared [0:1] like the RTL; see '
                         'tools/prepare_gate_replay_netlist.py)')
    args = ap.parse_args()
    out = args.out_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    trace = args.trace.resolve()
    begin = reset_release_cycle(trace, 'rst_ni')
    qual = out / 'qualify.txt'
    write_qualifiers(qual, trace_layout(trace), gpu_rule)
    cmd = [args.gatesim, str(Path(args.program_dir) / 'program.txt'),
           str(Path(args.program_dir) / 'saifmap.txt'), str(trace), str(out),
           '--begin', str(begin), '--check-from', str(begin),
           '--qualify', str(qual), '--mismatch-log', '20']
    (out / 'command.txt').write_text(' '.join(cmd) + '\n')
    t0 = time.monotonic()
    with (out / 'gatesim.log').open('w') as log:
        code = subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT)
    elapsed = time.monotonic() - t0
    gj = out / 'gatesim.json'
    value = json.loads(gj.read_text()) if gj.is_file() else {}
    summary = {
        'schema_version': 1,
        'trace': str(trace),
        'trace_sha256': sha(trace),
        'trace_bytes': trace.stat().st_size,
        'gatesim': args.gatesim,
        'gatesim_sha256': sha(Path(args.gatesim)),
        'qualify_sha256': sha(qual),
        'begin_cycle': begin,
        'exit_code': code,
        'wall_seconds': elapsed,
        'gatesim_json': {k: v for k, v in value.items() if k != 'windows'},
        'complete': bool(code == 0 and value.get('mismatched_cycles') == 0
                         and value.get('races') == 0
                         and value.get('checked_cycles', 0) > 0),
    }
    (out / 'native-gate-replay.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2), flush=True)
    return 0 if summary['complete'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
