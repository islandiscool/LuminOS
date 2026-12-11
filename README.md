# LuminOS 0.1

*Linux, but ridiculously polished.*

## Download

Get the latest boot-tested ISO from **[Releases](https://github.com/islandiscool/LuminOS/releases/latest)**. Every release is built by GitHub Actions from this repository and booted in a UEFI virtual machine; the screenshots are attached to the release.

GitHub limits release files to 2 GB, so the ISO (about 3.2 GB) is split into parts. Download every part into one folder, then join them:

- **Windows:** `copy /b LuminOS-standard-x86_64.iso.part00 + LuminOS-standard-x86_64.iso.part01 LuminOS.iso`
- **macOS / Linux:** `cat LuminOS-standard-x86_64.iso.part* > LuminOS.iso`

Check it with `sha256sum` against `SHA256SUMS`, write it to a USB stick (8 GB or larger) with balenaEtcher, Rufus (DD mode) or `dd`, and boot from it.

This is a real, bootable Linux distro. It is built on Arch Linux with KDE Plasma 6 on Wayland, and it is set up to look and behave like the LuminOS concept:

| Concept feature | How 0.1 does it |
|---|---|
| macOS-style top bar with File / Edit / View menus | Plasma panel with the global menu (`appmenu`) and a LuminOS logo menu |
| Control Center (Wi-Fi, Bluetooth, sound, battery) | Plasma system tray on the right of the top bar |
| Floating dock with running indicators and auto-hide | Floating, centered, "dodge windows" panel with the icon task manager |
| Luma Search (Meta + Space) | KRunner, bound to Meta+Space |
| Window buttons on the left, blur, genie-style minimize | KWin settings: close/minimize/maximize on the left, Blur, Magic Lamp |
| Mission Control | KWin Overview (top-left hot corner or Meta+W) |
| Luma Store | Discover with Flatpak (Flathub added on boot) and Arch packages |
| Per-app permissions | Flatpak permissions page in System Settings |
| LuminOS Vault | Plasma Vault (encrypted folders) |
| Time Machine snapshots | btrfs + snapper (installed, set up after install) |
| Developer tools | git, base-devel, python, plus Konsole |

## Every driver, tuned for your PC, automatically

- **Drivers on the ISO for nearly any PC:** the full Linux firmware set (Wi-Fi, Bluetooth, network cards), Intel and AMD microcode, Mesa with Vulkan for AMD, Intel and NVIDIA (nouveau), Intel and AMD video acceleration, sound firmware (SOF), Wacom tablets, rotation sensors, touch keyboard, fingerprint readers and Thunderbolt.
- **On first boot, and whenever the hardware changes,** `luminos-optimize` runs by itself:
  - installs remaining drivers (NVIDIA on RTX/GTX 16+, Broadcom Wi-Fi);
  - sizes compressed RAM swap to your memory, turns on SSD TRIM and picks the best I/O scheduler per drive;
  - sets power profiles (balanced on laptops, performance on desktops) and PCIe power saving on laptops;
  - enables Intel thermal management, hybrid-GPU switching and NVIDIA Wayland modesetting where they apply;
  - sets HiDPI scaling on 4K-class screens, prepares touchscreens, fingerprint readers and Thunderbolt;
  - turns on faster TCP (BBR).
  Run it again any time with `sudo luminos-optimize`.
- Honest limits: older NVIDIA cards (before GTX 16) need a legacy driver from the AUR, and a few Wi-Fi chips have no Linux driver at all. `luminos-drivers` tells you if yours is one of them.

## Lumin Fold: foldable-style open and close, for PCs

Inspired by how foldable phones keep apps running as they open and close, Lumin Fold makes screen changes seamless on any PC:

- **Close it, open it, nothing lost.** Every screen arrangement gets its own remembered window layout: laptop alone, laptop + monitor, both screens of a dual-screen laptop, keyboard docked, lid closed on a dock. When a screen goes away, its windows glide onto the remaining screen in a tidy grid. When it comes back, every window returns exactly where it was.
- **Two-page desktop.** With a second screen open, it becomes a Today page (clock, calendar, now playing, system monitor), like the two-page home screen of a foldable.
- **Split View.** Meta+Shift+S puts your last two windows side by side.
- **Dual-screen laptops** (Zenbook Duo, Yoga Book, X1 Fold). Set the keyboard and lower screen in `/etc/luminos/fold.conf`. Laying the keyboard on the lower screen switches that screen off, and lifting it brings it back.
- **Lid closed with a monitor attached** keeps you working on the monitor.

It's a KWin script (`/usr/share/kwin/scripts/luminos-fold`), on by default, plus `luminos-fold status`.

## Built for switchers

See the "Why people switch" table at the top of **FEATURES.md**. Short version:

- **Lumin Welcome** opens on first login: choose a Mac, Windows, minimal or tiling layout; Lite mode for older PCs; one-click drivers; bring your files over from Windows; turn on cloud sync.
- `luminos-layout mac|windows|gnome|tiling|lite|full` switches the whole desktop in one command.
- `luminos-drivers` detects NVIDIA, Broadcom Wi-Fi, CPU microcode and video acceleration, and installs them with `--install`.
- `luminos-migrate` copies your Windows user folders and browser bookmarks into `~/From-Windows` (read-only; Windows is never changed).
- Performance: zram compressed swap, the sched-ext `scx_bpfland` scheduler where the kernel supports it, GameMode.
- Apps from anywhere: Flatpak, Arch, AUR, Windows (Wine/Bottles), other distros (distrobox), Android (Waydroid).
- Everything plays and prints: codecs, DVD support, printer and scanner drivers.

## Everyday system

- **Weekly updates.** Every Sunday night (on AC power) `luminos-update` takes a snapshot, then updates system packages, Flatpaks, firmware info and the blocklist, and tells you when it's done. Every pacman change is also snapshotted automatically (snap-pac). If an update goes wrong, roll back with snapper or from the boot menu. Run it any time with `sudo luminos-update`.
- **Switch editions without losing data.** `sudo luminos-edition pro` (or `gaming`, `standard`) snapshots first, then only adds or removes apps. `/home` is never touched.
- **LuminOS To Go.** `sudo luminos-to-go /dev/sdX luminos.iso` turns a USB stick into a portable LuminOS that keeps every file, app and setting on the stick. Boot it on any PC and choose *LuminOS To Go* in the boot menu. On any LuminOS machine, right-click a file and choose **Copy to my LuminOS USB**, or run `luminos-copy-to-usb FILE…`. Use a 32 GB+ stick and set a password the first time.
- **Brave preinstalled and set as the default browser** (from the AUR as `brave-bin`), with Luma Shield loaded and uBlock Origin Lite. Firefox is included too (Chromium is in the Pro edition).
- **Windows apps.** Double-click a `.exe` or `.msi` to run it with Wine (the first time, LuminOS offers to install Wine, about 600 MB, so the download stays small), or right-click it and choose **Install in Bottles** for games and tricky installers. Bottles is installed from Flathub on first boot. Most apps work. Apps with kernel anti-cheat or heavy DRM don't. For those, run a licensed Windows 11 VM (below).
- **macOS apps.** No Linux system can run them natively today. A macOS VM is technically possible, but Apple's license only allows it on Apple hardware, so LuminOS doesn't ship one.
- **Virtual machines (Pro edition).** GNOME Boxes (one-click downloads of many OSes) and virt-manager/QEMU/KVM, with TPM 2.0 (swtpm) and UEFI/Secure Boot (OVMF), so Windows 11 installs cleanly. `quickemu` is included when the AUR extras build.
- **Lumin Cloud.** `lumin-cloud sync` gives encrypted device-to-device sync (Syncthing, no server). `lumin-cloud connect gdrive|dropbox|onedrive|…` mounts a cloud drive at `~/Cloud/NAME` (rclone, works offline after first use). `lumin-cloud host` runs your own Nextcloud with Docker, for files, photos, calendar and contacts. Put it behind Tailscale or a Cloudflare Tunnel to reach it from anywhere.

## Luma Guard (antivirus and protection suite)

Run `luma-guard` for the dashboard.

| Shield | What it does |
|---|---|
| Real-time antivirus | ClamAV scans files in /home, temp folders and USB drives as they're opened. Threats are blocked and quarantined, and you get an alert. Signatures update automatically. |
| Ransomware shield | Hidden decoy files in Home, Documents, Desktop and Pictures. If anything touches one, Luma Guard snapshots /home, cuts the network and alerts you. |
| App firewall | OpenSnitch asks before each app connects, so you can allow or block it per app and per address. |
| Network firewall | ufw: all incoming blocked except KDE Connect. |
| Threat-hunting rules | YARA Forge core rules, updated daily, scanned with every quick scan. |
| Scans | Daily quick scan (Downloads, Desktop, temp, USB). `luma-guard full` scans everything. Manage quarantine with `luma-guard quarantine / restore / delete`. |
| Vulnerability scanner | `luma-guard vulns`: installed packages with known CVEs and whether a fix is out. |
| Breached-password check | `luma-guard password` (Have I Been Pwned, k-anonymity: only a 5-character hash prefix is sent). |
| USB lock | `luma-guard usb-lock on` blocks new USB devices until you approve them (BadUSB protection). |
| Rootkits and sandboxing | `luma-guard rootkits` (rkhunter); `firejail APP` runs an app sandboxed. |

Note: the ransomware shield's snapshots and the update snapshots need btrfs with snapper configs named `root` and `home`. The 0.2 installer sets these up; on the live ISO they're skipped.

## Editions

| Edition | Command | Adds |
|---|---|---|
| Standard | `sudo ./build.sh` | The full desktop, security toolkit, offline AI, continuity |
| Pro | `sudo EDITION=pro ./build.sh` | Lumin Studio: Kdenlive, Ardour + LV2/VST3 via Carla, Krita, Blender, OBS, darktable, LibreOffice, plus Docker and VMs |
| Gaming | `sudo EDITION=gaming ./build.sh` | Steam, GameMode, MangoHud, Gamescope, Lutris, Wine |

See **FEATURES.md** for every feature on the big wish list and its status.

## Lumin Command (offline AI)

```
lumin "make my computer look like it's nighttime, close distracting apps, turn on do not disturb, and play my music"
```

A local Ollama model (default `llama3.2:3b`, downloaded the first time you use it: `ollama pull llama3.2:3b`) turns your words into a plan built only from safe, whitelisted actions: dark mode, night light, Do Not Disturb, volume, brightness, closing apps, media, Wi-Fi, Bluetooth, wallpaper, screenshot and lock. Lumin shows the plan before running it. Without Ollama it falls back to keyword matching. `lumin --list` shows every action.

## Continuity

KDE Connect links your phone (Android or iPhone app): shared clipboard, notifications, file sending, phone-as-remote and media control. scrcpy mirrors and controls Android phones, and KRDC/KRFB handle remote desktop.

## The premium layer

- **Wallpaper "Halo".** The LuminOS mark as a 3D object: a star of light inside a refractive glass halo, rendered with three.js. `tools/wallpaper/` re-renders it at any size.
- **Boot animation.** Plymouth theme `luminos`: a glowing logo breathes in while a comet orbits it. There's also a frosted password box for encrypted disks.
- **Puzzle login.** On every login and reboot, Plasma's splash screen (`look-and-feel/.../splash/Splash.qml`) builds the desktop piece by piece. The wallpaper flies in as 40 jigsaw pieces that snap together centre-first, then the menu bar drops, its words tick in one by one, the dock springs up, its icons pop in, and a light sweep finishes it off.
- **"LU-MIN-O-S!" startup sound.** It plays from the splash screen in sync with the animation: a rising breath as the pieces fly in, glass mallet taps as they lock, then four xylophone-on-glass notes and an airy chord swell as the last icon lands.
- **"Glass Mallet" sound theme.** A complete set of original sounds: notifications, plug in/out, charging, screenshot, empty trash, volume tick, warnings and log out. Every one is synthesized by `tools/make-sounds.py`, with no samples. Re-run it to tweak them.
- **Glass look.** Blur and contrast effects, translucent panels and rounded glass-style windows (with the AUR extras). True "liquid glass" that bends light needs a custom KWin effect, which is on the roadmap.
- **Color schemes.** LuminOS Light and LuminOS Dark, with a blue accent.
- **Optional AUR extras** (built automatically; skip them with `WITH_AUR=0`): Klassy window decoration, rounded window corners and stronger blur.

## Safety & privacy, for every browser and app

- **Secure DNS everywhere.** All lookups go to Quad9 over encrypted DNS-over-TLS (`/etc/systemd/resolved.conf.d/`). Quad9 refuses known malware and phishing domains, and your ISP can't see or tamper with your lookups.
- **System-wide ad, tracker and malware blocking.** `luminos-blocklist-update` loads the StevenBlack list (around 150k domains) into `/etc/hosts` and refreshes it weekly, so it works in every browser and every app.
- **Firefox (default).** uBlock Origin is force-installed. Firefox's tracking protection (including fingerprinting and cryptomining) is on, plus HTTPS-only mode, partitioned cookies and Global Privacy Control. Telemetry, Pocket and sponsored content are off.
- **Chromium, Chrome and Brave.** uBlock Origin Lite is force-installed, with HTTPS-only, Safe Browsing, third-party cookies blocked, and ad topics and telemetry off.
- **Luma Shield** (`/usr/share/luminos/luma-shield`). A browser extension that puts a **green / yellow / red** score on every site. It checks live phishing and malware lists (OpenPhish, URLhaus) locally, along with warning signs such as no HTTPS, look-alike letters, fake brand names, raw IP addresses and scam-heavy domain endings. Your browsing never leaves your computer.
  - It loads automatically in Chromium.
  - Firefox only runs signed extensions. Sign Luma Shield once, for free, with `web-ext sign` on addons.mozilla.org as an unlisted add-on. Then add the `.xpi` to `usr/lib/firefox/distribution/policies.json` under `ExtensionSettings`.

## Live wallpapers & widgets from any link

- **Wallpaper:** right-click the desktop → Configure Desktop and Wallpaper → **Live Wallpaper (any link)**. Then paste a web page, an `.mp4`/`.webm` video, a YouTube link or an image. From a terminal: `luminos-wallpaper https://…` (and `luminos-wallpaper --reset`).
- **Widgets:** add the **Web Widget (any link)** widget, or run `luminos-widget https://…`. Any page becomes a frosted-glass desktop widget that can refresh itself on a timer.
- Live wallpaper pages can't open pop-ups or use your camera, microphone or location.

## Security & OSINT toolkit

LuminOS ships with about 120 security, forensics and OSINT tools from Arch's official repositories (see `packages.security`). They include nmap, Wireshark, Metasploit, Burp-style proxies (ZAP, mitmproxy), sqlmap, ffuf, Hashcat, John, Aircrack-ng, Ghidra, radare2, Sleuth Kit, theHarvester, recon-ng, SpiderFoot, Sherlock, Maigret, Amass, Tor and more. Any tool the repositories don't carry at build time is skipped instead of breaking the build.

- Leave the tools out with `WITH_SECURITY=0`.
- Add BlackArch's catalog of thousands more tools with `WITH_BLACKARCH=1`. Choose its categories in `blackarch.groups`. All of them together make an ISO tens of GB in size.

Use these only on systems you own or have written permission to test.

## Build the ISO

You need an **Arch Linux** machine, VM or container with about 15 GB of free space.

On Arch:

```bash
sudo ./build.sh
```

From any Linux or Mac computer with Docker:

```bash
docker run --rm -it --privileged -v "$PWD":/luminos archlinux:latest \
  bash -c "pacman -Syu --noconfirm && cd /luminos && ./build.sh"
```

The ISO goes into `out/luminos-YYYY.MM.DD-x86_64.iso`.

## Try it

- **In a VM (easiest):** open the ISO in GNOME Boxes, VirtualBox (turn on EFI and give it 4 GB RAM) or UTM on a Mac.
- **On a real PC:** write the ISO to a USB stick with Ventoy, balenaEtcher or Rufus, then boot from it.

It logs straight into the desktop as `liveuser`, with no password.

To install it to a disk for now, open Konsole and run `sudo archinstall`. Pick the KDE Plasma profile, then copy in this project's `overlay/airootfs/etc/xdg` and `usr/share` files. A real graphical installer is step 1 in `ROADMAP.md`.

## Project layout

```
build.sh                    builds the ISO (Arch's releng profile + this overlay)
packages.luminos            extra packages added to the ISO
overlay/airootfs/           files copied into the live system
  etc/xdg/                  system-wide defaults: fonts, window buttons, effects, shortcuts
  etc/sddm.conf.d/          auto-login to the Wayland Plasma session
  usr/share/plasma/look-and-feel/org.luminos.desktop/
                            the LuminOS desktop layout (top bar + dock)
  usr/share/wallpapers/LuminOS/   the default wallpaper
  usr/share/pixmaps/luminos-logo.svg
  usr/share/plymouth/themes/luminos/   boot animation
  usr/share/sounds/luminos/            sound theme
  usr/share/color-schemes/             LuminOS Light / Dark
tools/make-sounds.py        synthesizes every sound
tools/build-aur.sh          builds the optional AUR extras
packages.security / .pro / .gaming   toolkit and edition package sets
blackarch.groups            optional BlackArch categories
FEATURES.md                 the full feature map
```

To change the look, edit `layouts/org.kde.plasma.desktop-layout.js` and the files in `etc/xdg/`, then rebuild.

## Keep it original

The artwork here is original. Don't ship Apple's icons, fonts (SF Pro), sounds, wallpapers or the Apple logo. LuminOS should *feel* like a Mac, but it's its own system.
