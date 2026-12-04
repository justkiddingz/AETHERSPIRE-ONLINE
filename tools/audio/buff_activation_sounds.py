"""Buff SKILL ACTIVATION sound - round 4, new brief from the user (2026-12-04):
reference = Classic Ragnarok-Online-INSPIRED MMORPG skill activation (concept only, no RO files used / copied / adapted).
Very short (0.3-0.6 s), clear and recognisable activation, classic-MMO magical tone, clean / crisp / tight, a memorable PITCH
CHARACTER, feels like ACTIVATING a skill (not attacking). Tonal synth as the main element, short distinctive pitch movement,
a short NON-percussive transient, a little magical resonance, fast end (no long reverb tail).
Forbidden: drums, metal / bells / anvils, explosions / impacts, whoosh as main element, sci-fi laser, Hollywood epic,
stock "sparkle" chimes, anything longer than 0.6 s.

ROUND 5 (user: "เสียงสั้นไป แล้วก็ไม่ชอบ ลองใหม่อีก 5 เสียง ลบอันเก่าออก"): v4 (pulse arpeggio / FM glide / resonant chord /
rising trill / formant scoop, 0.5 s) all rejected + too short -> now ~0.8-1.0 s, new designs:
  Buff_1 ORGAN BUILD     : soft drawbar-organ notes C-E-G-C stacking up one by one into a full chord, chorus + gentle tremolo
  Buff_2 CHOIR BLESSING  : 3-voice "ah" choir (formants) swelling up a 5th into a held major chord (holy / blessing feel)
  Buff_3 PHASER RISE     : soft square chord rising a 4th over 0.5 s through a sweeping phaser (classic 2000s MMO swirl)
  Buff_4 OVERTONE LADDER : one tone climbing the harmonic series (C3 x2,3,4,5,6) with glides between steps = "power climbs"
  Buff_5 SUPERSAW LIFT   : warm detuned supersaw swelling in, lifting an octave in 0.25 s then holding with vibrato (low-passed)
(older notes below = round 4)
5 genuinely different designs (different synthesis, pitch shape and tone, not re-pitched copies):
  Act_1 PULSE ARPEGGIO : 25%-pulse wave, 3 fast 35 ms steps G4-C5-E5 landing on a held G5 with delayed vibrato (8-bit/16-bit era)
  Act_2 FM GLIDE       : 2-operator FM (1:2), pitch glides up a major 6th in 70 ms then settles; modulation index decays = the
                         tone goes from buzzy to pure (classic FM-chip "power on")
  Act_3 RESONANT CHORD : detuned saw C-major chord bending up 2 semitones into pitch, a resonant low-pass sweeping open then
                         closing (the "magic" comes from the filter resonance)
  Act_4 RISING TRILL   : triangle wave trilling a minor 3rd apart every 28 ms while the whole trill climbs a 4th
  Act_5 FORMANT SCOOP  : a voice-like "ah" (formant filters on a pulse) scooping up-over-settle (chant-like activation)
Each ends with a tiny 2-tap slapback (55 / 110 ms, very quiet) for the resonance, total <= 0.6 s.
-> Assets/Audio/Buff/activation_v4/Act_<1..5>.wav        python tools/audio/buff_activation_sounds.py
"""
import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Audio", "Buff", "activation_v5")
MAX_DUR = 1.05


def t_axis(d):
    return np.arange(int(SR * d)) / SR


def phase_of(freq):
    return 2 * np.pi * np.cumsum(freq) / SR


def pulse(ph, duty=0.25):
    """band-limited-ish pulse: sum of harmonics (keeps it from being harsh)."""
    out = np.zeros_like(ph)
    for k in range(1, 14):
        out += (2 / (k * np.pi)) * np.sin(k * np.pi * duty) * np.cos(k * ph) * np.exp(-k / 9)
    return out


def saw(ph, n=12):
    out = np.zeros_like(ph)
    for k in range(1, n + 1):
        out += np.sin(k * ph) / k * np.exp(-k / 10)
    return out


def tri(ph):
    return (2 / np.pi) * np.arcsin(np.sin(ph))


def svf_lp(x, cutoff, q):
    """state-variable low-pass, time-varying cutoff (Hz) and resonance q (0.5..10)."""
    cutoff = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    low = band = 0.0
    y = np.empty_like(x)
    damp = 1 / q
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(cutoff[i], SR / 6) / SR)
        low += f * band
        high = x[i] - low - damp * band
        band += f * high
        y[i] = low
    return y


def bandpass(x, fc, q):
    w = 2 * np.pi * fc / SR
    alpha = np.sin(w) / (2 * q)
    b0, b2 = alpha, -alpha
    a0, a1, a2 = 1 + alpha, -2 * np.cos(w), 1 - alpha
    y = np.zeros_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i in range(len(x)):
        yi = (b0 * x[i] + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1, y2, y1 = x1, x[i], y1, yi
        y[i] = yi
    return y


def env(t, attack, hold, release):
    e = np.clip(t / attack, 0, 1)
    return e * np.clip(1 - (t - attack - hold) / release, 0, 1)


def slap(x, total):
    n = int(SR * total)
    out = np.zeros(n)
    out[: min(len(x), n)] += x[:n]
    for d, g in ((0.055, 0.22), (0.110, 0.09)):
        i = int(SR * d)
        m = min(len(x), n - i)
        if m > 0:
            out[i:i + m] += x[:m] * g
    return out


def save(name, x, peak=0.8):
    os.makedirs(OUT, exist_ok=True)
    x = x[: int(SR * MAX_DUR)]
    fade = np.minimum(1, (len(x) - np.arange(len(x))) / (SR * 0.02))
    x = x * fade
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    p = os.path.join(OUT, name + ".wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("wrote", os.path.normpath(p), f"{len(x) / SR:.2f} s")


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)




def room(x, total):
    """short soft room (a few early taps), no long tail."""
    n = int(SR * total)
    out = np.zeros(n)
    out[: min(len(x), n)] += x[:n]
    for d, g in ((0.031, 0.16), (0.047, 0.13), (0.071, 0.10), (0.103, 0.07), (0.149, 0.04)):
        i = int(SR * d)
        m = min(len(x), n - i)
        if m > 0:
            out[i:i + m] += svf_lp(x[:m], 2500, 0.7) * g
    return out


def organ(ph):
    return np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.12 * np.sin(4 * ph)


# ---------------- Buff_1 organ build: C5 E5 G5 C6 enter every 0.09 s and stack into a chord
t = t_axis(0.95)
x = np.zeros_like(t)
for k, n in enumerate((60, 64, 67, 72)):
    at = 0.09 * k
    tt = np.maximum(0, t - at)
    for d in (0.997, 1.003):
        x += organ(phase_of(np.full_like(t, midi(n + 12 * (k < 0)) * d))) * np.clip(tt / 0.012, 0, 1) * (t >= at) * 0.5
x *= (1 + 0.08 * np.sin(2 * np.pi * 5.5 * t)) * env(t, 0.01, 0.5, 0.42)
x = svf_lp(x, 3000, 0.8)
save("Buff_1", room(x, 1.02))

# ---------------- Buff_2 choir blessing: 3 "ah" voices, each scooping up a 5th into C-E-G
t = t_axis(0.95)
x = np.zeros_like(t)
for n, a in ((60, 1.0), (64, 0.8), (67, 0.8)):
    f = midi(n - 7 + 7 * np.clip(t / 0.18, 0, 1) ** 0.7) * (1 + 0.008 * np.sin(2 * np.pi * (5 + n % 3) * t))
    src = saw(phase_of(f), 20)
    x += a * (bandpass(src, 730, 6) + 0.6 * bandpass(src, 1090, 7) + 0.25 * bandpass(src, 2440, 9))
x *= env(t, 0.08, 0.45, 0.4)
save("Buff_2", room(x, 1.02))

# ---------------- Buff_3 phaser rise: soft square chord rising a 4th, 4-stage phaser sweeping
t = t_axis(0.9)
rise = 2 ** ((5 / 12) * np.clip(t / 0.5, 0, 1) ** 0.8)
x = np.zeros_like(t)
for n in (57, 61, 64):
    x += pulse(phase_of(midi(n) * rise), 0.5)
x *= env(t, 0.01, 0.5, 0.38)
lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 2.2 * t - np.pi / 2)
y = x.copy()
for stage in range(4):
    fc = 300 + 2200 * lfo
    a = (np.tan(np.pi * fc / SR) - 1) / (np.tan(np.pi * fc / SR) + 1)
    z = np.zeros_like(y)
    x1 = y1 = 0.0
    for i in range(len(y)):
        yi = a[i] * y[i] + x1 - a[i] * y1
        x1, y1 = y[i], yi
        z[i] = yi
    y = z
x = svf_lp(x + y, 3200, 0.8) * 0.5
save("Buff_3", room(x, 1.0))

# ---------------- Buff_4 overtone ladder: C3 x 2,3,4,5,6 with short glides, sine+soft square
t = t_axis(0.9)
steps = [2, 3, 4, 5, 6]
mult = np.interp(t, [0.0, 0.07, 0.09, 0.16, 0.18, 0.25, 0.27, 0.34, 0.36, 0.9],
                 [2, 2, 3, 3, 4, 4, 5, 5, 6, 6])
f = midi(48) * mult * (1 + 0.01 * np.sin(2 * np.pi * 6 * t) * np.clip((t - 0.4) / 0.1, 0, 1))
ph = phase_of(f)
x = (np.sin(ph) + 0.35 * pulse(ph, 0.5) + 0.2 * np.sin(2 * ph)) * env(t, 0.008, 0.48, 0.38)
x = svf_lp(x, 2800, 1.2)
save("Buff_4", room(x, 1.0))

# ---------------- Buff_5 supersaw lift: 7 detuned saws, swell, lift an octave (G4 -> G5) in 0.25 s, vibrato hold
t = t_axis(0.95)
f = midi(67 - 12 + 12 * np.clip(t / 0.25, 0, 1) ** 0.6) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t) * np.clip((t - 0.3) / 0.1, 0, 1))
x = np.zeros_like(t)
for d in (-0.018, -0.011, -0.005, 0, 0.005, 0.011, 0.018):
    x += saw(phase_of(f * (1 + d)), 10)
x = svf_lp(x * env(t, 0.06, 0.45, 0.42), 2400, 1.5) * 0.3
save("Buff_5", room(x, 1.02))
