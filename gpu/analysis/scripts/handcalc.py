#!/usr/bin/env python3
"""Build the GPU B1.1/B1.2 hand-calculation evidence from OpenSTA fields.

Inputs:
  - gpu/evidence/handcalc/sta-fields/sta-fields.rpt (OpenSTA with SPEF, fields)
  - gpu/evidence/ul-9000-final/6_final.spef (q2 routed block SPEF)
  - sky130 TT 1.8V 25C Liberty file (path in liberty_effort.py)
Outputs:
  - gpu/evidence/handcalc/logical-effort-vs-sta.json / .csv
  - gpu/evidence/handcalc/elmore-vs-spef.json / .csv
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from liberty_effort import parse_library, cell_effort, DEFAULT_LIB  # noqa: E402
import spef_elmore  # noqa: E402

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
FIELDS = REPO / "gpu/evidence/handcalc/sta-fields/sta-fields.rpt"
Q2_SPEF = REPO / "gpu/evidence/ul-9000-final/6_final.spef"
OUT = REPO / "gpu/evidence/handcalc"
Q2_PREFIX = "vortex_physical_top_q2_inst/"

OUT_RE = re.compile(
    r"^\s*(\d+)\s+([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)\s+"
    r"([-+]?\d+\.\d+)\s+([v^])\s+(\S+)\s+\(([^)]+)\)\s*$"
)
IN_RE = re.compile(
    r"^\s+([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)\s+"
    r"([v^])\s+(\S+)\s+\(([^)]+)\)\s*$"
)
NET_RE = re.compile(r"^\s+(\S+)\s+\(net\)\s*$")


def strip_q2(name: str) -> str:
    return name[len(Q2_PREFIX):] if name.startswith(Q2_PREFIX) else name


def split_pin(pin: str):
    if "/" not in pin:
        return pin, ""
    inst, tail = pin.rsplit("/", 1)
    return inst, tail


def parse_fields_path(text: str):
    lines = text.splitlines()
    # isolate first path block: from first Startpoint to first data arrival time
    start = next(i for i, l in enumerate(lines) if l.startswith("Startpoint:"))
    end = next(i for i, l in enumerate(lines[start:], start) if "data arrival time" in l)
    path_lines = lines[start:end]

    stages = []
    macro = None
    started = False
    last_output = None
    last_net = None
    pending_input = None
    current_stage = None
    last_net_delay = None
    for line in path_lines:
        m_out = OUT_RE.match(line)
        if m_out:
            fanout, cap, slew, delay, tm, edge, pin, cell = m_out.groups()
            rec = dict(
                fanout=int(fanout), cap_pf=float(cap), slew_ns=float(slew),
                delay_ns=float(delay), time_ns=float(tm), edge=edge,
                pin=pin, cell=cell,
            )
            if cell.startswith("vortex_sp_") and pin.endswith("/dout1[15]"):
                macro = rec
                started = True
                last_output = rec
                last_net = None
                pending_input = None
                continue
            if not started:
                continue
            # Standard-cell output stage
            if pin.endswith("/D") and cell.startswith("sky130_fd_sc_hd__edf"):
                # endpoint flip-flop D pin may be reported as output-style line? usually input-style
                continue
            inst_full, out_pin = split_pin(pin)
            rec["instance"] = strip_q2(inst_full)
            rec["out_pin"] = out_pin
            if pending_input and pending_input["instance"] == rec["instance"]:
                rec["input_pin"] = pending_input["input_pin"]
                rec["input_slew_ns"] = pending_input["slew_ns"]
                rec["input_time_ns"] = pending_input["time_ns"]
                rec["input_edge"] = pending_input["edge"]
            else:
                rec["input_pin"] = None
                rec["input_slew_ns"] = None
                rec["input_time_ns"] = None
                rec["input_edge"] = None
            rec["sta_wire_delay_out_ns"] = None
            rec["net_name"] = None
            stages.append(rec)
            last_output = rec
            current_stage = rec
            last_net = None
            pending_input = None
            continue

        m_net = NET_RE.match(line)
        if m_net and started:
            last_net = strip_q2(m_net.group(1))
            if current_stage is not None:
                current_stage["net_name"] = last_net
            continue

        m_in = IN_RE.match(line)
        if m_in and started:
            slew, delay, tm, edge, pin, cell = m_in.groups()
            inst_full, in_pin = split_pin(pin)
            if in_pin == "D" and cell.startswith("sky130_fd_sc_hd__edf"):
                # attach last net's wire delay to last standard stage and finish
                if current_stage is not None:
                    current_stage["sta_wire_delay_out_ns"] = float(delay)
                break
            pending_input = dict(
                slew_ns=float(slew), delay_ns=float(delay), time_ns=float(tm),
                edge=edge, pin=pin, cell=cell,
                instance=strip_q2(inst_full), input_pin=in_pin,
            )
            # The input pin line delay belongs to the previous output net.
            if current_stage is not None:
                current_stage["sta_wire_delay_out_ns"] = float(delay)
            elif macro is not None:
                macro["sta_wire_delay_out_ns"] = float(delay)
    return macro, stages


def read_name_map(path: Path) -> dict[str, str]:
    name_map = {}
    with spef_elmore.open_spef(path) as handle:
        for raw in handle:
            line = raw.strip()
            if line.startswith("*NAME_MAP"):
                continue
            if line.startswith("*PORTS") or line.startswith("*D_NET"):
                break
            if line.startswith("*"):
                m = spef_elmore.NAME_MAP_RE.match(line)
                if m:
                    name_map["*" + m.group(1)] = m.group(2)
    return name_map


def main() -> int:
    text = FIELDS.read_text(encoding="utf-8", errors="replace")
    macro, stages = parse_fields_path(text)
    print(f"parsed {len(stages)} standard-cell data stages after macro dout1[15]")
    cells = parse_library(DEFAULT_LIB)
    inv = cell_effort(cells, "sky130_fd_sc_hd__inv_1", "A", "Y")
    tau = inv["tau_ns"]
    print(f"tau from inv_1: {tau:.6f} ns")

    for idx, st in enumerate(stages):
        st["index"] = idx
        eff = cell_effort(cells, st["cell"], st["input_pin"], st["out_pin"], tau)
        st.update(
            tau_ns=tau,
            cin_pf=eff["pin_cap_pf"],
            g=eff["g"],
            p=eff["p"],
            h=st["cap_pf"] / eff["pin_cap_pf"] if eff["pin_cap_pf"] else None,
            slope_ns_per_pf=eff["slope_ns_per_pf"],
            intercept_ns=eff["intercept_ns"],
        )
        st["d_le_ns"] = tau * (st["g"] * st["h"] + st["p"])
        st["le_minus_sta_cell_ns"] = st["d_le_ns"] - st["delay_ns"]
        st["le_error_pct"] = (st["le_minus_sta_cell_ns"] / st["delay_ns"] * 100.0) if st["delay_ns"] else None

    # ---- Elmore estimates for all data-path output nets ----
    stage_nets = [st["net_name"] for st in stages if st.get("net_name")]
    wanted = set(stage_nets)
    # add the macro output net if available
    if macro and macro.get("net_name"):
        wanted.add(macro["net_name"])
    name_map = read_name_map(Q2_SPEF)
    print("reading q2 SPEF for", len(wanted), "nets ...")
    nets = spef_elmore.parse_spef_net_blocks(Q2_SPEF, wanted)
    print("found", len(nets), "of", len(wanted), "nets in q2 SPEF")
    elmore_by_net = {}
    for name, net in nets.items():
        res_variants = {}
        for mode in ("coupling_local", "coupling_half", "coupling_drop"):
            res_variants[mode] = spef_elmore.compute_elmore(net, name_map, mode=mode)
        elmore_by_net[name] = dict(
            net=name,
            spef_cap_pf=net["cap_pf"],
            n_res=len(net["res"]),
            n_caps=len(net["caps"]),
            variants=res_variants,
        )

    elmore_rows = []
    for st in stages:
        net = st.get("net_name")
        e = elmore_by_net.get(net)
        st["elmore"] = None
        if not e:
            continue
        # use coupling_local as the report baseline; keep all three variants
        local = e["variants"]["coupling_local"]
        half = e["variants"]["coupling_half"]
        drop = e["variants"]["coupling_drop"]
        # OpenSTA's loadCap field includes coupling caps in D_NET total;
        # the cell/RC delay uses grounded capacitance, so use ground wire cap
        # plus Liberty input-pin caps for the logical-effort load.
        net_data = nets.get(net, {})
        pin_load_pf = 0.0
        for conn in net_data.get("conns", []):
            if conn.get("direction") == "I":
                cap = cells.get(conn["cell"], {}).get(conn["pin"], {}).get("cap")
                if cap:
                    pin_load_pf += cap
        ground_cap_pf = drop["node_cap_sum_pf"] if drop else 0.0
        effective_load_pf = ground_cap_pf + pin_load_pf
        st["ground_cap_pf"] = ground_cap_pf
        st["coupling_cap_pf"] = local["coupling_cap_pf"] if local else None
        st["pin_load_cap_pf"] = pin_load_pf
        st["effective_load_pf"] = effective_load_pf
        st["h"] = effective_load_pf / st["cin_pf"] if st["cin_pf"] else None
        st["d_le_ns"] = tau * (st["g"] * st["h"] + st["p"])
        st["le_minus_sta_cell_ns"] = st["d_le_ns"] - st["delay_ns"]
        st["le_error_pct"] = (
            st["le_minus_sta_cell_ns"] / st["delay_ns"] * 100.0 if st["delay_ns"] else None
        )
        st["elmore"] = dict(
            net=net,
            spef_cap_pf=e["spef_cap_pf"],
            ground_cap_pf=ground_cap_pf,
            coupling_cap_pf=local["coupling_cap_pf"] if local else None,
            pin_load_cap_pf=pin_load_pf,
            effective_load_pf=effective_load_pf,
            n_res=e["n_res"],
            n_caps=e["n_caps"],
            worst_load=local["elmore_worst_load"] if local else None,
            elmore_local_ns=local["elmore_worst_delay_ns"] if local else None,
            elmore_half_ns=half["elmore_worst_delay_ns"] if half else None,
            elmore_drop_ns=drop["elmore_worst_delay_ns"] if drop else None,
            node_cap_sum_pf=local["node_cap_sum_pf"] if local else None,
            reachable_nodes=local["reachable_nodes"] if local else None,
        )
        if local and local["elmore_worst_delay_ns"] is not None:
            sta_wire = st.get("sta_wire_delay_out_ns")
            st["elmore"]["sta_wire_delay_ns"] = sta_wire
            st["elmore"]["elmore_minus_sta_ns"] = local["elmore_worst_delay_ns"] - sta_wire if sta_wire is not None else None
            st["elmore"]["elmore_error_pct"] = (
                (local["elmore_worst_delay_ns"] - sta_wire) / sta_wire * 100.0
                if sta_wire not in (None, 0.0) else None
            )
            elmore_rows.append(dict(
                stage_index=st["index"],
                driver_instance=st["instance"],
                driver_cell=st["cell"],
                net=net,
                spef_cap_pf=e["spef_cap_pf"],
                node_cap_sum_pf=local["node_cap_sum_pf"],
                coupling_cap_pf=local["coupling_cap_pf"],
                n_res=e["n_res"],
                n_caps=e["n_caps"],
                reachable_nodes=local["reachable_nodes"],
                elmore_local_ns=local["elmore_worst_delay_ns"],
                elmore_half_ns=half["elmore_worst_delay_ns"] if half else None,
                elmore_drop_ns=drop["elmore_worst_delay_ns"] if drop else None,
                sta_wire_delay_ns=st.get("sta_wire_delay_out_ns"),
                error_local_pct=st["elmore"]["elmore_error_pct"],
            ))

    OUT.mkdir(parents=True, exist_ok=True)
    # write logical-effort results
    le_payload = dict(
        method=dict(
            model="characterized logical effort from sky130 TT 1.8V 25C Liberty: delay = d0 + R*C_load; tau = R_inv1*C_in_inv1; g = R*C_in/tau; p = d0/tau; d_LE = tau*(g*h+p)",
            tau_ns=tau,
            reference_slew_index=0,
            reference_slew_ns=0.010,
            liberty=str(DEFAULT_LIB),
            fields_report=str(FIELDS),
            sta_netlist="v3 top+q0..q3 routed netlist; fixed data path from q2 SRAM dout1[15] to capture flop D",
            path_data_ns=stages[-1]["time_ns"] - macro["time_ns"] if stages and macro else None,
        ),
        macro=macro,
        stages=stages,
        summary=dict(
            stages=len(stages),
            sum_sta_cell_delay_ns=sum(s["delay_ns"] for s in stages),
            sum_d_le_ns=sum(s["d_le_ns"] for s in stages),
            sum_sta_wire_delay_ns=sum(s.get("sta_wire_delay_out_ns") or 0.0 for s in stages),
            sum_sta_total_ns=sum(s["delay_ns"] + (s.get("sta_wire_delay_out_ns") or 0.0) for s in stages),
            mean_abs_le_error_pct=(
                sum(abs(s["le_error_pct"]) for s in stages if s["le_error_pct"] is not None) /
                max(1, sum(1 for s in stages if s["le_error_pct"] is not None))
            ),
            max_abs_le_error_pct=max((abs(s["le_error_pct"]) for s in stages if s["le_error_pct"] is not None), default=None),
        ),
        elmore=elmore_by_net,
    )
    (OUT / "logical-effort-vs-sta.json").write_text(json.dumps(le_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (OUT / "logical-effort-vs-sta.csv").open("w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(["index", "instance", "cell", "input_pin", "out_pin", "fanout", "cin_pf", "ground_cap_pf", "pin_load_cap_pf", "effective_load_pf", "sta_load_cap_incl_coupling_pf", "h", "g", "p", "tau_ns", "d_le_ns", "sta_cell_delay_ns", "le_minus_sta_cell_ns", "le_error_pct", "input_slew_ns", "slew_out_ns", "net", "elmore_local_ns", "elmore_half_ns", "elmore_drop_ns", "sta_wire_delay_ns", "elmore_error_pct"])
        for s in stages:
            el = s.get("elmore") or {}
            w.writerow([
                s["index"], s["instance"], s["cell"], s["input_pin"], s["out_pin"], s["fanout"],
                s["cin_pf"], s.get("ground_cap_pf"), s.get("pin_load_cap_pf"), s.get("effective_load_pf"),
                s["cap_pf"], s["h"], s["g"], s["p"], s["tau_ns"], s["d_le_ns"],
                s["delay_ns"], s["le_minus_sta_cell_ns"], s["le_error_pct"], s["input_slew_ns"],
                s["slew_ns"], s.get("net_name"), el.get("elmore_local_ns"), el.get("elmore_half_ns"),
                el.get("elmore_drop_ns"), el.get("sta_wire_delay_ns"), el.get("elmore_error_pct"),
            ])
    # write Elmore results; all stages with wire data; also pick top by STA wire delay
    elmore_rows_sorted = sorted(
        [r for r in elmore_rows if r["sta_wire_delay_ns"] is not None],
        key=lambda r: r["sta_wire_delay_ns"], reverse=True,
    )
    # select representative long RC nets: top non-trivial nets, dedupe by net
    selected = []
    seen = set()
    for r in elmore_rows_sorted:
        if r["net"] in seen:
            continue
        seen.add(r["net"])
        selected.append(r)
        if len(selected) >= 12:
            break
    el_payload = dict(
        method=dict(
            spef=str(Q2_SPEF),
            sta_fields=str(FIELDS),
            formula="T_elmore = sum over RC-tree edges on root->load path of R_edge * C_downstream(edge)",
            unit="R_ohm * C_pF * 1e-3 = ns",
            coupling_convention="baseline elmore_local charges each coupling cap to its first (local) node; half and drop variants are included for sensitivity",
        ),
        selected_long_nets=selected,
        all_stage_nets=elmore_rows_sorted,
    )
    (OUT / "elmore-vs-spef.json").write_text(json.dumps(el_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (OUT / "elmore-vs-spef.csv").open("w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(["stage_index", "driver_instance", "driver_cell", "net", "spef_cap_pf", "node_cap_sum_pf", "coupling_cap_pf", "n_res", "n_caps", "reachable_nodes", "elmore_local_ns", "elmore_half_ns", "elmore_drop_ns", "sta_wire_delay_ns", "error_local_pct"])
        for r in elmore_rows_sorted:
            w.writerow([
                r["stage_index"], r["driver_instance"], r["driver_cell"], r["net"], r["spef_cap_pf"],
                r["node_cap_sum_pf"], r["coupling_cap_pf"], r["n_res"], r["n_caps"], r["reachable_nodes"],
                r["elmore_local_ns"], r["elmore_half_ns"], r["elmore_drop_ns"], r["sta_wire_delay_ns"],
                r["error_local_pct"],
            ])
    print(json.dumps(le_payload["summary"], indent=2))
    print("top STA wire delays:")
    for r in selected[:6]:
        print(f"  {r['net']} sta={r['sta_wire_delay_ns']:.4f}ns elmore={r['elmore_local_ns']:.4f}ns half={r['elmore_half_ns']:.4f}ns drop={r['elmore_drop_ns']:.4f}ns err={r['error_local_pct']:.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
