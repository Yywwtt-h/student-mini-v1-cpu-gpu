#!/usr/bin/env python3
import json
d = json.load(open('/home/ywt/gpu-resignoff/results/gpu-rtl-recheck.json'))
print(json.dumps(d['failures'][:10], indent=1))
print('rows with status FAIL:', sum(r['status']=='FAIL' for r in d['rows']))
for r in d['rows']:
    if r['status'] == 'FAIL':
        print(r['ordinal'], r['cycles'], r['frozen_cycles'], r['dcache_requests'], r['memory'])
