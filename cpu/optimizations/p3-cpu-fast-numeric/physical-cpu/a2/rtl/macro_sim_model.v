// A2 simulation model of the OpenRAM 32x512 1RW1R macro.
//
// The CPU ties clk0 and clk1 to the same system clock.  Icarus 14 cannot bind
// SDF bus paths to a module with two clocked ports, so the macro's liberty
// clk1 -> dout1 delay (0.386 ns typical) is applied explicitly here and the
// macro CELL entries are omitted from the simulator SDF by
// scripts/adapt_sdf_for_icarus.py.  The routed SDF still carries the macro
// arcs; OpenSTA is the timing signoff.
//
// Read data updates only when the read port is selected (csb1 low); while
// disabled the macro holds its last output word.  The CPU wrappers deassert
// read_enable and gate the read-bank select on the same condition.  Same-
// address read/write is indeterminate, as declared by the CPU memory contract.
`timescale 1ps/1ps
module sky130_sram_2kbyte_1rw1r_32x512_8 (
    input  wire        clk0,
    input  wire        csb0,
    input  wire        web0,
    input  wire [3:0]  wmask0,
    input  wire [8:0]  addr0,
    input  wire [31:0] din0,
    output reg  [31:0] dout0,
    input  wire        clk1,
    input  wire        csb1,
    input  wire [8:0]  addr1,
    output reg  [31:0] dout1
);
    reg [31:0] mem [0:511];
    integer i;
    initial begin
        dout0 = 0;
        dout1 = 0;
        for (i = 0; i < 512; i = i + 1)
            mem[i] = 0;
    end

    always @(posedge clk1) begin
        if (!csb0 && !web0) begin
            if (wmask0[0]) mem[addr0][7:0]   <= din0[7:0];
            if (wmask0[1]) mem[addr0][15:8]  <= din0[15:8];
            if (wmask0[2]) mem[addr0][23:16] <= din0[23:16];
            if (wmask0[3]) mem[addr0][31:24] <= din0[31:24];
        end
        if (!csb0) dout0 <= #373 mem[addr0];
        if (!csb1) dout1 <= #386 mem[addr1];
    end
endmodule
