#!/usr/bin/env python3
"""Inspect macro masters and the offending instance/net in a routed block ODB."""
import sys
import odb

MACROS = {'vortex_dp_80x64_w4', 'vortex_sp_32x256_w1', 'vortex_sp_32x512_w4',
          'vortex_sp_32x1024_w4', 'vortex_sp_64x128_w8', 'vortex_sp_128x128_w16'}

path = sys.argv[1]
db = odb.dbDatabase.create()
odb.read_db(db, path)
dbu = db.getTech().getDbUnitsPerMicron()
block = db.getChip().getBlock()

print('== masters')
for lib in db.getLibs():
    for m in lib.getMasters():
        if m.getName() not in MACROS:
            continue
        obs = list(m.getObstructions())
        lay = {}
        for b in obs:
            l = b.getTechLayer()
            lay[l.getName() if l else '?'] = lay.get(l.getName() if l else '?', 0) + 1
        pinlay = {}
        internal = 0
        for mt in m.getMTerms():
            for mp in mt.getMPins():
                for b in mp.getGeometry():
                    l = b.getTechLayer()
                    n = l.getName() if l else '?'
                    pinlay[n] = pinlay.get(n, 0) + 1
                    if 0.62 * dbu <= b.yMin() and b.yMax() <= m.getHeight() - 0.62 * dbu:
                        internal += 1
        print(f'{m.getName():22s} obs={lay} pin={pinlay} internal_pin_boxes={internal}')

print('== instances of interest')
for inst in block.getInsts():
    n = inst.getName()
    if 'g_data_slice[5]' in n or 'g_data_slice[0]' in n:
        m = inst.getMaster()
        if m.getName() in MACROS:
            x, y = inst.getLocation()
            o = inst.getOrient()
            bb = inst.getBBox()
            print(f'{n[-60:]:60s} {m.getName():20s} at {x/dbu:.2f},{y/dbu:.2f} {o.getName()} bbox {bb.xMin()/dbu:.2f},{bb.yMin()/dbu:.2f}-{bb.xMax()/dbu:.2f},{bb.yMax()/dbu:.2f}')

for netname in ('macro_rdata[0]', 'macro_rdata[3]', 'net69464'):
    net = None
    for n in block.getNets():
        if n.getName().endswith(netname):
            net = n
            break
    print('== net', netname, 'found', net.getName() if net else None)
    if not net:
        continue
    for it in net.getITerms():
        x, y = it.getAvgXY()
        print(f'  iterm {it.getInst().getName()[-50:]:50s} {it.getMTerm().getName():10s} {x/dbu:.2f},{y/dbu:.2f}')
    w = net.getWire()
    if w:
        it = odb.dbWireOpIt_create(w) if hasattr(odb, 'dbWireOpIt_create') else None
        try:
            it = odb.dbWireOpIt(w, False)
        except Exception as e:
            print('  wire iterator:', e)
