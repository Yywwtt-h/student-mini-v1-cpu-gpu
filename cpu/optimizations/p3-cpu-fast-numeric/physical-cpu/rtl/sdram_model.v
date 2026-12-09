/* Machine-generated using Migen */
module sdram_model(
	input [12:0] dfi_p0_address,
	input [1:0] dfi_p0_bank,
	input dfi_p0_cas_n,
	input dfi_p0_cs_n,
	input dfi_p0_ras_n,
	input dfi_p0_we_n,
	input dfi_p0_cke,
	input dfi_p0_odt,
	input dfi_p0_reset_n,
	input dfi_p0_act_n,
	input [127:0] dfi_p0_wrdata,
	input dfi_p0_wrdata_en,
	input [15:0] dfi_p0_wrdata_mask,
	input dfi_p0_rddata_en,
	output [127:0] dfi_p0_rddata,
	output dfi_p0_rddata_valid,
	input sys_clk,
	input sys_rst
);

reg dfiphasemodel_activate;
reg dfiphasemodel_precharge;
reg dfiphasemodel_write;
reg dfiphasemodel_read;
reg bankmodel0_activate;
reg [12:0] bankmodel0_activate_row;
reg bankmodel0_precharge;
wire bankmodel0_write;
wire [8:0] bankmodel0_write_col;
wire [127:0] bankmodel0_write_data;
wire [15:0] bankmodel0_write_mask;
reg bankmodel0_read;
reg [8:0] bankmodel0_read_col;
reg [127:0] bankmodel0_read_data;
reg bankmodel0_active = 1'd0;
reg [12:0] bankmodel0_row = 13'd0;
reg [21:0] bankmodel0_write_port_adr;
wire [127:0] bankmodel0_write_port_dat_r;
reg [15:0] bankmodel0_write_port_we;
reg [127:0] bankmodel0_write_port_dat_w;
reg [21:0] bankmodel0_read_port_adr;
wire [127:0] bankmodel0_read_port_dat_r;
wire [21:0] bankmodel0_wraddr;
wire [21:0] bankmodel0_rdaddr;
reg bankmodel1_activate;
reg [12:0] bankmodel1_activate_row;
reg bankmodel1_precharge;
wire bankmodel1_write;
wire [8:0] bankmodel1_write_col;
wire [127:0] bankmodel1_write_data;
wire [15:0] bankmodel1_write_mask;
reg bankmodel1_read;
reg [8:0] bankmodel1_read_col;
reg [127:0] bankmodel1_read_data;
reg bankmodel1_active = 1'd0;
reg [12:0] bankmodel1_row = 13'd0;
reg [21:0] bankmodel1_write_port_adr;
wire [127:0] bankmodel1_write_port_dat_r;
reg [15:0] bankmodel1_write_port_we;
reg [127:0] bankmodel1_write_port_dat_w;
reg [21:0] bankmodel1_read_port_adr;
wire [127:0] bankmodel1_read_port_dat_r;
wire [21:0] bankmodel1_wraddr;
wire [21:0] bankmodel1_rdaddr;
reg bankmodel2_activate;
reg [12:0] bankmodel2_activate_row;
reg bankmodel2_precharge;
wire bankmodel2_write;
wire [8:0] bankmodel2_write_col;
wire [127:0] bankmodel2_write_data;
wire [15:0] bankmodel2_write_mask;
reg bankmodel2_read;
reg [8:0] bankmodel2_read_col;
reg [127:0] bankmodel2_read_data;
reg bankmodel2_active = 1'd0;
reg [12:0] bankmodel2_row = 13'd0;
reg [21:0] bankmodel2_write_port_adr;
wire [127:0] bankmodel2_write_port_dat_r;
reg [15:0] bankmodel2_write_port_we;
reg [127:0] bankmodel2_write_port_dat_w;
reg [21:0] bankmodel2_read_port_adr;
wire [127:0] bankmodel2_read_port_dat_r;
wire [21:0] bankmodel2_wraddr;
wire [21:0] bankmodel2_rdaddr;
reg bankmodel3_activate;
reg [12:0] bankmodel3_activate_row;
reg bankmodel3_precharge;
wire bankmodel3_write;
wire [8:0] bankmodel3_write_col;
wire [127:0] bankmodel3_write_data;
wire [15:0] bankmodel3_write_mask;
reg bankmodel3_read;
reg [8:0] bankmodel3_read_col;
reg [127:0] bankmodel3_read_data;
reg bankmodel3_active = 1'd0;
reg [12:0] bankmodel3_row = 13'd0;
reg [21:0] bankmodel3_write_port_adr;
wire [127:0] bankmodel3_write_port_dat_r;
reg [15:0] bankmodel3_write_port_we;
reg [127:0] bankmodel3_write_port_dat_w;
reg [21:0] bankmodel3_read_port_adr;
wire [127:0] bankmodel3_read_port_dat_r;
wire [21:0] bankmodel3_wraddr;
wire [21:0] bankmodel3_rdaddr;
wire activates0;
wire precharges0;
reg bank_write0;
reg [8:0] bank_write_col0;
wire writes0;
wire reads0;
wire activates1;
wire precharges1;
reg bank_write1;
reg [8:0] bank_write_col1;
wire writes1;
wire reads1;
wire activates2;
wire precharges2;
reg bank_write2;
reg [8:0] bank_write_col2;
wire writes2;
wire reads2;
wire activates3;
wire precharges3;
reg bank_write3;
reg [8:0] bank_write_col3;
wire writes3;
wire reads3;
wire banks_read;
wire [127:0] banks_read_data;
reg new_banks_read0 = 1'd0;
reg [127:0] new_banks_read_data0 = 128'd0;
reg new_banks_read1 = 1'd0;
reg [127:0] new_banks_read_data1 = 128'd0;
reg new_banks_read2 = 1'd0;
reg [127:0] new_banks_read_data2 = 128'd0;
reg new_banks_read3 = 1'd0;
reg [127:0] new_banks_read_data3 = 128'd0;
wire [22:0] slice_proxy0;
wire [22:0] slice_proxy1;
wire [22:0] slice_proxy2;
wire [22:0] slice_proxy3;
wire [22:0] slice_proxy4;
wire [22:0] slice_proxy5;
wire [22:0] slice_proxy6;
wire [22:0] slice_proxy7;

// synthesis translate_off
reg dummy_s;
initial dummy_s <= 1'd0;
// synthesis translate_on

assign activates0 = dfiphasemodel_activate;

// synthesis translate_off
reg dummy_d;
// synthesis translate_on
always @(*) begin
	bankmodel0_activate <= 1'd0;
	bankmodel0_activate_row <= 13'd0;
	case (activates0)
		1'd1: begin
			bankmodel0_activate <= (dfi_p0_bank == 1'd0);
			bankmodel0_activate_row <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d <= dummy_s;
// synthesis translate_on
end
assign precharges0 = dfiphasemodel_precharge;

// synthesis translate_off
reg dummy_d_1;
// synthesis translate_on
always @(*) begin
	bankmodel0_precharge <= 1'd0;
	case (precharges0)
		1'd1: begin
			bankmodel0_precharge <= ((dfi_p0_bank == 1'd0) | dfi_p0_address[10]);
		end
	endcase
// synthesis translate_off
	dummy_d_1 <= dummy_s;
// synthesis translate_on
end
assign writes0 = dfiphasemodel_write;

// synthesis translate_off
reg dummy_d_2;
// synthesis translate_on
always @(*) begin
	bank_write0 <= 1'd0;
	bank_write_col0 <= 9'd0;
	case (writes0)
		1'd1: begin
			bank_write0 <= (dfi_p0_bank == 1'd0);
			bank_write_col0 <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_2 <= dummy_s;
// synthesis translate_on
end
assign bankmodel0_write_data = {dfi_p0_wrdata};
assign bankmodel0_write_mask = {dfi_p0_wrdata_mask};
assign bankmodel0_write = bank_write0;
assign bankmodel0_write_col = bank_write_col0;
assign reads0 = dfiphasemodel_read;

// synthesis translate_off
reg dummy_d_3;
// synthesis translate_on
always @(*) begin
	bankmodel0_read <= 1'd0;
	bankmodel0_read_col <= 9'd0;
	case (reads0)
		1'd1: begin
			bankmodel0_read <= (dfi_p0_bank == 1'd0);
			bankmodel0_read_col <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_3 <= dummy_s;
// synthesis translate_on
end
assign activates1 = dfiphasemodel_activate;

// synthesis translate_off
reg dummy_d_4;
// synthesis translate_on
always @(*) begin
	bankmodel1_activate <= 1'd0;
	bankmodel1_activate_row <= 13'd0;
	case (activates1)
		1'd1: begin
			bankmodel1_activate <= (dfi_p0_bank == 1'd1);
			bankmodel1_activate_row <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_4 <= dummy_s;
// synthesis translate_on
end
assign precharges1 = dfiphasemodel_precharge;

// synthesis translate_off
reg dummy_d_5;
// synthesis translate_on
always @(*) begin
	bankmodel1_precharge <= 1'd0;
	case (precharges1)
		1'd1: begin
			bankmodel1_precharge <= ((dfi_p0_bank == 1'd1) | dfi_p0_address[10]);
		end
	endcase
// synthesis translate_off
	dummy_d_5 <= dummy_s;
// synthesis translate_on
end
assign writes1 = dfiphasemodel_write;

// synthesis translate_off
reg dummy_d_6;
// synthesis translate_on
always @(*) begin
	bank_write1 <= 1'd0;
	bank_write_col1 <= 9'd0;
	case (writes1)
		1'd1: begin
			bank_write1 <= (dfi_p0_bank == 1'd1);
			bank_write_col1 <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_6 <= dummy_s;
// synthesis translate_on
end
assign bankmodel1_write_data = {dfi_p0_wrdata};
assign bankmodel1_write_mask = {dfi_p0_wrdata_mask};
assign bankmodel1_write = bank_write1;
assign bankmodel1_write_col = bank_write_col1;
assign reads1 = dfiphasemodel_read;

// synthesis translate_off
reg dummy_d_7;
// synthesis translate_on
always @(*) begin
	bankmodel1_read <= 1'd0;
	bankmodel1_read_col <= 9'd0;
	case (reads1)
		1'd1: begin
			bankmodel1_read <= (dfi_p0_bank == 1'd1);
			bankmodel1_read_col <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_7 <= dummy_s;
// synthesis translate_on
end
assign activates2 = dfiphasemodel_activate;

// synthesis translate_off
reg dummy_d_8;
// synthesis translate_on
always @(*) begin
	bankmodel2_activate <= 1'd0;
	bankmodel2_activate_row <= 13'd0;
	case (activates2)
		1'd1: begin
			bankmodel2_activate <= (dfi_p0_bank == 2'd2);
			bankmodel2_activate_row <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_8 <= dummy_s;
// synthesis translate_on
end
assign precharges2 = dfiphasemodel_precharge;

// synthesis translate_off
reg dummy_d_9;
// synthesis translate_on
always @(*) begin
	bankmodel2_precharge <= 1'd0;
	case (precharges2)
		1'd1: begin
			bankmodel2_precharge <= ((dfi_p0_bank == 2'd2) | dfi_p0_address[10]);
		end
	endcase
// synthesis translate_off
	dummy_d_9 <= dummy_s;
// synthesis translate_on
end
assign writes2 = dfiphasemodel_write;

// synthesis translate_off
reg dummy_d_10;
// synthesis translate_on
always @(*) begin
	bank_write2 <= 1'd0;
	bank_write_col2 <= 9'd0;
	case (writes2)
		1'd1: begin
			bank_write2 <= (dfi_p0_bank == 2'd2);
			bank_write_col2 <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_10 <= dummy_s;
// synthesis translate_on
end
assign bankmodel2_write_data = {dfi_p0_wrdata};
assign bankmodel2_write_mask = {dfi_p0_wrdata_mask};
assign bankmodel2_write = bank_write2;
assign bankmodel2_write_col = bank_write_col2;
assign reads2 = dfiphasemodel_read;

// synthesis translate_off
reg dummy_d_11;
// synthesis translate_on
always @(*) begin
	bankmodel2_read <= 1'd0;
	bankmodel2_read_col <= 9'd0;
	case (reads2)
		1'd1: begin
			bankmodel2_read <= (dfi_p0_bank == 2'd2);
			bankmodel2_read_col <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_11 <= dummy_s;
// synthesis translate_on
end
assign activates3 = dfiphasemodel_activate;

// synthesis translate_off
reg dummy_d_12;
// synthesis translate_on
always @(*) begin
	bankmodel3_activate <= 1'd0;
	bankmodel3_activate_row <= 13'd0;
	case (activates3)
		1'd1: begin
			bankmodel3_activate <= (dfi_p0_bank == 2'd3);
			bankmodel3_activate_row <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_12 <= dummy_s;
// synthesis translate_on
end
assign precharges3 = dfiphasemodel_precharge;

// synthesis translate_off
reg dummy_d_13;
// synthesis translate_on
always @(*) begin
	bankmodel3_precharge <= 1'd0;
	case (precharges3)
		1'd1: begin
			bankmodel3_precharge <= ((dfi_p0_bank == 2'd3) | dfi_p0_address[10]);
		end
	endcase
// synthesis translate_off
	dummy_d_13 <= dummy_s;
// synthesis translate_on
end
assign writes3 = dfiphasemodel_write;

// synthesis translate_off
reg dummy_d_14;
// synthesis translate_on
always @(*) begin
	bank_write3 <= 1'd0;
	bank_write_col3 <= 9'd0;
	case (writes3)
		1'd1: begin
			bank_write3 <= (dfi_p0_bank == 2'd3);
			bank_write_col3 <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_14 <= dummy_s;
// synthesis translate_on
end
assign bankmodel3_write_data = {dfi_p0_wrdata};
assign bankmodel3_write_mask = {dfi_p0_wrdata_mask};
assign bankmodel3_write = bank_write3;
assign bankmodel3_write_col = bank_write_col3;
assign reads3 = dfiphasemodel_read;

// synthesis translate_off
reg dummy_d_15;
// synthesis translate_on
always @(*) begin
	bankmodel3_read <= 1'd0;
	bankmodel3_read_col <= 9'd0;
	case (reads3)
		1'd1: begin
			bankmodel3_read <= (dfi_p0_bank == 2'd3);
			bankmodel3_read_col <= dfi_p0_address;
		end
	endcase
// synthesis translate_off
	dummy_d_15 <= dummy_s;
// synthesis translate_on
end
assign banks_read = (((bankmodel0_read | bankmodel1_read) | bankmodel2_read) | bankmodel3_read);
assign banks_read_data = (((bankmodel0_read_data | bankmodel1_read_data) | bankmodel2_read_data) | bankmodel3_read_data);
assign {dfi_p0_rddata_valid} = new_banks_read3;
assign {dfi_p0_rddata} = new_banks_read_data3;

// synthesis translate_off
reg dummy_d_16;
// synthesis translate_on
always @(*) begin
	dfiphasemodel_activate <= 1'd0;
	dfiphasemodel_precharge <= 1'd0;
	if ((((~dfi_p0_cs_n) & (~dfi_p0_ras_n)) & dfi_p0_cas_n)) begin
		dfiphasemodel_activate <= dfi_p0_we_n;
		dfiphasemodel_precharge <= (~dfi_p0_we_n);
	end
// synthesis translate_off
	dummy_d_16 <= dummy_s;
// synthesis translate_on
end

// synthesis translate_off
reg dummy_d_17;
// synthesis translate_on
always @(*) begin
	dfiphasemodel_write <= 1'd0;
	dfiphasemodel_read <= 1'd0;
	if ((((~dfi_p0_cs_n) & dfi_p0_ras_n) & (~dfi_p0_cas_n))) begin
		dfiphasemodel_write <= (~dfi_p0_we_n);
		dfiphasemodel_read <= dfi_p0_we_n;
	end
// synthesis translate_off
	dummy_d_17 <= dummy_s;
// synthesis translate_on
end
assign bankmodel0_wraddr = slice_proxy0[22:0];
assign bankmodel0_rdaddr = slice_proxy1[22:0];

// synthesis translate_off
reg dummy_d_18;
// synthesis translate_on
always @(*) begin
	bankmodel0_read_data <= 128'd0;
	bankmodel0_write_port_adr <= 22'd0;
	bankmodel0_write_port_we <= 16'd0;
	bankmodel0_write_port_dat_w <= 128'd0;
	bankmodel0_read_port_adr <= 22'd0;
	if (bankmodel0_active) begin
		bankmodel0_write_port_adr <= bankmodel0_wraddr;
		bankmodel0_write_port_dat_w <= bankmodel0_write_data;
		if (4'd8) begin
			bankmodel0_write_port_we <= ({16{bankmodel0_write}} & (~bankmodel0_write_mask));
		end else begin
			bankmodel0_write_port_we <= bankmodel0_write;
		end
		if (bankmodel0_read) begin
			bankmodel0_read_port_adr <= bankmodel0_rdaddr;
			bankmodel0_read_data <= bankmodel0_read_port_dat_r;
		end
	end
// synthesis translate_off
	dummy_d_18 <= dummy_s;
// synthesis translate_on
end
assign bankmodel1_wraddr = slice_proxy2[22:0];
assign bankmodel1_rdaddr = slice_proxy3[22:0];

// synthesis translate_off
reg dummy_d_19;
// synthesis translate_on
always @(*) begin
	bankmodel1_read_data <= 128'd0;
	bankmodel1_write_port_adr <= 22'd0;
	bankmodel1_write_port_we <= 16'd0;
	bankmodel1_write_port_dat_w <= 128'd0;
	bankmodel1_read_port_adr <= 22'd0;
	if (bankmodel1_active) begin
		bankmodel1_write_port_adr <= bankmodel1_wraddr;
		bankmodel1_write_port_dat_w <= bankmodel1_write_data;
		if (4'd8) begin
			bankmodel1_write_port_we <= ({16{bankmodel1_write}} & (~bankmodel1_write_mask));
		end else begin
			bankmodel1_write_port_we <= bankmodel1_write;
		end
		if (bankmodel1_read) begin
			bankmodel1_read_port_adr <= bankmodel1_rdaddr;
			bankmodel1_read_data <= bankmodel1_read_port_dat_r;
		end
	end
// synthesis translate_off
	dummy_d_19 <= dummy_s;
// synthesis translate_on
end
assign bankmodel2_wraddr = slice_proxy4[22:0];
assign bankmodel2_rdaddr = slice_proxy5[22:0];

// synthesis translate_off
reg dummy_d_20;
// synthesis translate_on
always @(*) begin
	bankmodel2_read_data <= 128'd0;
	bankmodel2_write_port_adr <= 22'd0;
	bankmodel2_write_port_we <= 16'd0;
	bankmodel2_write_port_dat_w <= 128'd0;
	bankmodel2_read_port_adr <= 22'd0;
	if (bankmodel2_active) begin
		bankmodel2_write_port_adr <= bankmodel2_wraddr;
		bankmodel2_write_port_dat_w <= bankmodel2_write_data;
		if (4'd8) begin
			bankmodel2_write_port_we <= ({16{bankmodel2_write}} & (~bankmodel2_write_mask));
		end else begin
			bankmodel2_write_port_we <= bankmodel2_write;
		end
		if (bankmodel2_read) begin
			bankmodel2_read_port_adr <= bankmodel2_rdaddr;
			bankmodel2_read_data <= bankmodel2_read_port_dat_r;
		end
	end
// synthesis translate_off
	dummy_d_20 <= dummy_s;
// synthesis translate_on
end
assign bankmodel3_wraddr = slice_proxy6[22:0];
assign bankmodel3_rdaddr = slice_proxy7[22:0];

// synthesis translate_off
reg dummy_d_21;
// synthesis translate_on
always @(*) begin
	bankmodel3_read_data <= 128'd0;
	bankmodel3_write_port_adr <= 22'd0;
	bankmodel3_write_port_we <= 16'd0;
	bankmodel3_write_port_dat_w <= 128'd0;
	bankmodel3_read_port_adr <= 22'd0;
	if (bankmodel3_active) begin
		bankmodel3_write_port_adr <= bankmodel3_wraddr;
		bankmodel3_write_port_dat_w <= bankmodel3_write_data;
		if (4'd8) begin
			bankmodel3_write_port_we <= ({16{bankmodel3_write}} & (~bankmodel3_write_mask));
		end else begin
			bankmodel3_write_port_we <= bankmodel3_write;
		end
		if (bankmodel3_read) begin
			bankmodel3_read_port_adr <= bankmodel3_rdaddr;
			bankmodel3_read_data <= bankmodel3_read_port_dat_r;
		end
	end
// synthesis translate_off
	dummy_d_21 <= dummy_s;
// synthesis translate_on
end
assign slice_proxy0 = ((bankmodel0_row * 10'd512) | bankmodel0_write_col);
assign slice_proxy1 = ((bankmodel0_row * 10'd512) | bankmodel0_read_col);
assign slice_proxy2 = ((bankmodel1_row * 10'd512) | bankmodel1_write_col);
assign slice_proxy3 = ((bankmodel1_row * 10'd512) | bankmodel1_read_col);
assign slice_proxy4 = ((bankmodel2_row * 10'd512) | bankmodel2_write_col);
assign slice_proxy5 = ((bankmodel2_row * 10'd512) | bankmodel2_read_col);
assign slice_proxy6 = ((bankmodel3_row * 10'd512) | bankmodel3_write_col);
assign slice_proxy7 = ((bankmodel3_row * 10'd512) | bankmodel3_read_col);

always @(posedge sys_clk) begin
	new_banks_read0 <= banks_read;
	new_banks_read_data0 <= banks_read_data;
	new_banks_read1 <= new_banks_read0;
	new_banks_read_data1 <= new_banks_read_data0;
	new_banks_read2 <= new_banks_read1;
	new_banks_read_data2 <= new_banks_read_data1;
	new_banks_read3 <= new_banks_read2;
	new_banks_read_data3 <= new_banks_read_data2;
	if (bankmodel0_precharge) begin
		bankmodel0_active <= 1'd0;
	end else begin
		if (bankmodel0_activate) begin
			bankmodel0_active <= 1'd1;
			bankmodel0_row <= bankmodel0_activate_row;
		end
	end
	if (bankmodel1_precharge) begin
		bankmodel1_active <= 1'd0;
	end else begin
		if (bankmodel1_activate) begin
			bankmodel1_active <= 1'd1;
			bankmodel1_row <= bankmodel1_activate_row;
		end
	end
	if (bankmodel2_precharge) begin
		bankmodel2_active <= 1'd0;
	end else begin
		if (bankmodel2_activate) begin
			bankmodel2_active <= 1'd1;
			bankmodel2_row <= bankmodel2_activate_row;
		end
	end
	if (bankmodel3_precharge) begin
		bankmodel3_active <= 1'd0;
	end else begin
		if (bankmodel3_activate) begin
			bankmodel3_active <= 1'd1;
			bankmodel3_row <= bankmodel3_activate_row;
		end
	end
	if (sys_rst) begin
		bankmodel0_active <= 1'd0;
		bankmodel0_row <= 13'd0;
		bankmodel1_active <= 1'd0;
		bankmodel1_row <= 13'd0;
		bankmodel2_active <= 1'd0;
		bankmodel2_row <= 13'd0;
		bankmodel3_active <= 1'd0;
		bankmodel3_row <= 13'd0;
		new_banks_read0 <= 1'd0;
		new_banks_read_data0 <= 128'd0;
		new_banks_read1 <= 1'd0;
		new_banks_read_data1 <= 128'd0;
		new_banks_read2 <= 1'd0;
		new_banks_read_data2 <= 128'd0;
		new_banks_read3 <= 1'd0;
		new_banks_read_data3 <= 128'd0;
	end
end

reg [127:0] mem[0:4194303];
reg [21:0] memadr;
always @(posedge sys_clk) begin : mem_write_block
	integer we_index;
	for (we_index = 0; we_index < 16; we_index = we_index + 1)
		if (bankmodel0_write_port_we[we_index])
			mem[bankmodel0_write_port_adr][we_index * 8 +: 8] <= bankmodel0_write_port_dat_w[we_index * 8 +: 8];
	memadr <= bankmodel0_write_port_adr;
end

always @(posedge sys_clk) begin : mem_write_block_1
end

assign bankmodel0_write_port_dat_r = mem[memadr];
assign bankmodel0_read_port_dat_r = mem[bankmodel0_read_port_adr];

initial begin
	$readmemh("mem.init", mem);
end

reg [127:0] mem_1[0:4194303];
reg [21:0] memadr_1;
always @(posedge sys_clk) begin : mem_write_block_2
	integer we_index_1;
	for (we_index_1 = 0; we_index_1 < 16; we_index_1 = we_index_1 + 1)
		if (bankmodel1_write_port_we[we_index_1])
			mem_1[bankmodel1_write_port_adr][we_index_1 * 8 +: 8] <= bankmodel1_write_port_dat_w[we_index_1 * 8 +: 8];
	memadr_1 <= bankmodel1_write_port_adr;
end

always @(posedge sys_clk) begin : mem_write_block_3
end

assign bankmodel1_write_port_dat_r = mem_1[memadr_1];
assign bankmodel1_read_port_dat_r = mem_1[bankmodel1_read_port_adr];

initial begin
	$readmemh("mem_1.init", mem_1);
end

reg [127:0] mem_2[0:4194303];
reg [21:0] memadr_2;
always @(posedge sys_clk) begin : mem_write_block_4
	integer we_index_2;
	for (we_index_2 = 0; we_index_2 < 16; we_index_2 = we_index_2 + 1)
		if (bankmodel2_write_port_we[we_index_2])
			mem_2[bankmodel2_write_port_adr][we_index_2 * 8 +: 8] <= bankmodel2_write_port_dat_w[we_index_2 * 8 +: 8];
	memadr_2 <= bankmodel2_write_port_adr;
end

always @(posedge sys_clk) begin : mem_write_block_5
end

assign bankmodel2_write_port_dat_r = mem_2[memadr_2];
assign bankmodel2_read_port_dat_r = mem_2[bankmodel2_read_port_adr];

initial begin
	$readmemh("mem_2.init", mem_2);
end

reg [127:0] mem_3[0:4194303];
reg [21:0] memadr_3;
always @(posedge sys_clk) begin : mem_write_block_6
	integer we_index_3;
	for (we_index_3 = 0; we_index_3 < 16; we_index_3 = we_index_3 + 1)
		if (bankmodel3_write_port_we[we_index_3])
			mem_3[bankmodel3_write_port_adr][we_index_3 * 8 +: 8] <= bankmodel3_write_port_dat_w[we_index_3 * 8 +: 8];
	memadr_3 <= bankmodel3_write_port_adr;
end

always @(posedge sys_clk) begin : mem_write_block_7
end

assign bankmodel3_write_port_dat_r = mem_3[memadr_3];
assign bankmodel3_read_port_dat_r = mem_3[bankmodel3_read_port_adr];

initial begin
	$readmemh("mem_3.init", mem_3);
end

endmodule
