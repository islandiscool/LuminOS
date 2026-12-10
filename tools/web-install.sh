#!/usr/bin/env bash
# LuminOS web installer — one command, run on any Linux:
#
#   curl -fsSL https://get.luminos.example/install.sh | bash
#
# It fetches the latest LuminOS ISO over the network, checks it, and then either
# writes it to a USB stick you choose, or (with no stick) builds/installs in a VM.
# No files to download by hand. Re-runnable and safe: it never writes to a disk
# without showing you exactly which one and asking first.
set -euo pipefail

# ---- CONFIG: point these at wherever LuminOS is published ----
BASE="${LUMINOS_BASE:-https://get.luminos.example}"
ISO_URL="${LUMINOS_ISO_URL:-$BASE/luminos-standard.iso}"
SHA_URL="${LUMINOS_SHA_URL:-$ISO_URL.sha256}"
EDITION="${EDITION:-standard}"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/luminos"
ISO="$CACHE/luminos-$EDITION.iso"

c(){ printf '\033[1m%s\033[0m\n' "$*"; }
need(){ command -v "$1" >/dev/null || { echo "Please install '$1' and run again."; exit 1; }; }
need curl

c "LuminOS web installer"
mkdir -p "$CACHE"

# 1. Download (resumable) + verify
c "Downloading LuminOS ($EDITION) from $ISO_URL"
curl -fL --retry 3 -C - -o "$ISO" "$ISO_URL"
if curl -fsSL "$SHA_URL" -o "$ISO.sha256" 2>/dev/null; then
  c "Verifying checksum"
  ( cd "$CACHE" && sha256sum -c "$(basename "$ISO").sha256" ) || { echo "Checksum failed — not continuing."; exit 1; }
else
  echo "   (no checksum published; skipping verification)"
fi

# 2. Choose what to do
echo
c "Ready. What would you like to do?"
echo "   1) Write LuminOS to a USB stick (make a bootable installer)"
echo "   2) Try it in a virtual machine (needs QEMU)"
echo "   3) Just keep the ISO at: $ISO"
read -rp "Choose [1/2/3]: " CH

case "$CH" in
  1)
    echo; c "USB drives detected:"
    lsblk -dpno NAME,SIZE,TRAN,MODEL | grep -iE 'usb' | sed 's/^/   /' || echo "   (none seen — plug one in)"
    read -rp $'\nUSB device to WRITE (this ERASES it, e.g. /dev/sdb): ' DEV
    [[ -b "$DEV" ]] || { echo "$DEV is not a block device."; exit 1; }
    # hard guards: must be USB and not a mounted system disk
    TRAN=$(lsblk -dno TRAN "$DEV" 2>/dev/null || true)
    [[ "$TRAN" == "usb" ]] || { echo "Refusing: $DEV is not a USB device."; exit 1; }
    mount | grep -q "^$DEV" && { echo "Refusing: $DEV is mounted. Unmount it first."; exit 1; }
    echo; c "This will ERASE $DEV ($(lsblk -dno SIZE "$DEV")) and write LuminOS to it."
    read -rp "Type ERASE to confirm: " OK; [[ "$OK" == "ERASE" ]] || { echo "Cancelled."; exit 0; }
    c "Writing… (this takes a few minutes)"
    sudo dd if="$ISO" of="$DEV" bs=4M status=progress oflag=sync
    sync; c "Done. Reboot and pick $DEV from your boot menu to run or install LuminOS."
    ;;
  2)
    need qemu-system-x86_64 || true
    command -v qemu-system-x86_64 >/dev/null || { echo "Install qemu to try it in a VM."; exit 1; }
    c "Booting LuminOS in a VM (close the window to stop)"
    qemu-system-x86_64 -enable-kvm -m 4096 -cdrom "$ISO" -boot d -vga virtio -display gtk 2>/dev/null || \
    qemu-system-x86_64 -m 4096 -cdrom "$ISO" -boot d
    ;;
  *)
    c "ISO is ready at: $ISO"
    echo "   Write it to USB with your favourite tool, or re-run this script."
    ;;
esac
