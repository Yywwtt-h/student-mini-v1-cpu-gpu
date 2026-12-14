import sys
import odb

path = sys.argv[1]
db = odb.dbDatabase.create()
odb.read_db(db, path)
dbu = db.getTech().getDbUnitsPerMicron()
tech = db.getTech()
print('== tech routing levels')
for l in tech.getLayers():
    try:
        rl = l.getRoutingLevel()
    except Exception:
        rl = None
    if rl:
        print(f'  {l.getName():6s} routingLevel={rl} dir={l.getDirection().getString() if hasattr(l.getDirection(),"getString") else l.getDirection()}')

m = None
for lib in db.getLibs():
    m = lib.findMaster('vortex_sp_64x128_w8')
    if m:
        break
print('== 64x128 OBS routing levels')
for b in m.getObstructions():
    l = b.getTechLayer()
    if l and l.getName() in ('met1', 'met2', 'met3', 'met4'):
        print(f'  {l.getName()} routingLevel={l.getRoutingLevel()} box={b.xMin()/dbu},{b.yMin()/dbu},{b.xMax()/dbu},{b.yMax()/dbu}')
    if l and l.getName() == 'met3':
        break
