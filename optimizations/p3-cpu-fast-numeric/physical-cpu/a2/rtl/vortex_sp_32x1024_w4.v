// A2 physical memory: 32-bit x 1024 words, 4 byte-lane write mask, 1 write + 1 read port.
//
// Implemented as two banks of the prebuilt, DRC/LVS-qualified OpenRAM macro
// sky130_sram_2kbyte_1rw1r_32x512_8 (32 x 512, 8-bit write lanes, 1RW + 1R).
// Read bank select is registered alongside the macro read address so the
// read data mux does not add a cycle.  Same-address read/write in the same
// bank is indeterminate, exactly like the underlying macro.
module vortex_sp_32x1024_w4 (
    input  wire        clk0,
    input  wire        csb0,
    input  wire [3:0]  wmask0,
    input  wire [9:0]  addr0,
    input  wire [31:0] din0,
    input  wire        clk1,
    input  wire        csb1,
    input  wire [9:0]  addr1,
    output wire [31:0] dout1
);
    wire we0 = ~csb0 & ~addr0[9];
    wire we1 = ~csb0 &  addr0[9];
    wire [31:0] q0, q1;
    reg  sel_r;
    always @(posedge clk1)
        sel_r <= addr1[9];

    sky130_sram_2kbyte_1rw1r_32x512_8 u_bank0 (
        .clk0(clk0), .csb0(~we0), .web0(~we0), .wmask0(wmask0),
        .addr0(addr0[8:0]), .din0(din0), .dout0(),
        .clk1(clk1), .csb1(csb1), .addr1(addr1[8:0]), .dout1(q0)
    );
    sky130_sram_2kbyte_1rw1r_32x512_8 u_bank1 (
        .clk0(clk0), .csb0(~we1), .web0(~we1), .wmask0(wmask0),
        .addr0(addr0[8:0]), .din0(din0), .dout0(),
        .clk1(clk1), .csb1(csb1), .addr1(addr1[8:0]), .dout1(q1)
    );
    assign dout1 = sel_r ? q1 : q0;
endmodule
