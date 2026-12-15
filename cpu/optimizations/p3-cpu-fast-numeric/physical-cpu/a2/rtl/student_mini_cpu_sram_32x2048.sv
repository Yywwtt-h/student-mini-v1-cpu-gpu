// A2 physical memory: 32-bit x 2048 words, 4 byte-lane write enables,
// 1 write + 1 read port, built from four ORFS sky130 32x512 (2 KiB) 1RW1R
// macros with a registered two-bit bank select.
module student_mini_cpu_sram_32x2048 (
    input wire clk,
    input wire [10:0] write_address, read_address,
    input wire [31:0] write_data,
    input wire [3:0] write_enable,
    input wire read_enable,
    output wire [31:0] read_data
);
  wire write = |write_enable;
  wire [1:0] sel_w = write_address[10:9];
  reg  [1:0] sel_r;
  wire [31:0] q0, q1, q2, q3;

  // Keep the registered read-bank select stable while read_enable is low.
  always @(posedge clk) if (read_enable) sel_r <= read_address[10:9];

  sky130_sram_2kbyte_1rw1r_32x512_8 bank0 (
    .clk0(clk), .csb0(~(write & (sel_w == 2'd0))), .web0(~write), .wmask0(write_enable),
    .addr0(write_address[8:0]), .din0(write_data), .dout0(),
    .clk1(clk), .csb1(~read_enable), .addr1(read_address[8:0]), .dout1(q0)
  );
  sky130_sram_2kbyte_1rw1r_32x512_8 bank1 (
    .clk0(clk), .csb0(~(write & (sel_w == 2'd1))), .web0(~write), .wmask0(write_enable),
    .addr0(write_address[8:0]), .din0(write_data), .dout0(),
    .clk1(clk), .csb1(~read_enable), .addr1(read_address[8:0]), .dout1(q1)
  );
  sky130_sram_2kbyte_1rw1r_32x512_8 bank2 (
    .clk0(clk), .csb0(~(write & (sel_w == 2'd2))), .web0(~write), .wmask0(write_enable),
    .addr0(write_address[8:0]), .din0(write_data), .dout0(),
    .clk1(clk), .csb1(~read_enable), .addr1(read_address[8:0]), .dout1(q2)
  );
  sky130_sram_2kbyte_1rw1r_32x512_8 bank3 (
    .clk0(clk), .csb0(~(write & (sel_w == 2'd3))), .web0(~write), .wmask0(write_enable),
    .addr0(write_address[8:0]), .din0(write_data), .dout0(),
    .clk1(clk), .csb1(~read_enable), .addr1(read_address[8:0]), .dout1(q3)
  );

  reg [31:0] rd;
  always @* begin
    case (sel_r)
      2'd0: rd = q0;
      2'd1: rd = q1;
      2'd2: rd = q2;
      default: rd = q3;
    endcase
  end
  assign read_data = rd;
endmodule
