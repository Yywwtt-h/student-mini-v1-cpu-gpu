#!/usr/bin/env python3
"""Run bounded antenna-repair rounds on a routed GPU block, one antenna_round.tcl process each.

usage: gpu_antenna_rounds.py <block-key> [rounds-per-call]
The block key selects results/logs under flow/results/sky130hd/<design>/student-mini-gpu-block-<key>.
Each round loads 5_2_route.odb, repairs antennas, re-routes incrementally and writes the database
back; rounds stop when check_antennas reports zero.  A round that fails (DRC report missing,
or no progress) is retried once with -diode_only then -jumper_only.
"""
import json
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
FLOW = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/flow')
OPENROAD = pathlib.Path('/home/ywt/.local/bin/openroad')
TCL = ROOT / 'integration/student-mini/antenna_round.tcl'


def main():
    key = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    # optional explicit first mode (e.g. "upsize" for a residual gate-pin side-area violation that
    # diodes/jumpers cannot reach); the rest stay as fallbacks when the process itself fails
    first = sys.argv[3] if len(sys.argv) > 3 else ''
    modes = [first] + [m for m in ('', 'upsize', 'diode', 'jumper') if m != first]
    design = {'q0_LL': 'vortex_physical_top_q0', 'q1_LR': 'vortex_physical_top_q1',
              'q2_UL': 'vortex_physical_top_q2', 'q3_UR': 'vortex_physical_top_q3'}[key]
    results = FLOW / 'results/sky130hd' / design / f'student-mini-gpu-block-{key}'
    logs = FLOW / 'logs/sky130hd' / design / f'student-mini-gpu-block-{key}'
    odb = results / '5_2_route.odb'
    if not odb.is_file():
        raise SystemExit(f'missing {odb}')
    work = ROOT / f'build/student-mini/gpu-block-physical/{key}'
    work.mkdir(parents=True, exist_ok=True)
    state_path = work / 'antenna.json'
    state = json.loads(state_path.read_text()) if state_path.is_file() else {'rounds': []}
    for r in range(limit):
        n = len(state['rounds']) + 1
        drc = work / f'antenna{n}.drc'
        ant = work / f'antenna{n}.ant'
        out = work / f'antenna{n}.odb'
        code = None
        for mode in modes:
            env = dict(os.environ, PATH='/usr/bin:/bin',
                       STUDENT_MINI_ODB=str(odb), STUDENT_MINI_OUT=str(out),
                       STUDENT_MINI_DRC=str(drc), STUDENT_MINI_ANT=str(ant),
                       STUDENT_MINI_MAX_LAYER='met4')
            if mode:
                env['STUDENT_MINI_ANTENNA_MODE'] = mode
            log = work / f'antenna{n}{("-" + mode) if mode else ""}.log'
            with log.open('w') as f:
                code = subprocess.call([str(OPENROAD), '-exit', '-no_splash', str(TCL)], env=env,
                                       stdout=f, stderr=subprocess.STDOUT)
            text = log.read_text(errors='replace')
            before = re.findall(r'STUDENT_MINI_ANTENNA_BEFORE (\d+)', text)
            after = re.findall(r'STUDENT_MINI_ANTENNA_AFTER (\d+)', text)
            if code == 0 and out.is_file() and 'STUDENT_MINI_ANTENNA_ROUND_COMPLETE' in text:
                state['rounds'].append(dict(round=n, mode=mode or 'default',
                                            antenna_before=int(before[-1]) if before else None,
                                            antenna_after=int(after[-1]) if after else None,
                                            drc=drc.name if drc.is_file() else None,
                                            log=log.name))
                state_path.write_text(json.dumps(state, indent=2) + '\n')
                out.replace(odb)
                print(json.dumps(state['rounds'][-1]))
                if after and int(after[-1]) == 0:
                    print('ANTENNA_ZERO')
                    return 0
                break
            print(f'round {n} mode={mode or "default"} failed (exit {code}); retrying')
            if out.exists():
                out.unlink()
        else:
            print(f'round {n}: all modes failed')
            return 1
    print('ANTENNA_ROUNDS_LIMIT_REACHED')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
