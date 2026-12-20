`timescale 1ps/1ps
// CPU 1000-case scalar-operator gate-level testbench.
//
// Instantiates the final routed A2 CPU top (`cpu_student_mini_physical_top_asic`
// from physical-cpu/a2/results/final-2026-12-16/6_final.v) together with the
// SDRAM behavioral model, holds UART RX idle, and captures every UART TX byte
// into console.out.  The firmware boots from the 13 behavioral ROM banks
// generated from the scalar-1000 RTL build's `sim_rom.init` and prints one
// `STUDENT_CPU ordinal=...` line per case followed by `STUDENT_CPU_COMPLETE`.
// The simulation stops on the newline after the completion marker.
module tb_scalar;
  parameter integer CLK_HALF_PS = 5000;   // 100 MHz
  parameter integer RESET_HALF_CYCLES = 400;
  parameter integer MAX_CYCLES = 200000000;

  reg sys_clk = 1'b0;
  reg asic_reset_i = 1'b1;
  reg [7:0] serial_sink_data = 8'h00;
  reg serial_sink_valid = 1'b0;
  wire serial_sink_ready;
  wire [7:0] serial_source_data;
  wire serial_source_valid;
  reg serial_source_ready = 1'b1;
  wire sim_trace;

  wire [12:0] dfi_address;
  wire [1:0]  dfi_bank;
  wire dfi_cas_n, dfi_cke, dfi_cs_n, dfi_odt, dfi_ras_n, dfi_we_n;
  wire dfi_reset_n, dfi_act_n;
  wire [127:0] dfi_wrdata, dfi_rddata;
  wire [15:0]  dfi_wrdata_mask;
  wire dfi_wrdata_en, dfi_rddata_en, dfi_rddata_valid;

  cpu_student_mini_physical_top_asic dut (
    .asic_reset_i(asic_reset_i),
    .sys_clk(sys_clk),
    .serial_sink_data(serial_sink_data),
    .serial_sink_valid(serial_sink_valid),
    .serial_sink_ready(serial_sink_ready),
    .serial_source_data(serial_source_data),
    .serial_source_valid(serial_source_valid),
    .serial_source_ready(serial_source_ready),
    .sim_trace(sim_trace),
    .build_soc_coursesimsoc_dfi_p0_address(dfi_address),
    .build_soc_coursesimsoc_dfi_p0_bank(dfi_bank),
    .build_soc_coursesimsoc_dfi_p0_cas_n(dfi_cas_n),
    .build_soc_coursesimsoc_dfi_p0_cke(dfi_cke),
    .build_soc_coursesimsoc_dfi_p0_cs_n(dfi_cs_n),
    .build_soc_coursesimsoc_dfi_p0_odt(dfi_odt),
    .build_soc_coursesimsoc_dfi_p0_ras_n(dfi_ras_n),
    .build_soc_coursesimsoc_dfi_p0_we_n(dfi_we_n),
    .build_soc_coursesimsoc_dfi_p0_reset_n(dfi_reset_n),
    .build_soc_coursesimsoc_dfi_p0_act_n(dfi_act_n),
    .build_soc_coursesimsoc_dfi_p0_wrdata(dfi_wrdata),
    .build_soc_coursesimsoc_dfi_p0_wrdata_en(dfi_wrdata_en),
    .build_soc_coursesimsoc_dfi_p0_wrdata_mask(dfi_wrdata_mask),
    .build_soc_coursesimsoc_dfi_p0_rddata_en(dfi_rddata_en),
    .build_soc_coursesimsoc_dfi_p0_rddata(dfi_rddata),
    .build_soc_coursesimsoc_dfi_p0_rddata_valid(dfi_rddata_valid)
  );

  sdram_model sdram (
    .dfi_p0_address(dfi_address),
    .dfi_p0_bank(dfi_bank),
    .dfi_p0_cas_n(dfi_cas_n),
    .dfi_p0_cs_n(dfi_cs_n),
    .dfi_p0_ras_n(dfi_ras_n),
    .dfi_p0_we_n(dfi_we_n),
    .dfi_p0_cke(dfi_cke),
    .dfi_p0_odt(dfi_odt),
    .dfi_p0_reset_n(dfi_reset_n),
    .dfi_p0_act_n(dfi_act_n),
    .dfi_p0_wrdata(dfi_wrdata),
    .dfi_p0_wrdata_en(dfi_wrdata_en),
    .dfi_p0_wrdata_mask(dfi_wrdata_mask),
    .dfi_p0_rddata_en(dfi_rddata_en),
    .dfi_p0_rddata(dfi_rddata),
    .dfi_p0_rddata_valid(dfi_rddata_valid),
    .sys_clk(sys_clk),
    .sys_rst(asic_reset_i)
  );

  integer out_fd;
  integer cycle = 0;
  integer console_bytes = 0;
  integer complete_seen = 0;
  reg [159:0] done_sr = 160'd0;   // "STUDENT_CPU_COMPLETE" = 20 bytes

  always #(CLK_HALF_PS) sys_clk = ~sys_clk;

  initial begin
    out_fd = $fopen("console.out", "w");
    if (out_fd == 0) begin
      $display("cannot open console.out");
      $finish;
    end
    #(RESET_HALF_CYCLES * CLK_HALF_PS * 2);
    asic_reset_i = 1'b0;
  end

  always @(posedge sys_clk) begin
    cycle <= cycle + 1;
    if (cycle != 0 && (cycle % 1000000) == 0)
      $display("SCALAR_CYCLE %0d", cycle);
    if (cycle >= MAX_CYCLES) begin
      $display("SCALAR_TIMEOUT at cycle %0d", cycle);
      $fclose(out_fd);
      $finish;
    end
    if (!asic_reset_i && serial_source_valid && serial_source_ready) begin
      if (console_bytes == 0) $display("SCALAR_FIRST_CONSOLE_BYTE at cycle %0d", cycle);
      console_bytes = console_bytes + 1;
      $fwrite(out_fd, "%c", serial_source_data);
      $fflush(out_fd);
      done_sr <= {done_sr[151:0], serial_source_data};
      if ({done_sr[151:0], serial_source_data} == "STUDENT_CPU_COMPLETE") begin
        complete_seen <= 1;
        $display("SCALAR_COMPLETE_MARKER at cycle %0d", cycle);
      end
      if (complete_seen && serial_source_data == 8'h0a) begin
        $display("SCALAR_DONE at cycle %0d bytes=%0d", cycle, console_bytes);
        $fclose(out_fd);
        $finish;
      end
    end
  end
endmodule
