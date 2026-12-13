/*
 * Project: 8-bit PWM Generator
 * Author: Sudarsanam R
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none

module tt_um_sudarsanamr_pwm (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,

    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,

    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

    // 8-bit PWM counter
    reg [7:0] counter;

    // Synchronous active-low reset
    always @(posedge clk) begin
        if (!rst_n)
            counter <= 8'd0;
        else
            counter <= counter + 1'b1;
    end

    // PWM generation
    assign uo_out[0] = (counter < ui_in);

    // Unused output pins
    assign uo_out[7:1] = 7'b0;

    // Bidirectional pins unused
    assign uio_out = 8'b0;
    assign uio_oe  = 8'b0;

    // Unused inputs
    wire _unused = &{ena, uio_in, 1'b0};

endmodule

`default_nettype wire
