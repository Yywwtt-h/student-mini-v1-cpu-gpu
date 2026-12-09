#!/usr/bin/env python3
import json, pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/grading/evidence/vortex-physical/openram-banked-logical-plan.json')
d = json.loads(p.read_text())
print(list(d))
for v in d.get('variants', [])[:20]:
    print({k: v.get(k) for k in ('macro_name','data_width','depth','write_enable_width','word_size','physical_macro','width_um','height_um','size')})
