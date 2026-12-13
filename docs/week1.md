# Week 1 - 8-bit PWM Generator

## Objective

Design and implement an 8-bit configurable PWM
generator using Verilog HDL.

## What I Built

Implemented an 8-bit PWM generator using:

1. An 8-bit binary counter.
2. A digital comparator.
3. A synchronous active-low reset.

The duty cycle is controlled through the ui_in[7:0]
input bus.

The PWM output is available at uo_out[0].

## Pinout

| Signal | Description |
|---|---|
| ui_in[7:0] | Duty-cycle control |
| uo_out[0] | PWM output |
| clk | Clock input |
| rst_n | Active-low synchronous reset |
| ena | Enable indicator |
| uio_in[7:0] | Unused inputs |
| uio_out[7:0] | Unused outputs |
| uio_oe[7:0] | Bidirectional output enable |

## Verification

Cocotb was used to verify the PWM generator.

The testbench checks the following duty-cycle values:

| Duty Input | Expected HIGH Cycles |
|---:|---:|
| 0 | 0 |
| 1 | 1 |
| 32 | 32 |
| 64 | 64 |
| 128 | 128 |
| 192 | 192 |
| 255 | 255 |

Each test measures one complete PWM period of
256 clock cycles.

## Tools Used

- Verilog HDL
- Cocotb
- Icarus Verilog
- GitHub Actions
- Tiny Tapeout SKY130 template
- LibreLane

## What I Learned

- Implementing sequential logic using Verilog.
- Designing an 8-bit binary counter.
- Generating PWM using digital comparison.
- Understanding synchronous active-low reset.
- Functional verification using Cocotb.
- Using GitHub Actions for automated RTL testing
  and ASIC layout generation.
