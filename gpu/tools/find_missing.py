#!/usr/bin/env python3
import pathlib
W = pathlib.Path('/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73/runs')
missing = []
for o in range(1000):
    if any(not (W / f'{o:04d}-c{c}' / 'record.json').is_file() for c in (0,4,7)):
        missing.append(o)
print(len(missing), missing[:100])
