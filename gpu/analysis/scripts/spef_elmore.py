#!/usr/bin/env python3
"""Extract selected SPEF nets and compute RC-tree Elmore delays.

SPEF CAP entries with two nodes are coupling capacitors; for the hand estimate
we charge each coupling capacitor fully to the local (first-node) side and
state that convention in the report.  This is a transparent upper-bound style
lumped estimate, not a replacement for OpenRCX/OpenSTA coupling analysis.
"""
from __future__ import annotations

import gzip
import json
import re
from collections import defaultdict, deque
from pathlib import Path

NAME_MAP_RE = re.compile(r"^\*(\d+)\s+(\S+)\s*$")
D_NET_RE = re.compile(r"^\*D_NET\s+(\S+)\s+([-+0-9.eE]+)\s*$")
CONN_RE = re.compile(r"^\*I\s+(\S+):(\S+)\s+([IOB])\s+\*D\s+(\S+)")
CAP_RE = re.compile(r"^(\d+)\s+(\S+)\s+(?:(\S+)\s+)?([-+0-9.eE]+)\s*$")
RES_RE = re.compile(r"^(\d+)\s+(\S+)\s+(\S+)\s+([-+0-9.eE]+)\s*$")


def open_spef(path: Path):
    with path.open("rb") as f:
        magic = f.read(2)
    if magic == b"\x1f\x8b":
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return path.open("rt", encoding="utf-8", errors="replace")


def extract_nets(path: Path, wanted_names: set[str]):
    """Return {mapped_net_name: {...}} for wanted SPEF net names."""
    name_map: dict[str, str] = {}
    results = {}
    in_name_map = False
    cur = None
    with open_spef(path) as handle:
        for raw in handle:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("*NAME_MAP"):
                in_name_map = True
                continue
            if in_name_map:
                if line.startswith("*D_NET"):
                    in_name_map = False
                elif line.startswith("*"):
                    m = NAME_MAP_RE.match(line)
                    if m:
                        name_map["*" + m.group(1)] = m.group(2)
                    continue
                else:
                    in_name_map = False
            m = D_NET_RE.match(line)
            if m:
                net_id = m.group(1)
                mapped = name_map.get(net_id, net_id)
                cur = dict(net=mapped, net_id=net_id, cap_pf=float(m.group(2)),
                           conns=[], caps=[], res=[])
                if mapped not in wanted_names:
                    cur = None
                continue
            if cur is None:
                continue
            if line == "*END":
                results[cur["net"]] = cur
                cur = None
                continue
            if line.startswith("*CONN") or line.startswith("*CAP") or line.startswith("*RES"):
                cur["section"] = line[1:]
                continue
            if cur.get("section") == "CONN":
                mc = CONN_RE.match(line)
                if mc:
                    inst_id, pin, direction, cell = mc.groups()
                    inst = name_map.get(inst_id, inst_id) if inst_id.startswith("*") else inst_id
                    inst = inst.replace("\\", "")
                    cur["conns"].append(dict(instance=inst, pin=pin, direction=direction, cell=cell))
            elif cur.get("section") == "CAP":
                mm = CAP_RE.match(line)
                if mm:
                    idx, n1, n2, val = mm.groups()
                    if n2 is None:
                        # regex ambiguity: with two token nodes, val is in group3
                        # handled below
                        pass
                    else:
                        # CAP_RE groups: idx, node1, optional node2, value
                        # For ground cap: "idx node cap" => group3=node2? 
                        pass
            # CAP/RES need a less ambiguous parser
    return results


def parse_spef_net_blocks(path: Path, wanted_names: set[str]):
    """Two-pass robust parser for selected SPEF net blocks."""
    name_map: dict[str, str] = {}
    with open_spef(path) as handle:
        for raw in handle:
            line = raw.strip()
            if line.startswith("*NAME_MAP"):
                continue
            if line.startswith("*PORTS") or line.startswith("*D_NET"):
                break
            if line.startswith("*"):
                m = NAME_MAP_RE.match(line)
                if m:
                    name_map["*" + m.group(1)] = m.group(2)
                continue
            if line:
                break

    results = {}
    cur = None
    section = None
    with open_spef(path) as handle:
        for raw in handle:
            line = raw.strip()
            if not line:
                continue
            m = D_NET_RE.match(line)
            if m:
                net_id = m.group(1)
                mapped = name_map.get(net_id, net_id).replace("\\", "")
                if mapped in wanted_names:
                    cur = dict(net=mapped, net_id=net_id, cap_pf=float(m.group(2)),
                               conns=[], caps=[], res=[])
                else:
                    cur = None
                section = None
                continue
            if cur is None:
                continue
            if line == "*END":
                results[cur["net"]] = cur
                cur = None
                section = None
                continue
            if line in ("*CONN", "*CAP", "*RES"):
                section = line[1:]
                continue
            if section == "CONN":
                mc = CONN_RE.match(line)
                if mc:
                    inst_id, pin, direction, cell = mc.groups()
                    inst = name_map.get(inst_id, inst_id) if inst_id.startswith("*") else inst_id
                    inst = inst.replace("\\", "")
                    cur["conns"].append(dict(instance=inst, pin=pin, direction=direction, cell=cell))
            elif section == "CAP":
                parts = line.split()
                if not parts or not parts[0].isdigit():
                    continue
                if len(parts) >= 4:
                    # idx node1 node2 cap (coupling)
                    cur["caps"].append(dict(idx=parts[0], node1=parts[1], node2=parts[2], cap_pf=float(parts[3])))
                elif len(parts) == 3:
                    # idx node cap (ground)
                    cur["caps"].append(dict(idx=parts[0], node1=parts[1], node2=None, cap_pf=float(parts[2])))
            elif section == "RES":
                parts = line.split()
                if len(parts) >= 4 and parts[0].isdigit():
                    cur["res"].append(dict(idx=parts[0], node1=parts[1], node2=parts[2], ohm=float(parts[3])))
    return results


def node_name(inst: str, pin: str, name_map_ids: dict[str, str] | None = None):
    # SPEF pin node tokens are usually *id:pin where *id maps to instance name.
    return f"{inst}:{pin}"


def compute_elmore(net: dict, name_map: dict[str, str], mode: str = "coupling_local"):
    """Compute Elmore delay (ns) from the driver pin to each load pin.

    name_map maps SPEF instance id tokens (e.g. '*413048') to names.  Node
    tokens in CAP/RES use the raw ids (or full pin strings); we normalize node
    tokens to canonical names for matching connections.
    """
    def canon(node: str) -> str:
        # '*413048:A' -> 'wire58992:A'; internal '*73657:13' stays as-is.
        if ":" in node:
            inst, pin = node.split(":", 1)
            return name_map.get(inst, inst).replace("\\", "") + ":" + pin
        return node

    driver = next((node_name(c["instance"], c["pin"]) for c in net["conns"] if c["direction"] == "O"), None)
    loads = [node_name(c["instance"], c["pin"]) for c in net["conns"] if c["direction"] == "I"]
    if driver is None:
        return None
    # Build node caps and adjacency
    node_caps = defaultdict(float)
    coupling_total = 0.0
    for cap in net["caps"]:
        a = canon(cap["node1"])
        b = cap["node2"]
        if b is None:
            node_caps[a] += cap["cap_pf"]
        else:
            bc = canon(b)
            coupling_total += cap["cap_pf"]
            if mode == "coupling_drop":
                continue
            if mode == "coupling_half" and bc != a:
                node_caps[a] += 0.5 * cap["cap_pf"]
                node_caps[bc] += 0.5 * cap["cap_pf"]
            else:
                # attach to local node a; if b is another node on this net, split later below
                node_caps[a] += cap["cap_pf"]
    adj = defaultdict(list)
    for r in net["res"]:
        a, b = canon(r["node1"]), canon(r["node2"])
        adj[a].append((b, r["ohm"]))
        adj[b].append((a, r["ohm"]))

    # graph may have multiple roots/disconnected pieces; root at driver if present
    if driver not in adj and adj:
        # sometimes driver pin is not explicitly connected by a resistor; use a
        # zero-resistance alias to the nearest internal node if available via cap
        # For our selected path nets the driver pin is normally in the RC tree.
        pass
    # recursive tree traversal with parent, subtree cap, Elmore delay
    # handle disconnected nodes by reporting only reachable component.
    parent = {driver: None}
    order = []
    dq = deque([driver])
    while dq:
        u = dq.popleft()
        order.append(u)
        for v, r in adj[u]:
            if v not in parent:
                parent[v] = (u, r)
                dq.append(v)
    # subtree caps bottom-up
    subcap = {n: node_caps.get(n, 0.0) for n in order}
    for n in reversed(order):
        p = parent[n]
        if p is not None:
            subcap[p[0]] += subcap[n]
    # delays root -> node
    delay_ns = {driver: 0.0}
    for n in order[1:]:
        p, r = parent[n]
        # R is ohm, cap pF -> ohm*pF = 1e-12 s = 1e-3 ns
        delay_ns[n] = delay_ns[p] + r * subcap[n] * 1e-3
    load_delays = {}
    for l in loads:
        if l in delay_ns:
            load_delays[l] = delay_ns[l]
    worst_node, worst_delay = (max(load_delays.items(), key=lambda kv: kv[1]) if load_delays else (None, None))
    return dict(
        driver=driver,
        loads=loads,
        reachable_nodes=len(order),
        total_nodes=len(node_caps),
        node_cap_sum_pf=sum(node_caps.values()),
        coupling_cap_pf=coupling_total,
        elmore_worst_load=worst_node,
        elmore_worst_delay_ns=worst_delay,
        load_delays_ns=load_delays,
    )


def add_elmore_to_json(spef_path: Path, net_names: list[str], out_path: Path, extra_map: dict | None = None):
    wanted = set(net_names)
    # need name map for canonicalizing nodes
    name_map: dict[str, str] = {}
    with open_spef(spef_path) as handle:
        for raw in handle:
            line = raw.strip()
            if line.startswith("*NAME_MAP"):
                continue
            if line.startswith("*PORTS") or line.startswith("*D_NET"):
                break
            if line.startswith("*"):
                m = NAME_MAP_RE.match(line)
                if m:
                    name_map["*" + m.group(1)] = m.group(2)
                continue
            if line:
                break
    nets = parse_spef_net_blocks(spef_path, wanted)
    out = {}
    for name in net_names:
        net = nets.get(name)
        if not net:
            out[name] = dict(error="net not found")
            continue
        el = compute_elmore(net, name_map)
        out[name] = dict(
            net=name,
            cap_pf=net["cap_pf"],
            conns=net["conns"],
            elmore=el,
            n_res=len(net["res"]),
            n_caps=len(net["caps"]),
        )
        if extra_map and name in extra_map:
            out[name]["sta"] = extra_map[name]
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    import sys
    spef = Path(sys.argv[1])
    out = Path(sys.argv[2])
    names = sys.argv[3:]
    add_elmore_to_json(spef, names, out)
    print("extracted", len(names), "nets to", out)
