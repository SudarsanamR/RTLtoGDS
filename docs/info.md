# 8-bit PWM Generator

## Overview

This project implements an 8-bit configurable Pulse Width
Modulation (PWM) generator using Verilog HDL.

The design generates a PWM waveform with a programmable
duty cycle controlled through an 8-bit input bus.

## Features

- 8-bit duty-cycle control.
- 256 clock-cycle PWM period.
- 8-bit binary counter.
- Synchronous active-low reset.
- Single PWM output.
- Synthesizable Verilog RTL.

## Working Principle

An 8-bit counter continuously increments on every
rising edge of the input clock.

The counter value is compared with the duty-cycle
input.

If the counter is less than the duty-cycle input,
the PWM output is HIGH.

Otherwise, the PWM output is LOW.

## PWM Frequency

f_PWM = f_CLK / 256

## Pin Configuration

| Pin | Function |
|---|---|
| ui_in[7:0] | Duty-cycle input |
| uo_out[0] | PWM output |
| clk | Clock |
| rst_n | Active-low synchronous reset |<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

Explain how your project works

## How to test

Explain how to use your project

## External hardware

List external hardware used in your project (e.g. PMOD, LED display, etc), if any
