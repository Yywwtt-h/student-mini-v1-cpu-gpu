#!/usr/bin/env python3
"""Generate the small one-point SVG figures referenced by cpu/submission/report/REPORT.md."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "cpu/submission/report/figures"
OUT.mkdir(parents=True, exist_ok=True)

def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def svg_header(w, h, title, subtitle):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="100%" height="100%" fill="#ffffff"/>
<text x="24" y="32" font-family="Arial, sans-serif" font-size="20" font-weight="bold" fill="#111">{esc(title)}</text>
<text x="24" y="54" font-family="Arial, sans-serif" font-size="13" fill="#444">{esc(subtitle)}</text>
'''

def bar_chart(filename, title, subtitle, rows, unit, color_map=None, max_val=None):
    W=1000; left=300; right=80; top=80; row_h=44
    H=top+len(rows)*row_h+60
    if max_val is None: max_val=max(v for _,v in rows)
    parts=[svg_header(W,H,title,subtitle)]
    plot_w=W-left-right
    for i,(label,val) in enumerate(rows):
        y=top+i*row_h
        w=plot_w*val/max_val
        color=(color_map or {}).get(label,'#3b78c4')
        parts.append(f'<text x="{left-12}" y="{y+22}" text-anchor="end" font-family="Arial, sans-serif" font-size="14" fill="#222">{esc(label)}</text>')
        parts.append(f'<rect x="{left}" y="{y+4}" width="{w:.1f}" height="26" fill="{color}"/>')
        parts.append(f'<text x="{left+w+8}" y="{y+23}" font-family="Arial, sans-serif" font-size="13" fill="#222">{val:,.4g} {esc(unit)}</text>')
    parts.append('</svg>\n')
    (OUT/filename).write_text(''.join(parts), encoding='utf-8')

bar_chart("fig1_critical_path_stages.svg",
          "Final A2 setup path: STA delay by stage (ns)",
          "One point: long net _09842_ wire delay 0.2972 ns is the largest wire segment; SRAM+mux+a221oi dominate cell delay.",
          [("SRAM macro clk1->dout1",0.4349),("wire dout1->mux",0.0005),("mux2_8",0.3950),
           ("wire _09842_ (long)",0.2972),("a221oi_4",0.6290),("wire a221oi->nor2",0.0053),
           ("nor2_4",0.0924),("wire nor2->buf",0.0026),("clkdlybuf4s15_1",0.2034),("wire buf->port",0.0001)],
          "ns",
          {"SRAM macro clk1->dout1":"#2e8b57","wire dout1->mux":"#d9822b","mux2_8":"#3b78c4",
           "wire _09842_ (long)":"#d9822b","a221oi_4":"#3b78c4","wire a221oi->nor2":"#d9822b",
           "nor2_4":"#3b78c4","wire nor2->buf":"#d9822b","clkdlybuf4s15_1":"#3b78c4","wire buf->port":"#d9822b"},
          max_val=0.7)

bar_chart("fig2_ablation_cycles.svg",
          "Interactive RTL ablations: whole-session Q&A cycles",
          "One point: disabling Q5.11 fast path makes Q&A slower than baseline; no_q5_fast = 12,245,980 cycles.",
          [("baseline",12061254),("no_q5_fast",12245980),("no_q22_fast",10932018),
           ("no_inline",9961161),("optimized",9663201)],
          "cycles",
          {"baseline":"#777777","no_q5_fast":"#c0392b","no_q22_fast":"#e08a1e","no_inline":"#7f8c8d","optimized":"#2e8b57"})

bar_chart("fig3_ablation_ibus.svg",
          "Interactive RTL ablations: I-bus bytes",
          "One point: no_q5_fast has the largest instruction-bus traffic (4.905M bytes), explaining its cycle regression.",
          [("baseline",4061984),("no_q5_fast",4905024),("no_q22_fast",2638848),
           ("no_inline",1556544),("optimized",1015872)],
          "bytes",
          {"baseline":"#777777","no_q5_fast":"#c0392b","no_q22_fast":"#e08a1e","no_inline":"#7f8c8d","optimized":"#2e8b57"})

# Fig 4: three panels (first token, per token, whole session) with local scaling.
W=1100; H=430; top=110
rows=[("first token",33.682,26.931,"-20.04%"),("avg token 1..10",8.492,7.005,"-17.51%"),("whole session",118.608,96.984,"-18.23%")]
parts=[svg_header(W,H,"NanoChat one-shot RTL timing (100 MHz, ms)","One point: first-token, per-token and whole-session times all drop; primary P3 metric whole-session -18.23%.")]
panel_w=(W-60)/3
for pi,(name,b,o,pct) in enumerate(rows):
    x0=30+pi*panel_w
    maxv=max(b,o)*1.25
    base_y=H-70; h_plot=230
    bw=70
    for j,(lab,v,col) in enumerate([("baseline",b,"#777777"),("optimized",o,"#2e8b57")]):
        bx=x0+20+j*(bw+30)
        bh=h_plot*v/maxv
        parts.append(f'<rect x="{bx:.1f}" y="{base_y-bh:.1f}" width="{bw}" height="{bh:.1f}" fill="{col}"/>')
        parts.append(f'<text x="{bx+bw/2:.1f}" y="{base_y-bh-8:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" fill="#222">{v:.3f} ms</text>')
        parts.append(f'<text x="{bx+bw/2:.1f}" y="{base_y+18}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#333">{lab}</text>')
    parts.append(f'<text x="{x0+panel_w/2:.1f}" y="{base_y+48}" text-anchor="middle" font-family="Arial, sans-serif" font-size="14" font-weight="bold" fill="#111">{name} ({pct})</text>')
parts.append('</svg>\n')
(OUT/"fig4_nanochat_timing.svg").write_text(''.join(parts), encoding='utf-8')
print("wrote", sorted(p.name for p in OUT.glob('*.svg')))
