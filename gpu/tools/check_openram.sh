#!/bin/bash
set -x
PDK=/home/ywt/pdk/share/pdk
[ -f "$PDK/sky130A/libs.tech/magic/sky130A.magicrc" ] && echo MAGICRC_OK || echo MAGICRC_MISSING
[ -f "$PDK/sky130A/libs.tech/netgen/setup.tcl" ] && echo NETGENRC_OK || echo NETGENRC_MISSING
export PDK_ROOT=$PDK
export OPENRAM_HOME=/home/ywt/src/OpenRAM/compiler
export OPENRAM_TECH=/home/ywt/src/OpenRAM/technology
export PYTHONPATH=/home/ywt/src/OpenRAM/compiler:/home/ywt/src/OpenRAM
python3 - <<'EOF'
import openram
print("OPENRAM_IMPORT_OK", openram.__file__)
EOF
