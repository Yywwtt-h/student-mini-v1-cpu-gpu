import odb
print('odb funcs:', [m for m in dir(odb) if not m.startswith('_') and ('read' in m.lower() or 'write' in m.lower() or 'db' in m.lower())][:60])
print('DB methods:', [m for m in dir(odb.dbDatabase) if 'ead' in m or 'rite' in m])
print('Lib methods:', [m for m in dir(odb.dbLib) if 'aster' in m or 'etM' in m])
print('has dbBox.destroy:', hasattr(odb.dbBox, 'destroy'))
