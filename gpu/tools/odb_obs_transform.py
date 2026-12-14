import sys
import odb

path = sys.argv[1]
db = odb.dbDatabase.create()
odb.read_db(db, path)
dbu = db.getTech().getDbUnitsPerMicron()
block = db.getChip().getBlock()

m = None
for lib in db.getLibs():
    m = lib.findMaster('vortex_sp_64x128_w8')
    if m:
        break
for inst in block.getInsts():
    if inst.getMaster().getName() != 'vortex_sp_64x128_w8':
        continue
    n = inst.getName()
    if 'g_banks\\[1\\]' not in n or ('data_slice\\[5\\]' not in n and 'data_slice\\[0\\]' not in n):
        continue
    t = inst.getTransform()
    x, y = inst.getLocation()
    print('INST', n[-40:], 'loc', x/dbu, y/dbu, 'orient', inst.getOrient(), 'bbox',
          [v/dbu for v in (inst.getBBox().xMin(), inst.getBBox().yMin(), inst.getBBox().xMax(), inst.getBBox().yMax())])
    for b in m.getObstructions():
        l = b.getTechLayer()
        if l and l.getName() == 'met2':
            r = b.getBox()
            t.apply(r)
            print('  met2 OBS master', [v/dbu for v in (b.getBox().xMin(), b.getBox().yMin(), b.getBox().xMax(), b.getBox().yMax())])
            print('  met2 OBS placed', [v/dbu for v in (r.xMin(), r.yMin(), r.xMax(), r.yMax())])
