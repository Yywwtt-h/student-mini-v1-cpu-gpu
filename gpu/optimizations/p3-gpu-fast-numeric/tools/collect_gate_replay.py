#!/usr/bin/env python3
"""Collect representative post-route gate-level replay records (D.2 partial)."""
import hashlib
import json
from pathlib import Path

ROOT = Path('/home/ywt/gpu-resignoff')
ACT = ROOT / 'sources/build/student-mini/gpu-activity-rtl/f231087e2bb7fadca28b607d015e23c5d09dd23ad297c85a658b36b26658726f'
G = ROOT / 'gate-replay'
REPO = Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu')
program = json.loads((G/'program/summary.json').read_text())
program_summary = {k: program[k] for k in ('top', 'nets', 'elements', 'flops', 'macros',
                                           'instances_simulated', 'max_level', 'undriven_nets')}
records = []
for ordinal, name, out in [(660, 'p3', 'test-icache-660'), (0, 'p1', 'replay-p1-0000'), (330, 'p2', 'replay-p2-0330')]:
    rec_path = ACT / 'runs' / f'{ordinal:04d}-c0' / 'record.json'
    trace_path = ACT / 'runs' / f'{ordinal:04d}-c0' / 'port-trace.txt'
    gate_path = G / out / 'gatesim.json'
    if not gate_path.is_file():
        continue
    rec = json.loads(rec_path.read_text())
    gate = json.loads(gate_path.read_text())
    records.append(dict(ordinal=ordinal, operator=name,
                        trace_sha256=hashlib.sha256(trace_path.read_bytes()).hexdigest(),
                        rtl_cycles=rec.get('cycles'), rtl_instructions=rec.get('instructions'),
                        rtl_complete=rec.get('complete'),
                        gate_cycles=gate['cycles'], checked_cycles=gate['checked_cycles'],
                        mismatched_cycles=gate['mismatched_cycles'],
                        first_mismatch_cycle=gate['first_mismatch_cycle'],
                        races=gate['races'],
                        macro_read_write_conflicts=gate['macro_read_write_conflicts']))
out = dict(schema_version=1,
           physical_netlists='release frozen GPU top + four quadrant block 6_final.v.gz (top/q0..q3)',
           boundary=dict(path='/home/ywt/gpu-resignoff/gate-replay/boundary-icache-timing',
                         project_banked_sha256=hashlib.sha256((G/'boundary-icache-timing/project-banked.v').read_bytes()).hexdigest(),
                         note='icache-pipeline + timing cuts reconstructed from gpu-macro-boundary/f684; original scalar RTL on this boundary matches frozen baseline cycles exactly (660: 211720, 670: 393003)'),
           program=program_summary,
           replay_port_order='5 memory port vectors declared [0:1] in replay copy (netlist [1:0]) as release gate-power replay',
           records=records,
           scope='Representative gate-level replay of P3/P1/P2 records; full 1000-record gate replay not run (~100s per record).')
path = REPO/'gpu/optimizations/p3-gpu-fast-numeric/results/gate-replay.json'
path.write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
