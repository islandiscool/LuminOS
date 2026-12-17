#!/bin/sh
# Boots Lumen in QEMU, types commands over the serial port, checks the replies.
set -e
cd "$(dirname "$0")"
out=$( (sleep 2; printf 'uname\r'; sleep 1; printf 'alloc\r'; sleep 1; printf 'mem\r'; sleep 1) | timeout 20 qemu-system-i386 -kernel lumen.elf -serial stdio -display none -m 64 2>&1 || true)
echo "$out"
for w in "Lumen 0.1 - an original kernel" "usable" "timer ok" "lumen>"; do
  echo "$out" | grep -q "$w" || { echo "FAIL: missing '$w'"; exit 1; }
done
echo PASS
