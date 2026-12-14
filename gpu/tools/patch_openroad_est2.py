#!/usr/bin/env python3
import pathlib
p = pathlib.Path('/home/ywt/src/orfs-clean-aabf2a/tools/OpenROAD/src/est/src/MakeWireParasitics.cpp')
s = p.read_text()
if 'student_mini_est_null_guard_cut' in s:
    print('already patched')
    raise SystemExit(0)
old = ("                                         int num_cuts) const\n"
       "{\n"
       "  double res = 0.0;\n")
new = ("                                         int num_cuts) const\n"
       "{\n"
       "  if (cut_layer == nullptr) { return 0.0; } // student_mini_est_null_guard_cut\n"
       "  double res = 0.0;\n")
if old not in s:
    raise SystemExit('getCutLayerRes pattern not found')
p.write_text(s.replace(old, new, 1))
print('patched getCutLayerRes null guard')
