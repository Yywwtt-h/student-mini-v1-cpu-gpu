#!/usr/bin/env python3
"""Run the four quadrant blocks sequentially through gpu_block_run.py.

usage: gpu_blocks_driver.py <blocks-dir> [suffix] [names...]
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
BLOCK_RUN = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/gpu_block_run.py')
NAMES = ('LL', 'LR', 'UL', 'UR')


def main():
    blocks = pathlib.Path(sys.argv[1]).resolve()
    suffix = sys.argv[2] if len(sys.argv) > 2 else ''
    want = sys.argv[3:] or list(NAMES)
    summary = json.loads((blocks / 'summary.json').read_text())
    out = []
    for q, name in enumerate(NAMES):
        if name not in want:
            continue
        config = blocks / f'q{q}_{name}/config.mk'
        entry = summary['blocks'][name]
        cmd = [sys.executable, str(BLOCK_RUN), str(config), f'q{q}_{name}', str(entry['macros']), suffix]
        print(json.dumps(dict(block=name, cells=entry['cells'], macros=entry['macros'])), flush=True)
        code = subprocess.call(cmd)
        out.append(dict(block=name, exit=code))
        print(json.dumps(dict(block=name, exit=code)), flush=True)
        if code:
            break
    print(json.dumps(dict(blocks=str(blocks), runs=out)), flush=True)
    return 0 if all(not r['exit'] for r in out) else 1


if __name__ == '__main__':
    raise SystemExit(main())
