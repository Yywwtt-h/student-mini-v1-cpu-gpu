import sys
import odb

path = sys.argv[1]
db = odb.dbDatabase.create()
odb.read_db(db, path)
block = db.getChip().getBlock()
print('block minRoutingLayer', block.getMinRoutingLayer(), 'maxRoutingLayer', block.getMaxRoutingLayer())
print('block minLayerForClock', block.getMinLayerForClock(), 'maxLayerForClock', block.getMaxLayerForClock())
for lib in db.getLibs():
    m = lib.findMaster('vortex_sp_64x128_w8')
    if m:
        obs = {}
        for b in m.getObstructions():
            l = b.getTechLayer()
            obs.setdefault(l.getName() if l else '?', []).append(b.getRoutingLevel() if hasattr(b, 'getRoutingLevel') else None)
        print('master obs', {k: len(v) for k, v in obs.items()})
        break
