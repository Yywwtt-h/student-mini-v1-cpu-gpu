import re

D = '/home/ywt/src/orfs-clean-aabf2a/flow/results/sky130hd/vortex_physical_top_q1/student-mini-gpu-block-q1_LR/6_final.def'
targets = ['g_data_slice\\[0\\].data_store.g_asic.sp_ram_asic.macro_rdata\\[%d\\]' % i
           for i in (0, 3, 8, 11, 14, 38)] + ['net69464']
want = set(targets)
found = {}
with open(D, errors='replace') as f:
    for line in f:
        if not line.startswith('    - '):
            continue
        hit = None
        for t in want:
            if t in line:
                hit = t
                break
        if hit:
            found.setdefault(hit, []).append(line.strip()[:0])
            found[hit][-1] = line.strip()
if not found:
    print('none found; dumping nets containing macro_rdata sample')
for t in targets:
    lines = found.get(t, [])
    ant = sum('ANTENNA' in l for l in lines)
    print(f'{t[-28:]:30s} defs={len(lines)} with_antenna={ant}')
    if lines:
        print('   ', lines[0][:180])
