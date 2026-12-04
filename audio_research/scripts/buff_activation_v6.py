"""BUFF ACTIVATION - research round v6 (user brief 2026-12-04, Phase 3): a GAME SFX, not music. Classic MMORPG feel as an
emotional reference only (no claim about how any real game made its sounds). No notes / chords / melody, no drums, no metal
hits / bells, no explosions, no UI clicks, no sci-fi. 0.3-0.6 s, clear head, weight, tight.
Built from the procedural foley sources (sources/procedural) + filtered noise + inharmonic texture + pedalboard processing.
8 variations, each a different DESIGN APPROACH (not re-pitched copies). The user listens and picks - nothing is chosen here.
-> output/buff_activation_v6/BA_0<n>_<name>.wav  + recipes.json (sources + processing per variation, read by the preview)

    .venv/Scripts/python.exe scripts/buff_activation_v6.py
"""
import json
import os

import numpy as np
from pedalboard import (Chorus, Compressor, Delay, Distortion, Gain, HighShelfFilter, HighpassFilter, Limiter,
                        LowShelfFilter, LowpassFilter, Pedalboard, Phaser, PitchShift, Reverb)

from dsp import (OUTPUT, SOURCES, SR, bp, env_ar, fade, fit, grains, hp, load, lp, moving_bp, n_of, norm, place,
                 resample_pitch, rng, save, stretch_pitch, t_axis)

OUT = os.path.join(OUTPUT, "buff_activation_v6")
SRC = os.path.join(SOURCES, "procedural")
RECIPES = []


def S(name):
    return load(os.path.join(SRC, name + ".wav")).astype(np.float64)


def fx(chain, x):
    return Pedalboard(chain)(np.asarray(x, dtype=np.float32), SR).astype(np.float64)


def finish(x, dur):
    """common master: tidy lows, glue, limiter, fit length, fades, -1 dBFS."""
    x = fx([HighpassFilter(110), LowpassFilter(9000), Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=80)], x)
    x = fade(fit(x, dur), 0.001, 0.04)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-12) * 10 ** (-15 / 20)      # loudness-match: every variation RMS -15 dBFS
    x = fx([Limiter(threshold_db=-1.5, release_ms=60)], x)
    return np.clip(x, -0.89, 0.89)


def out(idx, key, title, x, dur, approach, sources, processing):
    x = finish(x, dur)
    name = f"BA_{idx:02d}_{key}"
    save(os.path.join(OUT, name + ".wav"), x)
    RECIPES.append({"id": name, "title": title, "approach": approach, "sources": sources, "processing": processing})
    print("wrote", name, f"{len(x) / SR:.2f} s")


def rise_curve(n, a, b, power=1.0):
    return a + (b - a) * (np.linspace(0, 1, n) ** power)


# ===================================================================== 1 PROCESSED FOLEY (cloth + hand rub)
D = 0.5
cloth = S("cloth_swish")
rev = cloth[::-1][n_of(0.25):]                                    # reversed swish = energy GATHERING in
rev = resample_pitch(rev, 7)                                      # tape pitch-up: smaller, quicker, brighter
rev = fit(rev, 0.30)
snap = fit(resample_pitch(cloth[n_of(0.25):n_of(0.55)], 5), 0.2)  # forward swing pitched an octave up = the "snap"
rub = fit(resample_pitch(S("hand_rub"), 5), D) * env_ar(n_of(D), 0.02, 0.45, 2)
x = np.zeros(n_of(D))
place(x, rev * np.linspace(0.2, 1, len(rev)), 0.0)
place(x, snap, 0.27, 1.2)
place(x, bp(rub, 1500, 5000), 0.27, 0.3)
x = fx([Distortion(drive_db=8), LowpassFilter(5500), LowShelfFilter(400, gain_db=3), Delay(0.045, 0.2, 0.18)], x)
out(1, "foley_cloth", "Processed Foley: ผ้าสะบัด", x, D, "Organic foley เป็นหลัก",
    ["cloth_swish (reversed + pitched +7 st)", "cloth_swish (forward, +5 st) = snap", "hand_rub (+5 st, 1.5-5 kHz)"],
    ["reverse", "tape pitch-up", "band-pass", "drive 8 dB", "LPF 5.5 kHz", "low-shelf +3 dB @400", "slapback 45 ms", "master: HPF 110, LPF 9k, comp 3:1, RMS -15 dBFS, limiter"])

# ===================================================================== 2 NOISE TEXTURE (shaped noise only)
D = 0.45
r = rng(21)
n = r.standard_normal(n_of(D))
centre = np.concatenate([rise_curve(n_of(0.22), 500, 3200, 1.6), rise_curve(n_of(D) - n_of(0.22), 3200, 2600)])
body = moving_bp(n, centre, 6.0) * env_ar(n_of(D), 0.18, 0.27, 1.5)        # resonant "vowel" sweeping UP
head = hp(r.standard_normal(n_of(0.012)), 1500) * np.exp(-np.arange(n_of(0.012)) / 60)
air = hp(r.standard_normal(n_of(D)), 6000) * env_ar(n_of(D), 0.2, 0.2, 2) * 0.15
x = np.zeros(n_of(D))
place(x, body, 0.0)
place(x, head, 0.18, 2.5)
x += air
x = fx([Phaser(rate_hz=3.0, depth=0.6, mix=0.4), Reverb(room_size=0.15, wet_level=0.12, dry_level=0.9)], x)
out(2, "noise_sweep", "Noise Texture: noise กวาดขึ้น", x, D, "Noise texture เป็นหลัก (ไม่มี oscillator เลย)",
    ["white noise (generated)"],
    ["resonant band-pass q6 sweeping 0.5 -> 3.2 kHz (rising = buff)", "12 ms high-passed noise transient at the peak",
     "air layer > 6 kHz", "phaser 3 Hz", "small room reverb 12 %", "master"])

# ===================================================================== 3 INHARMONIC TONAL LAYER (atonal partial cluster)
D = 0.5
t = t_axis(D)
ratios = (1.0, 1.413, 2.087, 2.759, 3.618, 4.271)                 # irrational ratios: no pitch, no chord
glide = 1 + 0.55 * np.clip(t / 0.2, 0, 1) ** 0.7                   # the whole cluster lifts
x = np.zeros_like(t)
for k, rr in enumerate(ratios):
    f = 210 * rr * glide * (1 + 0.004 * rng(30 + k).standard_normal())
    am = 1 + 0.3 * np.sin(2 * np.pi * (11 + 5 * k) * t)             # beating, unstable = not an instrument
    x += np.sin(2 * np.pi * np.cumsum(f) / SR) * am / (1 + 0.5 * k)
x *= env_ar(len(t), 0.06, 0.42, 1.8)
ring = x * np.sin(2 * np.pi * 73 * t)                              # ring-mod sidebands -> metallic-free roughness
noise = bp(rng(31).standard_normal(len(t)), 1500, 5000) * env_ar(len(t), 0.005, 0.08, 3) * 0.6
x = x + 0.5 * ring + noise
x = fx([Distortion(drive_db=6), LowpassFilter(5000), Chorus(rate_hz=1.5, depth=0.3, mix=0.35), Reverb(room_size=0.2, wet_level=0.15)], x)
out(3, "inharmonic_swell", "Inharmonic Tonal: กลุ่มเสียงไม่ลงคีย์", x, D, "Inharmonic / atonal tonal layer",
    ["6 sine partials at irrational ratios 1 : 1.41 : 2.09 : 2.76 : 3.62 : 4.27 (generated)", "band noise burst"],
    ["cluster lifts x1.55 in 0.2 s", "per-partial AM 11-36 Hz (beating)", "ring modulation 73 Hz", "drive 6 dB", "LPF 5 kHz",
     "chorus", "room reverb 15 %", "master"])

# ===================================================================== 4 ORGANIC + PROCESSED SYNTH (breath + riser)
D = 0.55
br = fit(resample_pitch(S("breath_inhale")[n_of(0.15):], 4), D) * env_ar(n_of(D), 0.25, 0.3, 1.5)
t = t_axis(D)
f = 180 * 2 ** (2.2 * np.clip(t / 0.28, 0, 1) ** 1.4)               # a riser (gliding, never settling on a note)
saw = sum(np.sin(k * 2 * np.pi * np.cumsum(f * (1 + 0.006 * k)) / SR) / k for k in range(1, 9))
saw = moving_bp(saw, 300 + 2500 * np.clip(t / 0.3, 0, 1), 2.0) * env_ar(len(t), 0.2, 0.3, 2) * 0.5
flap = fit(S("paper_flutter")[n_of(0.4):n_of(0.48)], 0.08)
x = br + saw
place(x, hp(flap, 1500) * np.hanning(len(flap)), 0.26, 1.4)
x = fx([Phaser(rate_hz=5, depth=0.5, mix=0.35), Distortion(drive_db=5), Delay(0.06, 0.25, 0.2), HighShelfFilter(5000, gain_db=-4)], x)
out(4, "breath_riser", "Organic + Synth: ลมหายใจ + riser", x, D, "Organic + processed synth",
    ["breath_inhale (+4 st)", "8-partial saw riser gliding up 2.2 octaves (generated, no fixed note)", "paper_flutter slice = head"],
    ["riser through moving band-pass 0.3-2.8 kHz", "phaser 5 Hz", "drive 5 dB", "delay 60 ms", "high-shelf -4 dB", "master"])

# ===================================================================== 5 GRANULAR TEXTURE (sand + fire + breath cloud)
D = 0.5
pool = np.concatenate([S("sand_pour"), S("fire_crackle"), S("breath_exhale")])
g = grains(pool, D, density=lambda u: 80 + 900 * u * (1 - u) * 4, grain_ms=lambda u: 25 - 15 * u,
           pitch_st=lambda u: -9 + 12 * u, seed=51, spread=2.5)
g *= env_ar(n_of(D), 0.12, 0.38, 1.4)
x = fx([HighpassFilter(300), LowpassFilter(5000), LowShelfFilter(600, gain_db=4), Compressor(-24, 4, 2, 60), Reverb(room_size=0.25, wet_level=0.18, dry_level=0.85)], g)
out(5, "granular_cloud", "Granular: เมฆเม็ดเสียง", x, D, "Granular texture",
    ["sand_pour + fire_crackle + breath_exhale (grain pool)"],
    ["grains 25 -> 10 ms", "density 80 -> ~1000 grains/s -> thins", "grain pitch -9 -> +3 st (rising) +-2.5 st spray",
     "HPF 300", "LPF 5 kHz", "low-shelf +4 dB", "comp 4:1", "room reverb 18 %", "master"])

# ===================================================================== 6 LAYERED MAGICAL ACTIVATION (full stack)
D = 0.55
t = t_axis(D)
head = fit(resample_pitch(S("wood_creak")[n_of(0.45):n_of(0.6)], 9), 0.05) * np.exp(-t_axis(0.05) / 0.012)     # transient
body = np.zeros_like(t)
for k, rr in enumerate((1.0, 1.52, 2.31, 3.17)):                                                              # inharmonic body
    body += np.sin(2 * np.pi * np.cumsum(260 * rr * (1 + 0.4 * np.clip(t / 0.15, 0, 1))) / SR) / (1 + k)
body = lp(body, 3000) * env_ar(len(t), 0.03, 0.4, 2) * 0.35
air = moving_bp(rng(61).standard_normal(len(t)), rise_curve(len(t), 800, 4200, 0.6), 2.5) * env_ar(len(t), 0.1, 0.4, 1.5) * 0.6
bub = fit(resample_pitch(S("water_bubbles"), 12), D) * env_ar(len(t), 0.08, 0.4, 2) * 0.35                     # texture
x = body + air + bub
place(x, head, 0.0, 1.6)
x = fx([Distortion(drive_db=4), Delay(0.09, 0.3, 0.22), Reverb(room_size=0.2, wet_level=0.12)], x)
out(6, "layered_stack", "Layered Magical: ซ้อน 4 ชั้น", x, D, "Layered magical activation (transient / body / air / texture / tail)",
    ["wood_creak slice +9 st = transient", "4 inharmonic partials = body", "noise = air", "water_bubbles +12 st = texture"],
    ["each layer its own envelope", "air band-pass sweeping 0.8-4.2 kHz", "drive 4 dB", "delay 90 ms = tail", "room 12 %", "master"])

# ===================================================================== 7 PITCH-SHIFTED ORGANIC (bubbles + reversed wind)
D = 0.5
bub = S("water_bubbles")
bub = stretch_pitch(bub, rise_curve(n_of(0.9), 1.0, 3.2, 1.3))                 # speed ramps up = bubbles rise in pitch
bub = fit(bub, D) * env_ar(n_of(D), 0.05, 0.42, 1.6)
wind = fit(resample_pitch(S("wind_gust")[::-1], 10), D) * env_ar(n_of(D), 0.25, 0.25, 2) * 0.7
x = bub + bp(wind, 900, 6000)
x = fx([PitchShift(semitones=3), Chorus(rate_hz=2.5, depth=0.25, mix=0.3), HighShelfFilter(6000, gain_db=-3), Reverb(room_size=0.18, wet_level=0.14)], x)
out(7, "liquid_rise", "Pitch-shifted Organic: ฟองน้ำพุ่งขึ้น", x, D, "Pitch-shifted organic sound",
    ["water_bubbles (variable-speed ramp x1 -> x3.2)", "wind_gust (reversed, +10 st)"],
    ["variable-speed playback = rising", "reverse", "tape pitch-up", "pitch shift +3 st", "chorus", "high-shelf -3 dB", "room 14 %", "master"])

# ===================================================================== 8 BREATH / VOICE FORMANT (shaped breath "hah")
D = 0.45
n = rng(81).standard_normal(n_of(D))
t = t_axis(D)
f1 = rise_curve(len(t), 450, 850, 0.6)
f2 = rise_curve(len(t), 900, 1700, 0.6)
voice = moving_bp(n, f1, 7) + 0.7 * moving_bp(n, f2, 8) + 0.25 * moving_bp(n, f2 * 2.1, 9)   # breathy "hhaAH" rising
voice *= env_ar(len(t), 0.07, 0.36, 1.7)
inh = fit(resample_pitch(S("breath_inhale")[n_of(0.2):], 3), 0.12) * np.linspace(0, 1, n_of(0.12))
x = np.zeros_like(t)
place(x, inh, 0.0, 0.6)
place(x, voice, 0.05)
x = x + 0.35 * x * np.sin(2 * np.pi * 47 * t)                            # slight ring-mod = not human, not a note
x = fx([Distortion(drive_db=7), Delay(0.05, 0.2, 0.2), Reverb(room_size=0.15, wet_level=0.1)], x)
out(8, "breath_formant", "Breath Formant: ลมหายใจ 'ฮ้า'", x, D, "Breath / voice formant (no pitch, noise through moving formants)",
    ["noise through 3 moving formants (generated)", "breath_inhale (+3 st) as pre-breath"],
    ["formants F1 450->850 Hz, F2 900->1700 Hz (opening = rising feel)", "ring-mod 47 Hz", "drive 7 dB", "slapback 50 ms", "room 10 %", "master"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print("recipes", len(RECIPES))
