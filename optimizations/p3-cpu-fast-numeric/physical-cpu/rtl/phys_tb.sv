// Zero-delay gate-level testbench for the delivered CPU physical top.
`timescale 1ns/1ps
module phys_tb (
  input  wire        sys_clk,
  input  wire        asic_reset_i,
  input  wire [7:0]  serial_sink_data,
  input  wire        serial_sink_valid,
  output wire        serial_sink_ready,
  output wire [7:0]  serial_source_data,
  output wire        serial_source_valid,
  input  wire        serial_source_ready,
  output wire        sim_trace
);
  wire [12:0]  dfi_address;
  wire [1:0]   dfi_bank;
  wire         dfi_cas_n, dfi_cke, dfi_cs_n, dfi_odt, dfi_ras_n, dfi_we_n;
  wire         dfi_reset_n, dfi_act_n;
  wire [127:0] dfi_wrdata, dfi_rddata;
  wire [15:0]  dfi_wrdata_mask;
  wire         dfi_wrdata_en, dfi_rddata_en, dfi_rddata_valid;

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
endmodule
