#!/usr/bin/env bash
# Builds the optional AUR extras into a local package repo for the ISO.
# Usage: tools/build-aur.sh REPO_DIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
REPO="$1"
mkdir -p "$REPO"
pacman -S --needed --noconfirm base-devel git
id aurbuild &>/dev/null || useradd -m aurbuild
echo "aurbuild ALL=(ALL) NOPASSWD: /usr/bin/pacman" > /etc/sudoers.d/aurbuild
built=0
while read -r pkg; do
  [[ -z "$pkg" || "$pkg" == \#* ]] && continue
  echo "==> Building $pkg"
  if sudo -u aurbuild bash -c "cd ~ && rm -rf '$pkg' && git clone --depth 1 https://aur.archlinux.org/$pkg.git && cd '$pkg' && makepkg -s --noconfirm --needed"; then
    cp /home/aurbuild/"$pkg"/*.pkg.tar.zst "$REPO"/ && built=1
  else
    echo "!! $pkg failed; skipping it" >&2
  fi
done < "$HERE/packages.aur"
[[ $built == 1 ]] || exit 1
repo-add "$REPO/luminos-extras.db.tar.gz" "$REPO"/*.pkg.tar.zst
