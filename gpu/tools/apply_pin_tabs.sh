#!/bin/bash
set -x
python3 - <<'EOF'
import pathlib
p = pathlib.Path('/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/promote_macro_pins.py')
s = p.read_text()
s = s.replace("    if 'LAYER met4 ;\\n         RECT' in text and 'PIN_TAB_PROMOTED' in text:\n        return 0",
              "    if 'PIN_TAB_PROMOTED' in text:\n        return 0")
p.write_text(s)
print('fixed marker check')
EOF
python3 /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/tools/promote_macro_pins.py
grep -c 'PIN_TAB_PROMOTED' /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/*/*.lef
grep -n 'PIN din0\[0\]' -A18 /home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/vortex_sp_64x128_w8/vortex_sp_64x128_w8.lef | head -22
