"""Generate Icarus delay models (functional + specify paths) for every library
cell used by an ORFS sky130hd netlist.

SkyWater's functional Verilog wrappers contain no specify blocks, so Icarus
cannot apply SDF IOPATH delays to them.  Each sized cell is flattened into one
module with the functional body and:

* combinational/latch cells: a path from every input to every output;
* clocked cells: a posedge clock -> output path.

Timing checks are deliberately not declared: the Icarus proof applies all cell
and interconnect delays from the SDF, while setup/hold signoff is OpenSTA's.
"""
import argparse
from pathlib import Path
import re


def module_body(text, name):
    match = re.search(r'\bmodule\s+' + re.escape(name) + r'\b', text)
    if not match:
        raise ValueError('module not found: ' + name)
    start = text.index('module', match.start())
    end = text.index('endmodule', start)
    return text[start:end + len('endmodule')]


def ports(header, body):
    out = []
    for field in header.split(','):
        field = ' '.join(field.split()).replace('(', '').replace(')', '').strip()
        m = re.search(r'\b(input|output|inout)\b\s*(reg\s*)?(?:wire\s*)?(?:signed\s*)?(?:\[[^\]]*\]\s*)?(\w+)$', field)
        if m:
            out.append((m.group(1), m.group(3)))
    if out:
        return out
    # SkyWater functional models declare directions in the module body.
    for m in re.finditer(r'\b(input|output|inout)\b\s*(?:reg\s*)?(?:wire\s*)?(?:signed\s*)?(?:\[[^\]]*\]\s*)?([^;]+);', body):
        direction = m.group(1)
        for name in m.group(2).split(','):
            name = name.strip().split()[-1] if name.strip() else ''
            if name:
                out.append((direction, name))
    return out


def build(model_text, base, sized):
    body = module_body(model_text, base)
    header = body[body.index('(') + 1: body.index(')')]
    pins = ports(header, body)
    inputs = [p for d, p in pins if d == 'input']
    outputs = [p for d, p in pins if d == 'output']
    events = []
    for match in re.finditer(r'always\s*@\s*\(([^)]*)\)', body):
        for edge, pin in re.findall(r'\b(posedge|negedge)\s+(\w+)', match.group(1)):
            if (edge, pin) not in events:
                events.append((edge, pin))
    arcs = []
    if events:
        # first posedge event is the clock; every event (clock, async set,
        # async reset) gets a whole-vector output path
        for out in outputs:
            for edge, pin in events:
                arcs.append(f'    ({edge} {pin} *> {out}) = (0, 0);')
    else:
        for i in inputs:
            for o in outputs:
                arcs.append(f'    ({i} => {o}) = (0, 0);')
    specify = '  specify\n' + '\n'.join(arcs) + '\n  endspecify\n' if arcs else ''
    inits = []
    for direction, pin in pins:
        if direction == 'output' and re.search(r'\boutput\s+reg\s+' + re.escape(pin) + r'\b', body):
            inits.append(f'  initial {pin} = 0;')
    init = '\n'.join(inits) + ('\n' if inits else '')
    renamed = body.replace('module ' + base, 'module ' + sized, 1)
    return renamed.replace('endmodule', init + specify + 'endmodule', 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--netlist', required=True)
    parser.add_argument('--pdk', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    text = Path(args.netlist).read_text()
    types = sorted(set(re.findall(r'^\s+(sky130_fd_sc_hd__\w+)\s+\\?\S+\s*\(', text, re.M)))
    types = [t for t in types if not re.search(r'__(tap|fill|decap|diode)', t)]
    cells = Path(args.pdk) / 'cells'
    out = ['// Generated Icarus delay models for the A2 gate netlist.', '`timescale 1ps/1ps']
    missing = []
    for sized in types:
        base = re.sub(r'_\d+$', '', sized)
        path = cells / base.split('__', 1)[1] / (base + '.functional.v')
        if not path.is_file():
            missing.append(sized)
            continue
        out.append(build(path.read_text(), base, sized))
    Path(args.out).write_text('\n'.join(out) + '\n')
    print('models:', len(types) - len(missing), 'missing:', missing)


if __name__ == '__main__':
    main()
