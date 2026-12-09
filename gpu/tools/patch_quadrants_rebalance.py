#!/usr/bin/env python3
"""Rebalance the quadrant block pin edges before legalization.

The frozen heuristic sends every diagonal cut net to the horizontal channel edge, which left
LL/UL with 8.0-8.5k pins on a 3.5 mm edge (max 7.6k at the half-pitch fallback) while their
vertical edges carried only 2.3-3.9k (max 5.1k at 0.68 um).  Move the overflow to the other
edge; positions for both edges are already known, and legalize() still enforces keepouts.
"""
import pathlib

p = pathlib.Path('/home/ywt/gpu-resignoff/sources/scripts/prepare_student_mini_gpu_quadrants.py')
s = p.read_text()

old = ("        ports = port_list(mods[mod])\n"
       "        vert, horz, outer, sdc, budget_ports = [], [], [], [], []\n")
new = ("        ports = port_list(mods[mod])\n"
       "        vert, horz, outer, sdc, budget_ports = [], [], [], [], []\n"
       "        pos_x, pos_y = {}, {}\n")
if old not in s:
    raise SystemExit('ports init block not found')
s = s.replace(old, new, 1)

old = ("                    if cross_x and (not cross_y or abs(c - own[1]) <= abs(c - own[2])):\n"
       "                        vert.append((bit, (own[2] + oy) / 2 - by0, False))\n"
       "                    else:\n"
       "                        horz.append((bit, (own[1] + ox) / 2 - bx0, False))\n")
new = ("                    pos_y[bit] = (own[2] + oy) / 2 - by0\n"
       "                    pos_x[bit] = (own[1] + ox) / 2 - bx0\n"
       "                    if cross_x and (not cross_y or abs(c - own[1]) <= abs(c - own[2])):\n"
       "                        vert.append((bit, pos_y[bit], False))\n"
       "                    else:\n"
       "                        horz.append((bit, pos_x[bit], False))\n")
if old not in s:
    raise SystemExit('edge assignment block not found')
s = s.replace(old, new, 1)

old = ("        margin = 70.0\n"
       "        # Channel-edge pins two routing tracks apart; an edge with more pins than that holds\n")
new = ("        # Rebalance the two channel edges to their legal capacities before legalize():\n"
       "        #   vertical edge (met3) at 0.68 um, horizontal edge (met2/met4 alternation) at 0.46 um.\n"
       "        vcap = int((h - 140.0) / args.pin_pitch[0])\n"
       "        hcap = int((w - 140.0) / (args.pin_pitch[1] / 2))\n"
       "        if len(horz) > hcap and len(vert) + (len(horz) - hcap) <= vcap:\n"
       "            need = len(horz) - hcap\n"
       "            moved = horz[-need:]\n"
       "            horz = horz[:-need]\n"
       "            vert = vert + [(b, pos_y[b], False) for b, _, _ in moved]\n"
       "            print(f'{NAMES[q]}: moved {need} pins from the horizontal to the vertical edge')\n"
       "        elif len(vert) > vcap and len(horz) + (len(vert) - vcap) <= hcap:\n"
       "            need = len(vert) - vcap\n"
       "            moved = vert[-need:]\n"
       "            vert = vert[:-need]\n"
       "            horz = horz + [(b, pos_x[b], False) for b, _, _ in moved]\n"
       "            print(f'{NAMES[q]}: moved {need} pins from the vertical to the horizontal edge')\n"
       "        margin = 70.0\n"
       "        # Channel-edge pins two routing tracks apart; an edge with more pins than that holds\n")
if old not in s:
    raise SystemExit('margin block not found')
s = s.replace(old, new, 1)

p.write_text(s)
print('patched prepare_quadrants.py with edge rebalancing')
