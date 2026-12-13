# 8-bit PWM Generator

## Overview

This project implements an 8-bit configurable Pulse Width
Modulation (PWM) generator using Verilog HDL.

The duty cycle is controlled through an 8-bit input bus.

## Features

- 8-bit programmable duty cycle.
- 256 clock-cycle PWM period.
- Synchronous active-low reset.
- Single PWM output.
- Synthesizable Verilog RTL.

## How it works

The design consists of an 8-bit binary counter and a
digital comparator.

The counter increments on every rising edge of the clock.

The comparator continuously compares the counter value
with the 8-bit duty-cycle input.

When the counter is less than the duty-cycle input,
the PWM output becomes HIGH.

Otherwise, the PWM output becomes LOW.

The counter automatically rolls over after 255,
producing a continuous PWM waveform.

The PWM frequency is:

f_PWM = f_CLK / 256

## How to test

The design is verified using Cocotb and Icarus Verilog.

The testbench checks the following duty-cycle values:

| Input | Expected HIGH cycles |
|---:|---:|
| 0 | 0 |
| 1 | 1 |
| 32 | 32 |
| 64 | 64 |
| 128 | 128 |
| 192 | 192 |
| 255 | 255 |

Each test measures one complete PWM period of 256
clock cycles.

## External hardware

No external hardware is required for RTL simulation.

The PWM output is available at uo_out[0].
