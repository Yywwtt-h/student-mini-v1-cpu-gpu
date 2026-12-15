#!/usr/bin/env python3
"""Build the A2 Icarus SDF gate-level chat check.

  1. copy the routed netlist, SDF, SPEF and macro sim model into a work dir;
  2. generate Icarus timing models for every sized standard cell used;
  3. adapt the SDF (drop timing checks/interconnect, merge vector arcs);
  4. compile with Icarus 14 (-gspecify).

Run the result with:
  cd <work> && /opt/iverilog/bin/vvp -i sim.vvp +sdf=6_final_icarus.sdf
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IVERILOG = Path('/opt/iverilog/bin/iverilog')


def add_rom_clk_to_q_delays(sdf_path, work):
    """Apply each ROM bank macro's routed clk->data delays in its model.

    Icarus cannot bind the macro bus IOPATHs to a behavioral model, so the
    adapted simulator SDF drops the macro CELL entries.  The SRAM model applies
    its liberty clk->dout delay explicitly; do the same here using the per-bit
    rise/fall delays from the original routed SDF.  Pins data[0]/data[1] have
    no timing arcs in the macro liberty, so use the bank's mean arc delay.
    """
    sdf = sdf_path.read_text(errors='ignore')
    bank_delays = {}
    pos = 0
    while True:
        start = sdf.find('(CELL', pos)
        if start < 0:
            break
        depth, i = 0, start
        while True:
            if sdf[i] == '(':
                depth += 1
            elif sdf[i] == ')':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        body = sdf[start:i + 1]
        pos = i + 1
        m = re.search(r'\(CELLTYPE "student_mini_cpu_rom_bank_(\d+)"\)', body)
        if not m:
            continue
        bank = m.group(1)
        delays = {}
        for bit, rise, fall in re.findall(
                r'\(IOPATH\s+sys_clk\s+data\[(\d+)\]\s+'
                r'\(([0-9.]+):[^)]*\)\s+\(([0-9.]+):', body):
            delays[int(bit)] = (float(rise), float(fall))
        vals = list(delays.values())
        mean_r = sum(v[0] for v in vals) / len(vals)
        mean_f = sum(v[1] for v in vals) / len(vals)
        for bit in range(32):
            delays.setdefault(bit, (mean_r, mean_f))
        bank_delays[bank] = delays
    for path in sorted(work.glob('student_mini_cpu_rom_bank_*.v')):
        bank = re.search(r'_(\d+)\.v$', path.name).group(1)
        delays = bank_delays[bank]
        text = path.read_text()
        text = text.replace('  output reg [31:0] data\n',
                            '  output wire [31:0] data\n')
        text = text.replace('  reg [31:0] data_c;\n',
                            '  reg [31:0] data_c;\n  reg [31:0] data_q;\n')
        assigns = '\n'.join(
            f'  assign #({round(delays[b][0] * 1000)}, '
            f'{round(delays[b][1] * 1000)}) data[{b}] = data_q[{b}];'
            for b in range(32))
        old = '  always @(posedge sys_clk) data <= data_c;'
        if old not in text:
            raise SystemExit(f'ROM model assignment not found in {path}')
        text = text.replace(old, '  always @(posedge sys_clk) data_q <= data_c;\n' + assigns)
        path.write_text(text)
    if len(bank_delays) != 13:
        raise SystemExit(f'expected 13 ROM bank SDF cells, found {len(bank_delays)}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--results', type=Path, required=True)
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--pdk', type=Path,
                        default=Path('/home/ywt/cpu-resignoff/mini/pdk/skywater-pdk-libs-sky130_fd_sc_hd-main'))
    parser.add_argument('--question-hex', type=Path, default=ROOT / 'rtl' / 'question.hex')
    args = parser.parse_args()
    results = args.results.resolve()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)

    for name in ('6_final.v', '6_final.sdf', '6_final.spef', '6_final.sdc'):
        (work / name).write_bytes((results / name).read_bytes())
    for name in ('tb_sdf.sv', 'sdram_model.v', 'macro_sim_model.v'):
        (work / name).write_bytes((ROOT / 'rtl' / name).read_bytes())
    rom_models = sorted((ROOT / 'rtl').glob('student_mini_cpu_rom_bank_*.v'))
    for src in rom_models:
        (work / src.name).write_bytes(src.read_bytes())
    (work / 'question.hex').write_bytes(args.question_hex.read_bytes())
    # In LiteX's chat-work gateware, sim_mem.init is the tiny 17-byte builder
    # string memory; the four SDRAM bank arrays are sim_mem_1..4.init.  The
    # standalone sdram_model.v arrays are mem (bank0) and mem_1..3 (banks1..3).
    for index in range(4):
        name = f'mem{"" if index == 0 else "_" + str(index)}.init'
        src = Path('/home/ywt/cpu-resignoff/mini/chat-work/soc/gateware') / f'sim_mem_{index + 1}.init'
        (work / name).write_bytes(src.read_bytes())

    add_rom_clk_to_q_delays(work / '6_final.sdf', work)
    subprocess.run([sys.executable, str(ROOT / 'scripts' / 'gen_timing_models.py'),
                    '--netlist', str(work / '6_final.v'),
                    '--pdk', str(args.pdk),
                    '--out', str(work / 'cells_timing.v')], check=True)
    subprocess.run([sys.executable, str(ROOT / 'scripts' / 'adapt_sdf_for_icarus.py'),
                    '--input', str(work / '6_final.sdf'),
                    '--output', str(work / '6_final_icarus.sdf')], check=True)

    command = [str(IVERILOG), '-g2012', '-gspecify', '-o', 'sim.vvp',
               'cells_timing.v', 'macro_sim_model.v', 'sdram_model.v',
               *[src.name for src in rom_models], '6_final.v', 'tb_sdf.sv']
    with (work / 'compile.log').open('w') as log:
        code = subprocess.call(command, cwd=work, stdout=log, stderr=subprocess.STDOUT)
    if code:
        raise SystemExit('compile failed, see compile.log')
    print('compiled; run: cd', work, '&& /opt/iverilog/bin/vvp -i sim.vvp +sdf=6_final_icarus.sdf')


if __name__ == '__main__':
    main()
