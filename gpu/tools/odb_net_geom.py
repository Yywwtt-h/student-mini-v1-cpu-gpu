#!/usr/bin/env python3
import sys
import odb

path = sys.argv[1]
db = odb.dbDatabase.create()
odb.read_db(db, path)
dbu = db.getTech().getDbUnitsPerMicron()
block = db.getChip().getBlock()

for name in ('net13378', 'net50211'):
    net = block.findNet(name)
    print('====', name, 'found', bool(net))
    if not net:
        continue
    for it in net.getITerms():
        inst = it.getInst()
        xy = it.getAvgXY()
        out = it.isOutputSignal()
        lx, ly = inst.getLocation()
        print(f'  {"OUT" if out else "in "} {inst.getName()[-55:]:55s} {it.getMTerm().getName():8s} '
              f'inst@({lx/dbu:.2f},{ly/dbu:.2f}) master={inst.getMaster().getName()}')
    w = net.getWire()
    print('  wire', bool(w), 'length', w.getLength()/dbu if w else None)
    if w:
        lay = {}
        itr = odb.dbWirePathItr()
        itr.begin(w)
        p = odb.dbWirePath()
        s = odb.dbWirePathShape()
        while itr.getNextPath(p):
            while itr.getNextShape(s):
                sh = s.shape
                l = sh.getTechLayer()
                n = l.getName() if l else '?'
                d = max(sh.getBox().dx(), sh.getBox().dy()) / dbu
                lay[n] = lay.get(n, 0.0) + d
        print('  wire length per layer', {k: round(v, 1) for k, v in lay.items()})
