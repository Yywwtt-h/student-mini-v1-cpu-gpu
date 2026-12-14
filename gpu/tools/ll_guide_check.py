#!/usr/bin/env python3
import re
import sys

guide = '/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL/route.guide'
# slice5 footprint (dbu): x 18760..722550, y 444240..812480
BX = (18760, 444240, 722550, 812480)

def overlaps(x1, y1, x2, y2):
    return x1 < BX[2] and BX[0] < x2 and y1 < BX[3] and BX[1] < y2

targets = ['mem_req_data_o\\[147\\]', 'macro_rdata\\[29\\]', 'net42771', 'macro_rdata\\[22\\]', 'net42785']
cur = None
in_body = False
hits = {}
cnt = 0
for line in open(guide, errors='replace'):
    s = line.strip()
    if s == '(':
        in_body = True
        continue
    if s == ')':
        in_body = False
        cur = None
        continue
    if not in_body:
        cur = s
        continue
    if cur and any(t in cur for t in targets):
        m = re.match(r'(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\w+)', s)
        if m:
            x1, y1, x2, y2, lay = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5)
            if overlaps(x1, y1, x2, y2):
                cnt += 1
                hits.setdefault(cur[-40:], []).append((lay, x1, y1, x2, y2))
print('guide segments through slice5:', cnt)
for net, segs in list(hits.items())[:8]:
    print(' NET', net)
    for s in segs[:5]:
        print('   ', s)
