#!/usr/bin/env python3
import json, pathlib
W = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/a6d5f5e39013789d2b4230ca7c9b2873175be104eede3fe3b9c761a38994fe26/runs')
for c in ('0000-c0','0000-c4','0000-c7'):
    d = json.loads((W/c/'record.json').read_text())
    print(c, {k: d.get(k) for k in ('complete','instructions','cycles','dcache_requests','memory','device_fault','output')})
print('=== frozen')
p = pathlib.Path('/home/ywt/gpu-resignoff/package/data/records/gpu.jsonl')
for i, line in enumerate(p.open()):
    r = json.loads(line)
    if i < 3:
        print({k: r.get(k) for k in ('ordinal','operator','case','seed','status','cycles','instructions','dcache_requests','memory')})
