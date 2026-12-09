#!/usr/bin/env python3
import re, pathlib, collections
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-placement-7400.tcl')
text = p.read_text()
rows = []
for b in text.split('place_macro'):
    m = re.search(r'-macro_name \{([^}]*)\}', b)
    l = re.search(r'-location \{([-\d.]+) ([-\d.]+)\}', b)
    if not m or not l:
        continue
    parts = m.group(1).split('.')
    name = parts[-2][2:]          # g_vortex_sp_... -> vortex_sp_...
    rows.append((name, float(l.group(1)), float(l.group(2))))
cnt = collections.Counter(n for n, x, y in rows)
print('instances', len(rows))
def lef_size(name):
    t = (pathlib.Path('/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked') / name / (name + '.lef')).read_text()
    g = re.search(r'SIZE\s+([\d.]+)\s+BY\s+([\d.]+)', t)
    return float(g.group(1)), float(g.group(2))
sizes = {n: lef_size(n) for n in cnt}
area = 0.0
for n, c in sorted(cnt.items()):
    w, h = sizes[n]
    area += c * w * h
    print(f'{n:28s} x{c:2d}  {w:8.2f} x {h:8.2f}')
print('macro area mm2', area / 1e6)
for q in range(4):
    sel = [(n, x, y) for n, x, y in rows if (x >= 3700) + 2 * (y >= 3700) == q]
    a = sum(sizes[n][0] * sizes[n][1] for n, _, _ in sel)
    print('quadrant', q, 'macros', len(sel), 'area mm2', round(a / 1e6, 3))
    cc = collections.Counter(n for n, _, _ in sel)
    print('   ', dict(cc))
