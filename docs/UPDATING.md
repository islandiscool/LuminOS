# Updating an installed LuminOS without reinstalling

Systems installed from an early build do not have the updater, so run this once:

    curl -fsSL https://github.com/islandiscool/LuminOS/releases/latest/download/luminos-upgrade.sh | sudo bash

It downloads the newest LuminOS files, checks the checksum, takes a snapshot (roll back from the boot menu or with `snapper rollback`), and installs them. Accounts, passwords, files and disk encryption are not touched. Log out and back in afterwards.
After that, Settings > Updates (or `sudo luminos-update`) also updates LuminOS itself every week.

Honest limits: this updates LuminOS' own apps, scripts, themes and settings. Changes to the boot image (for example the i915 initramfs change for the ThinkPad) only reach a system when its initramfs is rebuilt, which `luminos-update` does when the kernel updates. Updates are not cryptographically signed until a signing key is added to the repository secrets, so the trust root is the project's GitHub account over HTTPS.
