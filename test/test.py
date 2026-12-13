import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


@cocotb.test()
async def test_pwm_generator(dut):

    # 10 MHz clock
    clock = Clock(dut.clk, 100, unit="ns")
    cocotb.start_soon(clock.start())

    # Initialize inputs
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    # Apply synchronous reset
    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    # Test different duty-cycle settings
    test_values = [0, 1, 32, 64, 128, 192, 255]

    for duty in test_values:

        dut.ui_in.value = duty

        high_count = 0

        # Measure one complete PWM period
        for _ in range(256):

            await RisingEdge(dut.clk)
            await Timer(1, unit="ns")

            if int(dut.uo_out.value) & 1:
                high_count += 1

        dut._log.info(
            f"Duty: {duty}, HIGH cycles: {high_count}"
        )

        assert high_count == duty, (
            f"Failed: duty={duty}, "
            f"expected={duty}, actual={high_count}"
        )

    dut._log.info("All PWM tests passed!")
