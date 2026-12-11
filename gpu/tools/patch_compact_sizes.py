#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/scripts/prepare_student_mini_gpu_quadrants.py')
s = p.read_text()
old = ("                lx = 60.25 + col * 594.32 if right_side else w - 60.25 - 543.9 - (3 - col) * 594.32\n"
       "                ly = 94.4 + row * 453.56\n")
new = ("                # rebuild: our slice is 703.79 x 368.24 (the frozen view was 543.9 x 394.21)\n"
       "                lx = 60.25 + col * 754.29 if right_side else w - 60.25 - 703.79 - (3 - col) * 754.29\n"
       "                ly = 94.4 + row * 424.24\n")
if old not in s:
    raise SystemExit('compact-banks stride block not found')
p.write_text(s.replace(old, new, 1))
print('patched compact-banks strides to the rebuilt slice size')
