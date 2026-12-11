#!/usr/bin/env python3
import json, csv, pathlib
root = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/assets/data')
rows = list(csv.DictReader((root / 'summary/power_per_seed.csv').open()))
real = [r for r in rows if r.get('seed', '').isdigit()]
print('power csv rows:', len(rows), 'numeric-seed rows:', len(real),
      'platforms:', sorted({r['implementation'] for r in real}),
      'seeds:', sorted({int(r['seed']) for r in real}),
      'ops:', sorted({r['operator'] for r in real}))
print('non-numeric rows:', [r['seed'] for r in rows if not r.get('seed', '').isdigit()])
n = json.loads((root / 'nano/sessions.json').read_text())
print('nano keys:', list(n.keys()), 'gpu sessions:', len(n.get('gpu', {}).get('sessions', [])))
c = json.loads((root / 'candidates.json').read_text())
print('candidates:', len(c.get('candidates', [])), 'platforms:', sorted({x['platform'] for x in c['candidates']}),
      'statuses:', sorted({x['status'] for x in c['candidates']}), 'promote:', c.get('promote'))
gold = json.loads((root / 'golden/manifest.json').read_text())
print('golden manifest keys:', list(gold)[:8])
