#!/usr/bin/env python3
import json, pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition/a56e4ac60564c6d727d729a45632511fa6f87a7c655abf880f67f55440c08cd5/completion.json')
d = json.loads(p.read_text())
print('status', d.get('status'), 'cut_nets', d.get('cut_nets'), 'knobs', d.get('knobs'), 'split', d.get('split'))
