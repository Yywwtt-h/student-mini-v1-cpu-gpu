#!/bin/bash
cd /home/ywt/gpu-resignoff/sources/scripts
grep -n "gpu\|GPU" assemble_student_mini_release.py | head -40
echo === head
sed -n '1,30p' assemble_student_mini_release.py
