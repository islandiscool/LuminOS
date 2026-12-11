# The full review tour: boot the live USB → setup → desktop → apps → measurements → Lumin Unfold
# → install to the virtual disk → reboot into the installed system → log in → setup for the new user.
mark("boot: firmware")
wait(5); shot("menu"); wait(2); key("ret"); mark("boot: chose LuminOS")
wait(18); shot("splash")
ok = until_bright(150, 420, "wait-setup"); mark(f"setup visible={ok}")
# the VM screen starts at 1280x800; switch it to 1080p before recording the setup (cut from the edit)
run("kscreen-doctor output.Virtual-1.mode.1920x1080@60", 6); shot("res")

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

# ---------- about this PC, activity monitor, dark mode, Lumin Unfold ----------
mark("app: about"); run("kinfocenter", 8); shot("about"); wait(5); key("ctrl", "q"); wait(2.5)
mark("app: activity"); run("plasma-systemmonitor", 9); shot("activity"); wait(6); key("ctrl", "q"); wait(2.5)
mark("dark mode"); run("lumin-darkmode on", 6); shot("dark"); wait(3); run("dolphin", 5); shot("dark-files"); wait(3); key("ctrl", "q"); wait(2)
run("lumin-darkmode off", 6); wait(2)
mark("unfold"); key("meta_l", "d"); wait(2); run("luminos-unfold", 0.2); wait(1.2); shot("unfold-mid"); wait(2); shot("unfold-after"); wait(2)
mark("unfold again"); run("luminos-unfold", 0.2); wait(4)

# ---------- install to the virtual disk (graphical installer) ----------
mark("install: start"); run("luminos-installer", 8); shot("inst-welcome"); wait(2); key("ret"); wait(4); shot("inst-disk"); wait(2); key("ret"); wait(2.5)
type_("Alex Rivera"); wait(.6); key("tab"); wait(.3); key("tab"); type_("luminos"); key("tab"); type_("luminos"); wait(1); shot("inst-account"); key("ret"); wait(3)
shot("inst-confirm"); wait(2); key("tab"); wait(.3); key("tab"); wait(.5); key("ret"); mark("install: running"); wait(10); shot("inst-progress")
t_inst = time.time(); wait(240)
# Enter does nothing while it installs; on the done screen it presses "Restart now". The screen going dark = restarting.
while time.time() - t_inst < 2700:
    p = shot("installing")
    if brightness(p) < 25: break
    key("ret"); wait(20)
mark("install: restarting")

# ---------- the installed system ----------
mark("installed: boot"); wait(20); shot("i-boot")
ok = until_bright(60, 300, "i-wait-login"); mark(f"login visible={ok}"); wait(6); shot("i-login")
type_("luminos\n", 6); mark("installed: logged in"); wait(5)
ok = until_bright(150, 240, "i-wait-setup"); mark(f"i-setup visible={ok}")
wait(5); key("ret"); wait(2.5); key("ret"); wait(2.5); type_("United St"); wait(1); key("ret"); wait(2.5); key("ret"); wait(3); key("ret"); wait(2.5)
key("ret"); wait(2.5); key("ret"); wait(2.5); key("ret"); wait(2.5); key("ret"); wait(2.5); key("spc"); wait(1); key("ret")
wait(14); shot("i-desktop"); key("esc"); wait(2); key("esc"); wait(3)
run("kinfocenter", 8); shot("i-about"); wait(5); key("ctrl", "q"); wait(2)
mark("outro"); move(960, 540, 1.5); wait(6); shot("final")
