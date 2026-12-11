# Pipeline check: boot, wait for the desktop/setup, move the mouse, open a terminal.
wait(6); shot("menu"); key("ret"); mark("boot")
ok = until_bright(150, 420, "wait"); mark(f"bright={ok}")
move(400, 300, 1); move(1500, 800, 1); shot("mouse")
key("esc"); wait(2); run("konsole", 5); type_("echo hello from the recording; uname -a\n"); wait(3); shot("konsole")
