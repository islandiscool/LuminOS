# Boot problems on real hardware

Status: nothing in this file has been confirmed on a physical machine by the maintainers. It records what we changed and how to send us the evidence we need.

## ThinkPad L440 (i5-4210M, HD 4600, 1366x768)
Reported: boots, then a kernel panic; boot screen looked too small. Works on a MacBook.

Changes made (NOT hardware verified):
- The live image now loads `i915` inside the initramfs, so the splash uses the real display instead of the firmware framebuffer.

What we still need: the panic text. At the GRUB menu press `e`, delete `quiet splash`, add `loglevel=7`, press Ctrl+X, and photograph the last screen of text. If the panic happens on the installed system, run `journalctl -k -b -1` after a reboot.
Safe-graphics fallback: at the GRUB menu press `e` and add `nomodeset` to the line starting with `linux`.
