# LuminOS issue register

Status values: FIXED AND VERIFIED, FIXED (NOT HARDWARE VERIFIED), PARTIALLY FIXED, NOT FIXED, BLOCKED.
"Verified" means a CI run (QEMU/OVMF, no TPM) or a unit test showed it. Real-hardware results are listed separately and only when someone ran them.
LuminOS is Arch Linux + KDE Plasma 6 with its own shell, apps, installer and security layer. It does not have its own kernel.

| ID | Component | Sev | Root cause | Fix | Files | Status |
|----|-----------|-----|-----------|-----|-------|--------|
| LUM-001 | Installer / session | P0 | `lumin-autobright` (autostarts for the live user) fell back to `pkexec tee /sys/class/backlight/*/brightness` every 5 s, so a polkit password dialog appeared repeatedly, including over the installer at 88% | Use `brightnessctl` (logind, no prompt), never pkexec; only act on a 3-point change; stop after 3 failures; start gammastep once | usr/local/bin/lumin-autobright | FIXED (not yet re-run on a build with an ambient-light sensor) |
| LUM-002 | Auth | P0 | Likely causes of "correct password rejected": (a) `read -r` stripped leading/trailing spaces from the password before it was set; (b) the keyboard layout used at install was not carried to the login screen / disk prompt | `IFS= read -r`; copy X11 layout to the installed system and the SDDM greeter's kxkbrc | usr/local/bin/luminos-install | FIXED (NOT HARDWARE VERIFIED; cause (b) is inferred, not reproduced) |
| LUM-003 | Palm Pickup | feature | New | Pairing + AES-GCM transfer + gesture classifier, 11 unit tests | usr/local/bin/lumin-palm, tools/tests/test_palm.py | Logic verified by unit tests; camera + two real devices NOT verified |
| LUM-004 | Setup | P0 | User sees fewer than ten steps | not yet investigated in code | | NOT FIXED |
| LUM-005 | Wi-Fi | P0 | not yet investigated | | | NOT FIXED |
| LUM-006 | ThinkPad L440 | P0 | kernel panic (no log captured) and small boot screen | | | NOT FIXED |
| LUM-007 | Browser | P0 | ad/tracker blocking claimed but not enforced | | | NOT FIXED |
| LUM-008 | Updates | P1 | installed systems have no overlay update channel | | | NOT FIXED |
| LUM-009 | Dock / menu bar | P1 | build 28 bar missing app name/menus/clock; dock not Mac-like | fixes in build 29 | | AWAITING VERIFICATION |
