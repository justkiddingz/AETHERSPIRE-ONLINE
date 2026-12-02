"""
Aetherspire Online - background music, composed and synthesized in code (user 2026-12-02).
Original compositions (no samples, no borrowed melodies) -> no licensing issues.

  floor_0_dawnhollow.wav       Floor 0 village. D major, 72 BPM, 48 bars (~160 s).
                               Soft piano, plucked strings, warm strings, flute, celesta/bells, a faint shimmer.
  floor_1_adventure_field.wav  Floor 1 field. E minor, 86 BPM, 56 bars (~156 s).
                               Strings ostinato, piano, french horn, flute, gentle drums, wind/air layer.
                               Layers enter one by one; a quiet "breath" section and a mysterious bridge keep it
                               listenable for hours.

Seamless loop: each piece ends on a chord that leads into its first bar, and everything that rings past the loop
point (reverb tail, held notes) is wrapped onto the start, so the file can loop with no gap or click.
Output: 44.1 kHz 16-bit stereo WAV -> Assets/Audio/BGM/

    python tools/audio/bgm_compose.py            (both tracks)
    python tools/audio/bgm_compose.py floor0     (one track)
"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Audio", "BGM"))
rng = np.random.default_rng(2026)

# ------------------------------------------------------------------ pitch / chord helpers
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(name):
    i, acc = 1, 0
    while i < len(name) and name[i] in "#b":
        acc += 1 if name[i] == "#" else -1
        i += 1
    return 12 * (int(name[i:]) + 1) + PC[name[0]] + acc


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


QUAL = {"": [0, 4, 7], "m": [0, 3, 7], "7": [0, 4, 7, 10], "m7": [0, 3, 7, 10], "maj7": [0, 4, 7, 11],
        "maj9": [0, 4, 7, 11, 14], "add9": [0, 4, 7, 14], "madd9": [0, 3, 7, 14], "sus4": [0, 5, 7],
        "7sus4": [0, 5, 7, 10], "m7b5": [0, 3, 6, 10], "m6": [0, 3, 7, 9], "sus2": [0, 2, 7]}


def parse_root(s):
    r = PC[s[0]]
    i = 1
    while i < len(s) and s[i] in "#b":
        r += 1 if s[i] == "#" else -1
        i += 1
    return r % 12, s[i:]


def chord(sym):
    """'F#m7b5', 'A/C#', 'Emadd9' -> (root pc, bass pc, interval list)"""
    main, _, bass = sym.partition("/")
    root, q = parse_root(main)
    b = parse_root(bass)[0] if bass else root
    return root, b, QUAL[q]


def pcs(sym):
    root, _, iv = chord(sym)
    return [(root + i) % 12 for i in iv]


def place(pc, lo):
    """the note with pitch class pc in [lo, lo + 12)"""
    return lo + ((pc - lo) % 12)


def voicing(sym, lo=55, hi=76):
    root, _, iv = chord(sym)
    notes = sorted({place((root + i) % 12, lo) for i in iv})
    return [n for n in notes if n <= hi] or notes


def bass_note(sym, lo=40):
    return place(chord(sym)[1], lo)


# ------------------------------------------------------------------ DSP helpers
def sos(kind, f):
    return butter(2, f, kind, fs=SR, output="sos")


def adsr(n, att, dec, sus, hold, rel):
    t = np.arange(n) / SR
    a = np.where(t < att, 0.5 - 0.5 * np.cos(np.pi * np.clip(t / max(att, 1e-4), 0, 1)), 1.0)
    d = sus + (1 - sus) * np.exp(-np.maximum(t - att, 0) / max(dec, 1e-3))
    r = np.where(t < hold, 1.0, np.exp(-np.maximum(t - hold, 0) * 4.6 / max(rel, 1e-3)))
    return a * d * r


TABLE = 4096
_tables = {}


def table(kind, m):
    key = (kind, m)
    if key in _tables:
        return _tables[key]
    f = hz(m)
    nmax = max(1, min(48, int(11000 / f)))
    n = np.arange(1, nmax + 1)
    if kind == "string":
        a = (1 / n) / np.sqrt(1 + (n * f / 3200) ** 2)
        a *= 1 + 0.6 * np.exp(-((n * f - 2600) / 900) ** 2)  # bow "bite" formant
    elif kind == "horn_dark":
        a = n ** -1.7 / (1 + (n * f / 1100) ** 2)
    elif kind == "horn_bright":
        a = n ** -1.15 / np.sqrt(1 + (n * f / 2400) ** 2)
    elif kind == "flute":
        a = np.array([1.0, 0.32, 0.12, 0.05, 0.025, 0.01][:nmax])
        n = n[:len(a)]
    else:  # soft pad
        a = np.array([1.0, 0.35, 0.12, 0.05][:nmax])
        n = n[:len(a)]
    ph = np.arange(TABLE) / TABLE * 2 * np.pi
    w = np.zeros(TABLE)
    for k, amp in zip(n, a):
        w += amp * np.sin(k * ph)
    w /= np.max(np.abs(w))
    _tables[key] = w
    return w


def osc(tab, freq, n):
    """wavetable oscillator; freq scalar or per-sample array"""
    if np.isscalar(freq):
        phase = (rng.random() + np.arange(n) * (freq / SR)) % 1.0
    else:
        phase = (rng.random() + np.cumsum(freq) / SR) % 1.0
    idx = phase * TABLE
    i0 = idx.astype(np.int64)
    fr = idx - i0
    return tab[i0 % TABLE] * (1 - fr) + tab[(i0 + 1) % TABLE] * fr


def vibrato(n, rate, cents, delay):
    t = np.arange(n) / SR
    ramp = np.clip((t - delay) / 0.6, 0, 1)
    return 2 ** (cents / 1200 * np.sin(2 * np.pi * rate * t + rng.random() * 6.28) * ramp)


def noise(n):
    return rng.standard_normal(n)


# ------------------------------------------------------------------ instruments (each returns a mono array)
def piano(m, dur, vel):
    f = hz(m)
    ring = min(max(dur, 0.3) + 0.35, 6.0)
    n = int(ring * SR)
    t = np.arange(n) / SR
    tau1 = float(np.clip(2.8 * (262 / f) ** 0.55, 0.7, 7.0))
    B = 0.00035
    out = np.zeros(n)
    bright = 0.45 + 0.55 * vel
    for k in range(1, 13):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        amp = k ** -1.25 * bright ** (k - 1)
        tau = tau1 / (1 + 0.32 * (k - 1))
        e = np.exp(-t / tau)
        for det in (-0.12, 0.12):  # two strings per note -> gentle beating
            out += 0.5 * amp * e * np.sin(2 * np.pi * (fk + det * k) * t + rng.random() * 6.28)
    out *= np.minimum(t / 0.003, 1)
    out *= np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.12))  # damper
    h = sosfilt(sos("lowpass", min(3500, f * 6)), noise(int(0.012 * SR))) * np.linspace(1, 0, int(0.012 * SR))
    out[:len(h)] += 0.08 * vel * h
    return out * vel * 0.55


def pluck(m, dur, vel):
    f = hz(m)
    ring = min(max(dur * 1.6, 1.4), 3.2)
    n = int(ring * SR)
    t = np.arange(n) / SR
    tau1 = float(np.clip(1.9 * (196 / f) ** 0.45, 0.5, 3.5))
    out = np.zeros(n)
    for k in range(1, 16):
        fk = k * f * (1 + 0.0002 * k * k)
        if fk > 10000:
            break
        amp = abs(np.sin(k * np.pi * 0.19)) / k ** 0.85
        out += amp * np.exp(-t * (1 + 0.55 * (k - 1)) / tau1) * np.sin(2 * np.pi * fk * t + rng.random() * 6.28)
    out *= np.minimum(t / 0.002, 1) * np.where(t < ring - 0.15, 1.0, np.clip((ring - t) / 0.15, 0, 1))
    return out * vel * 0.32


def bowed(m, dur, vel, voices=3, att=0.35, rel=0.8, vib=7.0, kind="string"):
    f0 = hz(m)
    n = int((dur + rel) * SR)
    out = np.zeros(n)
    tab = table(kind, m)
    for v in range(voices):
        det = (v - (voices - 1) / 2) * 6 + rng.normal(0, 1.5)
        fr = f0 * 2 ** (det / 1200) * (vibrato(n, 5.0 + rng.random() * 0.6, vib, 0.25) if vib else 1.0)
        out += osc(tab, fr, n)
    return out / voices * adsr(n, att, 0.3, 0.85, dur, rel) * vel * 0.30


def flute(m, dur, vel):
    f0 = hz(m)
    rel = 0.18
    n = int((dur + rel) * SR)
    t = np.arange(n) / SR
    scoop = 2 ** (-18 / 1200 * np.exp(-t / 0.05))
    fr = f0 * scoop * vibrato(n, 5.1, 11, 0.22)
    tone = osc(table("flute", m), fr, n)
    breath = sosfilt(butter(2, [1500, 7000], "bandpass", fs=SR, output="sos"), noise(n))
    env = adsr(n, 0.07, 0.25, 0.8, dur, rel)
    chiff = np.exp(-t / 0.03)
    return (tone + 0.06 * breath * (0.6 + chiff)) * env * vel * 0.33


def horn(m, dur, vel):
    rel = 0.4
    n = int((dur + rel) * SR)
    t = np.arange(n) / SR
    fr = hz(m) * vibrato(n, 4.6, 4, 0.35)
    dark, bright = osc(table("horn_dark", m), fr, n), osc(table("horn_bright", m), fr, n)
    b = np.clip(t / 0.15, 0, 1) * (0.25 + 0.35 * vel) * (0.75 + 0.25 * np.exp(-t / 0.6))
    return (dark * (1 - b) + bright * b) * adsr(n, 0.12, 0.4, 0.88, dur, rel) * vel * 0.36


def celesta(m, dur, vel):
    f = hz(m)
    n = int(2.4 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for r, a, tau in ((1, 1.0, 1.1), (2.0, 0.22, 0.5), (3.01, 0.1, 0.25), (4.17, 0.05, 0.15)):
        out += a * np.exp(-t / tau) * np.sin(2 * np.pi * f * r * t)
    return out * np.minimum(t / 0.002, 1) * vel * 0.25


def bell(m, dur, vel):
    f = hz(m)
    n = int(4.5 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for r, a, tau in ((0.5, 0.35, 2.6), (1, 1.0, 2.2), (1.183, 0.45, 1.6), (1.506, 0.3, 1.2), (2.0, 0.3, 0.9),
                      (2.514, 0.15, 0.6), (3.011, 0.08, 0.4)):
        out += a * np.exp(-t / tau) * np.sin(2 * np.pi * f * r * t + rng.random() * 6.28)
    return out * np.minimum(t / 0.003, 1) * vel * 0.12


def timp(m, dur, vel):
    f = hz(m)
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    out = sum(a * np.exp(-t / tau) * np.sin(2 * np.pi * f * r * t)
              for r, a, tau in ((1, 1.0, 0.9), (1.5, 0.45, 0.5), (1.98, 0.2, 0.35), (2.44, 0.08, 0.2)))
    thump = sosfilt(sos("lowpass", 300), noise(n)) * np.exp(-t / 0.04)
    return (out + 0.6 * thump) * vel * 0.35


def drum(f_hi, f_lo, tau, vel, noise_lp=900):
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    fr = f_lo + (f_hi - f_lo) * np.exp(-t / 0.04)
    body = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / tau)
    skin = sosfilt(sos("lowpass", noise_lp), noise(n)) * np.exp(-t / 0.035)
    return (body + 0.35 * skin) * vel * 0.4


def shaker(vel):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    s = sosfilt(butter(2, [5000, 11000], "bandpass", fs=SR, output="sos"), noise(n))
    return s * np.minimum(t / 0.008, 1) * np.exp(-t / 0.035) * vel * 0.18


def swell(dur, vel):
    """soft-mallet suspended cymbal crescendo into the next downbeat"""
    n = int((dur + 1.2) * SR)
    t = np.arange(n) / SR
    s = sosfilt(sos("highpass", 2500), noise(n))
    env = np.where(t < dur, (t / dur) ** 2.5, np.exp(-(t - dur) / 0.45))
    return s * env * vel * 0.10


def air(dur, vel):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sosfilt(butter(2, [220, 1400], "bandpass", fs=SR, output="sos"), noise(n))
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.06 * t + rng.random() * 6.28)
    fade = np.minimum(np.minimum(t / 3, 1), np.minimum((dur - t) / 3, 1))
    return s * lfo * fade * vel * 0.05


def shimmer(m, dur, vel):
    n = int((dur + 2.0) * SR)
    t = np.arange(n) / SR
    tone = osc(table("pad", m), hz(m) * vibrato(n, 0.25, 6, 0), n)
    return tone * adsr(n, 1.6, 1.0, 0.9, dur, 2.0) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * t)) * vel * 0.05


# ------------------------------------------------------------------ song / arrangement
BUS = {  # bus: (eq, reverb send)
    "piano": ([("highpass", 45)], 0.32), "pluck": ([("highpass", 90), ("lowpass", 7000)], 0.30),
    "vln": ([("highpass", 160), ("lowpass", 7500)], 0.45), "pad": ([("highpass", 110), ("lowpass", 4800)], 0.50),
    "low": ([("highpass", 35), ("lowpass", 3200)], 0.30), "flute": ([("highpass", 250), ("lowpass", 9500)], 0.45),
    "horn": ([("highpass", 70), ("lowpass", 3200)], 0.50), "bells": ([("highpass", 380)], 0.55),
    "perc": ([("highpass", 35)], 0.22), "atmos": ([], 0.65),
}


class Song:
    def __init__(self, name, bpm, rt60, tail=7.0):
        self.name, self.bpm, self.rt60, self.tail = name, bpm, rt60, tail
        self.spb = 60.0 / bpm
        self.pos = 0  # beats
        self.ev = []  # (beat, mono array, bus, pan)

    def section(self, bars):
        sec = Section(self, self.pos, bars)
        self.pos += sec.beats
        return sec

    def put(self, beat, sig, bus, pan, human=True):
        if human:
            beat += rng.normal(0, 0.012) / self.spb
        self.ev.append((max(beat, 0.0), sig, bus, pan))

    def render(self):
        L = int(round(self.pos * self.spb * SR))
        N = L + int(self.tail * SR)
        buses = {b: np.zeros((2, N)) for b in BUS}
        for beat, sig, bus, pan in self.ev:
            s = int(beat * self.spb * SR)
            e = min(N, s + len(sig))
            th = (pan + 1) * np.pi / 4
            buses[bus][0, s:e] += np.cos(th) * sig[:e - s]
            buses[bus][1, s:e] += np.sin(th) * sig[:e - s]
        dry = np.zeros((2, N))
        send = np.zeros((2, N))
        for b, x in buses.items():
            for kind, f in BUS[b][0]:
                x = sosfilt(sos(kind, f), x, axis=1)
            dry += x
            send += x * BUS[b][1]
        wet = reverb(send, self.rt60)[:, :N]
        mix = dry + 0.55 * wet
        mix = sosfilt(sos("highpass", 28), mix, axis=1)
        out = mix[:, :L].copy()
        out[:, :N - L] += mix[:, L:]  # seamless loop: wrap everything past the loop point onto the start
        return master(out)


class Section:
    def __init__(self, song, start, bars):
        self.song, self.start = song, start
        self.chords = []  # (abs beat, beats, symbol)
        b = start
        for bar in bars.split("|"):
            syms = bar.split()
            for s in syms:
                self.chords.append((b, 4 / len(syms), s))
                b += 4 / len(syms)
        self.beats = b - start

    # --- layers
    def melody(self, notes, inst, bus, pan=0.0, vel=0.8, octave=0, legato=1.0):
        b = self.start
        for tok in notes.replace("|", " ").split():
            name, d = tok.split(":")
            d = float(d)
            if name != "r":
                m = midi(name) + 12 * octave
                v = vel * (0.92 + 0.12 * rng.random())
                self.song.put(b, inst(m, d * self.song.spb * legato, v), bus, pan)
            b += d

    def pad(self, vel=0.5, lo=55, inst="strings", bus="pad", att=0.9):
        for b, d, sym in self.chords:
            for i, m in enumerate(voicing(sym, lo)):
                dur = d * self.song.spb
                sig = bowed(m, dur, vel, voices=2, att=att, rel=1.2, vib=5) if inst == "strings" else \
                    horn(m, dur, vel)
                self.song.put(b, sig, bus, -0.45 + 0.9 * (i % 2), human=False)

    def bass(self, vel=0.6, lo=40, bus="low", pan=-0.2):
        for b, d, sym in self.chords:
            self.song.put(b, bowed(bass_note(sym, lo), d * self.song.spb, vel, voices=2, att=0.25, rel=0.9, vib=3),
                          bus, pan, human=False)

    def arp(self, pattern=(0, 2, 3, 1, 2, 1, 3, 2), step=0.5, vel=0.5, inst=pluck, bus="pluck", pan=-0.35, lo=50):
        for b, d, sym in self.chords:
            tones = [bass_note(sym, lo - 12 if lo >= 52 else lo)] + voicing(sym, lo + 5, lo + 26)
            k = 0
            while k * step < d - 1e-6:
                m = tones[pattern[(int(round((b - self.start) / step)) + k) % len(pattern)] % len(tones)]
                acc = 1.0 if k % 4 == 0 else 0.78
                self.song.put(b + k * step, inst(m, step * self.song.spb * 1.8, vel * acc), bus, pan)
                k += 1

    def piano_chords(self, vel=0.4, lo=55, beats=(0, 2)):
        for b, d, sym in self.chords:
            for off in beats:
                if off >= d:
                    continue
                self.song.put(b + off, piano(bass_note(sym, 43), min(2, d - off) * self.song.spb, vel * 0.9), "piano", -0.1)
                for i, m in enumerate(voicing(sym, lo)):
                    self.song.put(b + off + 0.5 + i * 0.06, piano(m, (min(2, d - off) - 0.5) * self.song.spb, vel * 0.7),
                                  "piano", 0.05 * i)

    def ostinato(self, vel=0.55, pattern=(0, 0, 7, 0, 12, 0, 7, 0), accents=(1, .6, .75, .6, .9, .6, .75, .6)):
        for b, d, sym in self.chords:
            r = bass_note(sym, 40)
            for k in range(int(d * 2)):
                m = r + pattern[k % 8]
                self.song.put(b + k * 0.5, bowed(m, 0.16, vel * accents[k % 8], voices=2, att=0.015, rel=0.14, vib=0),
                              "low", -0.1)

    def sparkle(self, every=2, vel=0.4, inst=celesta):
        for i, (b, d, sym) in enumerate(self.chords):
            if i % every == 0:
                notes = voicing(sym, 79, 98)
                for j, m in enumerate(notes[:3]):
                    self.song.put(b + 0.5 * j, inst(m, 1, vel * (1 - 0.2 * j)), "bells", 0.35)

    def shimmer(self, vel=0.6):
        for b, d, sym in self.chords:
            for m in voicing(sym, 81, 94)[:3]:
                self.song.put(b, shimmer(m, d * self.song.spb, vel), "atmos", rng.uniform(-0.7, 0.7), human=False)

    def air(self, vel=1.0):
        self.song.put(self.start, air(self.beats * self.song.spb + 4, vel), "atmos", -0.3, human=False)
        self.song.put(self.start + 1, air(self.beats * self.song.spb + 4, vel), "atmos", 0.3, human=False)

    def drums(self, vel=0.5, toms=False, shake=True):
        bars = int(self.beats // 4)
        for i in range(bars):
            b = self.start + 4 * i
            for off, v in ((0, 1.0), (1.5, 0.55), (2, 0.8), (3.5, 0.45)):
                self.song.put(b + off, drum(105, 58, 0.32, vel * v), "perc", 0.0)
            if shake:
                for k in range(8):
                    self.song.put(b + k * 0.5, shaker(vel * (1.0 if k % 2 else 0.6)), "perc", 0.45)
            if toms and i % 4 == 3:
                for off, f in ((3.0, 150), (3.25, 135), (3.5, 118), (3.75, 100)):
                    self.song.put(b + off, drum(f, f * 0.7, 0.25, vel * 0.7), "perc", -0.25 + (off - 3) * 0.6)

    def timp(self, note="E2", every=4, vel=0.5):
        for i in range(int(self.beats // 4)):
            if i % every == 0:
                self.song.put(self.start + 4 * i, timp(midi(note), 2, vel), "perc", 0.0)

    def swell_in(self, beats=2, vel=0.7):
        """cymbal swell ending exactly on this section's first downbeat"""
        self.song.put(self.start - beats, swell(beats * self.song.spb, vel), "perc", 0.0, human=False)


# ------------------------------------------------------------------ reverb + master
def reverb(x, rt60):
    L = int(SR * min(rt60 * 1.15, 5.0))
    t = np.arange(L) / SR
    out = []
    for ch in range(2):
        nz = noise(L)
        lo = sosfilt(sos("lowpass", 2800), nz)
        ir = lo * np.exp(-6.9 * t / rt60) + 0.45 * (nz - lo) * np.exp(-6.9 * t / (rt60 * 0.35))
        pre = int(0.025 * SR)
        ir = np.concatenate([np.zeros(pre), ir])
        for d, g in ((0.011, 0.5), (0.019, 0.38), (0.031, 0.3), (0.043, 0.22)):  # early reflections
            ir[int((d + 0.004 * ch) * SR)] += g * 3
        ir /= np.sqrt(np.sum(ir ** 2))
        n = x.shape[1] + len(ir) - 1
        nf = 1 << (n - 1).bit_length()
        out.append(np.fft.irfft(np.fft.rfft(x[ch], nf) * np.fft.rfft(ir, nf), nf)[:n])
    return np.array(out)


def master(x):
    x = x + 0.5 * sosfilt(sos("highpass", 4500), x, axis=1)  # gentle air shelf (the synth voices sit a bit dark)
    rms = np.sqrt(np.mean(x ** 2))
    x = x * (10 ** (-19 / 20) / rms)
    a = np.abs(x)
    knee = 0.7
    x = np.where(a < knee, x, np.sign(x) * (knee + (1 - knee) * np.tanh((a - knee) / (1 - knee))))
    return x * (10 ** (-1 / 20) / np.max(np.abs(x)))


def write_wav(path, x):
    x = x + (rng.random(x.shape) - rng.random(x.shape)) / 32768  # TPDF dither
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2").T.copy()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ------------------------------------------------------------------ Track 1: Floor 0 - Dawnhollow Village
def floor0():
    s = Song("floor_0_dawnhollow", 72, rt60=2.6)
    A = "D | A/C# | Bm7 | F#m7 | Gmaj7 | D/F# | Em7 | A7sus4 A7"
    A2 = "D | A/C# | Bm7 | F#m7 | Gmaj7 | Gm6 | D/A A7 | D"
    theme = ("F#5:1.5 E5:.5 D5:1 A4:1 | E5:2 C#5:1 D5:1 | D5:1.5 C#5:.5 B4:1 F#5:1 | E5:3 A4:1 | "
             "B4:1.5 D5:.5 F#5:1 A5:1 | A5:1.5 G5:.5 F#5:1 D5:1 | E5:1 F#5:.5 G5:.5 B5:1 A5:1 | A5:2 G5:1 E5:1")
    theme2 = ("F#5:1.5 E5:.5 D5:1 A4:1 | E5:2 C#5:1 D5:1 | D5:1.5 C#5:.5 B4:1 F#5:1 | E5:2.5 F#5:.5 E5:1 | "
              "B4:1.5 D5:.5 F#5:1 A5:1 | G5:1.5 E5:.5 D5:1 Bb4:1 | A4:1 F#5:1 E5:1.5 C#5:.5 | D5:4")

    intro = s.section("Dmaj9 | Bm7 | Gmaj7 | A7sus4")
    intro.melody("F#5:.5 A5:.5 C#6:1 E6:2 | D6:.5 B5:.5 F#5:1 A5:2 | B5:.5 D6:.5 F#6:1 E6:2 | D6:2 E6:2",
                 celesta, "bells", 0.3, vel=0.55)
    intro.piano_chords(vel=0.28, beats=(0,))
    intro.pad(vel=0.28, att=2.0)
    intro.shimmer(0.8)

    a = s.section(A)  # flute states the theme
    a.melody(theme, flute, "flute", 0.15, vel=0.75)
    a.arp(vel=0.42)
    a.pad(vel=0.32)
    a.bass(vel=0.45)
    a.piano_chords(vel=0.22, beats=(0,))
    a.shimmer(0.5)

    a2 = s.section(A2)  # piano takes the theme, celesta answers
    a2.melody(theme2, piano, "piano", 0.05, vel=0.62)
    a2.arp(vel=0.36)
    a2.pad(vel=0.34)
    a2.bass(vel=0.5)
    a2.sparkle(every=2, vel=0.3)

    b = s.section("Gmaj7 | A | F#m7 | Bm7 | Em7 | F#7 | Bm7 E7 | Gmaj7 A7sus4")  # warm strings bridge
    b.melody("B4:1 D5:1 F#5:2 | E5:1.5 C#5:.5 A4:2 | C#5:1 E5:1 A5:1.5 F#5:.5 | F#5:3 D5:1 | "
             "G5:1.5 F#5:.5 E5:1 B4:1 | A#4:1.5 C#5:.5 E5:1 F#5:1 | D5:1.5 C#5:.5 B4:1 G#4:1 | A4:2 B4:1 C#5:1",
             lambda m, d, v: bowed(m, d, v, voices=4, att=0.18, rel=0.7), "vln", 0.25, vel=0.85)
    b.arp(pattern=(0, 1, 2, 3, 2, 1, 2, 3), vel=0.3, inst=piano, bus="piano", pan=-0.05, lo=50)
    b.pad(vel=0.3)
    b.bass(vel=0.55)
    b.shimmer(0.5)

    a3 = s.section(A2)  # everyone: flute + violins an octave below
    a3.melody(theme2, flute, "flute", 0.15, vel=0.75)
    a3.melody(theme2, lambda m, d, v: bowed(m, d, v, voices=4, att=0.12, rel=0.6), "vln", 0.25, vel=0.5, octave=-1)
    a3.arp(vel=0.42)
    a3.pad(vel=0.36)
    a3.bass(vel=0.55)
    a3.piano_chords(vel=0.22, beats=(0, 2))
    a3.sparkle(every=4, vel=0.25, inst=bell)

    it = s.section(A)  # breathing space: slow piano echo of the theme
    it.melody("A5:2 F#5:2 | E5:4 | D5:2 B4:2 | C#5:4 | B4:2 D5:2 | F#5:4 | G5:2 E5:2 | A4:4", piano, "piano", 0.05, vel=0.45)
    it.arp(vel=0.28)
    it.pad(vel=0.22, att=1.6)
    it.bass(vel=0.35)
    it.shimmer(0.8)

    out = s.section("Gmaj7 | D/F# | Em7 | A7sus4")  # leads back into the intro's Dmaj9
    out.melody("B5:2 A5:2 | F#5:4 | G5:2 E5:2 | D5:2 E5:2", flute, "flute", 0.15, vel=0.55)
    out.arp(vel=0.3)
    out.pad(vel=0.26)
    out.bass(vel=0.4)
    out.shimmer(0.7)
    return s


# ------------------------------------------------------------------ Track 2: Floor 1 - Adventure Field
def floor1():
    s = Song("floor_1_adventure_field", 86, rt60=3.0)
    A = "Em | C | G | D | Em | C | Am7 | B7sus4 B7"
    A2 = "Em | C | G | D/F# | Em | Cmaj7 | Am7 D | G"
    th = ("B4:1.5 E5:.5 F#5:1 G5:1 | E5:2 D5:1 C5:1 | B4:1.5 D5:.5 G5:1.5 F#5:.5 | F#5:2 E5:1 D5:1 | "
          "E5:1 B4:.5 E5:.5 G5:1 A5:1 | G5:2 E5:1 G5:1 | A5:1.5 G5:.5 E5:1 C5:1 | E5:2 D#5:2")
    th2 = ("B4:1.5 E5:.5 F#5:1 G5:1 | E5:2 D5:1 C5:1 | B4:1.5 D5:.5 G5:1.5 F#5:.5 | F#5:2 A5:1 F#5:1 | "
           "E5:1 B4:.5 E5:.5 G5:1 A5:1 | G5:2 E5:1 G5:1 | C5:1 E5:1 F#5:1 A5:1 | G5:4")
    vln = lambda m, d, v: bowed(m, d, v, voices=4, att=0.12, rel=0.6)

    intro = s.section("Emadd9 | Cmaj7 | Em | Dsus4")
    intro.air(1.0)
    intro.pad(vel=0.3, lo=52, att=2.2)
    intro.bass(vel=0.4)
    intro.melody("B5:3 r:1 | G5:3 r:1 | B5:2 E6:2 | D6:4", piano, "piano", 0.1, vel=0.4)
    intro.timp("E2", every=2, vel=0.35)

    a = s.section(A)  # horn states the exploration theme over the ostinato
    a.swell_in(2, 0.6)
    a.melody(th, horn, "horn", -0.25, vel=0.8)
    a.ostinato(vel=0.45)
    a.pad(vel=0.3, lo=52)
    a.bass(vel=0.45)
    a.drums(vel=0.35, shake=False)
    a.air(0.6)

    a2 = s.section(A2)  # violins + flute take it, horn holds chord tones, piano arpeggios join
    a2.melody(th2, vln, "vln", 0.25, vel=0.75)
    a2.melody(th2, flute, "flute", 0.15, vel=0.45, octave=1)
    a2.pad(vel=0.3, lo=52, inst="horn", bus="horn")
    a2.arp(pattern=(0, 2, 3, 4, 3, 2, 1, 2), vel=0.3, inst=piano, bus="piano", pan=0.05, lo=52)
    a2.ostinato(vel=0.5)
    a2.bass(vel=0.5)
    a2.drums(vel=0.4)

    b = s.section("C | D | Bm7 | Em | Am7 | D | G/B C | Dsus4 D")  # the lift: widest, brightest moment
    b.swell_in(2, 0.8)
    b.melody("G5:1 E5:.5 G5:.5 C6:2 | B5:1.5 A5:.5 F#5:2 | D6:1.5 B5:.5 A5:1 F#5:1 | G5:3 E5:1 | "
             "A5:1 C6:1 E6:1.5 D6:.5 | D6:2 A5:1 F#5:1 | G5:1.5 B5:.5 C6:1 E6:1 | D6:2 C6:1 A5:1",
             flute, "flute", 0.15, vel=0.7)
    b.melody("G5:1 E5:.5 G5:.5 C6:2 | B5:1.5 A5:.5 F#5:2 | D6:1.5 B5:.5 A5:1 F#5:1 | G5:3 E5:1 | "
             "A5:1 C6:1 E6:1.5 D6:.5 | D6:2 A5:1 F#5:1 | G5:1.5 B5:.5 C6:1 E6:1 | D6:2 C6:1 A5:1",
             vln, "vln", 0.25, vel=0.6, octave=-1)
    b.pad(vel=0.34, lo=50, inst="horn", bus="horn")
    b.arp(pattern=(0, 2, 3, 4, 3, 2, 1, 2), vel=0.32, inst=piano, bus="piano", pan=0.05, lo=52)
    b.ostinato(vel=0.55)
    b.bass(vel=0.55)
    b.drums(vel=0.45, toms=True)

    br = s.section("Em | C | G | D | Em | C | G | D")  # breath: open field, wind, a lone flute
    br.air(1.2)
    br.melody("B5:2 G5:2 | E5:4 | r:4 | r:4 | D6:2 B5:2 | G5:4 | A5:2 F#5:2 | D5:4", flute, "flute", 0.2, vel=0.5)
    br.arp(pattern=(0, 1, 2, 3, 4, 3, 2, 1), vel=0.28, lo=50)
    br.pad(vel=0.24, lo=52, att=1.8)
    br.bass(vel=0.35)

    c = s.section("Cmaj7 | Am7 | F#m7b5 | B7 | Cmaj7 | Am7 | F#m7b5 | B7sus4 B7")  # mysterious bridge
    c.melody("B4:2 G4:1 E4:1 | C5:2 A4:2 | E5:1.5 C5:.5 A4:2 | D#5:2 F#5:2 | "
             "E5:1.5 G5:.5 B5:2 | C6:1.5 B5:.5 A5:2 | A5:1 G5:1 E5:1 C5:1 | E5:2 D#5:2", flute, "flute", 0.1, vel=0.55)
    c.sparkle(every=1, vel=0.3)
    c.pad(vel=0.3, lo=50, att=1.4)
    c.bass(vel=0.45, lo=36)
    c.timp("B1", every=2, vel=0.3)
    c.air(0.8)

    a3 = s.section(A2)  # return: everything together
    a3.swell_in(4, 0.8)
    a3.melody(th2, horn, "horn", -0.25, vel=0.8)
    a3.melody(th2, vln, "vln", 0.25, vel=0.6)
    a3.melody("B5:4 | G5:4 | D6:4 | A5:4 | B5:4 | E6:4 | E6:2 F#6:2 | G6:4", flute, "flute", 0.2, vel=0.35)
    a3.arp(pattern=(0, 2, 3, 4, 3, 2, 1, 2), vel=0.3, inst=piano, bus="piano", pan=0.05, lo=52)
    a3.ostinato(vel=0.55)
    a3.pad(vel=0.3, lo=52)
    a3.bass(vel=0.55)
    a3.drums(vel=0.45, toms=True)

    out = s.section("Cmaj7 | G/B | Am7 | B7sus4 B7")  # settles, then B7 pulls back to the intro's Em
    out.melody("E5:2 G5:2 | D5:4 | C5:2 E5:2 | E5:2 D#5:2", horn, "horn", -0.25, vel=0.6)
    out.ostinato(vel=0.35)
    out.pad(vel=0.28, lo=52)
    out.bass(vel=0.45)
    out.air(0.8)
    return s


def main():
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[1:] or ["floor0", "floor1"]
    for key, fn in (("floor0", floor0), ("floor1", floor1)):
        if key not in which:
            continue
        song = fn()
        x = song.render()
        path = os.path.join(OUT, song.name + ".wav")
        write_wav(path, x)
        print(f"{song.name}: {x.shape[1] / SR:.1f} s, {song.pos / 4:.0f} bars @ {song.bpm} BPM, {len(song.ev)} notes -> {path}")


if __name__ == "__main__":
    main()
