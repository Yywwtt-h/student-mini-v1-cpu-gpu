#!/usr/bin/env python3
"""Run one GPU quadrant block through ORFS (route -> finish -> abstract) and record the stage.

The block config is the one written by prepare_student_mini_gpu_quadrants.py, with PDN_TCL pointed at
integration/student-mini/gpu_pdn_no_macro.tcl (see that file: the rebuilt OpenRAM 1.2.50 views carry
abutment power pins without geometry, so the platform macro grids cannot generate shapes).

Records DRC/antenna from the ORFS route/finish metrics and the post-route audits, the block's setup/hold
slack against its boundary budgets, and the abstract views.  Usage:
    gpu_block_run.py <block-config.mk> <key> <expected-macros> [variant-suffix]
"""
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
FLOW = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/flow')
OPENROAD = pathlib.Path('/home/ywt/.local/bin/openroad')
YOSYS = pathlib.Path('/home/ywt/tools/vortex-tools/yosys/bin/yosys')
PDN = ROOT / 'integration/student-mini/gpu_pdn_no_macro.tcl'
WORKROOT = ROOT / 'build/student-mini/gpu-block-physical'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def last_metric(path, key):
    values = re.findall(r'"' + re.escape(key) + r'"\s*:\s*([-+0-9.eE]+|null)', path.read_text())
    if not values or values[-1] == 'null':
        return None
    return float(values[-1])


def main():
    config = pathlib.Path(sys.argv[1]).resolve()
    key = sys.argv[2]
    expected = int(sys.argv[3])
    suffix = sys.argv[4] if len(sys.argv) > 4 else ''
    text = config.read_text()
    design = re.search(r'^export DESIGN_NAME = (\S+)$', text, re.M).group(1)
    text = re.sub(r'^export PDN_TCL = .*$', f'export PDN_TCL = {PDN}', text, flags=re.M)
    variant = f'student-mini-gpu-block-{key}{suffix}'
    work = WORKROOT / f'{key}{suffix}'
    work.mkdir(parents=True, exist_ok=True)
    run_config = work / 'config.mk'
    run_config.write_text(text + f'\nexport NUM_CORES = 2\n# Antenna repair runs afterwards as separate antenna_round.tcl processes.\nexport SKIP_ANTENNA_REPAIR_POST_DRT = 1\n')
    results = FLOW / 'results/sky130hd' / design / variant
    logs = FLOW / 'logs/sky130hd' / design / variant
    reports = FLOW / 'reports/sky130hd' / design / variant
    batch = os.environ.get('STUDENT_MINI_BLOCK_DRT_BATCH', '64')
    base = ['make', '-C', str(FLOW), f'DESIGN_CONFIG={run_config}', f'FLOW_VARIANT={variant}', 'NUM_CORES=2',
            f'OPENROAD_EXE={OPENROAD}', f'YOSYS_EXE={YOSYS}', f'COURSE_ROOT={ROOT}', 'GDS_FINAL_FILE=']
    result = dict(status='HOLD', platform='gpu-block', key=key, clock_period_ns=10, variant=variant,
                  result_directory=str(results), metrics_directory=str(logs), reports_directory=str(reports),
                  config=str(run_config), source_config=str(config), expected_macros=expected,
                  bindings={str(run_config): sha(run_config), str(PDN): sha(PDN), str(config): sha(config)},
                  physical_evidence_complete=False)
    started = time.monotonic()
    try:
        with (work / 'make.log').open('w') as log:
            code = subprocess.call(base + [str((results / '5_2_route.odb').relative_to(FLOW)), 'finish',
                                           'do-generate_abstract'], cwd=str(FLOW), stdout=log,
                                    stderr=subprocess.STDOUT, env={**os.environ, 'STUDENT_MINI_DRT_BATCH_SIZE': batch})
        result['make_exit_code'] = code
        if code:
            raise RuntimeError(f'ORFS block flow exited {code}; see {work / "make.log"}')
        detailed = json.loads((logs / '5_2_route.json').read_text())
        finish = json.loads((logs / '6_report.json').read_text())
        drc = detailed.get('detailedroute__route__drc_errors')
        setup = last_metric(logs / '6_report.json', 'finish__timing__setup__ws')
        hold = last_metric(logs / '6_report.json', 'finish__timing__hold__ws')
        audit = work / 'audit.log'
        with audit.open('w') as log:
            subprocess.call([str(OPENROAD), '-exit', str(ROOT / 'integration/student-mini/audit_platform_route.tcl')],
                            env={'STUDENT_MINI_ROUTE_ODB': str(results / '6_final.odb'), 'PATH': '/usr/bin:/bin'},
                            stdout=log, stderr=subprocess.STDOUT)
        text_audit = audit.read_text(errors='replace')
        summary = re.findall(r'^PLATFORM_AUDIT_MACROS macros=(\d+) supply_ok=(\d+) supply_bad=(\d+) signals=(\d+) '
                             r'unrouted=(\d+)$', text_audit, re.M)
        antenna = re.findall(r'^PLATFORM_AUDIT_ANTENNA nets=(\d+)$', text_audit, re.M)
        pins = re.findall(r'ANT-0001\] Found (\d+) pin violations', text_audit)
        pdn = dict(re.findall(r'^PLATFORM_AUDIT_PDN net=(\w+) status=(\w+)', text_audit, re.M))
        pins_log = work / 'audit-pins.log'
        with pins_log.open('w') as log:
            subprocess.call([str(OPENROAD), '-python', '-exit', '-no_splash',
                             str(ROOT / 'integration/student-mini/audit_macro_pins.py')],
                            env={'STUDENT_MINI_ROUTE_ODB': str(results / '6_final.odb'), 'PATH': '/usr/bin:/bin'},
                            stdout=log, stderr=subprocess.STDOUT)
        pin_summary = re.findall(r'^PLATFORM_AUDIT_PINS reached=(\d+) not_reached=(\d+) floating=(\d+)$',
                                 pins_log.read_text(errors='replace'), re.M)
        macros, supply_ok, supply_bad, signals, unrouted = map(int, summary[0]) if summary else (-1,) * 5
        reached, no_access, floating = map(int, pin_summary[0]) if pin_summary else (-1, -1, -1)
        antenna_nets = int(antenna[0]) if antenna else None
        antenna_pins = int(pins[-1]) if pins else None
        if type(drc) is not int or drc != 0:
            raise ValueError(f'route DRC not zero: {drc}')
        if antenna_nets != 0 or antenna_pins != 0:
            raise ValueError(f'antenna violations: nets={antenna_nets} pins={antenna_pins}')
        if no_access or unrouted or floating:
            raise ValueError(f'macro pin access: not_reached={no_access} unrouted={unrouted} floating={floating}')
        lef, lib = results / f'{design}.lef', results / f'{design}_typ.lib'
        result.update(
            status='PLATFORM_PHYSICAL_ROUTE_STAGE_PASS' if macros == expected else 'HOLD',
            max_routing_layer='met4',
            route_metrics=dict(clock_period_ns=10, drc=0, antenna_nets=0, antenna_pins=0,
                               budget_setup_ws_ns=setup, budget_hold_ws_ns=hold,
                               timing_signoff='full-chip STA of the assembled GPU'),
            macro_audit=dict(macros=macros, expected=expected, supply_pins_connected=supply_ok,
                             supply_pins_bad=supply_bad, connected_signal_pins=signals,
                             pins_reached_by_route=reached, pins_without_access=no_access,
                             unrouted_pins=unrouted, floating_output_pins=floating, power_grid=pdn),
            abstract={'lef': str(lef), 'lib': str(lib)} if lef.is_file() and lib.is_file() else None,
            known_gaps=['OpenRAM 1.2.50 views have abutment power pins without geometry; macro PDN grids are '
                        'omitted and the macro supply iterms are only globally connected (see '
                        'integration/student-mini/gpu_pdn_no_macro.tcl).'],
            artifacts={str(p): sha(p) for p in [results / '6_final.v', results / '6_final.spef',
                                                results / '6_final.sdc', lef, lib] if p.is_file()},
            elapsed_seconds=time.monotonic() - started)
        if macros != expected:
            raise ValueError(f'macro count {macros} != expected {expected}')
    except Exception as error:
        result['reason'] = f'{type(error).__name__}: {error}'
    (work / 'completion.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(key=key, work=str(work), status=result['status'], reason=result.get('reason'),
                          drc=result.get('route_metrics', {}).get('drc'),
                          setup=result.get('route_metrics', {}).get('budget_setup_ws_ns'),
                          hold=result.get('route_metrics', {}).get('budget_hold_ws_ns'))))
    return 0 if result['status'].endswith('STAGE_PASS') else 1


if __name__ == '__main__':
    raise SystemExit(main())
