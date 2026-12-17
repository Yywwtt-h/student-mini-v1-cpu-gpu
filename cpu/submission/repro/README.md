# CPU reproduction entry points

Run under WSL/Linux from the repository root:

```bash
bash cpu/submission/repro/run_cpu_audit.sh
```

This regenerates and checks the CPU evidence summaries currently in the
working package:

- `results/evidence_audit.json`
- `results/cpu_power_summary.json`
- `results/a1_a2_evidence.json`
- `results/submission_verification.json`

It verifies the frozen CPU 1000-case baseline records, existing NanoChat
evidence, final A2 physical signoff numbers/logs, model/SDF annotation counts
and archived final A2 artifacts. It does **not** pretend to run the still-open
full 1000-case four-location optimized matrix or the long Icarus SDF 11-token
chat run; those are noted explicitly in the verification output.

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
