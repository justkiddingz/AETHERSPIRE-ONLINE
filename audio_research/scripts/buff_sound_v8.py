"""BUFF SOUND v8 = v7 made WARMER (user: v7 "แหลมเกินไปหน่อย"): master LPF 8k -> 3.6k + high-shelf -5 dB @2.2k,
air sweeps top out ~2.2-2.6 kHz (was 3.2-5 kHz), shimmer band 0.7-3 kHz and pitched lower, puff 400-2000 Hz.

ORIGINAL v7 NOTES: BUFF SOUND v7 (user 2026-12-04: "ด้วยหลักการที่บอก ขอเสียงบัพหน่อย") - complete buff sounds built with the research method
(docs/audio/GAME_AUDIO_RESEARCH.md), not single-technique experiments like v6. Every candidate is a full LAYER STACK:
  transient  : soft non-percussive noise puff / foley snap (no drum, no metal, no click)
  body       : inharmonic cluster gliding UP (no note, no chord) - the "power rises" feeling
  air        : band-passed noise sweeping up (ascending = buff)
  shimmer    : granular grains of organic sources pitched up and rising (sparkle without bells)
  tail       : short delay + small room, light chorus = "a bit misty" (user's buff taste), no long reverb
Buff tone rules from the user: bright + ascending + uplifting, NOT shrill, slightly misty; debuff would be low / dark.
4 candidates with different balance of the same layers; the user picks. -> output/buff_sound_v7/ + recipes.json

    .venv/Scripts/python.exe scripts/buff_sound_v7.py
"""
import json
import os

import numpy as np
from pedalboard import (HighShelfFilter, Chorus, Compressor, Delay, Distortion, HighpassFilter, Limiter, LowShelfFilter, LowpassFilter,
                        Pedalboard, Reverb)

from dsp import (OUTPUT, SOURCES, SR, bp, env_ar, fade, fit, grains, hp, load, lp, moving_bp, n_of, place,
                 resample_pitch, rng, save, t_axis)

OUT = os.path.join(OUTPUT, "buff_sound_v8")
SRC = os.path.join(SOURCES, "procedural")
RECIPES = []


def S(name):
    return load(os.path.join(SRC, name + ".wav")).astype(np.float64)


def fx(chain, x):
    return Pedalboard(chain)(np.asarray(x, dtype=np.float32), SR).astype(np.float64)


def finish(x, dur):
    x = fx([HighpassFilter(120), LowpassFilter(3600), HighShelfFilter(2200, gain_db=-5), Compressor(threshold_db=-18, ratio=3, attack_ms=4, release_ms=90)], x)
    x = fade(fit(x, dur), 0.001, 0.06)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-12) * 10 ** (-15 / 20)
    return np.clip(fx([Limiter(threshold_db=-1.5, release_ms=60)], x), -0.89, 0.89)


# ------------------------------------------------------------------ layer builders (shared by all candidates)
def transient(kind, seed):
    r = rng(seed)
    if kind == "puff":                                   # soft breath puff: band noise, 25 ms, rounded
        n = n_of(0.025)
        return bp(r.standard_normal(n), 400, 2000) * np.hanning(n * 2)[n:] ** 0.5
    if kind == "cloth":                                  # cloth snap pitched up slightly
        c = S("cloth_swish")[n_of(0.3):n_of(0.45)]
        c = resample_pitch(c, 4)[: n_of(0.06)]
        return c * np.exp(-t_axis(len(c) / SR) / 0.015)
    if kind == "paper":
        c = S("paper_flutter")[n_of(0.45):n_of(0.5)]
        return lp(hp(c, 500), 2500) * np.hanning(len(c))


def body(dur, base, lift, rise_t, seed, partials=(1.0, 1.37, 1.93, 2.61, 3.29)):
    """inharmonic cluster gliding up by `lift` (ratio) in rise_t; beating AM so it never reads as a held note."""
    t = t_axis(dur)
    glide = 1 + (lift - 1) * np.clip(t / rise_t, 0, 1) ** 0.6
    x = np.zeros_like(t)
    for k, rr in enumerate(partials):
        f = base * rr * glide * (1 + 0.003 * k * rng(seed + k).standard_normal())
        x += np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.25 * np.sin(2 * np.pi * (9 + 4 * k) * t)) / (1 + 0.6 * k)
    return lp(x, 2200)


def air(dur, lo, hi, q, seed):
    n = rng(seed).standard_normal(n_of(dur))
    centre = lo + (hi - lo) * np.linspace(0, 1, len(n)) ** 0.7
    return moving_bp(n, centre, q)


def shimmer(dur, seed, st0=0, st1=12, dens=500):
    pool = np.concatenate([S("sand_pour"), S("water_bubbles")])
    g = grains(pool, dur, density=lambda u: dens * np.sin(np.pi * min(u * 1.3, 1)), grain_ms=12,
               pitch_st=lambda u: st0 + (st1 - st0) * u, seed=seed, spread=1.5)
    return bp(g, 700, 3000)


def formant(dur, seed):
    """breathy 'haah' opening upward (vowel opens = lifting feel)."""
    n = rng(seed).standard_normal(n_of(dur))
    t = np.linspace(0, 1, len(n)) ** 0.6
    return moving_bp(n, 500 + 400 * t, 7) + 0.7 * moving_bp(n, 1000 + 900 * t, 8) + 0.2 * moving_bp(n, 2400 + 900 * t, 9)


def build(idx, key, title, dur, mix, tail, approach, sources, processing):
    x = np.zeros(n_of(dur))
    for layer, at, gain, env in mix:
        e = env_ar(len(layer), *env) if env else 1
        place(x, layer * e, at, gain)
    x = fx(tail, x)
    x = finish(x, dur)
    name = f"BUFF_{idx}_{key}"
    save(os.path.join(OUT, name + ".wav"), x)
    RECIPES.append({"id": name, "title": title, "approach": approach, "sources": sources, "processing": processing})
    print("wrote", name)


def nrm(x):
    return x / (np.max(np.abs(x)) + 1e-12)


# ================================================================== A  BALANCED (all layers even)
D = 0.6
build(1, "balanced", "สมดุล: ทุกชั้นเท่าๆ กัน", D, [
    (nrm(transient("puff", 1)), 0.0, 0.8, None),
    (nrm(body(D, 300, 1.5, 0.22, 10)), 0.01, 0.45, (0.05, 0.5, 1.8)),
    (nrm(air(D, 500, 2400, 3, 11)), 0.0, 0.55, (0.15, 0.42, 1.6)),
    (nrm(shimmer(D, 12, -7, 2)), 0.08, 0.35, (0.1, 0.4, 1.5)),
], [Distortion(drive_db=3), Chorus(rate_hz=1.2, depth=0.25, mix=0.3), Delay(0.07, 0.25, 0.2), Reverb(room_size=0.22, wet_level=0.16)],
    "Layered: transient + inharmonic body + air + shimmer + misty tail",
    ["noise puff 25 ms", "5 inharmonic partials 300 Hz base, glide x1.5 in 0.22 s", "noise air 0.5 -> 2.4 kHz",
     "granular sand + bubbles, -7 -> +2 st"],
    ["per-layer envelopes", "drive 3 dB", "chorus (misty)", "delay 70 ms", "room 16 %", "master HPF120 / LPF 3.6k / high-shelf -5 dB @2.2k / comp / RMS -15 / limiter"])

# ================================================================== B  POWER SURGE (more body + weight, stronger head)
D = 0.6
swell = np.sin(2 * np.pi * np.cumsum(70 * (1 + 0.6 * np.clip(t_axis(D) / 0.25, 0, 1))) / SR)
build(2, "power", "พลังพุ่ง: หนัก มีน้ำหนัก", D, [
    (nrm(transient("cloth", 2)), 0.0, 1.0, None),
    (nrm(swell), 0.0, 0.35, (0.04, 0.4, 2.5)),
    (nrm(body(D, 220, 1.6, 0.2, 20)), 0.0, 0.7, (0.03, 0.5, 1.6)),
    (nrm(air(D, 350, 2000, 2.5, 21)), 0.0, 0.45, (0.12, 0.4, 1.8)),
    (nrm(shimmer(D, 22, -10, -2, 350)), 0.12, 0.25, (0.08, 0.35, 1.6)),
], [Distortion(drive_db=6), LowShelfFilter(250, gain_db=2), Chorus(rate_hz=1.0, depth=0.2, mix=0.2), Delay(0.08, 0.2, 0.16), Reverb(room_size=0.25, wet_level=0.14)],
    "Layered, body-heavy: sub swell + bigger cluster + cloth snap head",
    ["cloth_swish snap +4 st", "70 Hz sine swell rising x1.6 (weight)", "5 inharmonic partials 220 Hz base, glide x1.6",
     "noise air 0.35 -> 2.0 kHz", "granular sand + bubbles -10 -> -2 st"],
    ["per-layer envelopes", "drive 6 dB", "low-shelf +2 dB", "light chorus", "delay 80 ms", "room 14 %", "master"])

# ================================================================== C  HOLY BREATH (formant + air lead, softest head)
D = 0.6
build(3, "holy_breath", "ลมหายใจศักดิ์สิทธิ์: นุ่ม ฟุ้ง", D, [
    (nrm(transient("puff", 3)), 0.0, 0.6, None),
    (nrm(formant(D, 30)), 0.0, 0.8, (0.08, 0.48, 1.7)),
    (nrm(body(D, 360, 1.45, 0.25, 31)), 0.03, 0.3, (0.08, 0.45, 1.8)),
    (nrm(air(D, 700, 2600, 4, 32)), 0.05, 0.4, (0.15, 0.38, 1.6)),
    (nrm(shimmer(D, 33, -5, 4, 400)), 0.15, 0.3, (0.08, 0.35, 1.5)),
], [Chorus(rate_hz=0.9, depth=0.35, mix=0.4), Delay(0.09, 0.3, 0.22), Reverb(room_size=0.3, wet_level=0.2)],
    "Layered, breath-led: voice-like formant opening upward + air + shimmer, softest attack",
    ["noise puff", "noise through formants opening 'haah' (F1 500->900, F2 1000->1900 Hz)", "inharmonic partials 360 Hz base x1.45",
     "noise air 0.7 -> 2.6 kHz", "granular sand + bubbles -5 -> +4 st"],
    ["per-layer envelopes", "chorus 40 % (misty)", "delay 90 ms", "room 20 %", "master"])

# ================================================================== D  QUICK CRISP (tightest, short, clear head)
D = 0.45
build(4, "crisp", "กระชับ: สั้น หัวชัด", D, [
    (nrm(transient("paper", 4)), 0.0, 0.9, None),
    (nrm(transient("puff", 40)), 0.0, 0.6, None),
    (nrm(body(D, 330, 1.6, 0.12, 41)), 0.0, 0.55, (0.02, 0.38, 2.2)),
    (nrm(air(D, 600, 2500, 3.5, 42)), 0.0, 0.5, (0.08, 0.32, 2.0)),
    (nrm(shimmer(D, 43, -6, 3, 600)), 0.05, 0.3, (0.05, 0.3, 2.0)),
], [Distortion(drive_db=4), Chorus(rate_hz=1.4, depth=0.2, mix=0.25), Delay(0.05, 0.2, 0.18), Reverb(room_size=0.15, wet_level=0.12)],
    "Layered, fast: double head (paper flap + puff), quick rise 0.12 s, short tail",
    ["paper_flutter slice", "noise puff", "inharmonic partials 330 Hz base x1.6 in 0.12 s", "noise air 0.6 -> 2.5 kHz",
     "granular sand + bubbles -6 -> +3 st"],
    ["per-layer envelopes (fast)", "drive 4 dB", "chorus", "slapback 50 ms", "room 12 %", "master"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
