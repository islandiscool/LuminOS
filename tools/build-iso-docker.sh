#!/usr/bin/env bash
# Build a real LuminOS .iso on ANY Linux machine that has Docker — you don't need
# Arch Linux yourself. It runs the actual archiso build inside an Arch container.
#
#   cd luminos && sudo tools/build-iso-docker.sh                 # standard edition
#   EDITION=pro    sudo tools/build-iso-docker.sh                # pro edition
#   EDITION=gaming sudo tools/build-iso-docker.sh
#   WITH_SECURITY=1 sudo tools/build-iso-docker.sh               # add the security toolkit
#
# The finished ISO lands in ./out/ . First build downloads a lot of packages, so
# give it time and disk (15 GB+ free) and a solid connection.
set -euo pipefail
cd "$(dirname "$0")/.."
command -v docker >/dev/null || { echo "Docker isn't installed. Install Docker, then run this again."; exit 1; }
[[ $EUID -eq 0 ]] || exec sudo -E "$0" "$@"
mkdir -p out
EDITION=${EDITION:-standard}; WITH_SECURITY=${WITH_SECURITY:-0}; WITH_BLACKARCH=${WITH_BLACKARCH:-0}
# EDITION=all builds standard + pro + gaming in one run.
if [[ "$EDITION" == all ]]; then EDS="standard pro gaming creator developer privacy lite education enterprise"; else EDS="$EDITION"; fi
echo "Building LuminOS ISO(s): [$EDS] (security=$WITH_SECURITY) inside an Arch container…"
docker run --rm --privileged \
  -v "$PWD":/luminos -w /luminos \
  -e EDS -e WITH_SECURITY -e WITH_BLACKARCH \
  archlinux:latest bash -c '
    set -e
    pacman -Sy --noconfirm archlinux-keyring >/dev/null
    pacman -S --noconfirm --needed archiso git sudo base-devel >/dev/null
    for ED in $EDS; do
      echo "===== building edition: $ED ====="
      EDITION="$ED" bash build.sh
    done
    cp -v out/*.iso /luminos/out/ 2>/dev/null || true
  '
echo
echo "Done. Your ISO is in: $PWD/out/"
ls -lh out/*.iso 2>/dev/null || echo "No ISO found — check the build log above for the failing step."
