#!/usr/bin/env python3
import json, sys, pathlib
for p in sys.argv[1:]:
    f = pathlib.Path(p)
    if not f.is_file():
        print(p, 'MISSING'); continue
    d = json.loads(f.read_text())
    print(p, '->', d.get('status'), '|', d.get('reason'))
