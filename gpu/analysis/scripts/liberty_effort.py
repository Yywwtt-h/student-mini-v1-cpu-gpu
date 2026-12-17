#!/usr/bin/env python3
"""Characterize per-cell logical-effort parameters from the sky130 Liberty file.

Model used in the GPU hand calculation:
  delay = d0 + R * C_load                      (fixed reference input slew)
  tau   = R_inv1 * C_in_inv1                   (logical-effort time unit)
  g     = R_cell * C_in_pin / tau              (characterized logical effort)
  p     = d0 / tau                             (characterized parasitic delay)
The table lookup is evaluated on a linear delay-vs-load fit from the 7x7
NLDM timing tables at a reference input slew of about 53 ps.
"""
from __future__ import annotations

import re
from pathlib import Path

DEFAULT_LIB = Path(
    "/home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/"
    "sky130_fd_sc_hd__tt_025C_1v80.lib"
)
REF_SLEW_INDEX = 0  # 0.010 ns, closest to ideal-step logical-effort assumption


def _brace_end(text: str, open_pos: int) -> int:
    depth = 0
    in_str = False
    i = open_pos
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


def _groups(text: str, keyword: str):
    pat = re.compile(r"\b" + keyword + r"\s*\(\s*\)\s*\{")
    pos = 0
    while True:
        m = pat.search(text, pos)
        if not m:
            return
        start = m.end() - 1
        end = _brace_end(text, start)
        yield text[start:end]
        pos = end


def _find_blocks(text: str, keyword: str, pattern: str):
    """Yield (name, body) for keyword blocks like pin/cell with quoted name."""
    pat = re.compile(keyword + r"\s*\(\s*\"?([^\s\")]+)\"?\s*\)\s*\{")
    pos = 0
    while True:
        m = pat.search(text, pos)
        if not m:
            return
        start = m.end() - 1
        end = _brace_end(text, start)
        yield m.group(1), text[start:end]
        pos = end


def parse_library(path: Path | str = DEFAULT_LIB):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    cells = {}
    for cell_name, cell_body in _find_blocks(text, "cell", None):
        pins = {}
        for pin_name, pin_body in _find_blocks(cell_body, "pin", None):
            cap_m = re.search(r"(?<![A-Za-z_])capacitance\s*:\s*([-+0-9.eE]+)\s*;", pin_body)
            timings = []
            for tbody in _groups(pin_body, "timing"):
                rel_m = re.search(r'related_pin\s*:\s*"([^"]+)"', tbody)
                related = rel_m.group(1) if rel_m else None
                tables = {}
                for kind in ("cell_rise", "cell_fall"):
                    km = re.search(kind + r"\s*\([^)]*\)\s*\{", tbody)
                    if not km:
                        continue
                    kstart = km.end() - 1
                    kend = _brace_end(tbody, kstart)
                    tab = tbody[kstart:kend]
                    vals_m = re.search(r"values\s*\((.*?)\)\s*;", tab, re.S)
                    idx1_m = re.search(r'index_1\s*\(\s*"([^"]*)"\s*\)', tab)
                    idx2_m = re.search(r'index_2\s*\(\s*"([^"]*)"\s*\)', tab)
                    if not (vals_m and idx1_m and idx2_m):
                        continue
                    idx1 = [float(x) for x in idx1_m.group(1).replace("\\", "").split(",") if x.strip()]
                    idx2 = [float(x) for x in idx2_m.group(1).replace("\\", "").split(",") if x.strip()]
                    vals_text = vals_m.group(1).replace("\\", "")
                    rows = []
                    for row in re.findall(r'"([^"]*)"', vals_text):
                        rows.append([float(x) for x in row.split(",") if x.strip()])
                    tables[kind] = (idx1, idx2, rows)
                timings.append((related, tables))
            pins[pin_name] = dict(cap=float(cap_m.group(1)) if cap_m else None, timings=timings)
        cells[cell_name] = pins
    return cells


def _fit_delay(tables) -> tuple[float, float] | None:
    """Return (slope ns/pF, intercept ns) from NLDM rise/fall tables."""
    slopes = []
    intercepts = []
    for kind in ("cell_fall", "cell_rise"):
        if kind not in tables:
            continue
        idx1, idx2, rows = tables[kind]
        if not rows or len(rows) <= REF_SLEW_INDEX:
            continue
        row = rows[REF_SLEW_INDEX]
        xs = idx2[: len(row)]
        ys = row
        n = len(xs)
        if n < 2:
            continue
        mean_x = sum(xs) / n
        mean_y = sum(ys) / n
        denom = sum((x - mean_x) ** 2 for x in xs)
        if denom <= 0:
            continue
        slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / denom
        intercept = mean_y - slope * mean_x
        slopes.append(slope)
        intercepts.append(intercept)
    if not slopes:
        return None
    return sum(slopes) / len(slopes), sum(intercepts) / len(intercepts)


def _interp1(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def _interp2(idx1, idx2, rows, x1, x2):
    # clamp to table bounds
    x1 = min(max(x1, idx1[0]), idx1[-1])
    x2 = min(max(x2, idx2[0]), idx2[-1])
    # interpolate along index_2 for each row, then along index_1
    row_vals = []
    for r in range(len(idx1)):
        row = rows[min(r, len(rows) - 1)]
        row_vals.append(_interp1(idx2[: len(row)], row, x2))
    return _interp1(idx1[: len(row_vals)], row_vals, x1)


def eval_cell_delay(cells: dict, cell: str, in_pin: str, out_pin: str,
                    input_slew_ns: float, load_pf: float, edge: str | None = None):
    """Evaluate the NLDM cell arc delay (ns) at a given input slew and load."""
    if cell not in cells:
        raise KeyError(f"cell not in liberty: {cell}")
    out_pins = cells[cell].get(out_pin)
    if not out_pins:
        raise KeyError(f"output pin missing: {cell}/{out_pin}")
    timings = out_pins["timings"]
    arc_tables = None
    for related, tables in timings:
        if related == in_pin:
            arc_tables = tables
            break
    if arc_tables is None:
        for related, tables in timings:
            arc_tables = tables
            break
    if arc_tables is None:
        raise ValueError(f"no timing table: {cell}/{in_pin}->{out_pin}")
    vals = []
    if edge == "^" and "cell_rise" in arc_tables:
        kinds = ["cell_rise"]
    elif edge == "v" and "cell_fall" in arc_tables:
        kinds = ["cell_fall"]
    else:
        kinds = [k for k in ("cell_rise", "cell_fall") if k in arc_tables]
    for kind in kinds:
        idx1, idx2, rows = arc_tables[kind]
        vals.append(_interp2(idx1, idx2, rows, input_slew_ns, load_pf))
    return sum(vals) / len(vals)


def cell_effort(cells: dict, cell: str, in_pin: str, out_pin: str, tau: float | None = None):
    """Return dict(g,p,pin_cap_pf,slope_ns_per_pf,intercept_ns,tau) for a cell arc."""
    if cell not in cells:
        raise KeyError(f"cell not in liberty: {cell}")
    pins = cells[cell]
    in_cap = pins.get(in_pin, {}).get("cap")
    if in_cap is None:
        raise KeyError(f"input pin cap missing: {cell}/{in_pin}")
    out_pins = pins.get(out_pin)
    if not out_pins:
        # Some cells use a single output pin; if the caller used Y/X try peers.
        raise KeyError(f"output pin missing: {cell}/{out_pin}")
    arc = None
    for related, tables in out_pins["timings"]:
        if related == in_pin:
            arc = _fit_delay(tables)
            if arc:
                break
    if arc is None:
        # fall back to first available arc (single-input cells)
        for related, tables in out_pins["timings"]:
            arc = _fit_delay(tables)
            if arc:
                break
    if arc is None:
        raise ValueError(f"no timing table: {cell}/{in_pin}->{out_pin}")
    slope, intercept = arc
    if tau is None:
        inv_pins = cells["sky130_fd_sc_hd__inv_1"]
        inv_cap = inv_pins["A"]["cap"]
        inv_arc = None
        for related, tables in inv_pins["Y"]["timings"]:
            if related == "A":
                inv_arc = _fit_delay(tables)
                break
        if inv_arc is None:
            raise ValueError("cannot characterize inv_1 timing")
        tau = inv_arc[0] * inv_cap
    g = slope * in_cap / tau
    p = intercept / tau
    return dict(
        g=g,
        p=p,
        pin_cap_pf=in_cap,
        slope_ns_per_pf=slope,
        intercept_ns=intercept,
        tau_ns=tau,
    )


if __name__ == "__main__":
    cells = parse_library()
    print("cells:", len(cells))
    inv = cells["sky130_fd_sc_hd__inv_1"]
    inv_cap = inv["A"]["cap"]
    inv_arc = next(_fit_delay(t) for rel, t in inv["Y"]["timings"] if rel == "A")
    tau = inv_arc[0] * inv_cap
    print("inv_1 cap", inv_cap, "slope", inv_arc[0], "intercept", inv_arc[1], "tau_ns", tau)
    for cell, inp, out in [
        ("sky130_fd_sc_hd__buf_2", "A", "X"),
        ("sky130_fd_sc_hd__buf_6", "A", "X"),
        ("sky130_fd_sc_hd__clkbuf_2", "A", "X"),
        ("sky130_fd_sc_hd__nand2_1", "A", "Y"),
        ("sky130_fd_sc_hd__a221oi_4", "A1", "Y"),
        ("sky130_fd_sc_hd__a21oi_1", "A1", "Y"),
        ("sky130_fd_sc_hd__mux4_2", "A0", "X"),
        ("sky130_fd_sc_hd__o21ai_0", "A1", "Y"),
    ]:
        print(cell, inp, out, cell_effort(cells, cell, inp, out, tau))
