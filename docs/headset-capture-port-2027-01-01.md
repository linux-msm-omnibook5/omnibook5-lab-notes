# Headset: the empty recordings come from the SoundWire controller's capture port, January 1, 2027

Kernel `-40`, headset in, no kernel changed. Each step was repeated at least twice unless it says otherwise.

**Result: each time the controller `soundwire@7630000` enables its port 2, the port alternates between passing data and
passing none.** One recording enables it once, so every second one is empty. Restarting only that port, with one register
bit, does it inside a running recording too. Why the hardware does it is not known.

## The evidence

| Test | Result |
| --- | --- |
| Function trace of the DSP driver, four recordings | same commands, all accepted; in an empty one the DSP returns no buffer until the stop |
| Built-in microphones, same DSP driver, no SoundWire | never empty, 6 of 6 |
| Open and close the capture without a start | swaps whose turn it is |
| Port only, codec microphone off (`SU 35` = No Signal), or without `DEC0` | swaps it too |
| Playback in between, or bus and codec asleep | does not swap it |
| Codec's end of the port off and on (`0x220`) | no change, an empty recording stays empty |
| **Controller's end off and on** (`0x07631324`, bit 24) | **full becomes empty and empty becomes full** |
| The same with `PCM_PORT_CTRL` (`0x1254`) at 0, 1, 2, 3, or opened after the port | alternates all the same; 1 of 72 restarts did not |

**Registers, full against empty:** the 156 of the TX macro, read from the hardware, both SoundWire controllers, 1248 of the
codec and its 276 SDCA controls. One differs: TX macro `0x0410` (`CDC_TX0_TX_PATH_SEC0`) is 4 when full and 0 when empty. No
driver writes it, so it looks like a status bit. It tells within half a second whether the port works.

## Ruled out

- The second channel without a source, the order in which the DSP is stopped, `backports/0184`.
- The bank: four switches per recording, always back on bank 0.
- The TX macro's sample counter. Linux never clears it, unlike in the VA and RX macros, but clearing it does not help.
- The bus clock scale of bank 1 (codec `0x72` is 0, `0x62` is 2): setting both to 2 changes nothing.

## Seen on the way

- **The codec's clock divider `HOST_CLK_DIV2_CTL`:** the driver sets it for bank 1 only (`0xF0` = 1), but recordings run on
  bank 0 (`0xE0` = 0). Set for bank 0 as well, every recording is empty, because the
  microphone then fails to power up (`PDE 34: pde transition 3 -> 0 failed: -110`). That is a different fault from the
  alternation. Bank 1's value makes no difference.
- **The capture port is 1-bit PDM** (word length 1), and the driver opens the PCM gate for it, because every stream is typed
  as PCM. Closing the gate while it runs changes nothing.

## Left and right: the same kind of fault in the playback port

A tone on the left channel only, in one stream that was never stopped. Every 2.5 s the headphone port was switched off for
0.15 s and on again, with its two channel bits (`0x06a81224`, bits 24 and 25; port 6 of the bus, port 1 of the controller
`soundwire@6a80000` that lends its lanes). The owner named the side:

| Run | Heard | Side changed at |
| --- | --- | --- |
| 5 restarts | L R R L L L | 2 of 5 |
| no restarts, 15 s | one side throughout | never |
| 5 restarts | R L R R L L | 3 of 5 |

**So the side is decided at random when the controller enables the port,** and holds until the next time. Not the DSP, not
the RX macro and not the waking of the bus: all of these kept running. Both faults are in how `soundwire-qcom` starts
a port on this controller version (3.1). The recordings alternate strictly, the sides do not. Perhaps the port starts
without waiting for a common sync point; that is a guess.

## The jack line stays still

GPIO 193 was watched for four minutes, 25 times a second, with codec and bus asleep, while the headset was pulled out and plugged in
twice: **always high, no interrupt.** It is `remote-owned`, so Linux may not see the real pin. As it is set up now, it cannot
report a plug.

## What to try in a kernel

1. **Look first for what is missing when a port is enabled**, as it would fix both faults: a sync point (`SSP`), a port reset,
   or enabling both controllers' ports together.
2. For recordings only: after enabling the port, read `CDC_TX0_TX_PATH_SEC0` bit 2; if it stays 0, restart the port once. A workaround, not a fix.
3. Reset the controller (`swr_audio_cgcr`) before the port is enabled and see whether the first start always works.
4. Whatever Windows does differently: [the questions](windows-brief-2027-01-01.md).
