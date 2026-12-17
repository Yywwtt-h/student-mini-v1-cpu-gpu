#!/usr/bin/env python3
"""Reproduce B1 hand calculations (logic effort, Elmore, alpha*C*V^2*f).

Uses only the checked-in CPU work-package artifacts plus the sky130hd liberty
file (pass --liberty if it lives elsewhere on the host):
  * final A2 routed SPEF for the critical setup path / long net;
  * baseline physical-top SPEF + p3-seed01 SAIF window for switching power.

Run: python3 cpu/submission/scripts/b1_hand_calc.py \
       --liberty /path/to/sky130_fd_sc_hd__tt_025C_1v80.lib
Output: cpu/submission/results/b1_hand_calculations.json
"""
from __future__ import annotations
import argparse, gzip, json, re, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FINAL = ROOT / "cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/final-2026-12-16"
FINAL_SPEF = FINAL / "6_final.spef.gz"
BASE_SPEF = ROOT / "cpu/assets/physical/top/6_final.spef.gz"
SAIF = ROOT / "cpu/assets/power/p3-seed01/window.saif.gz"
OUT = ROOT / "cpu/submission/results/b1_hand_calculations.json"

def unescape(s: str) -> str:
    return s.replace("\\.", ".").replace("\\[", "[").replace("\\]", "]").replace("\\/", "/").replace("\\", "")

class Liberty:
    def __init__(self, path: Path):
        self.text = path.read_text(errors="ignore")
        self._body = {}
        self._caps = {}

    def cell_body(self, cell: str) -> str:
        if cell in self._body:
            return self._body[cell]
        i = self.text.find(f'cell ("{cell}")')
        if i < 0:
            i = self.text.find(f"cell({cell})")
        if i < 0:
            raise KeyError(cell)
        j = self.text.find("{", i)
        d = 0
        while j < len(self.text):
            if self.text[j] == "{": d += 1
            elif self.text[j] == "}":
                d -= 1
                if d == 0:
                    self._body[cell] = self.text[i:j+1]
                    return self._body[cell]
            j += 1
        raise ValueError(cell)

    @staticmethod
    def _brace(text: str, start: int) -> str:
        k = text.find("{", start)
        depth = 0
        for j in range(k, len(text)):
            if text[j] == "{": depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    return text[start:j+1]
        raise ValueError("unclosed brace")

    def pin_cap(self, cell: str, pin: str) -> float:
        key = (cell, pin)
        if key in self._caps:
            return self._caps[key]
        try:
            body = self.cell_body(cell)
        except KeyError:
            self._caps[key] = 0.0
            return 0.0
        m = re.search(r"pin\s*\(\s*\"?" + re.escape(pin) + r"\"?\s*\)\s*\{", body)
        if not m:
            self._caps[key] = 0.0
            return 0.0
        pb = self._brace(body, m.start())
        mc = re.search(r"\bcapacitance\s*:\s*([-0-9.eE+]+)", pb)
        depth = 0
        k = pb.find("timing")
        val = float(mc.group(1)) if mc else 0.0
        self._caps[key] = val
        return val

    def timing_block(self, cell: str, rel: str, outpin: str) -> str:
        body = self.cell_body(cell)
        m = re.search(r"pin\s*\(\s*\"?" + re.escape(outpin) + r"\"?\s*\)\s*\{", body)
        if not m:
            raise KeyError((cell, outpin))
        pb = self._brace(body, m.start())
        pos = 0
        cand = []
        while True:
            tm = re.search(r"timing\s*\(\s*\)\s*\{", pb[pos:])
            if not tm:
                break
            blk = self._brace(pb, pos + tm.start())
            rm = re.search(r"related_pin\s*:\s*\"?([^\";]+)\"?;", blk)
            if rm and rm.group(1).strip() == rel:
                cand.append(blk)
            pos += tm.end()
        for blk in cand:
            if "cell_rise" in blk and "cell_fall" in blk:
                return blk
        if cand:
            return cand[0]
        raise KeyError((cell, rel, outpin))

    @staticmethod
    def _table(tb: str):
        i1 = [float(x) for x in re.search(r'index_1\s*\("([^"]+)"\)', tb).group(1).split(",")]
        i2 = [float(x) for x in re.search(r'index_2\s*\("([^"]+)"\)', tb).group(1).split(",")]
        vm = re.search(r"values\s*\((.*?)\)\s*;", tb, re.S).group(1)
        vals = [[float(x) for x in row.split(",")] for row in re.findall(r'"([^"]*)"', vm)]
        return i1, i2, vals

    @staticmethod
    def _interp(i1, i2, vals, x, y):
        def loc(arr, v):
            if v <= arr[0]: return 0, 0, 0.0
            if v >= arr[-1]: return len(arr)-1, len(arr)-1, 0.0
            for k in range(len(arr)-1):
                if arr[k] <= v <= arr[k+1]:
                    return k, k+1, (v-arr[k])/(arr[k+1]-arr[k])
        a0, a1, tx = loc(i1, x)
        b0, b1, ty = loc(i2, y)
        def g(a, b): return vals[min(a, len(vals)-1)][min(b, len(vals[a])-1)]
        return (1-tx)*((1-ty)*g(a0,b0)+ty*g(a0,b1)) + tx*((1-ty)*g(a1,b0)+ty*g(a1,b1))

    def delay(self, cell: str, rel: str, outpin: str, slew: float, load: float, polarity: str):
        blk = self.timing_block(cell, rel, outpin)
        kind = "cell_rise" if polarity == "r" else "cell_fall"
        m = re.search(kind + r"\s*\([^)]*\)\s*\{(.*?)\}", blk, re.S)
        if not m:
            kind = "cell_fall" if polarity == "r" else "cell_rise"
            m = re.search(kind + r"\s*\([^)]*\)\s*\{(.*?)\}", blk, re.S)
        i1, i2, vals = self._table(m.group(1))
        d = self._interp(i1, i2, vals, slew, load)
        return d, (i1, i2, vals)

def load_name_map(spef_path: Path):
    nm = {}
    with gzip.open(spef_path, "rt", errors="ignore") as f:
        inmap = False
        for line in f:
            s = line.strip()
            if s.startswith("*NAME_MAP"):
                inmap = True; continue
            if inmap:
                if s.startswith("*PORTS") or s.startswith("*D_NET"):
                    break
                p = s.split()
                if len(p) == 2 and p[0].startswith("*") and p[0][1:].isdigit():
                    nm[unescape(p[1])] = p[0]
    return nm

def read_net(spef_path: Path, key: str):
    header = ""; conns = []; caps = {}; coupling = []; res = []; mode = None; found = False
    with gzip.open(spef_path, "rt", errors="ignore") as f:
        for line in f:
            if not found:
                if line.startswith(f"*D_NET {key} "):
                    found = True; header = line.strip(); continue
                continue
            s = line.rstrip("\n")
            if s.startswith("*END"):
                break
            if s.startswith("*CONN"): mode = "CONN"; continue
            if s.startswith("*CAP"): mode = "CAP"; continue
            if s.startswith("*RES"): mode = "RES"; continue
            if mode == "CONN":
                if s.startswith("*I ") or s.startswith("*P "):
                    conns.append(s.split())
                continue
            if s.startswith("*") or not s.strip():
                continue
            tok = s.split()
            if mode == "CAP":
                if len(tok) == 3:
                    caps[tok[1]] = caps.get(tok[1], 0.0) + float(tok[2])
                elif len(tok) == 4:
                    coupling.append((tok[1], tok[2], float(tok[3])))
            elif mode == "RES":
                if len(tok) == 4:
                    res.append((tok[1], tok[2], float(tok[3])))
    if not found:
        raise KeyError(key)
    total = float(header.split()[-1])
    return dict(header=header, total=total, conns=conns, caps=caps, coupling=coupling, res=res)

def logic_and_elmore(lib: Liberty):
    nm = load_name_map(FINAL_SPEF)
    nets = {}
    for n in ["data_mem_quad0.0.0.q0[12]", "_09842_", "_09843_", "net246",
              "build_soc_coursesimsoc_dfi_p0_wrdata[12]"]:
        if n not in nm:
            raise KeyError(n)
        nets[n] = read_net(FINAL_SPEF, nm[n])
    cinv = lib.pin_cap("sky130_fd_sc_hd__inv_1", "A")
    dr, _ = lib.delay("sky130_fd_sc_hd__inv_1", "A", "Y", 0.01, 4 * cinv, "r")
    df, _ = lib.delay("sky130_fd_sc_hd__inv_1", "A", "Y", 0.01, 4 * cinv, "f")
    d_fo4 = (dr + df) / 2.0
    tau = d_fo4 / 5.0
    stages_def = [
        ("data_mem_quad0.0.0.bank0", "sky130_sram_2kbyte_1rw1r_32x512_8", "clk1", "dout1[12]",
         "data_mem_quad0.0.0.q0[12]", "macro", None, None, 0.0072, 0.4349),
        ("_33462_", "sky130_fd_sc_hd__mux2_8", "A0", "X", "_09842_", "cell", "f", 0.0054, 0.0054, 0.3950),
        ("_33463_", "sky130_fd_sc_hd__a221oi_4", "B1", "Y", "_09843_", "cell", "r", 0.6301, 0.6301, 0.6290),
        ("_33464_", "sky130_fd_sc_hd__nor2_4", "B", "Y", "net246", "cell", "f", 0.4402, 0.4402, 0.0924),
        ("output247", "sky130_fd_sc_hd__clkdlybuf4s15_1", "A", "X",
         "build_soc_coursesimsoc_dfi_p0_wrdata[12]", "cell", "f", 0.0970, 0.0970, 0.2034),
    ]
    stages = []
    for inst, cell, pi, po, netname, kind, pol, slew_in, slew, sta_d in stages_def:
        inf = nets[netname]
        gnd = sum(inf["caps"].values())
        cpl = sum(c for _, _, c in inf["coupling"])
        # sink pins from SPEF *CONN
        pin_sum = 0.0
        for tok in inf["conns"]:
            if tok[0] == "*I" and len(tok) >= 5 and tok[2] == "I":
                ref = tok[1]; ccell = tok[4]
                if ":" in ref:
                    _, pin = ref.split(":", 1)
                    pin_sum += lib.pin_cap(ccell, unescape(pin))
        rec = {
            "instance": inst, "cell": cell, "pin_in": pi, "pin_out": po, "net": netname,
            "net_total_cap_pF": round(inf["total"], 6),
            "net_grounded_cap_pF": round(gnd, 6),
            "net_coupling_cap_pF": round(cpl, 6),
            "sink_pin_cap_pF": round(pin_sum, 6),
            "sta_cell_delay_ns": sta_d,
            "sta_input_slew_ns": slew,
        }
        if kind == "macro":
            rec.update({"stage": "hard_macro", "note": "SRAM clk1->dout1 delay from macro liberty/SDF"})
            stages.append(rec); continue
        cin = lib.pin_cap(cell, pi)
        cload_grounded = gnd + pin_sum
        cload_total = inf["total"] + pin_sum
        dt_g, tbl = lib.delay(cell, pi, po, slew, cload_grounded, pol)
        dt_t, _ = lib.delay(cell, pi, po, slew, cload_total, pol)
        # local linear fit from the liberty table at this slew (same transition direction)
        i1, i2, vals = tbl
        def fit(cload, dt):
            c1 = i2[0]; c2 = max(cload, i2[1])
            d1 = lib._interp(i1, i2, vals, slew, c1)
            d2 = lib._interp(i1, i2, vals, slew, c2)
            R = (d2 - d1) / (c2 - c1)
            d0 = d1 - R * c1
            g = R * cin / tau; p = d0 / tau; h = cload / cin
            return dict(R_ns_per_pF=round(R, 4), d0_ns=round(d0, 4),
                        g=round(g, 4), p=round(p, 4), h=round(h, 4),
                        tau_ns=tau, d_hand_ns=tau * (p + g * h),
                        liberty_table_delay_ns=dt)
        rec["stage"] = "standard_cell"
        rec["polarity"] = pol
        rec["cin_pF"] = round(cin, 6)
        rec["grounded_load"] = fit(cload_grounded, dt_g)
        rec["total_load"] = fit(cload_total, dt_t)
        rec["grounded_load"]["cload_pF"] = round(cload_grounded, 6)
        rec["total_load"]["cload_pF"] = round(cload_total, 6)
        stages.append(rec)
    # Elmore on _09842_
    inf = nets["_09842_"]
    netid = nm["_09842_"]
    caps = dict(inf["caps"]); coupling = inf["coupling"]; res = inf["res"]
    net_nodes = set(caps) | {a for a, _, _ in res} | {b for _, b, _ in res}
    adj = {}
    for a, b, r in res:
        adj.setdefault(a, []).append((b, r)); adj.setdefault(b, []).append((a, r))
    root = nm["_33462_"] + ":X"
    sink = nm["_33463_"] + ":B1"
    elmore = {}
    for factor, label in [(0.0, "grounded_only"), (0.5, "half_coupling"), (1.0, "full_coupling")]:
        c2 = dict(caps)
        for a, b, c in coupling:
            ina = a in net_nodes; inb = b in net_nodes
            if ina and inb:
                c2[a] = c2.get(a, 0.0) + factor * c / 2
                c2[b] = c2.get(b, 0.0) + factor * c / 2
            elif ina:
                c2[a] = c2.get(a, 0.0) + factor * c
            elif inb:
                c2[b] = c2.get(b, 0.0) + factor * c
        parent = {root: None}; order = [root]; stack = [root]
        while stack:
            u = stack.pop()
            for v, r in adj.get(u, []):
                if v == parent.get(u) or v in parent: continue
                parent[v] = u; order.append(v); stack.append(v)
        sub = {}
        for u in reversed(order):
            tot = c2.get(u, 0.0)
            for v, r in adj.get(u, []):
                if parent.get(v) == u: tot += sub[v]
            sub[u] = tot
        el = {root: 0.0}
        for u in order[1:]:
            p = parent[u]; redge = next(r for v, r in adj[p] if v == u)
            el[u] = el[p] + redge * sub[u]
        elmore[label] = {
            "total_cap_pF": round(sum(c2.values()), 6),
            "elmore_to_sink_ps": round(el.get(sink, 0.0), 3),
        }
    return {
        "tau_ns": tau,
        "inv1_cin_pF": cinv,
        "fo4_delay_ns": d_fo4,
        "setup_path": {
            "source": "eco_wrapper_sta_setup_paths.rpt",
            "arrival_ns": 9.4710, "required_ns": 9.5000, "slack_ns": 0.0290,
            "wire_delay_sum_ns": round(0.0005 + 0.2972 + 0.0053 + 0.0026 + 0.0001, 4),
            "stages": stages,
        },
        "elmore_net_09842": {
            "driver": "_33462_/X", "sink": "_33463_/B1",
            "header": inf["header"], "wire_delay_sta_ns": 0.2972,
            "coupling_fraction": round(sum(c for _, _, c in coupling) / inf["total"], 4),
            **elmore,
        },
    }

def power_calc(lib: Liberty):
    def parse_saif(path):
        duration = None; activities = {}; cur = None; in_net = False
        rx = re.compile(r"^\(([^\s\)]+)\s+\(T0\s+(\d+)\)\s+\(T1\s+(\d+)\).*?\(TC\s+(\d+)\)")
        with gzip.open(path, "rt", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if s.startswith("(DURATION"):
                    duration = int(re.search(r"\(DURATION\s+(\d+)\)", s).group(1))
                if s.startswith("(INSTANCE"):
                    name = s[len("(INSTANCE"):].strip()
                    if name in ("TOP", "cpu_student_mini_physical_top_asic"):
                        cur = None
                    else:
                        cur = unescape(name); activities.setdefault(cur, {})
                elif s == "(NET":
                    in_net = True
                if cur is not None and in_net:
                    m = rx.match(s)
                    if m: activities[cur][unescape(m.group(1))] = int(m.group(4))
                if cur is not None and s == ")" and line.startswith("   )") and not line.startswith("    )"):
                    cur = None; in_net = False
        return duration, activities
    duration, activities = parse_saif(SAIF)
    nm = {}
    with gzip.open(BASE_SPEF, "rt", errors="ignore") as f:
        inmap = False
        for line in f:
            s = line.strip()
            if s.startswith("*NAME_MAP"): inmap = True; continue
            if inmap:
                if s.startswith("*PORTS") or s.startswith("*D_NET"): break
                p = s.split()
                if len(p) == 2 and p[0].startswith("*") and p[0][1:].isdigit():
                    nm[p[0]] = unescape(p[1])
    nets = []; cur = None; mode = None
    with gzip.open(BASE_SPEF, "rt", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if s.startswith("*D_NET"):
                p = s.split()
                if len(p) >= 3 and p[1] in nm:
                    cur = {"name": nm[p[1]], "wire_cap": float(p[2]), "driver": None, "sinks": []}
                    nets.append(cur)
                else:
                    cur = None
                mode = None; continue
            if s.startswith("*END"):
                cur = None; mode = None; continue
            if cur is None: continue
            if s.startswith("*CONN"): mode = "CONN"; continue
            if s.startswith("*CAP") or s.startswith("*RES"): mode = None; continue
            if mode == "CONN" and s.startswith("*I "):
                tok = s.split()
                if len(tok) >= 5 and tok[2] in ("I", "O") and ":" in tok[1]:
                    iname, pin = tok[1].split(":", 1)
                    iname = nm.get(iname, unescape(iname)); pin = unescape(pin)
                    if tok[2] == "O": cur["driver"] = (iname, pin, tok[4])
                    else: cur["sinks"].append((iname, pin, tok[4]))
    ncycles = duration / 10000.0
    V = 1.8; f = 1e8
    alpha_cap_wire = alpha_cap_pin = 0.0
    clk_alpha_wire = clk_alpha_pin = 0.0
    total_cap_wire_pin = 0.0; matched = 0; total_wire = 0.0
    for n in nets:
        pin_cap = sum(lib.pin_cap(cell, pin) for _, pin, cell in n["sinks"])
        total_cap_wire_pin += n["wire_cap"] + pin_cap
        total_wire += n["wire_cap"]
        d = n["driver"]
        if not d: continue
        iname, pin, cell = d
        tc = activities.get(iname, {}).get(pin)
        if tc is None: continue
        matched += 1
        alpha = tc / (2.0 * ncycles)
        alpha_cap_wire += n["wire_cap"] * alpha
        alpha_cap_pin += pin_cap * alpha
        if "clk" in n["name"].lower():
            clk_alpha_wire += n["wire_cap"] * alpha
            clk_alpha_pin += pin_cap * alpha
    def mW(ac): return ac * 1e-12 * V * V * f * 1000.0
    alpha_total = alpha_cap_wire + alpha_cap_pin
    return {
        "saif": str(SAIF.relative_to(ROOT)),
        "spef": str(BASE_SPEF.relative_to(ROOT)),
        "duration_ps": duration, "clock_period_ps": 10000.0, "cycles": ncycles,
        "voltage_V": V, "frequency_Hz": f,
        "matched_nets": matched, "total_nets": len(nets),
        "total_wire_cap_pF": round(total_wire, 4),
        "total_wire_plus_pin_cap_pF": round(total_cap_wire_pin, 4),
        "alpha_weighted_cap": {
            "wire_only_pF": round(alpha_cap_wire, 4),
            "pin_pF": round(alpha_cap_pin, 4),
            "wire_plus_pin_pF": round(alpha_total, 4),
        },
        "hand_switching_power_mW": {
            "wire_only": round(mW(alpha_cap_wire), 4),
            "wire_plus_pin": round(mW(alpha_total), 4),
            "clock_wire_only": round(mW(clk_alpha_wire), 4),
            "clock_wire_plus_pin": round(mW(clk_alpha_wire + clk_alpha_pin), 4),
        },
        "report_p3_seed01_mW": {
            "internal": 121.7966601252556,
            "switching": 48.25272038578987,
            "leakage": 0.4218120011501014,
            "total": 170.47119140625,
            "clock_switching": 36.33177280426025,
        },
        "file": "cpu/assets/power/p3-seed01/power.json",
        "deviation_percent": {
            "switching_wire_plus_pin_vs_report": round((mW(alpha_total) - 48.25272038578987) / 48.25272038578987 * 100.0, 4),
            "switching_wire_only_vs_report": round((mW(alpha_cap_wire) - 48.25272038578987) / 48.25272038578987 * 100.0, 4),
            "clock_wire_plus_pin_vs_report": round((mW(clk_alpha_wire + clk_alpha_pin) - 36.33177280426025) / 36.33177280426025 * 100.0, 4),
            "switching_hand_vs_total_report": round((mW(alpha_total) - 170.47119140625) / 170.47119140625 * 100.0, 4),
        },
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--liberty", default="/home/ywt/cpu-resignoff/orfs-flow/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib")
    args = ap.parse_args()
    t0 = time.time()
    lib = Liberty(Path(args.liberty))
    out = {"generated_by": "cpu/submission/scripts/b1_hand_calc.py"}
    out["logic_effort_and_elmore"] = logic_and_elmore(lib)
    out["power_alpha_cv2f"] = power_calc(lib)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    print("elapsed_s", round(time.time() - t0, 2), "->", OUT)

if __name__ == "__main__":
    main()
