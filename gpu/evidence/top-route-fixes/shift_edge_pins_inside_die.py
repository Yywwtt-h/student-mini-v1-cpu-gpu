import re
from pathlib import Path
p=Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-top-v1/io.tcl')
lines=p.read_text().splitlines()
pat=re.compile(r"^place_pin -pin_name \{([^}]+)\} -layer met3 -location \{([0-9.]+) ([0-9.]+)\} -pin_size \{1\.0 0\.3\}$")
counts={}
new=[]
for line in lines:
    m=pat.match(line)
    if m:
        name,xs,ys=m.groups(); x=float(xs); y=float(ys)
        if x==0.0: x=0.5
        elif x==9000.0: x=8999.5
        counts[x]=counts.get(x,0)+1
        new.append(f"place_pin -pin_name {{{name}}} -layer met3 -location {{{x:.3f} {y:.3f}}} -pin_size {{1.0 0.3}}")
    else:
        new.append(line)
p.write_text('\n'.join(new)+'\n')
print('x counts', counts)
