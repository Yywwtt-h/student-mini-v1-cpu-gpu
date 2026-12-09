#!/usr/bin/env python3
import json, sys, pathlib
for p in sys.argv[1:]:
    d = json.loads(pathlib.Path(p).read_text())
    print(p)
    for k, v in d.items():
        s = json.dumps(v) if isinstance(v, (dict, list)) else str(v)
        print(f'  {k} = {s[:200]}')
