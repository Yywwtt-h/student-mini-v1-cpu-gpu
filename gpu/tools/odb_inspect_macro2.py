#!/usr/bin/env python3
import sys
import odb

path = sys.argv[1]
db = odb.dbDatabase.create()
odb.read_db(db, path)
dbu = db.getTech().getDbUnitsPerMicron()
block = db.getChip().getBlock()

m64 = None
for lib in db.getLibs():
    m = lib.findMaster('vortex_sp_64x128_w8')
    if m:
        m64 = m
        break
print('== 64x128 OBS met2/met3')
for b in m64.getObstructions():
    l = b.getTechLayer()
    if l and l.getName() in ('met2', 'met3'):
        print(l.getName(), b.xMin()/dbu, b.yMin()/dbu, b.xMax()/dbu, b.yMax()/dbu)

print('== u_macro instance names (slice0/5)')
for inst in block.getInsts():
    if inst.getMaster().getName() == 'vortex_sp_64x128_w8' and 'data_slice[0]' in inst.getName():
        x, y = inst.getLocation()
        bb = inst.getBBox()
        print('slice0', inst.getName(), 'loc', x/dbu, y/dbu, 'bbox', bb.xMin()/dbu, bb.yMin()/dbu, bb.xMax()/dbu, bb.yMax()/dbu)
    if inst.getMaster().getName() == 'vortex_sp_64x128_w8' and 'data_slice[5]' in inst.getName():
        x, y = inst.getLocation()
        bb = inst.getBBox()
        print('slice5', inst.getName(), 'loc', x/dbu, y/dbu, 'bbox', bb.xMin()/dbu, bb.yMin()/dbu, bb.xMax()/dbu, bb.yMax()/dbu)

print('== net names with macro_rdata / net69464')
hits = [n for n in block.getNets() if 'macro_rdata' in n.getName() or n.getName() in ('net69464',)]
print('count', len(hits))
for n in hits[:6]:
    print('net', n.getName())
for want in ('macro_rdata[0]', 'macro_rdata[3]', 'net69464'):
    n = None
    for c in hits:
        if c.getName() == want or c.getName().endswith(want) or want in c.getName():
            n = c
            break
    print('== net', want, '->', n.getName() if n else None)
    if not n:
        continue
    for it in n.getITerms():
        xy = it.getAvgXY()
        print(f'  iterm inst={it.getInst().getName()[-45:]} pin={it.getMTerm().getName()} at {xy[0]/dbu:.2f},{xy[1]/dbu:.2f}')
    w = n.getWire()
    print('  wire', bool(w))
    if w:
        it = odb.dbWireOpIt(w, True)
        cnt = 0
        while it.next() and cnt < 40:
            cnt += 1
            print('   op', it.getType(), 'layer', it.getLayer().getName() if it.getLayer() else '-', 'prev', it.getPrevXY(), 'cur', it.getPoint())
