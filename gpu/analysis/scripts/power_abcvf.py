#!/usr/bin/env python3
"""Hand-estimate dynamic switching power with alpha*C*V^2*f on the GPU chip.

Inputs are the frozen GPU p1-seed01 gate-level SAIF replay and the routed
top/four-block SPEFs.  For every SPEF net we take the SPEF extracted wire
capacitance (D_NET total) and the transition count (SAIF TC) of a connected
pin, then sum 0.5*C*V^2*N_trans/T_window.  This deliberately isolates the
interconnect switching component; pin/internal power is not included and is
discussed against the OpenROAD power report.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import re
from pathlib import Path

INSTANCE_RE = re.compile(r"^\s*\(INSTANCE\s+(\S+)\s*$")
PIN_TC_RE = re.compile(r"^\s*\((\S+)\s+\(T0\s+[-0-9]+\).*?\(TC\s+(\d+)\)\s*\)\s*$")
NAME_MAP_RE = re.compile(r"^\*(\d+)\s+(\S+)\s*$")
D_NET_RE = re.compile(r"^\*D_NET\s+(\S+)\s+([-+0-9.eE]+)\s*$")
CONN_RE = re.compile(r"^\*I\s+(\S+):(\S+)\s+([IOB])\s+\*D\s+(\S+)")
BLOCK_INSTS = {
    "vortex_physical_top_q0_inst",
    "vortex_physical_top_q1_inst",
    "vortex_physical_top_q2_inst",
    "vortex_physical_top_q3_inst",
}


def parse_liberty_pin_caps(path: Path) -> dict[tuple[str, str], float]:
    """Extract input-pin capacitance (pF) from a Liberty file."""
    text = path.read_text(encoding="utf-8", errors="replace")
    caps: dict[tuple[str, str], float] = {}
    cell_re = re.compile(r'cell\s*\(\s*"?([^\s")]+)"?\s*\)\s*\{')
    pin_re = re.compile(r'pin\s*\(\s*"?([^\s")]+)"?\s*\)\s*\{')
    cap_re = re.compile(r'(?<![A-Za-z_])capacitance\s*:\s*([-+0-9.eE]+)\s*;')

    def brace_end(start: int) -> int:
        depth = 0
        in_str = False
        i = start
        while i < len(text):
            ch = text[i]
            if ch == '"':
                in_str = not in_str
            elif not in_str:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        return i + 1
            i += 1
        return len(text)

    for m in cell_re.finditer(text):
        cell_name = m.group(1)
        body_start = m.end() - 1
        body_end = brace_end(body_start)
        body = text[body_start:body_end]
        for pm in pin_re.finditer(body):
            pin_name = pm.group(1)
            p_start = pm.end() - 1
            p_end = brace_end(body_start + p_start) - body_start
            pbody = body[p_start:p_end]
            # capacitance at the pin's top level, before any nested timing block
            cm = cap_re.search(pbody)
            if cm:
                caps[(cell_name, pin_name)] = float(cm.group(1))
    return caps


def parse_saif(path: Path):
    """Return scope -> relative instance path -> pin -> TC, module net TCs, metadata."""
    scopes: dict[str, dict[str, dict[str, int]]] = {}
    scope_nets: dict[str, dict[str, int]] = {}
    meta = {}
    stack: list[tuple[str, int]] = []
    depth = 0
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            opens = line.count("(")
            closes = line.count(")")
            m_inst = INSTANCE_RE.match(line)
            if line.startswith("(DURATION"):
                meta["duration_ps"] = int(line.split()[1].rstrip(")"))
            if m_inst:
                name = m_inst.group(1)
                stack.append((name, depth + 1))
            m_pin = PIN_TC_RE.match(line)
            if m_pin and stack:
                pin, tc = m_pin.group(1), int(m_pin.group(2))
                # Path starts at TOP -> vortex_physical_top -> leaf/block -> ...
                names = [x[0] for x in stack]
                if len(names) == 2 and names[1] == "vortex_physical_top":
                    scope_nets.setdefault("vortex_physical_top", {})[pin] = tc
                elif len(names) == 3 and names[1] == "vortex_physical_top" and names[2] in BLOCK_INSTS:
                    scope = "vortex_physical_top/" + names[2]
                    scope_nets.setdefault(scope, {})[pin] = tc
                elif len(names) >= 3 and names[1] == "vortex_physical_top":
                    if names[2] in BLOCK_INSTS:
                        if len(names) >= 4:
                            scope = "vortex_physical_top/" + names[2]
                            rel = "/".join(names[3:])
                            scopes.setdefault(scope, {}).setdefault(rel, {})[pin] = tc
                    else:
                        scope = "vortex_physical_top"
                        rel = "/".join(names[2:])
                        scopes.setdefault(scope, {}).setdefault(rel, {})[pin] = tc
            depth += opens - closes
            while stack and stack[-1][1] > depth:
                stack.pop()
    return scopes, scope_nets, meta


def parse_spef_nets(path: Path):
    """Yield (net_name, total_cap_pf, connections) for every D_NET.

    Connections are (instance_name, pin, direction, cell).
    """
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as handle:
        name_map: dict[str, str] = {}
        in_name_map = False
        current = None
        cur_conns = []
        for raw in handle:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("*NAME_MAP"):
                in_name_map = True
                continue
            if in_name_map:
                if line.startswith("*"):
                    m = NAME_MAP_RE.match(line)
                    if m and not line.startswith("*D_NET"):
                        name_map["*" + m.group(1)] = m.group(2)
                        continue
                    if line.startswith("*D_NET"):
                        in_name_map = False
                    else:
                        continue
                else:
                    in_name_map = False
            m = D_NET_RE.match(line)
            if m:
                if current is not None:
                    yield current[0], current[1], cur_conns
                net_id = m.group(1)
                net_name = name_map.get(net_id, net_id)
                current = (net_name, float(m.group(2)))
                cur_conns = []
                continue
            if current is not None:
                if line == "*END":
                    yield current[0], current[1], cur_conns
                    current = None
                    cur_conns = []
                    continue
                mc = CONN_RE.match(line)
                if mc:
                    inst_id, pin, direction, cell = mc.groups()
                    if inst_id.startswith("*"):
                        inst = name_map.get(inst_id, inst_id)
                    else:
                        inst = inst_id
                    cur_conns.append((inst, pin, direction, cell))
        if current is not None:
            yield current[0], current[1], cur_conns


def calc_module(
    module: str,
    scope: str,
    spef: Path,
    saif_scopes: dict,
    saif_nets: dict,
    voltage: float,
    window_s: float,
    pin_caps: dict[tuple[str, str], float] | None = None,
):
    saif = saif_scopes.get(scope, {})
    module_net_tc = saif_nets.get(scope, {})
    pin_caps = pin_caps or {}
    total_energy = 0.0
    pin_energy = 0.0
    net_count = 0
    matched_nets = 0
    pin_matched_nets = 0
    skipped_no_tc = 0
    skipped_no_cap = 0
    cap_sum_pf = 0.0
    matched_cap_pf = 0.0
    pin_cap_sum_pf = 0.0
    weighted_energy_j = 0.0
    top_nets = []
    for net_name, cap_pf, conns in parse_spef_nets(spef):
        net_count += 1
        cap_sum_pf += cap_pf
        if cap_pf <= 0:
            skipped_no_cap += 1
            continue
        # Sum load-pin input capacitances from Liberty for pins connected to this net.
        load_cap_pf = 0.0
        missing_pin_cap = False
        for inst, pin, direction, cell in conns:
            if direction == "I":
                c = pin_caps.get((cell, pin))
                if c is not None:
                    load_cap_pf += c
                elif cell.startswith("sky130_fd_sc_hd__"):
                    missing_pin_cap = True
        if not missing_pin_cap:
            pin_cap_sum_pf += load_cap_pf
        tc = None
        chosen = None
        # Prefer the driver output pin; otherwise any connected pin.
        ordered = sorted(conns, key=lambda x: (x[2] != "O",))
        for inst, pin, direction, cell in ordered:
            rel = inst
            # Hierarchical instance names in a SPEF are relative to its module.
            pins = saif.get(rel)
            if pins is None:
                alt = rel.replace(".", "/")
                pins = saif.get(alt)
            if pins is not None and pin in pins:
                tc = pins[pin]
                chosen = (rel, pin)
                break
        if tc is None:
            if net_name in module_net_tc:
                tc = module_net_tc[net_name]
                chosen = (net_name, "NET")
        if tc is None:
            skipped_no_tc += 1
            continue
        matched_nets += 1
        matched_cap_pf += cap_pf
        if not missing_pin_cap:
            pin_matched_nets += 1
            pin_energy += 0.5 * load_cap_pf * 1e-12 * voltage * voltage * tc
        energy = 0.5 * cap_pf * 1e-12 * voltage * voltage * tc
        weighted_energy_j += energy
        if energy > 0:
            top_nets.append((energy, net_name, cap_pf, tc, chosen[0], chosen[1], load_cap_pf))
    top_nets.sort(reverse=True)
    win_plus_pin = (weighted_energy_j + pin_energy) / window_s
    return dict(
        module=module,
        scope=scope,
        spef=str(spef),
        nets=net_count,
        matched_nets=matched_nets,
        pin_cap_matched_nets=pin_matched_nets,
        skipped_no_tc=skipped_no_tc,
        skipped_no_cap=skipped_no_cap,
        total_spef_cap_pf=round(cap_sum_pf, 6),
        matched_spef_cap_pf=round(matched_cap_pf, 6),
        total_load_pin_cap_pf=round(pin_cap_sum_pf, 6),
        wire_switching_energy_j=weighted_energy_j,
        wire_switching_power_w=weighted_energy_j / window_s,
        load_pin_switching_energy_j=pin_energy,
        wire_plus_pin_switching_power_w=win_plus_pin,
        top_nets=[
            dict(net=n, cap_pf=c, tc=t, instance=i, pin=p, energy_j=e, load_pin_cap_pf=lc)
            for e, n, c, t, i, p, lc in top_nets[:10]
        ],
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu"))
    ap.add_argument("--seed", default="p1-seed01")
    ap.add_argument("--std-lib", type=Path, default=Path("/home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib"))
    ap.add_argument("--sram-lib-dir", type=Path, default=Path("/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked"))
    args = ap.parse_args()
    repo = args.repo
    power_dir = repo / "gpu/assets/power"
    comp = json.loads((power_dir / "completion.json").read_text(encoding="utf-8"))
    rec = next(r for r in comp["records"] if r["seed"] == 1 and r["operator"] == "p1")
    voltage = float(comp["corner"]["voltage_v"])
    freq = float(comp["frequency_hz"])
    saif_path = power_dir / args.seed / "window.saif.gz"
    saif_scopes, saif_nets, meta = parse_saif(saif_path)
    duration_ps = meta.get("duration_ps")
    window_s = duration_ps * 1e-12
    print(f"SAIF duration {duration_ps} ps; scopes: {list(saif_scopes)[:8]}")
    pin_caps: dict[tuple[str, str], float] = {}
    if args.std_lib.is_file():
        pin_caps.update(parse_liberty_pin_caps(args.std_lib))
    if args.sram_lib_dir.is_dir():
        for lib in sorted(args.sram_lib_dir.glob("*/*_TT_1p8V_25C.lib")):
            pin_caps.update(parse_liberty_pin_caps(lib))
    print(f"liberty pin-cap entries: {len(pin_caps)}")
    mod_specs = [
        ("vortex_physical_top", "vortex_physical_top", repo / "gpu/assets/physical/top/6_final.spef.gz"),
        ("vortex_physical_top_q0", "vortex_physical_top/vortex_physical_top_q0_inst", repo / "gpu/assets/physical/vortex_physical_top_q0/6_final.spef.gz"),
        ("vortex_physical_top_q1", "vortex_physical_top/vortex_physical_top_q1_inst", repo / "gpu/assets/physical/vortex_physical_top_q1/6_final.spef.gz"),
        ("vortex_physical_top_q2", "vortex_physical_top/vortex_physical_top_q2_inst", repo / "gpu/assets/physical/vortex_physical_top_q2/6_final.spef.gz"),
        ("vortex_physical_top_q3", "vortex_physical_top/vortex_physical_top_q3_inst", repo / "gpu/assets/physical/vortex_physical_top_q3/6_final.spef.gz"),
    ]
    # Scope names from the SAIF parser: print lookup for diagnostics.
    for key in list(saif_scopes)[:10]:
        print("  scope", key, "instances", len(saif_scopes[key]))
    results = []
    for module, scope, spef in mod_specs:
        result = calc_module(module, scope, spef, saif_scopes, saif_nets, voltage, window_s, pin_caps)
        results.append(result)
        print(f"{module}: nets={result['nets']} matched={result['matched_nets']} "
              f"pin_matched={result['pin_cap_matched_nets']} "
              f"cap={result['total_spef_cap_pf']:.1f}pF matched_cap={result['matched_spef_cap_pf']:.1f}pF pin_cap={result['total_load_pin_cap_pf']:.1f}pF "
              f"Pwire={result['wire_switching_power_w']*1e3:.4f}mW "
              f"Pwire+pin={result['wire_plus_pin_switching_power_w']*1e3:.4f}mW")
    outdir = repo / "gpu/evidence/handcalc"
    outdir.mkdir(parents=True, exist_ok=True)
    out = dict(
        seed=args.seed,
        corner=comp["corner"],
        frequency_hz=freq,
        voltage_v=voltage,
        saif=str(saif_path),
        window_ps=duration_ps,
        window_seconds=window_s,
        method="foreach SPEF net: 0.5 * (C_SPEF_D_NET_total + sum(C_in_load_liberty)) * V^2 * TC_saif / T_window; D_NET total includes coupling caps as stored by SPEF",
        modules=results,
        sum_wire_switching_power_w=sum(r["wire_switching_power_w"] for r in results),
        sum_wire_plus_pin_switching_power_w=sum(r["wire_plus_pin_switching_power_w"] for r in results),
        report_total_dynamic_w=rec["dynamic_mw"] * 1e-3,
        report_total_power_w=rec["power_w"],
        report_top_power_w=rec["top"]["total_mw"] * 1e-3,
        report_blocks_power_w=rec["blocks_mw"] * 1e-3,
        report_top_switching_w=5.983477458357811e-4,
        report_top_internal_w=2.295541053172201e-4,
    )
    (outdir / "power-abcvf.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (outdir / "power-abcvf.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["module", "scope", "nets", "matched_nets", "pin_cap_matched_nets", "total_spef_cap_pf", "matched_spef_cap_pf", "total_load_pin_cap_pf", "wire_switching_power_w", "wire_plus_pin_switching_power_w", "report_module_power_w"])
        report_by_module = {
            "vortex_physical_top": rec["top_mw"] * 1e-3,
            **{k: v["total_mw"] * 1e-3 for k, v in rec["blocks"].items()},
        }
        for r in results:
            writer.writerow([r["module"], r["scope"], r["nets"], r["matched_nets"], r["pin_cap_matched_nets"], r["total_spef_cap_pf"], r["matched_spef_cap_pf"], r["total_load_pin_cap_pf"], r["wire_switching_power_w"], r["wire_plus_pin_switching_power_w"], report_by_module.get(r["module"], "")])
    print("wrote", outdir / "power-abcvf.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
