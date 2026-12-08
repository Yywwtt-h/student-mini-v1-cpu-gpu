// A2 physical memory: 32-bit x 2048 words, 4 byte-lane write enables,
// 1 write + 1 read port, two 128x256 macro adapters with a bank select.
module student_mini_cpu_sram_32x2048 (
    input wire clk,
    input wire [10:0] write_address, read_address,
    input wire [31:0] write_data,
    input wire [3:0] write_enable,
    input wire read_enable,
    output wire [31:0] read_data
);
  wire [31:0] d0, d1;
  reg bank_r;
  always @(posedge clk) bank_r <= read_address[10];

  student_mini_cpu_sram_32x1024 storage_bank0 (
    .clk(clk),
    .write_address(write_address[9:0]),
    .read_address(read_address[9:0]),
    .write_data(write_data),
    .write_enable(write_enable & {4{~write_address[10]}}),
    .read_enable(read_enable),
    .read_data(d0)
  );
  student_mini_cpu_sram_32x1024 storage_bank1 (
    .clk(clk),
    .write_address(write_address[9:0]),
    .read_address(read_address[9:0]),
    .write_data(write_data),
    .write_enable(write_enable & {4{write_address[10]}}),
    .read_enable(read_enable),
    .read_data(d1)
  );
  assign read_data = bank_r ? d1 : d0;
endmodule
