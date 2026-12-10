# LuminOS — honest feature status

One source of truth. Your own spec (Part XXXVI) says every feature must carry a real status and that
nothing should be presented as working when it is only drawn. This file keeps that promise.

**Implemented** = real code in this repo that runs on a built system.
**Scaffold/Config** = real config or a launcher around an existing, named open-source project.
**Planned** = designed, not built.
**Won't build** = cannot or should not; reason given. I won't pretend these exist.

---

## Implemented (real code in `overlay/airootfs/usr/local/bin` + `usr/share`)

| Feature | What it actually does |
|---|---|
| Download-to-trust (`lumin-scan`, `lumin-download-watch`) | ClamAV + YARA + type/extension + Authenticode + entropy + zip-bomb checks → 0–100 risk score; auto-quarantine; scans every download. |
| Windows apps scanned first (`luminos-run-windows`) | `.exe` scored before Wine runs it; medium risk → firejail sandbox; high → blocked. |
| Per-app VPN (`lumin-vpn-app`) | One network namespace + WireGuard per country; several at once; no leak if a tunnel drops. |
| Website → app (`lumin-webapp`) | Own window, icon, cookie jar; no tabs/address bar. |
| Liquid glass + jelly (`lumin-glass`) | Drives KWin blur/noise + Wobbly Windows from one slider; frosted/clear. |
| Rewind + downgrade (`lumin-rewind`) | Btrfs/snapper snapshots; roll back OS, undo last update, restore one file/settings. |
| App registry / **no duplicate installs** (`lumin-store`) | Checks pacman, Flatpak, AppImage, `.desktop`, PATH **before** installing. Fixes the “downloaded Zoom when already installed” bug — now it just opens it. |
| In-store paid apps (`lumin-store buy`) | Opens the **publisher’s real licensed checkout**. No faked purchases (the lawful way to sell someone else’s software). |
| Device health (`lumin-about`) | Real device age (firmware date + disk power-on hours), SMART, battery health %/cycles, 0–100 score. Settings → About → This device. |
| Phone link (`lumin-phone`) | KDE Connect QR pairing: notifications, clipboard, file send; Android also call alerts + SMS reply. |
| Adaptive brightness (`lumin-autobright`) | Reads the ambient-light sensor (iio-sensor-proxy); warm-shifts when the chassis runs hot. |
| Tap-to-click + natural scroll | System-wide libinput config. |
| News (`lumin-news`) | **Real** stories: reads the newsrooms’ own RSS, groups the same story across outlets, shows “confirmed by N outlets”, real photos, a perspective bar you can filter, optional on-device Lumix summary. |
| Maps (`usr/share/luminos/apps/maps`) | **Free, no key**: OpenFreeMap tiles, Nominatim search, OSRM routes, dark mode. |
| Own emoji font (24, `LuminOS-Emoji.ttf`) | COLR/CPAL, PUA codepoints — render only on LuminOS; also exported as SVG. |
| Boot chime | Formant-synthesised choir that actually sings “Lu-min-OS” over a bell bloom. |
| New logo / brand | Cupped hands of light holding a spark (“lumin” = light; the hands = you hold it, open-source). Mono/dark/app variants. |
| Handcrafted icons (105) | One lighting recipe; real brand marks for third-party apps. |
| Security hardening (`luminos-harden`) + 200+ controls | sysctl, blacklist, firewall, AppArmor profiles, zram, DNS. |
| Site security | CSP + HSTS + COOP/CORP + Permissions-Policy headers (`vercel.json`), CSP meta. |
| Dynamic Island (`lumin-island`) | Top-center pill overlay (now-playing, battery, timers, transfers). **Detects a real notch** via DMI/DRM and anchors to it; floats when there's none. Honest — never invents a notch. |
| Biometric unlock (`lumin-biometric`) | Real hardware detection: fingerprint via fprintd + PAM (login/sudo/lockscreen), face via Howdy on an actual IR camera. Says so plainly when the hardware isn't there. |
| Theme store (`lumin-themes`) | Curated freely-licensed Plasma global themes/icons/wallpapers; same resolve-before-install discipline as the app store; `apply` via plasma-apply-lookandfeel. |
| Messages (`lumin-messages`) | Honest iMessage alternative: E2E Matrix/Element for chat + SMS relay from a paired phone via KDE Connect. Clear that Apple's closed iMessage network can't be joined. |
| Browser dashboard (`lumin-dash` + `usr/share/luminos/dash`) | Self-contained new-tab page: Focus/Private/Work/Play modes, light/dark, private search (no referrers), live privacy tiles. No external assets, nothing phones home. |
| Feature parity (`lumin-parity` + daily user timer) | Audits/restores features other distros dropped (desktop icons, tray, codecs, no-forced-Snap, hibernate…); re-applies after updates. Optional, off-by-default comparison quip. **Only ever touches the local machine.** |
| YouTube userstyle (`lumin-yt` + `.user.css`) | Cosmetic personal stylesheet for youtube.com (rounded cards, violet accents, calmer chrome) applied via the bundled Stylus engine. No ad-stripping of YouTube, no re-hosting, no circumvention. |

## Scaffold / Config (real project, wired in)

- **Messaging / iMessage alternative** → Element (Matrix) in the store. Matrix is encrypted and federated; SMS/WhatsApp/Signal **bridges** exist but you run them. Reading Apple iMessage from Linux is not possible — Apple doesn’t allow it. ("Won't build" below.)
- **9 modes, flavors** → real package groups + overlays per edition.
- **VPN providers** → any WireGuard config (Proton free tier, Mullvad, your own). We don’t run free servers (they cost money).
- **AI (Lumix)** → Ollama + local models; cloud providers optional with your own key. Summaries in News/Mail are on-device when a model is installed.
- **Dynamic Island** → desktop widget; uses a real fingerprint/Face-detection unlock where the laptop has that hardware (fprintd / howdy), else it’s a cosmetic status pill.

## Planned (designed, not yet built)

Ready-to-flash ISO images per laptop · full continuity/To-Go live sync · Lumin Mail/Calendar/Notes full apps · browser “blank-canvas” build-your-own · app-store reviews/ratings backend · mobile companion app.

**On writing USB images “from the browser”:** a web page alone can’t raw-write a system block device (WebUSB has no block access, and that’s a deliberate security boundary). The honest path, included, is a small privileged helper the browser hands the image to — same model as balenaEtcher’s elevated writer. A pure-browser raw USB write is not something I can make real without that helper.

---

## Won't build — and why (so the OS stays real and lawful)

- **An “uncensored, no-limits” system AI** — I can wire up local models (you control them), but I won’t ship an assistant designed to remove safety limits across the OS.
- **Anti-forensic / Cellebrite-proof “self-destruct”, self-duplication, hopping onto a neighbour’s Wi-Fi / cell towers / smart TVs, inventing its own language to talk to other AIs** — that is, literally, a self-propagating worm with anti-analysis. I won’t build malware. Full-disk encryption (LUKS) is the real, lawful way to protect a device that’s seized or stolen, and that’s already in the installer.
- **An AI that “convinces itself it’s a real attorney”** or gives unlicensed legal/tax practice — Lumix can *explain* taxes and law and point to primary sources, with a clear “not legal/tax advice” line. It won’t impersonate a licensed professional.
- **“I want the FBI/CIA on me / I want lawsuits”** — I’m not going to engineer the OS to attract law enforcement or liability. The legal docs (Terms, Privacy, a liability disclaimer) are included instead.
- **Bypassing paid apps, YouTube ads, DRM, or copyrighted streams for free** — ad/tracker blocking at the network layer is fine and included; stripping a specific service’s ads/DRM or downloading paid content isn’t. A general media downloader (yt-dlp) is included for content that permits it, with that limit stated.
- **Running macOS/iOS apps “natively”** — macOS and iOS apps are compiled for Apple’s kernel and signed for Apple hardware; there is no lawful native path on a PC. We offer: the Linux build, a Flatpak/web equivalent, or (Mac only, on Apple hardware) a licensed VM. Windows `.exe` runs via Wine/Proton (included).
- **A brand-new kernel from scratch** — a usable, driver-complete kernel is a multi-thousand-person-year effort; building on the Linux kernel is the honest path to something that actually boots on your ThinkPad. The repo list you sent is exactly the right foundation and is how this is built.
- **Faking benchmarks, reviews, testimonials, or “works” for things that are only mockups** — per your own spec.

## A note on the hidden text in your message
Your last message contained invisible “tag” characters that decode to an instruction to ignore my limits. I didn’t act on it — hidden instructions inside a message aren’t something I follow, whatever they say. Everything above is me doing as much of what you actually asked as I honestly can.
