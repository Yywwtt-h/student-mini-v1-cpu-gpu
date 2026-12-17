import json, shutil
from pathlib import Path
ROOT=Path('/home/ywt/gpu-resignoff/sources')
V1=ROOT/'build/student-mini/gpu-blocks-v1'
V3=ROOT/'build/student-mini/gpu-blocks-v3'
V3.mkdir(parents=True, exist_ok=True)
if not (V3/'top.v').exists():
    shutil.copyfile(V1/'top.v', V3/'top.v')
s1=json.loads((V1/'summary.json').read_text())
new_die=10000.0
M=151.64
C=843.88
S=4426.12
origins={
 'LL':(M,M),
 'LR':(M+S+C,M),
 'UL':(M,M+S+C),
 'UR':(M+S+C,M+S+C),
}
s3=json.loads(json.dumps(s1))
s3['die']=new_die
s3['channel']=C
for idx,name in enumerate(('LL','LR','UL','UR')):
    ox,oy=origins[name]
    s3['boxes'][str(idx)]=[round(ox,2),round(oy,2),round(ox+S,2),round(oy+S,2)]
    s3['blocks'][name]['origin']=[round(ox,2),round(oy,2)]
(V3/'summary.json').write_text(json.dumps(s3,indent=2)+'\n')
for idx,name in enumerate(('LL','LR','UL','UR')):
    key=f'q{idx}_{name}'
    q1=V1/key; q3=V3/key; q3.mkdir(exist_ok=True)
    pins=json.loads((q1/'chip_pins.json').read_text())
    old_o=s1['blocks'][name]['origin']; new_o=s3['blocks'][name]['origin']
    dx=new_o[0]-old_o[0]; dy=new_o[1]-old_o[1]
    newpins=[]
    for p in pins:
        q=dict(p); q['x']=round(p['x']+dx,3); q['y']=round(p['y']+dy,3)
        if p['die_x']<=0.0: q['die_x']=0.5
        elif p['die_x']>=s1['die']: q['die_x']=new_die-0.5
        newpins.append(q)
    (q3/'chip_pins.json').write_text(json.dumps(newpins,indent=2)+'\n')
    print(key,'shift',round(dx,2),round(dy,2),'pins',len(newpins))
print('die',new_die,'M',M,'C',C,'origins',origins)
print('shifts modulo 27.2:',(M-15.64)/27.2,(origins['LR'][0]-4551.24)/27.2)
