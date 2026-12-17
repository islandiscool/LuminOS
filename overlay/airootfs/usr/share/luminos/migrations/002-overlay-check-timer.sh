#!/usr/bin/env bash
# Existing installs: check for LuminOS fixes daily (installs by itself only if updates are signed).
systemctl enable --now luminos-overlay-check.timer >/dev/null 2>&1 || true
