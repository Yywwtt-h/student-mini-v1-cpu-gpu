#!/usr/bin/env python3
import re

guide = '/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/route.guide'
# slice5 footprint in dbu
BX = (18760, 444240, 722550, 812480)

def overlaps(x1, y1, x2, y2):
    return x1 < BX[2] and BX[0] < x2 and y1 < BX[3] and BX[1] < y2

targets = ['macro_rdata\\[%d\\]' % i for i in (0, 3, 8, 11, 14, 38)] + ['net69464']

cur = None
in_body = False
hits = {}
count = 0
with open(guide, errors='replace') as f:
    for line in f:
        s = line.strip()
        if s == '(':
            in_body = True
            continue
        if s == ')':
            in_body = False
            cur = None
            continue
        if not in_body:
            # header line (net name); only consider nets in g_banks[1]
            cur = s
            continue
        if cur and any(t in cur for t in targets) and 'g_banks\\[1\\]' in cur:
            m = re.match(r'(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\w+)', s)
            if m:
                x1, y1, x2, y2, lay = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5)
                if overlaps(x1, y1, x2, y2):
                    count += 1
                    hits.setdefault(cur, []).append((lay, x1, y1, x2, y2))
print('through-macro guide segments:', count)
for net, segs in list(hits.items())[:10]:
    print(' NET', net[-40:])
    for seg in segs[:4]:
        print('   ', seg)
