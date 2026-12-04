"""BUFF SOUND v9 (user: v8 5-8 "ปรับอีก ไม่ชอบ", after A/B against the in-game hits HitRef normal_hit_07/08, crit_hit_09/10).
What the in-game hits have that v7/v8 lacked: SHORT (0.25-0.32 s), one clear event, energy front-loaded, little noise wash.
v8 was 0.45-0.6 s and dominated by a sweeping noise "shhh" layer. v9 therefore:
  - 0.32-0.42 s, energy in the first ~120 ms, then a quick soft tail
  - the noise / air layer cut to a faint support (or removed); the identity comes from a warm rising GLOW
    (inharmonic partials through a resonant low-pass that OPENS upward = "wah-up" bloom, no note, no chord)
  - organic head: cloth swish pitched DOWN into a soft "fwomp" (weight without a drum)
  - warm: LPF 4 kHz, shelf down above 2 kHz
4 candidates, the user picks. -> output/buff_sound_v9/

    .venv/Scripts/python.exe scripts/buff_sound_v9.py
"""
import json
import os

import numpy as np
from pedalboard import (Chorus, Compressor, Delay, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard,
                        Reverb)

from dsp import (OUTPUT, SOURCES, SR, bp, env_ar, fade, fit, load, lp, moving_bp, moving_lp, n_of, place,
                 resample_pitch, rng, save, stretch_pitch, t_axis)

OUT = os.path.join(OUTPUT, "buff_sound_v9")
SRC = os.path.join(SOURCES, "procedural")
RECIPES = []


def S(name):
    return load(os.path.join(SRC, name + ".wav")).astype(np.float64)


def fx(chain, x):
    return Pedalboard(chain)(np.asarray(x, dtype=np.float32), SR).astype(np.float64)


def nrm(x):
    return x / (np.max(np.abs(x)) + 1e-12)


def finish(x, dur):
    x = fx([HighpassFilter(90), LowpassFilter(4000), HighShelfFilter(2000, gain_db=-4),
            Compressor(threshold_db=-16, ratio=3, attack_ms=2, release_ms=70)], x)
    x = fade(fit(x, dur), 0.001, 0.05)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-12) * 10 ** (-14 / 20)      # ~ the in-game hits' loudness
    return np.clip(fx([Limiter(threshold_db=-1.5, release_ms=50)], x), -0.89, 0.89)


def fwomp(semis=-12, dur=0.16):
    """cloth swish pitched down: the swing's peak becomes a soft low 'fwomp' (weight, no drum)."""
    c = S("cloth_swish")[n_of(0.22):n_of(0.6)]
    c = resample_pitch(c, semis)
    c = c[np.argmax(np.abs(c)) - n_of(0.02):]
    return lp(fit(c, dur), 1800) * env_ar(n_of(dur), 0.008, dur - 0.008, 2.2)


def glow(dur, base, lift, rise, cut0, cut1, q, seed):
    """warm rising bloom: inharmonic partials gliding up, through a resonant LP that opens (cut0 -> cut1)."""
    t = t_axis(dur)
    g = 1 + (lift - 1) * np.clip(t / rise, 0, 1) ** 0.55
    x = np.zeros_like(t)
    for k, rr in enumerate((1.0, 1.41, 2.13, 2.87, 3.71, 4.6)):
        f = base * rr * g
        x += np.sin(2 * np.pi * np.cumsum(f) / SR + rng(seed + k).uniform(0, 6)) * (1 + 0.2 * np.sin(2 * np.pi * (7 + 3 * k) * t)) / (1 + 0.5 * k)
    cut = cut0 + (cut1 - cut0) * np.clip(t / (rise * 1.3), 0, 1) ** 0.7
    return moving_lp(x, cut, q)


def build(idx, key, title, dur, layers, tail, approach, sources, processing):
    x = np.zeros(n_of(dur))
    for layer, at, gain in layers:
        place(x, nrm(layer), at, gain)
    x = finish(fx(tail, x), dur)
    name = f"BUFF9_{idx}_{key}"
    save(os.path.join(OUT, name + ".wav"), x)
    RECIPES.append({"id": name, "title": title, "approach": approach, "sources": sources, "processing": processing})
    print("wrote", name)


SHORT_TAIL = [Chorus(rate_hz=1.1, depth=0.2, mix=0.25), Delay(0.06, 0.15, 0.15), Reverb(room_size=0.18, wet_level=0.12)]

# 1 FWOMP + BLOOM: organic low head, glow rises out of it
D = 0.38
build(1, "fwomp_bloom", "ฟึ่บ + เรืองขึ้น", D, [
    (fwomp(-12), 0.0, 1.0),
    (glow(D, 240, 1.5, 0.12, 400, 2600, 3.0, 10) * env_ar(n_of(D), 0.02, 0.34, 2.0), 0.01, 0.75),
    (bp(rng(11).standard_normal(n_of(D)), 800, 2500) * env_ar(n_of(D), 0.06, 0.25, 2.5), 0.0, 0.12),
], SHORT_TAIL, "organic head + warm rising glow, almost no noise",
    ["cloth_swish -12 st (soft 'fwomp')", "6 inharmonic partials 240 Hz x1.5", "faint band noise"],
    ["resonant LP opening 0.4 -> 2.6 kHz (bloom up)", "chorus 25 %", "delay 60 ms", "room 12 %", "master LPF 4k, shelf -4 dB @2k, RMS -14"])

# 2 GLOW ONLY: no noise at all, the filter bloom is the whole sound
D = 0.34
build(2, "pure_glow", "เรืองล้วน (ไม่มี noise)", D, [
    (glow(D, 280, 1.6, 0.1, 300, 3000, 4.5, 20) * env_ar(n_of(D), 0.008, 0.32, 2.4), 0.0, 1.0),
    (glow(D, 140, 1.6, 0.1, 200, 900, 1.5, 21) * env_ar(n_of(D), 0.008, 0.2, 2.5), 0.0, 0.45),
], SHORT_TAIL, "inharmonic glow + low octave-ish shadow (also inharmonic), resonant filter bloom",
    ["6 inharmonic partials 280 Hz x1.6", "same cluster 140 Hz (body)"],
    ["resonant LP 0.3 -> 3 kHz q 4.5", "low layer LP 0.2 -> 0.9 kHz", "chorus", "delay", "room", "master"])

# 3 BREATH HUP: short voiced breath "hup" + glow
D = 0.36
n = rng(30).standard_normal(n_of(0.2))
u = np.linspace(0, 1, len(n)) ** 0.5
hup = (moving_bp(n, 450 + 350 * u, 8) + 0.6 * moving_bp(n, 950 + 700 * u, 9)) * env_ar(len(n), 0.012, 0.18, 2.5)
build(3, "breath_hup", "ลมหายใจ 'ฮึบ' + เรือง", D, [
    (hup, 0.0, 0.9),
    (fwomp(-14, 0.12), 0.0, 0.5),
    (glow(D, 260, 1.45, 0.13, 350, 2200, 3.0, 31) * env_ar(n_of(D), 0.04, 0.3, 2.0), 0.03, 0.7),
], SHORT_TAIL, "short breath formant 'hup' (organic) + fwomp + glow",
    ["noise through 2 rising formants (0.2 s)", "cloth_swish -14 st", "6 inharmonic partials 260 Hz x1.45"],
    ["formants open upward", "resonant LP bloom 0.35 -> 2.2 kHz", "chorus", "delay", "room", "master"])

# 4 BUBBLE LIFT: glow + a few low bubbles sped up (organic sparkle, low-pitched)
D = 0.42
bub = stretch_pitch(resample_pitch(S("water_bubbles"), -7), np.linspace(1.0, 2.4, n_of(0.9)))
build(4, "bubble_lift", "เรือง + ฟองลอยขึ้น", D, [
    (fwomp(-10, 0.14), 0.0, 0.8),
    (glow(D, 250, 1.5, 0.14, 350, 2400, 3.5, 40) * env_ar(n_of(D), 0.02, 0.38, 2.0), 0.0, 0.7),
    (lp(fit(bub, D), 2500) * env_ar(n_of(D), 0.05, 0.35, 1.6), 0.05, 0.35),
], SHORT_TAIL, "fwomp + glow + low bubbles rising (organic texture, kept warm)",
    ["cloth_swish -10 st", "6 inharmonic partials 250 Hz x1.5", "water_bubbles -7 st, speed ramp x1 -> x2.4"],
    ["resonant LP bloom", "bubbles LP 2.5 kHz", "chorus", "delay", "room", "master"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
