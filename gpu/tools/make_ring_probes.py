#!/usr/bin/env python3
import pathlib

root = pathlib.Path('/home/ywt/gpu-resignoff/openram')
HEAD = '''word_size = 32
num_words = 256
write_size = 32
num_banks = 1
num_rw_ports = 0
num_r_ports = 1
num_w_ports = 1
local_array_size = 16
use_nix = False
tech_name = "sky130"
nominal_corner_only = True
route_supplies = {supply}
perimeter_pins = {perim}
check_lvsdrc = False
uniquify = True
output_name = "{name}"
output_path = "{out}"
'''
for name, supply, perim in (('probe_ring_32x256', '"ring"', False),
                            ('probe_ring_perim_32x256', '"ring"', True)):
    out = root / name / ''
    text = HEAD.format(supply=supply, perim=perim, name=name, out=out)
    (root / 'configs' / f'{name}.py').write_text(text)
    print(name)
    print(text)
