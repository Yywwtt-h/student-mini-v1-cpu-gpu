#!/usr/bin/env python3
import json, pathlib
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/assets/physical/partition/completion.json')
d = json.loads(p.read_text())
for k, v in d.items():
    if isinstance(v, (dict, list)):
        s = json.dumps(v)
        print(f'{k} = {s[:600]}')
    else:
        print(f'{k} = {v}')
