#!/usr/bin/env python3
import json
import pathlib
import statistics
import sys

W = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
    '/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73')
FROZEN = pathlib.Path('/home/ywt/gpu-resignoff/package/data/records/gpu.jsonl')
OUT = pathlib.Path('/home/ywt/gpu-resignoff/results/gpu-rtl-recheck.json')

frozen = [json.loads(line) for line in FROZEN.read_text().splitlines()]
assert len(frozen) == 1000, len(frozen)
fail = []
rows = []
for g in frozen:
    o = g['ordinal']
    runs = {}
    missing = []
    for c in (0, 4, 7):
        p = W / 'runs' / f'{o:04d}-c{c}' / 'record.json'
        if not p.is_file():
            missing.append(c)
            continue
        runs[c] = json.loads(p.read_text())
    if missing:
        fail.append((o, f'missing classes {missing}'))
        continue
    if any(not r.get('complete') for r in runs.values()):
        fail.append((o, 'incomplete'))
        continue
    outs = {json.dumps(r['output'], sort_keys=True) for r in runs.values()}
    counters = {(r['instructions'], r['cycles'], r['device_fault']) for r in runs.values()}
    if len(outs) != 1 or len(counters) != 1:
        fail.append((o, 'class drift'))
        continue
    obs = runs[0]['output']
    gold = g['golden']
    exp_status = gold['expected_status']
    fault = runs[0]['device_fault']
    if obs['actual_status'] == 'UNSUPPORTED_BUS_INJECTION' and fault == 1:
        obs_status = 'BUS_ERROR'
    elif fault == 1:
        obs_status = 'UNEXPECTED_DEVICE_FAULT'
    else:
        obs_status = obs['actual_status']
    ok_status = obs_status == exp_status
    ok_bits = obs['actual_bits'] == gold['output_bits']
    ok_sel = obs['selected'] == g['observation']['selected']
    mem = runs[7].get('memory')
    dch = runs[4].get('dcache_requests')
    ok_traffic = bool(mem) and mem[0] == mem[1] + mem[2] and dch is not None
    if not (ok_status and ok_bits and ok_sel and ok_traffic):
        fail.append((o, dict(status=(ok_status, exp_status, obs_status),
                             bits=ok_bits, sel=ok_sel, traffic=ok_traffic)))
    rows.append(dict(ordinal=o, status='PASS' if (ok_status and ok_bits and ok_sel and ok_traffic) else 'FAIL',
                     cycles=runs[0]['cycles'], instructions=runs[0]['instructions'],
                     frozen_cycles=g['observation'].get('cycles'),
                     frozen_instructions=g['observation'].get('instructions'),
                     dcache_requests=dch, memory=mem))
deltas = [(r['cycles'] / r['frozen_cycles']) for r in rows if r.get('frozen_cycles')]
report = dict(
    schema_version=1,
    platform='gpu',
    basis='mapped GPU RTL + physical fault adapters, 1000 cases x classes 0/4/7',
    work=str(W),
    total=len(rows),
    passed=sum(r['status'] == 'PASS' for r in rows),
    failed=len(fail),
    failures=fail,
    cycle_ratio_vs_frozen=(dict(mean=statistics.fmean(deltas), median=statistics.median(deltas),
                                min=min(deltas), max=max(deltas)) if deltas else None),
    counter_coverage=dict(dcache=sum(r['dcache_requests'] is not None for r in rows),
                          memory=sum(r['memory'] is not None for r in rows)),
    rows=rows,
)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({k: report[k] for k in ('total', 'passed', 'failed', 'cycle_ratio_vs_frozen', 'counter_coverage')}, indent=2))
if fail:
    print('first failures:', json.dumps(fail[:5], indent=1))
