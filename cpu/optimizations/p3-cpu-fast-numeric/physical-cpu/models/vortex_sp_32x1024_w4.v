// Functional model for the OpenRAM 32x1024 single-port macro used by the
// delivered CPU physical netlist.  The physical macro has two clock/select
// ports: port 0 performs byte-masked writes, port 1 performs synchronous reads.
// This model is for zero-delay gate-level functional simulation only; it does
// not represent macro timing, power or bit-cell behavior.
module vortex_sp_32x1024_w4 (
  input  wire        csb0,
  input  wire        clk0,
  input  wire [9:0]  addr0,
  input  wire [31:0] din0,
  input  wire [3:0]  wmask0,
  input  wire        csb1,
  input  wire        clk1,
  input  wire [9:0]  addr1,
  output reg  [31:0] dout1
);
  reg [31:0] mem [0:1023];
  always @(posedge clk0) begin
    if (!csb0) begin
      if (wmask0[0]) mem[addr0][7:0]   <= din0[7:0];
      if (wmask0[1]) mem[addr0][15:8]  <= din0[15:8];
      if (wmask0[2]) mem[addr0][23:16] <= din0[23:16];
      if (wmask0[3]) mem[addr0][31:24] <= din0[31:24];
    end
  end
  always @(posedge clk1) begin
    if (!csb1) dout1 <= mem[addr1];
  end
endmodule
