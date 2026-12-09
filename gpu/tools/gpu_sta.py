#!/usr/bin/env python3
"""Full-chip sign-off STA over the assembled hierarchical GPU (top + four routed blocks)."""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
STA = ROOT / 'scripts/run_student_mini_gpu_fullchip_sta.py'
NAMES = ('LL', 'LR', 'UL', 'UR')


def main():
    top = None
    for d in (ROOT / 'build/student-mini/platform-physical').iterdir():
        f = d / 'completion.json'
        if not f.is_file():
            continue
        done = json.loads(f.read_text())
        if done.get('platform') == 'gpu' and done.get('status') == 'PLATFORM_PHYSICAL_ROUTE_STAGE_PASS':
            top = str(f)
    if not top:
        raise SystemExit('no passing top-level run')
    runs = {}
    for d in (ROOT / 'build/student-mini/platform-physical').iterdir():
        f = d / 'completion.json'
        if not f.is_file():
            continue
        done = json.loads(f.read_text())
        if done.get('platform') != 'gpu-block' or done.get('status') != 'PLATFORM_PHYSICAL_ROUTE_STAGE_PASS':
            continue
        for q, name in enumerate(NAMES):
            if any(f'/q{q}_{name}/config.mk' in key for key in done.get('bindings', {})):
                runs[name] = str(f)
    libs = sorted((ROOT / 'build/openram/vortex-banked').glob('*/*_TT_1p8V_25C.lib'))
    cmd = [sys.executable, str(STA), '--top', top, '--blocks', *[runs[n] for n in NAMES],
           '--sram-libs', *[str(p) for p in libs]]
    print(json.dumps(dict(top=top, blocks=runs, command=cmd)), flush=True)
    return subprocess.call(cmd, cwd=str(ROOT))


if __name__ == '__main__':
    raise SystemExit(main())
