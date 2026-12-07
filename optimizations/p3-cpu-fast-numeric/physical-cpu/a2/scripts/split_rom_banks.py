"""A2: split the flat CPU ROM array into hard-block banks.

Reads the packed CPU netlist (``mapped_merged.v``) that still contains the
12865-word firmware image as ``reg [31:0] rom [12864:0]`` plus one synchronous
read, and

* replaces the array with an instantiation of ``student_mini_cpu_rom_block``;
* writes one ``student_mini_cpu_rom_bank_NN`` module per 1024-word bank.

The bank interface is (sys_clk, address[9:0] -> registered data[31:0]); the
block registers the bank selector alongside the bank read so no extra cycle is
added.  Words past the image are 0.
"""
import argparse
import re
import sys

WORDS = 1024
BANKS = 13
TOP = 'cpu_student_mini_physical_top_asic'


def bank_module(index, words):
    out = [f'// A2 firmware ROM bank {index}: words {index*WORDS}..{index*WORDS+WORDS-1}.',
           f'module student_mini_cpu_rom_bank_{index:02d} (',
           '  input wire sys_clk,',
           '  input wire [9:0] address,',
           '  output reg [31:0] data',
           ');',
           '  reg [31:0] data_c;',
           '  always @* begin',
           '    case (address)']
    for i, word in enumerate(words):
        out.append(f"      10'd{i}: data_c = 32'd{word};")
    out += ['      default: data_c = 32\'d0;',
            '    endcase',
            '  end',
            '  always @(posedge sys_clk) data <= data_c;',
            'endmodule', '']
    return '\n'.join(out)


def wrapper():
    out = ['// A2 firmware ROM: 13 hard-block banks, registered bank selector.',
           'module student_mini_cpu_rom_block (',
           '  input wire sys_clk,',
           '  input wire [14:0] address,',
           '  output wire [31:0] data',
           ');',
           f'  wire [31:0] bank_data [0:{BANKS-1}];',
           f'  reg [3:0] bank_q;']
    for index in range(BANKS):
        out.append(f'  student_mini_cpu_rom_bank_{index:02d} bank_{index:02d} '
                   f'(.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[{index}]));')
    out += ['  always @(posedge sys_clk) bank_q <= address[13:10];',
            '  assign data = (bank_q < ' + str(BANKS) + ') ? bank_data[bank_q] : 32\'d0;',
            'endmodule', '']
    return '\n'.join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--outdir', required=True)
    args = parser.parse_args()
    text = open(args.input).read()
    values = {int(a): int(b) for a, b in re.findall(r"rom\[(\d+)\] = 32'd(\d+);", text)}
    if len(values) != 12865:
        raise ValueError(f'expected 12865 ROM words, found {len(values)}')
    # drop the array declaration and its initial block
    start = text.index('  reg [31:0] rom [12864:0];')
    end = text.index('  reg [31:0] _5507_;', start)
    replacement = ('  wire [31:0] _5507_;\n'
                   '  student_mini_cpu_rom_block u_rom (\n'
                   '    .sys_clk(sys_clk),\n'
                   '    .address(build_soc_coursesimsoc_coursesimsoc_ram_bus_adr[14:0]),\n'
                   '    .data(_5507_)\n'
                   '  );\n')
    text = text[:start] + replacement + text[end:]
    # remove the synchronous read of the old array
    old_read = ('  always @(posedge sys_clk) begin\n'
                '    _5507_ <= rom[build_soc_coursesimsoc_coursesimsoc_ram_bus_adr[14:0]];\n'
                '  end\n')
    if text.count(old_read) != 1:
        raise ValueError('ROM read block not found exactly once')
    text = text.replace(old_read, '', 1)
    open(f'{args.outdir}/mapped_rom.v', 'w').write(text)
    for index in range(BANKS):
        words = [values.get(index*WORDS+i, 0) for i in range(WORDS)]
        open(f'{args.outdir}/banks/student_mini_cpu_rom_bank_{index:02d}.v', 'w').write(
            bank_module(index, words))
    open(f'{args.outdir}/rom_block.v', 'w').write(wrapper())
    print('ROM block + 13 banks written')


if __name__ == '__main__':
    main()
