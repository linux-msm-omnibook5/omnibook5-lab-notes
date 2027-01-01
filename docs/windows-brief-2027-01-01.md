# Brief for the Windows side: headset, USB-A, idle and sleep power, January 1, 2027

What Linux could find out on `-40`, and what only HP's drivers, tables or Windows itself can answer. Read first:
[headset](headset-capture-port-2027-01-01.md), [power](power-idle-2027-01-01.md),
[results of `-40`](runbook-results-40-2027-01-01.md).

**Logs:** `glymur-logs/k40-analysis-2027-01-01.tar.xz` on the boot stick. Private: do not publish it.

| Folder | Contents |
| --- | --- |
| `audio/` | traces, register comparisons and the result of every headset test |
| `power/` | the idle measurement; clocks, domains, supplies and bandwidth votes with the screen off |
| `usb-sleep/` | the test with sleeping USB controllers |
| `sleep/` | kernel log around today's sleeps, older sleep measurements |
| `system/` | running device tree (`running.dts`), pins, supplies, runtime power states, PCI, kernel log and configuration |
| `tools/` | the scripts behind it. Some write hardware registers: read before running |
| `src/` | the kernel files that were read, `67aa54e02ff6` without our patches |

## 1. Ready to build for `-41`: the USB-A repeater

`phy-nxp-ptn3222.c` writes no registers. It should write HP's eight values in `ptn3222_init()`, after the reset is released:

    01:02 03:80 04:10 05:20 06:40 07:01 0b:80 0f:00

- Tested by hand: 3 of 3 receivers, against 0 of 3 without. They were still in the chip 50 minutes later, without a sleep between.
- The values are HP's, so they belong in the device tree, not in the driver.
- How long the chip needs after its reset before it answers on I2C is not known. Check for errors and retry.
- Does a sleep reset the chip? `init` runs again after one only if the PHY is shut down. Test a receiver after a sleep.

## 2. How Windows starts a SoundWire port (most wanted)

One cause for two faults, both shown by restarting only the port during a running stream:

- **Recording:** the controller at `0x07630000` passes data only every second time its port 2 is enabled.
- **Playback:** left and right swap at random each time port 6 is enabled (port 1 of `0x06a80000`, `0x06a81224`).

1. **What does `QCASCD8480.sys` do around enabling a capture port,** in order? Anything Linux leaves out: a port or FIFO reset,
   a second enable, a wait for the frame, writes around `0x1224` to `0x13ff` (port 1 starts at `0x1224`, 0x100 per port).
2. Does it write `PCM_PORT_CTRL` (`0x1154` + 0x100 per port) for the 1-bit microphone port?
3. **Port 2's settings.** Ours: interval register 1, offset 1, word length 1, `hstop` 15, lane 1, channel mask 1. Compare with the
   ACDB's codec-peripheral data.
4. When does it write the codec's `HOST_CLK_DIV2_CTL` (`0xE0` bank 0, `0xF0` bank 1), and which value? Linux sets bank 1 only.
5. Does it read TX macro `0x06a90410` bit 2?
6. **Playback:** in which order are the ports of the two controllers enabled, and what ties them together (`MM_SYNC`, `SSP`)?

## 3. The jack while the codec sleeps

GPIO 193 stayed high, without an interrupt, through two plug cycles with the codec asleep.

1. GPIO 193 is an eGPIO and belongs to the audio subsystem when Linux runs (`remote-owned`). Does Windows take it back, and
   which driver handles its interrupt?
2. What does the codec need so that it drives that line while the bus is stopped?

## 4. Power while awake and idle

1. Do the USB controllers sleep in Windows when nothing is plugged in? Which states do HP's power tables have for `USB0`, `USB1`,
   `USB2` and the camera's controller, and what does each vote on CX, memory bandwidth and supplies?
2. Measure Windows' idle power with the same steps: screen at its darkest, screen off, Wi-Fi off.

Linux: letting the two USB-C controllers sleep saved nothing clear (1.92 to 1.82 W). The other two stayed awake and held CX up.

## 5. Power asleep

Linux on `-40`: about 0.42 W with Wi-Fi on, the chip in its deepest state for 99.7 % of 56 minutes.

1. **Which supplies does HP turn off or to low power in standby?** From the power tables, for each LDO in
   `system/regulators.txt`. Ours stay in high-power mode.
2. Is the SSD's 3.3 V cut in standby? By which pin or supply?
3. Is Wi-Fi armed to wake the laptop in Windows' standby, or switched off?
4. `powercfg /sleepstudy`: a good night's top consumers, for comparison.

## 6. Smaller ones

- **EC:** one I2C transfer fails right after a wake (`gpi a00000: Error in Transaction`, `DMA txn failed:3`, bus `a84000`); the
  retry works. Does Windows wait after a wake before it talks to the EC?
- **`test-40.sh`:** its message counter must look for `glink-smem` in `/proc/interrupts`; now it always counts 0.
- **Not looked at today:** the TPM, the keyboard backlight's level, the power limits by case temperature, the speakers' tuning.
  Linux has nothing new to add to the notes on them.
