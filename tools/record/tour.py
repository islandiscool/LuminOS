#!/usr/bin/env python3
"""Drive a LuminOS live session in QEMU and log what happens, for the review/trailer recordings.

Keyboard goes in over QMP (send-key). The mouse is the real X pointer moved with xdotool over the
QEMU window, so the guest's own cursor shows in the recording. Every step is logged with its time
(seconds since recording start) to timeline.tsv, and a screendump is saved at each checkpoint.
"""
import json, os, socket, subprocess, sys, time, math

T0 = float(os.environ.get("REC_T0", time.time()))
OUT = os.environ.get("OUT", "rec")
os.makedirs(f"{OUT}/shots", exist_ok=True)
LOG = open(f"{OUT}/timeline.tsv", "a", buffering=1)


class QMP:
    def __init__(self, path):
        for _ in range(100):
            try:
                self.s = socket.socket(socket.AF_UNIX); self.s.connect(path); break
            except OSError:
                time.sleep(.2)
        self.f = self.s.makefile("rwb")
        self.f.readline(); self.cmd("qmp_capabilities")

    def cmd(self, name, **args):
        self.f.write((json.dumps({"execute": name, "arguments": args} if args else {"execute": name}) + "\n").encode()); self.f.flush()
        while True:
            r = json.loads(self.f.readline())
            if "return" in r or "error" in r:
                return r


q = QMP("/tmp/qmp")
now = lambda: time.time() - T0
def mark(label): LOG.write(f"{now():.2f}\t{label}\n"); print(f"[{now():7.1f}] {label}", flush=True)
def wait(s): time.sleep(s)

SH = {**{c: c for c in "abcdefghijklmnopqrstuvwxyz0123456789"}, " ": "spc", "-": "minus", ".": "dot", "/": "slash", ",": "comma",
      ";": "semicolon", "=": "equal", "'": "apostrophe", "\n": "ret", "\t": "tab", "\\": "backslash", "`": "grave_accent", "[": "bracket_left", "]": "bracket_right"}
SHIFT = {"_": "minus", ":": "semicolon", "|": "backslash", ">": "dot", "<": "comma", '"': "apostrophe", "~": "grave_accent", "!": "1", "@": "2", "#": "3",
         "$": "4", "%": "5", "^": "6", "&": "7", "*": "8", "(": "9", ")": "0", "+": "equal", "?": "slash", "{": "bracket_left", "}": "bracket_right"}

def key(*names, hold=90):
    q.cmd("send-key", keys=[{"type": "qcode", "data": n} for n in names], **{"hold-time": hold})

def type_(text, cps=11):
    for ch in text:
        if ch.isupper(): key("shift", ch.lower())
        elif ch in SHIFT: key("shift", SHIFT[ch])
        elif ch in SH: key(SH[ch])
        time.sleep(1 / cps * (0.7 + 0.6 * ((hash(ch) % 7) / 7)))

def shot(name):
    p = os.path.abspath(f"{OUT}/shots/{int(now()):05d}-{name}.png")
    q.cmd("screendump", filename=p, format="png"); mark(f"shot {name}")
    return p

def brightness(p):
    try:
        from PIL import Image, ImageStat
        return ImageStat.Stat(Image.open(p).convert("L").resize((160, 90))).mean[0]
    except Exception:
        return -1

POS = [960, 540]
def move(x, y, dur=0.6):
    """Glide the pointer like a hand would: eased, slightly curved."""
    x0, y0 = POS; n = max(6, int(dur * 60))
    for i in range(1, n + 1):
        t = i / n; e = t * t * (3 - 2 * t)
        bow = math.sin(math.pi * t) * 0.06 * math.hypot(x - x0, y - y0)
        xi = x0 + (x - x0) * e; yi = y0 + (y - y0) * e - bow * 0.5
        subprocess.run(["xdotool", "mousemove", str(int(xi)), str(int(yi))]); time.sleep(dur / n)
    POS[:] = [x, y]

def click(x=None, y=None, dur=0.6):
    if x is not None: move(x, y, dur)
    time.sleep(.12); subprocess.run(["xdotool", "click", "1"]); time.sleep(.1)

def run(cmd, settle=4):
    """Open KRunner (Alt+F2), type a command or app name, press Enter."""
    key("alt", "f2"); wait(1.2); type_(cmd); wait(.8); key("ret"); wait(settle)

def until_bright(lo, timeout, name):
    t = time.time()
    while time.time() - t < timeout:
        b = brightness(shot(name))
        if b >= lo: return True
        wait(8)
    return False

def serial_has(token):
    try:
        return token in open(f"{OUT}/serial.log", errors="ignore").read()
    except OSError:
        return False

def wait_serial(token, timeout, every=10, name="wait"):
    """Wait for a line the guest wrote to the serial port (we echo MARK lines there from the terminal)."""
    t = time.time()
    while time.time() - t < timeout:
        if serial_has(token): mark(f"serial {token}"); return True
        time.sleep(every)
        if every >= 10: shot(name)
    mark(f"serial {token} TIMEOUT"); return False

def term(cmd, token=None, timeout=60, cps=14):
    """Type a command in the focused terminal; with a token, tell the serial port when it has finished."""
    if token:
        type_(f"{cmd}; echo {token} $? | sudo -n tee /dev/ttyS0 >/dev/null\n", cps)
        return wait_serial(token, timeout, every=2)
    type_(cmd + "\n", cps)

SCRIPT = os.environ.get("TOUR", "full")
exec(open(os.path.join(os.path.dirname(__file__), f"tour_{SCRIPT}.py")).read())
mark("end")
try:
    q.cmd("quit")
except Exception:
    pass
