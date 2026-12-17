# GPU analysis/reproduction scripts

These scripts produce the report-side evidence added on 2026-12-18. They are GPU-only and never modify CPU files.

## Reproduce

In a prepared WSL environment with the GPU v3 top/block routed netlists, the sky130 Liberty file and `/home/ywt/.local/bin/sta` (OpenSTA 3.1.0) available:

```bash
SKIP_STA_FIELDS=1 bash gpu/analysis/reproduce_gpu_evidence.sh   # skip the ~20-min STA fields re-run when sta-fields.rpt is already present
# or without SKIP_STA_FIELDS=1 to regenerate sta-fields.rpt from v3 netlists+SPEFs
```

Individual steps:

```bash
bash gpu/analysis/run_sta_fields.sh                 # v3 detailed per-stage fields report
bash gpu/analysis/scripts/copy_raw_evidence.sh      # raw log/summary copies + SHA256SUMS
python3 gpu/analysis/scripts/add_run_provenance.py  # seed/input metadata on existing result JSON
python3 gpu/analysis/scripts/handcalc.py            # B1.1 logical effort + B1.2 Elmore
python3 gpu/analysis/scripts/power_abcvf.py         # B1.3 alpha*C*V^2*f
python3 gpu/analysis/scripts/generate_figures.py    # B4.1 SVG figures
python3 gpu/analysis/scripts/build_report.py        # consolidated GPU-FINAL-REPORT.md
```

Inputs and hashes are listed in `gpu/evidence/handcalc/README.md`. The prepared environment provenance (versions/bindings) remains in the existing GPU evidence JSON files; this wrapper does not install OpenROAD or recreate the frozen build environment from scratch.
