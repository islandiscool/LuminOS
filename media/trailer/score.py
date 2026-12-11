import numpy as np, wave, os
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; D = 177.0; N = int(SR * D); rng = np.random.default_rng(11)
MUS = np.zeros((2, N)); SFX = np.zeros((2, N)); VO = np.zeros((2, N))
def put(buf, sig, start, gl=1.0, gr=None):
    gr = gl if gr is None else gr; s = int(start * SR)
    if s < 0: sig = sig[-s:]; s = 0
    if s >= N: return
    sig = sig[:N - s]; buf[0, s:s + len(sig)] += sig * gl; buf[1, s:s + len(sig)] += sig * gr
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def env(n, a, r):
    e = np.ones(n); ai = max(1, int(a * SR)); ri = max(1, int(r * SR))
    e[:ai] = np.linspace(0, 1, ai) ** 2; e[-ri:] *= np.linspace(1, 0, ri) ** 1.5; return e
def tt(n): return np.arange(n) / SR
def saw(f, n, ph=0.0): return 2 * ((tt(n) * f + ph) % 1) - 1
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
def ir(sec=3.6, damp=2.2, seed=1):
    r = np.random.default_rng(seed); n = int(sec * SR); e = np.exp(-tt(n) * damp)
    return np.stack([lp(r.standard_normal(n), 6000) * e, lp(r.standard_normal(n), 6000) * e]) * 0.06
IR = ir()
def verb(x, wet=0.35):
    out = np.stack([fftconvolve(x[0], IR[0])[:N], fftconvolve(x[1], IR[1])[:N]])
    return x * (1 - wet) + out * wet

# ---------- pads: a slow minor progression that opens to major at the finale ----------
def pad(notes, start, dur, amp=0.05, cut=900, a=2.5, r=3.0):
    n = int(dur * SR); sig = np.zeros(n)
    for m in notes:
        f = NOTE(m)
        for d, ph in ((-0.004, 0.1), (0.0, 0.5), (0.0045, 0.8)): sig += saw(f * (1 + d), n, ph)
    sig = lp(sig / (3 * len(notes)), cut, 2) * env(n, a, r) * amp
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * tt(n))
    put(MUS, sig, start, 0.8 + 0.2 * 0.5, 1.0); return sig
PROG = [([50, 57, 62, 65], 0, 13), ([46, 53, 58, 62], 13, 10.5),            # Dm  Bb
        ([41, 48, 57, 60], 26.5, 12), ([48, 55, 60, 64], 38.5, 11.5),       # F   C
        ([50, 57, 62, 65], 50, 11), ([46, 53, 62, 65], 61, 10), ([41, 53, 57, 60], 71, 9.5), ([48, 55, 60, 67], 80.5, 10.5),
        ([50, 57, 62, 69], 91, 10.5), ([46, 58, 62, 65], 101.5, 10), ([43, 55, 62, 70], 111.5, 8.5), ([41, 57, 60, 65], 120, 10),
        ([45, 57, 61, 64], 130, 7.5),                                           # A (dominant) into the montage
        ([50, 62, 65, 69], 137, 10.2), ([46, 58, 62, 65], 147.5, 8.5),
        ([50, 57, 62, 66, 69], 156, 21)]                                         # D major — the resolve
for notes, s, d in PROG:
    big = s >= 137
    pad(notes, s - 0.4, d + 1.6, amp=0.07 if big else 0.05, cut=1600 if big else (700 if s < 50 else 1100), a=1.2 if s > 26 else 3, r=2.2)

# ---------- sub / braams / hits ----------
def braam(start, root=38, dur=4.5, amp=0.32):
    n = int(dur * SR); t = tt(n); sig = np.zeros(n)
    for m, g in ((root, 1), (root + 12, 0.7), (root + 7, 0.45), (root + 19, 0.25)):
        f = NOTE(m); sig += g * (saw(f * 0.997, n) + saw(f * 1.003, n, 0.3))
    cut = 300 + 2600 * np.exp(-t * 1.4)
    out = np.zeros(n); step = 2400
    for i in range(0, n, step): out[i:i + step] = lp(sig, float(cut[i]), 2)[i:i + step]
    out = np.tanh(out * 1.6) * env(n, 0.03, dur * 0.7) * amp
    put(MUS, out, start)
def sub(start, f0=55, dur=2.2, amp=0.55):
    n = int(dur * SR); t = tt(n); f = f0 * (1 + 1.5 * np.exp(-t * 18)); ph = 2 * np.pi * np.cumsum(f) / SR
    put(MUS, np.sin(ph) * np.exp(-t * 2.0) * amp, start)
def hit(start, amp=0.5):  # cinematic impact: sub + noise crack + metallic ring
    sub(start, 48, 2.6, amp)
    n = int(1.2 * SR); t = tt(n); x = rng.standard_normal(n)
    put(MUS, bp(x, 80, 2500) * np.exp(-t * 7) * amp * 0.5, start)
    put(MUS, np.sin(2 * np.pi * 523 * t) * np.sin(2 * np.pi * 1.7 * 523 * t) * np.exp(-t * 3) * amp * 0.08, start)
def taiko(start, amp=0.45):
    n = int(0.9 * SR); t = tt(n); f = 70 * (1 + 0.8 * np.exp(-t * 30))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) + bp(rng.standard_normal(n), 100, 900) * np.exp(-t * 25) * 0.6
    put(MUS, s * amp, start)
def riser(start, dur, amp=0.22):
    n = int(dur * SR); t = tt(n) / dur; x = rng.standard_normal(n); out = np.zeros(n); k = 40
    for i in range(k):
        a, b = i * n // k, (i + 1) * n // k; fc = 300 + 7000 * (i / k) ** 2
        out[a:b] = bp(x, fc * 0.6, min(fc * 1.6, 20000))[a:b]
    sh = sum(np.sin(2 * np.pi * np.cumsum(NOTE(m) * (1 + t ** 2)) / SR) for m in (62, 69, 74)) / 3
    put(MUS, (out * 0.8 + sh * 0.25) * t ** 2.2 * amp, start)
def reverse_swell(end, dur=2.0, amp=0.2):
    n = int(dur * SR); x = lp(rng.standard_normal(n), 3000) * (tt(n) / dur) ** 3
    put(MUS, x * amp, end - dur)

braam(13.25, 38, 5.0, 0.20)
reverse_swell(23.2, 2.6, 0.35); braam(23.25, 38, 6.0, 0.42); hit(23.25, 0.7)
hit(26.5, 0.35)
reverse_swell(50.0, 2.0, 0.25); hit(50.0, 0.55); braam(50.0, 38, 4, 0.22)
for s in (60.6, 70.2, 80.0, 90.6, 101.4, 111.2, 119.6, 129.8): hit(s, 0.32); reverse_swell(s, 1.0, 0.12)
riser(132.0, 5.0, 0.32)
for i, s in enumerate((137.0, 139.4, 141.8, 144.2)): hit(s, 0.55 + 0.08 * i); braam(s, 38 if i % 2 == 0 else 34, 2.4, 0.26 + 0.04 * i)
# silence-drop before the close, then the lid thud
sub(154.2, 42, 2.0, 0.45)
riser(155.6, 3.6, 0.22); reverse_swell(159.2, 3.0, 0.35); hit(159.2, 0.8); braam(159.2, 38, 7.0, 0.34)
braam(161.4, 50, 9.0, 0.18)

# ---------- pulse: a driving ostinato through act III (100 bpm 8ths), building ----------
BPM = 100; e8 = 60 / BPM / 2
def pluck(m, n=int(0.35 * SR), amp=0.06):
    t = tt(n); f = NOTE(m); s = (saw(f, n) + saw(f * 1.005, n, 0.4)) / 2
    return lp(s, 1800) * np.exp(-t * 9) * amp
pat = [62, 69, 74, 69, 65, 69, 74, 77]
t0 = 50.0; k = 0
while t0 < 136.8:
    root_shift = {0: 0, 1: -4, 2: -9, 3: -2}[int((t0 - 50) // 10.4) % 4]
    build = 0.4 + 0.6 * min(1, (t0 - 50) / 80)
    put(MUS, pluck(pat[k % 8] + root_shift, amp=0.05 * build), t0, 0.7 if k % 2 else 1.0, 1.0 if k % 2 else 0.7)
    if k % 4 == 0 and t0 > 60: taiko(t0, 0.18 * build)
    if k % 8 == 6 and t0 > 90: taiko(t0, 0.12 * build)
    t0 += e8; k += 1
# montage: double-time toms
t0 = 137.0
while t0 < 146.8: taiko(t0, 0.25); t0 += e8
# ---------- piano: sparse motif in the dark open, and again at the end ----------
def piano(m, start, amp=0.12, dur=3.5):
    n = int(dur * SR); t = tt(n); f = NOTE(m)
    s = sum(np.sin(2 * np.pi * f * h * t) * (0.6 ** (h - 1)) * np.exp(-t * (1.2 + h * 0.8)) for h in range(1, 6))
    s *= (1 - np.exp(-t * 400)); put(MUS, s * amp, start, 0.9, 1.0)
for m, s in ((74, 1.2), (69, 3.0), (77, 4.6), (76, 7.2), (74, 8.6), (69, 10.4), (65, 11.6)): piano(m, s, 0.10)
for m, s in ((74, 162.0), (78, 163.4), (81, 164.8), (86, 167.0)): piano(m, s, 0.08, 5)

# ---------- sound design ----------
def swoosh(start, dur=0.6, amp=0.18, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); t = np.arange(n) / n; out = np.zeros(n); k = 24
    for i in range(k):
        a, b = i * n // k, (i + 1) * n // k; fc = 500 + 5000 * (t[a] if up else 1 - t[a]); out[a:b] = lp(x, fc)[a:b]
    put(SFX, out * np.sin(np.pi * t) ** 1.5 * amp, start, 0.8, 1.0)
def click(start, amp=0.14):
    n = int(0.03 * SR); put(SFX, hp(rng.standard_normal(n), 2500) * np.exp(-tt(n) * 220) * amp, start)
def tick(start, amp=0.08, f=2400):
    n = int(0.08 * SR); t = tt(n); put(SFX, np.sin(2 * np.pi * f * t) * np.exp(-t * 60) * amp, start)
def pop(start, amp=0.07, f=700):
    n = int(0.15 * SR); t = tt(n); fr = f * (1 + 0.6 * np.exp(-t * 40))
    put(SFX, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 25) * amp, start)
# laptop: hinge creak/slide and lid thud
n = int(5.6 * SR); put(SFX, bp(rng.standard_normal(n), 300, 1400) * env(n, 1.5, 1.5) * 0.02, 13.3)
swoosh(20.8, 2.4, 0.22)                                   # the push into the screen
for i in range(26): tick(28.6 + i * 0.15, 0.015, 1800)  # GRUB bar
# real LuminOS boot chime
w = wave.open('assets/chime.wav'); ch = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).astype(np.float32) / 32768
if w.getframerate() != SR:
    idx = np.arange(0, len(ch), w.getframerate() / SR); ch = np.stack([np.interp(idx, np.arange(len(ch)), ch[:, c]) for c in range(ch.shape[1])], 1)
s = int(36.0 * SR); e = min(N, s + len(ch)); SFX[0, s:e] += ch[:e - s, 0] * 0.75; SFX[1, s:e] += ch[:e - s, -1] * 0.75
for i in range(6): click(43.1 + i * 0.24, 0.10)
swoosh(44.8, 1.2, 0.2)
for i in range(13): pop(52.0 + i * 0.07, 0.035, 600 + i * 40)
swoosh(51.0, 0.8, 0.10)
for s in (63.15, 67.3, 86.8, 112.85, 123.4, 131.0): click(s, 0.12)
for s in (60.6, 71.4, 75.0, 77.3, 80.0, 82.2, 87.6, 90.6, 101.4, 111.6, 119.6, 121.6, 124.4, 129.8): swoosh(s - 0.15, 0.55, 0.09)
for i in range(25): tick(103.2 + i * 0.14, 0.02, 1500 + i * 30)
tick(107.2, 0.08, 1320); tick(107.32, 0.08, 1760)            # safe
tick(86.5, 0.07, 1568); tick(86.62, 0.07, 2093)             # installed
swoosh(113.2, 1.6, 0.16)                                     # dark reveal
for i in range(len("Yes! I'll bring dessert.")): click(125.6 + i * 0.066, 0.035)
for i in range(len('Why is my laptop running hot?')): click(92.2 + i * 0.09, 0.03)
swoosh(127.6, 0.9, 0.12)
# rewind: reverse tape whirr
n = int(3.6 * SR); t = tt(n); fr = 200 + 900 * np.sin(np.pi * t / 3.6)
put(SFX, np.sin(2 * np.pi * np.cumsum(fr) / SR) * 0.03 * np.sin(np.pi * t / 3.6) + bp(rng.standard_normal(n), 800, 4000) * 0.03 * np.sin(np.pi * t / 3.6), 131.0)
n = int(4.0 * SR); put(SFX, bp(rng.standard_normal(n), 250, 1200) * env(n, 1.0, 1.5) * 0.02, 149.6)  # lid closing

# ---------- voice ----------
VOD = 'vo'
starts = {l.split('\t')[0]: float(l.split('\t')[1]) for l in open('vo/lines.tsv') if l.strip()}
for k, s in starts.items():
    w = wave.open(f'{VOD}/vo_{k}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    put(VO, x * 0.9, s)
VOv = verb(VO, 0.18)

# ---------- mix: duck music under the voice ----------
mus = verb(MUS, 0.35); sfx = verb(SFX, 0.2)
lev = np.abs(VO[0]); k = int(0.25 * SR); lev = np.convolve(lev, np.ones(k) / k, 'same')
duck = 1 - 0.55 * np.clip(lev / 0.03, 0, 1)
duck = np.convolve(duck, np.ones(int(0.2 * SR)) / int(0.2 * SR), 'same')
mix = mus * duck + sfx + VOv * 1.0
mix *= np.minimum(1, tt(N) / 0.5)[None]; mix[:, -int(2.5 * SR):] *= np.linspace(1, 0, int(2.5 * SR)) ** 2
mix = np.tanh(mix * 1.1) / 1.1
pk = np.abs(mix).max(); mix = mix / pk * 0.89
out = (mix.T * 32767).astype(np.int16)
w = wave.open('score_mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', pk)
