// A2 gate-level SDF testbench: boot the interactive firmware from the new ROM,
// ask one frozen question over the byte-level UART interface, run to the end of
// the answer, and print every console byte on stdout.
//
// * timing comes from the OpenSTA SDF of the routed top (`+sdf=<file>`);
// * the SDRAM model is the LiteX Migen model loaded from mem*.init;
// * the UART byte protocol matches the RTL/Verilator chat harness
//   (valid held until ready, output accepted when valid&ready).
`timescale 1ps/1ps
module tb_sdf;

  parameter integer CLK_HALF_PS = 5000;   // 100 MHz
  parameter integer RESET_HALF_CYCLES = 400;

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

  // ---------------------------------------------------------------- console
  integer out_fd;
  reg [143:0] ready_sr = 144'd0;   // "STUDENT_CHAT_READY" (18 bytes)
  reg [135:0] done_sr  = 136'd0;   // "STUDENT_CHAT_DONE"  (17 bytes)
  integer ready_seen = 0;
  integer cycle = 0;

  reg [7:0] question [0:255];
  integer question_len = 0;
  integer q_index = 0;
  reg q_active = 0;   // updated on negedge to avoid gate-level clock-tree skew

  always #(CLK_HALF_PS) sys_clk = ~sys_clk;

  initial begin
    $readmemh("question.hex", question);
    begin : count_q
      integer n;
      n = 0;
      while (n < 256 && question[n] !== 8'hxx) n = n + 1;
      question_len = n;
    end
    $display("QUESTION_LEN=%0d", question_len);
    out_fd = $fopen("console.out", "w");
    if (out_fd == 0) begin
      $display("cannot open console.out");
      $finish;
    end
    #(RESET_HALF_CYCLES * CLK_HALF_PS * 2);
    asic_reset_i = 1'b0;
  end

  initial begin : sdf
    reg [1023:0] sdf_path;
    if ($value$plusargs("sdf=%s", sdf_path))
      $sdf_annotate(sdf_path, tb_sdf.dut, , , "sdf_annotate.log");
  end

  // ------------------------------------------------------------------- UART
  // Input bytes are driven on negedge: the routed clock tree inserts ~2.4 ns
  // from sys_clk to leaf flops, so changing serial_sink_data/valid at posedge
  // would race that delayed capture edge.  At negedge the inputs are stable
  // 7.4 ns before the next leaf clock edge and 2.6 ns after the previous one.
  // The RX FIFO is 16 entries deep and the frozen question is 12 bytes, so
  // one byte per cycle never fills it; still gate on serial_sink_ready.
  always @(negedge sys_clk) begin
    if (!asic_reset_i) begin
      if (!q_active && ready_seen && q_index < question_len) begin
        q_active <= 1'b1;
        serial_sink_valid <= 1'b1;
        serial_sink_data  <= question[q_index];
      end else if (q_active && serial_sink_ready) begin
        q_index <= q_index + 1;
        if (q_index + 1 >= question_len) begin
          q_active <= 1'b0;
          serial_sink_valid <= 1'b0;
        end else begin
          serial_sink_data <= question[q_index + 1];
        end
      end
    end
  end

  integer console_bytes = 0;
  always @(posedge sys_clk) begin
    cycle <= cycle + 1;
    if (cycle != 0 && (cycle % 100000) == 0)
      $display("A2_CYCLE %0d", cycle);
    if (!asic_reset_i) begin
      if (serial_source_valid && serial_source_ready) begin
        if (console_bytes == 0)
          $display("A2_FIRST_CONSOLE_BYTE at cycle %0d", cycle);
        console_bytes = console_bytes + 1;
        $fwrite(out_fd, "%c", serial_source_data);
        $fflush(out_fd);
        ready_sr <= {ready_sr[135:0], serial_source_data};
        done_sr  <= {done_sr[127:0], serial_source_data};
        if ({ready_sr[135:0], serial_source_data} == "STUDENT_CHAT_READY") begin
          ready_seen <= 1;
          $display("CHAT_READY at cycle %0d", cycle);
        end
        if ({done_sr[127:0], serial_source_data} == "STUDENT_CHAT_DONE") begin
          $display("CHAT_DONE at cycle %0d", cycle);
          $fclose(out_fd);
          $finish;
        end
      end
    end
  end

endmodule
