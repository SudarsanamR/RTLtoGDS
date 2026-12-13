import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


async def reset_dut(dut):

    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0

    dut.rst_n.value = 0

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst_n.value = 1

    await RisingEdge(dut.clk)


async def measure_pwm(dut, duty):

    dut.ui_in.value = duty

    high_count = 0

    # Measure one complete PWM period
    for _ in range(256):

        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

        if int(dut.uo_out.value) & 1:
            high_count += 1

    return high_count


@cocotb.test()
async def test_pwm_generator(dut):

    clock = Clock(dut.clk, 100, unit="us")
    cocotb.start_soon(clock.start())

    await reset_dut(dut)

    # Test different duty cycles
    test_values = [0, 1, 32, 64, 128, 192, 255]

    for duty in test_values:

        high_count = await measure_pwm(dut, duty)

        dut._log.info(
            f"Duty = {duty}/256, "
            f"Expected HIGH cycles = {duty}, "
            f"Actual HIGH cycles = {high_count}"
        )

        assert high_count == duty, (
            f"PWM failure for duty={duty}: "
            f"expected {duty}, got {high_count}"
        )

    dut._log.info("All PWM tests passed!")
