#!/usr/bin/env python3
"""Collect sample P3 ablation records into results/ablations.json."""
import json
from pathlib import Path

S = Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl')
BASE = S / 'e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73'
WORKS = {
    'baseline': BASE,
    'final_v3': S / '2fa05385cd11e2b85100b7e749990271620acc34ffaae28e01055c301fa6a191',
    'no_q5_pow2': S / '5d3b9a3f8a58cf32a12868b588c827c913233bbe8bb73dfae0614a08ac539040',
    'no_q22_pow2': S / 'eb3465efbc0e9522c6d776a9996941ea80c5a97ceb31aca4e77d38c4a8d8ac7e',
    'no_both_pow2': S / '7ae5b03f99ff47e97b54e1bd91b3e1d457658ce77bdfd76a9ce8298b873ea185',
    'alt_dot_only': S / '1cd2a471192c89961d1f9c0c9efa03fe67845e68ae8e572c679e71d37d9e63bc',
    'alt_fast_numeric_packed': S / '65db139e957328fc3c683a34381b09e5f4242d9c7ec0942d8fa64459d3447969',
    'alt_fast_numeric_only': S / 'fb508931d4efc63d3e387767c20cab2d9b06fa72fa65013ca89ddc020b8d2748',
}
ORDINALS = [660, 670, 820, 840]
base = {}
for o in ORDINALS:
    base[o] = json.loads((BASE / 'runs' / f'{o:04d}-c0' / 'record.json').read_text())
out = {}
for name, work in WORKS.items():
    rows = {}
    for o in ORDINALS:
        p = work / 'runs' / f'{o:04d}-c0' / 'record.json'
        if not p.is_file():
            continue
        j = json.loads(p.read_text())
        rows[str(o)] = dict(cycles=j.get('cycles'), instructions=j.get('instructions'),
                            output_matches_baseline=j.get('output') == base[o].get('output'))
    out[name] = dict(work=str(work), samples=rows)
path = Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/optimizations/p3-gpu-fast-numeric/results/ablations.json')
path.write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps({k: {o: v['cycles'] for o, v in x['samples'].items()} for k, x in out.items()}, indent=2))
