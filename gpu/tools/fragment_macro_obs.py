#!/usr/bin/env python3
"""Fragment the OpenRAM macro OBS rectangles along each layer's direction.

OpenROAD FastRoute's `addVerticalAdjustments` blocks only the first and last gcell *column* of
an obstruction and sets the interior columns to `reduce = 0` (see FastRoute.cpp).  A single giant
met2 OBS rect therefore blocks only its left/right edges, and a vertical met2 net can tunnel
straight through the macro (LR: 5 `macro_rdata` met2 shorts through slice-5).

Real macro LEFs write the OBS as many small rectangles; this script rewrites each OBS rect of a
macro into strips no wider than FRAG along the perpendicular axis, which makes every gcell column
(or row) of the obstruction appear as a first/last tile, so the whole area blocks.  The union of
the strips is exactly the original rectangle: the physical obstruction is unchanged.

usage: fragment_macro_obs.py <lef> [<lef> ...]
"""
import re
import sys

# sky130hd routing directions (from the tech LEF): vertical layers run in y
VERTICAL = {'li1', 'met2', 'met4'}
HORIZONTAL = {'met1', 'met3', 'met5'}
FRAG = 1.0  # um, well below the 6.9 um gcell of this design

RECT = re.compile(r'^(\s*)RECT\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*;\s*$')
LAYER = re.compile(r'^\s*LAYER\s+(\S+)\s*;\s*$')


def frag_rect(indent, x1, y1, x2, y2, layer):
    out = []
    if layer in VERTICAL and x2 - x1 > FRAG:
        n = max(1, int((x2 - x1) / FRAG + 0.999999))
        step = (x2 - x1) / n
        for k in range(n):
            a = x1 + k * step
            b = x2 if k == n - 1 else x1 + (k + 1) * step
            out.append(f'{indent}RECT  {a:.3f} {y1:.3f} {b:.3f} {y2:.3f} ;\n')
    elif layer in HORIZONTAL and y2 - y1 > FRAG:
        n = max(1, int((y2 - y1) / FRAG + 0.999999))
        step = (y2 - y1) / n
        for k in range(n):
            a = y1 + k * step
            b = y2 if k == n - 1 else y1 + (k + 1) * step
            out.append(f'{indent}RECT  {x1:.3f} {a:.3f} {x2:.3f} {b:.3f} ;\n')
    else:
        out.append(f'{indent}RECT  {x1:.3f} {y1:.3f} {x2:.3f} {y2:.3f} ;\n')
    return out


def process(path):
    lines = path.read_text().splitlines(keepends=True)
    out = []
    i = 0
    changed = 0
    while i < len(lines):
        if lines[i].strip() != 'OBS':
            out.append(lines[i])
            i += 1
            continue
        out.append(lines[i])
        j = i + 1
        while j < len(lines) and lines[j].strip() != 'END':
            j += 1
        cur = None
        for line in lines[i + 1:j]:
            m = LAYER.match(line)
            if m:
                cur = m.group(1)
                out.append(line)
                continue
            m = RECT.match(line)
            if m and cur:
                _, x1, y1, x2, y2 = m.groups()
                pieces = frag_rect(m.group(1), float(x1), float(y1), float(x2), float(y2), cur)
                changed += len(pieces) - 1
                out.extend(pieces)
                continue
            out.append(line)
        if j < len(lines):
            out.append(lines[j])
        i = j + 1
    path.write_text(''.join(out))
    print(f'{path.name}: +{changed} extra OBS rects')


def main():
    for p in sys.argv[1:]:
        from pathlib import Path
        process(Path(p))


if __name__ == '__main__':
    main()
