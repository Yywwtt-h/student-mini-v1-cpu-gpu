import sys
import odb

path = sys.argv[1]
db = odb.dbDatabase.create()
odb.read_db(db, path)
block = db.getChip().getBlock()
seen = set()
for inst in block.getInsts():
    m = inst.getMaster()
    if m.getName() not in seen and m.getName().startswith('vortex_sp_64'):
        seen.add(m.getName())
        print('master', m.getName(), 'type', m.getType().getString() if hasattr(m.getType(), 'getString') else m.getType(),
              'isBlock', m.isBlock(), 'inst.isBlock', inst.isBlock())
    if inst.getMaster().getName() == 'vortex_sp_64x128_w8' and 'data_slice\\[5\\]' in inst.getName():
        print('slice5 isBlock', inst.isBlock(), 'status', inst.getPlacementStatus())
