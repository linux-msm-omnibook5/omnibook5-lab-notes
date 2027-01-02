# What others have found for our open items, January 2, 2027

Searched: the kernel lists (through the mirror ratatoskr.run), Qualcomm's repositories and pull requests, and the projects for other
Snapdragon X2 laptops. Read only. **Nothing here has been tried on this laptop yet.**

## Solved elsewhere

| Item | What exists | For us |
| --- | --- | --- |
| Video: the firmware says "core 1 is not supported" (`0179`) | The laptop makers' firmware (`video-firmware.3.6-aeb98f00`) reads two fuse bits the wrong way round on Mahua. Qualcomm's `vfw-3.6:rel0048` (October 2026) has them right. It is in Qualcomm's own Windows graphics driver v2026.10.1, signed for production, SHA-256 `f6f275d4…`. Reported to work on a Surface Laptop 8 with our fuse value `0x88000800`, and shipped by Omarchy for the HP OmniBook Ultra 14 with Mahua ([report](https://github.com/omacom/omarchy-pkgs/pull/5166), [HP](https://github.com/omacom/omarchy-pkgs/pull/7193)) | makes `0179` unnecessary. In `-42`, which works with both. Later also try without `0180` and `qcom-next/0018`: others encode with it on an unchanged driver |
| Wake-up by the charging controller | "pmic_glink: Report wakeup events on behalf of clients", version 4, December 2026: each client names the messages that may end a sleep | the right base for `0199` and for the low-battery warning. Its battery filter knows only the charger so far; the critical state is missing |
| Alarm in seconds from now, `0xffffffff` for none | Qualcomm's "rtc: qcom-glink: Fix timer alarm handling" ([pull request](https://github.com/qualcomm-linux/kernel/pull/1582)) does the same as `0199`, which confirms our reading. It still needs the clock request that HP's firmware does not answer | put `0199` on top of it |
| Clock and registers of the charging controller | Qualcomm's GIO series, version 7 of December 25, with a clock driver and a clean way to create its users | move `0164` to `0166` to it; `0200` then uses its way instead of its own |

Qualcomm's author writes there that the timer gives no interrupt when it runs out. HP's firmware has such a message on the older
channel (`0x6a`). `test-wake-timer.sh` decides.

## A good lead: the headset

The ASUS Ascent QN10 has the same headset chip. Its owner found that the SoundWire controller of a synced pair **never switches its
register bank**, as the switch is sent to the peripherals only
([patch](https://github.com/rcarback/QN10/blob/HEAD/patches/0006-soundwire-qcom-Copy-DPn-banks-when-the-master-does-not-switch.patch)).
Our kernel sends it the same way. Then a port is not started at the common moment of the switch, but whenever its registers
happen to be written. That would fit both faults: sides by chance, and recordings that fail. **A guess**, and there the fault
looks different: all recordings fail from some moment on. To check: read `SWRM_MCP_STATUS` (offset `0x104c`, bit 0) of both
controllers around a switch.

Their second patch (no halved clock in bank 1) does not explain ours: bank 1's value made no difference
([January 1](headset-capture-port-2027-01-01.md)).

## Known to others, no answer

- **Wi-Fi after sleep:** the same chip fails on the QN10, whose owner reloads the driver around each sleep. Qualcomm has an open report for
  another board. No cause named.
- **USB-A repeater:** no driver or binding for the Diodes chip anywhere.
- **`rtc0` for the wrong clock:** nothing found; ours to send.
- **Boot logo on a device-tree boot:** nothing found. A series for a splash screen changes the same file (version 8, December), so
  `0201` will have to follow it.

## New risk

Other X2 laptops, a Mahua ThinkPad among them, sometimes lock up in deep idle states while awake. Omarchy allows `cluster_cl5`
only during sleep, and an open change does the same for `cpu_c4` ([report](https://github.com/omacom/omarchy-pkgs/pull/7528)). Not
seen here as such, but our tree has both states open at all times. Our kernel knows the property `system-state` for the first.
It may cost idle power, so measure it.

## Versions, the same day

| Part | Ours | Newest | Do |
| --- | --- | --- | --- |
| qcom-next | `67aa54e02ff6`, December 29 | the same | nothing |
| Linux | 7.4 | 7.4; 7.5-rc1 is not out | wait, then board v2 and EC v3 |
| linux-next | `next-20261229` | the same | nothing |
| **Mesa (freedreno, turnip)** | `cec59b29`, September 30 | `0a72b89a`, January 2; release 26.3.3 | **updated to main with `-42`.** Since ours: the A8xx cache layout for the X2-85 reworked, two hardware quirks handled, fixes for depth (LRZ), fences and a use after free. 26.3.3 still describes this GPU as our old one does |
| GPU firmware `gen80100` | February 2026 | the same | nothing |
| **Wi-Fi board data** | HP's file of February 2026, private container | linux-firmware has an entry for this laptop (`103c:8ef3`), last update November 30; it differs from HP's | **try it.** Then no private file is needed |
| Wi-Fi firmware QCC2072 | `WLAN.COL.1.0.c2-00277` | the same file | nothing |
| HP's DSP, Bluetooth and audio files | driver pack `4500.X6` | Windows here has nothing newer, BIOS F.06 | nothing |
| NPU library `fastrpc`, `llama.cpp` | December 25 | small changes since | with the next kit |
| `adrenotop` | December 26 | December 29, text only | nothing |

New patches worth taking into `-42`: pmic_glink wake-up v4, GIO v7, soundwire-qcom (interrupts at removal, status work; January 1), iris
error recovery (January 1), current limits for the X2-85 (CLX; was closed unmerged for 7.3, check again). TPM v6 has all its reviews
([list](https://ratatoskr.run/linux-integrity/2026/12/18207426/t)), so it should land soon. No new replies to our board and EC patches.
