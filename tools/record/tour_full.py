# The full review tour: boot the live USB → setup → desktop → apps → measurements → Lumin Unfold
# → install to the virtual disk → reboot into the installed system → log in → setup for the new user.
mark("boot: firmware")
wait(5); shot("menu"); wait(2); key("ret"); mark("boot: chose LuminOS")
wait(18); shot("splash")
ok = until_bright(150, 420, "wait-setup"); mark(f"setup visible={ok}")

# ---------- setup (live session) ----------
wait(6); mark("setup: hello"); wait(6); key("ret"); wait(2.5)
mark("setup: language"); key("down"); wait(.8); key("down"); wait(.8); key("up"); wait(.8); key("up"); wait(1.2); shot("s-language"); key("ret"); wait(2.4)
mark("setup: region"); type_("United St"); wait(1.8); shot("s-region"); key("ret"); wait(2.4)
mark("setup: keyboard"); type_("Hello, LuminOS"); wait(1.6); shot("s-keyboard"); key("ret"); wait(3.5)
mark("setup: network"); shot("s-network"); wait(2); key("ret"); wait(2.4)
mark("setup: name"); type_("Alex Rivera"); wait(1.2); click(942, 565); wait(.8); click(1014, 565); wait(.8); click(870, 565); wait(.6); shot("s-name"); key("ret"); wait(2.4)
mark("setup: look"); click(960, 483); wait(2.6); shot("s-look-dark"); click(795, 483); wait(2); click(942, 591); wait(1.4); click(870, 591); wait(1.2); key("ret"); wait(2.4)
mark("setup: layout"); shot("s-layout"); wait(2.4); key("ret"); wait(2.4)
mark("setup: privacy"); shot("s-privacy"); wait(3); key("ret"); wait(2.4)
mark("setup: finish"); wait(2); key("spc"); wait(1.4); shot("s-finish"); key("ret")
mark("setup: applying"); wait(4); shot("s-done"); wait(10)
mark("after setup"); shot("after-setup"); wait(5); shot("after-setup2"); key("esc"); wait(1.5); key("esc"); wait(3)

# ---------- desktop ----------
mark("desktop"); shot("desktop"); move(300, 300, 1.2); wait(1.5)
move(560, 1040, 1.0)
for x in range(560, 1380, 40): move(x, 1045, 0.12)
wait(1); move(960, 560, 1.0); shot("dock"); wait(2)

mark("app: files"); run("dolphin", 6); shot("files"); wait(4); key("ctrl", "q"); wait(2.5)
mark("app: settings"); run("systemsettings", 8); shot("settings"); wait(5); key("ctrl", "q"); wait(2.5)
mark("app: store"); run("lumin-webapp open file:///usr/share/luminos/store/index.html", 9); shot("store"); wait(5); key("alt", "f4"); wait(2.5)
mark("app: dashboard"); run("lumin-dash", 10); shot("dash"); wait(5); key("ctrl", "q"); wait(3)
mark("app: lumix"); run("lumix", 9); shot("lumix"); wait(4); key("alt", "f4"); wait(3)
mark("app: browser"); run("firefox", 12); key("ctrl", "l"); wait(1); type_("github.com/islandiscool/LuminOS\n"); wait(12); shot("browser"); wait(4); key("ctrl", "q"); wait(3)

# ---------- terminal: real numbers ----------
mark("terminal"); run("konsole", 5); shot("konsole")
term("clear; fastfetch", "M-FETCH", 30); wait(4); shot("fastfetch")
term("clear; free -h; echo; df -h / | tail -1; echo; uptime; systemd-analyze | head -1", "M-NUMS", 30); wait(5); shot("numbers")
term("clear; lumin-darkmode on", "M-DARK", 40); wait(5); shot("dark"); term("clear; lumin-darkmode off", "M-LIGHT", 40); wait(4)
mark("unfold"); type_("sleep 3; luminos-unfold\n"); wait(.6); key("meta_l", "d"); wait(6); shot("unfold-after"); wait(2); key("meta_l", "d"); wait(2)
term("clear; luma-guard status", "M-GUARD", 60); wait(5); shot("guard")

# ---------- install to the virtual disk ----------
mark("install: start"); type_("clear; lsblk -d -o NAME,SIZE,TYPE | grep -v loop\n"); wait(3); shot("disks")
type_("sudo luminos-install /dev/vda; echo M-INSTALL $? | sudo -n tee /dev/ttyS0 >/dev/null\n"); wait(5); shot("install-1")
type_("/dev/vda\n"); wait(2); type_("Alex Rivera\n"); wait(1.5); type_("alex\n"); wait(1.5)
type_("luminos\n"); wait(1); type_("luminos\n"); wait(1.5); type_("\n"); wait(4); shot("install-2")
wait_serial("M-INSTALL", 1800, every=20, name="installing"); shot("install-done"); wait(4)
mark("install: reboot"); type_("sudo reboot\n"); wait(8)

# ---------- the installed system ----------
mark("installed: boot"); wait(20); shot("i-boot")
ok = until_bright(60, 300, "i-wait-login"); mark(f"login visible={ok}"); wait(6); shot("i-login")
type_("luminos\n", 6); mark("installed: logged in"); wait(5)
ok = until_bright(150, 240, "i-wait-setup"); mark(f"i-setup visible={ok}")
wait(5); key("ret"); wait(2.5); key("ret"); wait(2.5); type_("United St"); wait(1); key("ret"); wait(2.5); key("ret"); wait(3); key("ret"); wait(2.5)
key("ret"); wait(2.5); key("ret"); wait(2.5); key("ret"); wait(2.5); key("ret"); wait(2.5); key("spc"); wait(1); key("ret")
wait(14); shot("i-desktop"); key("esc"); wait(2); key("esc"); wait(3)
run("konsole", 5); term("clear; fastfetch; systemd-analyze | head -1", "M-IFETCH", 40); wait(6); shot("i-fetch")
type_("exit\n"); wait(3)
mark("outro"); move(960, 540, 1.5); wait(6); shot("final")
