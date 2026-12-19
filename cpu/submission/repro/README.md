# CPU reproduction entry points

Run under WSL/Linux from the repository root:

```bash
# one-command bootstrap + reproduce/audit (installs base tools if missing):
bash setup_and_reproduce.sh
# CPU-only check:
SKIP_GPU=1 bash setup_and_reproduce.sh
# manual/audit-only entries:
bash cpu/submission/repro/run_cpu_audit.sh
SKIP_GPU=0 bash reproduce_all_evidence.sh
# optional full CPU 1000-case RTL replay (build ~2 min/arm, run ~2 min/arm):
RUN_CPU_1000=1 SKIP_GPU=1 bash reproduce_all_evidence.sh
# optional heavy GPU RTL replay (long):
RUN_HEAVY=1 bash reproduce_all_evidence.sh
```

`setup_and_reproduce.sh` is the top-level one-command entry: if python3
/ verilator / riscv64-unknown-elf-gcc are missing it invokes the upstream
non-interactive installer `gpu/sources/scripts/install_and_run_p1_p4.sh
--phase setup --yes` (set `COURSE_SKIP_OPENROAD=1` to skip the hours-long
OpenROAD build), then runs `reproduce_all_evidence.sh`.

The combined entry `reproduce_all_evidence.sh` calls this CPU audit (which
re-verifies the raw 1000-case transcripts with `analyze_cpu_1000_rtl.py`), the
ablation seed/input metadata script when the frozen image is present, B1 hand
calculation (locating the sky130 liberty file automatically or using
`LIBERTY=...`; otherwise keeps the checked-in JSON), optional CPU 1000 RTL
replay (`RUN_CPU_1000=1`), and (unless `SKIP_GPU=1`) the GPU
evidence/collection stages. GPU-specific Vortex/chipStar/OpenSTA/v3 assets
still require the prepared WSL environment documented in `gpu/README.md` and
`gpu/analysis/README.md`; when absent, GPU stages are skipped with an explicit
message while CPU stages still complete. The CPU 1000-case replay additionally
needs the generated `VexRiscv_Full_4k.v` and two LUT `.mem` files from a
prepared CPU WSL workspace (documented in
`cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_rtl.sh`). These
entries were validated on the prepared WSL host; a fully clean GPU asset image
is not included in this repository.

This regenerates and checks the CPU evidence summaries currently in the
working package:

- `results/evidence_audit.json`
- `results/cpu_power_summary.json`
- `results/a1_a2_evidence.json`
- `results/submission_verification.json`
- `cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json`

It verifies the frozen CPU 1000-case baseline records, the optimized RTL
1000-case golden match/geomean, existing NanoChat evidence, final A2 physical
signoff numbers/logs, model/SDF annotation counts and archived final A2
artifacts. It does **not** pretend to run the still-open routed-netlist
1000-case matrices or the long Icarus SDF 11-token chat run; those are noted
explicitly in the verification output.

Report B1 hand calculations and figures can be regenerated with:

```bash
python3 cpu/submission/scripts/b1_hand_calc.py \
  --liberty /path/to/sky130_fd_sc_hd__tt_025C_1v80.lib
python3 cpu/submission/scripts/make_report_figures.py
```

Final A2 physical flow configs/scripts are under
`cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/config/` and
`.../scripts/`; final artifacts and logs are in
`.../a2/results/final-2026-12-16/` (compressed artifacts) and on host in
`/home/ywt/cpu-resignoff/a2/backup_wrapperfix/` (raw artifacts, after the
SRAM-wrapper functional ECO).
