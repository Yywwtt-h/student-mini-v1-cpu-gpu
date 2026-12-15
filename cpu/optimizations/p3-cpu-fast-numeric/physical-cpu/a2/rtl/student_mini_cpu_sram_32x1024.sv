// A2 physical memory: 32-bit x 1024 words, 4 byte-lane write enables,
// 1 write + 1 read port, built from two ORFS sky130 32x512 (2 KiB) 1RW1R
// macros.  The 2 KiB macro has clean `vccd1`/`vssd1` power pins (the 128x256
// macro's thousand tiny met3 abutment pins make OpenROAD pdngen loop), so the
// depth is extended instead of the word width.
module student_mini_cpu_sram_32x1024 (
    input wire clk,
    input wire [9:0] write_address, read_address,
    input wire [31:0] write_data,
    input wire [3:0] write_enable,
    input wire read_enable,
    output wire [31:0] read_data
);
  wire write = |write_enable;
  wire sel_w = write_address[9];
  reg  sel_r;
  wire [31:0] q0, q1;

  // Keep the registered word-lane select stable while read_enable is low,
  // and let the macro read port hold its last valid output when disabled.
  always @(posedge clk) if (read_enable) sel_r <= read_address[9];

  sky130_sram_2kbyte_1rw1r_32x512_8 bank0 (
    .clk0(clk), .csb0(~(write & ~sel_w)), .web0(~write), .wmask0(write_enable),
    .addr0(write_address[8:0]), .din0(write_data), .dout0(),
    .clk1(clk), .csb1(~read_enable), .addr1(read_address[8:0]), .dout1(q0)
  );

  sky130_sram_2kbyte_1rw1r_32x512_8 bank1 (
    .clk0(clk), .csb0(~(write & sel_w)), .web0(~write), .wmask0(write_enable),
    .addr0(write_address[8:0]), .din0(write_data), .dout0(),
    .clk1(clk), .csb1(~read_enable), .addr1(read_address[8:0]), .dout1(q1)
  );

  assign read_data = sel_r ? q1 : q0;
endmodule
