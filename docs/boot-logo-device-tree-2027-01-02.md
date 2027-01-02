# The firmware's own boot logo on a device-tree boot, January 2, 2027

The [October note](boot-logo-2026-10-23.md) installs a copy of HP's logo for plymouth, because a device-tree boot does not read the
ACPI table that describes the logo (BGRT). The owner wants the real one. `backports/0201` does that.

**Why it is possible:** the firmware leaves its ACPI tables in memory and passes their address also when Linux uses a device tree. The log of `-40`
says `ACPI 2.0=0xd6ed3018`.

**What the patch does:** it looks up this one table by hand, keeps the image's memory from being reused, and shows the image under
`/sys/firmware/acpi/bgrt`, where plymouth looks for it. ACPI itself stays off. `acpi=off` switches it off too.

**Tested in a virtual machine** (QEMU, EDK2 firmware, the same kernel source):

| Boot | Logo |
| --- | --- |
| ACPI, for comparison | 33,694 bytes at 303, 271 |
| device tree, with the patch | the same bytes at the same place |
| device tree, with `acpi=off` | none, as intended |
| device tree, without the patch | none |

**Not tried on the laptop.** To check there: `ls /sys/firmware/acpi/bgrt`; HP's logo should be at 900, 492. Then plymouth's `bgrt` theme
uses it by itself. The copy from October stays as its fallback.

**New side effect:** the directory `/sys/firmware/acpi` exists on a device-tree boot, with nothing else in it. None of our scripts takes it for
an ACPI boot.

**Upstream:** no such patch was found (searched today). Reading an ACPI table on a device-tree boot is something Arm's maintainers avoid,
so it may be refused. We carry it ourselves.
