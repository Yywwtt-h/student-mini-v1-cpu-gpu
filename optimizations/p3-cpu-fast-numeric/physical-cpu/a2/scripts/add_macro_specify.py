#!/usr/bin/env python3
"""Build the Icarus timing model of the OpenRAM macro.

* removes the two debug ``$display`` statements that read the memory with a
  non-constant index (Icarus rejects them in a library model);
* adds whole-vector ``clk -> dout`` paths (Icarus supports ``*>`` for vectors,
  not per-bit selected paths);
* adds scalar setup/hold checks for the control pins.  Vector data checks are
  omitted here; ``adapt_sdf_for_icarus.py`` merges the per-bit SDF arcs into
  the whole-vector paths and drops vector timing checks.
"""
import argparse
from pathlib import Path
import re

SPECIFY = '''  specify
    (posedge clk0 *> dout0) = (0, 0);
    (posedge clk1 *> dout1) = (0, 0);
    $setuphold(posedge clk0, csb0, 0, 0);
    $setuphold(posedge clk0, web0, 0, 0);
    $setuphold(posedge clk1, csb1, 0, 0);
  endspecify
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    text = Path(args.input).read_text()
    text = re.sub(r'^.*mem\[addr0_reg\].*$\n', '', text, flags=re.M)
    text = re.sub(r'^.*mem\[addr1_reg\].*$\n', '', text, flags=re.M)
    assert text.count('endmodule') == 1
    text = text.replace('endmodule', SPECIFY + 'endmodule', 1)
    Path(args.output).write_text(text)
    print('wrote', args.output)


if __name__ == '__main__':
    main()
