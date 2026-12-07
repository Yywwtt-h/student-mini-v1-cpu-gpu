// SPDX-License-Identifier: Apache-2.0
// Convert signed Q10.22 to INT8 using a positive normal FP32 divisor.
// Division is RNE ties-to-even, followed by signed INT8 saturation.
//
// P3 fast-numeric cut: the B0 implementation used an 81-bit general divide for
// observably 8-bit results.  Saturation is decided first, then the remaining
// quotient (<128) is found with the same radix-16 digit search used by the
// pipeline implementation.  The result is bit-identical to the B0 module, but
// the wide variable divider is replaced by 24 comparator/multiplier legs.
module q22_requantize_int8 (
  input  logic signed [47:0] value_q22_i,
  input  logic        [31:0] scale_i,
  output logic signed  [7:0] value_i8_o,
  output logic               invalid_scale_o
);
  logic [7:0] exponent;
  logic [23:0] significand;
  logic [47:0] magnitude;
  logic [64:0] numerator;
  logic [31:0] numerator32;
  logic [31:0] positive_cap, negative_cap;
  logic [31:0] high_product [0:7];
  logic [31:0] low_product [0:15];
  logic [31:0] quotient_product;
  logic [32:0] remainder;
  logic [7:0] quotient;
  logic [3:0] high_digit, low_digit;
  logic round_increment;
  logic [8:0] rounded;
  integer shift, high_index, low_index;

  always_comb begin
    exponent = scale_i[30:23];
    significand = {1'b1, scale_i[22:0]};
    invalid_scale_o = scale_i[31] || exponent == 0 || exponent == 8'hff ||
                      (scale_i < 32'h37800000) || (scale_i > 32'h47800000);
    magnitude = value_q22_i[47] ? (~value_q22_i + 1'b1) : value_q22_i;
    shift = 128 - {24'd0, exponent};
    numerator = '0;
    if (shift >= 0) numerator = {17'd0, magnitude} << shift;
    else numerator = {17'd0, magnitude} >> (-shift);

    positive_cap = significand * 8'd127;
    negative_cap = significand * 9'd128;
    numerator32 = '0;
    high_digit = '0;
    low_digit = '0;
    for (high_index = 0; high_index < 8; high_index = high_index + 1)
      high_product[high_index] = '0;
    for (low_index = 0; low_index < 16; low_index = low_index + 1)
      low_product[low_index] = '0;
    quotient = '0;
    quotient_product = '0;
    remainder = '0;
    round_increment = 1'b0;
    rounded = '0;
    value_i8_o = '0;

    if (!invalid_scale_o) begin
      if (value_q22_i == 0) begin
        value_i8_o = '0;
      end else if ((!value_q22_i[47] && numerator >= {33'd0, positive_cap}) ||
                   ( value_q22_i[47] && numerator >= {33'd0, negative_cap})) begin
        value_i8_o = value_q22_i[47] ? -8'sd128 : 8'sd127;
      end else begin
        // numerator < 128*significand < 2^31, so the visible quotient fits in
        // 32 bits and the radix-16 search only needs 32-bit products.
        numerator32 = numerator[31:0];
        high_digit = 4'd0;
        for (high_index = 0; high_index < 8; high_index = high_index + 1) begin
          high_product[high_index] = significand * 32'(high_index << 4);
          if (numerator32 >= high_product[high_index])
            high_digit = 4'(high_index);
        end
        low_digit = 4'd0;
        for (low_index = 0; low_index < 16; low_index = low_index + 1) begin
          low_product[low_index] = significand *
            (32'({high_digit, 4'd0}) + 32'(low_index));
          if (numerator32 >= low_product[low_index])
            low_digit = 4'(low_index);
        end
        quotient = {high_digit, low_digit};
        quotient_product = significand * {24'd0, quotient};
        remainder = {1'b0, numerator32} - {1'b0, quotient_product};
        round_increment = ((remainder << 1) > {9'd0, significand}) ||
          (((remainder << 1) == {9'd0, significand}) && quotient[0]);
        rounded = {1'b0, quotient} + {8'd0, round_increment};
        if (!value_q22_i[47]) begin
          if (rounded > 9'd127) value_i8_o = 8'sd127;
          else value_i8_o = $signed(rounded[7:0]);
        end else begin
          if (rounded >= 9'd128) value_i8_o = -8'sd128;
          else value_i8_o = -$signed(rounded[7:0]);
        end
      end
    end
  end
endmodule
