#!/usr/bin/env bash
# Adds a "LuminOS To Go" boot entry next to each normal one. It boots the same system,
# but stores every change (files, apps, settings) on the USB partition labelled LUMINOS_TOGO.
set -euo pipefail
P="$1"; OPT="cow_label=LUMINOS_TOGO cow_spacesize=4G"
# systemd-boot (UEFI)
for f in "$P"/efiboot/loader/entries/*.conf; do
  [[ -f "$f" ]] || continue
  grep -q archisobasedir "$f" || continue
  grep -qi -e accessib -e speech "$f" && continue
  out="${f%.conf}-togo.conf"
  sed -e "s/^title .*/title    LuminOS To Go (keeps your files and changes)/" \
      -e "/^options/ s/cow_spacesize=[^ ]*//g" \
      -e "/^options/ s/  */ /g" \
      -e "/^options/ s/\$/ $OPT/" "$f" > "$out"
  break
done
# syslinux (BIOS): copy the first LABEL block
for f in "$P"/syslinux/*.cfg; do
  grep -q '^LABEL' "$f" && grep -q archisobasedir "$f" || continue
  awk -v opt="$OPT" '
    /^LABEL/ { n++ } n==1 { blk = blk $0 "\n" } { print }
    END { if (blk != "") { sub(/LABEL [^\n]*/, "LABEL luminos-togo", blk); sub(/MENU LABEL [^\n]*/, "MENU LABEL LuminOS To Go (keeps your files and changes)", blk);
          gsub(/cow_spacesize=[^ \n]*/, "", blk); sub(/APPEND [^\n]*/, "&  " opt, blk); printf "\n%s", blk } }' "$f" > "$f.new" && mv "$f.new" "$f"
  break
done
# GRUB: copy the first menuentry block
for f in "$P"/grub/grub.cfg "$P"/grub/loopback.cfg; do
  [[ -f "$f" ]] || continue
  awk -v opt="$OPT" '
    { print }
    /^menuentry/ && !done { grab=1 } grab { blk = blk $0 "\n" } grab && /^}/ { grab=0; done=1 }
    END { if (blk != "") { sub(/menuentry "[^"]*"/, "menuentry \"LuminOS To Go (keeps your files and changes)\"", blk);
          gsub(/cow_spacesize=[^ \n]*/, "", blk); gsub(/archisobasedir=[^ \n]*/, "& " opt, blk); printf "\n%s", blk } }' "$f" > "$f.new" && mv "$f.new" "$f"
done
