# Sleep power: what Windows really uses, January 2, 2027

From Windows' battery report and event log on this laptop, December 28 to January 2, on battery. Nothing was changed.

**Windows sleeps in two phases.** Each long sleep starts with Wi-Fi connected. After 27 minutes to 5 hours the event log shows the
sleep being split (Kernel-Power 507 and 506, reason 55), and about 15 seconds later Wi-Fi is disconnected (WLAN-AutoConfig 8003;
looked up for four of them). It connects again on waking. In the order of the Windows SDK's list (`winnt.h`), 55 is `RestrictedStandbyBatteryDrain`.
None of these sleeps was hibernation: there is no start from hibernation in the log.

| Phase | Sleeps | Together | Average |
| --- | --- | --- | --- |
| first, Wi-Fi connected | 5, of 0.6 to 2.6 h | 6.1 h, 1,400 mWh | **0.23 W** (0.20 to 0.28) |
| second, Wi-Fi disconnected | 6, of 0.6 to 13 h | 40.7 h, 6,190 mWh | **0.15 W** (0.10 to 0.25) |

Only sleeps over half an hour. Left out: sleeps with the charger or a restart in them; one of 1.45 h at 0.74 W, in the deepest state for only 71 % of the time;
and one of 5.2 h (0.19 W) and one of 0.7 h (0.77 W) that began with six minutes awake.

In the second phase the chip is in its deepest state for 99.1 to 99.9 % of the time, in the first for 64 to 97 %.

**Against Linux**, which keeps Wi-Fi connected and is in the deepest state for 99.7 %:

| | Windows | Linux |
| --- | --- | --- |
| Wi-Fi connected | 0.23 W | about 0.42 W |
| Wi-Fi disconnected | 0.15 W | not measured |

- The earlier "0.17 to 0.22 W on a good night" mixed the two phases.
- Windows gains about 0.08 W in the second phase, and part of that is the deeper chip state. So Wi-Fi alone probably does **not** explain
  the 0.2 W that Linux uses more. The night with Wi-Fi off decides it.
- Wi-Fi off in Linux should be compared with 0.15 W, not with 0.2 W.

**To repeat it:** `powercfg /batteryreport` gives the energy of each sleep, without administrator rights. In Linux `record-sleeps.py` does
the same and also gives the deepest state and what woke the laptop.
