#!/bin/bash
set -e
cd /home/ywt/gpu-resignoff/sources/scripts
sed -i 's#/mnt/e/open-soc-ai-labs-temp/persistent-ppa/matrix.lock#/home/ywt/gpu-resignoff/build/matrix.lock#g' *.py
grep -R "matrix.lock" -n export_student_mini_gpu_boundary.py prepare_student_mini_gpu_physical.py 2>/dev/null | head
touch /home/ywt/gpu-resignoff/build/matrix.lock
chown -R ywt:ywt /home/ywt/gpu-resignoff
echo PATCH_LOCK_DONE
