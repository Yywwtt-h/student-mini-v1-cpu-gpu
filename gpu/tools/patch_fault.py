#!/usr/bin/env python3
from pathlib import Path
p = Path('/home/ywt/gpu-resignoff/sources/scripts/prepare_student_mini_gpu_fault.py')
s = p.read_text()
old = "HIPCC_FLAGS += -O2 -ffp-contract=off -fno-builtin -fno-builtin-abs -fno-builtin-labs"
new = ("HIPCC_FLAGS += -O2 -ffp-contract=off -fno-builtin -fno-builtin-abs -fno-builtin-labs "
       "-isystem /usr/include/c++/15 -isystem /usr/include/x86_64-linux-gnu/c++/15 "
       "-L/usr/lib/gcc/x86_64-linux-gnu/15")
if old not in s:
    raise SystemExit('pattern not found')
p.write_text(s.replace(old, new))
print('patched fault prepare')
