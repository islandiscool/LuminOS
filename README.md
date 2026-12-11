# LuminOS

*A calm, private desktop for any PC.* Arch Linux and KDE Plasma 6 underneath, with a LuminOS design layer on top.

![LuminOS desktop](docs/screenshots/desktop.jpg)

## Download

**[Get the latest ISO](https://github.com/islandiscool/LuminOS/releases/latest)** and download the one file, `LuminOS-standard-x86_64.iso` (about 2 GB). Then:

1. Flash it to a USB stick (8 GB or larger) with [balenaEtcher](https://etcher.balena.io) or Rufus (choose DD mode).
2. Boot your PC from the stick. Setup starts by itself.
3. Open **Install LuminOS** when you're ready.

Every release is built from this repository by GitHub Actions, booted in a UEFI virtual machine and installed end to end. The screenshots below come from those recorded runs. Check a download with `sha256sum -c SHA256SUMS`.

## What you get

| | |
|---|---|
| ![Settings](docs/screenshots/settings.jpg) | ![About This PC](docs/screenshots/about.jpg) |
| **Settings**: one app for Wi-Fi, Bluetooth, displays, sound, battery, appearance, privacy, security, users, updates and drivers. Every switch runs the real system command. | **About This PC**: your hardware at a glance. |
| ![Lumix](docs/screenshots/lumix.jpg) | ![Lumin Store](docs/screenshots/store.jpg) |
| **Lumix**: an assistant that runs entirely on your PC. It handles quick actions right away; for open questions it downloads a local language model once (about 2 GB) and never sends your words anywhere. | **Lumin Store**: popular apps, one click each (Flatpak and Arch packages). |
| ![Dashboard](docs/screenshots/dashboard.jpg) | ![Phone](docs/screenshots/phone.jpg) |
| **Dashboard**: clock, weather and your apps. | **Phone**: answer and make calls and read texts from your phone over Bluetooth. |

**Design.** It has its own icon set and frosted-glass dock and menu bar, with round traffic-light window buttons on every app. There's a light and a dark look, and dark mode can switch on automatically in the evening. Windows open, close and minimize with soft motion. When you close and open a laptop lid, a short animation plays: the screen tilts and dims as the lid closes, then rises back into focus as it opens.

![Dark mode](docs/screenshots/desktop-dark.jpg)

## Install, setup and drivers

| | |
|---|---|
| ![Installer](docs/screenshots/installer.jpg) | ![Setup](docs/screenshots/setup.jpg) |

- **Installer:** a few screens, about 10 minutes, no internet needed. Your disk is encrypted by default (LUKS2), with your login password as the key.
- **Setup:** language, region, keyboard, Wi-Fi, your name, look and privacy choices.
- **Drivers, picked for your PC:** once you're online, `luminos-drivers` installs exactly what your hardware needs. That covers NVIDIA (open driver on GTX 16 and newer), AMD and Intel video acceleration, Broadcom Wi-Fi, CPU microcode, laptop power and thermal management, fingerprint readers, Thunderbolt, sensors and printers. It takes a snapshot first, so you can roll back. To see what it did, open **Settings → Drivers**.

## Security

![Disk unlock](docs/screenshots/unlock.jpg)

LuminOS takes ideas from GrapheneOS and applies them to a PC. These are under **Settings → Security**:

- **Encrypted disk:** LUKS2 with Argon2id. On PCs with a TPM 2.0 chip, the key is sealed to the TPM and Secure Boot state, so the disk only unlocks on this PC, unchanged.
- **USB approval:** new USB devices are blocked until you allow them (USBGuard), with a recommendation for each kind of device. While the screen is locked, nothing new can connect.
- **Auto-restart when locked:** after a set number of hours locked (8 by default) the PC restarts, so the disk is fully locked again.
- **Duress password:** an optional second password that erases the disk's encryption keys at the login screen. Everything on the disk becomes unreadable.
- **Recovery and factory reset:** roll back to an earlier snapshot, or reset to a clean system.

What it can't do, honestly: no software can stop someone from wiping a drive or removing it from the computer. What this protects is your data: without your password, an encrypted disk is unreadable.

## Phone and Windows apps

- **Calls and texts:** pair your phone over Bluetooth, then answer calls with your PC's microphone and speakers. Texts use Bluetooth Message Access. Android phones support reading and sending; iPhones only share what iOS allows.
- **Phone ⇄ PC control:** mirror and control an Android phone with scrcpy over USB. Use your phone as a remote, touchpad and file drop for the PC with KDE Connect (Android) or a KDE Connect-compatible app (iPhone).
- **Windows apps:** **Windows Apps** runs real Windows apps in their own windows, without Wine. It uses [WinBoat](https://github.com/TibixDev/winboat): Windows runs in a lightweight virtual machine, and each app's window comes to your desktop through FreeRDP RemoteApp. It needs a CPU with virtualization turned on, 8 GB of RAM and 32 GB free. The first launch installs what it needs.

## Build it yourself

You need Arch Linux (or Docker) and about 15 GB free:

```bash
sudo ./build.sh                       # on Arch
docker run --rm -it --privileged -v "$PWD":/luminos archlinux:latest \
  bash -c "pacman -Syu --noconfirm archiso git && cd /luminos && ./build.sh"   # anywhere with Docker
```

The ISO goes into `out/`. Or push to GitHub and run the **Build ISO** workflow.

## Project layout

```
build.sh                  builds the ISO (Arch's releng profile + this overlay)
packages.luminos          packages on the ISO
overlay/airootfs/         the LuminOS system: apps, settings, themes, services
  usr/local/bin/          luminos-install, luminos-drivers, lumin-settings, lumin-vault, lumin-phone, …
  usr/share/luminos/      the app interfaces (Settings, Setup, Store, Lumix, Phone, Dashboard)
tools/icons/              the icon set generator
tools/theme/              the glass dock generator
tools/record/             the scripted install tours that produce the screenshots
.github/workflows/        build, boot test and install recording
```

## Keep it original

All artwork here is original. LuminOS doesn't ship Apple's icons, fonts, sounds, wallpapers or logo. It aims for the same calm, but it's its own system.
