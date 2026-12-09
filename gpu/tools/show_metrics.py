#!/usr/bin/env python3
import json, pathlib, sys
d = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/flow/logs/sky130hd/vortex_physical_top/gpu-flat-fault')
for name in sys.argv[1:] or ['1_synth.json']:
    p = d / name
    if not p.is_file():
        print(name, 'MISSING'); continue
    data = json.loads(p.read_text())
    flat = {k: v for k, v in data.items() if not isinstance(v, (list, dict))}
    print('==', name)
    for k in sorted(flat):
        print(f'  {k} = {flat[k]}')
