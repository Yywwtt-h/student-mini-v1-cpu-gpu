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
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IVERILOG = Path('/opt/iverilog/bin/iverilog')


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
    for index in range(4):
        name = f'mem{"" if index == 0 else "_" + str(index)}.init'
        src = Path('/home/ywt/cpu-resignoff/mini/chat-work/soc/gateware') / ('sim_' + name)
        (work / name).write_bytes(src.read_bytes())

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
