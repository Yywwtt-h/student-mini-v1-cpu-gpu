import re, sys
from pathlib import Path
sys.path.insert(0,'/home/ywt/gpu-resignoff/sources')
from scripts.student_mini_gatesim import liberty_cells, parse_expr

OUT=Path('/home/ywt/gpu-resignoff/gate-verilator')
OUT.mkdir(exist_ok=True)
lib=Path('/home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib')
lc=liberty_cells(lib)
base=Path('/home/ywt/gpu-resignoff/gate-replay/netlists')
cells=set()
for fn in ['replay-top.v','q0.v','q1.v','q2.v','q3.v']:
    t=(base/fn).read_text(errors='replace')
    for m in re.finditer(r'^\s*([A-Za-z_][\w]*)\s+(?:\\\S+|\S+)\s*\(', t, re.M):
        c=m.group(1)
        if c.startswith('sky130_fd_sc_hd__'): cells.add(c)

def expr_to_v(tree):
    op=tree[0]
    if op=='const': return "1'b%d"%tree[1]
    if op=='var': return tree[1]
    if op=='not': return '~('+expr_to_v(tree[1])+')'
    if op=='and': return '('+expr_to_v(tree[1])+' & '+expr_to_v(tree[2])+')'
    if op=='or': return '('+expr_to_v(tree[1])+' | '+expr_to_v(tree[2])+')'
    if op=='xor': return '('+expr_to_v(tree[1])+' ^ '+expr_to_v(tree[2])+')'
    raise ValueError(op)

lines=['// generated gate-level functional cell models from sky130hd tt liberty']
for c in sorted(cells):
    info=lc[c]
    ins=info['inputs']; outs=list(info['outputs'].keys())
    ports=[]
    for p in ins: ports.append(('input',p))
    for p in outs: ports.append(('output',p))
    # check ff
    if info['ff']:
        ff=info['ff']
        clk=ff['clocked_on'].strip()
        assert clk in ins, (c,clk)
        if ff['clear'] or ff['preset']:
            raise ValueError('clear/preset unsupported '+c)
        lines.append(f'module {c}({", ".join(p for _,p in ports)});')
        for d,p in ports: lines.append(f'  {d} {p};')
        lines.append('  reg IQ;')
        lines.append(f'  always @(posedge {clk}) IQ <= {expr_to_v(parse_expr(ff["next_state"]))};')
        for p,fn in info['outputs'].items():
            lines.append(f'  assign {p} = {expr_to_v(parse_expr(fn))};')
        lines.append('endmodule')
    else:
        if info['latch'] or info['icg']:
            raise ValueError('latch/icg unsupported '+c)
        lines.append(f'module {c}({", ".join(p for _,p in ports)});')
        for d,p in ports: lines.append(f'  {d} {p};')
        for p,fn in info['outputs'].items():
            lines.append(f'  assign {p} = {expr_to_v(parse_expr(fn))};')
        lines.append('endmodule')
(OUT/'sky130_cells.v').write_text('\n'.join(lines)+'\n')
print('wrote cells',len(cells))

# macro models transformed to cycle-equivalent read-old zero-delay model matching gatesim_eq4
macro_files={
 'vortex_sp_32x256_w1':'vortex_sp_32x256_w1',
 'vortex_sp_32x512_w4':'vortex_sp_32x512_w4',
 'vortex_sp_32x1024_w4':'vortex_sp_32x1024_w4',
 'vortex_sp_64x128_w8':'vortex_sp_64x128_w8',
 'vortex_sp_128x128_w16':'vortex_sp_128x128_w16',
 'vortex_dp_80x64_w4':'vortex_dp_80x64_w4',
}
mlines=[]
for name,dirname in macro_files.items():
    src=Path('/home/ywt/gpu-resignoff/openram/out')/dirname/(name+'.v')
    t=src.read_text()
    dw=int(re.search(r'parameter\s+DATA_WIDTH\s*=\s*(\d+)',t).group(1))
    aw=int(re.search(r'parameter\s+ADDR_WIDTH\s*=\s*(\d+)',t).group(1))
    m=re.search(r'parameter\s+NUM_WMASKS\s*=\s*(\d+)',t)
    nwm=int(m.group(1)) if m else 1
    isdp='wmask0' in t
    ports=['clk0','csb0']+(['wmask0'] if isdp else [])+['addr0','din0','clk1','csb1','addr1','dout1']
    mlines.append(f'module {name}({", ".join(ports)});')
    mlines.append('  parameter DATA_WIDTH = %d;'%dw)
    mlines.append('  parameter ADDR_WIDTH = %d;'%aw)
    mlines.append('  parameter RAM_DEPTH = 1 << ADDR_WIDTH;')
    if isdp: mlines.append('  parameter NUM_WMASKS = %d;'%nwm)
    mlines.append('  input clk0; input csb0;')
    if isdp: mlines.append('  input [NUM_WMASKS-1:0] wmask0;')
    mlines.append('  input [ADDR_WIDTH-1:0] addr0; input [DATA_WIDTH-1:0] din0;')
    mlines.append('  input clk1; input csb1; input [ADDR_WIDTH-1:0] addr1; output [DATA_WIDTH-1:0] dout1;')
    mlines.append('  reg [DATA_WIDTH-1:0] mem [0:RAM_DEPTH-1];')
    mlines.append('  reg csb0_r; reg [ADDR_WIDTH-1:0] addr0_r; reg [DATA_WIDTH-1:0] din0_r;')
    mlines.append('  reg csb1_r; reg [ADDR_WIDTH-1:0] addr1_r; reg [DATA_WIDTH-1:0] dout1_r;')
    if isdp: mlines.append('  reg [NUM_WMASKS-1:0] wmask0_r;')
    mlines.append('  assign dout1 = dout1_r;')
    mlines.append('  always @(posedge clk0) begin csb0_r <= csb0; addr0_r <= addr0; din0_r <= din0;' + (' wmask0_r <= wmask0;' if isdp else '') + ' end')
    mlines.append('  always @(posedge clk1) begin csb1_r <= csb1; addr1_r <= addr1; end')
    mlines.append('  always @(negedge clk1) if (!csb1_r) dout1_r <= mem[addr1_r];')
    if isdp:
        mlines.append('  integer wi;')
        mlines.append('  always @(negedge clk0) if (!csb0_r) begin')
        mlines.append(f'    for (wi = 0; wi < {dw}; wi = wi + 1)')
        mlines.append(f'      if (wmask0_r[wi / {dw//nwm}]) mem[addr0_r][wi] <= din0_r[wi];')
        mlines.append('  end')
    else:
        mlines.append('  always @(negedge clk0) if (!csb0_r) mem[addr0_r] <= din0_r;')
    mlines.append('endmodule')
(OUT/'macros_zero_delay.v').write_text('\n'.join(mlines)+'\n')
print('wrote macros')
PY2=0
