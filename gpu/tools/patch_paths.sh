#!/bin/bash
set -e
cd /home/ywt/gpu-resignoff/sources/scripts
sed -i 's#/mnt/d/open-soc-ai-labs-vortex-tools#/home/ywt/tools/vortex-tools#g' *.py
sed -i 's#/mnt/d/open-soc-ai-labs-vortex#/home/ywt/src/vortex#g' *.py
mkdir -p /mnt/e/open-soc-ai-labs-temp/persistent-ppa
chmod 777 /mnt/e/open-soc-ai-labs-temp/persistent-ppa
grep -R "vortex-tools" -n run_student_mini_gpu_platform_rtl.py | head -3
grep -R "src/vortex" -n run_student_mini_gpu_platform_rtl.py | head -3
echo PATCH_PATHS_DONE
