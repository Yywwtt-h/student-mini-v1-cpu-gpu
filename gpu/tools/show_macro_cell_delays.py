#!/usr/bin/env python3
import re, pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8_TT_1p8V_25C.lib')
s = p.read_text()
for m in re.finditer(r'timing\(\)\s*\{(.*?)\n\s{4}\}', s, re.S):
    b = m.group(1)
    rel = re.search(r'related_pin\s*:\s*"([^"]+)"', b)
    typ = re.search(r'timing_type\s*:\s*"([^"]+)"', b)
    if typ and typ.group(1) in ('cell_rise', 'cell_fall', 'rise_transition', 'fall_transition'):
        vals = [float(x) for d in re.findall(r'values\s*\(\s*"([^"]+)"', b) for x in d.replace('\\', ' ').replace(',', ' ').split()]
        if vals:
            print(rel.group(1) if rel else '?', typ.group(1), 'n=', len(vals), 'max=%.3f' % max(vals))
