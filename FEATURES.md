# LuminOS feature map

## Why people switch, and LuminOS's answer to each

| Why people leave their OS or distro | What LuminOS does |
|---|---|
| Windows 10 support ended; many PCs can't run Windows 11 | Runs on older PCs. **Lite mode** (`luminos-layout lite`) turns off effects for slow machines |
| Telemetry, ads, Recall, forced Microsoft accounts, Copilot everywhere | No telemetry, no ads, local accounts. AI only if you want it, and it runs offline |
| "I want it to feel like what I know" (why Zorin and Mint win beginners) | **One-command layouts:** Mac, Windows, GNOME-style or tiling (`luminos-layout`), offered on first login |
| Drivers for any PC, auto-tuned | Full firmware, GPU and audio stacks on the ISO, plus **`luminos-optimize`** on first boot and on hardware changes |
| NVIDIA and Wi-Fi driver pain | **`luminos-drivers`** detects NVIDIA (open modules on RTX/GTX 16+), Broadcom Wi-Fi, microcode and video acceleration, and installs them with a snapshot first |
| Updates breaking the system | Snapshot before every update and every package change; roll back from the boot menu |
| Gaming performance (why CachyOS and Bazzite grew) | Proton/Steam (Gaming edition), GameMode, sched-ext low-latency scheduler, zram, MangoHud |
| Snaps / closed app stores (a Ubuntu complaint) | No Snap. Flatpak/Flathub + Arch + AUR, all in one store |
| "My Windows apps" | Wine + Bottles (double-click .exe), Windows 11 VMs, distrobox for apps packaged for other distros, Waydroid for Android apps |
| Moving my files from Windows is a hassle | **`luminos-migrate`** copies Documents, Pictures, Music, Videos and bookmarks from the Windows drive, read-only |
| Codecs, printers and fonts missing out of the box | Codecs, DVD playback, HP/Gutenprint/Foomatic drivers, scanners and common fonts included |
| Privacy and security (why Tails, Kali and Qubes have fans) | Luma Guard suite, Luma Shield, encrypted malware-blocking DNS, ~120 security tools, Tor tools, Firejail sandboxing |
| Wanting a portable system | LuminOS To Go keeps everything on a USB stick |
| A good first hour | **Lumin Welcome** on first login: layout, lite mode, drivers, Windows migration, cloud sync |


Every feature from the "next level" list, and where it stands.

✅ **in 0.1**: ships in the ISO and works. 🟡 **partly**: a working base is there, but the LuminOS-designed version is still to come. 🔜 **roadmap**: needs real engineering, with the planned approach noted.

## 1. Desktop experience
| Feature | Status | How |
|---|---|---|
| Foldable-style continuity (close/open, dual screens, docking) | ✅ | **Lumin Fold** KWin script + posture helper |
| Two-page desktop on a second screen | ✅ | Lumin Fold Today page |
| App pairs / Split View | 🟡 | Meta+Shift+S tiles the last two windows; saved pairs that reopen together are on the roadmap |
| Interactive desktop widgets | ✅ | Plasma widgets, plus **Web Widget**: any link becomes a widget (`luminos-widget <url>`) |
| Live wallpapers | ✅ | **Live Wallpaper** plugin: web pages, videos, YouTube or images (`luminos-wallpaper <url>`) |
| Multiple menu bars / per-monitor spaces | ✅ | Plasma panels and virtual desktops per screen |
| Window snapping with previews, always-on-top, PiP | ✅ | KWin tiling (Meta+T), window rules, Firefox/Chromium PiP |
| Restore windows after reboot | ✅ | Plasma session restore |
| Desktop profiles / Focus-based desktops | 🟡 | Plasma Activities today; a LuminOS profile switcher is planned |
| Dynamic Island (music, downloads, timers, calls) | 🔜 | A "Luma Island" plasmoid fed by MPRIS, KJobs and notifications |
| Live Activities, smart stacks, window groups, time-based workspaces | 🔜 | Part of Luma Shell |

## 2. Lumin Intelligence
| Feature | Status | How |
|---|---|---|
| Natural-language computer control | ✅ | **Lumin Command**: `lumin "make it nighttime, focus mode, play music"` |
| Local / offline AI | ✅ | Ollama runs on your machine; Lumin downloads a small model the first time you use it |
| AI terminal help, summaries, writing, translation | ✅ | `ollama run llama3.2` in any terminal; nothing leaves the computer |
| Voice activation, dictation, live captions | 🔜 | Whisper (whisper.cpp) with a push-to-talk key |
| AI photo search, file organizing, troubleshooting, AI Spotlight | 🔜 | Local embeddings plus a KRunner plugin |

## 3. Lumin Continuity
| Feature | Status | How |
|---|---|---|
| Universal clipboard, file sharing, cross-device notifications | ✅ | KDE Connect (Android and iPhone apps) |
| Phone as remote / mouse / keyboard, media control | ✅ | KDE Connect |
| Phone mirroring and control | ✅ | scrcpy (Android) |
| Remote desktop / screen sharing | ✅ | KRDC + KRFB |
| Phone camera as webcam, phone as second display | 🔜 | droidcam/v4l2loopback, and a virtual output |
| Session handoff between computers (Lumin Anywhere) | 🔜 | Luma Connect project |

## 4. Lumin Studio (EDITION=pro)
| App | Status | Built on |
|---|---|---|
| Video / Motion | ✅ | Kdenlive (Natron if your mirrors carry it) |
| Audio (LV2, VST3, MIDI, low latency) | ✅ | Ardour, Carla, LMMS, PipeWire-JACK, realtime privileges, LSP/x42/Calf plugins |
| Design / Photos | ✅ | Krita, Inkscape, GIMP, darktable |
| 3D | ✅ | Blender |
| Capture / Stream | ✅ | OBS Studio |
| Writer / Presenter | ✅ | LibreOffice |
| Unified "Lumin Studio" branding and launcher | 🔜 | Luma Applications |

## 5. System
| Feature | Status | How |
|---|---|---|
| Snapshots, rollback, recovery | 🟡 | btrfs + snapper are installed; enabling them by default comes with the 0.2 installer |
| Firmware and driver updates | ✅ | fwupd; kernel drivers load automatically |
| SMART disk monitoring | ✅ | plasma-disks + smartmontools |
| Memory pressure management | ✅ | earlyoom |
| Thermal and power profiles | ✅ | thermald, power-profiles-daemon |
| Crash reports | ✅ | DrKonqi |
| Disk cleanup and storage view | ✅ | Filelight, Partition Manager, GNOME Disks (imaging) |
| Driver rollback, battery health, automatic backups, integrity checks | 🔜 | Luma System |

## 6. Security & privacy (LuminOS extras)
| Feature | Status | How |
|---|---|---|
| Real-time antivirus, quarantine, daily scans | ✅ | **Luma Guard** (ClamAV on-access + YARA Forge rules) |
| Ransomware protection | ✅ | Luma Guard decoy files → snapshot + network cut + alert |
| Per-app firewall | ✅ | OpenSnitch |
| Vulnerability scanner, breached-password check, USB lock | ✅ | arch-audit, Have I Been Pwned (k-anonymity), USBGuard |
| Site safety score: green / yellow / red | ✅ | **Luma Shield** extension |
| Ad and tracker blocking in every browser and app | ✅ | DNS blocklist (`/etc/hosts`, weekly) + uBlock Origin |
| Encrypted DNS with malware blocking | ✅ | Quad9 over TLS |
| Security and OSINT toolkit | ✅ | ~120 tools; BlackArch optional |
| Encrypted vault, password manager | ✅ | Plasma Vault, KeePassXC |

## 6b. Portability, updates, apps
| Feature | Status | How |
|---|---|---|
| Weekly automatic updates with snapshot first | ✅ | `luminos-update` timer + snap-pac |
| Run from a USB stick and keep everything (like Windows To Go) | ✅ | LuminOS To Go (`luminos-to-go`) |
| Copy anything from a PC to the USB | ✅ | Right-click: Copy to my LuminOS USB |
| Switch editions without losing data | ✅ | `luminos-edition` |
| Windows apps | 🟡 | Wine + Bottles: most apps work, but not anti-cheat or heavy DRM |
| macOS apps | ❌ | Not possible natively on Linux; a macOS VM is only licensed on Apple hardware |
| Virtual machines (incl. Windows 11) | ✅ | GNOME Boxes, virt-manager, QEMU/KVM, swtpm, OVMF |
| Brave preinstalled and default | ✅ | brave-bin (AUR extras) |
| Cloud storage | ✅ | Lumin Cloud: Syncthing, rclone mounts, self-hosted Nextcloud |

## 7. Lumin Connect (devices)
| Feature | Status | How |
|---|---|---|
| Bluetooth battery levels, pairing | ✅ | BlueDevil + KDE Connect |
| Automatic audio switching | ✅ | PipeWire / WirePlumber |
| Controller profiles | ✅ | Steam Input (EDITION=gaming) |
| AirPods-style pairing sheet, per-device profiles, firmware for accessories | 🔜 | Luma Connect |

## 8. Original LuminOS ideas
| Idea | Status | Plan |
|---|---|---|
| Lumin Command | ✅ | Shipped (see above) |
| Lumin Glass (per-effect transparency, depth, blur, motion) | 🟡 | Plasma effect settings today; a liquid-glass KWin shader and one settings page are on the roadmap |
| Lumin Time Machine (visual history) | 🔜 | A timeline UI over snapper snapshots |
| Lumin Atmosphere (wallpaper, sounds and look change with time or weather) | 🔜 | A systemd timer + Lumin Command actions + live wallpaper |
| Lumin Anywhere | 🔜 | Session serialization over Luma Connect |

## 9. Apple-like details
| Detail | Status |
|---|---|
| Animated login, startup sound, boot animation | ✅ |
| Volume, brightness and media HUDs | ✅ |
| Emoji picker (Meta+.), character viewer, color picker | ✅ |
| Screenshot markup and screen recording | ✅ Spectacle |
| PDF annotate, archive manager, disk images | ✅ Okular, Ark, GNOME Disks |
| Clipboard history | ✅ Klipper |
| Custom shortcuts, text replacement | ✅ / 🔜 |
| Startup chime chooser, animated shutdown, charging animation | 🔜 |

## 10. Editions
| Edition | Build with | What it adds |
|---|---|---|
| Standard | `./build.sh` | Everything above |
| Pro | `EDITION=pro ./build.sh` | Lumin Studio, pro audio, dev tools, Docker, virtual machines |
| Gaming | `EDITION=gaming ./build.sh` | Steam, Proton tools, GameMode, MangoHud, Gamescope, Lutris, Wine |
| Mobile | 🔜 | Plasma Mobile based |

## The five subsystems (long-term architecture)
**Luma Shell**, **Luma System**, **Luma Connect**, **Luma Intelligence** and **Luma Applications**. Each is a separate, swappable project on top of KDE Plasma. They're listed in order in `ROADMAP.md`. A move to an atomic base (Fedora Atomic or Arch with read-only images) is worth doing at 1.0, for safe updates and rollback.

## First-run setup & region

- **Onboarding wizard** (`luminos-onboarding`) — on first login: display language, country/region, keyboard layout, time zone, and a privacy profile. Reopen any time from **LuminOS Setup** in the menu.
- **Region-aware defaults** — 37 countries mapped to locale, time zone, keyboard and a privacy profile. Countries under GDPR / strong privacy law (EU, EEA, UK and others — 26 of the 37) default to the strict profile: telemetry off, Do-Not-Track and Global Privacy Control on, location prompts, tracker blocking on.
- **Terms & Privacy** (`luminos-legal`) — region-specific Terms of Use and Privacy Policy, shown at onboarding with your region's section first. Reopen from **Terms & Privacy** in the menu. (These are good-faith templates, not legal advice — a publisher should have a lawyer adapt them per market.)

## Lumin VPN

- **`lumin-vpn`** — appear to be in another country. Import WireGuard (`.conf`) or OpenVPN (`.ovpn`) configs from a provider you trust (Mullvad, Proton VPN, IVPN, your workplace, your own server), then connect by country from a menu or the command line. LuminOS runs no VPN servers of its own; you bring the provider.

## Building the ISO

- **On any Linux with Docker:** `cd luminos && sudo tools/build-iso-docker.sh` (editions via `EDITION=pro|gaming`, add `WITH_SECURITY=1`). The ISO lands in `./out/`.
- **On Arch directly:** `sudo ./build.sh` (needs the `archiso` package).

## Lumix — the LuminOS assistant

- **Lumix** — a system-deep AI assistant (the LuminOS take on a JARVIS-style agent). Voice orb with "Hey Lumix" wake word, a Board of live panels (Sky, Today, Skills, Focus, Capture, Simulations, Systems, Telemetry, Memory), suggestion chips and a conversation log.
- **Goes system-deep** through the `lumin` agent: open apps, change settings, manage files, run multi-step tasks — tap-to-run Skills (dark mode, screenshot, Wi-Fi, update) act for real, and Lumix asks before anything it can't undo.
- Launch with `lumix`, or the Lumix icon. For live web answers and a natural voice, connect an AI key in Settings.
- **By design, Lumix declines unsafe or illegal actions** (for example, it won't build a jammer or break into systems you don't own). It's capable, not reckless.

## Creative & networking

- **Paint & design:** Krita, GIMP, Inkscape and MyPaint included.
- **Wi-Fi analyzer:** LinSSID — signal strength, channel planning and dead-spot hunting for your own network. (LuminOS does not ship a Wi-Fi jammer; those are illegal and harm everyone nearby.)

## Performance on old hardware — Lumin Turbo
- **`lumin-turbo`** tunes LuminOS to the machine automatically at first boot: zram compressed swap, earlyoom (no freezes under memory pressure), browser profiles in RAM (psd), irqbalance, and effect-scaling. On low-RAM/2-core machines it drops blur and heavy animation while **keeping every app and feature** — nothing is removed, only visual effects scale. `lumin-turbo on|off|status` to control it.

## Lumin Store
- A real app store (**`lumin-store`**): colourful categories, search, one-click install wired to the package manager (pacman/flatpak). Pond-inspired sidebar and shapes.

## Arrow passcode (optional)
- A login passcode made of arrow-key combos, showing a LuminOS icon per key instead of a dot (Pond-style). Demo under `/usr/share/luminos/lock-demo`.

## Pond-inspired touches
- Colourful-shapes design language, keyboard-first navigation hints, and themed password icons.

## LuminOS 2 additions (real, shipped in the overlay)

| Feature | Command / where | What it really does |
|---|---|---|
| Download-to-trust | `lumin-scan`, `lumin-download-watch` (user service) | Every finished download is scanned: ClamAV signatures, YARA rules, file-type vs extension, Authenticode signature on .exe, packed-payload entropy, risky script patterns, zip-bomb ratio, malicious PDF actions. Gives a 0–100 risk score; high risk is quarantined. Optional hash-only cloud lookup (off by default). |
| Windows apps, scanned first | `luminos-run-windows` | .exe/.msi are scored by `lumin-scan` before Wine runs them; medium-risk programs run inside a firejail sandbox, high-risk ones are blocked. |
| Per-app VPN, several at once | `lumin-vpn-app run <country> -- app`, `lumin-vpn-app set app.desktop <country>` | One network namespace + WireGuard interface per country, so each app can use a different country (or `direct`, or `tor`) at the same time, with no leaks if a tunnel drops. |
| Website → real app | `lumin-webapp add <url> [name]` | Creates a launcher/dock app with its own window (no tabs/address bar), icon and separate cookie jar. |
| Liquid glass + jelly | `lumin-glass intensity 0-100`, `mode frosted|clear`, `jelly on|off [bounce]` | Drives KWin blur strength/noise, panel translucency and Wobbly Windows stiffness from one slider. |
| Rewind & downgrade | `lumin-rewind list/now/back/undo-update/file/settings` | Btrfs + snapper snapshots (snap-pac takes one before every update); roll back the OS, undo the last update, or restore a single file or your settings. |
| Boot chime | `luminos-boot-chime` (autostart) | Plays the new LuminOS boot chime once per boot; can be turned off. |

### Honest limits
- **"Free VPN in many countries":** LuminOS doesn't run VPN servers — running them costs real money. The per-app system works with any WireGuard config: Proton VPN's free tier (a handful of countries), Tor (`tor` route, free, many exit countries but slow), your own server, or a paid provider for more countries.
- **Mac (.dmg) apps can't run on a PC.** `luminos-open-mac` finds the Linux version, a Flatpak equivalent, or the web app instead.
- **Windows apps** run through Wine/Proton; most work, some (especially games with kernel anti-cheat) don't.
- **Lumix ordering things / changing the OS** always shows a confirmation with the exact action, price or diff, and every OS change is snapshotted first so it can be undone.
