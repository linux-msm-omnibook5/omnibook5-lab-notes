# What uses the power when idle and asleep, January 1, 2027

Kernel `-40`, on battery, boot stick in. 40 s per step after 20 s of waiting. One run; the reading falls slowly,
so differences below about 0.1 W mean nothing.

## Awake and idle

| Step | Battery | Difference |
| --- | --- | --- |
| Screen on, brightness 20 of 2047, Wi-Fi and Bluetooth on | 3.19 W | |
| Brightness 1 | 3.14 W | nothing measurable |
| Screen off | 2.17 W | **1.0 W: the screen** |
| Bluetooth off too | 2.13 W | nothing measurable |
| Wi-Fi off too | 1.94 W | at most 0.2 W: Wi-Fi, and the wake-ups it causes |

**The rest, 1.9 W, is the largest part, and almost none of it is computing.** The chip's own counter (`soc`) says about
0.17 W, CPUs and GPU 0.03 W. GPU and audio DSP sleep practically all the time.

**What is still on with the screen off:**

- **All four USB controllers,** three of them with their USB-C or USB-A PHYs, also with nothing plugged in. `dwc3-qcom` forbids
  runtime sleep by default (`power/control` = `on`). The three large ones each vote CX to level 256, the highest vote there is,
  and up to 4.5 GB/s of memory bandwidth. So CX never drops while the laptop is awake.
- **Both PCI Express links.** SSD: 7.9 GB/s of bandwidth voted, CX at 128. They do enter L1.2.
- 13 LDOs, nearly all in high-power mode.
- About 360 interrupts a second with the radios off, 700 to 770 with them on.

**The USB controllers were the first suspect. Letting three of them sleep showed no clear saving.** Lid closed, awake, no stick:

| Step | Battery | USB controllers asleep |
| --- | --- | --- |
| Before | 1.92 W | none |
| `a600000` (USB-C) allowed to sleep | 1.93 W | 1 |
| `a800000` (USB-C) too | 1.82 W | 2 |
| `a200000` (camera) too | 2.07 W | 2: the camera's stayed awake |
| All back to `on` | 0.89 W | none |

- It is safe: no freeze, no error beyond the usual `HS-PHY not in L2`, and the camera was there afterwards. Whether a
  device plugged into a sleeping port wakes it was not tried.
- CX stayed at 256 throughout, because the camera's and the USB-A controller stayed awake. So the test does not show what
  happens when all four sleep.
- The last value is not explained: the lowest of the day, with everything switched on. One minute only; it has to be repeated.

**The counters:** `usb1` stood at 0 on battery and had collected 7.8 kJ while charging, so it is probably the charger
input. `wlan` still showed 1.0 W with Wi-Fi off, so it is not Wi-Fi.

**The GPU's "18 % asleep"** in this morning's results was caused by the terminal: its moving status line redraws several
times a second. With the terminal quiet the GPU sleeps practically always. Any program that animates something costs this.

## Asleep

| Sleep | Length | Deepest state | Battery |
| --- | --- | --- | --- |
| `-40`, January 1, Wi-Fi on, nothing plugged in | 55 min 43 s | 99.7 % | **about 0.42 W** |
| `-39`, December 27, the same | 11 h 16 min | 99.8 % | 0.41 W |
| Windows, a good night | | | 0.17 to 0.22 W |

The `-40` figure is worked out, not recorded: the battery passed 95 % five minutes before the sleep (56.0 Wh), and 55.45 Wh were
left after it. Uncertain by about 0.05 W. The lid ended the sleep. So `-40` does as well by itself as `-39` did with
the SSD's value set by hand.

The missing 0.2 W is not in the chip's sleep states. It must come from parts beside it. Candidates, **none measured**:

| Part | Why | How to tell |
| --- | --- | --- |
| Wi-Fi | stays on for wake on magic packet; on `-37` it cost 0.1 to 0.15 W more asleep | a sleep with it off |
| Supplies | the LDOs have no lower setting for sleep: Linux leaves the always-on ones in high-power mode | HP's power tables for standby |
| USB repeaters | the PTN3222 and two SMB2370 stay supplied | the same |
| SSD | has no supply of its own in our device tree, so it is never cut off | the same |

**Next:** the same sleep with Wi-Fi off, best over a night. The lid is needed: the clock has no alarm in Linux.
