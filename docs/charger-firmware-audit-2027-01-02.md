# The charging controller's firmware, function by function, January 2, 2027

The wake timer ([note](wake-timer-2027-01-02.md)) had been overlooked for weeks. So the whole firmware of that controller (the SoCCP,
a RISC-V core; HP's file, SHA-256 `b88f4f64…`) was compared with HP's ACPI tables, Windows' driver `qcpmicglink8480.sys` and Linux.
Read only. What follows from it is **not tried on the laptop yet** unless it says so.

It has 78 registers in seven groups and an older message interface with the same services. Linux uses the older one for battery,
USB-C and DisplayPort, and the registers for the standby message.

## Missing in Linux

| Function | What it is | State |
| --- | --- | --- |
| Wake timer, `0x30210` to `0x30228` | wake at a set time | `backports/0199`, and a module for `-41` |
| Battery maintenance, `0x10480`, `0x10494` | pause charging; run from the battery while plugged in | `backports/0200`, for the next kernel |
| Battery trip point, `0x101d0` | a message when the battery falls to a set level | **open, see below** |
| Charging speed, property 10 | slower charging, in percent | open; Windows does not offer it either |
| Lid setting, `0x3022c`, and the states "hibernated" (4) and "off" (5) in `0x30150` | let the lid start a laptop that is off | open, see below |
| USB power while off, shipping mode, start when the charger comes (`0x4010c` to `0x4012c`) | settings of HP's BIOS | leave them to the BIOS |

**A laptop asleep on battery loses power without warning.** The firmware cuts the power at 0 %, 60 s after reaching it, and does
not wake the laptop before that. Awake this is harmless: Linux shuts down earlier. Asleep, unsaved work is lost. Two ways: the
trip point above, if its message ends a sleep, or a look at the battery every hour or so with the wake timer. Both need the
wake path to work, so the test of `0199` comes first.

**The lid.** With Windows, HP's tables tell the controller before sleep or shutdown whether the lid was closed, so that opening it can start
the laptop. Linux tells it nothing. Whether that matters depends on the BIOS, which may set the state "off" itself. Question for the
owner: does opening the lid start the laptop after a shutdown in Windows? In Linux?

## Different from Windows, and right

| | Why it is fine |
| --- | --- |
| Windows switches the newer alerts on (`0x100`), Linux does not | with them on, the wake timer's message is **not sent**. Everything else also arrives the old way. Leave it off |
| Windows reports "host state 4" (`0x180`), Linux does not | it only changes a wake-up by docks, which HP has switched off |
| Linux asks for USB-C "as an installer" | on purpose (Konrad Dybcio): without USB4, which this laptop does not have |
| Standby message, `backports/0166` | 2 when it sleeps, 1 when it wakes: exactly what Windows writes, and what the firmware expects |
| Battery throttling (`_BTH`), power thresholds (`_BPT`) | HP's tables have them, nothing in them uses them |

## Wrong in our notes

- `0xffffffff` from the timer service means "no timer", not "not supported" (`-20` to `-26`).
- The config comment "HP's ADSP does not answer the time requests": it is the SoCCP, and only the clock is unanswered.

## The keyboard controller (EC), again

HP's tables were searched for every command they send. Our driver has those of daily use. Not used by it: battery data and the charger's
state (Linux has both from the charging controller), fan curves (do not touch), and four settings that HP's tables only offer to
HP's own programs (`0xa0`, `0xb0`, `0xb1`, `0xc0`; meaning unknown). Pausing the charge is done by the charging
controller, not by the EC.

## Not checked again

The firmware of Wi-Fi, video, audio, GPU and the secure world was not gone through this way. Only the parts named in earlier notes
are known there.

## Patches

- `0199`: the clock driver offers an alarm where the firmware has no clock. A late answer is no longer taken for the next one.
- `0200`: a new small driver adds `charge_behaviour` to the battery: `auto`, `inhibit-charge`, `force-discharge`. It asks the firmware what it
  supports (HP's settings file has both switched on) and goes back to `auto` at shutdown, because the firmware would keep the
  setting and Windows would not charge.

Both compile without warnings (W=1). `test-wake-timer.sh` gave the right verdict in six made-up cases.

A module for a shipped kernel can be built from the package alone: the symbol versions are in its modules
(`modprobe --dump-modversions`), those of a module that exports symbols in its `__kcrctab_gpl`.
