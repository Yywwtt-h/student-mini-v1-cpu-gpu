// Minimal combinational harness for the P3 fast-numeric modules.
module fast_numeric_tb (
  input  logic [31:0] value_q5_i,
  input  logic [31:0] scale_q5_i,
  output logic signed [15:0] q5_o,
  output logic q5_valid_o,
  input  logic [47:0] value_q22_i,
  input  logic [31:0] scale_q22_i,
  output logic signed [7:0] q22_o,
  output logic q22_invalid_o
);
  int32_scale_to_q5_11 u_q5 (
    .value_i(value_q5_i), .scale_i(scale_q5_i),
    .q5_11_o(q5_o), .scale_valid_o(q5_valid_o)
  );
  q22_requantize_int8 u_q22 (
    .value_q22_i(value_q22_i), .scale_i(scale_q22_i),
    .value_i8_o(q22_o), .invalid_scale_o(q22_invalid_o)
  );
endmodule
