#!/usr/bin/env python3
"""LuminOS "Glass Mallet" sound theme. Every sound is synthesized here, with no samples.

Usage: python3 tools/make-sounds.py OUTDIR      (writes 48 kHz stereo WAVs)
Character: xylophone-style mallet strikes on glass, breathy whooshes, shimmering swells, airy reverb.
"""
import os, sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def T(sec):
    return np.arange(int(SR * sec)) / SR


def hz(note):
    names = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "G#": -1, "A": 0, "A#": 1, "B": 2}
    return 440 * 2 ** ((names[note[:-1]] + 12 * (int(note[-1]) - 4)) / 12)


def env(n, atk, dec):
    x = np.arange(n) / SR
    a = np.clip(x / max(atk, 1e-5), 0, 1)
    a = a * a * (3 - 2 * a)
    return a * np.exp(-x / dec)


def glass(f, dur=2.0, dec=0.9, atk=0.0015, bright=1.0, bass=1.0):
    """Glass mallet: a xylophone-style strike (bar partials + click) with a crystal ringing tail."""
    x = T(dur)
    out = np.zeros((len(x), 2))
    parts = ((1.0, 1.0, 0.6),            # bar fundamental
             (3.93, 0.30 * bright, 0.07),  # xylophone tuned partial: the "tock"
             (9.2, 0.07 * bright, 0.025),  # mallet click
             (2.0, 0.16 * bright, 1.1),    # glassy octave ring
             (1.0, 0.30, 1.0))             # long crystal sustain (beats against the bar)
    for k, (ratio, amp, dk) in enumerate(parts):
        e = env(len(x), atk if k < 3 else 0.006, dec * dk)
        for ch, det in ((0, -0.0011), (1, 0.0011)):
            d = det if k < 4 else det + 0.0016
            out[:, ch] += amp * e * np.sin(2 * np.pi * f * ratio * (1 + d) * x + ch * 0.6)
    # warm bass body two octaves down (with a touch of 2nd harmonic so laptop speakers still show it)
    fb = f / 4
    while fb > 200: fb /= 2
    eb = env(len(x), 0.004, dec * 0.45)
    body = (np.sin(2 * np.pi * fb * x) + 0.25 * np.sin(4 * np.pi * fb * x)) * eb * 0.55 * bass
    out += body[:, None]
    n = min(len(x), int(0.012 * SR))
    out[:n] += rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / (0.0025 * SR))[:, None] * 0.05 * bright
    return out


def boom(f0=95, f1=42, dur=1.6, dec=0.45):
    """Deep, soft sub hit: a sine that sweeps down, like a felt mallet on a big drum."""
    x = T(dur)
    fr = f1 + (f0 - f1) * np.exp(-x / 0.09)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * env(len(x), 0.003, dec)
    return np.stack([s, s], 1)


def sub(f, dur, atk=0.4, rel=1.2):
    """Sustained sub-bass note under a swell."""
    x = T(dur)
    s = (np.sin(2 * np.pi * f * x) + 0.2 * np.sin(4 * np.pi * f * x))
    a = np.clip(x / atk, 0, 1) ** 2
    r = np.clip((dur - x) / rel, 0, 1) ** 1.5
    s = s * a * r
    return np.stack([s, s], 1)


def bass(f, dur=1.2, dec=0.5, punch=1.0):
    """Warm bass: a sine that drops into pitch (punch), plus 2nd/3rd harmonics so laptop speakers still hear it."""
    x = T(dur)
    sweep = f * (1 + 0.9 * punch * np.exp(-x / 0.035))
    ph = 2 * np.pi * np.cumsum(sweep) / SR
    e = env(len(x), 0.003, dec)
    body = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    body = np.tanh(body * 1.6) / np.tanh(1.6)
    return np.stack([body * e, body * e], 1)


def onepole_sweep(sig, f_start, f_end, curve=1.0):
    """Lowpass whose cutoff glides from f_start to f_end (per-sample IIR)."""
    n = len(sig)
    fc = f_start * (f_end / f_start) ** (np.linspace(0, 1, n) ** curve)
    a = np.exp(-2 * np.pi * fc / SR)
    out = np.zeros_like(sig)
    y = np.zeros(sig.shape[1])
    for i in range(n):
        y = (1 - a[i]) * sig[i] + a[i] * y
        out[i] = y
    return out


def air(dur, f0=300, f1=6000, atk_frac=0.6, vol=1.0, curve=1.0):
    """Breathy whoosh: noise through a sweeping lowpass, swelling then fading."""
    n = int(SR * dur)
    w = rng.standard_normal((n, 2))
    w = onepole_sweep(w, f0, f1, curve)
    w = w - onepole_sweep(w, 120, 120)
    x = np.linspace(0, 1, n)
    shape = np.where(x < atk_frac, (x / atk_frac) ** 2, ((1 - x) / (1 - atk_frac)) ** 1.6)
    w *= shape[:, None]
    return w / (np.abs(w).max() + 1e-9) * vol


def pad(freqs, dur, atk, rel):
    x = T(dur)
    out = np.zeros((len(x), 2))
    for f in freqs:
        for k, det in enumerate((-0.005, -0.0015, 0.0015, 0.005)):
            ph = rng.uniform(0, 6.28)
            s = np.sin(2 * np.pi * f * (1 + det) * x + ph) + 0.18 * np.sin(4 * np.pi * f * (1 + det) * x + ph)
            p = (k / 3) * 2 - 1
            out[:, 0] += s * (1 - p) / 2
            out[:, 1] += s * (1 + p) / 2
    a = np.clip(x / atk, 0, 1) ** 2
    r = np.clip((dur - x) / rel, 0, 1) ** 1.4
    return out * (a * r)[:, None] / (len(freqs) * 2)


def shimmer(dur, base, n=14):
    """Cloud of tiny high glass sparkles."""
    out = np.zeros((int(SR * dur), 2))
    for _ in range(n):
        f = base * 2 ** (rng.integers(0, 3) + rng.choice([0, 4 / 12, 7 / 12, 11 / 12]))
        s = glass(f, 0.9, 0.25, 0.004, 0.4) * rng.uniform(0.15, 0.4)
        p = rng.uniform(-0.9, 0.9)
        s = s * np.array([[1 - max(p, 0), 1 + min(p, 0)]])
        i = int(rng.uniform(0, max(0.01, dur - 0.9)) * SR)
        j = min(len(out), i + len(s))
        out[i:j] += s[: j - i]
    return out


def reverb(sig, length=3.2, mix=0.38):
    n = int(length * SR)
    ir = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (length / 6.5))[:, None]
    ir = onepole_sweep(ir, 9000, 2500)
    ir[: int(0.02 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(0))
    L = len(sig) + n - 1
    nfft = 1 << (L - 1).bit_length()
    wet = np.stack([np.fft.irfft(np.fft.rfft(sig[:, c], nfft) * np.fft.rfft(ir[:, c], nfft), nfft)[:L] for c in (0, 1)], 1)
    dry = np.zeros_like(wet); dry[: len(sig)] = sig
    return dry * (1 - mix) + wet * mix * 1.6


def place(total, *items):
    out = np.zeros((int(SR * total), 2))
    for s, at, g in items:
        i = int(at * SR); j = min(len(out), i + len(s))
        out[i:j] += s[: j - i] * g
    return out


def finish(sig, peak_db=-2.0, fade=0.25):
    n = int(fade * SR)
    if len(sig) > n:
        sig[-n:] *= (np.linspace(1, 0, n) ** 2)[:, None]
    sig = np.tanh(sig * 1.1) / np.tanh(1.1)
    return sig * 10 ** (peak_db / 20) / (np.abs(sig).max() + 1e-9)


def pan(s, p):
    return s * np.array([[1 - max(p, 0), 1 + min(p, 0)]])


def motif(t0):
    """'LU - MIN - O - S!' in crystal, then an airy D major 9 swell blooms underneath."""
    return [
        (glass(hz("D5"), 2.2, 0.9), t0 + 0.00, 0.50),
        (bass(hz("D2"), 0.9, 0.22), t0 + 0.00, 0.55),
        (glass(hz("A5"), 2.2, 1.0), t0 + 0.18, 0.62),
        (bass(hz("A2"), 0.7, 0.16, 0.6), t0 + 0.18, 0.35),
        (glass(hz("F#5"), 2.2, 1.0), t0 + 0.50, 0.50),
        (glass(hz("D6"), 3.4, 1.6, 0.02), t0 + 0.67, 0.80),
        (bass(hz("D2"), 3.4, 1.1, 1.3), t0 + 0.67, 0.95),
        (bass(hz("D3"), 2.0, 0.5, 0.5), t0 + 0.67, 0.25),
        (glass(hz("A6"), 3.0, 1.3, 0.03, 0.5), t0 + 0.70, 0.22),
        (pad([hz("D3"), hz("A3"), hz("E4"), hz("F#4"), hz("C#5")], 3.6, 0.5, 2.4), t0 + 0.55, 1.0),
        (boom(110, 45, 1.8, 0.55), t0 + 0.67, 0.55),
        (sub(hz("D2"), 3.4, 0.25, 2.2), t0 + 0.62, 0.42),
        (sub(hz("A1"), 1.2, 0.1, 0.9), t0 + 0.0, 0.18),
        (air(2.2, 2500, 9000, 0.35), t0 + 0.6, 0.10),
        (shimmer(2.4, hz("D6")), t0 + 0.75, 0.6),
    ]


S = {}


def desktop_login():
    """Synced to the splash: pieces fly in on a rising breath, lock in as glass droplets, then the motif."""
    items = [(air(2.0, 250, 7000, 0.75, curve=0.8), 0.0, 0.32), (sub(hz("D1") * 2, 2.1, 1.6, 0.4), 0.0, 0.30)]
    notes = [hz(n) for n in ("D6", "E6", "F#6", "A6", "B6", "D7", "E7")]
    for i in range(40):
        when = 0.62 + 1.1 * (i / 39) ** 1.25 + rng.uniform(-0.03, 0.03)
        s = pan(glass(notes[rng.integers(len(notes))], 0.7, 0.16, 0.003, 0.3), rng.uniform(-0.85, 0.85))
        items.append((s, when, 0.07 + 0.05 * i / 39))
    items.append((air(0.7, 1500, 5000, 0.4), 1.25, 0.10))
    items.append((air(0.8, 500, 3500, 0.45), 1.62, 0.13))
    items += motif(1.95)
    return finish(reverb(place(6.4, *items)), -1.5)


S["desktop-login"] = desktop_login
S["luminos-chime"] = lambda: finish(reverb(place(4.8, *motif(0.05))), -1.5)
S["desktop-logout"] = lambda: finish(reverb(place(3.6, (bass(hz("D2"), 0.6, 0.12), 0.0, 0.45),
    (glass(hz("D6"), 2.0, 0.9), 0.0, 0.5), (glass(hz("A5"), 2.0, 0.9), 0.16, 0.45), (glass(hz("D5"), 2.6, 1.2), 0.34, 0.5),
    (pad([hz("D3"), hz("A3"), hz("F#4")], 2.6, 0.08, 2.0), 0.0, 0.8), (air(1.6, 6000, 400, 0.2), 0.0, 0.12))), -2)
S["message-new-instant"] = lambda: finish(reverb(place(2.0, (bass(hz("D3"), 0.6, 0.12), 0.0, 0.45), (boom(120, 60, 0.6, 0.12), 0.0, 0.45),
    (air(0.35, 2500, 7000, 0.3), 0.0, 0.08), (glass(hz("A5"), 1.4, 0.5), 0.02, 0.6), (glass(hz("E6"), 1.6, 0.7), 0.11, 0.65)), mix=0.3), -3)
S["message"] = S["message-new-instant"]
S["dialog-information"] = lambda: finish(reverb(place(1.6, (glass(hz("A5"), 1.4, 0.55), 0.0, 1.0)), mix=0.3), -5)
S["dialog-warning"] = lambda: finish(reverb(place(1.8, (bass(hz("E3"), 0.6, 0.12), 0.0, 0.45), (glass(hz("E5"), 1.2, 0.45, bright=1.4), 0.0, .8), (glass(hz("E5"), 1.4, 0.5, bright=1.4), 0.16, .7)), mix=0.28), -4)
S["dialog-error"] = lambda: finish(reverb(place(1.8, (bass(hz("D3"), 0.6, 0.12), 0.0, 0.45), (glass(hz("D5"), 1.2, 0.45, bright=1.5), 0.0, .8), (glass(hz("A4"), 1.4, 0.55, bright=1.5), 0.14, .8)), mix=0.28), -4)
S["bell"] = S["dialog-warning"]
S["battery-low"] = S["dialog-warning"]
S["device-added"] = lambda: finish(reverb(place(1.5, (bass(hz("D3"), 0.6, 0.12), 0.0, 0.45), (boom(120, 60, 0.6, 0.12), 0.0, 0.45), (air(0.3, 800, 5000, 0.5), 0.0, 0.08), (glass(hz("D6"), 1.0, 0.35), 0.03, 0.7), (glass(hz("A6"), 1.2, 0.45), 0.1, 0.6)), mix=0.3), -6)
S["device-removed"] = lambda: finish(reverb(place(1.5, (bass(hz("A2"), 0.6, 0.12), 0.0, 0.45), (air(0.3, 5000, 800, 0.3), 0.0, 0.08), (glass(hz("A6"), 1.0, 0.35), 0.03, 0.6), (glass(hz("D6"), 1.2, 0.45), 0.1, 0.7)), mix=0.3), -6)
S["power-plug"] = lambda: finish(reverb(place(2.2, (bass(hz("D3"), 0.6, 0.12), 0.0, 0.45), (boom(120, 60, 0.6, 0.12), 0.0, 0.45), (air(0.8, 600, 8000, 0.7), 0.0, 0.14),
    (glass(hz("D6"), 1.2, 0.4), 0.30, 0.45), (glass(hz("F#6"), 1.2, 0.4), 0.37, 0.45), (glass(hz("A6"), 1.2, 0.45), 0.44, 0.45), (glass(hz("D7"), 1.6, 0.7), 0.51, 0.5)), mix=0.32), -5)
S["power-unplug"] = lambda: finish(reverb(place(1.6, (glass(hz("A6"), 1.0, 0.35), 0.0, 0.5), (glass(hz("D6"), 1.2, 0.45), 0.08, 0.5), (air(0.6, 5000, 500, 0.3), 0.0, 0.1)), mix=0.3), -6)
S["screen-capture"] = lambda: finish(reverb(place(1.0, (air(0.22, 3000, 9000, 0.25), 0.0, 0.5), (glass(hz("E7"), 0.6, 0.15, 0.002, 0.3), 0.02, 0.35)), mix=0.22), -6)
S["camera-shutter"] = S["screen-capture"]
S["trash-empty"] = lambda: finish(reverb(place(1.4, (bass(hz("A2"), 0.6, 0.12), 0.0, 0.45), (air(0.9, 7000, 300, 0.25, curve=0.7), 0.0, 1.0), (glass(hz("D5"), 0.8, 0.2, bright=0.4), 0.55, 0.25)), mix=0.25), -6)
S["audio-volume-change"] = lambda: finish(place(0.35, (glass(hz("A6"), 0.3, 0.06, 0.002, 0.3), 0.0, 1.0)), -12, fade=0.05)
S["complete"] = lambda: finish(reverb(place(2.0, (bass(hz("D3"), 0.6, 0.12), 0.0, 0.45), (boom(120, 60, 0.6, 0.12), 0.0, 0.45), (glass(hz("A5"), 1.2, 0.4), 0.0, 0.5), (glass(hz("D6"), 1.2, 0.4), 0.08, 0.5), (glass(hz("F#6"), 1.6, 0.7), 0.16, 0.55), (shimmer(1.0, hz("D6"), 5), 0.2, 0.4)), mix=0.32), -5)
S["outcome-success"] = S["complete"]


def write_wav(path, sig):
    pcm = (np.clip(sig, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn in S.items():
        write_wav(os.path.join(out, name + ".wav"), fn())
        print("made", name)
