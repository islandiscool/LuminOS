# Diagnostics: send logs to the serial port (which the recorder keeps) instead of the screen.
wait(6); key("ret"); ok = until_bright(150, 420, "wait"); mark(f"bright={ok}")
key("alt", "f4"); wait(4)
def diag(cmd, label, settle=6):
    run(f"sh -c \"( echo ==== {label}; {cmd} ) 2>&1 | sudo -n tee -a /dev/ttyS0 >/dev/null\"", settle)
diag("kscreen-doctor -o", "screens")
diag("qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.loadedEffects | tr '\\n' ' '", "loaded effects")
diag("qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.listOfEffects | grep -i lumin", "known effects")
diag("qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect luminos-unfold", "load unfold")
diag("qdbus6 org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.shortcutNames | grep -i -n lumin", "shortcuts")
diag("journalctl --user -b --no-pager | grep -iE 'unfold|luminos-unfold|qml|scripted|effect' | tail -60", "kwin log")
diag("ls -la /usr/share/kwin/effects/ /usr/share/kwin/effects/luminos-unfold/contents/ui", "files")
key("meta_l", "d"); wait(2); run("luminos-unfold", 0.2); wait(4); shot("unfold")
diag("journalctl --user -b --no-pager --since '-1min' | tail -30", "after play")
