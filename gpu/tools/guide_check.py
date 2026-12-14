#!/usr/bin/env python3
import re
import sys

guide = '/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/route.guide'
needle = 'macro_rdata\\[0\\]'
# slice5 footprint (um) -> guide file units are dbu (1000/um)
box = (18760, 444240, 722550, 812480)

def inside(x, y):
    return box[0] <= x <= box[2] and box[1] <= y <= box[3]

cur = None
count = 0
with open(guide, errors='replace') as f:
    for line in f:
        if not line.startswith((' ', '\t')) and '(' not in line:
            cur = line.strip()
            continue
        if cur and 'g_data_slice\\[0\\]' in cur and needle in cur:
            m = re.match(r'\s*(\w+)\s+\(\s*(\d+)\s+(\d+)\s*\)\s+\(\s*(\d+)\s+(\d+)\s*\)', line)
            if m:
                lay, x1, y1, x2, y2 = m.group(1), *map(int, m.groups()[1:])
                if inside(x1, y1) or inside(x2, y2):
                    print('GUIDE THROUGH MACRO:', cur[-60:], lay, x1, y1, x2, y2)
                    count += 1
print('through-macro guide segments for this net:', count)
