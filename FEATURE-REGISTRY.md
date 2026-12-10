# LuminOS Infinity — feature registry

Per the Infinity spec §82, every feature carries one honest status:
**Implemented · Tested · Experimental · In dev · Planned · Needs service · Needs hardware · Unsupported.**
("Tested" = exercised in this sandbox; GUI/boot pieces are "Implemented" because the
sandbox has no display or Arch package set — they run on a built LuminOS machine.)

## Operating system
| Feature | Status |
|---|---|
| archiso ISO build, 9 editions | Implemented |
| Animated bootloader (GRUB theme + Plymouth 60-frame splash, LUKS prompt) | Implemented |
| Secure Boot on/off + LUKS full-disk encryption | Implemented (installer) |
| Snapshots / rollback / time-machine (`lumin-rewind`, Btrfs+snapper) | Implemented |
| Feature-as-update (`lumin-feature`) | Implemented |
| On-device AI suggestions (`lumin-suggest`, Ollama) | Implemented · Needs model |
| App-on-demand / customize apps (`lumin-appgen`, sandboxed) | Experimental · Needs model |
| Download-to-trust scanner (`lumin-scan`, ClamAV+YARA) | Implemented |
| Per-app VPN (`lumin-vpn-app`, WireGuard) | Implemented · bring your own provider |
| Liquid glass + jelly (`lumin-glass`) | Implemented |
| Dynamic Island (`lumin-island`, real-notch detection) | Implemented · Needs hardware for notch |
| Biometric unlock (`lumin-biometric`, fprintd/Howdy) | Implemented · Needs hardware |
| Feature parity restore (`lumin-parity`) | Implemented · Tested |
| Theme store (`lumin-themes`) | Implemented |
| Device health / About (`lumin-about`) | Implemented |
| Phone link QR (`lumin-phone`, KDE Connect) | Implemented |
| Adaptive brightness (`lumin-autobright`) | Implemented · Needs sensor |
| News (`lumin-news`, real RSS clustering) | Implemented |
| Maps (OpenFreeMap/OSRM) | Implemented |
| Own emoji font, boot chime, logo, 105 icons | Implemented |
| Windows apps (Wine/Proton), Flatpak/AppImage | Implemented |
| macOS/iOS apps running natively | Unsupported (no lawful native path; VM only) |
| Combine every distro's package manager in-OS | Unsupported by design → unified store instead |

## Browser ecosystem
| Feature | Status |
|---|---|
| Lumin Browser shell on WebKitGTK (own engine, not Chromium/Firefox) | Implemented |
| Tabs, private windows, reader, find, zoom, bookmarks/history | Implemented |
| Ad/tracker content filter (48 rules) + ITP + no-3rd-party cookies | Implemented |
| Download-to-trust in browser | Implemented |
| Apple-style YouTube skin (auto-injected) | Implemented · Tested (render) |
| WebExtensions support | Implemented (engine-level) |
| Lite/performance mode | Implemented |
| Ground-up rendering engine | Unsupported for v1 (per spec §1) — WebKit chosen |
| Independent search index | Planned / Needs service |
| Hosted email, identity, cloud sync | Planned / Needs service |
| Voice AI (Fish Audio) | Planned · Needs API key; Piper local works today |
| "Unrestricted/uncensored" system AI | Won't build — local models you control instead |

## Website
| Feature | Status |
|---|---|
| Public site, honest feature status, security headers | Implemented · live link |
| Terms of Service + Privacy Policy pages | Implemented |
| Working source download + SHA-256 | Implemented (delivered in chat; artifact frame can't serve archives) |
| Ready-to-flash hosted ISO | Planned (build-it-yourself ships today) |

## Design method
The site and dashboards were passed through the **unslop** method (audit → direction →
passes) to keep them free of AI-slop (gratuitous purple glow, emoji labels, shouty copy).
Credit: unslop by Damir Sokolovsky (@heydamir), CC BY 4.0.
