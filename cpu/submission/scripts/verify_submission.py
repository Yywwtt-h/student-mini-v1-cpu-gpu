#!/usr/bin/env python3
"""One-command CPU evidence sanity check for the course submission."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
A2 = ROOT / "cpu" / "optimizations" / "p3-cpu-fast-numeric" / "physical-cpu" / "a2"
FINAL = A2 / "results" / "final-2026-12-16"


def check(name, ok, detail):
    return {"name": name, "ok": bool(ok), "detail": detail}


def main():
    checks = []
    artifacts = [
        "6_final.v.gz", "6_final.sdf.gz", "6_final.spef.gz",
        "6_final.def.gz", "6_final.sdc",
    ]
    for name in artifacts:
        p = FINAL / name
        checks.append(check(f"artifact:{name}", p.is_file() and p.stat().st_size > 0,
                            str(p.relative_to(ROOT))))

    sta = (FINAL / "eco_wrapper_sta.log").read_text(encoding="utf-8", errors="replace")
    m_set = re.search(r"WORST_SETUP=([-0-9.eE]+)", sta)
    m_hold = re.search(r"WORST_HOLD=([-0-9.eE]+)", sta)
    m_tns = re.search(r"TNS_SETUP=([-0-9.eE]+)", sta)
    checks.append(check("raced_setup_wns>=0", m_set and float(m_set.group(1)) >= 0,
                        m_set.group(1) if m_set else "missing"))
    checks.append(check("raced_hold_wns>=0", m_hold and float(m_hold.group(1)) >= 0,
                        m_hold.group(1) if m_hold else "missing"))
    checks.append(check("raced_setup_tns==0", m_tns and float(m_tns.group(1)) == 0,
                        m_tns.group(1) if m_tns else "missing"))

    route = (FINAL / "eco_wrapper_route.log").read_text(encoding="utf-8", errors="replace")
    drc_rpt = FINAL / "eco_wrapper_drc.rpt"
    checks.append(check("drt_last_0_violations",
                        "Number of violations = 0." in route
                        and drc_rpt.is_file() and drc_rpt.stat().st_size == 0,
                        "eco_wrapper_route.log + empty eco_wrapper_drc.rpt"))
    checks.append(check("route_antenna_0", "ANT_RC=0" in route, "eco_wrapper_route.log"))

    ant = (FINAL / "final_check_antenna.log").read_text(encoding="utf-8", errors="replace")
    checks.append(check("final_antenna_0", "CHECK_ANTENNAS_RC=0" in ant,
                        "final_check_antenna.log"))

    ann_path = FINAL / "sim" / "sdf_annotation_check.json"
    ann = json.loads(ann_path.read_text(encoding="utf-8"))
    checks.append(check("sdf_unannotated_timing==0", ann.get("unannotated") == 0,
                        {"unannotated": ann.get("unannotated"),
                         "zero_arc": ann.get("zero_arc"),
                         "timing_instances": ann.get("timing_instances")}))
    checks.append(check("sdf_zero_arc==0", ann.get("zero_arc") == 0,
                        ann.get("zero_arc")))

    audit_path = ROOT / "cpu" / "submission" / "results" / "a1_a2_evidence.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    base = audit["baseline_cpu_records"]
    checks.append(check("baseline_cpu_1000_pass",
                        base.get("all_1000_pass") is True and base.get("rows") == 1000,
                        {"rows": base.get("rows")}))
    d1 = audit.get("cpu_1000_rtl_d1", {})
    checks.append(check("optimized_cpu_1000_golden_match",
                        d1.get("cases") == 1000
                        and d1.get("output_match_baseline_vs_golden") is True
                        and d1.get("output_match_optimized_vs_golden") is True
                        and d1.get("output_match_optimized_vs_frozen_record") is True,
                        {"cases": d1.get("cases"),
                         "path": d1.get("path")}))
    checks.append(check("optimized_cpu_1000_geomean_gt_1",
                        (d1.get("geomean_speedup") or 0) > 1.0,
                        {"geomean_speedup": d1.get("geomean_speedup"),
                         "faster": d1.get("faster_cases"),
                         "slower": d1.get("slower_cases")}))
    d2 = audit.get("cpu_1000_gate_d2", {})
    checks.append(check("routed_gate_cpu_1000_golden_match",
                        d2.get("cases") == 1000
                        and d2.get("output_match_baseline_vs_golden") is True
                        and d2.get("output_match_optimized_vs_golden") is True
                        and d2.get("output_match_optimized_vs_frozen_record") is True,
                        {"cases": d2.get("cases"),
                         "path": d2.get("path"),
                         "netlist_sha256": d2.get("netlist_sha256")}))
    checks.append(check("routed_gate_cpu_1000_geomean_gt_1",
                        (d2.get("geomean_speedup") or 0) > 1.0,
                        {"geomean_speedup": d2.get("geomean_speedup"),
                         "faster": d2.get("faster_cases"),
                         "slower": d2.get("slower_cases")}))
    checks.append(check("routed_gate_vs_rtl_all_1000_identical",
                        d2.get("gate_vs_rtl_all_1000_identical") is True,
                        {"gate_vs_rtl_all_1000_identical": d2.get("gate_vs_rtl_all_1000_identical")}))

    out = {
        "all_pass": all(c["ok"] for c in checks),
        "checks": checks,
        "notes": [
            "Full 11-token Icarus SDF chat completion is monitored separately "
            "(the same fixed netlist completes all 11 tokens in the auxiliary "
            "zero-delay Verilator gate-level run);",
            "CPU 1000-case RTL replay is present (results/cpu-1000-rtl/cpu-1000-rtl.json) "
            "and both baseline/optimized arms of the final A2 routed netlist 1000-case "
            "gate matrix are present (results/cpu-1000-gate/cpu-1000-gate.json) with "
            "gate counters identical to the RTL replay case by case;",
            "final A2 activity power replay and Icarus SDF 11-token timing simulation remain open.",
        ],
    }
    out_path = ROOT / "cpu" / "submission" / "results" / "submission_verification.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0 if out["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
