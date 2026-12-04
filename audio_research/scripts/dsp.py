"""Shared DSP helpers for the Aetherspire audio research pipeline (numpy / scipy / pedalboard / soundfile).
Everything is float32 mono at SR. Keep this module small and generic: it is reused by every sound category later.
"""
import os

import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SOURCES = os.path.join(ROOT, "sources")
OUTPUT = os.path.join(ROOT, "output")


def rng(seed):
    return np.random.default_rng(seed)


def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def n_of(dur):
    return int(SR * dur)


# ---------------------------------------------------------------- filters (static: scipy; moving: per-block)
def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype="low", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype="high", fs=SR, output="sos"), x)


def moving_bp(x, centre, q, block=256):
    """resonant band-pass whose centre (array, Hz) moves over time: state-variable filter per sample."""
    centre = np.broadcast_to(np.asarray(centre, dtype=float), x.shape)
    low = band = 0.0
    y = np.empty_like(x)
    damp = 1.0 / q
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(centre[i], SR / 6) / SR)
        low += f * band
        high = x[i] - low - damp * band
        band += f * high
        y[i] = band
    return y


def moving_lp(x, cutoff, q=0.7):
    cutoff = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    low = band = 0.0
    y = np.empty_like(x)
    damp = 1.0 / q
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(cutoff[i], SR / 6) / SR)
        low += f * band
        high = x[i] - low - damp * band
        band += f * high
        y[i] = low
    return y


# ---------------------------------------------------------------- envelopes / utilities
def env_ar(n, attack, release, curve=2.0):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    r = np.clip(1 - (t - attack) / max(release, 1e-4), 0, 1) ** curve
    return a * np.where(t < attack, 1, r)


def fade(x, fin=0.002, fout=0.02):
    x = x.copy()
    a, b = n_of(fin), n_of(fout)
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def fit(x, dur):
    n = n_of(dur)
    return x[:n] if len(x) >= n else np.concatenate([x, np.zeros(n - len(x))])


def place(dst, src, at, gain=1.0):
    i = n_of(at)
    m = min(len(src), len(dst) - i)
    if m > 0:
        dst[i:i + m] += src[:m] * gain
    return dst


def norm(x, peak_db=-1.0):
    p = np.max(np.abs(x)) + 1e-12
    return x / p * (10 ** (peak_db / 20))


def resample_pitch(x, semitones):
    """tape-style pitch shift (changes length too) = classic sampler pitch-up of a foley source."""
    ratio = 2 ** (semitones / 12)
    n = int(len(x) / ratio)
    return signal.resample(x, n) if n > 8 else x


def stretch_pitch(x, ratio_curve):
    """variable-speed playback (pitch glides with the speed curve), ratio_curve evaluated per output sample."""
    pos = np.cumsum(ratio_curve)
    pos = pos[pos < len(x) - 1]
    i = pos.astype(int)
    f = pos - i
    return x[i] * (1 - f) + x[i + 1] * f


def grains(src, out_dur, density, grain_ms, pitch_st, seed, spread=1.0, pos_curve=None):
    """granular cloud: density / grain_ms / pitch_st may be callables of normalised time u (0..1)."""
    r = rng(seed)
    out = np.zeros(n_of(out_dur))
    t = 0.0
    while t < out_dur:
        u = t / out_dur
        d = density(u) if callable(density) else density
        g = (grain_ms(u) if callable(grain_ms) else grain_ms) / 1000
        st = (pitch_st(u) if callable(pitch_st) else pitch_st) + r.uniform(-spread, spread)
        start = int((pos_curve(u) if pos_curve else r.uniform(0, 1)) * max(1, len(src) - n_of(g) * 3))
        piece = src[start:start + n_of(g) * 3]
        piece = resample_pitch(piece, st)[: n_of(g)]
        if len(piece) > 4:
            piece = piece * np.hanning(len(piece))
            place(out, piece, t, r.uniform(0.5, 1.0))
        t += r.exponential(1.0 / max(d, 1.0))
    return out


def save(path, x, sr=SR):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sf.write(path, np.asarray(x, dtype=np.float32), sr, subtype="PCM_24")


def load(path):
    x, sr = sf.read(path, dtype="float32", always_2d=False)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        x = signal.resample(x, int(len(x) * SR / sr)).astype(np.float32)
    return x


def stats(x):
    peak = float(np.max(np.abs(x)) + 1e-12)
    rms = float(np.sqrt(np.mean(np.square(x))) + 1e-12)
    return {"duration_s": round(len(x) / SR, 3), "peak_dbfs": round(20 * np.log10(peak), 2), "rms_dbfs": round(20 * np.log10(rms), 2)}
