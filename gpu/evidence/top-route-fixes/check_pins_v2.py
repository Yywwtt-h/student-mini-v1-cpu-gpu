import re, sys, json
from pathlib import Path
T=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-top-v2')
p=T/'io.tcl'
pins=[]
pat=re.compile(r"^place_pin -pin_name \{([^}]+)\} -layer met3 -location \{([^ ]+) ([^}]+)\} -pin_size \{1\.0 0\.3\}$")
for line in p.read_text().splitlines():
    m=pat.match(line)
    if m:
        pins.append((m.group(1),float(m.group(2)),float(m.group(3))))
die=10000.0
out=[x for x in pins if x[1]-0.5 < -1e-6 or x[1]+0.5 > die+1e-6 or x[2]-0.15 < -1e-6 or x[2]+0.15 > die+1e-6]
print('pins',len(pins),'outside',len(out),out[:5])
from collections import Counter
print('x values',Counter(x[1] for x in pins).most_common(5))
# duplicates/too close on same edge
for edge in (0.5, 9999.5):
    ys=sorted(y for _,x,y in pins if abs(x-edge)<1e-6)
    dup=[(a,b) for a,b in zip(ys,ys[1:]) if b-a<1.0]
    print('edge',edge,'count',len(ys),'min_gap',min([b-a for a,b in zip(ys,ys[1:])] or [999]),'dups',dup[:5], 'range',ys[0],ys[-1])
# block macro placement
print((T/'macro-placement.tcl').read_text())
