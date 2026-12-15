"""Adapt the OpenSTA SDF for Icarus 14.

Icarus 14 applies SDF IOPATH delays through module specify paths, but it has
several limitations for this design:

* it cannot bind per-bit paths (``dout1[0]``) to a vector port, so the macro
  bus arcs are merged into one whole-vector arc (all bits carry the same
  delay in the macro liberty);
* it cannot annotate vector timing checks, and OpenSTA writes negative hold
  limits that Icarus rejects.  Timing-constraint signoff is OpenSTA's job, so
  the adapted file keeps every DELAY arc and drops TIMINGCHECK sections;
* zero/real INTERCONNECT entries make vvp fail with "Could not insert
  intermodpath"; wire delay is therefore not simulated (cell paths are).
  The routed SPEF is kept for OpenSTA.

The routed netlist, the original SDF and the OpenSTA reports are kept intact;
only the simulator input is adapted, and the transformation is recorded here.
"""
import argparse
from pathlib import Path
import re

BIT_ARC = re.compile(r'^(\s*)\(IOPATH\s+([^\s()]+)\s+([^\s()\[\]]+)\[(\d+)\]\s+(.+)\)\s*$')


def drop_sections(text, tag):
    out, pos = [], 0
    needle = '(' + tag
    while True:
        start = text.find(needle, pos)
        if start < 0:
            out.append(text[pos:])
            return ''.join(out)
        out.append(text[pos:start])
        depth, i = 0, start
        while True:
            if text[i] == '(':
                depth += 1
            elif text[i] == ')':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        pos = i + 1


def merge_vector_arcs(text):
    out, emitted = [], set()
    for line in text.splitlines():
        if line.lstrip().startswith('(CELL'):
            emitted = set()
        match = BIT_ARC.match(line)
        if not match:
            out.append(line)
            continue
        indent, src, dst, bit, delays = match.groups()
        key = (src, dst)
        if key in emitted:
            continue
        emitted.add(key)
        out.append(f'{indent}(IOPATH {src} {dst} {delays})')
    return '\n'.join(out) + '\n'


def drop_empty_instance_cells(text):
    out, pos = [], 0
    while True:
        start = text.find('(CELL', pos)
        if start < 0:
            out.append(text[pos:])
            return ''.join(out)
        depth, i = 0, start
        while True:
            if text[i] == '(':
                depth += 1
            elif text[i] == ')':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        body = text[start:i + 1]
        out.append(text[pos:start])
        if not re.search(r'\(INSTANCE\s*\)', body):
            out.append(body)
        pos = i + 1


def drop_macro_cells(text):
    # Icarus cannot bind the macro's bus IOPATHs (two clocked ports); the
    # macro model applies the liberty delay directly.
    out, pos = [], 0
    while True:
        start = text.find('(CELL', pos)
        if start < 0:
            out.append(text[pos:])
            return ''.join(out)
        depth, i = 0, start
        while True:
            if text[i] == '(':
                depth += 1
            elif text[i] == ')':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        body = text[start:i + 1]
        out.append(text[pos:start])
        if ('CELLTYPE "sky130_sram_2kbyte_1rw1r_32x512_8"' not in body
                and 'CELLTYPE "student_mini_cpu_rom_bank_' not in body):
            out.append(body)
        pos = i + 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    text = args.input.read_text()
    text = re.sub(r'^\s*\((?:VOLTAGE|PROCESS|TEMPERATURE)[^\n]*\)\s*\n', '', text, flags=re.M)
    text = drop_sections(text, 'TIMINGCHECK')
    text = re.sub(r'^\s*\(INTERCONNECT[^\n]*\)\s*\n', '', text, flags=re.M)
    text = merge_vector_arcs(text)
    text = drop_macro_cells(text)
    text = drop_empty_instance_cells(text)
    args.output.write_text(text)
    print('wrote', args.output)


if __name__ == '__main__':
    main()
