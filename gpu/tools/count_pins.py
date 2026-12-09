#!/usr/bin/env python3
"""Count per-block pin candidates from a partition's nets.tsv/ports.tsv (mirrors prepare_quadrants)."""
import sys
import pathlib
from collections import defaultdict

part = pathlib.Path(sys.argv[1])
die = 7400.0
c = die / 2
boxes = {0: (15.64, 15.64, 3650.0, 3650.0), 1: (3750.0, 15.64, 7384.36, 3650.0),
         2: (15.64, 3750.0, 3650.0, 7384.36), 3: (3750.0, 3750.0, 7384.36, 7384.36)}
NAMES = ('LL', 'LR', 'UL', 'UR')

nets = {}
for line in (part / 'nets.tsv').read_text().splitlines():
    f = line.split('\t')
    parts = {}
    for item in f[5:]:
        q, n, x, y = item.split(':')
        parts[int(q)] = (int(n), float(x), float(y))
    nets[f[0].replace('\\', '')] = dict(driver=int(f[1]), arrival=float(f[2]), slack=float(f[3]),
                                        chip_ports=int(f[4]), parts=parts)
chip = {}
for line in (part / 'ports.tsv').read_text().splitlines():
    name, io, a, b, cc, dd = line.split('\t')
    chip[name.replace('\\', '')] = (io, (float(a) + float(cc)) / 2, (float(b) + float(dd)) / 2)

macros = [line.split('\t') for line in (part / 'macros.tsv').read_text().splitlines()]
for q in range(4):
    mine = [m for m in macros if int(m[2]) == q]
    vert = horz = outer = 0
    for net, info in nets.items():
        if q not in info['parts']:
            continue
        own = info['parts'][q]
        others = [v for k, v in info['parts'].items() if k != q]
        ox = sum(v[1] for v in others) / max(len(others), 1)
        oy = sum(v[2] for v in others) / max(len(others), 1)
        cross_x = any((k % 2) != (q % 2) for k in info['parts'] if k != q)
        cross_y = any((k // 2) != (q // 2) for k in info['parts'] if k != q)
        if cross_x and (not cross_y or abs(c - own[1]) <= abs(c - own[2])):
            vert += 1
        else:
            horz += 1
    for bit, (io, x, y) in chip.items():
        if boxes[q][0] - 40 <= x <= boxes[q][2] + 40 and boxes[q][1] - 40 <= y <= boxes[q][3] + 40:
            outer += 1
    print(f'{NAMES[q]} vert={vert} horz={horz} outer={outer} macros={len(mine)} cells(nets)')
