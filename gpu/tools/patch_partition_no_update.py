#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/integration/student-mini/gpu_quadrant_partition.tcl')
s = p.read_text()
old = "estimate_parasitics -placement\nupdate_timing\n"
new = "estimate_parasitics -placement\n"
if old not in s:
    raise SystemExit('update_timing line not found')
p.write_text(s.replace(old, new, 1))
print('removed update_timing (not exported by this OpenROAD build; get_property updates lazily)')
