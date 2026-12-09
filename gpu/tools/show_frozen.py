#!/usr/bin/env python3
import json, pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/package/data/records/gpu.jsonl')
r = json.loads(p.open().readline())
print(json.dumps(r, indent=1)[:3000])
