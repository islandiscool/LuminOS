#!/usr/bin/env bash
# One-time upgrade for LuminOS installs that predate the built-in updater.
#   curl -fsSL https://github.com/islandiscool/LuminOS/releases/latest/download/luminos-upgrade.sh | sudo bash
# It downloads the newest LuminOS files, checks their checksum, takes a snapshot, and installs them.
# Your files, accounts, passwords and disk encryption are not touched. No reinstall needed.
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "Run with sudo."; exit 1; }
BASE="https://github.com/${LUMINOS_REPO:-islandiscool/LuminOS}/releases/latest/download"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
curl -fsSL --retry 3 "$BASE/overlay-manifest.json" -o "$T/m.json"
curl -fsSL --retry 3 "$BASE/luminos-overlay.tar.gz" -o "$T/o.tgz"
curl -fsSL "$BASE/luminos-overlay.tar.gz.sig" -o "$T/o.tgz.sig" 2>/dev/null || true
SHA=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["sha256"])' "$T/m.json")
mkdir -p "$T/x"; tar -C "$T/x" -xzf "$T/o.tgz" ./usr/local/bin/luminos-overlay-update
python3 "$T/x/usr/local/bin/luminos-overlay-update" --tarball "$T/o.tgz" --sha256 "$SHA" --sig "$T/o.tgz.sig"
echo "Done. Log out and back in."
