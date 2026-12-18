#!/bin/bash
# Rebuild all GPU report-side evidence from the prepared GPU environment.
# Run inside WSL from the repository root; it touches only gpu/ evidence/output.
# The v3 routed netlists/SPEFs and the fixed GPU toolchain are expected in the
# prepared /home/ywt/gpu-resignoff and ORFS work trees documented in
# gpu/evidence/GPU-FINAL-REPORT.md and gpu/evidence/handcalc/README.md.
# For the upstream from-APT/Python/OpenROAD installer and P1-P4 runner see
# gpu/sources/scripts/install_and_run_p1_p4.sh; this wrapper does not install
# the GPU-specific Vortex/chipStar/OpenSTA/v3 assets from scratch.
set -euo pipefail
cd /mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu
bash gpu/analysis/scripts/copy_raw_evidence.sh
python3 gpu/analysis/scripts/add_run_provenance.py
if [ "${SKIP_STA_FIELDS:-0}" != "1" ]; then
  bash gpu/analysis/run_sta_fields.sh
fi
python3 gpu/analysis/scripts/handcalc.py
python3 gpu/analysis/scripts/power_abcvf.py
python3 gpu/analysis/scripts/format_variant_study.py
python3 gpu/analysis/scripts/generate_figures.py
python3 gpu/analysis/scripts/build_report.py
echo "GPU report evidence rebuilt."
