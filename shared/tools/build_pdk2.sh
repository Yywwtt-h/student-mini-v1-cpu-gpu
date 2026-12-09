#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/build_pdk2.log 2>&1
set -x
mkdir -p /home/ywt/pdk/staging /home/ywt/pdk/share/pdk
cd /home/ywt/cpu-resignoff/mini/a2/open_pdks/open-pdks-main/sky130
make -j2 all-A
make install-A
echo "BUILD_PDK2_DONE $(date -Is)"
