#!/usr/bin/env python3
"""Rebuild the banked OpenRAM LEFs with met4 boundary pin tabs spread along the full edge.

The first promotion crammed every signal pin's met4 tab into the first ~108 um of the macro
top edge (pitch 0.70), leaving 85% of the 703 um edge unused; DRT then could not escape the
macro and stalled at ~300-600 met4/met1 violations.  This version places the tabs on met4
tracks (0.92 pitch, offset 0.46) with a step that spreads them across almost the whole width
(step = max(4 tracks, ceil(N*0.92/(W-2)))), on both the top and bottom boundary strips.
"""
import math
import pathlib
import re

SRC = pathlib.Path('/home/ywt/gpu-resignoff/openram/out')
DST = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked')
TAB_W, TAB_H, TRACK, OFFSET = 0.30, 0.38, 0.92, 0.46
NAMES = ('vortex_dp_80x64_w4', 'vortex_sp_32x256_w1', 'vortex_sp_32x512_w4',
         'vortex_sp_32x1024_w4', 'vortex_sp_64x128_w8', 'vortex_sp_128x128_w16')


def promote(text):
    m = re.search(r'SIZE\s+([\d.]+)\s+BY\s+([\d.]+)\s*;', text)
    w, h = float(m.group(1)), float(m.group(2))
    blocks = text.splitlines(keepends=True)
    pins = []
    i = 0
    while i < len(blocks):
        pm = re.match(r'^(\s*)PIN (\S+)\s*$', blocks[i])
        if not pm:
            i += 1
            continue
        start = i
        indent, name = pm.group(1), pm.group(2)
        i += 1
        end = re.compile(r'^\s*END ' + re.escape(name) + r'\s*$')
        while i < len(blocks) and not end.match(blocks[i]):
            i += 1
        if i >= len(blocks):
            break
        i += 1
        body = ''.join(blocks[start:i])
        if re.search(r'USE\s+(POWER|GROUND)', body):
            continue
        pins.append((start, i, indent, len(pins)))
    n = len(pins)
    if not n:
        return None, 0
    step = max(4, math.ceil(n * TRACK / (w - 2.0)))
    out = []
    cursor = 0
    for start, end, indent, idx in pins:
        x = OFFSET + idx * step * TRACK
        if x + TAB_W > w - OFFSET:
            raise ValueError(f'{name}: pin {idx} x={x:.2f} exceeds {w}')
        tabs = (f'{indent}   PORT\n'
                f'{indent}      LAYER met3 ;\n'
                f'{indent}      RECT  {x:.3f} {h - TAB_H:.3f} {x + TAB_W:.3f} {h:.3f} ;\n'
                f'{indent}   END\n'
                f'{indent}   PORT\n'
                f'{indent}      LAYER met3 ;\n'
                f'{indent}      RECT  {x:.3f} 0.000 {x + TAB_W:.3f} {TAB_H:.3f} ;\n'
                f'{indent}   END\n')
        out.extend(blocks[cursor:start])
        body = ''.join(blocks[start:end - 1])
        # Drop the original internal PORT shapes: they sit inside the macro's met1..met4 obstruction,
        # so detailed route cannot legally escape from them (it ends up shorting met2 through the OBS).
        # Only the two boundary tabs added below remain, in the 0..0.62 / h-0.38..h strips.
        body = re.sub(r'(?ms)^[ \t]*PORT[ \t]*\r?\n.*?^[ \t]*END[ \t]*\r?\n', '', body)
        out.append(body)
        out.append(tabs)
        out.append(blocks[end - 1])
        cursor = end
    out.extend(blocks[cursor:])
    return ''.join(out), n


def main():
    for name in NAMES:
        src = SRC / name / f'{name}.lef'
        dst = DST / name / f'{name}.lef'
        if not src.is_file():
            print(name, 'pristine missing'); continue
        text = src.read_text()
        new, n = promote(text)
        if new is None:
            print(name, 'no pins'); continue
        new = new.replace('   OBS', '   # PIN_TAB_PROMOTED_SPREAD\n   OBS', 1)
        dst.write_text(new)
        print(f'{name}: {n} pins, tab pitch spread over the full top/bottom edge')


if __name__ == '__main__':
    main()
