#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/build_pdk.log 2>&1
set -x
cd /home/ywt/cpu-resignoff/mini/a2/open_pdks/open-pdks-main
./configure --prefix=/home/ywt/pdk --disable-klayout --disable-gf180mcu-pdk
make -j2
make install
echo "BUILD_PDK_DONE $(date -Is)"
