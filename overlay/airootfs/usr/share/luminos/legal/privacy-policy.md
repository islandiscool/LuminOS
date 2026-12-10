# LuminOS Privacy Policy

_Last updated: on this build. This is a plain-language policy for the LuminOS
operating system itself. Individual apps you install have their own policies._

## The short version

LuminOS is built to keep your data on your computer. The operating system does
not have a user account, does not send telemetry, and does not profile you. When
something leaves your device (checking for updates, a website you open, a VPN you
turn on), this document says what and why.

## What LuminOS collects

**On your device only, never sent to us:** your files, settings, app list,
search history, and the region/language choices you make in setup. These live in
your home folder and the system configuration. Removing LuminOS removes them.

**Sent off your device, only when the feature runs:**

- **Update check** — when the updater runs, it contacts the LuminOS/Arch package
  mirrors to see what's new. This reveals your IP address and which packages you
  have, the same as any Linux package manager. You can turn automatic checks off.
- **Secure DNS** — by default, domain lookups go to Quad9 (9.9.9.9) over an
  encrypted connection. Your chosen DNS provider sees the names you look up. You
  can change or disable this in Settings → Network.
- **Time sync** — the clock syncs with public NTP servers.
- **Luma Guard antivirus** — virus-definition updates are downloaded; file hashes
  may be checked against definitions locally. Files are not uploaded.
- **Lumin Cloud sync** (off by default) — syncs the folders you choose directly
  between your own devices, end-to-end encrypted. No LuminOS server holds your
  files.
- **Lumin VPN** (off by default) — routes your traffic through a provider *you*
  configure. That provider's own privacy policy then applies to that traffic.

## What LuminOS never does

No advertising ID. No usage analytics. No selling or sharing of personal data. No
background profiling. No account required to use the system.

## Your controls

Everything above can be turned off in **Settings → Privacy**. The onboarding
screen sets privacy-protective defaults based on your region (see below).

---

## Region-specific rights

### European Union / EEA and United Kingdom (GDPR / UK GDPR)

Because LuminOS processes personal data only on your own device under your own
control, you are the controller of that data. Where LuminOS features transmit data
(above), the legal basis is your consent (you enable the feature) or legitimate
interest in delivering the feature you asked for. You have the right to access,
rectify, erase, restrict, and port your data, and to withdraw consent at any time
— in practice, by using, changing, or deleting the files and settings on your
device, which require no request to anyone. Data-transfer-off features are off by
default and ask before their first use. You may lodge a complaint with your
national data-protection authority.

### California (CCPA/CPRA) and similar US state laws

LuminOS does not sell or share your personal information, and shows the Global
Privacy Control signal from supported browsers by default. You have the right to
know, delete, and correct personal information — which, for the OS, is entirely
under your control on your device. We do not use sensitive personal information for
inferring characteristics.

### Everywhere else

LuminOS applies the same on-device-first design to all users regardless of
location. You can enable the strict privacy profile (the EU default) during setup
or in Settings → Privacy at any time.

---

## Children

LuminOS is a general-purpose operating system and is not directed at children
under the age required for consent in your region.

## Contact and changes

This policy ships with each build; the "last updated" line reflects the build you
are running. Questions about the project's handling of data should go to the
LuminOS project maintainers.

> **Note for whoever distributes LuminOS:** this is a template written in good
> faith to reflect how the software behaves. It is not legal advice. If you
> publish or sell LuminOS, have a lawyer in each market you serve review and adapt
> it, and fill in a real contact and data-protection representative where the law
> requires one.
