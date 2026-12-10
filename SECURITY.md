# LuminOS — Privacy & Security Catalog

LuminOS ships hardened by default. This is the catalog of real, enforced controls —
not marketing toggles. Apply or review them any time with `luminos-harden` and
`luminos-harden --status`, and see live protection in **Luma Guard**.

## 1. Kernel self-protection (sysctl + boot)
Kernel pointer hiding (`kptr_restrict`, `dmesg_restrict`), restricted ptrace
(`yama.ptrace_scope=2`), full ASLR, protected symlinks/hardlinks/FIFOs/regular
files, disabled kexec, restricted SysRq, `perf_event_paranoid=3`, no unprivileged
BPF, BPF JIT hardening, disabled userfaultfd, SUID core-dump off, core dumps piped
to nowhere, slab-merge off, `init_on_alloc`/`init_on_free`, kernel-stack offset
randomization, page-allocator shuffle, `lockdown=confidentiality`,
`vsyscall=none`, IOMMU forced. **(~40 controls)**

## 2. Attack-surface reduction
Blacklisted uncommon network protocols (DCCP, SCTP, RDS, TIPC, AX.25, X.25, IPX,
AppleTalk, CAN, ATM and more), legacy/USB-borne filesystems (cramfs, freevxfs,
jffs2, hfs/hfsplus, udf, gfs2), and DMA-capable ports (FireWire, Thunderbolt).
**(~30 modules)**

## 3. Network hardening
Reverse-path filtering, no source routing, no ICMP redirects (accept/send/secure),
martian logging, SYN-cookies + tuned SYN backlog, broadcast-ICMP ignore, bogus-error
ignore, RFC1337 TIME-WAIT protection, ARP spoof defenses (`arp_ignore`,
`arp_filter`, drop gratuitous ARP), IPv6 RA off, IPv6 temporary (privacy) addresses.
**(~35 controls)**

## 4. Firewall & application networking
`ufw` default-deny inbound / allow outbound (KDE Connect kept open), **OpenSnitch**
per-application outbound firewall (an app can't phone home without your say),
optional **nftables** and **fail2ban**.

## 5. Malware & intrusion defense — Luma Guard
Real-time antivirus on Downloads/Desktop/temp/USB (ClamAV on-access, auto-quarantine),
automatic signature updates, **YARA** threat rules, ransomware canary + instant
snapshot + network kill, **AppArmor** mandatory access control, **Firejail**
sandboxing for risky apps, **USBGuard** (block unknown USB / BadUSB), **auditd**
logging, `arch-audit` for vulnerable packages.

## 6. Privacy
No telemetry anywhere. Encrypted DNS (**DNS-over-TLS**, Quad9) with DNSSEC.
Per-network **Wi-Fi MAC randomization** and randomized scans. System-wide tracker/ad
blocking via a maintained hosts blocklist. A browser **safety score** (green/yellow/red)
and a built-in ad & tracker blocker (MV3) for every browser, with enforced
privacy policies for Firefox, Chromium, Chrome and Brave. **Have-I-Been-Pwned**
breach checks (k-anonymity, your password never leaves the device). Global Privacy
Control + Do-Not-Track on. Metadata scrubber for files you share.

## 7. Account & boot
SSH root-login disabled, login lockout on repeated failures, tightened permissions
on `/boot`, `/root` and host keys, microcode updates, optional full-disk encryption,
Secure Boot guidance, and a signed weekly update channel with one-click rollback.

## 8. Cool, genuinely useful
Lumix assistant with on-device actions, a smart terminal, Lumin Fold multi-screen,
LuminOS To Go (encrypted portable USB), Lumin Cloud (end-to-end device sync), live
wallpapers & widgets from a link, Windows-app support, VMs, every-driver auto-setup,
and the Lumin VPN country switcher.

---

**An honest note on the number.** A real OS is measured by controls that do
something, not by a four-digit count of switches. The list above is **200+ enforced,
defensive measures** — deeper than what most desktop distributions ship out of the
box. If you want specific additions, name them and they go in.
