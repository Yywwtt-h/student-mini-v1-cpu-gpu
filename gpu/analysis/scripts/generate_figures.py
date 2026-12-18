#!/usr/bin/env python3
"""Generate compact one-point SVG figures for the GPU report."""
from __future__ import annotations

import json
from pathlib import Path
from xml.sax.saxutils import escape

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
OUT = REPO / "gpu/evidence/figures"
OPT = REPO / "gpu/optimizations/p3-gpu-fast-numeric/results"


def text(x, y, s, size=14, anchor="start", weight="normal", fill="#1f2937"):
    return (f'<text x="{x}" y="{y}" font-family="Segoe UI, Arial, sans-serif" '
            f'font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
            f'fill="{fill}">{escape(str(s))}</text>')


def write_svg(name: str, width: int, height: int, body: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        *body,
        '</svg>',
    ]
    (OUT / name).write_text("\n".join(svg) + "\n", encoding="utf-8")


def speedup_figure() -> None:
    metrics = json.loads((OPT / "metrics.json").read_text(encoding="utf-8"))
    s = metrics["summary"]
    rows = [
        ("P1", s["operators"]["p1"]["speedup_geomean"]),
        ("P2", s["operators"]["p2"]["speedup_geomean"]),
        ("P3", s["operators"]["p3"]["speedup_geomean"]),
        ("all 1000", s["speedup_geomean_all"]),
    ]
    width, height = 760, 430
    left, right, top, bottom = 80, 40, 70, 80
    plot_w = width - left - right
    plot_h = height - top - bottom
    vmax = 2.2
    body = [text(30, 32, "GPU P3 fast-numeric: per-operator geomean cycle speedup", 20, weight="bold"),
            text(30, 54, "P3 (1.976x) carries the overall 1000-record geomean to 1.257x", 13, fill="#4b5563")]
    # axes and grid
    for v in [0, 0.5, 1.0, 1.5, 2.0]:
        y = top + plot_h - (v / vmax) * plot_h
        body.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="#d1d5db" stroke-width="1"/>')
        body.append(text(left - 10, y + 5, f"{v:.1f}x", 12, anchor="end", fill="#4b5563"))
    ones_y = top + plot_h - (1.0 / vmax) * plot_h
    body.append(f'<line x1="{left}" y1="{ones_y:.1f}" x2="{width-right}" y2="{ones_y:.1f}" stroke="#111827" stroke-dasharray="5 4" stroke-width="1.5"/>')
    body.append(text(width - right - 4, ones_y - 7, "no change (1.0x)", 11, anchor="end"))
    n = len(rows)
    slot = plot_w / n
    bar_w = slot * 0.55
    for i, (label, val) in enumerate(rows):
        x = left + i * slot + (slot - bar_w) / 2
        h = (val / vmax) * plot_h
        y = top + plot_h - h
        color = "#2563eb" if label != "P3" else "#dc2626"
        body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" fill="{color}" rx="2"/>')
        body.append(text(x + bar_w / 2, y - 8, f"{val:.3f}x", 14, anchor="middle", weight="bold"))
        body.append(text(x + bar_w / 2, height - bottom + 26, label, 14, anchor="middle"))
    body.append(text(left, height - 18, "Bars: geometric mean of baseline_cycles / optimized_cycles over the stated records.", 11, fill="#6b7280"))
    write_svg("p3-speedup.svg", width, height, body)


def ablation_figure() -> None:
    data = json.loads((OPT / "ablations.json").read_text(encoding="utf-8"))
    labels = [
        ("baseline", "baseline"),
        ("no_q5_pow2", "no Q5 pow2"),
        ("no_q22_pow2", "no Q22 pow2"),
        ("no_both_pow2", "no both pow2"),
        ("final_v3", "final v3"),
        ("alt_fast_numeric_packed", "final + packed"),
    ]
    rows = []
    for key, label in labels:
        sample = data[key]["samples"].get("670")
        if sample:
            rows.append((label, sample["cycles"]))
    rows.sort(key=lambda x: x[1])
    width, height = 900, 460
    left, right, top, bottom = 80, 280, 70, 75
    plot_w = width - left - right
    plot_h = height - top - bottom
    vmax = max(v for _, v in rows) * 1.05
    body = [text(30, 32, "Ablation at ordinal 670: disabling helper conversions raises cycles", 20, weight="bold"),
            text(30, 54, "Same earlier ae31 boundary, class 0, output matched baseline in every variant", 13, fill="#4b5563")]
    n = len(rows)
    slot = plot_h / n
    bar_h = slot * 0.58
    for i, (label, val) in enumerate(rows):
        y = top + i * slot + (slot - bar_h) / 2
        w = (val / vmax) * plot_w
        color = "#dc2626" if label in ("baseline", "no Q5 pow2", "no both pow2") else ("#059669" if label == "final v3" else "#6b7280")
        if label == "final + packed":
            color = "#b45309"
        body.append(f'<rect x="{left}" y="{y:.1f}" width="{w:.1f}" height="{bar_h:.1f}" fill="{color}" rx="2"/>')
        body.append(text(left + w + 8, y + bar_h/2 + 5, f"{val:,}", 13, weight="bold"))
        body.append(text(left - 10, y + bar_h/2 + 5, label, 13, anchor="end"))
    body.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height-bottom}" stroke="#111827" stroke-width="1"/>')
    body.append(text(left, height - 20, "Cycles for one P3 valid record (ordinal 670); lower is better.", 11, fill="#6b7280"))
    write_svg("ablation-670.svg", width, height, body)


def antenna_figure() -> None:
    rounds = json.loads((REPO / "gpu/evidence/top-route-fixes/antenna_repair_rounds.json").read_text(encoding="utf-8"))
    points = [("initial", rounds[0]["before"])] + [(f"r{r['round']}", r["after"]) for r in rounds]
    width, height = 760, 430
    left, right, top, bottom = 80, 50, 70, 80
    plot_w = width - left - right
    plot_h = height - top - bottom
    vmax = max(v for _, v in points) * 1.08
    body = [text(30, 32, "Top-level antenna repair: 762 violating nets to zero in 7 rounds", 20, weight="bold"),
            text(30, 54, "Every post-route repair round kept top-level detailed-route DRC at 0", 13, fill="#4b5563")]
    xs = []
    for i, (label, val) in enumerate(points):
        x = left + (i / (len(points) - 1)) * plot_w
        xs.append(x)
        y = top + plot_h - (val / vmax) * plot_h
        if i > 0:
            px = xs[i-1]
            pval = points[i-1][1]
            py = top + plot_h - (pval / vmax) * plot_h
            body.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="#2563eb" stroke-width="2.5"/>')
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#2563eb"/>')
        body.append(text(x, y - 12, str(val), 12, anchor="middle", weight="bold"))
        body.append(text(x, height - bottom + 26, label, 12, anchor="middle"))
    body.append(f'<line x1="{left}" y1="{top+plot_h}" x2="{width-right}" y2="{top+plot_h}" stroke="#111827"/>')
    body.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" stroke="#111827"/>')
    body.append(text(left - 10, top + 5, str(int(vmax)), 12, anchor="end", fill="#4b5563"))
    body.append(text(left - 10, top + plot_h + 5, "0", 12, anchor="end", fill="#4b5563"))
    body.append(text(left, height - 20, "Violating nets before/after each antenna repair round (gpu/evidence/top-route-fixes/antenna_repair_rounds.json).", 11, fill="#6b7280"))
    write_svg("top-antenna.svg", width, height, body)


def power_figure() -> None:
    path = REPO / "gpu/evidence/handcalc/power-abcvf.json"
    if not path.is_file():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    # use one seed-1 record? report module totals from completion
    report = json.loads((REPO / "gpu/assets/power/completion.json").read_text(encoding="utf-8"))
    rec = next(r for r in report["records"] if r["seed"] == 1 and r["operator"] == "p1")
    names = []
    hand = []
    rep = []
    for m in data["modules"]:
        nm = m["module"]
        names.append(nm.replace("vortex_physical_top", "top") if nm == "vortex_physical_top" else nm.replace("vortex_physical_top_", ""))
        hand.append(m["wire_plus_pin_switching_power_w"] * 1e3)
        if nm == "vortex_physical_top":
            # top switching-only component from its power report (mW)
            rep.append(0.5983626469969749)
        else:
            rep.append(rec["blocks"][nm]["total_mw"])
    width, height = 900, 460
    left, right, top, bottom = 90, 40, 75, 85
    plot_w = width - left - right
    plot_h = height - top - bottom
    vmax = max(rep) * 1.1
    body = [text(30, 32, "Alpha*C*V^2*f estimate vs OpenROAD power report by module", 20, weight="bold"),
            text(30, 55, "Hand estimate 273.5 mW (wire+load pin) vs report 1263.2 mW dynamic; missing cell internal power dominates", 12, fill="#4b5563")]
    n = len(names)
    slot = plot_w / n
    bw = slot * 0.32
    for i, nm in enumerate(names):
        base_x = left + i * slot + slot * 0.12
        for j, (val, color, lab) in enumerate([(hand[i], "#2563eb", "hand"), (rep[i], "#9ca3af", "report")]):
            x = base_x + j * (bw + 4)
            h = (val / vmax) * plot_h
            y = top + plot_h - h
            body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{color}" rx="2"/>')
            body.append(text(x + bw/2, y - 5, f"{val:.2f}", 10, anchor="middle"))
        body.append(text(left + i*slot + slot/2, height - bottom + 28, nm, 13, anchor="middle"))
    body.append(text(width-right-10, top+14, "blue = alpha*C*V^2*f (wire+pin)", 12, anchor="end", fill="#2563eb"))
    body.append(text(width-right-10, top+32, "gray = report (top: switching; blocks: dynamic total)", 12, anchor="end", fill="#4b5563"))
    body.append(f'<line x1="{left}" y1="{top+plot_h}" x2="{width-right}" y2="{top+plot_h}" stroke="#111827"/>')
    body.append(text(left, height - 18, "Power in mW; seed p1-seed01, tt/1.8 V/25 C, 100 MHz SAIF window 1.08003 ms. Top report bar is switching-only (0.598 mW); block bars are total dynamic.", 10, fill="#6b7280"))
    write_svg("power-abcvf.svg", width, height, body)


def logical_effort_figure() -> None:
    path = REPO / "gpu/evidence/handcalc/logical-effort-vs-sta.json"
    if not path.is_file():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    stages = data["stages"]
    width, height = 780, 520
    left, right, top, bottom = 90, 50, 80, 80
    plot_w = width - left - right
    plot_h = height - top - bottom
    import math
    lo, hi = math.log10(0.03), math.log10(4.0)

    def sx(v):
        return left + (math.log10(v) - lo) / (hi - lo) * plot_w

    def sy(v):
        return top + plot_h - (math.log10(v) - lo) / (hi - lo) * plot_h

    body = [
        text(30, 32, "Characterized logical effort vs STA cell delay (43 data-path stages)", 20, weight="bold"),
        text(30, 54, "38/43 stages within 50%; the largest misses are slow-slew mux4/nand2 gates", 13, fill="#4b5563"),
    ]
    # grid
    for tick in [0.03, 0.1, 0.3, 1.0, 3.0]:
        x = sx(tick); y = sy(tick)
        body.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        body.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top+plot_h}" stroke="#e5e7eb"/>')
        body.append(text(left - 8, y + 4, f"{tick:g}", 11, anchor="end", fill="#6b7280"))
        body.append(text(x, height - bottom + 20, f"{tick:g}", 11, anchor="middle", fill="#6b7280"))
    # diagonal y=x
    body.append(f'<line x1="{sx(0.03):.1f}" y1="{sy(0.03):.1f}" x2="{sx(4):.1f}" y2="{sy(4):.1f}" stroke="#111827" stroke-dasharray="5 4"/>')
    for s in stages:
        x = sx(max(s["d_le_ns"], 0.03))
        y = sy(max(s["delay_ns"], 0.03))
        err = abs(s["le_error_pct"] or 0)
        color = "#dc2626" if err > 50 else "#2563eb"
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4 if err <= 50 else 6}" fill="{color}" fill-opacity="0.8"/>')
        if err > 80:
            body.append(text(x + 8, y - 6, s["cell"].replace("sky130_fd_sc_hd__", ""), 11, fill="#b91c1c"))
    body.append(text(left + plot_w / 2, height - 24, "STA cell delay (ns, log scale)", 12, anchor="middle"))
    # rotated y label via transform
    body.append(f'<text x="22" y="{top + plot_h/2}" font-family="Segoe UI, Arial, sans-serif" font-size="12" text-anchor="middle" fill="#1f2937" transform="rotate(-90 22 {top + plot_h/2})">Logical-effort estimate (ns, log scale)</text>')
    body.append(text(left, top - 10, "dashed: y = x", 11, fill="#4b5563"))
    write_svg("logical-effort.svg", width, height, body)


def p2_prediction_figure() -> None:
    path = REPO / "gpu/optimizations/p2-gpu-fast-numeric/results/comparison.json"
    if not path.is_file():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    cases = data["cases"]
    width, height = 780, 520
    left, right, top, bottom = 85, 45, 75, 80
    plot_w = width - left - right
    plot_h = height - top - bottom
    xmin, xmax = 0.995, 1.045
    ymin, ymax = 0.995, 1.245

    def sx(v):
        return left + (v - xmin) / (xmax - xmin) * plot_w

    def sy(v):
        return top + plot_h - (v - ymin) / (ymax - ymin) * plot_h

    body = [
        text(30, 32, "P2 pre-registered prediction vs measured GPU RTL speedup", 20, weight="bold"),
        text(30, 54, "All 34 cases sit above y=x: cycle transfer 10.71 held, saved-instruction count was underestimated", 13, fill="#4b5563"),
    ]
    for tick in [1.00, 1.01, 1.02, 1.03, 1.04]:
        x = sx(tick)
        body.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top+plot_h}" stroke="#e5e7eb"/>')
        body.append(text(x, height - bottom + 20, f"{tick:.2f}x", 11, anchor="middle", fill="#6b7280"))
    for tick in [1.00, 1.05, 1.10, 1.15, 1.20]:
        y = sy(tick)
        body.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        body.append(text(left - 8, y + 4, f"{tick:.2f}x", 11, anchor="end", fill="#6b7280"))
    body.append(f'<line x1="{left}" y1="{sy(1.0):.1f}" x2="{width-right}" y2="{sy(1.0):.1f}" stroke="#111827" stroke-dasharray="4 3"/>')
    # y = x diagonal within the visible range
    x_end = min(xmax, ymax)
    body.append(f'<line x1="{sx(xmin):.1f}" y1="{sy(xmin):.1f}" x2="{sx(x_end):.1f}" y2="{sy(x_end):.1f}" stroke="#111827" stroke-width="1.5"/>')
    body.append(text(sx(1.038), sy(1.045), "predicted = measured", 11, anchor="end"))
    for c in cases:
        x = sx(c["predicted_speedup_geomean"])
        y = sy(c["measured_speedup_geomean"])
        color = "#2563eb" if c["expected_status"] == "OK" else "#6b7280"
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}" fill-opacity="0.85"/>')
        if c["case_id"] in ("P2-MINI-13", "P2-MINI-01", "P2-MINI-34", "P2-MINI-18"):
            body.append(text(x + 7, y - 6, c["case_id"].replace("P2-", ""), 10, fill="#374151"))
    body.append(text(left + plot_w / 2, height - 22, "Pre-registered predicted speedup (x)", 12, anchor="middle"))
    body.append(f'<text x="22" y="{top + plot_h/2}" font-family="Segoe UI, Arial, sans-serif" font-size="12" text-anchor="middle" fill="#1f2937" transform="rotate(-90 22 {top + plot_h/2})">Measured GPU RTL speedup (x)</text>')
    body.append(text(left, height - 58, "blue = 260 OK cases; gray = 80 error cases (layout-only ~1.017x); y=x line shows prediction would require measured=predicted.", 10, fill="#6b7280"))
    write_svg("p2-pred-vs-measured.svg", width, height, body)


def main() -> int:
    speedup_figure()
    ablation_figure()
    antenna_figure()
    power_figure()
    logical_effort_figure()
    p2_prediction_figure()
    print("wrote figures to", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
