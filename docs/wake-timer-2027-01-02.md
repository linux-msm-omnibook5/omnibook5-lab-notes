# Waking at a set time: HP's firmware can do it, January 2, 2027

Linux cannot wake this laptop at a set time. This note finds out how Windows can, from HP's ACPI tables, Windows' drivers, Qualcomm's
Linux sources and the firmware of the SoCCP, the small controller that runs charging. Read only. **Nothing here has been tried.**

**Result:** the firmware has the whole feature, over a channel that Linux already uses. A small driver change is missing. No
device-tree change is needed for it.

## A mistake in the older notes

On `-20` to `-26` the firmware answered request `0x65` with `0xffffffff`, and the notes called that "not supported". It is the
ACPI value for "no timer is set", and the firmware returns it on purpose when none runs. So it answered correctly all along.

What it does not answer is `0x68`, "what time is it". Qualcomm's driver (`rtc-qcom-glink`) asks that first and gives up. HP's
firmware knows `0x60` to `0x65` only. An owner of an ASUS Zenbook A16 reports the same failure on the list.

## The requests

Windows' clock device is `\_SB.PRTC`, an ACPI time and alarm device with two timers: 0 counts on the charger, 1 on battery. The
firmware offers the same six functions in three ways:

| ACPI | Register (HP's tables and Qualcomm's `pmic_gio_regs.h` agree) | Message to owner `0x8010` | Payload |
| --- | --- | --- | --- |
| `_GWS`, status | `0x30210` | `0x60` | timer |
| `_CWS`, clear status | `0x30218` | `0x61` | timer |
| `_STP`, policy | `0x3021c`, `0x30220` | `0x62` | timer, value |
| `_STV`, set the timer | `0x30224`, `0x30228` | `0x63` | timer, seconds from now |
| `_TIP`, read the policy | as `_STP` | `0x64` | timer |
| `_TIV`, seconds left | as `_STV` | `0x65` | timer |

- `0xffffffff` switches a timer off.
- **Never set 0.** It does not mean "now": it puts the firmware into a mode in which a timer can no longer be cleared.
- Status: bit 0, the timer has run out; bit 1, it woke the system.

**When a timer runs out while a system is running**, the firmware sends a notification to owner `0x8010`: type 2, message `0x6a`, with
the number of the timer. It does so on either power source. It sends nothing if the newer alert interface is switched on; no Linux
driver switches that on.

With the laptop off, the firmware looks at the power source and the policy and may switch the laptop on.

## Does the message wake a sleeping Linux?

Probably, not shown. Qualcomm's commit `149aaa808ae8` says that messages on this channel arrive during suspend, and it lets those of the
USB-C service end a sleep. It is in our kernels since `-34`. The sleeps of November and December in which the charger was plugged in
and nothing happened were on older kernels, so they say nothing.

**This part can be tested now, without new code:** on `-40` or `-41`, close the lid on battery, wait a minute, plug the charger in.
If the laptop wakes by itself, the path works.

## What Linux does now

`backports/0199` teaches `rtc-qcom-glink` to work without the clock: if `0x68` is not answered and `0x65` is, it offers an alarm only.

- **Time:** from the system clock, as two mainline drivers for alarm-only hardware do (`rtc-fsl-ftm-alarm`, `rtc-meson-vrtc`).
- **Alarm:** timer 0 through `0x63`, in seconds from now, never 0; `0xffffffff` clears it; `0x65` reads it back.
- **Running out:** `0x6a` ends the sleep at once, as the USB-C service does, and then reports the alarm.
- **Switched off:** an alarm stays set, as on a PC. Whether it then starts the laptop is not known.
- It is a second clock (`rtc1`). The PMK8850 stays `rtc0` and keeps the time.

Then `rtcwake`, systemd timers with `WakeSystem=` and the sleep tests work without a key press.

**To test without a new kernel:** the stick has the driver as a module for `-41`. `sudo bash ~/test-wake-timer.sh` first lets an alarm
go off while awake, then sleeps for a minute; `test-wake-timer.sh 30` measures the power of a 30 minute sleep that ends by itself.
