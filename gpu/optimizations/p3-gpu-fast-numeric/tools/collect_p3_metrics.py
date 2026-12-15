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
    ap.add_argument('--baseline-work', default='')
    ap.add_argument('--baseline-records', default='',
                    help='use frozen release record jsonl as baseline (e.g. gpu.jsonl)')
    ap.add_argument('--optimized-work', required=True)
    ap.add_argument('--vectors', required=True)
    ap.add_argument('--frozen-records', default='')
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--operator', default='p3')
    args = ap.parse_args()

    vectors = [json.loads(line) for line in Path(args.vectors).read_text(encoding='utf-8').splitlines()]
    frozen = {}
    source_records = args.frozen_records or args.baseline_records
    if source_records:
        for line in Path(source_records).read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            frozen[row['ordinal']] = dict(cycles=row['observation']['cycles'],
                                          input_sha256=row.get('input_sha256'),
                                          seed=row.get('seed'))
    release = {}
    if args.baseline_records:
        for line in Path(args.baseline_records).read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            obs = row['observation']
            out = {k: obs.get(k) for k in ('actual_status', 'primitive', 'actual_bits', 'actual', 'selected')}
            out['ordinal'] = 0
            release[row['ordinal']] = dict(
                complete=True,
                output=out,
                cycles=obs.get('cycles'),
                instructions=obs.get('instructions'),
                device_fault=obs.get('device_fault', 0),
                dcache_requests=obs.get('dcache_requests'),
                memory=[obs.get('memory_requests'), obs.get('memory_reads'), obs.get('memory_writes')]
                if obs.get('memory_requests') is not None else None,
            )

    ops = None if args.operator == 'all' else set(args.operator.split(','))
    rows = []
    mismatches = []
    class_drift = []
    for ordinal, vec in enumerate(vectors):
        if ops is not None and vec['case']['operator'] not in ops:
            continue
        base = release.get(ordinal) if args.baseline_records else load_record(args.baseline_work, ordinal, 0)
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
        expected_fault = 1 if vec['golden']['expected_status'] == 'BUS_ERROR' else 0
        for cls, rec in run_classes.items():
            if not rec.get('complete') or rec.get('device_fault') != expected_fault:
                mismatches.append(dict(ordinal=ordinal, counter_class=cls, reason='incomplete/fault'))
            if rec.get('output') != opt.get('output'):
                class_drift.append(dict(ordinal=ordinal, counter_class=cls, reason='output'))
            if (rec.get('cycles'), rec.get('instructions')) != (opt.get('cycles'), opt.get('instructions')):
                class_drift.append(dict(ordinal=ordinal, counter_class=cls, reason='counters'))
        def normalized(out, rec):
            o = dict(out or {})
            o.pop('ordinal', None)
            if o.get('actual_status') == 'UNSUPPORTED_BUS_INJECTION' and rec.get('device_fault') == 1:
                o['actual_status'] = 'BUS_ERROR'
            return o
        match_baseline = normalized(opt.get('output'), opt) == normalized(base.get('output'), base)
        match_golden = expected_check(vec['golden'], opt)
        if not match_baseline:
            mismatches.append(dict(ordinal=ordinal, reason='optimized output != baseline output'))
        if not match_golden:
            mismatches.append(dict(ordinal=ordinal, reason='optimized output != golden'))
        bc, oc = base.get('cycles'), opt.get('cycles')
        bi, oi = base.get('instructions'), opt.get('instructions')
        base4 = load_record(args.baseline_work, ordinal, 4) or {} if args.baseline_work else {}
        opt4 = run_classes.get(4) or {}
        base7 = load_record(args.baseline_work, ordinal, 7) or {} if args.baseline_work else {}
        opt7 = run_classes.get(7) or {}
        bdc = base.get('dcache_requests') if args.baseline_records else base4.get('dcache_requests')
        odc = opt4.get('dcache_requests')
        bmem = base.get('memory') if args.baseline_records else base7.get('memory')
        omem = opt7.get('memory')
        rows.append(dict(
            ordinal=ordinal,
            operator=vec['case']['operator'],
            case_id=vec['case']['id'],
            scenario=vec['case']['scenario'],
            seed=vec.get('seed'),
            prng=vec.get('prng'),
            input_sha256=vec.get('input_sha256') or (frozen.get(ordinal) or {}).get('input_sha256'),
            expected_status=vec['golden']['expected_status'],
            baseline_cycles=bc,
            optimized_cycles=oc,
            speedup=(bc / oc) if bc and oc else None,
            baseline_instructions=bi,
            optimized_instructions=oi,
            instruction_speedup=(bi / oi) if bi and oi else None,
            frozen_cycles=(frozen.get(ordinal) or {}).get('cycles'),
            optimized_over_frozen=(oc / frozen[ordinal]['cycles']) if frozen.get(ordinal, {}).get('cycles') and oc else None,
            baseline_dcache_requests=bdc,
            optimized_dcache_requests=odc,
            baseline_cache_bytes=(bdc * 8) if bdc is not None else None,
            optimized_cache_bytes=(odc * 8) if odc is not None else None,
            baseline_dma_bytes=(bmem[0] * 64) if bmem and bmem[0] is not None else None,
            optimized_dma_bytes=(omem[0] * 64) if omem else None,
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
            operator=rs[0]['operator'],
            scenario=rs[0]['scenario'],
            expected_status=rs[0]['expected_status'],
            records=len(rs),
            baseline_cycles_mean=statistics.fmean(r['baseline_cycles'] for r in rs),
            optimized_cycles_mean=statistics.fmean(r['optimized_cycles'] for r in rs),
            speedup_geomean=geomean([r['speedup'] for r in rs]),
            baseline_instructions_mean=statistics.fmean(r['baseline_instructions'] for r in rs),
            optimized_instructions_mean=statistics.fmean(r['optimized_instructions'] for r in rs),
        ))
    per_operator = {}
    for op in sorted(set(r['operator'] for r in rows)):
        op_rows = [r for r in rows if r['operator'] == op]
        pair_dcache = [r for r in op_rows if r['baseline_dcache_requests'] is not None and r['optimized_dcache_requests'] is not None]
        pair_dma = [r for r in op_rows if r['baseline_dma_bytes'] is not None and r['optimized_dma_bytes'] is not None]
        per_operator[op] = dict(
            records=len(op_rows),
            speedup_geomean=geomean([r['speedup'] for r in op_rows if r['speedup']]),
            speedup_min=min(r['speedup'] for r in op_rows if r['speedup']),
            speedup_max=max(r['speedup'] for r in op_rows if r['speedup']),
            baseline_cycles_mean=statistics.fmean(r['baseline_cycles'] for r in op_rows),
            optimized_cycles_mean=statistics.fmean(r['optimized_cycles'] for r in op_rows),
            baseline_instructions_mean=statistics.fmean(r['baseline_instructions'] for r in op_rows),
            optimized_instructions_mean=statistics.fmean(r['optimized_instructions'] for r in op_rows),
            traffic_records=len(pair_dcache),
            baseline_dcache_requests_total=sum(r['baseline_dcache_requests'] for r in pair_dcache),
            optimized_dcache_requests_total=sum(r['optimized_dcache_requests'] for r in pair_dcache),
            baseline_dma_bytes_total=sum(r['baseline_dma_bytes'] for r in pair_dma),
            optimized_dma_bytes_total=sum(r['optimized_dma_bytes'] for r in pair_dma),
        )
    summary = dict(
        operator=args.operator,
        operators=per_operator,
        records_expected=len([v for v in vectors if ops is None or v['case']['operator'] in ops]),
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
        instruction_speedup_geomean=geomean([r['instruction_speedup'] for r in rows if r['instruction_speedup']]),
        baseline_cycles_total=sum(r['baseline_cycles'] for r in rows) if rows else None,
        optimized_cycles_total=sum(r['optimized_cycles'] for r in rows) if rows else None,
        common_dcache_records=sum(1 for r in rows if r['baseline_dcache_requests'] is not None and r['optimized_dcache_requests'] is not None),
        baseline_dcache_requests_total=sum(r['baseline_dcache_requests'] for r in rows if r['baseline_dcache_requests'] is not None and r['optimized_dcache_requests'] is not None),
        optimized_dcache_requests_total=sum(r['optimized_dcache_requests'] for r in rows if r['baseline_dcache_requests'] is not None and r['optimized_dcache_requests'] is not None),
        baseline_dma_bytes_total=sum(r['baseline_dma_bytes'] for r in rows if r['baseline_dma_bytes'] is not None and r['optimized_dma_bytes'] is not None),
        optimized_dma_bytes_total=sum(r['optimized_dma_bytes'] for r in rows if r['baseline_dma_bytes'] is not None and r['optimized_dma_bytes'] is not None),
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
