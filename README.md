# Lab notes: Linux on the HP OmniBook 5 16

The dated record of [linux-hp-omnibook-5-glymur](https://github.com/linux-msm-omnibook5/linux-hp-omnibook-5-glymur): what was
tried on the laptop, what happened, and the logs that show it. Mounted there at `notes`.

**For how things are today, read the main repository's [status](https://github.com/linux-msm-omnibook5/linux-hp-omnibook-5-glymur/blob/main/docs/status.md).**
A note here says what was known on its date. Some were proven wrong later.

| Path | Contents |
| --- | --- |
| [`INDEX.md`](INDEX.md) | every note, by topic, newest first |
| [`docs/progress-log.md`](docs/progress-log.md) | the log: a few lines per step, newest first |
| [`docs/`](docs/) | the notes themselves |
| [`captures/`](captures/README.md) | cleaned logs from the laptop, one folder per date |

## Adding to it

- A finding goes into a new file, `docs/<topic>-YYYY-MM-DD.md`. Do not rewrite an older one. If it was wrong, add a dated
  correction to it and say so in the new note.
- Add a few lines to the progress log, and run `python3 make-index.py`.
- Then update `docs/status.md` in the main repository. That is the page people read.
- Clean every log with the main repository's `scripts/linux/sanitize-capture.sh` before you commit it. No serial
  numbers, Wi-Fi or Bluetooth addresses, disk identifiers, user names or product keys.

## Paths in older notes

They were written when everything was one repository:

| The note says | It is now in |
| --- | --- |
| `docs/...`, `captures/...` | this repository |
| `patches/...`, or `backports/...`, `upstream/...`, `glymur-bringup/...` | [omnibook5-kernel-patches](https://github.com/linux-msm-omnibook5/omnibook5-kernel-patches) |
| `dts/...` | [omnibook5-devicetree](https://github.com/linux-msm-omnibook5/omnibook5-devicetree) |
| `scripts/...`, `boards/...` | the main repository; the tools of the first weeks in [omnibook5-evidence-tools](https://github.com/linux-msm-omnibook5/omnibook5-evidence-tools) |
| `docs/status.md` | until 2026-12-29: [`docs/status-until-2026-12-29.md`](docs/status-until-2026-12-29.md) |

Every file as it was on any date is in the main repository's history.

## License

CC-BY-4.0.
