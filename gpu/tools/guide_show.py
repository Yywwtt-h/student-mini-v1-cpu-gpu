#!/usr/bin/env python3
guide = '/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/route.guide'
lines = open(guide, errors='replace').read().splitlines()
idx = None
for i, l in enumerate(lines):
    if 'g_data_slice\\[0\\]' in l and 'macro_rdata\\[0\\]' in l:
        idx = i
        print('NETLINE', i, l[:200])
        break
if idx is not None:
    for l in lines[idx:idx+25]:
        print(repr(l))
