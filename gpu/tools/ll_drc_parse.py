#!/usr/bin/env python3
import re
import sys
from collections import Counter

path = '/home/ywt/src/orfs-clean-aabf2a/flow/reports/sky130hd/vortex_physical_top_q0/student-mini-gpu-block-q0_LL/5_route_drc.rpt'
text = open(path, errors='replace').read()
blocks = text.split('violation type:')
nets = Counter()
insts = Counter()
layers = Counter()
for b in blocks[1:]:
    m = re.findall(r'net:(\S+?)\s', b)
    if m:
        nets[m[0]] += 1
    m = re.findall(r'inst:(\S+?)\s', b)
    if m:
        insts[m[0].split('.')[-1]] += 1
    m = re.search(r'on Layer (\w+)', b)
    if m:
        layers[m.group(1)] += 1
print('violations', len(blocks) - 1)
print('layers', dict(layers))
print('distinct nets', len(nets))
for n, c in nets.most_common(12):
    print('  net', c, n[-70:])
print('distinct insts', len(insts))
for n, c in insts.most_common(8):
    print('  inst', c, n[-60:])
