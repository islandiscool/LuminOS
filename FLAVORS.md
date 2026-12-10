# LuminOS Flavors

LuminOS ships in nine flavors — same core, same look, different app sets. Build any
with `EDITION=<flavor> sudo tools/build-iso-docker.sh` (or `EDITION=all`).

| Flavor | For | Adds |
|---|---|---|
| **Standard** | everyone | the full LuminOS desktop |
| **Pro** | power users | pro apps and tools |
| **Gaming** | players | Steam, GameMode, MangoHUD, lib32 |
| **Creator** | artists | Blender, Kdenlive, OBS, Darktable, Krita, GIMP |
| **Developer** | coders | VS Code, Docker, Git, toolchains, 20+ dev tools |
| **Privacy** | the cautious | Tor, OnionShare, KeePassXC, hardened defaults |
| **Lite** | old PCs | minimal, fast, tiny footprint |
| **Education** | schools | GCompris, Stellarium, Marble, LibreOffice, Scratch |
| **Enterprise** | fleets | domain join (SSSD/realmd), Cockpit, Ansible, Remmina |

Every flavor includes Lumix, Luma Guard, Lumin Fold, To Go, the icon theme, the
wallpaper collection and the 200+ security controls. The flavor only changes which
apps come preinstalled — you can add anything from the store afterward.

## Modes (LuminOS 2 naming used in setup and the film)
| Mode | Made for | Built from |
|---|---|---|
| Airy | Everyone — calm everyday default | `standard` |
| Gaming | Players | `gaming` (Steam, Proton, Heroic, Lutris, GameMode, controller tools) |
| Focus | Deep work | `standard` + tiling layout, timers, notification hold |
| Creative | Artists & makers | `creator` |
| Family | Kids & parents | `education` + parental controls |
| Student | School & university | `education` |
| Developer | Coders | `developer` |
| Travel | On the go | `lite` power profile + auto-VPN on untrusted Wi-Fi |
| Simple | Seniors & low vision | `standard` + large text, high contrast, screen reader |
