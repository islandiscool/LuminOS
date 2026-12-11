# Install tour (screen-size aware): boot the live USB, go through setup, install with the graphical
# installer, restart into the installed system, sign in, run setup for the new account.
mark("boot: firmware"); wait(5); key("ret"); mark("boot: chose LuminOS")
ok = until_bright(150, 420, "wait-setup"); mark(f"setup visible={ok}")
from PIL import Image
W, H = Image.open(shot("size")).size; mark(f"screen {W}x{H}")
wait(8); key("ret"); wait(5)
for _ in range(2): key("ret"); wait(4.5)            # language, region
key("ret"); wait(5); key("ret"); wait(6)            # keyboard, network (network scan can be slow)
type_("Alex Rivera"); wait(1.5); key("ret"); wait(4.5)
for _ in range(3): key("ret"); wait(4.5)            # look, layout, privacy
key("spc"); wait(1.5); key("ret"); mark("live setup done"); wait(25); key("esc"); wait(2); key("esc"); wait(3)

mark("install: start"); run("Install LuminOS", 8); shot("inst-welcome"); wait(3); key("ret"); wait(4); shot("inst-disk"); wait(2.5); key("ret"); wait(2.5)
key("ctrl", "a"); type_("Alex Rivera"); wait(.8); key("tab"); wait(.3); key("tab"); type_("luminos"); key("tab"); type_("luminos"); wait(1.2); shot("inst-account"); key("ret"); wait(3)
shot("inst-confirm"); wait(3)
ex, ey = (1301, 797) if W >= 1900 else (981, 657)
click(ex, ey); mark("install: running"); wait(12); shot("inst-progress")
t_inst = time.time(); wait(120)
while time.time() - t_inst < 1200:
    p = shot("installing")
    if brightness(p) < 25: break
    key("ret"); wait(15)
mark("install: restarting")
mark("installed: boot"); wait(12)
# the disk is encrypted; with no TPM in this VM it asks for the passphrase at startup. Type it a few times
# across the early-boot window (the prompt appears a little after power-on).
for _ in range(6): shot("i-unlock"); type_("luminos\n", 7); wait(6)
mark("unlock typed"); shot("i-boot")
ok = until_bright(60, 300, "i-wait-login"); mark(f"login visible={ok}"); wait(6); shot("i-login")
type_("luminos\n", 6); mark("installed: logged in"); wait(5)
ok = until_bright(150, 240, "i-wait-setup"); mark(f"i-setup visible={ok}")
wait(8); key("ret"); wait(5)
for _ in range(2): key("ret"); wait(4.5)
key("ret"); wait(5); key("ret"); wait(6); key("ret"); wait(4.5)
for _ in range(3): key("ret"); wait(4.5)
key("spc"); wait(1.5); key("ret"); mark("installed: setup done")
wait(20); shot("i-desktop"); key("esc"); wait(2); key("esc"); wait(3)
run("About This PC", 6); shot("i-about"); wait(5); key("alt", "f4"); wait(2)
# the new Settings app: walk down the sidebar
run("Settings", 6); shot("i-settings"); mark("settings")
names = {2: "display", 5: "appearance", 8: "security", 11: "drivers"}
for i in range(1, 15):
    key("down"); wait(1.6)
    if i in names: wait(1.5); shot(f"i-settings-{names[i]}")
shot("i-settings-end"); key("alt", "f4"); wait(2)
run("Phone", 7); shot("i-phone"); mark("phone"); wait(3); key("alt", "f4"); wait(2)
# the redesigned LuminOS apps
run("Lumix", 7); shot("i-lumix"); mark("lumix"); type_("what is the date\n", 9); wait(3); shot("i-lumix-ask"); wait(2); key("alt", "f4"); wait(2)
run("Dashboard", 7); shot("i-dash"); mark("dashboard"); wait(5); key("alt", "f4"); wait(2)
run("Lumin Store", 7); shot("i-store"); mark("store"); wait(5); key("alt", "f4"); wait(2)
# what the driver step did
run("kate /var/log/luminos-drivers.log", 7); shot("i-driverlog"); wait(3); key("ctrl", "q"); wait(3)
# the lid animations: close, a moment dark, open (the same code the lid runs; a VM has no lid)
mark("unfold: cycle"); run("luminos-unfold --cycle", 0)
for i in range(13): shot(f"u{i:02d}"); wait(0.5)        # closing film, about 6 s
wait(1.5)
for i in range(13): shot(f"o{i:02d}"); wait(0.5)        # opening film, about 6 s
wait(2); shot("i-after-cycle")
# dark mode: the same desktop, glass dock and apps in dark
run("lumin-darkmode on", 8); shot("i-dark-desktop"); run("Settings", 6); shot("i-dark-settings"); key("alt", "f4"); wait(2)
run("lumin-darkmode off", 8)
mark("outro"); move(640, 400, 1.5); wait(6); shot("final")
