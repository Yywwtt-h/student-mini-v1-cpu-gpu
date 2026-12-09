#!/usr/bin/env python3
"""Run the four quadrant blocks of the hierarchical GPU through the ORFS platform runner.

usage: gpu_run_blocks.py <blocks-dir> <partition-completion.json> [names...]
Each block runs sequentially (one ORFS run at a time; detailed routing peaks near 6 GB).
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
RUNNER = ROOT / 'scripts/run_student_mini_platform_physical.py'
NAMES = ('LL', 'LR', 'UL', 'UR')


def main():
    blocks = pathlib.Path(sys.argv[1]).resolve()
    parent = pathlib.Path(sys.argv[2]).resolve()
    want = sys.argv[3:] or list(NAMES)
    summary = json.loads((blocks / 'summary.json').read_text())
    done = []
    for q, name in enumerate(NAMES):
        if name not in want:
            continue
        config = blocks / f'q{q}_{name}/config.mk'
        macros = summary['blocks'][name]['macros']
        cells = summary['blocks'][name]['cells']
        cmd = [sys.executable, str(RUNNER), '--platform', 'gpu-block', '--abstract',
               '--config', str(config), '--parent', str(parent),
               '--expected-macros', str(macros), '--timeout', '21600', '--antenna-rounds', '8']
        print(json.dumps(dict(block=name, cells=cells, macros=macros, command=cmd)), flush=True)
        code = subprocess.call(cmd, cwd=str(ROOT))
        print(json.dumps(dict(block=name, exit=code)), flush=True)
        done.append(dict(block=name, exit=code))
        if code:
            break
    print(json.dumps(dict(blocks=str(blocks), runs=done)), flush=True)
    return 0 if all(not d['exit'] for d in done) else 1


if __name__ == '__main__':
    raise SystemExit(main())
