"""Aetherspire Online - combat HIT sounds v3 (user 2026-12-02): CLASSIC MMORPG ARCADE IMPACT.
Game-like, not a realistic recording. No drum, no metal clang / clink, no glass, no boom, no UI click.
Everything is synthesized from scratch (original, nothing taken from any game).

Layers (each has one job):
  burst   short bit-crushed noise burst   -> crunchy attack
  body    band-passed mid noise (falling) -> punch, 400-1500 Hz only (no low thump)
  snap    ultra short high-passed noise   -> snappy edge
  accent  small tonal blip (pitch slide)  -> the game-sound identity
  tail    short soft mid noise            -> not dry
  Critical = denser (2 bursts + wider body), double snap, a rising 2-note accent, HF sparkle, short crumble tail.

3 recipes per kind differ in envelope, pitch, crush amount and texture:
  1 = tight/snappy   2 = crunchy/gritty   3 = round/punchy

    python tools/audio/combat_hit_sounds.py -> Assets/Audio/Combat/combat_hit_{normal,critical}_01..03.wav + report
"""
import os, wave
import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Audio", "Combat")


def T(d):
    return np.arange(int(SR * d)) / SR


def lp(x, c):
    a = 1 - np.exp(-2 * np.pi * c / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def hp(x, c):
    return x - lp(x, c)


def bpf(x, fc, q=1.0):
    fc = np.broadcast_to(fc, x.shape).astype(float)
    y = np.zeros_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i in range(len(x)):
        w0 = 2 * np.pi * fc[i] / SR
        al = np.sin(w0) / (2 * q)
        c = np.cos(w0)
        a0 = 1 + al
        v = (al * x[i] - al * x2 + 2 * c * y1 - (1 - al) * y2) / a0
        x2, x1 = x1, x[i]
        y2, y1 = y1, v
        y[i] = v
    return y


def unit(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def after(t, at):
    return np.clip(t - at, 0, None), (t >= at)


def burst(rng, t, at, dec, crush, c0=3600, c1=1500, q=0.7):
    """bit-crushed (sample-and-hold) noise through a falling band: the crunch"""
    tt, m = after(t, at)
    n = rng.standard_normal(len(t))
    n = np.repeat(n[::crush], crush)[:len(t)]
    n = bpf(n, np.linspace(c0, c1, len(t)), q)
    return unit(n) * np.exp(-tt / dec) * m


def body(rng, t, at, dec, f0, f1, q=0.9):
    tt, m = after(t, at)
    n = bpf(rng.standard_normal(len(t)), np.linspace(f0, f1, len(t)), q)
    return unit(n) * np.exp(-tt / dec) * m


def snap(rng, t, at, fc, dec):
    tt, m = after(t, at)
    return unit(hp(rng.standard_normal(len(t)), fc)) * np.exp(-tt / dec) * m


def blip(t, at, f0, f1, dur, amp, hollow=0.35):
    """tonal accent: sine + a little 3rd harmonic, pitch slides f0 -> f1, short pluck envelope"""
    tt, m = after(t, at)
    k = np.clip(tt / dur, 0, 1)
    f = f0 + (f1 - f0) * k
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-tt / (dur * 0.55)) * (tt < dur * 2.2)
    return (np.sin(ph) + hollow * np.sin(3 * ph)) * env * amp * m


def weight(rng, t, at, dec, fc, tone=0.0, f0=170, f1=85):
    """v5 (user: 'more heavy bass'): low-passed noise whump = impact weight, with only a faint tone under it so it does
    not turn into a drum / sine thump. Soft 2 ms attack, fast decay."""
    tt, m = after(t, at)
    n = lp(lp(rng.standard_normal(len(t)), fc), fc * 1.3)
    out = unit(n) * np.exp(-tt / dec) * np.clip(tt / 0.002, 0, 1) * m
    if tone:
        f = f0 + (f1 - f0) * np.clip(tt / 0.05, 0, 1)
        out = out + np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / dec) * tone * m
    return out


def finish(x, peak_db, drive=1.8):
    n = len(x)
    x = hp(hp(x, 70), 70)  # keep the low weight (v4 cut everything below 380 Hz)
    x = x * np.clip(np.arange(n) / (SR * 0.0004), 0, 1)
    k = int(0.02 * SR)
    x[-k:] *= np.linspace(1, 0, k)
    x = np.tanh(x / (np.max(np.abs(x)) + 1e-9) * drive) / np.tanh(drive)
    return x / np.max(np.abs(x)) * 10 ** (peak_db / 20)


def normal(r, seed):
    rng = np.random.default_rng(seed)
    t = T(0.20)
    if r == 0:  # tight / snappy
        x = burst(rng, t, 0, 0.012, 3) * 0.9 + body(rng, t, 0, 0.034, 1500, 650) * 0.9 + snap(rng, t, 0, 3000, 0.003) * 0.7
        x += blip(t, 0.002, 1250, 980, 0.03, 0.22) + body(rng, t, 0.012, 0.05, 1400, 800, 0.8) * 0.22
    elif r == 1:  # crunchy / gritty
        x = burst(rng, t, 0, 0.02, 6, 3000, 1100, 0.6) * 1.0 + body(rng, t, 0, 0.03, 1300, 520) * 0.8 + snap(rng, t, 0, 2600, 0.004) * 0.6
        x += blip(t, 0.0, 1050, 760, 0.035, 0.2, 0.6) + burst(rng, t, 0.012, 0.03, 4, 2200, 1000, 0.8) * 0.3
    else:  # round / punchy
        x = burst(rng, t, 0, 0.014, 4, 2800, 1300) * 0.7 + body(rng, t, 0, 0.045, 1100, 480, 0.8) * 1.0 + snap(rng, t, 0, 2400, 0.0025) * 0.6
        x += blip(t, 0.003, 900, 700, 0.04, 0.25, 0.25) + body(rng, t, 0.015, 0.07, 1200, 700, 0.7) * 0.25
    x += weight(rng, t, 0, (0.05, 0.045, 0.07)[r], (320, 380, 260)[r], 0.22 + 0.04 * r, 190, 95) * (0.5, 0.45, 0.6)[r]
    return finish(x, -3, 2.0)


def critical(r, seed):
    rng = np.random.default_rng(seed)
    t = T(0.32)
    # double snap + two stacked bursts = density; wider mid body = weight (still nothing below ~400 Hz)
    x = snap(rng, t, 0, 3400, 0.004) + snap(rng, t, 0.012, 4600, 0.003) * 0.9
    x += burst(rng, t, 0, 0.025, 4, 4200, 1500) * 1.0 + burst(rng, t, 0.01, 0.03, 3, 3000, 1100, 0.8) * 0.8
    if r == 0:  # tight rising accent
        x += body(rng, t, 0, 0.06, 1700, 560) * 1.0 + blip(t, 0.004, 900, 1500, 0.05, 0.3) + blip(t, 0.04, 1500, 2300, 0.05, 0.22)
    elif r == 1:  # gritty, wider crumble
        x += body(rng, t, 0, 0.07, 1500, 480) * 1.0 + blip(t, 0.0, 780, 1300, 0.06, 0.3, 0.6) + blip(t, 0.045, 1300, 2000, 0.06, 0.2, 0.6)
        x += burst(rng, t, 0.04, 0.05, 6, 3600, 1600, 0.7) * 0.4
    else:  # round, fuller
        x += body(rng, t, 0, 0.085, 1300, 450, 0.8) * 1.1 + blip(t, 0.005, 700, 1200, 0.07, 0.34, 0.25) + blip(t, 0.05, 1200, 1900, 0.06, 0.22, 0.25)
    x += snap(rng, t, 0.02, 7000, 0.035) * 0.45  # HF accent / sparkle
    x += body(rng, t, 0.03, 0.09, 2200, 1000, 0.8) * 0.3  # short crumble tail
    # heavy low weight: long whump (noise + faint tone) plus a second one landing right after the snap (like a heavy hit)
    x += weight(rng, t, 0, (0.11, 0.12, 0.14)[r], (280, 320, 230)[r], 0.3, 150, 62) * 0.8
    x += weight(rng, t, 0.022, 0.09, 380, 0.2, 200, 90) * 0.45
    return finish(x, -1.5, 2.4)


def metrics(x):
    n = len(x)
    spec = np.abs(np.fft.rfft(x * np.hanning(n))) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    tot = spec.sum() + 1e-12
    env = np.convolve(np.abs(x), np.ones(88) / 88, "same")
    idx = np.where(env > env.max() * 10 ** (-30 / 20))[0]
    rms = np.sqrt(np.mean(x ** 2))
    return dict(low=spec[f < 350].sum() / tot, mid=spec[(f >= 350) & (f < 5000)].sum() / tot, hf=spec[f >= 5000].sum() / tot,
                cen=(spec * f).sum() / tot, t30=idx[-1] / SR, peak=20 * np.log10(np.max(np.abs(x))), rms=20 * np.log10(rms),
                clip=int(np.sum(np.abs(x) >= 0.999)))


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    kept = []
    for kind, fn in (("normal", normal), ("critical", critical)):
        for r in range(3):
            x = fn(r, 7000 + 100 * r)
            name = f"combat_hit_{kind}_{r + 1:02d}"
            write(name, x)
            kept.append(x)
            m = metrics(x)
            print(f"{name:24s} {len(x)/SR:.2f}s <350Hz {m['low']*100:4.1f}% mid {m['mid']*100:4.1f}% >5k {m['hf']*100:4.1f}% "
                  f"centroid {m['cen']:5.0f}Hz t-30dB {m['t30']*1000:4.0f}ms peak {m['peak']:5.1f} rms {m['rms']:6.1f} clip {m['clip']}")
    mix = np.zeros(int(SR * 1.8))
    for i in range(10):
        s = kept[(i * 2 + i // 3) % 6]
        o = int(i * 0.09 * SR)
        mix[o:o + len(s)] += s * 0.55
    print("rapid 10-hit mix peak: %.2f" % np.max(np.abs(mix)))
