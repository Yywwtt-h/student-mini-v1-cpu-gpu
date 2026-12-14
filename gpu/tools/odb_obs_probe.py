import sys
import odb

path = sys.argv[1]
db = odb.dbDatabase.create()
odb.read_db(db, path)
dbu = db.getTech().getDbUnitsPerMicron()
block = db.getChip().getBlock()
print('dbInst methods:', [m for m in dir(odb.dbInst) if 'bs' in m.lower() or 'lock' in m.lower()])
print('block obstructions:', len(list(block.getObstructions())))
for o in list(block.getObstructions())[:10]:
    l = o.getTechLayer()
    print('  blocobs', l.getName() if l else None, o.getBBox())
# instance obstructions, if any
cnt = 0
for inst in block.getInsts():
    if inst.getMaster().getName() == 'vortex_sp_64x128_w8' and 'g_banks\\[1\\]' in inst.getName() and 'data_slice\\[5\\]' in inst.getName():
        print('slice5 inst', inst.getName())
        try:
            obs = list(inst.getObstructions())
            print('  inst obstructions', len(obs))
            for o in obs[:6]:
                print('   ', o.getTechLayer().getName() if o.getTechLayer() else None, o.getBBox())
        except Exception as e:
            print('  no inst.getObstructions:', e)
print('grt blockage? layers used by block:')
tech = db.getTech()
print('routing layers:', [l.getName() for l in tech.getLayers() if l.getRoutingLevel() > 0][:8])
