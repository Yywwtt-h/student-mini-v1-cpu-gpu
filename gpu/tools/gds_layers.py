#!/usr/bin/env python3
"""Dump per-layer shape counts/bboxes of an OpenRAM GDS macro."""
import sys
import gdstk
import collections

path = sys.argv[1]
lib = gdstk.read_gds(path)
cells = lib.top_level()
print('cells', [c.name for c in cells])
c = cells[0]
print('bbox', c.bounding_box())
stats = collections.defaultdict(lambda: [0, [1e9, 1e9, -1e9, -1e9]])
for poly in c.polygons:
    key = (poly.layer, poly.datatype)
    bb = poly.bounding_box()
    s = stats[key]
    s[0] += 1
    s[1][0] = min(s[1][0], bb[0][0]); s[1][1] = min(s[1][1], bb[0][1])
    s[1][2] = max(s[1][2], bb[1][0]); s[1][3] = max(s[1][3], bb[1][1])
labels = [(t.text, t.layer, t.origin) for t in c.labels]
print('labels', labels[:10])
for k in sorted(stats):
    print(k, stats[k][0], [round(v, 2) for v in stats[k][1]])
