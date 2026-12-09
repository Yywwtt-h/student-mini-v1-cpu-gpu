#!/usr/bin/env python3
import json, pathlib
F = pathlib.Path('/home/ywt/gpu-resignoff/package/data/records/gpu.jsonl')
lines = F.read_text().splitlines()
r = json.loads(lines[290])
print(json.dumps({k: r.get(k) for k in ('ordinal','case','seed','golden','observation','comparison')}, indent=1)[:4000])
print('=== ours')
W = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/a6d5f5e39013789d2b4230ca7c9b2873175be104eede3fe3b9c761a38994fe26/runs/0290-c0/record.json')
o = json.loads(W.read_text())
print(json.dumps(o, indent=1)[:2500])
