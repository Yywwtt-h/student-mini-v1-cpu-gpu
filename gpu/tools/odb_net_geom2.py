#!/usr/bin/env python3
import sys
import odb

path = sys.argv[1]
names = sys.argv[2:]
db = odb.dbDatabase.create()
odb.read_db(db, path)
dbu = db.getTech().getDbUnitsPerMicron()
block = db.getChip().getBlock()
for name in names:
    net = block.findNet(name)
    print('====', name, bool(net))
    if not net:
        continue
    for it in net.getITerms():
        inst = it.getInst()
        lx, ly = inst.getLocation()
        print(f'  {"OUT" if it.isOutputSignal() else "in "} {inst.getName()[-50:]:50s} {it.getMTerm().getName():8s} @({lx/dbu:.1f},{ly/dbu:.1f}) {inst.getMaster().getName()}')
    w = net.getWire()
    if w:
        lay = {}
        itr = odb.dbWirePathItr(); itr.begin(w)
        p = odb.dbWirePath(); s = odb.dbWirePathShape()
        while itr.getNextPath(p):
            while itr.getNextShape(s):
                sh = s.shape; l = sh.getTechLayer()
                n = l.getName() if l else '?'
                lay[n] = lay.get(n, 0.0) + max(sh.getBox().dx(), sh.getBox().dy()) / dbu
        print('  length', round(w.getLength()/dbu, 1), 'per layer', {k: round(v, 1) for k, v in lay.items()})
