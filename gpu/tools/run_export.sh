#!/bin/bash
exec > /home/ywt/gpu-resignoff/logs/export_boundary.log 2>&1
set -x
cd /home/ywt/gpu-resignoff/sources
python3 scripts/export_student_mini_gpu_boundary.py
echo "EXPORT_BOUNDARY_DONE $(date -Is)"
