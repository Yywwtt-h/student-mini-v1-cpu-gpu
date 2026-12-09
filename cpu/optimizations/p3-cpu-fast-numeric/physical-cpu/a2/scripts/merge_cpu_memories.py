"""A2: pack byte-grain CPU memories into shared 32-bit SRAM macro wrappers.

Structural re-mapping of the A2 flat CPU netlist produced by the Yosys
``memory_libmap`` stage (24 ``student_mini_cpu_sram_32x1024`` and one
``student_mini_cpu_sram_32x2048`` wrapper instances):

* the 16 L2 ``data_mem_grain*`` byte lanes share one read/write address, so
  each group of four becomes one byte-masked 32-bit wrapper (4 instances);
* the 4 D-cache ``ways_0_data_symbol*`` lanes share the read side and write
  the same address whenever enabled, so they become one byte-masked wrapper
  whose write address is selected by the active lane enable;
* everything else is left untouched.

No VexRiscv/LiteX logic, ROM, register file, tag or SRAM behavior changes.
"""
import argparse
import re
import sys

CELL = 'student_mini_cpu_sram_32x1024'
FULL = 'student_mini_cpu_sram_32x2048'
INSTANCE = re.compile(r'  ' + CELL + r' \\(\S+)  \(\n((?:    \.[a-z_]+\(.*\),?\n)+)  \);\n')
PORT = re.compile(r'    \.([a-z_]+)\((.*?)\),?$')
EXPECTED = 24


def parse(text):
    found = {}
    for match in INSTANCE.finditer(text):
        ports = {}
        for line in match.group(2).splitlines():
            port = PORT.match(line)
            if not port:
                raise ValueError('unexpected macro port line: ' + line)
            ports[port.group(1)] = port.group(2)
        if set(ports) != {'clk', 'read_address', 'read_data', 'read_enable',
                          'write_address', 'write_data', 'write_enable'}:
            raise ValueError('unexpected macro ports: ' + match.group(1))
        found[match.group(1)] = dict(span=match.span(), ports=ports)
    if len(found) != EXPECTED:
        raise ValueError(f'expected {EXPECTED} mapped macros, found {len(found)}')
    return found


def byte_lane(ports, name):
    data = re.fullmatch(r"\{ 24'hxxxxxx, (\S+) \}", ports['write_data'])
    enable = re.fullmatch(r"\{ 3'h0, (\S+) \}", ports['write_enable'])
    read = re.fullmatch(r'\{ (\S+)\[31:8\], (\S+) \}', ports['read_data'])
    if not (data and enable and read):
        raise ValueError('not an 8-bit byte lane: ' + name)
    return data.group(1), enable.group(1), read.group(2)


def instance(name, ports):
    order = ('clk', 'read_address', 'read_data', 'read_enable',
             'write_address', 'write_data', 'write_enable')
    body = ',\n'.join(f'    .{key}({ports[key]})' for key in order)
    return f'  {CELL} \\{name}  (\n{body}\n  );\n'


def transform(text):
    found = parse(text)
    replacements = {}
    added = []
    grains = [f'data_mem_grain{i}.0.0' for i in range(16)]
    shared = {key: found[grains[0]]['ports'][key]
              for key in ('clk', 'read_address', 'read_enable', 'write_address')}
    for name in grains:
        if any(found[name]['ports'][key] != value for key, value in shared.items()):
            raise ValueError('L2 grains do not share address/enable/clock: ' + name)
    for quad in range(4):
        lanes = [byte_lane(found[grains[4*quad+k]]['ports'], grains[4*quad+k]) for k in range(4)]
        ports = dict(shared,
                     write_data='{ ' + ', '.join(l[0] for l in reversed(lanes)) + ' }',
                     write_enable='{ ' + ', '.join(l[1] for l in reversed(lanes)) + ' }',
                     read_data='{ ' + ', '.join(l[2] for l in reversed(lanes)) + ' }')
        replacements[grains[4*quad]] = instance(f'data_mem_quad{quad}.0.0', ports)
        for k in range(1, 4):
            replacements[grains[4*quad+k]] = ''
        added.append(f'data_mem_quad{quad}.0.0')
    symbols = [f'VexRiscv.dataCache_1.ways_0_data_symbol{i}.0.0' for i in range(4)]
    shared = {key: found[symbols[0]]['ports'][key]
              for key in ('clk', 'read_address', 'read_enable')}
    for name in symbols:
        if any(found[name]['ports'][key] != value for key, value in shared.items()):
            raise ValueError('D-cache symbols do not share read side: ' + name)
    lanes = [byte_lane(found[name]['ports'], name) for name in symbols]
    addresses = [found[name]['ports']['write_address'] for name in symbols]
    select = 'student_mini_dcache_merged_write_address'
    mux = addresses[3]
    for lane, address in reversed(list(zip(lanes[:3], addresses[:3]))):
        mux = f'{lane[1]} ? {address} : {mux}'
    ports = dict(shared, write_address=select,
                 write_data='{ ' + ', '.join(l[0] for l in reversed(lanes)) + ' }',
                 write_enable='{ ' + ', '.join(l[1] for l in reversed(lanes)) + ' }',
                 read_data='{ ' + ', '.join(l[2] for l in reversed(lanes)) + ' }')
    replacements[symbols[0]] = (f'  wire [9:0] {select};\n  assign {select} = {mux};\n'
                                + instance('VexRiscv.dataCache_1.ways_0_data_merged.0.0', ports))
    for name in symbols[1:]:
        replacements[name] = ''
    added.append('VexRiscv.dataCache_1.ways_0_data_merged.0.0')
    out = []
    cursor = 0
    for name, entry in sorted(found.items(), key=lambda item: item[1]['span'][0]):
        start, end = entry['span']
        out.append(text[cursor:start])
        out.append(replacements.get(name, text[start:end]))
        cursor = end
    out.append(text[cursor:])
    result = ''.join(out)
    kept = [name for name in found
            if name not in replacements or replacements[name].startswith(f'  {CELL} \\{name} ')]
    macros = sorted(set(kept) | set(added))
    physical = len(macros) + text.count(f'  {FULL} \\')
    if len(macros) != 9 or len(re.findall(r'^  ' + CELL + r' \\', result, re.M)) != 9:
        raise ValueError(f'expected exactly 9 packed 32x1024 wrappers, got {len(macros)}')
    return result, macros, physical


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    text, macros, count = transform(open(args.input).read())
    open(args.output, 'w').write(text)
    print(f'packed wrappers: {len(macros)} (32x1024), total instances incl. 32x2048: {count}')
    for name in macros:
        print('  ', name)


if __name__ == '__main__':
    main()
