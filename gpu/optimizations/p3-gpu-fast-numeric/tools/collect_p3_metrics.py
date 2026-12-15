#!/usr/bin/env python3
"""Collect GPU P3 baseline/optimized RTL records into metrics.json/csv.

Both work directories are outputs of run_student_mini_gpu_platform_rtl.py
(runs/<ordinal>-c<class>/record.json). Baseline and optimized outputs must be
bit-identical; all present counter classes 0/4/7 must agree on output,
instructions and cycles.
"""
import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

CLASSES = (0, 4, 7)


def load_record(work, ordinal, cls):
    p = Path(work) / 'runs' / f'{ordinal:04d}-c{cls}' / 'record.json'
    if not p.is_file():
        return None
    return json.loads(p.read_text())


def expected_check(golden, record):
    status = golden['expected_status']
    out = record['output']
    if status == 'OK':
        return out.get('actual_status') == 'OK' and out.get('actual_bits') == golden['output_bits']
    if status == 'BUS_ERROR':
        return (out.get('actual_status') == 'UNSUPPORTED_BUS_INJECTION'
                and record.get('device_fault') == 1)
    return out.get('actual_status') == status


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--baseline-work', required=True)
    ap.add_argument('--optimized-work', required=True)
    ap.add_argument('--vectors', required=True)
    ap.add_argument('--frozen-records', default='')
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--operator', default='p3')
    args = ap.parse_args()

    vectors = [json.loads(line) for line in Path(args.vectors).read_text(encoding='utf-8').splitlines()]
    frozen = {}
    if args.frozen_records:
        for line in Path(args.frozen_records).read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            frozen[row['ordinal']] = row['observation']['cycles']

    rows = []
    mismatches = []
    class_drift = []
    for ordinal, vec in enumerate(vectors):
        if vec['case']['operator'] != args.operator:
            continue
        base = load_record(args.baseline_work, ordinal, 0)
        if base is None:
            mismatches.append(dict(ordinal=ordinal, reason='missing baseline record'))
            continue
        run_classes = {}
        for cls in CLASSES:
            rec = load_record(args.optimized_work, ordinal, cls)
            if rec is not None:
                run_classes[cls] = rec
        if not run_classes:
            mismatches.append(dict(ordinal=ordinal, reason='missing optimized record'))
            continue
        opt = run_classes.get(0) or next(iter(run_classes.values()))
        for cls, rec in run_classes.items():
            if not rec.get('complete') or rec.get('device_fault') != 0:
                mismatches.append(dict(ordinal=ordinal, counter_class=cls, reason='incomplete/fault'))
            if rec.get('output') != opt.get('output'):
                class_drift.append(dict(ordinal=ordinal, counter_class=cls, reason='output'))
            if (rec.get('cycles'), rec.get('instructions')) != (opt.get('cycles'), opt.get('instructions')):
                class_drift.append(dict(ordinal=ordinal, counter_class=cls, reason='counters'))
        match_baseline = opt.get('output') == base.get('output')
        match_golden = expected_check(vec['golden'], opt)
        if not match_baseline:
            mismatches.append(dict(ordinal=ordinal, reason='optimized output != baseline output'))
        if not match_golden:
            mismatches.append(dict(ordinal=ordinal, reason='optimized output != golden'))
        bc, oc = base.get('cycles'), opt.get('cycles')
        bi, oi = base.get('instructions'), opt.get('instructions')
        rows.append(dict(
            ordinal=ordinal,
            case_id=vec['case']['id'],
            scenario=vec['case']['scenario'],
            expected_status=vec['golden']['expected_status'],
            baseline_cycles=bc,
            optimized_cycles=oc,
            speedup=(bc / oc) if bc and oc else None,
            baseline_instructions=bi,
            optimized_instructions=oi,
            instruction_speedup=(bi / oi) if bi and oi else None,
            frozen_cycles=frozen.get(ordinal),
            optimized_over_frozen=(oc / frozen[ordinal]) if frozen.get(ordinal) and oc else None,
            baseline_dcache_requests=(base.get('dcache_requests')),
            optimized_dcache_requests=(opt.get('dcache_requests')),
            classes_tested=sorted(run_classes),
            match_baseline=match_baseline,
            match_golden=match_golden,
        ))

    def geomean(vals):
        return math.exp(sum(math.log(v) for v in vals) / len(vals)) if vals else None

    speedups = [r['speedup'] for r in rows if r['speedup']]
    valid = [r for r in rows if r['expected_status'] == 'OK']
    valid_speedups = [r['speedup'] for r in valid if r['speedup']]
    per_case = defaultdict(list)
    for r in rows:
        per_case[r['case_id']].append(r)
    case_rows = []
    for case_id, rs in per_case.items():
        case_rows.append(dict(
            case_id=case_id,
            scenario=rs[0]['scenario'],
            expected_status=rs[0]['expected_status'],
            records=len(rs),
            baseline_cycles_mean=statistics.fmean(r['baseline_cycles'] for r in rs),
            optimized_cycles_mean=statistics.fmean(r['optimized_cycles'] for r in rs),
            speedup_geomean=geomean([r['speedup'] for r in rs]),
            baseline_instructions_mean=statistics.fmean(r['baseline_instructions'] for r in rs),
            optimized_instructions_mean=statistics.fmean(r['optimized_instructions'] for r in rs),
        ))
    summary = dict(
        operator=args.operator,
        records_expected=len([v for v in vectors if v['case']['operator'] == args.operator]),
        records_measured=len(rows),
        mismatches=mismatches,
        class_drift=class_drift,
        valid_records=len(valid),
        speedup_geomean_all=geomean(speedups),
        speedup_geomean_valid=geomean(valid_speedups),
        speedup_min=min(speedups) if speedups else None,
        speedup_max=max(speedups) if speedups else None,
        baseline_cycles_mean=statistics.fmean(r['baseline_cycles'] for r in rows) if rows else None,
        optimized_cycles_mean=statistics.fmean(r['optimized_cycles'] for r in rows) if rows else None,
        baseline_instructions_mean=statistics.fmean(r['baseline_instructions'] for r in rows) if rows else None,
        optimized_instructions_mean=statistics.fmean(r['optimized_instructions'] for r in rows) if rows else None,
    )
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'metrics.json').write_text(json.dumps(dict(summary=summary, rows=rows, cases=case_rows), indent=2) + '\n')
    with (out / 'metrics.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ['ordinal'])
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
