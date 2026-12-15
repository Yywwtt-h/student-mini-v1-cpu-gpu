# CPU reproduction entry points

This directory will hold the CPU-only one-command reproduction scripts and
version lock file. Existing scripts currently live at their original locations:

- CPU baseline/optimization evidence: `cpu/assets/data/`, `cpu/optimizations/p3-cpu-fast-numeric/`.
- A2 physical flow config/scripts: `cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/config/` and `scripts/`.
- A2 host evidence: `cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/host-2026-12-15/`.

The wrapper entry point will be added after the final CPU A2 netlist/SDF is
closed so that it calls the exact signed-off artifacts rather than temporary
experimental files.
