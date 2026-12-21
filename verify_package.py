#!/usr/bin/env python3
"""Verify the integrated student-mini-v1 CPU + GPU package.

Checks (stdlib only):
  1. Every file in PACKAGE-MANIFEST.sha256 exists and matches its SHA-256.
  2. Key evidence-chain anchor files exist and match pinned SHA-256 values.
  3. CPU/GPU result JSON/CSV files satisfy the numbers cited by the scoring report.
  4. Packaged raw-log SHA256SUMS manifests verify (GPU raw + CPU 1000 raw logs).
  5. Package-level integration documents exist.

Usage:
  python3 verify_package.py            # full check, writes PACKAGE-VERIFICATION.json
  python3 verify_package.py --quick    # skip full-tree manifest hashing
"""
from __future__ import annotations

import argparse
import csv
import datetime as _dt
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Checker:
    def __init__(self) -> None:
        self.rows: list[dict] = []

    def check(self, name: str, ok: bool, detail: object = "") -> bool:
        ok = bool(ok)
        self.rows.append({"name": name, "ok": ok, "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" :: {detail}"))
        return ok

    @property
    def failures(self) -> list[dict]:
        return [r for r in self.rows if not r["ok"]]


def parse_manifest(path: Path) -> list[tuple[str, str]]:
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, rel = line.split(None, 1)
        entries.append((digest.lower(), rel.strip().lstrip("*")))
    return entries


def verify_manifest(c: Checker, quick: bool) -> dict:
    manifest = ROOT / "PACKAGE-MANIFEST.sha256"
    entries = parse_manifest(manifest)
    listed = {rel for _, rel in entries}
    missing = []
    mismatched = []
    total_bytes = 0
    if not quick:
        for digest, rel in entries:
            p = ROOT / rel
            if not p.is_file():
                missing.append(rel)
                continue
            total_bytes += p.stat().st_size
            got = sha256_file(p)
            if got != digest:
                mismatched.append({"path": rel, "expected": digest, "actual": got})
    c.check("manifest:entries_present", len(entries) > 0, {"entries": len(entries)})
    c.check("manifest:all_files_exist", not missing, {"missing_count": len(missing), "missing_sample": missing[:10]})
    c.check("manifest:all_sha256_match", not mismatched, {"mismatched_count": len(mismatched), "sample": mismatched[:5]})
    # Extra files not in manifest (other than manifest itself and verification output)
    allowed_extra = {"PACKAGE-MANIFEST.sha256", "PACKAGE-VERIFICATION.json"}
    actual = {
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*")
        if p.is_file() and ".git" not in p.relative_to(ROOT).parts
    }
    extra = sorted(actual - listed - allowed_extra)
    c.check("manifest:no_unlisted_files_outside_git", not extra, {"extra_count": len(extra), "sample": extra[:10]})
    return {"entries": len(entries), "total_bytes_hashed": total_bytes, "quick": quick}


def verify_anchors(c: Checker) -> None:
    anchors = {
        "release/SPEC.json": "d7b8ee7fb1d1f985ab144c9b0207a226d3e4d5b3cef52f9d7924707dfe579e20",
        "release/data/golden/vectors.jsonl": "b96fc48dc57b6792203c39682dc08c51c65187f03c2e8f54444f32892858b974",
        "cpu/assets/data/golden/vectors.jsonl": "b96fc48dc57b6792203c39682dc08c51c65187f03c2e8f54444f32892858b974",
        "cpu/assets/data/records/cpu.jsonl": "36496672bc181855d15a173238ec16e396ec007013a340e1aa9fcc6f953aa6f6",
        "gpu/assets/data/records/gpu.jsonl": "bfb03b3df6b760b400818af8f890701462e971d2e7ecbe38c715cb97925a8fee",
        "cpu/sources/software/student_mini_scalar.c": "9df7244eb3077dca32dec59da773c26f8df2efc1824530144435ab6c0098e37f",
        "cpu/optimizations/p3-cpu-fast-numeric/software/student_mini_scalar.c": "0b14ca3318f37560ae4a6e33d5409e521dd04915aa539d7fb853e0450561071b",
        "gpu/optimizations/p2-gpu-fast-numeric/student_mini_scalar_p2.c": "a2004596927d5fb99971b18d521d815b396157d4f821c9dc7876e13755c9089d",
        "gpu/optimizations/p3-gpu-fast-numeric/patches/0001-p3-gpu-fast-numeric.patch": "b6d538d5f5151d72396896b97925866c0d5538422d67ebd3f6f70cd48a80b096",
        "gpu/optimizations/p2-gpu-fast-numeric/patches/0003-p2-gpu-fast-numeric.patch": "738fcb8d653af2a4f83b10b57e8c2a753abcfdcadb0f07870584cc5f5394cf5f",
        "cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/final-2026-12-16/6_final.v.gz": "1020239dc6dc6a8cda84cae3ed1ce321b68f2124afca4fdcf50a2cfa2f17fc19",
    }
    for rel, expected in anchors.items():
        p = ROOT / rel
        ok = p.is_file()
        got = sha256_file(p) if ok else None
        c.check(f"anchor:{rel}", ok and got == expected, got or "missing")

    docs = [
        "PACKAGE-README.md", "SCORING-REPORT.md", "UNIFIED-EVIDENCE-INDEX.md",
        "EVIDENCE-DISCREPANCIES.md", "GIT-VERSION.txt", "PACKAGE-MANIFEST.sha256",
        "cpu/submission/report/REPORT.md", "gpu/evidence/GPU-FINAL-REPORT.md",
        "release/verify_release.py", "cpu/submission/results/submission_verification.json",
        "cpu/submission/results/a1_a2_evidence.json", "cpu/submission/results/b1_hand_calculations.json",
        "gpu/evidence/handcalc/conditions.json", "gpu/evidence/handcalc/format-variants.json",
    ]
    for rel in docs:
        c.check(f"doc:{rel}", (ROOT / rel).is_file(), rel)


def load_json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def verify_results(c: Checker) -> None:
    # CPU 1000 RTL and routed-gate matrices
    rtl = load_json("cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/cpu-1000-rtl.json")
    gate = load_json("cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/cpu-1000-gate.json")
    a = rtl["all_1000"]
    c.check("cpu_rtl:cases_1000_golden_both_arms",
            a.get("cases") == 1000 and a.get("output_match_baseline_vs_golden") is True
            and a.get("output_match_optimized_vs_golden") is True,
            {"cases": a.get("cases"), "baseline": a.get("output_match_baseline_vs_golden"),
             "optimized": a.get("output_match_optimized_vs_golden")})
    c.check("cpu_rtl:geomean_1.34205",
            abs(a.get("case_weighted_geomean_speedup", 0) - 1.3420476634339902) < 1e-9,
            a.get("case_weighted_geomean_speedup"))
    c.check("cpu_rtl:faster_999_slower_1", a.get("faster_cases") == 999 and a.get("slower_cases") == 1,
            {"faster": a.get("faster_cases"), "slower": a.get("slower_cases")})
    g = gate["all_1000"]
    c.check("cpu_gate:cases_1000_golden_both_arms",
            g.get("cases") == 1000 and g.get("output_match_baseline_vs_golden") is True
            and g.get("output_match_optimized_vs_golden") is True,
            {"cases": g.get("cases")})
    c.check("cpu_gate:geomean_and_netlist",
            abs(g.get("case_weighted_geomean_speedup", 0) - 1.3420476634339902) < 1e-9
            and gate.get("netlist_sha256") == "70ccf7857683a948b32a80602de488075868bb97e2224cf8555d099f4de9e0e0",
            {"geomean": g.get("case_weighted_geomean_speedup"), "netlist": gate.get("netlist_sha256")})
    c.check("cpu_gate:identical_to_rtl_1000", gate["gate_vs_rtl"].get("all_1000_identical") is True,
            gate["gate_vs_rtl"].get("differing_fields"))
    counts: dict[str, int] = {}
    for case in gate["cases"]:
        counts[case["category"]] = counts.get(case["category"], 0) + 1
    c.check("cpu_gate:categories_360_360_180_100",
            counts == {"A2.1_basic_01_12": 360, "A2.2_boundary_13_24": 360,
                       "A2.3_layout_illegal_25_30": 180, "A2.4_protocol_31_plus": 100},
            counts)

    # CPU submission self-check
    sub = load_json("cpu/submission/results/submission_verification.json")
    c.check("cpu_submission:all_pass", sub.get("all_pass") is True,
            {"checks": len(sub.get("checks", [])), "failed": [x["name"] for x in sub.get("checks", []) if not x.get("ok")]})

    # GPU full1000 RTL, gate matrix, raw ordinals
    full = load_json("gpu/optimizations/p2-gpu-fast-numeric/results/full1000-metrics.json")
    s = full["summary"]
    c.check("gpu_rtl:1000_measured_no_mismatch",
            s.get("records_measured") == 1000 and s.get("mismatches") == [] and s.get("class_drift") == [],
            {"measured": s.get("records_measured"), "mismatches": len(s.get("mismatches", [])), "class_drift": len(s.get("class_drift", []))})
    c.check("gpu_rtl:geomean_1.31368",
            abs(s.get("speedup_geomean_all", 0) - 1.3136769244748723) < 1e-9,
            s.get("speedup_geomean_all"))
    gm = load_json("gpu/optimizations/p3-gpu-fast-numeric/results/gate-matrix.json")
    c.check("gpu_gate:1000_complete_0_mismatch_0_race",
            gm.get("total_records") == 1000 and gm.get("all_complete") is True
            and gm.get("total_mismatched_cycles") == 0 and gm.get("total_races") == 0
            and gm.get("optimized_mismatched_cycles") == 0 and gm.get("baseline_mismatched_cycles") == 0,
            {"records": gm.get("total_records"), "complete": gm.get("all_complete"),
             "mismatch": gm.get("total_mismatched_cycles"), "races": gm.get("total_races")})
    c.check("gpu_gate:geomean_1.30768_and_boundary",
            abs(gm.get("speedup_geomean_all", 0) - 1.307681882879317) < 1e-9
            and gm.get("boundary_project_banked_sha256") == "77865a9f6bb178749cf04ae9ae8e3000fffedc8c35a2c166a7d4c84f4389c64d",
            {"geomean": gm.get("speedup_geomean_all"), "boundary": gm.get("boundary_project_banked_sha256")})
    for name in ("opt-final-recon", "base-orig-recon"):
        p = ROOT / "gpu/evidence/raw/gate-matrix" / f"{name}.ordinals.jsonl.gz"
        n = ok = 0
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                n += 1
                if r.get("complete") is True and r.get("exit_code") == 0 and r.get("mismatched_cycles") == 0 and r.get("races") == 0:
                    ok += 1
        c.check(f"gpu_gate_raw:{name}_1000_ok", n == 1000 and ok == 1000, {"rows": n, "ok": ok})

    with (ROOT / "gpu/optimizations/p3-gpu-fast-numeric/results/gate-matrix.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    all_clean = all(
        r["baseline_complete"] == "True" and r["optimized_complete"] == "True"
        and r["baseline_mismatched_cycles"] == "0" and r["optimized_mismatched_cycles"] == "0"
        and r["baseline_races"] == "0" and r["optimized_races"] == "0"
        and r.get("seed") and r.get("input_sha256") and r.get("baseline_trace_sha256") and r.get("optimized_trace_sha256")
        for r in rows
    )
    c.check("gpu_gate_csv:1000_rows_clean_with_seed_input_sha", len(rows) == 1000 and all_clean,
            {"rows": len(rows), "all_clean": all_clean})

    # GPU Nano
    nano = load_json("gpu/optimizations/p3-gpu-fast-numeric/results/native-metrics.json")
    ns = nano["summary"]
    c.check("gpu_nano_rtl:12_questions_geomean_1.30458",
            ns.get("questions_measured") == 12 and ns.get("all_tokens_match") is True
            and ns.get("baseline_and_optimized_all_match_golden") is True
            and abs(ns.get("session_speedup_geomean", 0) - 1.30458334005816) < 1e-9,
            {k: ns.get(k) for k in ("questions_measured", "all_tokens_match", "session_speedup_geomean")})
    ngr = load_json("gpu/optimizations/p3-gpu-fast-numeric/results/nano-gate-replay.json")
    gr = ngr["gate_replay"]
    ver = ngr["verification"]
    c.check("gpu_nano_gate:question_hai_zero_mismatch_same_tokens",
            gr.get("complete") is True and gr.get("mismatched_cycles") == 0 and gr.get("races") == 0
            and gr.get("checked_cycles") == 4511913 and gr.get("gate_tokens") == [23, 52, 109, 4]
            and ver.get("gate_tokens_equal_rtl") is True and ver.get("gate_tokens_match_golden") is True,
            {"checked_cycles": gr.get("checked_cycles"), "mismatch": gr.get("mismatched_cycles"),
             "races": gr.get("races"), "gate_tokens": gr.get("gate_tokens")})

    # CPU A1/A2 evidence summary and power/B1
    ev = load_json("cpu/submission/results/a1_a2_evidence.json")
    base = ev["baseline_cpu_records"]
    c.check("cpu_baseline_records:1000_all_pass",
            base.get("rows") == 1000 and base.get("all_1000_pass") is True,
            {"rows": base.get("rows"), "all_1000_pass": base.get("all_1000_pass")})
    b1 = load_json("cpu/submission/results/b1_hand_calculations.json")
    c.check("cpu_b1_handcalc:present", isinstance(b1, dict) and len(b1) > 0, {"keys": len(b1)})
    cond = load_json("gpu/evidence/handcalc/conditions.json")
    c.check("gpu_conditions:present", isinstance(cond, dict) and len(cond) > 0, {"keys": len(cond)})

    # CPU signoff text anchors
    final = ROOT / "cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/final-2026-12-16"
    sta = (final / "eco_wrapper_sta.log").read_text(encoding="utf-8", errors="replace")
    c.check("cpu_signoff:setup_and_hold_wns_in_log",
            "0.0290318888" in sta or "0.029031888825815883" in sta,
            "contains setup WNS string")
    ant = (final / "final_check_antenna.log").read_text(encoding="utf-8", errors="replace")
    c.check("cpu_signoff:antenna_zero", "CHECK_ANTENNAS_RC=0" in ant, "CHECK_ANTENNAS_RC=0")
    drc = final / "eco_wrapper_drc.rpt"
    c.check("cpu_signoff:drc_report_empty", drc.is_file() and drc.stat().st_size == 0, drc.stat().st_size if drc.exists() else "missing")


def verify_packaged_sha256sums(c: Checker) -> None:
    # GPU raw evidence: relative ./paths
    raw = ROOT / "gpu/evidence/raw"
    bad = []
    n = 0
    for line in (raw / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split(None, 1)
        rel = rel.strip()
        if rel.startswith("./"):
            rel = rel[2:]
        p = raw / rel
        n += 1
        if not p.is_file() or sha256_file(p) != digest.lower():
            bad.append(rel)
    c.check("raw_sha256sums:gpu_evidence_raw", n > 0 and not bad, {"files": n, "bad": bad[:10]})

    # CPU 1000 raw logs: SHA256SUMS contains absolute host paths; resolve by basename in the same raw dir.
    for relsum in (
        "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-rtl/raw",
        "cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/raw",
    ):
        d = ROOT / relsum
        bad = []
        n = 0
        for line in (d / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, host_path = line.split(None, 1)
            name = Path(host_path.strip().replace("\\", "/")).name
            p = d / name
            n += 1
            if not p.is_file() or sha256_file(p) != digest.lower():
                bad.append(name)
        c.check(f"raw_sha256sums:{relsum}", n > 0 and not bad, {"files": n, "bad": bad[:10]})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="skip full-tree manifest hashing")
    ap.add_argument("--out", default="PACKAGE-VERIFICATION.json")
    args = ap.parse_args()

    c = Checker()
    manifest_info = verify_manifest(c, args.quick)
    verify_anchors(c)
    verify_results(c)
    verify_packaged_sha256sums(c)

    result = {
        "schema_version": 1,
        "generated_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
        "tool": "verify_package.py",
        "package_root": str(ROOT),
        "manifest": manifest_info,
        "total_checks": len(c.rows),
        "passed_checks": len(c.rows) - len(c.failures),
        "failed_checks": len(c.failures),
        "all_pass": len(c.failures) == 0,
        "checks": c.rows,
    }
    out = ROOT / args.out
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n{result['passed_checks']}/{result['total_checks']} checks passed; all_pass={result['all_pass']}")
    return 0 if result["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
