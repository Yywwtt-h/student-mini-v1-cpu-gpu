// A2 physical memory: 32-bit x 1024 words, 4 byte-lane write enables,
// 1 write + 1 read port, built from the ORFS sky130 128x256 1RW1R macro.
//
// One 128-bit macro row holds four 32-bit CPU words.  The low two address
// bits select the word lane; the read lane is registered with the macro
// address so the 4:1 output mux adds no cycle.
module student_mini_cpu_sram_32x1024 (
    input wire clk,
    input wire [9:0] write_address, read_address,
    input wire [31:0] write_data,
    input wire [3:0] write_enable,
    input wire read_enable,
    output wire [31:0] read_data
);
  wire write = |write_enable;
  wire [1:0] lane_w = write_address[1:0];
  reg  [1:0] lane_r;
  wire [127:0] din = {4{write_data}} << (32 * lane_w);
  wire [15:0]  wmask = {4{write_enable}} << (4 * lane_w);
  wire [127:0] q;
  reg  [31:0] macro_data;
  reg  read_live;
  reg  [31:0] held_data;

  always @(posedge clk) begin
    lane_r <= read_address[1:0];
    read_live <= read_enable;
    if (read_live) held_data <= macro_data;
  end

  always @* begin
    case (lane_r)
      2'd0: macro_data = q[31:0];
      2'd1: macro_data = q[63:32];
      2'd2: macro_data = q[95:64];
      default: macro_data = q[127:96];
    endcase
  end

  assign read_data = read_live ? macro_data : held_data;

  sky130_sram_1rw1r_128x256_8 storage (
    .clk0(clk), .csb0(~write), .web0(~write), .wmask0(wmask),
    .addr0(write_address[9:2]), .din0(din), .dout0(),
    .clk1(clk), .csb1(~read_enable), .addr1(read_address[9:2]), .dout1(q)
  );
endmodule
