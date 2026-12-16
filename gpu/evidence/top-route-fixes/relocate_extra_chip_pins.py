#!/usr/bin/env python3
import re, shutil
from pathlib import Path
p=Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-top-v1/io.tcl')
bak=Path('/home/ywt/gpu-resignoff/logs/gpu-top-v1-io.tcl.bak')
if not bak.exists():
    shutil.copyfile(p, bak)
lines=p.read_text().splitlines()
out=[]
pat=re.compile(r"^place_pin -pin_name \{([^}]+)\} -layer met3 -location \{([^ ]+) ([^}]+)\} -pin_size \{1\.0 0\.3\}$")
outside=[]
inside=[]
for line in lines:
    m=pat.match(line)
    if m:
        name,xs,ys=m.groups(); x=float(xs); y=float(ys)
        (outside if y>9000.0 or x<0 or x>9000 or y<0 else inside).append((name,x,y,line))
    else:
        out.append(line)
print('outside', len(outside), 'inside pins', len(inside))
# preserve non-pin comment lines and emit pins in original order with relocated outside pins in free left-edge gap
start=5763.0
pitch=1.36
reloc={name:(0.0, start+pitch*k) for k,(name,x,y,line) in enumerate(outside)}
# validate no collision with existing left-edge pins
used=[y for name,x,y,line in inside if x==0.0]
for name,(x,y) in reloc.items():
    assert all(abs(y-u)>=pitch-1e-6 for u in used), (name,y)
new=[]; idx=0
for line in lines:
    m=pat.match(line)
    if m:
        name=m.group(1)
        if name in reloc:
            x,y=reloc[name]
            new.append(f"place_pin -pin_name {{{name}}} -layer met3 -location {{{x:.3f} {y:.3f}}} -pin_size {{1.0 0.3}}")
        else:
            new.append(line)
    else:
        new.append(line)
p.write_text('\n'.join(new)+'\n')
print('wrote', p, 'relocated', len(reloc), 'first', list(reloc.items())[:2], 'last', list(reloc.items())[-2:])
