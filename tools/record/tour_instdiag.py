# Install tour (screen-size aware): boot the live USB, go through setup, install with the graphical
# installer, restart into the installed system, sign in, run setup for the new account.
mark("boot: firmware"); wait(5); key("ret"); mark("boot: chose LuminOS")
ok = until_bright(150, 420, "wait-setup"); mark(f"setup visible={ok}")
from PIL import Image
W, H = Image.open(shot("size")).size; mark(f"screen {W}x{H}")
wait(4); key("ret"); wait(2.5)
for _ in range(2): key("ret"); wait(2.2)            # language, region
key("ret"); wait(3); key("ret"); wait(2.4)          # keyboard, network
type_("Alex Rivera"); wait(1); key("ret"); wait(2.4)
for _ in range(3): key("ret"); wait(2.2)            # look, layout, privacy
key("spc"); wait(1); key("ret"); mark("live setup done"); wait(16); key("esc"); wait(2); key("esc"); wait(3)

mark("install: start"); run("Install LuminOS", 8); shot("inst-welcome"); wait(3); key("ret"); wait(4); shot("inst-disk"); wait(2.5); key("ret"); wait(2.5)
key("ctrl", "a"); type_("Alex Rivera"); wait(.8); key("tab"); wait(.3); key("tab"); type_("luminos"); key("tab"); type_("luminos"); wait(1.2); shot("inst-account"); key("ret"); wait(3)
shot("inst-confirm"); wait(3)
ex, ey = (1301, 797) if W >= 1900 else (981, 657)
click(ex, ey); mark("install: running"); wait(12); shot("inst-progress")
t_inst = time.time(); wait(120)
while time.time() - t_inst < 2700:
    p = shot("installing")
    if brightness(p) < 25: break
    key("ret"); wait(15)
mark("install: restarting")
mark("installed: boot"); wait(150); shot("i-after-boot")
# text console: sign in and send the boot errors to the serial port
key("ctrl", "alt", "f3"); wait(4); shot("tty"); type_("alex\n"); wait(2); type_("luminos\n"); wait(4); shot("tty-in")
def rep(cmd, label):
    type_(f"( echo ==== {label}; {cmd} ) 2>&1 | sudo -S tee -a /dev/ttyS0 >/dev/null <<< luminos\n", 25); wait(6)
type_("echo luminos | sudo -S true\n"); wait(3)
rep("systemctl status sddm --no-pager -l | tail -30", "sddm")
rep("journalctl -b -p warning --no-pager | tail -80", "warnings")
rep("journalctl -b -u sddm --no-pager | tail -40", "sddm log")
rep("ls -la /usr/share/sddm/themes /etc/sddm.conf.d; cat /etc/sddm.conf.d/*", "sddm conf")
rep("systemctl --failed --no-pager; systemctl get-default; ls -la /etc/systemd/system/display-manager.service", "units")
rep("cat /proc/cmdline; lsmod | grep -i virtio | head", "boot")
shot("tty-done")
