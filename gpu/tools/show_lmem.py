#!/usr/bin/env python3
import pathlib, re
SRC = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/macro-placement-7400.tcl')
for chunk in SRC.read_text().split('place_macro')[1:]:
    name = re.search(r'-macro_name \{([^}]*)\}', chunk).group(1)
    if 'vortex_sp_32x1024_w4' in name:
        print(name)
