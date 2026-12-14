import odb
print('dbNet methods:', [m for m in dir(odb.dbNet) if 'ayer' in m or 'Wire' in m or 'Guide' in m or 'ign' in m])
print('dbWire methods:', [m for m in dir(odb.dbWire) if not m.startswith('_')])
print('dbWireOpIt exists:', hasattr(odb, 'dbWireOpIt'))
print('dbWireDecoder:', [m for m in dir(odb) if 'Wire' in m][:20])
