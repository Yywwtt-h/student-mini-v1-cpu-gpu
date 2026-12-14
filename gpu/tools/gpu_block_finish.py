#!/usr/bin/env python3
"""Re-run fill/finish/abstract after antenna rounds updated 5_2_route.odb.

gpu_block_run.py rewrites config.mk on every call, which makes every earlier stage look stale and
re-runs the whole flow.  Here we invoke make with the *existing* config (not rewritten), so only
5_3_fillcell, 5_route, 6_1_fill, 6_report and the abstract regenerate from the accepted route.

usage: gpu_block_finish.py <key>
"""
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
FLOW = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/flow')
OPENROAD = pathlib.Path('/home/ywt/.local/bin/openroad')
YOSYS = pathlib.Path('/home/ywt/tools/vortex-tools/yosys/bin/yosys')
DESIGN = {'q0_LL': 'vortex_physical_top_q0', 'q1_LR': 'vortex_physical_top_q1',
          'q2_UL': 'vortex_physical_top_q2', 'q3_UR': 'vortex_physical_top_q3'}


def main():
    key = sys.argv[1]
    design = DESIGN[key]
    work = ROOT / 'build/student-mini/gpu-block-physical' / key
    config = work / 'config.mk'
    variant = f'student-mini-gpu-block-{key}'
    results = FLOW / 'results/sky130hd' / design / variant
    if not (results / '5_2_route.odb').is_file():
        raise SystemExit(f'missing {results / "5_2_route.odb"}')
    batch = os.environ.get('STUDENT_MINI_BLOCK_DRT_BATCH', '32')
    cmd = ['make', '-C', str(FLOW), f'DESIGN_CONFIG={config}', f'FLOW_VARIANT={variant}', 'NUM_CORES=2',
           f'OPENROAD_EXE={OPENROAD}', f'YOSYS_EXE={YOSYS}', f'COURSE_ROOT={ROOT}', 'GDS_FINAL_FILE=',
           str((results / '5_2_route.odb').relative_to(FLOW)), 'finish', 'do-generate_abstract']
    print(' '.join(cmd), flush=True)
    with (work / 'finish.log').open('w') as log:
        code = subprocess.call(cmd, cwd=str(FLOW), stdout=log, stderr=subprocess.STDOUT,
                               env={**os.environ, 'STUDENT_MINI_DRT_BATCH_SIZE': batch})
    print('finish exit', code, flush=True)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
