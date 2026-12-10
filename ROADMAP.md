# LuminOS roadmap

Ship something that boots first, then replace pieces with custom LuminOS ones. Each step below works on its own.

## 0.1: Remix (this repo) ✅
Plasma 6 set up as LuminOS: top bar, dock, Luma Search, Vault, Store, blur and animations.

## 0.2: Installable
- **Installer:** add Calamares (build it from the AUR into a local repo) with a LuminOS slideshow and branding.
- **btrfs by default** with `@`, `@home` and `@snapshots` subvolumes, snapper timeline, and `grub-btrfs` so you can boot an old snapshot. That's the "Recovery" feature.
- **Plymouth** boot splash with the LuminOS logo.
- **SDDM theme:** a custom QML login screen with a blurred wallpaper and a centered avatar.
- **Your own package repo** for LuminOS packages, hosted on GitHub Releases or a small server.

## 0.3: Make it feel like LuminOS
- **Icon theme:** a consistent set of original rounded-square icons. Start from Papirus or Fluent (both have open licenses) and redraw the core 50 apps.
- **Plasma Style + color scheme + window decoration:** frosted glass panels and soft shadows, plus a custom Aurorae or KDecoration theme with round traffic-light buttons in your own colors.
- **Sounds:** original startup, notification, screenshot and trash sounds.
- **Welcome app** (Qt/QML): picks light/dark mode, accent color and dock position, and turns on Flathub.
- **Quick Look:** press Space in Dolphin to preview a file. Write a small Dolphin plugin that opens a QML preview window.

## 0.4: Custom Luma pieces (real coding starts here)
These need **C++/QML (Qt 6)** and the KDE Frameworks.
- **Liquid glass:** a KWin effect (GLSL shader) that refracts and bends what is behind panels and windows, with edge highlights and slight chromatic split. Do it as a KWin C++ effect plugin, using the Blur effect's source as a starting point.
- **Security hub app:** a launcher that groups the bundled tools by task (recon, web, wireless, forensics, OSINT) with one-click terminals.
- **Control Center plasmoid:** one rounded panel with Wi-Fi, Bluetooth, Focus, brightness, volume and Now Playing tiles.
- **Luma Search:** KRunner plugins for settings, files, calculator and Flathub apps, plus a centered "Spotlight" window style.
- **Luma Store:** first a Discover fork with a LuminOS home page; later its own app on top of libflatpak plus PackageKit.
- **Permissions prompts** ("Spotify wants access to: Microphone"): use XDG portals with a custom permission dialog. Flatpak apps already go through portals.
- **Hardware Compatibility Assistant:** a small app that reads `lspci`, `lsusb`, `fwupdmgr` and `fprintd` output and shows ✅ / ⚠️ for each device.

## 1.0: Own desktop
Fork KWin or write a compositor on top of it, as the concept says ("built specifically for LuminOS, not GNOME/KDE with a theme"). Only do this once 0.1–0.4 have users. Most distros never need this step.

## Skills you'll pick up along the way
1. Arch + archiso + systemd basics (0.1–0.2)
2. Qt/QML for the Welcome app, login screen and plasmoids (0.3–0.4)
3. Design: Inkscape for icons, Figma for UI mockups
4. Packaging: PKGBUILDs and hosting a repo
5. C++ for KWin and Dolphin plugins (0.4+)

Community: the KDE developer docs (develop.kde.org), the Arch Wiki "archiso" page, and r/linux / r/unixporn for feedback.
