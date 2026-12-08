"""ALL WEAPON SOUNDS v2 (2026-12-08). User rejected v1: the bow shot still sounded like an instrument. v1 had broken the sound
rules (docs/audio/SOUND_WORKFLOW.md: no notes / chords / bells / drums / metal, user listens and picks BEFORE anything goes in game).
v2 = the same timelines with noise / foley layers only. BASIC ATTACKS are not generated here: they are the recipes the user had
already picked (collect_approved_basics.py); Grimoire never had any, so its three come from here.
    .venv/Scripts/python.exe scripts/rework_sounds_v2.py
Output = output/rework_v2/<Weapon>/ for LISTENING ONLY."""
import json
import os
import sys

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, moving_bp, n_of, place, resample_pitch, rng, save, t_axis

OUT = os.path.join(OUTPUT, "rework_v2")
LEAD = 0.20
ONLY = set(sys.argv[1:])
LIST = []

# ====================================================================== shared layers
nrm = F.nrm


def pk(dur, peak, t):
    return max(0.0, t - dur * peak)


# Every layer below is NOISE or a recorded-style foley source. No sine / square partials, no plucked-string model, no narrow
# ringing filters (all moving bands have low Q): rework v1 broke the "no notes / bells / drums / metal" rule exactly there.
def _wobble(seed, dur, rate, lo=0.3):
    """irregular (never periodic) loudness wobble"""
    n = int(dur * rate) + 2
    return np.interp(t_axis(dur) * rate, np.arange(n), rng(seed).uniform(lo, 1, n))


def thud(seed, size=1.0):
    """soft heavy contact: low noise only (same recipe as the approved greatsword body)"""
    d = 0.3 * size
    t = t_axis(d)
    x = nrm(lp(rng(seed).standard_normal(len(t)), 260) * np.exp(-t / (0.07 * size)))
    place(x, lp(F.dark_whoomp(seed + 1, 0.8 * d), 380), 0.0, 0.7)
    return nrm(x)


def slap(seed, size=1.0):
    d = 0.28 * size
    t = t_axis(d)
    r = rng(seed)
    x = nrm(lp(r.standard_normal(len(t)), 650) * np.exp(-t / (0.055 * size)))
    x += 0.5 * nrm(bp(r.standard_normal(len(t)), 350, 1900) * np.exp(-t / 0.016))
    place(x, F.stab(seed + 1, 0.09) * 0.45, 0.0, 1.0)
    return nrm(x)


def crunch(seed, dur=0.3):
    s = F.S("sand_pour")
    g = fit(resample_pitch(s[n_of(0.1):n_of(0.7)], -5), dur)
    x = nrm(lp(g, 2200) * np.exp(-t_axis(dur) / (dur * 0.35))) * 0.7
    place(x, lp(F.stab(seed, 0.12), 1300), 0.0, 1.0)
    return nrm(x)


def wood(seed, size=1.0):
    """a dull wooden knock: a slice of the wood-creak source, pitched down, + a dry tap"""
    d = 0.16 * size
    t = t_axis(d)
    c = F.S("wood_creak")
    a = int(rng(seed).uniform(0.05, 0.5) * SR)
    g = fit(resample_pitch(c[a:a + n_of(0.4)], -6 - 3 * size), d)
    x = nrm(lp(g, 1500) * np.exp(-t / (0.045 * size)))
    x += 0.8 * nrm(bp(rng(seed + 1).standard_normal(len(t)), 180, 900) * np.exp(-t / (0.02 * size)))
    return nrm(x)


def links(seed, dur=0.4, n=26, rise=False):
    """binding / chains = taut rope and leather knotting up (no metal): short dry cloth ticks"""
    r = rng(seed)
    c = F.S("cloth_swish")
    x = np.zeros(n_of(dur))
    for k in range(n):
        at = (k + r.uniform(0, 0.8)) / n * (dur - 0.05)
        L = n_of(r.uniform(0.014, 0.034))
        a = int(r.uniform(0, len(c) - L - 1))
        g = bp(c[a:a + L] * np.hanning(L), 400, 2600 + (1200 * at / dur if rise else 0))
        place(x, nrm(g), at, r.uniform(0.35, 1))
    return nrm(x)


def glow(seed, dur, rise=6, swell=0.6):
    """light gathering: airy grains rising + pulled air (approved staff 'shimmer')"""
    y = np.zeros(n_of(dur))
    place(y, F.suck(dur * 0.85, seed + 1, 350, 2300), 0.0, 0.5)
    x = nrm(F.grain_burst(seed, dur, 0, rise, 900)) * 0.8 + y
    return nrm(lp(x, 4500) * env_ar(len(x), dur * swell, dur * (1 - swell), 1.5))


def ember(seed, dur):
    return nrm(lp(F.sizzle(seed, dur), 3000) * np.exp(-t_axis(dur) / (dur * 0.45)))


def rumble(seed, dur):
    t = t_axis(dur)
    return nrm(lp(rng(seed).standard_normal(len(t)), 240) * _wobble(seed + 1, dur, 14) * env_ar(len(t), 0.02, dur - 0.02, 1.8))


def crack(seed, size=1.0):
    r = rng(seed)
    x = np.zeros(n_of(0.45 * size))
    for k in range(int(5 * size) + 2):
        d = r.uniform(0.006, 0.022)
        burst = bp(r.standard_normal(n_of(d)), 400, r.uniform(2500, 4800)) * np.exp(-t_axis(d) / (d * 0.4))
        place(x, nrm(burst), 0.0 if k == 0 else r.uniform(0.004, 0.075), 1.0 if k == 0 else r.uniform(0.25, 0.7))
    place(x, rumble(seed + 1, 0.4 * size), 0.012, 0.75)
    return nrm(x)


def growl(seed, dur, lo=170, hi=560):
    """a big beast breathing out hard: the breath source pitched far down + low rough air"""
    b = F.S("breath_exhale")
    g = fit(resample_pitch(b, -14 if lo < 140 else -10), dur)
    t = t_axis(dur)
    air = moving_bp(rng(seed).standard_normal(len(t)), lo + (hi - lo) * np.sin(np.pi * t / dur), 1.2)
    x = (nrm(lp(g, 1600)) + 0.8 * nrm(air)) * _wobble(seed + 1, dur, 32, 0.25)
    return nrm(x * env_ar(len(t), dur * 0.25, dur * 0.75, 1.4))


def thrum(seed, f=96.0, dur=0.45):
    """bowstring let go = the approved soft damped 'thup' (bow_skill_sounds_v1.string_release); f only sets how heavy"""
    size = min(1.8, max(0.7, (110.0 / f) ** 0.9))
    d = 0.14 * size
    t = t_axis(d)
    r = rng(seed)
    body = bp(r.standard_normal(len(t)), 180, 900 / size ** 0.5) * np.exp(-t / (0.022 * size))
    rattle = bp(r.standard_normal(len(t)), 900, 2600) * np.exp(-t / 0.012) * _wobble(seed + 2, d, 140, 0.1)
    c = F.S("cloth_swish")[n_of(0.3):n_of(0.42)]
    cl = fit(resample_pitch(c, -4), d) * np.exp(-t / 0.02)
    return nrm(nrm(body) + 0.45 * nrm(rattle) + 0.3 * nrm(cl))


def creak(seed, dur=0.3):
    """the approved draw creak v2: dry wood-fibre ticks speeding up and rising"""
    r = rng(seed)
    n = n_of(dur)
    x = np.zeros(n)
    c = F.S("wood_creak")
    t = 0.0
    while t < dur - 0.03:
        u = t / dur
        L = int(r.uniform(0.012, 0.03) * SR)
        a = int(r.uniform(0, len(c) - L - 1))
        g = resample_pitch(F.hp(c[a:a + L], 700) * np.hanning(L), 2 + 5 * u)
        place(x, nrm(g) * (0.3 + 0.7 * u) * r.uniform(0.5, 1), t, 1.0)
        t += r.uniform(0.02, 0.06) * (1 - 0.6 * u)
    return nrm(lp(F.hp(x, 600), 4500))


def arrow(seed, dur=0.2):
    t = np.linspace(0, 1, n_of(dur))
    x = moving_bp(rng(seed).standard_normal(len(t)), 2600 - 1100 * t, 2.5) * env_ar(len(t), 0.01, dur - 0.01, 1.6)
    return nrm(lp(x, 4800))


def thunk(seed):
    x = wood(seed, 0.75)
    place(x, F.stab(seed + 2, 0.07), 0.0, 0.8)
    return nrm(lp(x, 2600))


def heart(seed):
    """blood rage = two short hard breaths (was a drum-like heartbeat)"""
    x = np.zeros(n_of(0.42))
    b = F.S("breath_exhale")
    for at, g in ((0.0, 1.0), (0.17, 0.7)):
        p = fit(resample_pitch(b, -9), 0.14) * env_ar(n_of(0.14), 0.02, 0.12, 2)
        place(x, nrm(lp(p, 1100)), at, g)
    return nrm(x)


def thorns(seed, dur=0.35, n=9):
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        at = r.uniform(0, dur * 0.45) if k else 0.0
        place(x, resample_pitch(F.stab(seed + k, r.uniform(0.05, 0.1)), r.uniform(-6, 1)), at, r.uniform(0.4, 1))
    place(x, crunch(seed + 20, dur * 0.8), 0.01, 0.7)
    return nrm(lp(x, 3000))


def rip(seed, dur=0.16):
    t = np.linspace(0, 1, n_of(dur))
    x = moving_bp(rng(seed).standard_normal(len(t)), 500 + 1700 * t, 1.4) * (0.4 + 0.6 * t)
    place(x, F.slice_tex(seed + 1, 0.07) * 0.6, dur * 0.55, 1.0)
    return nrm(x * env_ar(len(t), dur * 0.6, dur * 0.4, 1.5))


def crystal(seed, dur=0.3, n=10, lo=1500, hi=3800):
    """frost = fine dry ice ticks (approved staff 'frost_ticks'), no glass ringing"""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        at = r.uniform(0, dur * 0.6) * (k / n) if k else 0.0
        place(x, F.slice_tex(int(r.integers(0, 10 ** 6)), 0.04), at, r.uniform(0.3, 1))
    return nrm(lp(x, 4800))


def ring_hum(seed, dur, f=520, climb=1.35):
    """a spell circle turning = a soft swirl of cold wind, rising (no hum)"""
    g = fit(F.S("wind_gust")[n_of(0.05):n_of(0.05) + n_of(max(dur, 0.4))], dur)
    u = np.linspace(0, 1, len(g))
    x = moving_bp(g, f * (1 + (climb - 1) * u), 1.1) * _wobble(seed, dur, 9, 0.55)[:len(g)]
    return nrm(lp(x, 3600) * env_ar(len(g), dur * 0.7, dur * 0.3, 1.4))


def shatter(seed, size=1.0):
    """ice breaking: grains falling + a soft crack (approved staff recipe)"""
    d = 0.4 * size
    x = np.zeros(n_of(d))
    place(x, nrm(F.grain_burst(seed, d * 0.9, 8, 1, 1500)), 0.0, 0.8)
    place(x, bp(rng(seed + 1).standard_normal(n_of(0.07)), 900, 4200) * np.exp(-t_axis(0.07) / 0.018), 0.0, 0.8)
    place(x, thud(seed + 2, 0.5 * size), 0.0, 0.45)
    return nrm(x)


def whisper(seed, dur):
    t = t_axis(dur)
    wob = _wobble(seed, dur, 9, 0.0)
    a = moving_bp(rng(seed + 1).standard_normal(len(t)), 700 + 900 * wob, 1.6)
    return nrm(lp(a * (0.3 + 0.7 * wob) * env_ar(len(t), dur * 0.35, dur * 0.65, 1.3), 3800))


def claw(seed, dur=0.17):
    x = np.zeros(n_of(dur + 0.06))
    for k in range(3):
        place(x, F.swish(dur, 350, 2100 - k * 250, seed + k, peak=0.7, width=0.18), k * 0.022, 0.8 - k * 0.15)
    return nrm(x)


def _smoke_puff(seed, dur=0.7):
    t = t_axis(dur)
    r = rng(seed)
    low = lp(r.standard_normal(len(t)), 700) * env_ar(len(t), 0.012, dur * 0.7, 3)
    hiss = bp(r.standard_normal(len(t)), 1500, 4500) * env_ar(len(t), 0.06, dur * 0.9, 2) * 0.35
    return nrm(low + hiss)


def _zip(seed, dur=0.12, f0=600, f1=1800):
    t = np.linspace(0, 1, n_of(dur))
    x = moving_bp(rng(seed).standard_normal(len(t)), f0 + (f1 - f0) * t ** 0.7, 2.0)
    return nrm(x * env_ar(len(t), 0.01, dur - 0.01, 1.5))


F.smoke_puff = _smoke_puff   # the shared one has a sine sub drop
F.zip_up = _zip              # the shared one has Q 10 (whistles)


def master(x, cut=6500, room=0.18, wet=0.10):
    x = Pedalboard([HighpassFilter(70), LowpassFilter(cut), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


# ====================================================================== the sounds: SOUNDS[weapon] = [(config key, total s, builder)]
def E(*items):
    return list(items)


def cut(seed, t, dur=0.18, lo=350, hi=2300, g=0.8):
    return (F.swish(dur, lo, hi, seed, peak=0.85, width=0.2), pk(dur, 0.85, t), g)


CUT = {"SwordShield": 6500, "Spear": 6000, "Daggers": 6500, "Bow": 6000, "Greatsword": 3200, "Staff": 6500, "Grimoire": 4800}
S = {w: [] for w in CUT}


def add(weapon, key, total, events):
    S[weapon].append((key, total, events))


# ---------------------------------------------------------------- SWORD & SHIELD: Heavenly Judge
w = "SwordShield"
add(w, "SwordShield_Slash1", 0.65, E(cut(1, LEAD, 0.2, 280, 2000, 0.9), (F.slice_tex(2, 0.05), 0.19, 0.3), (slap(3, 0.5), 0.2, 0.4), (glow(4, 0.3, 5, 0.15), 0.2, 0.25)))
add(w, "SwordShield_Slash2", 0.65, E(cut(5, LEAD, 0.18, 380, 2400, 0.85), (F.slice_tex(6, 0.05), 0.19, 0.35), (slap(7, 0.5), 0.2, 0.4), (glow(8, 0.3, 7, 0.15), 0.2, 0.25)))
add(w, "SwordShield_Bash", 0.9, E((F.whoosh(0.16, 9, 200, 1100, peak=0.9, width=0.25), pk(0.16, 0.9, 0.2), 0.55), (slap(10, 1.1), 0.2, 1.0),
                                  (wood(11, 1.3), 0.2, 0.5), (thud(12, 1.0), 0.2, 0.6), (glow(13, 0.45, 6, 0.15), 0.22, 0.3)))
add(w, "ShieldCharge_Skill", 1.55, E((F.whoosh(0.18, 101, 200, 1200, peak=0.8), 0.02, 0.5), (slap(102, 0.7), 0.18, 0.55),
                                     (lp(F.sizzle(103, 0.36), 2600), 0.2, 0.4), (F.whoosh(0.4, 104, 220, 1500, peak=0.75), 0.18, 0.75),
                                     (slap(105, 1.35), 0.55, 1.0), (thud(106, 1.1), 0.55, 0.8), (glow(107, 0.4, 6, 0.12), 0.56, 0.4),
                                     cut(108, 0.9, 0.2, 320, 2500, 0.9), (F.slice_tex(109, 0.06), 0.89, 0.4), (slap(110, 0.6), 0.9, 0.45)))
add(w, "RadiantSmite_Skill", 2.1, E((F.suck(0.6, 201, 200, 1100), 0.05, 0.35), (glow(202, 0.75, 8, 0.92), 0.05, 0.6),
                                    cut(203, 0.85, 0.26, 180, 1500, 1.0), (slap(204, 1.3), 0.85, 0.7), (thud(205, 1.6), 0.85, 1.0),
                                    (crunch(206, 0.5), 0.86, 0.6), (glow(207, 0.6, 4, 0.1), 0.86, 0.45), (ember(208, 1.1), 0.95, 0.4)))
add(w, "ShieldBash_Skill", 1.6, E((glow(301, 0.5, 5, 0.9), 0.1, 0.4), (F.suck(0.3, 302, 200, 1000), 0.22, 0.3),
                                  (F.whoosh(0.2, 303, 150, 900, peak=0.92), pk(0.2, 0.92, 0.7), 0.7), (wood(304, 2.1), 0.7, 1.0),
                                  (thud(305, 1.5), 0.7, 0.9), (slap(306, 1.2), 0.7, 0.55), (wood(307, 1.5), 0.86, 0.28),
                                  (F.zip_up(308, 0.14, 450, 1400), 0.8, 0.22)))
add(w, "SanctifiedCleave_Skill", 1.8, E((F.whoosh(0.2, 401, 250, 1300, peak=0.7), 0.1, 0.5),
                                        (F.swish(0.5, 300, 1900, 402, peak=0.5, width=0.3), 0.2, 0.75), (F.swish(0.5, 300, 2100, 403, peak=0.5, width=0.3), 0.7, 0.65),
                                        (slap(404, 0.8), 0.45, 0.65), (slap(405, 0.8), 0.7, 0.6), (slap(406, 1.0), 1.1, 0.8),
                                        (glow(407, 0.5, 7, 0.2), 0.45, 0.35), (glow(408, 0.5, 7, 0.15), 1.1, 0.4),
                                        (slap(409, 0.7), 1.34, 0.45), (wood(410, 1.0), 1.34, 0.25)))
add(w, "Consecration_Skill", 2.5, E((F.swish(0.2, 300, 1700, 501, peak=0.9), pk(0.2, 0.9, 0.5), 0.55), (thud(502, 1.1), 0.5, 0.8), (crunch(503, 0.35), 0.5, 0.6),
                                    (links(504, 0.36, 28, True), 0.52, 0.85), (links(505, 0.25, 14), 0.85, 0.8), (slap(506, 0.6), 0.85, 0.45),
                                    (links(507, 0.3, 22, True), 0.98, 0.55), (F.suck(0.27, 508, 250, 1500), 0.98, 0.35),
                                    (links(509, 0.2, 24), 1.25, 1.0), (slap(510, 1.2), 1.25, 0.8), (thud(511, 1.1), 1.25, 0.7), (glow(512, 0.5, 8, 0.1), 1.26, 0.5),
                                    (ember(513, 0.9), 1.4, 0.35)))
add(w, "BastionSlam_Skill", 2.7, E((links(601, 0.5, 14), 0.2, 0.4), (glow(602, 0.8, 6, 0.9), 0.1, 0.4),
                                   (F.whoosh(0.3, 603, 150, 900, peak=0.92), pk(0.3, 0.92, 1.0), 0.6), (wood(604, 1.7), 1.0, 0.9), (thud(605, 1.1), 1.0, 0.75), (links(606, 0.18, 12), 1.0, 0.45),
                                   (F.whoosh(0.22, 607, 170, 1000, peak=0.92), pk(0.22, 0.92, 1.3), 0.55), (wood(608, 1.5), 1.3, 0.9), (thud(609, 1.1), 1.3, 0.75), (links(610, 0.18, 12), 1.3, 0.45),
                                   (F.whoosh(0.32, 611, 120, 900, peak=0.93), pk(0.32, 0.93, 1.7), 0.75), (wood(612, 2.4), 1.7, 0.9), (thud(613, 1.9), 1.7, 1.0), (crunch(614, 0.55), 1.7, 0.7),
                                   (links(615, 0.45, 30), 1.72, 0.55), (F.zip_up(616, 0.16, 400, 1300), 1.82, 0.25)))
add(w, "HoldTheLine_Skill", 1.6, E((F.whoosh(0.3, 701, 200, 1100, peak=0.9), pk(0.3, 0.9, 0.35), 0.5), (links(702, 0.2, 12), 0.2, 0.35),
                                   (wood(703, 1.9), 0.35, 0.8), (thud(704, 1.4), 0.35, 1.0), (wood(705, 1.6), 0.39, 0.55), (wood(706, 1.8), 0.43, 0.5),
                                   (links(707, 0.2, 20), 0.36, 0.55), (crunch(708, 0.35), 0.36, 0.55), (glow(709, 0.8, 4, 0.55), 0.45, 0.35)))
add(w, "GuardedRetreat_Skill", 1.1, E((crunch(801, 0.14), 0.04, 0.5), (F.whoosh(0.34, 802, 220, 1500, peak=0.45), 0.08, 0.65),
                                      (wood(803, 1.6), 0.2, 0.7), (thud(804, 0.9), 0.2, 0.7), (crunch(805, 0.35), 0.21, 0.55), (glow(806, 0.35, 5, 0.3), 0.25, 0.3),
                                      (crunch(807, 0.2), 0.6, 0.35)))

# ---------------------------------------------------------------- SPEAR: Thunder Dragon
w = "Spear"


def thrust(seed, t, size=1.0, g=0.8):
    return (F.swish(0.14 * size, 500, 2900, seed, peak=0.88, width=0.18), pk(0.14 * size, 0.88, t), g)


add(w, "Spear_Thrust1", 0.65, E(thrust(1, LEAD), (crack(2, 0.45), 0.2, 0.6), (F.stab(3, 0.08), 0.2, 0.45)))
add(w, "Spear_Thrust2", 0.65, E(thrust(4, LEAD, 1.1), (crack(5, 0.55), 0.2, 0.65), (F.stab(6, 0.08), 0.2, 0.45)))
add(w, "Spear_Thrust3", 1.0, E((F.suck(0.18, 7, 250, 1400), 0.0, 0.35), thrust(8, LEAD, 1.4, 0.9), (crack(9, 1.0), 0.2, 0.9),
                               (thud(10, 0.9), 0.2, 0.6), (growl(11, 0.45), 0.2, 0.4)))
add(w, "GaleLunge_Skill", 1.5, E((F.suck(0.2, 101, 250, 1400), 0.02, 0.3), thrust(102, 0.28), (crack(103, 0.45), 0.28, 0.6),
                                 thrust(104, 0.4), (crack(105, 0.45), 0.4, 0.6), thrust(106, 0.52), (crack(107, 0.5), 0.52, 0.65),
                                 (F.whoosh(0.32, 108, 200, 1500, peak=0.88), pk(0.32, 0.88, 0.84), 0.7), (growl(109, 0.6), 0.55, 0.75),
                                 (crack(110, 1.2), 0.84, 1.0), (thud(111, 1.1), 0.84, 0.7)))
add(w, "CycloneSweep_Skill", 2.0, E((growl(201, 0.7), 0.05, 0.55), (F.whoosh(0.9, 202, 180, 1400, peak=0.65, width=0.4), 0.3, 0.75),
                                    (crack(203, 0.55), 0.62, 0.7), (crack(204, 0.55), 0.86, 0.7), (crack(205, 0.6), 1.1, 0.75),
                                    (F.swish(0.24, 250, 2200, 206, peak=0.85), pk(0.24, 0.85, 1.38), 0.8), (crack(207, 1.2), 1.38, 1.0), (thud(208, 1.2), 1.38, 0.75), (rumble(209, 0.6), 1.42, 0.4)))
add(w, "PinningThrust_Skill", 1.8, E(thrust(301, 0.36), (crack(302, 0.45), 0.36, 0.6), thrust(303, 0.52), (crack(304, 0.45), 0.52, 0.6),
                                     thrust(305, 0.68), (crack(306, 0.5), 0.68, 0.65), (F.suck(0.34, 307, 200, 1500), 0.74, 0.45),
                                     (F.whoosh(0.2, 308, 200, 1200, peak=0.92), pk(0.2, 0.92, 1.12), 0.7), (crack(309, 1.3), 1.12, 1.0),
                                     (wood(310, 1.8), 1.12, 0.6), (thud(311, 1.4), 1.12, 0.85), (F.zip_up(312, 0.14, 450, 1500), 1.22, 0.25), (rumble(313, 0.5), 1.15, 0.35)))
add(w, "RazorGale_Skill", 1.8, E((growl(401, 0.45, 220, 700), 0.1, 0.55),
                                 *[e for i, t in enumerate((0.4, 0.52, 0.64, 0.76)) for e in (thrust(402 + i, t), (crack(410 + i, 0.45), t, 0.55), (F.stab(420 + i, 0.07), t, 0.5))],
                                 (growl(430, 0.4, 200, 650), 0.78, 0.65), (F.stab(431, 0.12), 1.08, 0.7), (crack(432, 1.25), 1.08, 1.0), (thud(433, 1.1), 1.08, 0.75)))
add(w, "RendingFlurry_Skill", 2.1, E((F.whoosh(1.0, 501, 200, 1300, peak=0.7, width=0.4), 0.15, 0.5), (growl(502, 0.9, 160, 520), 0.2, 0.45),
                                     *[e for i, t in enumerate((0.4, 0.51, 0.62, 0.73, 0.84)) for e in (thrust(503 + i, t, 0.9, 0.65), (crack(510 + i, 0.4), t, 0.55))],
                                     (links(520, 0.34, 18, True), 0.95, 0.2), (F.suck(0.4, 521, 200, 1600), 0.96, 0.45),
                                     (growl(522, 0.5, 200, 700), 1.2, 0.6), (crack(523, 1.3), 1.38, 1.0), (thud(524, 1.3), 1.38, 0.8), (rumble(525, 0.6), 1.42, 0.4)))
add(w, "Skyfall_Skill", 2.2, E((crunch(601, 0.18), 0.08, 0.5), (F.whoosh(0.45, 602, 200, 1700, peak=0.5), 0.12, 0.7), (growl(603, 0.6, 220, 720), 0.4, 0.55),
                               (F.whoosh(0.34, 604, 180, 1500, peak=0.95), pk(0.34, 0.95, 0.98), 0.8), (crack(605, 1.4), 0.98, 1.0), (thud(606, 1.7), 0.98, 1.0), (crunch(607, 0.5), 0.99, 0.65),
                               (crack(608, 0.8), 1.12, 0.7), (crack(609, 0.9), 1.32, 0.75), (rumble(610, 0.8), 1.34, 0.5)))
add(w, "WindVault_Skill", 0.85, E((crack(701, 0.5), 0.1, 0.55), (F.whoosh(0.3, 702, 300, 2200, peak=0.5), 0.14, 0.8), (crack(703, 0.7), 0.3, 0.75), (rumble(704, 0.35), 0.32, 0.35)))
add(w, "GaleWall_Skill", 1.6, E((F.whoosh(0.9, 801, 200, 1300, peak=0.45, width=0.4), 0.1, 0.65), (growl(802, 0.9, 150, 500), 0.2, 0.7),
                                (crack(803, 0.6), 0.3, 0.6), (crack(804, 0.35), 0.62, 0.35), (crack(805, 0.35), 0.95, 0.3), (rumble(806, 0.8), 0.35, 0.35)))

# ---------------------------------------------------------------- DAGGERS: black + poison, cuts that hang, ghost blades
w = "Daggers"


def nick(seed, t, g=0.7, hi=3200):
    return [(F.swish(0.1, 600, hi, seed, peak=0.85, width=0.18), pk(0.1, 0.85, t), g), (F.slice_tex(seed + 1, 0.045), max(0, t - 0.008), g * 0.6)]


def flurry(seed, times):
    return [e for i, t in enumerate(times) for e in (*nick(seed + i * 3, t, 0.65, 2800 + i * 250), (F.stab(seed + i * 3 + 2, 0.06), t, 0.35))]


def hanging_burst(seed, t, g=1.0):
    """the cuts left in the air all go off"""
    return [(F.suck(0.18, seed, 350, 2200), max(0, t - 0.2), 0.45), (F.slice_tex(seed + 1, 0.09), t, 0.8 * g), (rip(seed + 2, 0.12), max(0, t - 0.07), 0.6),
            (F.dark_whoomp(seed + 3, 0.4), t, 0.8 * g), (F.stab(seed + 4, 0.11), t, 0.7 * g)]


add(w, "Dagger_Slash1", 0.6, E(*nick(1, LEAD, 0.85), (F.stab(3, 0.07), 0.2, 0.35)))
add(w, "Dagger_Slash2", 0.6, E(*nick(4, LEAD, 0.85, 3600), (F.stab(6, 0.07), 0.2, 0.35)))
add(w, "Dagger_Slash3", 0.8, E(*nick(7, 0.17, 0.75), *nick(9, LEAD, 0.9, 3000), (F.stab(11, 0.1), 0.2, 0.5), (F.dark_whoomp(12, 0.3), 0.2, 0.45), (lp(F.sizzle(13, 0.3), 4000), 0.23, 0.2)))
add(w, "ShadowStab_Skill", 1.6, E((F.suck(0.22, 101, 250, 1600), 0.04, 0.45), *flurry(102, (0.28, 0.4, 0.58)), *hanging_burst(120, 0.86)))
add(w, "DancingBlades_Skill", 2.0, E((F.whoosh(0.4, 201, 300, 1700, peak=0.6), 0.1, 0.45), (F.suck(0.25, 202, 300, 1800), 0.25, 0.3), *flurry(203, (0.52, 0.72, 0.92)),
                                     (F.swish(0.9, 400, 2400, 220, peak=0.55, width=0.35), 0.42, 0.3), *hanging_burst(221, 1.18)))
add(w, "NerveStrike_Skill", 1.8, E((F.suck(0.2, 301, 250, 1500), 0.06, 0.35), *flurry(302, (0.3, 0.45, 0.6)), *hanging_burst(320, 1.0),
                                   (wood(330, 1.2), 1.0, 0.45), (F.zip_up(331, 0.18, 500, 1900), 1.08, 0.35)))
add(w, "Hemorrhage_Skill", 2.1, E((F.suck(0.4, 401, 250, 1700), 0.1, 0.45), *flurry(402, (0.6, 0.8, 1.0)), (F.splash(420, 0.2), 1.0, 0.3), *hanging_burst(421, 1.32),
                                  (F.splash(430, 0.3), 1.34, 0.65), (F.bubble_pops(431, 0.55), 1.45, 0.3)))
add(w, "VenomCyclone_Skill", 2.2, E((F.suck(0.45, 501, 220, 1400), 0.15, 0.4), (F.whoosh(0.9, 502, 220, 1600, peak=0.6, width=0.4), 0.55, 0.8),
                                    *flurry(503, (0.75, 0.98, 1.21)), *nick(520, 1.38, 0.9), (F.splash(522, 0.28), 1.38, 0.7), (F.dark_whoomp(523, 0.4), 1.38, 0.55),
                                    (lp(F.sizzle(524, 0.9), 4200), 0.8, 0.28), (F.bubble_pops(525, 0.7), 1.4, 0.35)))
add(w, "UmbralFlash_Skill", 2.2, E((F.suck(0.5, 601, 200, 1800), 0.08, 0.55), (F.dark_whoomp(602, 0.35), 0.55, 0.45), (F.whoosh(0.22, 603, 400, 2400, peak=0.8), 0.6, 0.65),
                                   *flurry(604, (0.8, 0.94, 1.06)), *hanging_burst(620, 1.34, 1.15), (thud(630, 0.9), 1.34, 0.5)))
add(w, "FadeStep_Skill", 0.9, E((F.suck(0.22, 701, 250, 1900), 0.03, 0.6), (F.dark_whoomp(702, 0.35), 0.25, 0.7), (F.whoosh(0.26, 703, 300, 1900, peak=0.35), 0.22, 0.65), (whisper(704, 0.4), 0.3, 0.2)))
add(w, "SmokeVeil_Skill", 1.4, E((F.swish(0.2, 300, 1500, 801, peak=0.9), pk(0.2, 0.9, 0.25), 0.4), (F.smoke_puff(802, 0.8), 0.25, 1.0), (F.splash(803, 0.15), 0.25, 0.25),
                                 (F.whoosh(0.5, 804, 200, 1300, peak=0.35), 0.35, 0.5), (lp(F.sizzle(805, 0.8), 3800), 0.4, 0.2)))

# ---------------------------------------------------------------- BOW: the great bow
w = "Bow"


def loose(seed, t, f=96, g=0.9):
    return [(thrum(seed, f, 0.4), t, g), (arrow(seed + 1, 0.2), t + 0.012, g * 0.75)]


add(w, "Bow_Shot1", 0.65, E((creak(1, 0.17), 0.02, 0.35), *loose(2, LEAD, 128, 0.85)))
add(w, "Bow_Shot2", 0.65, E((creak(4, 0.15), 0.04, 0.35), *loose(5, LEAD, 145, 0.85)))
add(w, "Bow_Shot3", 0.95, E((creak(7, 0.2), 0.0, 0.55), *loose(8, LEAD, 92, 1.0), (F.whoosh(0.3, 10, 250, 1500, peak=0.25), 0.21, 0.45), (thud(11, 0.6), 0.2, 0.35)))
add(w, "SerratedArrow_Skill", 1.4, E((F.suck(0.2, 101, 250, 1200), 0.02, 0.3), (creak(102, 0.42), 0.08, 0.7), *loose(103, 0.52, 74, 1.0),
                                     (rip(105, 0.18), 0.55, 0.45), (thunk(106), 0.62, 0.55), (F.slice_tex(107, 0.08), 0.63, 0.35)))
add(w, "ArrowRain_Skill", 2.7, E((creak(201, 0.46), 0.1, 0.7), *loose(202, 0.6, 70, 1.0), (F.whoosh(0.5, 204, 300, 2000, peak=0.35), 0.62, 0.45),
                                 *[e for i in range(24) for e in ((arrow(210 + i, 0.14), 0.95 + i * 0.055 + (i % 3) * 0.012, 0.28), (thunk(240 + i), 1.05 + i * 0.055 + (i % 4) * 0.014, 0.42))],
                                 ))
add(w, "ShockwaveArrow_Skill", 1.6, E((creak(301, 0.4), 0.08, 0.7), (F.suck(0.4, 302, 200, 1500), 0.1, 0.45), *loose(303, 0.5, 62, 1.0),
                                      (thud(305, 1.5), 0.5, 0.75), (F.whoosh(0.6, 306, 150, 1200, peak=0.2, width=0.4), 0.5, 0.65), (crunch(307, 0.35), 0.56, 0.35)))
add(w, "SomersaultVolley_Skill", 1.2, E((F.whoosh(0.4, 401, 250, 1500, peak=0.6), 0.04, 0.55),
                                        *loose(402, 0.38, 118, 0.85), *loose(404, 0.44, 134, 0.85), *loose(406, 0.5, 150, 0.85),
                                        (thunk(410), 0.46, 0.35), (thunk(411), 0.52, 0.35), (thunk(412), 0.58, 0.4), (crunch(413, 0.16), 0.74, 0.35)))
add(w, "PinningShot_Skill", 1.5, E((creak(501, 0.24), 0.04, 0.6),
                                   *[e for i, t in enumerate((0.3, 0.38, 0.46, 0.54, 0.62)) for e in (*loose(502 + i * 2, t, 110 + i * 9, 0.75), (thunk(520 + i), t + 0.07, 0.5))],
                                   (wood(530, 1.5), 0.7, 0.6), (F.zip_up(531, 0.16, 450, 1500), 0.74, 0.3)))
add(w, "BarbedVolley_Skill", 1.8, E((creak(601, 0.34), 0.06, 0.6),
                                    *[e for i, t in enumerate((0.42, 0.76, 1.1)) for e in (*loose(602 + i * 2, t, 88 - i * 6, 0.95), (thunk(620 + i), t + 0.07, 0.55), (F.slice_tex(630 + i, 0.07), t + 0.08, 0.35))],
                                    (creak(640, 0.2), 0.52, 0.35), (creak(641, 0.2), 0.86, 0.35), (rip(642, 0.2), 1.2, 0.4)))
add(w, "EvasiveRoll_Skill", 0.9, E((F.whoosh(0.34, 701, 200, 1300, peak=0.45), 0.06, 0.75), (crunch(702, 0.18), 0.2, 0.45), (F.swish(0.2, 300, 1500, 703), 0.2, 0.3), (crunch(704, 0.16), 0.42, 0.4)))
add(w, "MirageStep_Skill", 1.1, E((F.suck(0.14, 801, 300, 2000), 0.0, 0.5), (F.whoosh(0.34, 802, 300, 2200, peak=0.35), 0.13, 0.65),
                                  (glow(803, 0.5, 6, 0.2), 0.16, 0.45), (whisper(804, 0.45), 0.2, 0.2), (thrum(805, 160, 0.25), 0.14, 0.3)))

# ---------------------------------------------------------------- GREATSWORD: Blood Rage
w = "Greatsword"


def hew(seed, t, dur=0.26, g=1.0):
    return (F.swish(dur, 140, 1200, seed, peak=0.88, width=0.2), pk(dur, 0.88, t), g)


add(w, "Greatsword_Chop", 0.9, E(hew(1, LEAD, 0.2), (thud(2, 1.0), 0.2, 0.8), (F.stab(3, 0.12), 0.2, 0.6), (rip(4, 0.1), 0.14, 0.3)))
add(w, "Greatsword_Sweep", 0.9, E(hew(5, LEAD, 0.2), (F.whoosh(0.3, 6, 150, 900, peak=0.5), 0.06, 0.5), (thud(7, 0.9), 0.2, 0.7), (F.stab(8, 0.12), 0.2, 0.55)))
add(w, "Greatsword_Slam", 1.2, E((growl(9, 0.3, 110, 380), 0.0, 0.35), hew(10, LEAD, 0.2), (thud(11, 1.7), 0.2, 1.0), (thorns(12, 0.4), 0.2, 0.6), (F.dark_whoomp(13, 0.5), 0.21, 0.4)))
add(w, "CinderCleave_Skill", 1.6, E((F.whoosh(0.3, 101, 160, 1100, peak=0.75), 0.02, 0.6), hew(102, 0.28), (thud(103, 0.8), 0.28, 0.7), (rip(104, 0.1), 0.2, 0.4),
                                    hew(105, 0.5), (thud(106, 0.9), 0.5, 0.75), (rip(107, 0.1), 0.42, 0.4),
                                    hew(108, 0.78, 0.3), (thud(109, 1.4), 0.78, 1.0), (thorns(110, 0.4), 0.79, 0.65), (F.dark_whoomp(111, 0.5), 0.79, 0.5)))
add(w, "SearingUppercut_Skill", 2.2, E((F.swish(0.2, 200, 1400, 201, peak=0.9), pk(0.2, 0.9, 0.3), 0.7), (F.stab(202, 0.14), 0.3, 0.8), (thud(203, 0.8), 0.3, 0.7),
                                       (rip(204, 0.2), 0.48, 0.65), (thud(205, 0.8), 0.66, 0.65), (heart(206), 0.42, 0.55),
                                       (rip(207, 0.22), 0.72, 0.75), (thud(208, 1.0), 0.92, 0.8), (thorns(209, 0.25, 6), 0.92, 0.45),
                                       (growl(210, 0.35, 120, 420), 0.88, 0.45), hew(211, 1.24, 0.24), (rip(212, 0.18), 1.12, 0.85),
                                       (thud(213, 1.4), 1.24, 0.9), (thorns(214, 0.35), 1.25, 0.6), (ember(215, 0.6), 1.4, 0.2)))
add(w, "MagmaCrusher_Skill", 1.8, E((growl(301, 0.5, 100, 340), 0.05, 0.45), hew(302, 0.6, 0.34), (slap(303, 1.7), 0.6, 0.9), (thud(304, 1.8), 0.6, 1.0),
                                    (F.whoosh(0.55, 305, 120, 800, peak=0.2, width=0.4), 0.61, 0.5), (wood(306, 2.2), 0.6, 0.5), (F.zip_up(307, 0.2, 300, 900), 0.74, 0.25)))
add(w, "PowerSlash_Skill", 2.9, E((F.whoosh(0.34, 401, 150, 1000, peak=0.9), pk(0.34, 0.9, 0.7), 0.7), (thud(402, 1.2), 0.7, 0.9), (F.stab(403, 0.14), 0.7, 0.7), (thorns(404, 0.35, 7), 0.71, 0.6),
                                  (growl(405, 0.36, 110, 380), 0.74, 0.45), (heart(406), 0.84, 0.4),
                                  (thud(407, 1.4), 1.1, 0.95), (thorns(408, 0.4, 10), 1.1, 0.75),
                                  (growl(409, 0.36, 120, 440), 1.14, 0.55), (heart(410), 1.26, 0.45),
                                  (thud(411, 1.9), 1.5, 1.0), (thorns(412, 0.55, 15), 1.5, 0.95), (F.dark_whoomp(413, 0.8), 1.5, 0.6), (rumble(414, 0.8), 1.55, 0.4),
                                  (rip(415, 0.22), 1.95, 0.45)))
add(w, "FlameWave_Skill", 1.6, E(hew(501, 0.35, 0.28), (rip(502, 0.12), 0.27, 0.5), (thud(503, 1.0), 0.35, 0.7), (F.whoosh(0.7, 504, 160, 1300, peak=0.3, width=0.4), 0.36, 0.6),
                                 (thorns(505, 0.25, 6), 0.38, 0.65), (thorns(506, 0.25, 6), 0.52, 0.55), (thorns(507, 0.25, 6), 0.66, 0.5), (thorns(508, 0.3, 8), 0.8, 0.45)))
add(w, "LeapSlam_Skill", 2.0, E((crunch(601, 0.2), 0.06, 0.6), (F.whoosh(0.42, 602, 150, 1100, peak=0.55), 0.1, 0.7), (growl(603, 0.45, 120, 420), 0.3, 0.5),
                                hew(604, 0.8, 0.36), (thud(605, 2.0), 0.8, 1.0), (thorns(606, 0.55, 16), 0.8, 0.9), (F.dark_whoomp(607, 0.8), 0.8, 0.65), (rumble(608, 0.8), 0.86, 0.45)))
add(w, "GreatParry_Skill", 1.5, E((F.swish(0.3, 200, 1200, 701), 0.05, 0.55), (F.whoosh(0.9, 702, 180, 1100, peak=0.5, width=0.4), 0.2, 0.55),
                                  (heart(703), 0.45, 0.55), (heart(704), 0.95, 0.45), (wood(705, 1.5), 0.5, 0.4)))
add(w, "GreatParry_Counter", 1.4, E((shatter(711, 0.8), 0.0, 0.35), (slap(712, 1.2), 0.0, 0.7), (F.whoosh(0.22, 713, 200, 1500, peak=0.85), 0.04, 0.8),
                                    hew(714, 0.34, 0.2), (thud(715, 1.0), 0.34, 0.8), hew(716, 0.56, 0.22), (thud(717, 1.6), 0.56, 1.0), (thorns(718, 0.35), 0.57, 0.7), (growl(719, 0.4, 120, 420), 0.5, 0.4)))
add(w, "SanguineBulwark_Skill", 1.6, E((F.whoosh(0.4, 801, 140, 900, peak=0.9), pk(0.4, 0.9, 0.5), 0.5), (thud(802, 1.5), 0.5, 0.95), (thorns(803, 0.5, 14), 0.5, 1.0),
                                       (heart(804), 0.72, 0.5), (growl(805, 0.5, 100, 340), 0.52, 0.4)))

# ---------------------------------------------------------------- STAFF: spell rings + prisms
w = "Staff"


def release(seed, t, size=1.0, g=0.8):
    return [(F.swish(0.18 * size, 500, 2600, seed, peak=0.85), pk(0.18 * size, 0.85, t), g * 0.6), (crystal(seed + 1, 0.18 * size, int(6 * size)), t, g * 0.55), (thud(seed + 2, 0.45 * size), t, g * 0.45)]


add(w, "Staff_OrbLight", 0.65, E((ring_hum(1, 0.2, 620), 0.0, 0.4), *release(2, LEAD)))
add(w, "Staff_OrbCurve", 0.65, E((ring_hum(5, 0.2, 740), 0.0, 0.4), *release(6, LEAD, 1.1)))
add(w, "Staff_OrbBig", 1.0, E((ring_hum(9, 0.22, 460, 1.6), 0.0, 0.5), *release(10, LEAD, 1.7, 1.0), (F.whoosh(0.35, 13, 200, 1200, peak=0.2), 0.2, 0.4)))
add(w, "AetherOrb_Skill", 2.1, E((ring_hum(101, 0.75, 430, 1.7), 0.0, 0.6), *release(102, 0.3, 1.2),
                                 *[e for i, t in enumerate((0.75, 1.02, 1.29)) for e in ((shatter(110 + i, 0.55), t, 0.55), (ring_hum(115 + i, 0.2, 700 + i * 90), max(0, t - 0.18), 0.3))],
                                 (F.suck(0.14, 120, 300, 1800), 1.28, 0.4), (shatter(121, 1.1), 1.42, 0.95), (thud(122, 1.0), 1.42, 0.6)))
add(w, "ArcaneComet_Skill", 2.3, E((ring_hum(201, 0.4, 380, 1.5), 0.0, 0.55), *release(202, 0.3, 1.0, 0.6),
                                   (shatter(210, 0.45), 0.4, 0.4), (shatter(211, 0.45), 0.75, 0.45), (crystal(212, 0.3, 10), 1.1, 0.4), (ring_hum(213, 0.4, 560, 2.0), 0.72, 0.45),
                                   (F.whoosh(0.45, 214, 220, 1800, peak=0.92), pk(0.45, 0.92, 1.55), 0.8), (shatter(215, 1.4), 1.55, 1.0), (thud(216, 1.6), 1.55, 0.95), (rumble(217, 0.6), 1.58, 0.35)))
add(w, "Blizzard_Skill", 2.6, E((ring_hum(301, 0.6, 340, 1.6), 0.0, 0.5), (F.whoosh(1.9, 302, 250, 1600, peak=0.5, width=0.45), 0.35, 0.65), (F.whoosh(1.4, 303, 400, 2200, peak=0.6, width=0.4), 0.7, 0.35),
                                *[e for i, t in enumerate((0.4, 0.74, 1.08, 1.42)) for e in ((shatter(310 + i, 0.55), t, 0.5), (crystal(320 + i, 0.32, 9), t + 0.12, 0.28))],
                                (shatter(330, 1.0), 1.62, 0.85), (thud(331, 0.9), 1.62, 0.5)))
add(w, "GlacialSlam_Skill", 1.7, E((F.whoosh(0.32, 401, 200, 1300, peak=0.9), pk(0.32, 0.9, 0.42), 0.55), (thud(402, 1.3), 0.42, 0.85), (shatter(403, 0.7), 0.42, 0.7),
                                   (shatter(404, 0.65), 0.6, 0.65), (shatter(405, 0.75), 0.78, 0.7), (crystal(406, 0.3, 14, 1100, 2800), 0.86, 0.4),
                                   (shatter(407, 1.3), 1.04, 1.0), (thud(408, 1.2), 1.04, 0.75), (F.zip_up(409, 0.14, 400, 1300), 1.12, 0.2)))
add(w, "IceShackle_Skill", 1.7, E((ring_hum(501, 0.22, 560, 1.5), 0.0, 0.5), (shatter(502, 0.4), 0.22, 0.45), (crystal(503, 0.28, 14, 1200, 3000), 0.46, 0.55), (links(504, 0.28, 14, True), 0.46, 0.2),
                                  (crystal(505, 0.3, 16, 1300, 3400), 0.7, 0.6), (F.suck(0.3, 506, 300, 1700), 0.72, 0.35), (shatter(507, 1.0), 1.05, 0.95), (wood(508, 1.1), 1.05, 0.45), (thud(509, 0.8), 1.05, 0.5)))
add(w, "RimeNeedle_Skill", 1.6, E((ring_hum(601, 0.24, 800, 1.4), 0.0, 0.45),
                                  *[e for i, t in enumerate((0.34, 0.56, 0.78)) for e in ((arrow(610 + i, 0.14), max(0, t - 0.1), 0.55), (shatter(620 + i, 0.4), t, 0.55))],
                                  (arrow(630, 0.18), 0.93, 0.7), (shatter(631, 1.0), 1.07, 0.95), (thud(632, 0.7), 1.07, 0.45)))
add(w, "FrostBarrier_Skill", 1.4, E((ring_hum(701, 0.34, 420, 1.8), 0.0, 0.55), (crystal(702, 0.36, 20, 900, 3000), 0.18, 0.7), (shatter(703, 0.6), 0.34, 0.5), (wood(704, 1.3), 0.34, 0.45),
                                    (glow(705, 0.7, 5, 0.3), 0.36, 0.4)))
add(w, "BlinkAway_Skill", 0.9, E((F.suck(0.24, 801, 300, 2200), 0.01, 0.65), (shatter(802, 0.5), 0.25, 0.55), (F.whoosh(0.28, 803, 350, 2200, peak=0.3), 0.25, 0.55), (crystal(804, 0.3, 9), 0.34, 0.35)))

# ---------------------------------------------------------------- GRIMOIRE: shadow summons
w = "Grimoire"


def swipe(seed, t, g=0.85, size=1.0):
    return [(claw(seed, 0.16 * size), pk(0.16 * size, 0.75, t), g), (F.stab(seed + 4, 0.09), t, g * 0.55), (F.dark_whoomp(seed + 5, 0.28 * size), t, g * 0.45)]


def summon(seed, dur=0.3, g=0.6):
    return [(F.suck(dur, seed, 180, 1300), 0.0, g), (whisper(seed + 1, dur + 0.35), 0.0, g * 0.6), (nrm(F.grain_burst(seed + 2, 0.2, -3, 2, 500)), 0.0, 0.25)]


def giant(seed, t, size=1.5, g=1.0):
    return [(F.whoosh(0.3, seed, 120, 800, peak=0.9), pk(0.3, 0.9, t), g * 0.55), (thud(seed + 1, size), t, g), (F.dark_whoomp(seed + 2, 0.6), t, g * 0.7), (crunch(seed + 3, 0.3), t + 0.01, g * 0.35)]


add(w, "Grimoire_Cast1", 0.65, E((whisper(1, 0.3), 0.02, 0.5), (F.suck(0.18, 2, 250, 1400), 0.02, 0.45), (F.dark_whoomp(3, 0.3), 0.2, 0.8), (F.swish(0.14, 400, 2000, 4), 0.14, 0.45)))
add(w, "Grimoire_Cast2", 0.65, E((whisper(5, 0.3), 0.02, 0.5), (F.suck(0.18, 6, 300, 1600), 0.02, 0.45), (F.dark_whoomp(7, 0.3), 0.2, 0.8), (claw(8, 0.14), 0.12, 0.45)))
add(w, "Grimoire_Cast3", 1.0, E((whisper(9, 0.45), 0.0, 0.6), (F.suck(0.2, 10, 180, 1300), 0.0, 0.55), (F.dark_whoomp(11, 0.55), 0.2, 1.0), (thud(12, 0.9), 0.2, 0.6), (claw(13, 0.2), 0.12, 0.5)))
add(w, "GnawingShade_Skill", 1.4, E(*summon(101, 0.17), *swipe(110, 0.18, 0.7), *swipe(120, 0.38, 0.8), (growl(130, 0.3, 200, 640), 0.4, 0.35), *swipe(131, 0.66, 1.0, 1.2), (thud(140, 0.8), 0.66, 0.45)))
add(w, "NightClap_Skill", 1.7, E(*summon(201, 0.38), *giant(210, 0.4, 1.2, 0.8), (F.suck(0.4, 220, 200, 1500), 0.44, 0.55), (slap(221, 2.0), 0.85, 0.85), *giant(222, 0.85, 1.9, 1.0), (rumble(230, 0.6), 0.9, 0.35)))
add(w, "ShadowBind_Skill", 1.8, E(*summon(301, 0.26), (links(310, 0.3, 16, True), 0.24, 0.3), (claw(311, 0.18), 0.18, 0.6), (F.dark_whoomp(312, 0.4), 0.28, 0.7),
                                  (creak(313, 0.55), 0.36, 0.4), (F.suck(0.3, 314, 200, 1400), 0.66, 0.45), *swipe(320, 0.95, 1.0, 1.3), (wood(330, 1.4), 0.95, 0.5), (F.zip_up(331, 0.16, 350, 1100), 1.04, 0.2)))
add(w, "DevouringMire_Skill", 2.3, E(*summon(401, 0.36), (F.bubble_pops(410, 1.5, -9, (0.8, 1.2)), 0.3, 0.55), (F.splash(411, 0.3), 0.38, 0.6), (F.dark_whoomp(412, 0.4), 0.38, 0.6),
                                     *swipe(420, 0.68, 0.7), (F.splash(425, 0.24), 0.68, 0.45), *swipe(430, 0.98, 0.75), (F.splash(435, 0.24), 0.98, 0.45),
                                     (F.suck(0.45, 440, 150, 1100), 1.05, 0.55), (growl(441, 0.55, 100, 340), 1.1, 0.5), *giant(450, 1.5, 1.7, 1.0), (F.splash(455, 0.4), 1.5, 0.6)))
add(w, "ShadowSwap_Skill", 1.8, E(*summon(501, 0.3), (F.whoosh(0.2, 510, 300, 1900, peak=0.8), 0.22, 0.65), *swipe(511, 0.4, 0.85), (F.suck(0.18, 520, 300, 1900), 0.44, 0.55),
                                  (F.dark_whoomp(521, 0.3), 0.65, 0.75), *swipe(530, 0.65, 0.9), (growl(540, 0.35, 180, 600), 0.7, 0.35), *swipe(550, 1.05, 1.0, 1.3), (thud(560, 1.0), 1.05, 0.7)))
add(w, "GiantsFist_Skill", 2.0, E(*summon(601, 0.38), (growl(605, 0.55, 90, 300), 0.1, 0.6), *giant(610, 0.4, 1.4, 0.85), *giant(620, 0.75, 1.6, 0.9), (growl(630, 0.4, 100, 330), 0.82, 0.45),
                                  *giant(640, 1.2, 2.1, 1.0), (rumble(650, 0.7), 1.25, 0.45)))
add(w, "UmbralVeil_Skill", 1.4, E((F.suck(0.25, 701, 200, 1400), 0.0, 0.65), (F.smoke_puff(702, 0.7), 0.25, 0.8), (whisper(703, 0.9), 0.2, 0.55), (F.dark_whoomp(704, 0.5), 0.25, 0.6)))
add(w, "GiantsEmbrace_Skill", 1.5, E(*summon(801, 0.32), (growl(802, 0.6, 90, 300), 0.1, 0.55), *giant(810, 0.34, 1.7, 0.95), (creak(820, 0.4), 0.45, 0.35), (F.dark_whoomp(821, 0.6), 0.5, 0.45)))

# ====================================================================== render
for weapon, items in S.items():
    if ONLY and weapon not in ONLY:
        continue
    room, wet = (0.3, 0.14) if weapon in ("Grimoire", "Staff") else (0.18, 0.10)
    for key, total, events in items:
        if weapon != "Grimoire" and not key.endswith("_Skill") and key != "GreatParry_Counter":
            continue
        basic = not key.endswith("_Skill") and key != "GreatParry_Counter"
        x = np.zeros(n_of(total))
        for layer, at, g in events:
            place(x, layer, at, g)
        path = os.path.join(OUT, weapon, key + ".wav")
        save(path, master(x, CUT[weapon], 0.12 if basic else room, 0.06 if basic else wet))
        LIST.append({"weapon": weapon, "key": key, "file": path, "seconds": total})
    print("wrote", weapon, len(items), flush=True)

if not ONLY:
    with open(os.path.join(OUT, "list.json"), "w", encoding="utf-8") as f:
        json.dump(LIST, f, indent=1)
print(len(LIST), "sounds ->", OUT)
