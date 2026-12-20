#!/usr/bin/env python3
"""Prepare the final routed A2 netlist work dirs for the CPU 1000-case gate matrix.

Each arm (baseline / optimized) gets:
  * the final routed netlist `6_final.v` (unmodified), the functional cell model
    `cells_timing.v`, the routed SRAM/ROM macro behavioral model
    `macro_sim_model.v` and the SDRAM behavioral model `sdram_model.v` from the
    final A2 Verilator build directory;
  * 13 behavioral ROM-bank Models generated from that arm's exact scalar-1000
    RTL build `soc/gateware/sim_rom.init` (same firmware binary as the RTL run);
  * the four SDRAM input-image init files mapped `sim_mem_1..4.init` ->
    `mem.init` / `mem_1..3.init` (as in the final A2 chat run; `sim_mem.init`
    is the 17-byte LiteX builder string and is not an SDRAM bank);
  * `tb_scalar.sv` (this repo's scalar_1000_gate_tb.sv) and an `inputs.json`
    recording hashes of the netlist, firmware word image, BIOS and SDRAM images.

This script does not modify `release/`, CPU RTL, or any frozen asset.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
DEFAULT_WORK = Path("/home/ywt/cpu-resignoff/scalar-gate-1000")
RTL_WORKROOT = Path("/home/ywt/cpu-resignoff/scalar-1000/sources/build/student-mini/cpu")
DEFAULT_NETLIST_DIR = Path("/home/ywt/cpu-resignoff/a2/verilator_fixed")
ARM_WORKDIRS = {
    "baseline": "149a4e7532d01234e339200a15f3aa8822e129b8f9616746d44abca302d23cff",
    "optimized": "dfebdeb4c77c3916699b50807d66759aa15b5fd87e3553bdca3cf41bc577e7af",
}
ROM_BANKS = 13
ROM_WORDS_PER_BANK = 1024
ROM_TOTAL_WORDS = ROM_BANKS * ROM_WORDS_PER_BANK  # 13312? kept as 13*1024

WRAPPER_HEAD = """// scalar 1000 firmware ROM: 13 hard-block banks, registered bank selector.
module student_mini_cpu_rom_block (
  input wire sys_clk,
  input wire [14:0] address,
  output wire [31:0] data
);
  wire [31:0] bank_data [0:12];
  reg [3:0] bank_q;
"""
WRAPPER_TAIL = """  always @(posedge sys_clk) bank_q <= address[13:10];
  assign data = (bank_q < 13) ? bank_data[bank_q] : 32'd0;
endmodule
"""


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_hex_words(path: Path) -> list[int]:
    words = []
    for line in path.read_text().splitlines():
        s = line.strip()
        if s:
            words.append(int(s, 16))
    return words


def bank_module(index: int, words: list[int]) -> str:
    out = [
        f"// scalar 1000 firmware ROM bank {index}: words {index * ROM_WORDS_PER_BANK}"
        f"..{(index + 1) * ROM_WORDS_PER_BANK - 1}.",
        f"module student_mini_cpu_rom_bank_{index:02d} (",
        "  input wire sys_clk,",
        "  input wire [9:0] address,",
        "  output reg [31:0] data",
        ");",
        "  reg [31:0] data_c;",
        "  always @* begin",
        "    case (address)",
    ]
    for i, w in enumerate(words):
        out.append(f"      10'd{i}: data_c = 32'd{w};")
    out += [
        "      default: data_c = 32'd0;",
        "    endcase",
        "  end",
        "  always @(posedge sys_clk) data <= data_c;",
        "endmodule",
        "",
    ]
    return "\n".join(out)


def wrapper_module() -> str:
    text = WRAPPER_HEAD
    for i in range(ROM_BANKS):
        text += (
            f"  student_mini_cpu_rom_bank_{i:02d} bank_{i:02d} "
            f"(.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[{i}]));\n"
        )
    return text + WRAPPER_TAIL


def prepare_arm(arm: str, args: argparse.Namespace, netlist_sha: str) -> dict:
    rtl_work = args.rtl_workroot / ARM_WORKDIRS[arm] / "soc/gateware"
    if not rtl_work.is_dir():
        raise SystemExit(f"missing RTL build dir for {arm}: {rtl_work}")
    out = args.work / arm
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    for name in ("6_final.v", "cells_timing.v", "macro_sim_model.v", "sdram_model.v"):
        shutil.copyfile(args.netlist_dir / name, out / name)
    tb_src = REPO / "cpu/optimizations/p3-cpu-fast-numeric/tools/scalar_1000_gate_tb.sv"
    shutil.copyfile(tb_src, out / "tb_scalar.sv")

    words = parse_hex_words(rtl_work / "sim_rom.init")
    if len(words) > ROM_TOTAL_WORDS:
        raise SystemExit(f"{arm}: {len(words)} words exceed 13x1024 ROM capacity")
    padded = words + [0] * (ROM_TOTAL_WORDS - len(words))
    for i in range(ROM_BANKS):
        bank = padded[i * ROM_WORDS_PER_BANK:(i + 1) * ROM_WORDS_PER_BANK]
        (out / f"student_mini_cpu_rom_bank_{i:02d}.v").write_text(bank_module(i, bank))
    (out / "rom_block.v").write_text(wrapper_module())

    for idx in range(4):
        src = rtl_work / f"sim_mem_{idx + 1}.init"
        dst = out / ("mem.init" if idx == 0 else f"mem_{idx}.init")
        shutil.copyfile(src, dst)

    info = {
        "arm": arm,
        "rtl_gateware_dir_wsl": str(rtl_work),
        "sim_rom_words": len(words),
        "sim_rom_sha256": sha256(rtl_work / "sim_rom.init"),
        "sim_mem_sha256": {
            f"sim_mem_{i + 1}.init": sha256(rtl_work / f"sim_mem_{i + 1}.init")
            for i in range(4)
        },
        "bios_sha256": sha256(rtl_work.parent / "software/bios/bios.bin"),
        "netlist_sha256": netlist_sha,
    }
    (out / "inputs.json").write_text(json.dumps(info, indent=2) + "\n")
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work", type=Path, default=DEFAULT_WORK)
    ap.add_argument("--netlist-dir", type=Path, default=DEFAULT_NETLIST_DIR)
    ap.add_argument("--rtl-workroot", type=Path, default=RTL_WORKROOT)
    ap.add_argument("--arm", choices=("both", "baseline", "optimized"), default="both")
    args = ap.parse_args()

    # Verify the host copy of 6_final.v matches the checked-in final netlist gzip.
    import gzip

    repo_gz = REPO / ("cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/"
                      "final-2026-12-16/6_final.v.gz")
    host_v = (args.netlist_dir / "6_final.v").read_bytes()
    if gzip.decompress(repo_gz.read_bytes()) != host_v:
        raise SystemExit("host 6_final.v differs from checked-in final A2 netlist")
    netlist_sha = hashlib.sha256(host_v).hexdigest()

    arms = ("baseline", "optimized") if args.arm == "both" else (args.arm,)
    for arm in arms:
        info = prepare_arm(arm, args, netlist_sha)
        print(f"prepared {arm}: {args.work / arm} rom_words={info['sim_rom_words']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
