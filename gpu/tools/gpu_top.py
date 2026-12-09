#!/usr/bin/env python3
"""Assemble the hierarchical GPU top from the four passing block runs and route it.

usage: gpu_top.py <blocks-dir> <partition-completion.json>
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
RUNNER = ROOT / 'scripts/run_student_mini_platform_physical.py'
TOP = ROOT / 'build/student-mini/gpu-top-v1'
NAMES = ('LL', 'LR', 'UL', 'UR')


def main():
    blocks = pathlib.Path(sys.argv[1]).resolve()
    parent = pathlib.Path(sys.argv[2]).resolve()
    runs = {}
    for d in (ROOT / 'build/student-mini/platform-physical').iterdir():
        done_file = d / 'completion.json'
        if not done_file.is_file():
            continue
        done = json.loads(done_file.read_text())
        if done.get('platform') != 'gpu-block' or done.get('status') != 'PLATFORM_PHYSICAL_ROUTE_STAGE_PASS':
            continue
        for q, name in enumerate(NAMES):
            marker = f'/q{q}_{name}/config.mk'
            if any(marker in key for key in done.get('bindings', {})):
                runs[name] = str(done_file)
    missing = [n for n in NAMES if n not in runs]
    if missing:
        raise SystemExit(f'no passing block run for {missing}')
    cmd = [sys.executable, str(ROOT / 'scripts/prepare_student_mini_gpu_top.py'),
           '--blocks', str(blocks), '--block-runs', *[runs[n] for n in NAMES], '--out', str(TOP)]
    print(json.dumps(dict(block_runs=runs)), flush=True)
    code = subprocess.call(cmd, cwd=str(ROOT))
    if code:
        raise SystemExit(f'prepare top failed ({code})')
    run = [sys.executable, str(RUNNER), '--platform', 'gpu', '--config', str(TOP / 'config.mk'),
           '--parent', str(parent), '--expected-macros', '4', '--timeout', '21600']
    print(json.dumps(dict(command=run)), flush=True)
    return subprocess.call(run, cwd=str(ROOT))


if __name__ == '__main__':
    raise SystemExit(main())
