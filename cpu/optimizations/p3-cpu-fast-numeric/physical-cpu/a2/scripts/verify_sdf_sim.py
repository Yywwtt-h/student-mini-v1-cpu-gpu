"""Check the A2 Icarus SDF run.

* every non-physical cell instance of the routed netlist must have an SDF CELL
  entry with at least one delay/constraint arc;
* the captured console must contain the frozen 11-token answer.
"""
import argparse
import json
from pathlib import Path
import re

PHYSICAL = re.compile(r'sky130_fd_sc_hd__(tap|fill|decap|diode)')
CONSTANT = re.compile(r'sky130_fd_sc_hd__conb_')
MODELED_MACRO = re.compile(r'^(sky130_sram_|student_mini_cpu_rom_bank_)')


def netlist_instances(path):
    text = path.read_text()
    found = {}
    for match in re.finditer(r'^\s+(sky130_\w+)\s+(\\?\S+)\s*\(', text, re.M):
        cell, name = match.group(1), match.group(2)
        if PHYSICAL.match(cell):
            continue
        found[name.lstrip('\\').rstrip()] = cell
    return found


def sdf_instances(path):
    text = path.read_text()
    found = {}
    for match in re.finditer(r'\(CELL\s*\(CELLTYPE\s+"([^"]+)"\)\s*\(INSTANCE\s+([^\)]+)\)', text):
        cell, instance = match.group(1), match.group(2).strip()
        body_start = match.end()
        depth, i = 1, body_start
        while depth:
            depth += (text[i] == '(') - (text[i] == ')')
            i += 1
        body = text[body_start:i]
        arcs = body.count('(IOPATH') + body.count('(SETUP') + body.count('(HOLD') + body.count('(SETUPHOLD')
        instance = re.sub(r'\\(.)', r'\1', instance)
        found[instance] = {'cell': cell, 'arcs': arcs}
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--netlist', type=Path, required=True)
    parser.add_argument('--sdf', type=Path, required=True)
    parser.add_argument('--console', type=Path, required=True)
    parser.add_argument('--expected', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    net = netlist_instances(args.netlist)
    sdf = sdf_instances(args.sdf)
    missing = []
    zero_arc = []
    excluded = []
    for instance, cell in net.items():
        is_modeled = bool(CONSTANT.match(cell) or MODELED_MACRO.match(cell))
        entry = sdf.get(instance)
        if entry is None:
            if is_modeled:
                excluded.append({'instance': instance, 'cell': cell})
            else:
                missing.append({'instance': instance, 'cell': cell})
        elif entry['arcs'] == 0:
            if is_modeled:
                excluded.append({'instance': instance, 'cell': cell})
            else:
                zero_arc.append({'instance': instance, 'cell': cell})
    text = args.console.read_text(errors='replace')
    expected = json.loads(args.expected.read_text())
    tokens = [int(m.group(1)) for m in re.finditer(r'STUDENT_CHAT_TOKEN step=\d+ token=(\d+)', text)]
    timing_cells = len(net) - len(excluded)
    result = dict(
        netlist_instances=len(net), sdf_cells=len(sdf),
        timing_instances=timing_cells,
        annotated=timing_cells - len(missing) - len(zero_arc),
        unannotated=len(missing), zero_arc=len(zero_arc),
        excluded_modeled_or_constant=len(excluded),
        excluded_examples=excluded[:20],
        unannotated_examples=missing[:20], zero_arc_examples=zero_arc[:20],
        chat_done='STUDENT_CHAT_DONE' in text,
        tokens=tokens, expected_tokens=expected['tokens'],
        tokens_match=tokens == expected['tokens'],
        token_count=len(tokens),
    )
    result['pass'] = (result['unannotated'] == 0 and result['zero_arc'] == 0
                      and result['tokens_match'] and result['token_count'] == expected['count'])
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2)[:2000])
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
