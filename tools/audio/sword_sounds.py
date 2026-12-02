"""Greatsword basic-attack sounds (user 2026-12-02), synthesized in code (original, no licence issues).
Standard: .claude/skills/anim-vfx-standard 4b - signature per weapon, phases mapped to the move, <=3 layers per moment.
  Sword_Charge   (0.30 s, charge) : finisher wind-up - rising metal shimmer + breathy swell, peaks at its end
  Sword_SwingL   (0.30 s, attack) : light cut - steel 'shing' swish sweeping up, peak ~0.17 s (played 0.12 s before the strike)
  Sword_SwingH   (0.60 s, attack) : finisher - heavy low whoosh + body hum, peak ~0.22 s
  Sword_HitL     (0.22 s, impact) : light - 'chk' blade bite + small low thump + short steel ring
  Sword_HitH     (0.80 s, impact) : finisher - deep thud + ring + crackling ground fissure tail
Mono 44.1 kHz 16-bit WAV -> Assets/Audio/Sword/*.wav     python tools/audio/sword_sounds.py
"""
import os, wave
import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Audio", "Sword")
rng = np.random.default_rng(11)


def T(d):
    return np.arange(int(SR * d)) / SR


def lp(x, c):
    c = np.broadcast_to(c, x.shape)
    a = 1 - np.exp(-2 * np.pi * c / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc); y[i] = acc
    return y


def hp(x, c):
    return x - lp(x, c)


def bn(n, lo, hi):
    w = rng.standard_normal(n)
    return lp(hp(w, lo), hi)


def sweep(t, f0, f1):
    f = f0 + (f1 - f0) * (t / t[-1])
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def bell(t, f, d):
    return np.sin(2 * np.pi * f * t) * np.exp(-t / d)


def env(t, peak, rise, fall):
    return np.where(t < peak, np.clip(t / peak, 0, 1) ** rise, np.exp(-(t - peak) / fall))


def fin(x, db):
    t = len(x) / SR
    x = x * np.clip(T(t) / 0.002, 0, 1)
    k = int(0.02 * SR); x[-k:] *= np.linspace(1, 0, k)
    return x / np.max(np.abs(x)) * 10 ** (db / 20)


def bpf(x, fc, q=2.5):
    """resonant band-pass (RBJ biquad), fc may sweep (array)"""
    fc = np.broadcast_to(fc, x.shape).astype(float)
    y = np.zeros_like(x); x1 = x2 = y1 = y2 = 0.0
    for i in range(len(x)):
        w0 = 2 * np.pi * fc[i] / SR
        al = np.sin(w0) / (2 * q); c = np.cos(w0)
        b0 = al; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al
        v = (b0 * x[i] - b0 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1 = x1, x[i]; y2, y1 = y1, v; y[i] = v
    return y


def shing(d, peak, f0, f1, q, ring0, ring1):
    """steel swish: narrow noise band sweeping UP + a faint metal tone sliding with it"""
    t = T(d)
    n = rng.standard_normal(len(t))
    f = f0 + (f1 - f0) * np.clip(t / peak, 0, 1) ** 1.5
    body = bpf(n, f, q)
    body = body / (np.max(np.abs(body)) + 1e-9)
    e = env(t, peak, 2.2, 0.035)
    tone = np.sin(2 * np.pi * np.cumsum(ring0 + (ring1 - ring0) * np.clip(t / peak, 0, 1)) / SR) * 0.10
    return (body * 0.9 + tone) * e


def chk(t, lo, hi, dec, q=1.2):
    """the 'chk' of a blade biting in: band-limited noise burst, very fast decay"""
    n = rng.standard_normal(len(t))
    b = bpf(n, np.linspace(hi, lo, len(t)), q)
    return b / (np.max(np.abs(b)) + 1e-9) * np.exp(-t / dec)


def thump(t, f0, f1, dec, delay=0.0):
    tt = np.clip(t - delay, 0, None)
    return sweep(tt + 1e-6, f0, f1) * np.exp(-tt / dec) * (t >= delay)


def charge():
    t = T(0.30)
    ring = bpf(rng.standard_normal(len(t)), np.linspace(1800, 4200, len(t)), 9)
    ring = ring / (np.max(np.abs(ring)) + 1e-9)
    sw = sweep(t, 500, 1600) * 0.18
    return fin((ring * 0.7 + sw) * (t / t[-1]) ** 1.8, -8)


def swing_l():
    return fin(shing(0.30, 0.17, 1600, 5200, 3.0, 2400, 3600), -5)


def swing_h():
    t = T(0.50)
    a = shing(0.50, 0.28, 900, 3800, 2.6, 1500, 2600)
    low = bpf(rng.standard_normal(len(t)), np.linspace(220, 480, len(t)), 1.4)
    low = low / (np.max(np.abs(low)) + 1e-9) * env(t, 0.26, 1.8, 0.08) * 0.55
    return fin(a + low, -3)


def hit_l():
    t = T(0.22)
    cut = chk(t, 700, 3800, 0.030) * 1.0
    bite = thump(t, 210, 95, 0.045, 0.012) * 0.8
    steel = (bell(t, 2350, 0.05) + 0.5 * bell(t, 3700, 0.03)) * 0.16
    return fin(cut + bite + steel, -3)


def hit_h():
    t = T(0.65)
    cut1 = chk(t, 600, 3200, 0.040)
    cut2 = chk(np.clip(t - 0.045, 0, None) + 1e-6, 400, 2200, 0.050) * (t >= 0.045) * 0.8
    bite = thump(t, 150, 55, 0.11, 0.015) * 1.0
    steel = (bell(t, 1650, 0.11) + 0.5 * bell(t, 2600, 0.07)) * 0.18
    gate = (rng.random(len(t)) < 0.0028).astype(float)
    pops = np.convolve(gate, np.exp(-np.arange(260) / 35.0) * rng.standard_normal(260), "same")
    tail = pops * np.exp(-np.clip(t - 0.10, 0, None) / 0.2) * 0.7
    return fin(cut1 + cut2 + bite + steel + tail, -1)


def write(n, x):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, n + ".wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("wrote", p)


if __name__ == "__main__":
    for n, f in (("Sword_Charge", charge), ("Sword_SwingL", swing_l), ("Sword_SwingH", swing_h),
                 ("Sword_HitL", hit_l), ("Sword_HitH", hit_h)):
        write(n, f())
