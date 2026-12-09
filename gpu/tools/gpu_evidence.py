#!/usr/bin/env python3
"""Assemble the GPU-only re-signoff evidence from the rebuilt physical stage completions."""
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
RESULTS = pathlib.Path('/home/ywt/gpu-resignoff/results')
NAMES = ('LL', 'LR', 'UL', 'UR')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def last_completion(root, predicate):
    best = None
    for d in sorted(pathlib.Path(root).glob('*/completion.json')):
        try:
            v = json.loads(d.read_text())
        except Exception:
            continue
        if predicate(v):
            best = (str(d), v)
    return best


def main():
    blocks_root = ROOT / 'build/student-mini/gpu-block-physical'
    blocks = {}
    for q, name in enumerate(NAMES):
        found = last_completion(blocks_root, lambda v, n=f'q{q}_{name}': v.get('key') == n
                                and v.get('status') == 'PLATFORM_PHYSICAL_ROUTE_STAGE_PASS')
        if not found:
            continue
        blocks[name] = found
    top = last_completion(ROOT / 'build/student-mini/platform-physical',
                          lambda v: v.get('platform') == 'gpu' and v.get('status') == 'PLATFORM_PHYSICAL_ROUTE_STAGE_PASS')
    sta = last_completion(ROOT / 'build/student-mini/gpu-fullchip-sta',
                          lambda v: v.get('status') == 'GPU_FULLCHIP_SIGNOFF_PASS')
    partition = last_completion(ROOT / 'build/student-mini/gpu-quadrant-partition',
                                lambda v: v.get('status') == 'GPU_QUADRANT_PARTITION_STAGE_PASS')
    summary = json.loads((ROOT / 'build/student-mini/gpu-blocks-v1/summary.json').read_text())
    replay = None
    p = pathlib.Path('/home/ywt/gpu-resignoff/results/gpu-rtl-recheck.json')
    if p.is_file():
        r = json.loads(p.read_text())
        replay = dict(total=r['total'], passed=r['passed'], failed=r['failed'], work=r['work'],
                      cycle_ratio_vs_frozen=r.get('cycle_ratio_vs_frozen'))
    out = dict(
        schema_version=1, platform='gpu', basis='GPU-only re-signoff rebuilt from RTL at 100 MHz',
        clock_period_ns=10, die_um=summary['die'], quadrant_channel_um=summary['channel'],
        partition=(dict(work=partition[0], cut_nets=partition[1].get('cut_nets'),
                        macros=partition[1].get('macros'), odb=partition[1].get('flat_odb')) if partition else None),
        blocks={n: dict(work=blocks[n][0], cells=summary['blocks'][n]['cells'],
                        macros=summary['blocks'][n]['macros'],
                        setup_wns_ns=blocks[n][1].get('route_metrics', {}).get('budget_setup_ws_ns'),
                        hold_wns_ns=blocks[n][1].get('route_metrics', {}).get('budget_hold_ws_ns'),
                        drc=blocks[n][1].get('route_metrics', {}).get('drc'),
                        antenna_nets=blocks[n][1].get('route_metrics', {}).get('antenna_nets'),
                        antenna_pins=blocks[n][1].get('route_metrics', {}).get('antenna_pins'),
                        macro_audit=blocks[n][1].get('macro_audit'))
                for n in blocks},
        top=(dict(work=top[0], setup_wns_ns=top[1].get('route_metrics', {}).get('budget_setup_ws_ns'),
                  hold_wns_ns=top[1].get('route_metrics', {}).get('budget_hold_ws_ns'),
                  drc=top[1].get('route_metrics', {}).get('drc'),
                  antenna_nets=top[1].get('route_metrics', {}).get('antenna_nets'),
                  antenna_pins=top[1].get('route_metrics', {}).get('antenna_pins'),
                  macro_audit=top[1].get('macro_audit')) if top else None),
        fullchip=(dict(work=sta[0], setup_wns_ns=sta[1].get('setup_wns_ns'),
                       setup_tns_ns=sta[1].get('setup_tns_ns'),
                       hold_wns_ns=sta[1].get('hold_wns_ns'), hold_tns_ns=sta[1].get('hold_tns_ns')) if sta else None),
        functional_replay=replay,
        known_gaps=['OpenRAM 1.2.50 with the a2-verified recipe (route_supplies=False) emits vccd1/vssd1 abutment '
                    'pins without geometry and its supply router does not terminate on these arrays, so the SRAM '
                    'macro PDN grids are omitted (integration/student-mini/gpu_pdn_no_macro.tcl). The block/top '
                    'standard-cell and block-pin power grids, DRC, antenna and timing are unaffected; SRAM-internal '
                    'supply connectivity is not claimed by this rebuild.'],
    )
    checks = dict(
        all_blocks=len(blocks) == 4,
        block_wns_nonneg=all((b or {}).get('setup_wns_ns') is not None and b['setup_wns_ns'] >= 0 for b in out['blocks'].values()),
        block_drc_zero=all(b.get('drc') == 0 for b in out['blocks'].values()),
        block_antenna_zero=all(b.get('antenna_nets') == 0 and b.get('antenna_pins') == 0 for b in out['blocks'].values()),
        top_present=bool(out['top']), fullchip_present=bool(out['fullchip']),
        fullchip_closed=bool(out['fullchip']) and out['fullchip']['setup_wns_ns'] >= 0 and out['fullchip']['hold_wns_ns'] >= 0,
    )
    out['checks'] = checks
    out['status'] = ('GPU_PHYSICAL_RESIGNOFF_PASS' if all(checks[k] for k in checks if k != 'block_wns_nonneg')
                     and checks['block_wns_nonneg'] else 'HOLD')
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / 'gpu-physical-signoff.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(dict(status=out['status'], checks=checks,
                          blocks={n: (b.get('setup_wns_ns'), b.get('drc')) for n, b in out['blocks'].items()},
                          fullchip=out['fullchip']), indent=2))
    return 0 if out['status'].endswith('PASS') else 1


if __name__ == '__main__':
    raise SystemExit(main())
