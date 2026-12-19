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
python3 gpu/analysis/scripts/generate_figures.py    # B4.1 SVG figures (6 including P2 prediction vs measured)
python3 gpu/analysis/scripts/build_report.py        # consolidated GPU-FINAL-REPORT.md
```

Repo-wide combined entry: `bash setup_and_reproduce.sh` (optionally runs the upstream `gpu/sources/scripts/install_and_run_p1_p4.sh --phase setup --yes` when base tools are absent, then `reproduce_all_evidence.sh`; `SKIP_GPU=1` for CPU only, `RUN_CPU_1000=1` for CPU 1000-case RTL, `RUN_HEAVY=1` for long GPU RTL replay). GPU-specific asset preparation is still required as documented below; on a host without `/home/ywt/gpu-resignoff` the GPU stages are skipped explicitly while CPU evidence still regenerates/verifies.

Unified GPU reproduction entry (prepared WSL environment):

```bash
bash gpu/analysis/reproduce_gpu_all.sh evidence   # raw copies + handcalc + figures + report
bash gpu/analysis/reproduce_gpu_all.sh collect    # re-collect P2 340/full1000 + Native Nano 12/open metrics
bash gpu/analysis/reproduce_gpu_all.sh p2-run     # rebuild/run P2 340 records x classes 0/4/7 (long)
bash gpu/analysis/reproduce_gpu_all.sh nano-build # build Native Nano missing prompt-length kernels (long)
bash gpu/analysis/reproduce_gpu_all.sh nano-run   # run Native Nano 12 frozen + open question RTL (long)
```

For open-question host golden generation, `export_native_open_image.py`
expects `ml_dtypes` under `/home/ywt/gpu-resignoff/pylibs`
(`pip3 install --target /home/ywt/gpu-resignoff/pylibs ml_dtypes`) and injects
the missing `deepseek_v32.Status` stub itself; it uses the deployed `ptq.npz`.

P2 fast-numeric RTL reproduction (prepared WSL environment):

```bash
bash gpu/optimizations/p2-gpu-fast-numeric/tools/build_p2_rtl.sh
# repeat shards 0..3 (resumable)
bash gpu/optimizations/p2-gpu-fast-numeric/tools/run_p2_rtl.sh 0 4
W=$(cat /home/ywt/gpu-resignoff/p2-gpu-work.txt)
python3 gpu/optimizations/p2-gpu-fast-numeric/tools/collect_p2_provenance.py --work "$W"
python3 gpu/optimizations/p2-gpu-fast-numeric/tools/collect_p2_metrics.py \
  --work "$W" --records gpu/assets/data/records/gpu.jsonl \
  --vectors /home/ywt/gpu-resignoff/sources/data/golden/vectors.jsonl \
  --prediction gpu/optimizations/p2-gpu-fast-numeric/prediction.json \
  --out-dir gpu/optimizations/p2-gpu-fast-numeric/results
# when all 1000 records exist in the work tree:
python3 gpu/optimizations/p2-gpu-fast-numeric/tools/collect_p2_full1000.py --work "$W"
```

The repository also contains the upstream installer/runner
`gpu/sources/scripts/install_and_run_p1_p4.sh` (APT + pinned Python +
locked source + OpenROAD/SKY130 setup and P1–P4 golden/RTL/PPA runs). This
analysis wrapper and the P2/P3 GPU scripts assume the prepared GPU WSL
environment (Vortex/chipStar/OpenSTA/v3 physical assets); they do not install
those GPU-specific tools from a clean machine.

Inputs and hashes are listed in `gpu/evidence/handcalc/README.md`. The prepared environment provenance (versions/bindings) remains in the existing GPU evidence JSON files; this wrapper does not install OpenROAD or recreate the frozen build environment from scratch.
