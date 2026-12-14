import odb
for n in ('read_db', 'write_db', 'read_lef', 'read_def'):
    print(n, hasattr(odb, n))
print([m for m in dir(odb) if m in ('read_db','write_db','read_lef','read_def','read_verilog')])
