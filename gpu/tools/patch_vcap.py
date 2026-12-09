#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/scripts/prepare_student_mini_gpu_quadrants.py')
s = p.read_text()
old = "        vcap = int((h - 140.0) / args.pin_pitch[0]) - 64\n"
new = "        vcap = int((h - 140.0) / (args.pin_pitch[0] / 2)) - 64\n"
if old not in s:
    raise SystemExit('vcap line not found')
p.write_text(s.replace(old, new, 1))
print('vcap now uses the half-pitch fallback capacity')
