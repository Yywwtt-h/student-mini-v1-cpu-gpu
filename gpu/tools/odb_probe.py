import odb
print('MPin methods:', [m for m in dir(odb.dbMPin) if not m.startswith('_')])
print('MTerm methods:', [m for m in dir(odb.dbMTerm) if not m.startswith('_')])
print('Box methods:', [m for m in dir(odb.dbBox) if not m.startswith('_')])
print('Master methods:', [m for m in dir(odb.dbMaster) if not m.startswith('_')])
