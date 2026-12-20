module vortex_sp_32x256_w1(clk0, csb0, addr0, din0, clk1, csb1, addr1, dout1);
  parameter DATA_WIDTH = 32;
  parameter ADDR_WIDTH = 8;
  parameter RAM_DEPTH = 1 << ADDR_WIDTH;
  input clk0; input csb0;
  input [ADDR_WIDTH-1:0] addr0; input [DATA_WIDTH-1:0] din0;
  input clk1; input csb1; input [ADDR_WIDTH-1:0] addr1; output [DATA_WIDTH-1:0] dout1;
  reg [DATA_WIDTH-1:0] mem [0:RAM_DEPTH-1];
  reg csb0_r; reg [ADDR_WIDTH-1:0] addr0_r; reg [DATA_WIDTH-1:0] din0_r;
  reg csb1_r; reg [ADDR_WIDTH-1:0] addr1_r; reg [DATA_WIDTH-1:0] dout1_r;
  assign dout1 = dout1_r;
  always @(posedge clk0) begin csb0_r <= csb0; addr0_r <= addr0; din0_r <= din0; end
  always @(posedge clk1) begin csb1_r <= csb1; addr1_r <= addr1; end
  always @(negedge clk1) if (!csb1_r) dout1_r <= mem[addr1_r];
  always @(negedge clk0) if (!csb0_r) mem[addr0_r] <= din0_r;
endmodule
module vortex_sp_32x512_w4(clk0, csb0, wmask0, addr0, din0, clk1, csb1, addr1, dout1);
  parameter DATA_WIDTH = 32;
  parameter ADDR_WIDTH = 9;
  parameter RAM_DEPTH = 1 << ADDR_WIDTH;
  parameter NUM_WMASKS = 4;
  input clk0; input csb0;
  input [NUM_WMASKS-1:0] wmask0;
  input [ADDR_WIDTH-1:0] addr0; input [DATA_WIDTH-1:0] din0;
  input clk1; input csb1; input [ADDR_WIDTH-1:0] addr1; output [DATA_WIDTH-1:0] dout1;
  reg [DATA_WIDTH-1:0] mem [0:RAM_DEPTH-1];
  reg csb0_r; reg [ADDR_WIDTH-1:0] addr0_r; reg [DATA_WIDTH-1:0] din0_r;
  reg csb1_r; reg [ADDR_WIDTH-1:0] addr1_r; reg [DATA_WIDTH-1:0] dout1_r;
  reg [NUM_WMASKS-1:0] wmask0_r;
  assign dout1 = dout1_r;
  always @(posedge clk0) begin csb0_r <= csb0; addr0_r <= addr0; din0_r <= din0; wmask0_r <= wmask0; end
  always @(posedge clk1) begin csb1_r <= csb1; addr1_r <= addr1; end
  always @(negedge clk1) if (!csb1_r) dout1_r <= mem[addr1_r];
  integer wi;
  always @(negedge clk0) if (!csb0_r) begin
    for (wi = 0; wi < 32; wi = wi + 1)
      if (wmask0_r[wi / 8]) mem[addr0_r][wi] <= din0_r[wi];
  end
endmodule
module vortex_sp_32x1024_w4(clk0, csb0, wmask0, addr0, din0, clk1, csb1, addr1, dout1);
  parameter DATA_WIDTH = 32;
  parameter ADDR_WIDTH = 10;
  parameter RAM_DEPTH = 1 << ADDR_WIDTH;
  parameter NUM_WMASKS = 4;
  input clk0; input csb0;
  input [NUM_WMASKS-1:0] wmask0;
  input [ADDR_WIDTH-1:0] addr0; input [DATA_WIDTH-1:0] din0;
  input clk1; input csb1; input [ADDR_WIDTH-1:0] addr1; output [DATA_WIDTH-1:0] dout1;
  reg [DATA_WIDTH-1:0] mem [0:RAM_DEPTH-1];
  reg csb0_r; reg [ADDR_WIDTH-1:0] addr0_r; reg [DATA_WIDTH-1:0] din0_r;
  reg csb1_r; reg [ADDR_WIDTH-1:0] addr1_r; reg [DATA_WIDTH-1:0] dout1_r;
  reg [NUM_WMASKS-1:0] wmask0_r;
  assign dout1 = dout1_r;
  always @(posedge clk0) begin csb0_r <= csb0; addr0_r <= addr0; din0_r <= din0; wmask0_r <= wmask0; end
  always @(posedge clk1) begin csb1_r <= csb1; addr1_r <= addr1; end
  always @(negedge clk1) if (!csb1_r) dout1_r <= mem[addr1_r];
  integer wi;
  always @(negedge clk0) if (!csb0_r) begin
    for (wi = 0; wi < 32; wi = wi + 1)
      if (wmask0_r[wi / 8]) mem[addr0_r][wi] <= din0_r[wi];
  end
endmodule
module vortex_sp_64x128_w8(clk0, csb0, wmask0, addr0, din0, clk1, csb1, addr1, dout1);
  parameter DATA_WIDTH = 64;
  parameter ADDR_WIDTH = 7;
  parameter RAM_DEPTH = 1 << ADDR_WIDTH;
  parameter NUM_WMASKS = 8;
  input clk0; input csb0;
  input [NUM_WMASKS-1:0] wmask0;
  input [ADDR_WIDTH-1:0] addr0; input [DATA_WIDTH-1:0] din0;
  input clk1; input csb1; input [ADDR_WIDTH-1:0] addr1; output [DATA_WIDTH-1:0] dout1;
  reg [DATA_WIDTH-1:0] mem [0:RAM_DEPTH-1];
  reg csb0_r; reg [ADDR_WIDTH-1:0] addr0_r; reg [DATA_WIDTH-1:0] din0_r;
  reg csb1_r; reg [ADDR_WIDTH-1:0] addr1_r; reg [DATA_WIDTH-1:0] dout1_r;
  reg [NUM_WMASKS-1:0] wmask0_r;
  assign dout1 = dout1_r;
  always @(posedge clk0) begin csb0_r <= csb0; addr0_r <= addr0; din0_r <= din0; wmask0_r <= wmask0; end
  always @(posedge clk1) begin csb1_r <= csb1; addr1_r <= addr1; end
  always @(negedge clk1) if (!csb1_r) dout1_r <= mem[addr1_r];
  integer wi;
  always @(negedge clk0) if (!csb0_r) begin
    for (wi = 0; wi < 64; wi = wi + 1)
      if (wmask0_r[wi / 8]) mem[addr0_r][wi] <= din0_r[wi];
  end
endmodule
module vortex_sp_128x128_w16(clk0, csb0, wmask0, addr0, din0, clk1, csb1, addr1, dout1);
  parameter DATA_WIDTH = 128;
  parameter ADDR_WIDTH = 7;
  parameter RAM_DEPTH = 1 << ADDR_WIDTH;
  parameter NUM_WMASKS = 16;
  input clk0; input csb0;
  input [NUM_WMASKS-1:0] wmask0;
  input [ADDR_WIDTH-1:0] addr0; input [DATA_WIDTH-1:0] din0;
  input clk1; input csb1; input [ADDR_WIDTH-1:0] addr1; output [DATA_WIDTH-1:0] dout1;
  reg [DATA_WIDTH-1:0] mem [0:RAM_DEPTH-1];
  reg csb0_r; reg [ADDR_WIDTH-1:0] addr0_r; reg [DATA_WIDTH-1:0] din0_r;
  reg csb1_r; reg [ADDR_WIDTH-1:0] addr1_r; reg [DATA_WIDTH-1:0] dout1_r;
  reg [NUM_WMASKS-1:0] wmask0_r;
  assign dout1 = dout1_r;
  always @(posedge clk0) begin csb0_r <= csb0; addr0_r <= addr0; din0_r <= din0; wmask0_r <= wmask0; end
  always @(posedge clk1) begin csb1_r <= csb1; addr1_r <= addr1; end
  always @(negedge clk1) if (!csb1_r) dout1_r <= mem[addr1_r];
  integer wi;
  always @(negedge clk0) if (!csb0_r) begin
    for (wi = 0; wi < 128; wi = wi + 1)
      if (wmask0_r[wi / 8]) mem[addr0_r][wi] <= din0_r[wi];
  end
endmodule
module vortex_dp_80x64_w4(clk0, csb0, wmask0, addr0, din0, clk1, csb1, addr1, dout1);
  parameter DATA_WIDTH = 80;
  parameter ADDR_WIDTH = 6;
  parameter RAM_DEPTH = 1 << ADDR_WIDTH;
  parameter NUM_WMASKS = 4;
  input clk0; input csb0;
  input [NUM_WMASKS-1:0] wmask0;
  input [ADDR_WIDTH-1:0] addr0; input [DATA_WIDTH-1:0] din0;
  input clk1; input csb1; input [ADDR_WIDTH-1:0] addr1; output [DATA_WIDTH-1:0] dout1;
  reg [DATA_WIDTH-1:0] mem [0:RAM_DEPTH-1];
  reg csb0_r; reg [ADDR_WIDTH-1:0] addr0_r; reg [DATA_WIDTH-1:0] din0_r;
  reg csb1_r; reg [ADDR_WIDTH-1:0] addr1_r; reg [DATA_WIDTH-1:0] dout1_r;
  reg [NUM_WMASKS-1:0] wmask0_r;
  assign dout1 = dout1_r;
  always @(posedge clk0) begin csb0_r <= csb0; addr0_r <= addr0; din0_r <= din0; wmask0_r <= wmask0; end
  always @(posedge clk1) begin csb1_r <= csb1; addr1_r <= addr1; end
  always @(negedge clk1) if (!csb1_r) dout1_r <= mem[addr1_r];
  integer wi;
  always @(negedge clk0) if (!csb0_r) begin
    for (wi = 0; wi < 80; wi = wi + 1)
      if (wmask0_r[wi / 20]) mem[addr0_r][wi] <= din0_r[wi];
  end
endmodule
