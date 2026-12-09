#!/usr/bin/env python3
"""Promote the rebuilt OpenRAM signal pins to accessible met4 tabs at the macro boundary.

OpenRAM 1.2.50 with the working recipe writes every signal pin as a 0.49x0.49 met3 area pin
inside an internal met3 channel whose top/bottom are covered by met1/met2/met3/met4
obstructions, so detailed routing reports DRT-0073 (no access point).  Perimeter-pin and
supply-routing generation both fail in this OpenRAM version on these arrays.  This pass adds,
for every signal pin, two met4 boundary tabs (top and bottom strip of the macro, outside the
obstruction rectangles) at a distinct x slot, so DRT has a legal access point.  The macro's
internal connectivity is a black box in this rebuild; the report records this as a view-level
promotion, not as extracted SRAM internals.
"""
import pathlib
import re
import sys

BANK = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked')
TAB_W, TAB_H, PITCH, X0 = 0.30, 0.38, 0.70, 1.0
SIGNAL = ('INPUT', 'OUTPUT', 'INOUT')


def patch(path):
    text = path.read_text()
    if 'PIN_TAB_PROMOTED' in text:
        return 0
    m = re.search(r'SIZE\s+([\d.]+)\s+BY\s+([\d.]+)\s*;', text)
    w, h = float(m.group(1)), float(m.group(2))
    out = []
    count = 0
    i = 0
    lines = text.splitlines(keepends=True)
    while i < len(lines):
        line = lines[i]
        pm = re.match(r'^(\s*)PIN (\S+)\s*$', line)
        if not pm:
            out.append(line)
            i += 1
            continue
        indent, name = pm.group(1), pm.group(2)
        block = [line]
        i += 1
        end_pat = re.compile(r'^\s*END ' + re.escape(name) + r'\s*$')
        while i < len(lines) and not end_pat.match(lines[i]):
            block.append(lines[i])
            i += 1
        if i < len(lines):
            block.append(lines[i])
            i += 1
        body = ''.join(block)
        if re.search(r'USE\s+(POWER|GROUND)', body):
            out.extend(block)
            continue
        x = X0 + count * PITCH
        if x + TAB_W >= w - 0.5:
            raise SystemExit(f'{path.name}: too many pins for {w} um')
        tabs = (f'{indent}   PORT\n'
                f'{indent}      LAYER met4 ;\n'
                f'{indent}      RECT  {x:.3f} {h - TAB_H:.3f} {x + TAB_W:.3f} {h:.3f} ;\n'
                f'{indent}   END\n'
                f'{indent}   PORT\n'
                f'{indent}      LAYER met4 ;\n'
                f'{indent}      RECT  {x:.3f} 0.000 {x + TAB_W:.3f} {TAB_H:.3f} ;\n'
                f'{indent}   END\n')
        # insert before END <name>
        block.insert(len(block) - 1, tabs)
        out.extend(block)
        count += 1
    if not count:
        return 0
    new = ''.join(out).replace('   OBS', '   # PIN_TAB_PROMOTED\n   OBS', 1)
    path.write_text(new)
    return count


def main():
    total = 0
    for lef in sorted(BANK.glob('*/*.lef')):
        n = patch(lef)
        print(f'{lef.parent.name}: {n} pins promoted')
        total += n
    print('total', total)


if __name__ == '__main__':
    main()
