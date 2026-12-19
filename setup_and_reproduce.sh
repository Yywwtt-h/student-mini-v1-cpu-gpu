#!/usr/bin/env bash
# One-command entry: (optionally) bootstrap the upstream course toolchain and
# then regenerate/verify all checked evidence.
#
# Usage (Ubuntu/WSL, from repository root):
#   bash setup_and_reproduce.sh            # use existing tools; install if core tools absent
#   bash setup_and_reproduce.sh --install  # force upstream tool setup first
#   SKIP_GPU=1 bash setup_and_reproduce.sh # CPU-side evidence only
#   RUN_CPU_1000=1 bash setup_and_reproduce.sh  # also rebuild/replay CPU 1000-case RTL (long)
#
# Base tools are installed by the repository's upstream non-interactive entry:
#   gpu/sources/scripts/install_and_run_p1_p4.sh --phase setup --yes
# (set COURSE_SKIP_OPENROAD=1 to skip the multi-hour OpenROAD build).
# GPU-specific prepared assets under /home/ywt/gpu-resignoff (Vortex/chipStar/
# OpenSTA/v3 physical netlists, generated VexRiscv/LUT files) are NOT created
# by that upstream installer; when they are absent the evidence stages rebuild
# every CPU-side summary from checked-in raw evidence and skip only the stages
# that require those prepared assets.  When they are present the script also
# runs the GPU evidence/collection stages.  The full pipeline is validated on
# the prepared WSL host; a fully clean GPU toolchain image is not supplied in
# this repository.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
cd "$ROOT"
FORCE_INSTALL=0
if [ "${1:-}" = "--install" ]; then FORCE_INSTALL=1; fi

missing=0
for tool in python3 verilator; do
  if ! command -v "$tool" >/dev/null 2>&1; then missing=1; fi
done
if ! command -v riscv64-unknown-elf-gcc >/dev/null 2>&1; then missing=1; fi

if [ "$FORCE_INSTALL" = "1" ] || [ "$missing" = "1" ]; then
  echo "== bootstrap base tools via upstream installer =="
  INSTALLER="$ROOT/gpu/sources/scripts/install_and_run_p1_p4.sh"
  if [ ! -f "$INSTALLER" ]; then
    echo "upstream installer missing: $INSTALLER" >&2
    exit 1
  fi
  if [ "${COURSE_SKIP_OPENROAD:-0}" != "1" ]; then
    echo "note: set COURSE_SKIP_OPENROAD=1 to skip the hours-long OpenROAD build"
  fi
  bash "$INSTALLER" --phase setup --yes
fi

# Make a freshly installed course venv python available if present; otherwise
# use system python3 (all evidence scripts need only stdlib).
PY=${PYTHON:-python3}
if [ -x "$ROOT/gpu/sources/.venv/bin/python" ]; then
  PY=${PYTHON:-$ROOT/gpu/sources/.venv/bin/python}
fi
PYTHON="$PY" bash "$ROOT/reproduce_all_evidence.sh"
