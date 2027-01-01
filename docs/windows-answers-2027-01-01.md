# What HP's Windows driver does differently, January 1, 2027

Answers to [the brief from Linux](windows-brief-2027-01-01.md). Sources: `QCASCD8480.sys` (SHA-256 `40d623a87444…`), read
with Ghidra 12.2; HP's calibration file `acdb_cal4.acdb`; the DSDT's power tables. Compared with our kernel `-40` and with the
newest tree of Qualcomm's audio developer (`srini/glymur`, `ab8bdbc65760`).

**In short:** for the empty recordings there is one difference that HP and Qualcomm's newest tree share, and for the silent jack
one in how the bus is stopped. For the swapped sides there are only weaker leads. Patches for the first two are written and
compile; none has run on the laptop.

**HP's driver is evidence, not a model.** On Windows the owner hears the headset pop all through playback, often, until a restart,
and on one start the F9 light and the microphone did not work. Windows' logs show nothing about either. So a setting of HP's
needs a second reason here: a measurement, or Qualcomm's own newest code.

## The headset's ports

HP's values are record `0x0800008d` of the calibration file: for each stream the controller's port, then the codec's. The
driver loads it into slot 12 of its table, which is where the code that programs the ports reads it. `ff` means "not written".

| Stream | Side | Port | Channels | Interval | Offsets | hstart, hstop | Word length | Lane |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Recording | controller `0x07630000` | 2 | 1 | 1 | 1, ff | ff, f | **ff** | 1 |
| | codec | 2 | 1 | 1 | 1, ff | ff, ff | 1 | 1 |
| Playback | controller `0x06a80000` | 1 | 3 | 3 | 0, 0 | ff, ff | 1 | 0 |
| | codec | 6 | 3 | 3 | 0, 0 | ff, ff | 1 | **2** |
| | controller `0x06a80000` | 2 | 1 | 4 | 0, 0 | ff, ff | 7 | 1 |
| | codec | 7 | 1 | 4 | ff, ff | 3, 6 | 7 | **3** |

| | Linux `-40` | HP's driver | Qualcomm's newest tree |
| --- | --- | --- | --- |
| Word length of the recording port on the controller | 1 (two bits) | not written | not written |
| PCM gate of the headset's ports | never opened, see below | never touched | not compared further |
| Feature register `0x10`, bit 9 | set on both controllers | not set (RX: `0x100e`, TX: untouched) | set on both |
| Sample sync period on the RX controller while streaming | copied from the other one | 0 | copied |
| Playback lanes of ports 6 and 7 | 3 and 2 | 2 and 3 | 3 and 2 |
| Codec's clock divider (`0xE0`, `0xF0`) and scale (`0x62`, `0x72`) | 0, 1 and 2, 0 | 1, 1 and 2, 2 | not compared |

- **Recordings, first suspect:** the word length.
- **Left and right:** no difference shared by HP and Qualcomm. To try by hand: the lanes, the sync period on the RX controller,
  bit 9, the codec's divider and scale.
- **The PCM gate is not the cause, and Linux writes it to the wrong port.** HP's speaker driver (`qcaucd8480.sys`, SHA-256
  `4e87db2285a5…`) opens it at `0x1154` + 0x100 x port, so port 1's is `0x1254`. Linux uses port - 1, which is the place on older
  controllers; on version 3.1 all port registers moved up by 0x100. So Linux opened the gate of the port below. The gate tests by
  hand earlier today used `0x1254` for port 2 too, which is port 1's, so they say nothing about port 2's gate.
- HP does nothing special around a port: no reset, no second enable, no wait. It does not read the TX macro's `0x0410`.

## The jack while the codec sleeps

- **HP's driver parts the two controllers before it stops the clock:** it writes 0 to `0x108` on both, then sends the clock
  stop, sets the codec's wake bit (`0x45` = 8) and enables the codec's own interrupt. Linux leaves the two tied.
- Our driver already knows that the codec ignores broadcasts from a tied pair, and the clock stop is a broadcast. So the codec
  probably never stops, and its line cannot report a plug. It would also explain `link failed to disconnect` at every suspend:
  the collected logs have that message 92 times, always for `0x07630000`, and never for the speakers' controller, which is not tied.
- The codec's interrupt mode (`0x4018046e` = `0x10`) is the same in both.
- GPIO 193, which the DSDT lists as Windows' interrupt (both edges, wake-capable, pull-down), is the bus's own data line: LPASS
  pin 1, `swr_tx_data`, and those pins' TLMM numbers are 192 higher. So the codec wakes the bus on the wire it talks on. Linux
  must listen through the wake controller (PDC 161) and must not claim the pin.

## Power

- **Supplies:** when a USB controller goes to D1 or D2, HP keeps its LDOs on but puts them into low-power mode, drops the
  vote on CX to 0 and the memory bandwidth to 0. In D3 everything is off. Linux leaves the LDOs in high-power mode.
- How much that is was not measured. Low-power mode saves the regulator's own current, so it is probably only a small part of
  the missing 0.2 W. That is an estimate.
- **SSD:** in D3 its PCI Express port's three LDOs, clocks and power domains are off. The tables name no supply or pin for the
  SSD's own 3.3 V, so nothing here shows that Windows cuts it.
- **Wi-Fi:** of all devices, Windows lists only the SoundWire controller and the power engine as armed to wake the laptop
  (`powercfg /devicequery wake_armed`), not Wi-Fi. Linux keeps Wi-Fi armed asleep, which cost 0.1 to 0.15 W on `-37`. That is
  the best lead for the missing 0.2 W. A sleep with Wi-Fi off would show it; today's try never slept.

Open: Windows' idle power and a sleep study (needs an administrator), and whether the EC gets a pause after a wake.

## Patches for `-41`

| Patch | Does |
| --- | --- |
| `backports/0193`, `0194` | Qualcomm's: marks PDM streams, so that Linux stops writing to the wrong gate. Not expected to cure the sides |
| `0195` | no word length on the controller's recording port |
| `0196` | parts the two controllers before the clock stop |
| `0197` | writes HP's eight values to the USB-A repeater, given in the device tree |
| `0198` | optional, off by default: sets the codec's wake bit and listens for its wake-up |

Checked: they apply to `-40`'s tree and compile without a warning with `W=1`, the device tree's bytes are HP's, and the pin check
passes (31 used, 9 reserved).

If the recordings stay empty, the same four things are next, and the word length of the codec alone.
