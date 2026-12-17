# Lumen: LuminOS research kernel

An original x86 (32-bit) kernel, written from scratch in C and NASM. No Linux code.
It is a research track, **not** what LuminOS ships on. LuminOS stays Arch + KDE
until Lumen can do the things listed under "Missing".

## What works (boots and passes `make test` in QEMU)
- Multiboot boot, GDT, IDT, PIC remap, 100 Hz PIT timer
- Serial and VGA text console
- Physical memory map from the bootloader, page-frame allocator
- PS/2 keyboard IRQ handler and a tiny shell (`help ticks mem alloc uname clear halt`)

`make test` checks the boot banner, memory map, timer and shell prompt over serial.
The keyboard shell is written but not covered by the test (serial input does not reach the PS/2 port).
Never run on real hardware.

## Missing (honest list, each is months of work)
Paging and virtual memory, processes and a scheduler, user mode and syscalls,
a filesystem, storage/USB/GPU/Wi-Fi drivers, networking, 64-bit mode, SMP, a libc,
a graphics stack. Reaching "runs real desktop apps" means years, or reusing existing
drivers and userland, which would no longer be from scratch.

## Build and run
    sudo apt install nasm gcc qemu-system-x86   # or pacman -S nasm gcc qemu-system-x86
    make run     # boots in QEMU (serial on stdio)
    make test
