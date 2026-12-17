#!/usr/bin/env bash
# Build the in-place update bundle published next to each ISO.
#   make_overlay.sh VERSION OUTDIR
# Produces OUTDIR/luminos-overlay.tar.gz, overlay-manifest.json, luminos-upgrade.sh (and .sig if LUMINOS_UPDATE_KEY_PEM is set).
set -euo pipefail
V=$1; OUT=$2; HERE=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$OUT"; W=$(mktemp -d)
cp -a "$HERE/overlay/airootfs/." "$W/"
mkdir -p "$W/etc/luminos" "$W/usr/share/luminos/blocklist"
echo "$V" > "$W/etc/luminos/overlay-version"
if [[ -n "${BLOCKLIST_HOSTS:-}" && -s "$BLOCKLIST_HOSTS" ]]; then
  python3 "$HERE/tools/blocklist/make_rules.py" "$BLOCKLIST_HOSTS" "$W/usr/share/luminos/blocklist/rules.json" "$W/usr/share/luminos/blocklist/domains.txt"
fi
tar -C "$W" --owner=0 --group=0 -czf "$OUT/luminos-overlay.tar.gz" .
SHA=$(sha256sum "$OUT/luminos-overlay.tar.gz" | cut -d' ' -f1)
python3 - "$V" "$SHA" "$OUT" "$HERE" <<'PY'
import json, os, sys, time
v, sha, out, here = sys.argv[1:5]
notes = []
nf = os.path.join(here, "tools/release/NOTES.txt")
if os.path.exists(nf):
    notes = [l.strip().lstrip("-* ").strip() for l in open(nf) if l.strip() and not l.startswith("#")]
size = round(os.path.getsize(os.path.join(out, "luminos-overlay.tar.gz")) / 1048576, 1)
m = {"version": int(v), "file": "luminos-overlay.tar.gz", "sha256": sha, "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
     "size_mb": size, "notes": notes}
if os.environ.get("PREVIEW_URL"):
    m["preview"] = os.environ["PREVIEW_URL"]
json.dump(m, open(os.path.join(out, "overlay-manifest.json"), "w"))
PY
cp "$HERE/tools/release/luminos-upgrade.sh" "$OUT/luminos-upgrade.sh"
if [[ -n "${LUMINOS_UPDATE_KEY_PEM:-}" ]]; then
  python3 - "$OUT/luminos-overlay.tar.gz" <<'PY'
import os, sys
from cryptography.hazmat.primitives.serialization import load_pem_private_key
k = load_pem_private_key(os.environ["LUMINOS_UPDATE_KEY_PEM"].encode(), None)
open(sys.argv[1] + ".sig", "wb").write(k.sign(open(sys.argv[1], "rb").read()))
PY
fi
rm -rf "$W"; echo "overlay $V: $(du -h "$OUT/luminos-overlay.tar.gz" | cut -f1)"
