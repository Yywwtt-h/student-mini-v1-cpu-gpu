#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/home/ywt/gpu-resignoff/sources/scripts/prepare_student_mini_gpu_quadrants.py')
s = p.read_text()

old = "def legalize(wanted, lo, hi, pitch, forbidden):\n"
new = ("def slot_count(lo, hi, pitch, forbidden):\n"
       "    \"\"\"Number of distinct grid slots legalize() would offer in [lo, hi].\"\"\"\n"
       "    n = 0\n"
       "    k = int(-(-lo // pitch))\n"
       "    while k * pitch <= hi:\n"
       "        v = k * pitch\n"
       "        if not any(a <= v <= b for a, b in forbidden):\n"
       "            n += 1\n"
       "        k += 1\n"
       "    return n\n"
       "\n"
       "\n"
       "def legalize(wanted, lo, hi, pitch, forbidden):\n")
if old not in s:
    raise SystemExit('legalize def not found')
s = s.replace(old, new, 1)

old = ("        # 64-slot safety margin: legalize() counts floor((hi-lo)/pitch) track slots\n"
       "        vcap = int((h - 140.0) / (args.pin_pitch[0] / 2)) - 64\n"
       "        hcap = int((w - 140.0) / (args.pin_pitch[1] / 2)) - 64\n"
       "        print(f'{NAMES[q]}: pins vert={len(vert)} horz={len(horz)} caps={vcap}/{hcap}')\n")
new = ("        # 64-slot safety margin; slot_count() applies the macro keep-outs that legalize() will honour\n"
       "        margin = 70.0\n"
       "        vcap = slot_count(margin, h - margin, args.pin_pitch[0] / 2, forbid_v) - 64\n"
       "        hcap = slot_count(margin, w - margin, args.pin_pitch[1] / 2, forbid_h) - 64\n"
       "        print(f'{NAMES[q]}: pins vert={len(vert)} horz={len(horz)} slotcaps={vcap}/{hcap}')\n")
if old not in s:
    raise SystemExit('cap lines not found')
s = s.replace(old, new, 1)

old = "        margin = 70.0\n        # Channel-edge pins two routing tracks apart; an edge with more pins than that holds\n"
new = "        # Channel-edge pins two routing tracks apart; an edge with more pins than that holds\n"
if old not in s:
    raise SystemExit('later margin line not found')
s = s.replace(old, new, 1)

p.write_text(s)
print('patched rebalance to use keep-out aware slot counts')
