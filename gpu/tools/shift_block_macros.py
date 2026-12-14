#!/usr/bin/env python3
"""Shift every macro in a block's macro-placement.tcl by (dx, dy) um, once.

usage: shift_block_macros.py <key> <dx> <dy>
The block's macros are otherwise fixed at the partition origins; moving them inward opens a real
routing channel along the die edge where the blind chip-pin bus is squeezed against the macro.
"""
import pathlib
import re
import sys

key, dx, dy = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
p = pathlib.Path(f'/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/{key}/macro-placement.tcl')
text = p.read_text()
tag = f'SHIFTED_X{dx:g}_Y{dy:g}'
if text.startswith('#' + tag):
    print('already shifted:', tag)
    raise SystemExit(0)
backup = p.with_suffix('.tcl.orig')
if not backup.exists():
    backup.write_text(text)
n = [0]


def repl(m):
    n[0] += 1
    return f'-location {{{float(m.group(1)) + dx:.3f} {float(m.group(2)) + dy:.3f}}}'


new = re.sub(r'-location \{([\d.]+) ([\d.]+)\}', repl, text)
p.write_text(f'# {tag}: macros moved to open die-edge channels\n' + new)
print(f'{key}: shifted {n[0]} macros by ({dx:+g},{dy:+g}) um')
