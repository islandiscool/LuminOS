# Running apps from other systems

What LuminOS can and cannot run, and how. "Native" here means no emulator: a container or
virtual machine that shares this PC's CPU. Status is honest, nothing below was run on real hardware.

| Apps | How | Status |
|---|---|---|
| Linux (Arch repos, Flatpak, AppImage) | Runs directly | Built |
| Windows (.exe, Office, Adobe) | WinBoat: real Windows in a VM, each app in its own window. `luminos-windows` | Built, unverified. Needs virtualization on, 8 GB RAM, 32 GB disk |
| Windows (simple .exe, games) | Wine / Proton | Partial |
| Android (.apk) | Waydroid: Android in a container on this kernel. `luminos-android FILE.apk`, double-click an .apk | Built, unverified. Needs a kernel with binder (`linux-zen`), Wayland. No Google Play Services by default |
| macOS | Not offered. Apple's licence allows macOS in a VM only on Apple hardware. On a Mac, run it with the Mac's own tools | Out of scope |
| iOS / iPadOS apps | Not possible. They are compiled for Apple chips and need Apple's frameworks, and Apple does not license them for other systems | Not possible |

`luminos-android --check` prints what is missing on a given PC without changing anything.
