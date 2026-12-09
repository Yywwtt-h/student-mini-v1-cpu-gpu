// A2 firmware ROM: 13 hard-block banks, registered bank selector.
module student_mini_cpu_rom_block (
  input wire sys_clk,
  input wire [14:0] address,
  output wire [31:0] data
);
  wire [31:0] bank_data [0:12];
  reg [3:0] bank_q;
  student_mini_cpu_rom_bank_00 bank_00 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[0]));
  student_mini_cpu_rom_bank_01 bank_01 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[1]));
  student_mini_cpu_rom_bank_02 bank_02 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[2]));
  student_mini_cpu_rom_bank_03 bank_03 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[3]));
  student_mini_cpu_rom_bank_04 bank_04 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[4]));
  student_mini_cpu_rom_bank_05 bank_05 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[5]));
  student_mini_cpu_rom_bank_06 bank_06 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[6]));
  student_mini_cpu_rom_bank_07 bank_07 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[7]));
  student_mini_cpu_rom_bank_08 bank_08 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[8]));
  student_mini_cpu_rom_bank_09 bank_09 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[9]));
  student_mini_cpu_rom_bank_10 bank_10 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[10]));
  student_mini_cpu_rom_bank_11 bank_11 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[11]));
  student_mini_cpu_rom_bank_12 bank_12 (.sys_clk(sys_clk), .address(address[9:0]), .data(bank_data[12]));
  always @(posedge sys_clk) bank_q <= address[13:10];
  assign data = (bank_q < 13) ? bank_data[bank_q] : 32'd0;
endmodule
