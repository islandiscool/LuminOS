#!/usr/bin/env bash
# Migration 001: bring systems installed from the early builds in line with the current ones.
# Runs as root once, after the new files are in place. Safe to run twice.
set -u
# ad/tracker blocking: the weekly updater timer was never enabled on early installs, and nothing was seeded
systemctl enable luminos-blocklist.timer >/dev/null 2>&1 || true
if ! grep -q '>>> LuminOS blocklist' /etc/hosts 2>/dev/null; then
  /usr/local/bin/luminos-blocklist-update --seed >/dev/null 2>&1 || true
fi
# Wi-Fi radio check at boot
systemctl enable luminos-wifi-doctor.service >/dev/null 2>&1 || true
# the old auto-brightness script asked for an admin password every few seconds; stop any copy that is still running
pkill -x lumin-autobright 2>/dev/null || true
exit 0
