"""Reusable procedural FOLEY layer generators (the research method: organic-model sources shaped by the physics of the action,
no oscillators playing notes). Each returns a float64 mono array at dsp.SR, peak ~1. Kept warm: nothing is meant to sit
above ~6 kHz (user: no shrill sounds). Used by the per-weapon skill sound scripts.
"""
import os

import numpy as np

from dsp import SOURCES, SR, bp, env_ar, fit, hp, load, lp, moving_bp, n_of, resample_pitch, rng, stretch_pitch, t_axis

SRC = os.path.join(SOURCES, "procedural")


def S(name):
    return load(os.path.join(SRC, name + ".wav")).astype(np.float64)


def nrm(x):
    return x / (np.max(np.abs(x)) + 1e-12)


def swish(dur, lo, hi, seed, peak=0.5, width=0.18, q=1.6):
    """a blade / limb cutting the air: band noise whose centre and level follow a gaussian speed curve."""
    t = np.linspace(0, 1, n_of(dur))
    speed = np.exp(-((t - peak) / width) ** 2)
    x = moving_bp(rng(seed).standard_normal(len(t)), lo + (hi - lo) * speed, q) * speed ** 1.4
    return nrm(lp(x, 6000))


def whoosh(dur, seed, lo=250, hi=1400, peak=0.55, width=0.25):
    """a body moving fast (dash / leap): lower, wider, longer swish."""
    return swish(dur, lo, hi, seed, peak, width, q=1.1)


def suck(dur, seed, lo=200, hi=1600):
    """air pulled IN (shadow gathering / fading): rising band, swelling level, quick soft stop."""
    t = np.linspace(0, 1, n_of(dur))
    x = moving_bp(rng(seed).standard_normal(len(t)), lo + (hi - lo) * t ** 2, 2.0) * t ** 2.2
    return nrm(lp(x, 5000) * env_ar(len(t), dur * 0.9, dur * 0.1, 1))


def stab(seed, dur=0.09):
    """the 'chuk' of a blade going in: short noisy mid burst + a slice of cloth pitched down (no tonal knock)."""
    n = n_of(dur)
    burst = bp(rng(seed).standard_normal(n), 500, 2200) * np.exp(-t_axis(dur) / 0.018)
    c = S("cloth_swish")[n_of(0.3):n_of(0.42)]
    c = fit(resample_pitch(c, -5), dur) * np.exp(-t_axis(dur) / 0.03)
    return nrm(burst + 0.6 * nrm(c))


def slice_tex(seed, dur=0.05):
    """thin crisp cut texture (fibre ticks), the 'sharp' part of a slash, kept below 6 kHz."""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for _ in range(14):
        i = r.integers(0, max(1, len(x) - 60))
        x[i:i + 60] += bp(r.standard_normal(60), 1800, 5500) * np.hanning(60) * r.uniform(0.4, 1)
    return nrm(x * np.exp(-t_axis(dur) / 0.02))


def smoke_puff(seed, dur=0.7):
    """'fwum' of a smoke burst: low noise burst + slower hiss + a tiny sub drop (soft, not an explosion)."""
    t = t_axis(dur)
    r = rng(seed)
    low = lp(r.standard_normal(len(t)), 700) * env_ar(len(t), 0.012, dur * 0.7, 3)
    hiss = bp(r.standard_normal(len(t)), 1500, 5000) * env_ar(len(t), 0.06, dur * 0.9, 2) * 0.35
    sub = np.sin(2 * np.pi * np.cumsum(70 - 30 * np.clip(t / 0.15, 0, 1)) / SR) * env_ar(len(t), 0.005, 0.18, 2) * 0.6
    return nrm(low + hiss + sub)


def sizzle(seed, dur=0.8):
    """poison hissing: high-passed noise with random flutter + sparse crackles from the fire source (warm-capped)."""
    r = rng(seed)
    t = t_axis(dur)
    flutter = np.interp(t * 30, np.arange(int(dur * 30) + 2), r.uniform(0.3, 1, int(dur * 30) + 2))
    x = bp(r.standard_normal(len(t)), 2000, 5500) * flutter
    cr = fit(S("fire_crackle")[n_of(0.2):], dur)
    return nrm(nrm(x) + 0.5 * nrm(hp(cr, 1200)))


def bubble_pops(seed, dur=0.8, semis=-4, speed=(1.0, 1.6)):
    b = S("water_bubbles")
    start = int(rng(seed).uniform(0, 0.4) * SR)
    b = stretch_pitch(resample_pitch(b[start:], semis), np.linspace(speed[0], speed[1], n_of(dur)))
    return nrm(lp(fit(b, dur), 3000))


def splash(seed, dur=0.25):
    """small liquid splash (vial of poison): low bubbly burst + wet noise."""
    t = t_axis(dur)
    wet = bp(rng(seed).standard_normal(len(t)), 400, 2500) * env_ar(len(t), 0.004, dur * 0.8, 3)
    return nrm(wet + 0.8 * bubble_pops(seed + 1, dur, -2, (1.6, 2.2)))


def dark_whoomp(seed, dur=0.5):
    """a shadow burst: low noise swelling and opening fast, then dropping (the 'shadow' body, no tonal boom)."""
    t = np.linspace(0, 1, n_of(dur))
    x = moving_bp(rng(seed).standard_normal(len(t)), 150 + 900 * np.exp(-((t - 0.15) / 0.12) ** 2), 1.3)
    return nrm(x * env_ar(len(t), 0.03, dur - 0.03, 2.2))


def zip_up(seed, dur=0.12, f0=600, f1=1800):
    """quick rising resonant-noise 'zip' (stun / snap accent) - noise through a narrow moving band, not a pitched tone."""
    t = np.linspace(0, 1, n_of(dur))
    x = moving_bp(rng(seed).standard_normal(len(t)), f0 + (f1 - f0) * t ** 0.7, 10)
    return nrm(x * env_ar(len(t), 0.01, dur - 0.01, 1.5))


def grain_burst(seed, dur=0.4, st0=-4, st1=6, dens=1200):
    from dsp import grains
    pool = np.concatenate([S("sand_pour"), S("paper_flutter")])
    g = grains(pool, dur, density=lambda u: dens * (1 - u) ** 1.5 + 50, grain_ms=10, pitch_st=lambda u: st0 + (st1 - st0) * u,
               seed=seed, spread=2)
    return nrm(bp(g, 600, 4500))
