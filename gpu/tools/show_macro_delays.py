#!/usr/bin/env python3
import re, pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8_TT_1p8V_25C.lib')
s = p.read_text()
# print timing arcs related pins and a few delay values
blocks = re.findall(r'timing\(\)\s*\{(.*?)\n\s*\}', s, re.S)
print('timing blocks:', len(blocks))
for b in blocks[:8]:
    rel = re.search(r'related_pin\s*:\s*"([^"]+)"', b)
    tt = re.search(r'timing_type\s*:\s*"([^"]+)"', b)
    delays = re.findall(r'values\s*\(\s*"([^"]+)"', b)
    nums = [float(x) for d in delays for x in d.replace('\\', ' ').replace(',', ' ').split()]
    if nums:
        print(rel.group(1) if rel else '?', tt.group(1) if tt else '?',
              'n=', len(nums), 'min=%.3f' % min(nums), 'max=%.3f' % max(nums))
