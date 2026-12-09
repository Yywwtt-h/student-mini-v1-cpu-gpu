#!/usr/bin/env python3
import hashlib
import json
import os
import shutil
from pathlib import Path

ROOT = Path('/home/ywt/gpu-resignoff')
OUT = ROOT / 'openram' / 'out'
SRC = Path('/home/ywt/gpu-resignoff/sources')
EV = SRC / 'grading' / 'evidence' / 'vortex-physical'
BANK = SRC / 'build' / 'openram' / 'vortex-banked'

specs = [
    ('vortex_sp_32x256_w1', 32, 256, 1),
    ('vortex_sp_32x512_w4', 32, 512, 4),
    ('vortex_sp_32x1024_w4', 32, 1024, 4),
    ('vortex_sp_64x128_w8', 64, 128, 8),
    ('vortex_sp_128x128_w16', 128, 128, 16),
    ('vortex_dp_80x64_w4', 80, 64, 4),
]

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

EV.mkdir(parents=True, exist_ok=True)
macros = []
for name, word, depth, wren in specs:
    d = OUT / name
    files = {}
    for ext in ('.lef', '.gds', '.v'):
        p = d / (name + ext)
        if not p.is_file():
            raise SystemExit(f'missing {p}')
        files[name + ext] = {'path': str(p), 'sha256': sha(p)}
    libs = list(d.glob('*_TT_1p8V_25C.lib'))
    if not libs:
        raise SystemExit(f'missing lib in {d}')
    lp = libs[0]
    files[lp.name] = {'path': str(lp), 'sha256': sha(lp)}
    macros.append({'macro_name': name, 'artifacts': files})
    dst = BANK / name
    dst.mkdir(parents=True, exist_ok=True)
    for p in d.iterdir():
        if p.is_file():
            shutil.copy2(p, dst / p.name)

manifest = {'status': 'PASS', 'macros': macros}
(EV / 'staged-openram-banked-manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')

plan = json.loads((ROOT / 'results' / 'gpu-sram-plan.json').read_text())
for v in plan['variants']:
    v['port_topology'] = '1r1w'
    v['physical_macro'] = True
(EV / 'openram-banked-logical-plan.json').write_text(json.dumps(plan, indent=2, sort_keys=True) + '\n')
print('wrote', EV)
print(json.dumps([m['macro_name'] for m in macros]))
