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
print('master size', m64.getWidth()/dbu, m64.getHeight()/dbu)
print('met2 OBS:')
for b in m64.getObstructions():
    l = b.getTechLayer()
    if l and l.getName() == 'met2':
        print(' ', b.xMin()/dbu, b.yMin()/dbu, b.xMax()/dbu, b.yMax()/dbu)

print('== g_banks[1] 64x128 instances (bbox)')
boxes = []
for inst in block.getInsts():
    if inst.getMaster().getName() != 'vortex_sp_64x128_w8':
        continue
    n = inst.getName()
    if 'g_banks\\[1\\]' not in n:
        continue
    bb = inst.getBBox()
    boxes.append((bb.xMin()/dbu, bb.yMin()/dbu, bb.xMax()/dbu, bb.yMax()/dbu, n))
for x0, y0, x1, y1, n in sorted(boxes):
    print(f'  {x0:9.2f} {y0:9.2f} {x1:9.2f} {y1:9.2f}  slice={n.split("data_slice")[-1][:6]} {n[-30:]}')

# overlap check
def ov(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
ovl = 0
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        if ov(boxes[i][:4], boxes[j][:4]):
            ovl += 1
            if ovl < 6:
                print('OVERLAP', boxes[i][4][-30:], boxes[j][4][-30:])
print('overlaps', ovl, 'instances', len(boxes))
