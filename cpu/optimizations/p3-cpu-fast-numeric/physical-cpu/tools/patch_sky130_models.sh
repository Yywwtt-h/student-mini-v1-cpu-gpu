#!/usr/bin/env bash
set -e
PDK=/home/ywt/cpu-resignoff/mini/pdk/skywater-pdk-libs-sky130_fd_sc_hd-main
OUT=/home/ywt/cpu-resignoff/mini/physical-cpu
rm -f "$OUT/cells_func.f"
while read -r cell; do
  file=$(find "$PDK/cells" -name "${cell}.v" | head -1)
  if [ -z "$file" ]; then
    echo "missing wrapper $cell" >&2
    continue
  fi
  # Point every drive-strength wrapper at the functional base model.
  sed -i -E 's/`include "(sky130_fd_sc_hd__[A-Za-z0-9_]+)\.v"/`include "\1.functional.v"/' "$file"
  echo "$file" >> "$OUT/cells_func.f"
done < "$OUT/cells_used.txt"

cat > "$PDK/cells/dfxtp/sky130_fd_sc_hd__dfxtp.functional.v" <<'EOF'
`ifndef SKY130_FD_SC_HD__DFXTP_FUNCTIONAL_V
`define SKY130_FD_SC_HD__DFXTP_FUNCTIONAL_V
`timescale 1ns / 1ps
`default_nettype none
module sky130_fd_sc_hd__dfxtp (output reg Q, input CLK, input D);
  always @(posedge CLK) Q <= D;
endmodule
`default_nettype wire
`endif
EOF

cat > "$PDK/cells/dfrtp/sky130_fd_sc_hd__dfrtp.functional.v" <<'EOF'
`ifndef SKY130_FD_SC_HD__DFRTP_FUNCTIONAL_V
`define SKY130_FD_SC_HD__DFRTP_FUNCTIONAL_V
`timescale 1ns / 1ps
`default_nettype none
module sky130_fd_sc_hd__dfrtp (output reg Q, input CLK, input D, input RESET_B);
  always @(posedge CLK or negedge RESET_B)
    if (!RESET_B) Q <= 1'b0; else Q <= D;
endmodule
`default_nettype wire
`endif
EOF

cat > "$PDK/cells/dfstp/sky130_fd_sc_hd__dfstp.functional.v" <<'EOF'
`ifndef SKY130_FD_SC_HD__DFSTP_FUNCTIONAL_V
`define SKY130_FD_SC_HD__DFSTP_FUNCTIONAL_V
`timescale 1ns / 1ps
`default_nettype none
module sky130_fd_sc_hd__dfstp (output reg Q, input CLK, input D, input SET_B);
  always @(posedge CLK or negedge SET_B)
    if (!SET_B) Q <= 1'b1; else Q <= D;
endmodule
`default_nettype wire
`endif
EOF

cat > "$PDK/cells/edfxtp/sky130_fd_sc_hd__edfxtp.functional.v" <<'EOF'
`ifndef SKY130_FD_SC_HD__EDFXTP_FUNCTIONAL_V
`define SKY130_FD_SC_HD__EDFXTP_FUNCTIONAL_V
`timescale 1ns / 1ps
`default_nettype none
module sky130_fd_sc_hd__edfxtp (output reg Q, input CLK, input D, input DE);
  always @(posedge CLK) if (DE) Q <= D;
endmodule
`default_nettype wire
`endif
EOF

cat > "$PDK/cells/mux2/sky130_fd_sc_hd__mux2.functional.v" <<'EOF'
`ifndef SKY130_FD_SC_HD__MUX2_FUNCTIONAL_V
`define SKY130_FD_SC_HD__MUX2_FUNCTIONAL_V
`timescale 1ns / 1ps
`default_nettype none
module sky130_fd_sc_hd__mux2 (output X, input A0, input A1, input S);
  assign X = S ? A1 : A0;
endmodule
`default_nettype wire
`endif
EOF

cat > "$PDK/cells/mux2i/sky130_fd_sc_hd__mux2i.functional.v" <<'EOF'
`ifndef SKY130_FD_SC_HD__MUX2I_FUNCTIONAL_V
`define SKY130_FD_SC_HD__MUX2I_FUNCTIONAL_V
`timescale 1ns / 1ps
`default_nettype none
module sky130_fd_sc_hd__mux2i (output Y, input A0, input A1, input S);
  assign Y = ~(S ? A1 : A0);
endmodule
`default_nettype wire
`endif
EOF

cat > "$PDK/cells/mux4/sky130_fd_sc_hd__mux4.functional.v" <<'EOF'
`ifndef SKY130_FD_SC_HD__MUX4_FUNCTIONAL_V
`define SKY130_FD_SC_HD__MUX4_FUNCTIONAL_V
`timescale 1ns / 1ps
`default_nettype none
module sky130_fd_sc_hd__mux4 (output X, input A0, input A1, input A2, input A3,
                              input S0, input S1);
  assign X = S1 ? (S0 ? A3 : A2) : (S0 ? A1 : A0);
endmodule
`default_nettype wire
`endif
EOF

wc -l "$OUT/cells_func.f"
