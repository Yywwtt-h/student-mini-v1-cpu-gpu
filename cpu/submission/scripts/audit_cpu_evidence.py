#!/usr/bin/env python3
"""Audit the CPU-side evidence shipped in cpu/ against the course checklist.

The script is deliberately read-only for the source tree: it reads CPU assets,
optimization artifacts and the A2 results/status, and writes a JSON inventory
under cpu/submission/results/.
"""
from __future__ import annotations

import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load_jsonl(path: Path):
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def category_of(case_id: str, scenario: str) -> str:
    digits = "".join(ch for ch in case_id if ch.isdigit())
    if digits:
        n = int(digits[-2:]) if len(digits) >= 2 else int(digits)
        if 1 <= n <= 12:
            return "A2.1_basic_01_12"
        if 13 <= n <= 24:
            return "A2.2_boundary_13_24"
        if 25 <= n <= 30:
            return "A2.3_layout_illegal_25_30"
        if n >= 31:
            return "A2.4_protocol_31_plus"
    if scenario in {"minimum", "maximum", "half"}:
        return "A2.2_boundary_13_24"
    return "unclassified"


def main() -> None:
    data_dir = ROOT / "cpu" / "assets" / "data"
    records_path = data_dir / "records" / "cpu.jsonl"
    golden_path = data_dir / "golden" / "vectors.jsonl"
    nano_path = data_dir / "nano" / "sessions.json"
    metrics_path = ROOT / "cpu" / "optimizations" / "p3-cpu-fast-numeric" / "results" / "metrics.json"

    records = load_jsonl(records_path)
    golden = load_jsonl(golden_path)

    def summarize_records(rows):
        by_op = collections.Counter()
        by_seed = collections.Counter()
        by_scenario = collections.Counter()
        by_status = collections.Counter()
        by_backend = collections.Counter()
        by_category = collections.Counter()
        case_ids = set()
        pairs = set()
        statuses_by_case = collections.defaultdict(set)
        for r in rows:
            case = r.get("case", {})
            cid = case.get("id", "?")
            op = case.get("operator", r.get("operator", "?"))
            seed = r.get("seed")
            scenario = case.get("scenario", "?")
            backend = r.get("observation", {}).get("backend") or r.get("backend")
            status = r.get("status", "?")
            by_op[op] += 1
            by_seed[seed] += 1
            by_scenario[scenario] += 1
            by_status[status] += 1
            by_backend[backend] += 1
            by_category[category_of(cid, scenario)] += 1
            case_ids.add(cid)
            pairs.add((cid, seed, op))
            statuses_by_case[(cid, seed)].add(status)
        return {
            "rows": len(rows),
            "unique_cases": len(case_ids),
            "unique_case_seed_pairs": len(statuses_by_case),
            "unique_case_seed_op_keys": len(pairs),
            "by_operator": dict(sorted(by_op.items())),
            "by_seed": {str(k): v for k, v in sorted(by_seed.items(), key=lambda kv: str(kv[0]))},
            "by_scenario": dict(sorted(by_scenario.items())),
            "by_status": dict(sorted(by_status.items())),
            "by_backend": dict(sorted(by_backend.items())),
            "by_checklist_category": dict(sorted(by_category.items())),
            "all_pass": bool(rows) and all(r.get("status") == "PASS" for r in rows),
        }

    rec_summary = summarize_records(records)

    golden_ops = collections.Counter()
    golden_cases = set()
    golden_scenarios = collections.Counter()
    golden_seeds = collections.Counter()
    for g in golden:
        c = g.get("case", {})
        golden_ops[c.get("operator", "?")] += 1
        golden_cases.add(c.get("id", "?"))
        golden_scenarios[c.get("scenario", "?")] += 1
        golden_seeds[g.get("seed")] += 1
    golden_summary = {
        "rows": len(golden),
        "unique_cases": len(golden_cases),
        "by_operator": dict(sorted(golden_ops.items())),
        "by_scenario": dict(sorted(golden_scenarios.items())),
        "by_seed": {str(k): v for k, v in sorted(golden_seeds.items(), key=lambda kv: str(kv[0]))},
    }

    nano = json.loads(nano_path.read_text(encoding="utf-8"))
    sessions = nano.get("cpu", {}).get("sessions", [])
    nano_summary = {
        "sessions": len(sessions),
        "pass": sum(1 for s in sessions if s.get("status") == "PASS"),
        "token_match": sum(1 for s in sessions if s.get("tokens") == s.get("expected_tokens")),
        "backends": dict(collections.Counter(s.get("backend") for s in sessions)),
        "domains": dict(sorted(collections.Counter(s.get("domain") for s in sessions).items())),
        "questions": [
            {
                "index": s.get("index"),
                "question": s.get("question"),
                "domain": s.get("domain"),
                "tokens": s.get("tokens"),
                "expected_tokens": s.get("expected_tokens"),
                "status": s.get("status"),
                "backend": s.get("backend"),
            }
            for s in sessions
        ],
    }

    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.is_file() else None

    a2_root = ROOT / "cpu" / "optimizations" / "p3-cpu-fast-numeric" / "physical-cpu" / "a2"
    paths_checked = [
        "release/SPEC.json",
        "cpu/assets/data/records/cpu.jsonl",
        "cpu/assets/data/golden/vectors.jsonl",
        "cpu/assets/data/nano/sessions.json",
        "cpu/assets/data/nano/model-card.json",
        "cpu/assets/data/summary/physical.json",
        "cpu/assets/power",
        "cpu/assets/physical",
        "cpu/optimizations/p3-cpu-fast-numeric/results/metrics.json",
        "cpu/optimizations/p3-cpu-fast-numeric/results/host-preflight-12of12.json",
        "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json",
        "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/provenance.json",
        "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw/SHA256SUMS",
        "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/cpu-1000-gate.json",
        "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/provenance.json",
        "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/raw/SHA256SUMS",
        "cpu/optimizations/p3-cpu-fast-numeric/interactive/results/open-probes-cpu.json",
        "cpu/optimizations/p3-cpu-fast-numeric/interactive/tools/chat_probes.py",
        "cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_rtl.sh",
        "cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_gate.sh",
        "cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/STATUS.md",
        "cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/sim/icarus-sdf-boot-prefix.log",
        "cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/scripts/verify_sdf_sim.py",
        "cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/scripts/adapt_sdf_for_icarus.py",
        "cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/scripts/build_sdf_sim.py",
    ]
    inventory = []
    for rel in paths_checked:
        p = ROOT / rel
        inventory.append(
            {
                "path": rel,
                "exists": p.exists(),
                "is_dir": p.is_dir(),
                "size": None if p.is_dir() or not p.exists() else p.stat().st_size,
                "sha256": sha256(p) if p.is_file() and p.stat().st_size <= 8 * 1024 * 1024 else None,
            }
        )

    out = {
        "scope": "CPU side only; GPU evidence is maintained separately.",
        "generated_by": "cpu/submission/scripts/audit_cpu_evidence.py",
        "test_results": {
            "optimized_rtl": rec_summary,
            "golden": golden_summary,
        },
        "nanochat": nano_summary,
        "optimization_metrics": metrics,
        "a2_results_present": {
            "host_2026_12_15_readme": str(
                (a2_root / "results" / "host-2026-12-15" / "README.md").relative_to(ROOT)
            ),
            "host_status": str((a2_root / "STATUS.md").relative_to(ROOT)),
        },
        "inventory": inventory,
    }
    out_dir = ROOT / "cpu" / "submission" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "evidence_audit.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "records": rec_summary,
        "golden": golden_summary,
        "nanochat": {k: v for k, v in nano_summary.items() if k != "questions"},
        "metrics_present": metrics is not None,
        "output": str(out_path),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
