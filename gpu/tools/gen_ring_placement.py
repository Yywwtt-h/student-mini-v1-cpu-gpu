#!/usr/bin/env python3
"""Ring macro placement for the 7400 um flat GPU, using the exact OpenDB instance names.

Input: build/student-mini/gpu-flat-fault/macro-insts.txt ("<odb instance name> <master>" per
line, brackets escaped as OpenDB reports them).  Assignment:
  dcache data bank 0 -> LL, bank 1 -> LR; whole icache array (16 slices + tag) -> UL;
  the four core local-memory arrays -> UR.
Every array stays whole inside one quadrant, each block carries 2.1-4.2 mm^2 of hard macros,
and every macro sits wholly inside its block box (block = quadrant inset 15.64 um, 100 um
channel).
"""
import pathlib
import re

ROOT = pathlib.Path('/home/ywt/gpu-resignoff/sources')
SRC = ROOT / 'build/student-mini/gpu-flat-fault/macro-insts.txt'
OUT = ROOT / 'build/student-mini/gpu-flat-fault/macro-ring-9000.tcl'
DIE, INSET, CHANNEL = 9000.0, 15.64, 100.0
HALF = DIE / 2
W = HALF - CHANNEL / 2 - INSET
SIZES = {'vortex_dp_80x64_w4': (817.35, 242.83),
         'vortex_sp_32x1024_w4': (1068.27, 656.95),
         'vortex_sp_32x256_w1': (651.07, 381.61),
         'vortex_sp_64x128_w8': (703.79, 368.24)}

instances = []
for line in SRC.read_text().splitlines():
    if not line.strip():
        continue
    name, master = line.split()
    plain = name.replace('\\', '')
    m = re.search(r'g_banks\[(\d+)\]', plain)
    if m:
        bank = int(m.group(1))
    else:
        bank = int(re.search(r'g_data_store\[(\d+)\]', plain).group(1))
    instances.append((name, master, bank))

def quadrant(master, bank):
    if master == 'vortex_sp_64x128_w8':      # dcache data (two banks of eight slices)
        return 0 if bank == 0 else 1
    if master in ('vortex_sp_32x256_w1',     # icache data + icache tag
                  'vortex_dp_80x64_w4'):
        return 2
    return 3                                 # core local memory

buckets = {q: [] for q in range(4)}
for inst in instances:
    buckets[quadrant(inst[1], inst[2])].append(inst)

origins = {0: (INSET, INSET), 1: (HALF + CHANNEL / 2, INSET),
           2: (INSET, HALF + CHANNEL / 2), 3: (HALF + CHANNEL / 2, HALF + CHANNEL / 2)}
lines = ['# Generated ring macro placement for the flat 7400 um GPU.  Do not hand-edit.']
for q in range(4):
    ox, oy = origins[q]
    upper = q in (2, 3)
    cursor = 0.0
    for master in sorted({m for _, m, _ in buckets[q]}):
        group = sorted([i for i in buckets[q] if i[1] == master], key=lambda i: (i[2], i[0]))
        mw, mh = SIZES[master]
        per_row = max(1, int((W - 40.0 + 50.0) // (mw + 50.0)))
        rows = (len(group) + per_row - 1) // per_row
        for k, (name, _master, _bank) in enumerate(group):
            row, col = divmod(k, per_row)
            x = 20.0 + col * (mw + 50.0)
            off = cursor + row * (mh + 56.0)
            y = (W - 20.0 - mh - off) if upper else (20.0 + off)
            lines.append(f'place_macro -macro_name {{{name}}} -location {{{ox + x:.3f} {oy + y:.3f}}} '
                         f'-orientation R0 -exact')
        cursor += rows * (mh + 56.0)

OUT.write_text('\n'.join(lines) + '\n', newline='\n')
for q in range(4):
    area = sum(SIZES[m][0] * SIZES[m][1] for _, m, _ in buckets[q]) / 1e6
    print(f'q{q}: {len(buckets[q])} macros, {area:.2f} mm2')
print('wrote', OUT)
