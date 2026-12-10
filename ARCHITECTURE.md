# LuminOS Infinity — architecture (honest)

A map of what the system actually is, layer by layer. This is the deliverable
the Infinity spec §83 asks for; it describes the real build in this repo, not an
aspiration.

## Layers (bottom to top)
1. **Hardware / firmware** — UEFI, Secure Boot (on or off), TPM where present.
2. **Bootloader** — GRUB (themed, animated menu: `boot/grub/themes/luminos`) → Linux kernel → **Plymouth** animated splash (`usr/share/plymouth/themes/luminos`, 60-frame orbit + logo + LUKS prompt).
3. **Kernel & drivers** — Arch Linux kernel; `luminos-drivers` auto-tunes per hardware.
4. **Security foundation** — LUKS full-disk encryption (installer), AppArmor, nftables firewall, `luminos-harden` (200+ sysctl/blacklist controls), ClamAV+YARA (`lumin-scan`), firejail sandboxing.
5. **Storage** — Btrfs + snapper → `lumin-rewind` (snapshots, rollback, time-machine).
6. **Networking** — NetworkManager; WireGuard per-app namespaces (`lumin-vpn-app`); DoH.
7. **Packages / apps** — pacman + AUR + Flatpak behind one registry (`lumin-store`) that de-duplicates across sources; `lumin-feature` packages a requested feature as a reversible update.
8. **Services** — systemd; user timers (parity, download-watch).
9. **Graphics** — Wayland (KWin) + X11 session; KDE Plasma 6 base.
10. **Shell / desktop** — Plasma overlay = "Luma Desktop"; dock magnification, liquid-glass (`lumin-glass`), Dynamic Island (`lumin-island`), dashboard/new-tab.
11. **Core apps** — Files, Terminal, Settings, Store, News (`lumin-news`), Maps, Messages (Matrix), Browser.
12. **AI (Lumix)** — local-first via **Ollama** (`lumin-suggest`, `lumin-appgen`, news/mail summaries); provider abstraction for cloud models with the user's own key. No "unrestricted" claims.
13. **Cloud** — local-only today; self-host path documented. No hosted backend claimed.
14. **Browser ecosystem** — Lumin Browser on **WebKitGTK 6.0** (own product, third engine), content filter, Apple-style YouTube skin. See `BROWSER-STATUS.md`.

## Backends that are NOT claimed as running
Independent **search index**, hosted **email** (MX/SMTP/IMAP), hosted **identity/accounts**, and **cloud sync** each need a funded server and are **Planned / Require external service**. The repo ships their architecture and local/self-host alternatives, never a fake inbox or a "we have our own index" claim.

## Repo map
- `build.sh`, `packages.*`, `tools/` — archiso ISO build.
- `overlay/airootfs/` — everything that lands on the installed system.
  - `usr/local/bin/lumin-*`, `luminos-*` — the system tools (51 executables).
  - `usr/lib/luminos/browser/` — Lumin Browser (GTK4 + WebKit).
  - `usr/share/luminos/` — apps, store, news, themes, parity, browser assets, dash.
  - `usr/share/plymouth/themes/luminos`, `boot/grub/themes/luminos` — animated boot.
  - `usr/share/luminos/legal/` — Terms + Privacy.
- `site/` — the website (published artifact).
- `STATUS.md`, `BROWSER-STATUS.md`, `FEATURE-REGISTRY.md` — honest ledgers.
