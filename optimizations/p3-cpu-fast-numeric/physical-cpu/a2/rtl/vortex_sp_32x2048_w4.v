// A2 physical memory: 32-bit x 2048 words, 4 byte-lane write mask, 1 write + 1 read port.
//
// Four banks of sky130_sram_2kbyte_1rw1r_32x512_8.  Read bank select is
// registered with the macro read address; no extra read cycle.
module vortex_sp_32x2048_w4 (
    input  wire        clk0,
    input  wire        csb0,
    input  wire [3:0]  wmask0,
    input  wire [10:0] addr0,
    input  wire [31:0] din0,
    input  wire        clk1,
    input  wire        csb1,
    input  wire [10:0] addr1,
    output wire [31:0] dout1
);
    wire [3:0] we;
    assign we[0] = ~csb0 & (addr0[10:9] == 2'd0);
    assign we[1] = ~csb0 & (addr0[10:9] == 2'd1);
    assign we[2] = ~csb0 & (addr0[10:9] == 2'd2);
    assign we[3] = ~csb0 & (addr0[10:9] == 2'd3);

    wire [31:0] q0, q1, q2, q3;
    reg  [1:0] sel_r;
    always @(posedge clk1)
        sel_r <= addr1[10:9];

    sky130_sram_2kbyte_1rw1r_32x512_8 u_bank0 (
        .clk0(clk0), .csb0(~we[0]), .web0(~we[0]), .wmask0(wmask0),
        .addr0(addr0[8:0]), .din0(din0), .dout0(),
        .clk1(clk1), .csb1(csb1), .addr1(addr1[8:0]), .dout1(q0)
    );
    sky130_sram_2kbyte_1rw1r_32x512_8 u_bank1 (
        .clk0(clk0), .csb0(~we[1]), .web0(~we[1]), .wmask0(wmask0),
        .addr0(addr0[8:0]), .din0(din0), .dout0(),
        .clk1(clk1), .csb1(csb1), .addr1(addr1[8:0]), .dout1(q1)
    );
    sky130_sram_2kbyte_1rw1r_32x512_8 u_bank2 (
        .clk0(clk0), .csb0(~we[2]), .web0(~we[2]), .wmask0(wmask0),
        .addr0(addr0[8:0]), .din0(din0), .dout0(),
        .clk1(clk1), .csb1(csb1), .addr1(addr1[8:0]), .dout1(q2)
    );
    sky130_sram_2kbyte_1rw1r_32x512_8 u_bank3 (
        .clk0(clk0), .csb0(~we[3]), .web0(~we[3]), .wmask0(wmask0),
        .addr0(addr0[8:0]), .din0(din0), .dout0(),
        .clk1(clk1), .csb1(csb1), .addr1(addr1[8:0]), .dout1(q3)
    );

    reg [31:0] dout_r;
    always @* begin
        case (sel_r)
            2'd0: dout_r = q0;
            2'd1: dout_r = q1;
            2'd2: dout_r = q2;
            default: dout_r = q3;
        endcase
    end
    assign dout1 = dout_r;
endmodule
