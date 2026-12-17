import json, re, sys
from pathlib import Path
ROOT=Path('/home/ywt/gpu-resignoff/sources')
V1=ROOT/'build/student-mini/gpu-blocks-v1'
T=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'build/student-mini/gpu-top-v2'
placed=set()
for key in ('q0_LL','q1_LR','q2_UL','q3_UR'):
    p=V1/key/'chip_pins.json'
    if p.exists():
        placed |= {x['port'] for x in json.loads(p.read_text())}
p=T/'io.tcl'
lines=p.read_text().splitlines()
pat=re.compile(r"^place_pin -pin_name \{([^}]+)\} -layer met3 -location \{([0-9.]+) ([0-9.]+)\} -pin_size \{1\.0 0\.3\}$")
extra=[]; placed_lines=[]; used_left=[]
for line in lines:
    m=pat.match(line)
    if m:
        name,xs,ys=m.groups(); x=float(xs); y=float(ys)
        if name not in placed:
            extra.append((name,x))
        else:
            placed_lines.append(line)
            if abs(x-0.5)<1e-6: used_left.append(y)
    else:
        placed_lines.append(line)
used_left.sort()
pitch=1.36
# find largest free gap between existing pins within die (excluding 0..first / last..die for safety)
gaps=[]
prev=used_left[0]
for y in used_left[1:]:
    gaps.append((y-prev, prev, y))
    prev=y
gaps.sort(reverse=True)
print('placed',len(placed_lines),'extra',len(extra),'largest gaps',gaps[:5])
need=len(extra)*pitch+2.72
chosen=None
for width,a,b in gaps:
    if width>=need and a>150.0 and b<9850.0:
        chosen=(a,b)
        break
if chosen is None:
    raise SystemExit('no central gap big enough')
start=chosen[0]+1.36
print('chosen gap',chosen,'start',start,'last',start+pitch*(len(extra)-1))
to_add=[]
for k,(name,x) in enumerate(extra):
    y=start+pitch*k
    to_add.append(f"place_pin -pin_name {{{name}}} -layer met3 -location {{0.500 {y:.3f}}} -pin-size {{1.0 0.3}}")
# NOTE fix typo key? use exact template
to_add=[]
for k,(name,x) in enumerate(extra):
    y=start+pitch*k
    to_add.append(f"place_pin -pin_name {{{name}}} -layer met3 -location {{0.500 {y:.3f}}} -pin_size {{1.0 0.3}}")
new=placed_lines+to_add
p.write_text('\n'.join(new)+'\n')
print('wrote',p)
