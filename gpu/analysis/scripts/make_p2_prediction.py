#!/usr/bin/env python3
"""Generate the pre-registered per-record P2 prediction JSON before coding."""
import json
import math
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
METRICS = REPO / "gpu/optimizations/p3-gpu-fast-numeric/results/metrics.json"
RECORDS = REPO / "gpu/assets/data/records/gpu.jsonl"
OUT = REPO / "gpu/optimizations/p2-gpu-fast-numeric/prediction.json"


def main():
    metrics = json.loads(METRICS.read_text(encoding="utf-8"))
    vectors = {}
    for line in RECORDS.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            vectors[row["ordinal"]] = row

    rows = []
    for row in metrics["rows"]:
        if row["operator"] != "p2":
            continue
        rec = vectors[row["ordinal"]]
        sh = rec["case"]["shape"]
        n = int(sh.get("length", 0))
        r = int(sh.get("query", 0))
        status = row["expected_status"]
        if status == "OK":
            n_q5 = r * n
            n_exp = 2 * r * max(n - 1, 0)
            saved_instr = 35 * n_q5 + 20 * n_exp
            delta_cycles = 10.71 * saved_instr
        else:
            n_q5 = n_exp = 0
            saved_instr = delta_cycles = 0.0
        base_cycles = row["baseline_cycles"]
        pred_cycles = max(1.0, base_cycles - delta_cycles)
        rows.append(
            dict(
                ordinal=row["ordinal"],
                case_id=row["case_id"],
                scenario=row["scenario"],
                seed=row["seed"],
                input_sha256=row["input_sha256"],
                expected_status=status,
                rows=r,
                n=n,
                splits=sh.get("splits"),
                baseline_cycles=base_cycles,
                baseline_instructions=row["baseline_instructions"],
                n_q5_calls=n_q5,
                n_exp_calls=n_exp,
                predicted_saved_instructions=saved_instr,
                predicted_delta_cycles=delta_cycles,
                predicted_cycles=pred_cycles,
                predicted_speedup=base_cycles / pred_cycles,
            )
        )
    geomean_all = math.exp(sum(math.log(r["predicted_speedup"]) for r in rows) / len(rows))
    ok = [r for r in rows if r["expected_status"] == "OK"]
    geomean_ok = math.exp(sum(math.log(r["predicted_speedup"]) for r in ok) / len(ok))
    payload = dict(
        schema_version=1,
        registered_before_code_change=True,
        parent_commit="5925c85",
        formula="delta_cycles = 10.71 * (35*rows*n + 20*2*rows*(n-1)) for OK records; 0 for error records",
        constants=dict(instructions_per_q5_call=35, instructions_per_exp_call=20,
                       cycles_per_removed_instruction=10.71,
                       fixed_shift_rne_credited_instructions=0),
        baseline_records_sha256="bfb03b3df6b760b400818af8f890701462e971d2e7ecbe38c715cb97925a8fee",
        boundary_project_banked_sha256="bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03",
        predicted_geomean_all=geomean_all,
        predicted_geomean_ok=geomean_ok,
        min_predicted_speedup=min(r["predicted_speedup"] for r in rows),
        max_predicted_speedup=max(r["predicted_speedup"] for r in rows),
        records=rows,
    )
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", OUT, "geomean_all", geomean_all, "geomean_ok", geomean_ok)


if __name__ == "__main__":
    main()
