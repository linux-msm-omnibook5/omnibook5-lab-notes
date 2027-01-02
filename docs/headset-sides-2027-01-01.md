# Headset: how to find out why left and right swap, January 1, 2027

Nothing upstream mentions the fault: no report, no patch in Qualcomm's trees or on the lists (searched today). HP's driver shows
no clear difference either ([comparison](windows-answers-2027-01-01.md)). So it has to be found on the laptop.

**What is known:** the side is drawn anew each time the playback port is enabled, and holds until the next time, also when only the
port is restarted inside a running stream ([tests](headset-capture-port-2027-01-01.md)).

**A guess to test:** the port hands out its samples in turn and keeps its place from the last use. Two things in Linux could then
decide the side by chance:

- the port is enabled when the stream is prepared, and only later the macro switches on its left half and then its right half, in
  two separate writes (`rx_macro_digital_mute`). The moment the second half joins would decide;
- a restart of the port alone, while both halves run, catches them at a random moment.

If that is right, enabling the port's channels one after the other, or the port after both halves, makes it steady, and that is a
fix a driver can do.

**How it is tested:** `check-headset-sides.py`, step `sides` of `test-41.sh`. The left earpiece lies on the laptop's own
microphone. Left and right play different tones, so the laptop hears which one arrives. Eight new streams, then twelve restarts
each in twelve ways. With twelve tries, chance gives the same side every time once in 2048.

Checked beforehand with made-up sound (120 looks, none wrong, also for a faint tone in noise) and with a made-up port that has the
guessed fault. Not run on the laptop yet.
