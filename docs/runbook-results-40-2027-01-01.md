# Kernel `-40`: results, January 1, 2027

`7.4.0-glymur-40` with the device tree that describes the USB-A repeater, "Ubuntu on SSD", fallback `-39`. Runbook:
`docs/linux-runbook-2027-01-01.md` in the main repository. Steps 1 to 4 and 7 were run, and the scripts of step 5. Not
run: adrenotop during a sleep, its keys by hand, and step 6 (the upstream device tree without the clock options).

| Step | Result | In short |
| --- | --- | --- |
| `ssd` | PASS | the kernel sets 3 ms by itself (`10031003`); L1.2 entered 6 times in 25 s, 8 times after the sleep |
| `charger` | PASS | connected with the charger in, not connected without |
| `npu` | PASS | 441 of 441 operations right, the model answers; speed as on `-38` |
| `sleep` | PASS | 2 sleeps, none failed; Wi-Fi back |
| USB-A receiver | **PASS with HP's settings** | 0 of 3 with the chip's own settings, 3 of 3 with HP's; the stick still runs at 5000 Mb/s |
| headset, jack | as on `-39` | noticed at once only while the codec is kept awake |
| headset, stereo | **FAIL** | reversed in 3 of 4 streams |
| headset, recording | **FAIL** | every second recording is empty; the second channel is not the cause |
| adrenotop | PASS | 27 checks and the video unit's 12; the idle check could not tell |

## USB-A

Describing the PTN3222 at 0x6f in the device tree is not enough. Its driver bound and the reset pin was high, but the
receiver failed with -75 and -71. With the values HP's BIOS writes, the same receiver came up three times without an error:

    01:02 03:80 04:10 05:20 06:40 07:01 0b:80 0f:00

Before, the chip had `01:00 03:00 04:00 05:80 06:00 07:00 0b:00 0f:50`. So the driver has to write them. Which of the eight
matter was not tested. The test wrote them by hand, and a restart probably loses them.

## Headset

- **Jack:** with power saving on, plugging in and pulling out raised no interrupt until a control was read. With the codec and
  its controller kept awake, both were reported by themselves. That was still open on `-39`.
- **Recordings:** 24 in a row, strictly full, empty, full, empty, with one converter, with both, and with one again. Each empty
  one ends in an input/output error. **Found later the same day:** the SoundWire controller's capture port works only every
  second time it is enabled ([the analysis](headset-capture-port-2027-01-01.md)).
- **Stereo:** right-left, right-left, left-right, right-left. It does not alternate like the recordings.

## Also seen

- **The flood check in `test-40.sh` checks nothing.** It looks for `pmic_glink`, `glink-native` or `battmgr` in
  `/proc/interrupts`, but the lines are called `glink-smem`, so it always counts 0. Counted by hand over 10 s:
  31 on battery, 223 with the charger in. No flood.
- **The NPU probe's own verdict** is `FAILED` although each of its lines is right. The same on `-34`, `-37` and `-38`.
- **The GPU slept only about 18 % of the time,** also with the screen locked. The cause was the terminal's moving status line,
  not the kernel ([power](power-idle-2027-01-01.md)).
- The failed EC transfer (`GPI transfer failed: -5`) came at one of the two wake-ups, as known.

Logs: `/var/log/glymur/` (`test-40-*`, `usb-a-repeater-20270101T163348.txt`, `follow-up-20270101T163746.1Qvs4E`,
`adrenotop-20270101T*`), and in `glymur-logs-20270101T164938.tar.xz` on the stick.
