# Feature parity: HarmonyOS, HyperOS, deepin/UOS/Kylin

LuminOS is Arch Linux + KDE Plasma 6. It is not an independent kernel and is not
compatible with HarmonyOS, HyperOS or UOS apps. This page lists what those systems
offer, what LuminOS has, and what is missing. Nothing here is copied from their code
or assets. Features that exist to report on users, or to hand data to a vendor or a
state, are out of scope on purpose.

Status labels: **Built** = code in the repo with tests or a clear working path.
**Built, unverified** = code exists but has not run on real hardware. **Planned** = not
started. **Out of scope** = deliberately not built.

## Multi-device

| Feature (system) | LuminOS | Status |
|---|---|---|
| Air-gesture grab and drop of a file between devices (HarmonyOS) | Palm Pickup (`lumin-palm`): open palm, fist to grab, open palm on the other device to drop. Paired, AES-256-GCM, local network only | Built. Logic unit-tested (11 tests). Camera loop and a real two-device drop are not hardware verified |
| Phone calls, texts, notifications on the PC (HarmonyOS, HyperOS, deepin) | Phone Link via KDE Connect and Bluetooth | Built, unverified on hardware |
| Control the phone from the PC and the PC from the phone | KDE Connect remote input plus scrcpy for Android | Built, unverified. iPhone cannot be controlled, Apple does not allow it |
| Shared clipboard and file send (all three) | KDE Connect | Built |
| Touch-to-share (HyperOS) | Not possible without NFC hardware on the PC | Planned for NFC-equipped laptops only |
| Phone apps in desktop windows (HyperOS, deepin) | Android apps via scrcpy window | Partial |
| Super Device / distributed soft bus (HarmonyOS) | No equivalent. Would need a distributed OS layer | Out of scope for an Arch base |
| Cross-device biometric unlock (HyperOS) | Not built | Planned, needs a design review before any unlock-by-other-device work |

## Interface

| Feature | LuminOS | Status |
|---|---|---|
| Service cards / widgets (HarmonyOS) | Plasma widgets | Built (Plasma) |
| Live activities (HarmonyOS Live Windows, HyperIsland) | Not built | Planned |
| Pull-down floating windows (HyperOS) | KWin tiling and quick-tile | Partial |
| Notification and control centre redesign (deepin, HyperOS) | Menu-bar plasmoids and Control Centre pane in Settings | Partial. Menu bar fixes await build 32 verification |
| Screen reader (Kylin) | Orca ships in Plasma | Built (upstream) |

## Privacy and security (the useful part of these systems)

| Feature | LuminOS | Status |
|---|---|---|
| Per-use permission prompts and access records (HarmonyOS) | Flatpak/Portal permissions and `lumin-vault` USB approval. A unified access log view is not built | Partial |
| One-time permissions | Portals already prompt per use for camera, screen, location | Built (upstream portals) |
| Find my device and remote wipe (HarmonyOS Star Flash) | Not built. Would need a server or a phone relay | Planned, opt-in only |
| Anti-peeping screen (HarmonyOS) | Not built | Planned |
| Security centre (deepin, Kylin) | Settings Security pane, firewall, USB approval, LUKS | Built |
| Ads and trackers blocked | Lumin Browser content blocker, 48,657 domains, hosts list | Built. Image build with it was not recorded yet |
| Local AI assistant (Celia, UOS AI) | Lumix, local only, no cloud | Built |

## Software

| Feature | LuminOS | Status |
|---|---|---|
| App store (all three) | Lumin Store | Built |
| Windows apps (UOS compatibility layers) | WinBoat (Windows in a container) | Built, unverified |
| Linux subsystem containers from the store (deepin Distrobox) | Distrobox is in the Arch repos, not exposed in Lumin Store | Planned |
| In-place updates | `luminos-overlay-update` plus pacman | Built. Tested on a fake root, not against a published release yet |

## Out of scope

- Telemetry to a vendor or a government, account-bound sign-in, ad services, remote content filtering by a third party, or anything that reports user activity.
- Claiming HarmonyOS, HyperOS or UOS app compatibility.
- An independent kernel. Writing one is a multi-year research project and is tracked separately.

## Next in order

1. Verify build 32 (menu bar, dock, setup, blocker) from its recording.
2. Access-record view in Settings built from journal and portal logs.
3. Distrobox entry in Lumin Store.
4. Find-my-device, opt-in, using the paired phone as the relay.
