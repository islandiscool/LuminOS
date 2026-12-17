#!/usr/bin/env bash
# LuminOS ISO builder.
# Run on Arch Linux (or in an Arch container, see README.md) as root.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="${WORK:-/tmp/luminos-work}"
OUT="${OUT:-$HERE/out}"
PROFILE="$WORK/profile"

if [[ $EUID -ne 0 ]]; then
  echo "Run as root: sudo ./build.sh" >&2
  exit 1
fi

pacman -Sy --needed --noconfirm archiso

rm -rf "$WORK"
mkdir -p "$WORK" "$OUT"

# 1. Start from Arch's official live-ISO profile.
cp -r /usr/share/archiso/configs/releng "$PROFILE"

# 2. LuminOS uses NetworkManager, so drop releng's networkd/iwd autostarts.
rm -f "$PROFILE"/airootfs/etc/systemd/system/multi-user.target.wants/{iwd.service,systemd-networkd.service}
rm -f "$PROFILE"/airootfs/etc/systemd/system/sockets.target.wants/systemd-networkd.socket
rm -f "$PROFILE"/airootfs/etc/systemd/system/systemd-networkd-wait-online.service.wants/* 2>/dev/null || true

# 3. Lay the LuminOS files on top.
cp -a "$HERE/overlay/airootfs/." "$PROFILE/airootfs/"

# Ad/tracker blocklist: built into the image so blocking works on first boot, offline.
# The build FAILS if the list is missing or nearly empty, so "protection" can never ship as an empty file.
BL="$PROFILE/airootfs/usr/share/luminos/blocklist"; mkdir -p "$BL"
curl -fsSL --retry 3 --max-time 120 https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts -o "$WORK/hosts.src"
python3 "$HERE/tools/blocklist/make_rules.py" "$WORK/hosts.src" "$BL/rules.json" "$BL/domains.txt"
mkdir -p "$PROFILE/airootfs/etc/systemd/system/timers.target.wants"
ln -sf /etc/systemd/system/luminos-blocklist.timer "$PROFILE/airootfs/etc/systemd/system/timers.target.wants/luminos-blocklist.timer"
test "$(wc -l < "$BL/domains.txt")" -ge 10000
grep -vxE 'clonezilla|partimage|fsarchiver|cloud-init|archinstall|edk2-shell|irssi|lftp|lynx|mc|nmap|tcpdump|wvdial|xl2tpd|pptpclient|vpnc|ndisc6|darkhttpd|livecd-sounds|grml-zsh-config|tmux|screen|mmc-utils|bcachefs-tools|nilfs-utils|jfsutils|xfsprogs|f2fs-tools|udftools|hyperv|open-vm-tools|virtualbox-guest-utils-nox|qemu-guest-agent|man-pages|man-db|vim' \
  "$PROFILE/packages.x86_64" > "$PROFILE/packages.trim" && mv "$PROFILE/packages.trim" "$PROFILE/packages.x86_64"
cat "$HERE/packages.luminos" >> "$PROFILE/packages.x86_64"
sort -u -o "$PROFILE/packages.x86_64" "$PROFILE/packages.x86_64"

# 4. Branding + file permissions.
sed -i \
  -e 's/^iso_name=.*/iso_name="luminos"/' \
  -e 's/^iso_label=.*/iso_label="LUMINOS_$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y%m)"/' \
  -e 's/^iso_publisher=.*/iso_publisher="LuminOS"/' \
  -e 's/^iso_application=.*/iso_application="LuminOS Live"/' \
  "$PROFILE/profiledef.sh"
sed -i '/^file_permissions=(/a\  ["/etc/sudoers.d/liveuser"]="0:0:440"\n  ["/usr/local/bin/luminos-live-setup"]="0:0:755"\n  ["/usr/local/bin/luminos-wallpaper"]="0:0:755"\n  ["/usr/local/bin/luminos-widget"]="0:0:755"\n  ["/usr/local/bin/lumin"]="0:0:755"\n  ["/usr/local/bin/luminos-update"]="0:0:755"\n  ["/usr/local/bin/luminos-install"]="0:0:755"\n  ["/usr/local/bin/luminos-run-windows"]="0:0:755"\n  ["/usr/local/bin/luminos-open-mac"]="0:0:755"\n  ["/usr/local/bin/luminos-blocklist-update"]="0:0:755"\n  ["/usr/local/bin/luminos-wifi-doctor"]="0:0:755"\n  ["/usr/local/bin/lumin-palm"]="0:0:755"\n  ["/usr/local/bin/lumin-run"]="0:0:755"\n  ["/usr/local/bin/luminos-android"]="0:0:755"\n  ["/usr/local/bin/luminos-overlay-update"]="0:0:755"\n  ["/usr/local/bin/luminos-update"]="0:0:755"\n  ["/usr/local/bin/luminos-edition"]="0:0:755"\n  ["/usr/local/bin/luminos-to-go"]="0:0:755"\n  ["/usr/local/bin/lumin-cloud"]="0:0:755"\n  ["/usr/local/bin/luminos-copy-to-usb"]="0:0:755"\n  ["/usr/local/bin/luma-guard"]="0:0:755"\n  ["/usr/local/bin/luma-guard-ransomware"]="0:0:755"\n  ["/usr/local/bin/luminos-firstboot"]="0:0:755"\n  ["/usr/local/bin/luma-guard-notify"]="0:0:755"\n  ["/usr/local/bin/luminos-drivers"]="0:0:755"\n  ["/usr/local/bin/luminos-layout"]="0:0:755"\n  ["/usr/local/bin/luminos-migrate"]="0:0:755"\n  ["/usr/local/bin/lumin-welcome"]="0:0:755"\n  ["/usr/local/bin/luminos-optimize"]="0:0:755"\n  ["/usr/local/bin/luminos-fold"]="0:0:755"\n  ["/usr/local/bin/luminos-onboarding"]="0:0:755"\n  ["/usr/local/bin/lumin-vpn"]="0:0:755"\n  ["/usr/local/bin/luminos-legal"]="0:0:755"\n  ["/usr/local/bin/lumin-emoji"]="0:0:755"\n  ["/usr/local/bin/lumix"]="0:0:755"\n  ["/usr/local/bin/lumin-store"]="0:0:755"\n  ["/usr/local/bin/lumin-turbo"]="0:0:755"\n  ["/usr/local/bin/luminos-harden"]="0:0:755"\n  ["/usr/local/bin/lumin-scan"]="0:0:755"\n  ["/usr/local/bin/lumin-vpn-app"]="0:0:755"\n  ["/usr/local/bin/lumin-webapp"]="0:0:755"\n  ["/usr/local/bin/lumin-glass"]="0:0:755"\n  ["/usr/local/bin/lumin-rewind"]="0:0:755"\n  ["/usr/local/bin/luminos-boot-chime"]="0:0:755"\n  ["/usr/local/bin/lumin-download-watch"]="0:0:755"\n["/usr/local/bin/lumin-about"]="0:0:755"\n["/usr/local/bin/lumin-phone"]="0:0:755"\n["/usr/local/bin/lumin-autobright"]="0:0:755"\n["/usr/local/bin/lumin-news"]="0:0:755"\n["/usr/local/bin/lumin-island"]="0:0:755"\n["/usr/local/bin/lumin-biometric"]="0:0:755"\n["/usr/local/bin/lumin-themes"]="0:0:755"\n["/usr/local/bin/lumin-messages"]="0:0:755"\n["/usr/local/bin/lumin-dash"]="0:0:755"\n["/usr/local/bin/lumin-parity"]="0:0:755"\n["/usr/local/bin/lumin-yt"]="0:0:755"\n["/usr/local/bin/lumin-browser"]="0:0:755"\n["/usr/local/bin/lumin-feature"]="0:0:755"\n["/usr/local/bin/lumin-suggest"]="0:0:755"\n["/usr/local/bin/lumin-appgen"]="0:0:755"\n["/usr/local/bin/lumin-darkmode"]="0:0:755"\n["/usr/local/bin/lumin-trust"]="0:0:755"\n["/usr/local/bin/luminos-setup"]="0:0:755"\n  ["/usr/share/kio/servicemenus/luminos-copy-to-usb.desktop"]="0:0:755"\n  ["/usr/share/kio/servicemenus/luminos-run-windows-app.desktop"]="0:0:755"' \
  "$PROFILE/profiledef.sh"

# 5. Boot animation: Plymouth in the initramfs + "quiet splash" on every boot entry.
sed -i 's/ kms / /; s/ memdisk / /; s/ archiso_pxe_[a-z]*//g; s/\(HOOKS=(.*\bmodconf\b\)/\1 plymouth/' "$PROFILE/airootfs/etc/mkinitcpio.conf.d/archiso.conf"
# Intel graphics up before Plymouth. Without early KMS the splash draws on the firmware's small framebuffer
# (this is the likely cause of the "boot screen is too small" report on the ThinkPad L440). i915 only, to keep the ISO under 2 GiB.
CONF="$PROFILE/airootfs/etc/mkinitcpio.conf.d/archiso.conf"
if grep -q '^MODULES=' "$CONF"; then sed -i 's/^MODULES=(\(.*\))/MODULES=(\1 i915)/' "$CONF"; else echo 'MODULES=(i915)' >> "$CONF"; fi
grep -rlZ 'archisobasedir=' "$PROFILE/efiboot" "$PROFILE/grub" "$PROFILE/syslinux" 2>/dev/null \
  | xargs -0 -r sed -i '/archisobasedir=/{/accessibility\|splash/!s/$/ quiet splash loglevel=3/}'

# 5a. Animated bootloader: default Plymouth theme + GRUB graphical theme.
#     Plymouth theme + plymouthd.conf ship in the overlay; set it as default.
if [[ -d "$PROFILE/airootfs/usr/share/plymouth/themes/luminos" ]]; then
  echo 'default_plymouth_theme="luminos"' >> "$PROFILE/profiledef.sh" 2>/dev/null || true
fi
# Point the live archiso GRUB menu at the LuminOS theme (gfxterm + background).
for g in "$PROFILE"/grub/grub.cfg; do   # GRUB only — systemd-boot entries are not GRUB scripts
  [[ -f "$g" ]] || continue
  grep -q 'themes/luminos' "$g" || sed -i '1i if [ -s /boot/grub/themes/luminos/theme.txt ]; then insmod gfxterm; insmod png; set gfxmode=auto; terminal_output gfxterm; set theme=/boot/grub/themes/luminos/theme.txt; fi' "$g" 2>/dev/null || true
done
# Installed-system GRUB defaults (calamares/installer carries the overlay's /etc).
if [[ -f "$PROFILE/airootfs/etc/default/grub.luminos" ]]; then
  cat "$PROFILE/airootfs/etc/default/grub.luminos" >> "$PROFILE/airootfs/etc/default/grub" 2>/dev/null || true
fi

# 5b. LuminOS To Go boot entries (persistent USB).
"$HERE/tools/add-togo-entries.sh" "$PROFILE"

# 5d. Every program in /usr/local/bin is executable, even ones not listed above.
for f in "$PROFILE"/airootfs/usr/local/bin/* "$PROFILE"/airootfs/usr/local/lib/luminos/setup-system "$PROFILE"/airootfs/etc/skel/Desktop/*.desktop; do
  rel="${f#"$PROFILE"/airootfs}"
  grep -q "\"$rel\"" "$PROFILE/profiledef.sh" || sed -i "/^file_permissions=(/a\\  [\"$rel\"]=\"0:0:755\"" "$PROFILE/profiledef.sh"
done

# 5c. Boot menu names: say LuminOS, not "Arch Linux install medium" (UEFI, BIOS and GRUB menus).
grep -rlZ 'Arch Linux' "$PROFILE/efiboot" "$PROFILE/grub" "$PROFILE/syslinux" 2>/dev/null | xargs -0 -r sed -i \
  -e 's/Arch Linux install medium (\(x86_64, \)\?\(UEFI\|BIOS\)\?[^)]*) with speech/LuminOS (accessibility: screen reader)/' \
  -e 's/Arch Linux install medium (\(x86_64, \)\?\(UEFI\|BIOS\)\?[^)]*)/LuminOS/' \
  -e 's/Arch Linux install medium/LuminOS/' -e 's/Arch Linux/LuminOS/'

# 6. Optional premium extras from the AUR (rounded windows, Mac-style buttons, better blur).
if [[ "${WITH_AUR:-1}" == "1" ]]; then
  "$HERE/tools/build-aur.sh" "$WORK/aur-repo" && {
    for f in pacman.conf; do
      printf '\n[luminos-extras]\nSigLevel = Optional TrustAll\nServer = file://%s\n' "$WORK/aur-repo" >> "$PROFILE/$f"
    done
    cat "$HERE/packages.aur" >> "$PROFILE/packages.x86_64"
  } || echo "AUR extras failed to build, continuing without them."
fi

# 5e. Keep the ISO small enough to be one download (GitHub caps files at 2 GiB): skip manuals and help pages,
#     and firmware that only data-centre hardware uses (server network cards, NVIDIA Hopper/A100/Jetson,
#     AMD Instinct, Intel QAT). No laptop or desktop needs these.
sed -i '/^\[options\]/a NoExtract = usr/share/help/* usr/share/doc/* usr/share/man/* usr/share/info/* usr/share/gtk-doc/*\nNoExtract = usr/lib/firmware/mellanox/* usr/lib/firmware/mrvl/prestera/* usr/lib/firmware/qed/* usr/lib/firmware/bnx2x/* usr/lib/firmware/liquidio/* usr/lib/firmware/netronome/* usr/lib/firmware/qat_* usr/lib/firmware/intel/qat/*\nNoExtract = usr/lib/firmware/nvidia/gh100/* usr/lib/firmware/nvidia/ga100/* usr/lib/firmware/nvidia/gb100/* usr/lib/firmware/nvidia/gb102/* usr/lib/firmware/nvidia/tegra*\nNoExtract = usr/lib/firmware/amdgpu/aldebaran* usr/lib/firmware/amdgpu/arcturus* usr/lib/firmware/amdgpu/gc_9_4_3* usr/lib/firmware/amdgpu/gc_9_4_4* usr/lib/firmware/amdgpu/psp_13_0_6* usr/lib/firmware/amdgpu/psp_13_0_14* usr/lib/firmware/amdgpu/sdma_4_4_2* usr/lib/firmware/amdgpu/vcn_4_0_3*\nNoExtract = usr/lib/firmware/ath10k/QCA99X0/* usr/lib/firmware/ath10k/QCA9984/* usr/lib/firmware/ath10k/QCA4019/* usr/lib/firmware/ath11k/IPQ*/* usr/lib/firmware/ath11k/QCN9074/* usr/lib/firmware/ath12k/QCN9274/* usr/lib/firmware/ath12k/IPQ*/* usr/lib/firmware/mediatek/mt7996/* usr/lib/firmware/mediatek/mt7986* usr/lib/firmware/mediatek/mt7981* usr/lib/firmware/mediatek/mt7988* usr/lib/firmware/intel/ice/* usr/lib/firmware/intel/vpu/*\nNoExtract = usr/share/locale/* !usr/share/locale/en* !usr/share/locale/ar* !usr/share/locale/de* !usr/share/locale/es* !usr/share/locale/fr* !usr/share/locale/hi* !usr/share/locale/it* !usr/share/locale/ja* !usr/share/locale/ko* !usr/share/locale/nl* !usr/share/locale/pl* !usr/share/locale/pt* !usr/share/locale/ru* !usr/share/locale/tr* !usr/share/locale/zh* !usr/share/locale/locale.alias\nNoExtract = usr/share/qt6/translations/* !usr/share/qt6/translations/*_en* !usr/share/qt6/translations/*_ar* !usr/share/qt6/translations/*_de* !usr/share/qt6/translations/*_es* !usr/share/qt6/translations/*_fr* !usr/share/qt6/translations/*_hi* !usr/share/qt6/translations/*_it* !usr/share/qt6/translations/*_ja* !usr/share/qt6/translations/*_ko* !usr/share/qt6/translations/*_nl* !usr/share/qt6/translations/*_pl* !usr/share/qt6/translations/*_pt* !usr/share/qt6/translations/*_ru* !usr/share/qt6/translations/*_tr* !usr/share/qt6/translations/*_zh*' "$PROFILE/pacman.conf"

# 6a. multilib (needed by Wine for Windows apps, and by Steam).
sed -i '/^#\[multilib\]/,/^#Include/ s/^#//' "$PROFILE/pacman.conf"

# 6b. Edition: standard (default), pro (creative + dev) or gaming.
EDITION="${EDITION:-standard}"
if [[ "$EDITION" != standard ]]; then
  if [[ -f "$HERE/packages.$EDITION" ]]; then cat "$HERE/packages.$EDITION" >> "$PROFILE/packages.x86_64";
  else echo "Unknown EDITION=$EDITION (flavors: standard pro gaming creator developer privacy lite education enterprise)"; exit 1; fi
fi
sed -i "s/^iso_name=.*/iso_name=\"luminos-$EDITION\"/" "$PROFILE/profiledef.sh"
mkdir -p "$PROFILE/airootfs/usr/share/luminos/editions"
cp "$HERE/packages.pro" "$PROFILE/airootfs/usr/share/luminos/editions/pro.txt"
cp "$HERE/packages.gaming" "$PROFILE/airootfs/usr/share/luminos/editions/gaming.txt"
echo "$EDITION" > "$PROFILE/airootfs/etc/luminos-edition"

# 7. Security & OSINT toolkit: the "security" edition, or WITH_SECURITY=1 on any edition.
if [[ "${WITH_SECURITY:-0}" == "1" && "$EDITION" != security ]]; then
  cat "$HERE/packages.security" >> "$PROFILE/packages.x86_64"
fi

# 8. Optional: thousands more tools from BlackArch (WITH_BLACKARCH=1). Makes a very large ISO.
if [[ "${WITH_BLACKARCH:-0}" == "1" ]]; then
  if [[ ! -f /etc/pacman.d/blackarch-mirrorlist ]]; then
    echo "==> Setting up the BlackArch repository on this build machine"
    curl -fsSLO https://blackarch.org/strap.sh
    echo "    Check strap.sh against the SHA1 on https://blackarch.org/downloads.html#install-repo if you like."
    bash strap.sh
    rm -f strap.sh
  fi
  printf '\n[blackarch]\nInclude = /etc/pacman.d/blackarch-mirrorlist\n' >> "$PROFILE/pacman.conf"
  { echo blackarch-keyring; echo blackarch-mirrorlist; grep -v '^#' "$HERE/blackarch.groups"; } >> "$PROFILE/packages.x86_64"
fi

# 8b. Icons: WhiteSur (macOS-style, GPL-3.0, by vinceliuice) in its purple variant,
#     fetched at build time and installed with our own copy step (no upstream script run).
WS="$WORK/whitesur"; WSD="$PROFILE/airootfs/usr/share/icons/WhiteSur-purple"
if git clone --depth 1 https://github.com/vinceliuice/WhiteSur-icon-theme.git "$WS" 2>/dev/null; then
  mkdir -p "$WSD/status"
  cp "$WS/src/index.theme" "$WSD/" && sed -i 's/WhiteSur/WhiteSur-purple/g' "$WSD/index.theme"
  sed -i 's/^Inherits=.*/Inherits=breeze,hicolor/' "$WSD/index.theme"
  cp -r "$WS"/src/{actions,animations,apps,categories,devices,emotes,emblems,mimes,places,preferences} "$WSD/"
  cp -r "$WS"/src/status/{16,22,24,32,symbolic} "$WSD/status/"
  cp -r "$WS"/plasma/* "$WSD/" 2>/dev/null || true
  cp "$WS"/colors/color-purple/*.svg "$WSD/places/scalable/"
  rm -f "$WSD"/places/scalable/user-trash{,-full}-dark.svg
  cp -r "$WS"/links/{actions,apps,categories,devices,emotes,emblems,mimes,places,status,preferences} "$WSD/"
  cp "$WS/COPYING" "$WSD/COPYING"
  echo "   installed WhiteSur-purple icons"
else
  echo "   WhiteSur icons unavailable, keeping Breeze"
  sed -i 's/^Theme=WhiteSur-purple$/Theme=breeze/' "$PROFILE/airootfs/etc/xdg/kdeglobals"
fi

# 8c. Plasma style + Qt widget style: WhiteSur KDE (GPL-3.0, by vinceliuice) — rounded, translucent
#     panels and rounded, Mac-like controls inside apps (via Kvantum). Copied by us; their install.sh is not run.
WSK=$(mktemp -d)
if git clone -q --depth 1 https://github.com/vinceliuice/WhiteSur-kde.git "$WSK/kde" 2>/dev/null; then
  A="$PROFILE/airootfs/usr/share"
  mkdir -p "$A/plasma/desktoptheme" "$A/Kvantum"
  for v in WhiteSur WhiteSur-dark; do
    cp -r "$WSK/kde/plasma/desktoptheme/$v" "$A/plasma/desktoptheme/"
    cp -r "$WSK/kde/plasma/desktoptheme/"{icons,weather} "$A/plasma/desktoptheme/$v/" 2>/dev/null || true
  done
  # the light style ships a dark colour palette; without it the panels follow the system's light/dark colours
  rm -f "$A/plasma/desktoptheme/WhiteSur/colors"
  cp -r "$WSK/kde/Kvantum/WhiteSur" "$A/Kvantum/"
  cp "$WSK/kde/LICENSE" "$A/Kvantum/WhiteSur/COPYING-WhiteSur-kde" 2>/dev/null || true
  # window title bars: WhiteSur's Aurorae decoration (red/yellow/green buttons on the left), light and dark,
  # assembled the way its install script does it
  for c in "" "-dark"; do
    T="$A/aurorae/themes/WhiteSur$c"; mkdir -p "$T"
    cp -r "$WSK/kde/aurorae/main/WhiteSur$c/." "$T/"
    cp "$WSK/kde/aurorae/common/assets$c/"*.svg "$T/"
    cp "$WSK/kde/aurorae/"{metadata.desktop,metadata.json} "$T/"
    cp "$WSK/kde/aurorae/main/WhiteSur${c}rc" "$T/WhiteSur${c}rc"
    sed -i "s/WhiteSur/WhiteSur$c/g" "$T/metadata.desktop" "$T/metadata.json"
  done
  # the dock and menu bar: LuminOS's own frosted-glass panel (blurred desktop behind a translucent pane)
  PNL=$(mktemp -d); python3 "$HERE/tools/theme/make_panel.py" "$PNL" >/dev/null
  for v in "WhiteSur:light" "WhiteSur-dark:dark"; do
    T="$A/plasma/desktoptheme/${v%%:*}"; c=${v##*:}
    mkdir -p "$T/widgets" "$T/translucent/widgets" "$T/solid/widgets"
    gzip -9c "$PNL/panel-$c.svg"       > "$T/widgets/panel-background.svgz"
    gzip -9c "$PNL/panel-$c.svg"       > "$T/translucent/widgets/panel-background.svgz"
    gzip -9c "$PNL/panel-$c-solid.svg" > "$T/solid/widgets/panel-background.svgz"
    # KWin blurs what's behind the glass
    grep -q '^\[BlurBehindEffect\]' "$T/plasmarc" 2>/dev/null || printf '\n[BlurBehindEffect]\nenabled=true\n' >> "$T/plasmarc"
  done
  rm -rf "$PNL"
  echo "WhiteSur KDE style added"
else
  echo "WhiteSur KDE not reachable; keeping Breeze"
  sed -i 's/^widgetStyle=kvantum/widgetStyle=Breeze/' "$PROFILE/airootfs/etc/xdg/kdeglobals"
  sed -i 's/^name=WhiteSur$/name=default/' "$PROFILE/airootfs/etc/xdg/plasmarc"
fi
rm -rf "$WSK"

# 9. Drop anything the repositories don't have, so one renamed package can't break the build.
pacman --config "$PROFILE/pacman.conf" -Sy >/dev/null
tmp="$(mktemp)"
while read -r pkg; do
  [[ -z "$pkg" || "$pkg" == \#* ]] && continue
  if pacman --config "$PROFILE/pacman.conf" -Sp --print-format '%n' "$pkg" &>/dev/null; then
    echo "$pkg" >> "$tmp"
  else
    echo "   skipping unavailable package: $pkg"
  fi
done < "$PROFILE/packages.x86_64"
sort -u "$tmp" > "$PROFILE/packages.x86_64"; rm -f "$tmp"

# 10. Build.
mkarchiso -v -w "$WORK/build" -o "$OUT" "$PROFILE"
echo
echo "Done. ISO is in: $OUT"
