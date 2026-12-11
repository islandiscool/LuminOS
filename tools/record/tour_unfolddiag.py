# Lid animation check on the live session, with the latest scripts from the repo.
wait(6); key("ret"); ok = until_bright(150, 420, "wait"); mark(f"bright={ok}")
key("alt", "f4"); wait(4)
def diag(cmd, label, settle=6):
    run(f"sh -c \"( echo ==== {label}; {cmd} ) 2>&1 | sudo -n tee -a /dev/ttyS0 >/dev/null\"", settle)
diag("pgrep -af 'luminos-unfold|systemd-inhibit|gdbus'", "watcher")
diag("systemd-inhibit --list --no-pager", "inhibitors")
diag("grep -c ^Server /etc/pacman.d/mirrorlist; systemctl is-enabled reflector.service", "mirrors")
R = "https://raw.githubusercontent.com/islandiscool/LuminOS/main/overlay/airootfs"
diag(f"sudo -n curl -fsSL -o /usr/local/bin/luminos-unfold {R}/usr/local/bin/luminos-unfold && sudo -n chmod +x /usr/local/bin/luminos-unfold && sudo -n curl -fsSL -o /usr/share/luminos/unfold/Unfold.qml {R}/usr/share/luminos/unfold/Unfold.qml && echo fetched", "fetch", 10)
mark("cycle"); run("luminos-unfold --cycle", 0)
for i in range(16): shot(f"c{i:02d}"); wait(0.15)
wait(4); shot("after-cycle")
diag("journalctl --user -b --no-pager --since '-2min' | grep -iE 'qml|unfold|spectacle' | tail -30", "log")
wait(3)
