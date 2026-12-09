#!/bin/bash
set -x
ln -sfn /home/ywt/src/OpenRAM /home/ywt/src/openram
cd /home/ywt/src
export PDK_ROOT=/home/ywt/pdk/share/pdk
export OPENRAM_HOME=/home/ywt/src/OpenRAM/compiler
export OPENRAM_TECH=/home/ywt/src/OpenRAM/technology
export PYTHONPATH=/home/ywt/src
python3 -c 'import openram; print("OK", openram.__file__)'
