#!/usr/bin/env python3
import pathlib
import re

p = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-blocks-v1/q0_LL/macro-placement.tcl')
text = p.read_text()
if 'SHIFTED_X200' in text:
    print('already shifted')
    raise SystemExit(0)
backup = p.with_suffix('.tcl.orig')
if not backup.exists():
    backup.write_text(text)
n = [0]


def repl(m):
    n[0] += 1
    x = float(m.group(1)) + 200.0
    return f'-location {{{x:.3f} {m.group(2)}}}'


new = re.sub(r'-location \{([\d.]+) ([\d.]+)\}', repl, text)
new = '# SHIFTED_X200: macros moved 200 um right to open a left-edge bus channel\n' + new
p.write_text(new)
print('shifted', n[0], 'macros by +200 um')
