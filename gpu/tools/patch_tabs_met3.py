#!/usr/bin/env python3
"""Met3 boundary pin tabs: met4 tabs collide with the block PDN's met4 VDD/VSS stripes at the
macro boundary (PSM-0043/0069 shorts at y ~ 813.08 um).  met3 carries no power stripes and the
0..0.62 / h-0.38..h strips are outside the macro's met3 obstruction, so the same spread tabs on
met3 are legal and accessible from the core's met3 routing.
"""
import pathlib
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/promote_macro_pins_spread.py')
s = p.read_text()
s = s.replace("LAYER met4 ;", "LAYER met3 ;")
p.write_text(s)
print('promotion tabs now use met3')
