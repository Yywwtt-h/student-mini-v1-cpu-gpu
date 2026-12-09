#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/scripts/prepare_student_mini_gpu_quadrants.py')
s = p.read_text()
old = ("        vcap = int((h - 140.0) / args.pin_pitch[0])\n"
       "        hcap = int((w - 140.0) / (args.pin_pitch[1] / 2))\n")
new = ("        # 64-slot safety margin: legalize() counts floor((hi-lo)/pitch) track slots\n"
       "        vcap = int((h - 140.0) / args.pin_pitch[0]) - 64\n"
       "        hcap = int((w - 140.0) / (args.pin_pitch[1] / 2)) - 64\n"
       "        print(f'{NAMES[q]}: pins vert={len(vert)} horz={len(horz)} caps={vcap}/{hcap}')\n")
if old not in s:
    raise SystemExit('cap block not found')
p.write_text(s.replace(old, new, 1))
print('patched capacity margins')
