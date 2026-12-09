#!/usr/bin/env python3
import json, pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/package/SPEC.json')
d = json.loads(p.read_text())
def walk(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            walk(v, path + '/' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + f'[{i}]')
    else:
        s = str(o)
        if any(t in (path + ' ' + s).lower() for t in ('gpu', 'vortex', 'physical', 'wns', 'antenna', 'drc')):
            print(path, '=', s[:400])
walk(d)
