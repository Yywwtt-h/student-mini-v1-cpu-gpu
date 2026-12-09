#!/usr/bin/env python3
import pathlib, re, collections
SRC = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-placement-7400.tcl')
seen = collections.Counter()
examples = {}
for chunk in SRC.read_text().split('place_macro')[1:]:
    name = re.search(r'-macro_name \{([^}]*)\}', chunk).group(1)
    master = re.search(r'g_(vortex_\w+)\.u_macro', name).group(1)
    key = (master, bool(re.search(r'g_banks\[', name)), 'g_data_slice' in name)
    seen[key] += 1
    examples.setdefault(key, name)
for k, v in seen.items():
    print(k, v)
    print('   ', examples[k][:300])
