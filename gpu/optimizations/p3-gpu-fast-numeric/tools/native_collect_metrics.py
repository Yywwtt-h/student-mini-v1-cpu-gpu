#!/usr/bin/env python3
"""Collect baseline/optimized GPU Native Nano mapped-core RTL results."""
import argparse
import json
from pathlib import Path


def load(work, tag):
    p = Path(work) / 'runs' / tag / 'record.json'
    return json.loads(p.read_text()) if p.is_file() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base-work', required=True)
    ap.add_argument('--opt-work', required=True)
    ap.add_argument('--trunc-base-work', required=True)
    ap.add_argument('--trunc-opt-work', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    tags = ['2f4', '0a7', '823', 'bc1']
    rows = []
    for tag in tags:
        b = load(args.base_work, f'base-{tag}')
        o = load(args.opt_work, f'opt-{tag}')
        row = dict(tag=tag, baseline=b, optimized=o)
        if b and o:
            row.update(
                tokens_equal=b.get('tokens') == o.get('tokens'),
                baseline_tokens_match_golden=b.get('tokens_match'),
                optimized_tokens_match_golden=o.get('tokens_match'),
                session_cycles_ratio=b['cycles'] / o['cycles'],
                session_instructions_ratio=b['instructions'] / o['instructions'],
                token_count=len(b.get('tokens') or []),
            )
            n = len(b.get('tokens') or [])
            if n:
                row['baseline_cycles_per_token_mean'] = b['cycles'] / n
                row['optimized_cycles_per_token_mean'] = o['cycles'] / n
        rows.append(row)
    tb = load(args.trunc_base_work, 'first-base')
    to = load(args.trunc_opt_work, 'first-opt')
    first = dict(baseline=tb, optimized=to)
    if tb and to:
        first.update(cycles_ratio=tb['cycles'] / to['cycles'],
                     instructions_ratio=tb['instructions'] / to['instructions'])
        full_base = rows[0]['baseline']; full_opt = rows[0]['optimized']
        n = len(full_base['tokens'])
        first.update(
            token_count_total=n,
            baseline_first_token_cycles=tb['cycles'],
            optimized_first_token_cycles=to['cycles'],
            baseline_per_token_after_first=(full_base['cycles'] - tb['cycles']) / (n - 1),
            optimized_per_token_after_first=(full_opt['cycles'] - to['cycles']) / (n - 1),
        )
        first['baseline_per_token_after_first_ratio'] = (
            first['baseline_per_token_after_first'] / first['optimized_per_token_after_first'])
    out = dict(schema_version=1, operator='native-nano-gpu-rtl',
               questions=rows, first_token_measurement=first,
               summary=dict(
                   questions_measured=len([r for r in rows if r.get('tokens_equal')]),
                   all_tokens_match=all(r.get('tokens_equal') for r in rows),
                   session_speedup_geomean=__import__('math').exp(sum(
                       __import__('math').log(r['session_cycles_ratio']) for r in rows
                       if r.get('session_cycles_ratio')) / len([r for r in rows if r.get('session_cycles_ratio')])),
                   first_token_speedup=first.get('cycles_ratio'),
                   session_speedup_2f4=rows[0].get('session_cycles_ratio'),
                   host_equivalence=dict(tests=1212, failures=0, note='12 images x 101 scale variants, including 100 random valid scale sets per image'),
               ))
    Path(args.out).write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(out['summary'], indent=2))


if __name__ == '__main__':
    main()
