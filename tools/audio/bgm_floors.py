"""
Aetherspire Online - NEW music for Floors 1-7 (user 2026-12-07; boss arenas, village, mine and city are not included).
Original compositions synthesized in code (instruments of bgm_compose.py + choir and wooden mallets here). Seamless loops.
Nothing goes in game until the user has listened and said OK.

    audio_research/.venv/Scripts/python.exe tools/audio/bgm_floors.py          (all seven)
    audio_research/.venv/Scripts/python.exe tools/audio/bgm_floors.py 3 7      (some)
    -> Assets/Audio/BGM/floors_v1/  (OGG + index.html to listen)
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

import bgm_compose as bc
from bgm_compose import SR, Song, bell, bowed, celesta, drum, flute, horn, piano, pluck
from bgm_capital import tune, violins

OUT = os.path.join(bc.OUT, "floors_v1")


# ------------------------------------------------------------------ extra instruments
def choir(m, dur, vel):
    """soft 'aah' voices: several detuned saws through two vowel formants"""
    rel = 1.1
    n = int((dur + rel) * SR)
    f0 = bc.hz(m)
    raw = np.zeros(n)
    for v in range(4):
        fr = f0 * 2 ** ((v - 1.5) * 7 / 1200) * bc.vibrato(n, 4.6 + 0.4 * v, 12, 0.3)
        raw += bc.osc(bc.table("string", m), fr, n)
    raw /= 4
    out = 0.35 * sosfilt(bc.sos("lowpass", 700), raw)
    for lo, hi, g in ((620, 900, 1.0), (1000, 1300, 0.55), (2500, 3000, 0.16)):
        out += g * sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), raw)
    return out * bc.adsr(n, min(0.6, dur * 0.4), 0.5, 0.9, dur, rel) * vel * 0.42


def mallet(m, dur, vel):
    """wooden bar (marimba-like), the drips of the marsh"""
    f = bc.hz(m)
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    out = (np.exp(-t / 0.42) * np.sin(2 * np.pi * f * t) + 0.28 * np.exp(-t / 0.09) * np.sin(2 * np.pi * f * 3.93 * t)
           + 0.08 * np.exp(-t / 0.03) * np.sin(2 * np.pi * f * 9.2 * t))
    return out * np.minimum(t / 0.002, 1) * vel * 0.36


def high_strings(m, dur, vel):
    return bowed(m, dur, vel, voices=4, att=0.7, rel=1.3, vib=8)


def voices(sec, vel=0.5, lo=55):
    for b, d, sym in sec.chords:
        for i, m in enumerate(bc.voicing(sym, lo)):
            sec.song.put(b, choir(m, d * sec.song.spb, vel), "pad", -0.5 + 1.0 * (i % 2), human=False)


def beat(sec, hits, vel=0.4):
    """hand / war drum pattern, one bar: (beat, high Hz, low Hz, decay, strength, pan)"""
    for bar in range(int(sec.beats // 4)):
        for off, hi, lo, tau, g, pan in hits:
            sec.song.put(sec.start + 4 * bar + off, drum(hi, lo, tau, vel * g, 1600 if hi > 150 else 700), "perc", pan)


DUNE = ((0, 120, 70, 0.30, 1.0, 0.0), (0.75, 260, 190, 0.07, 0.45, 0.3), (1.5, 240, 180, 0.07, 0.55, 0.3),
        (2.0, 120, 70, 0.28, 0.8, 0.0), (2.5, 300, 220, 0.05, 0.4, -0.3), (3.0, 250, 185, 0.07, 0.6, 0.3), (3.5, 280, 200, 0.06, 0.35, -0.3))
FORGE = ((0, 82, 40, 0.65, 1.0, 0.0), (1.5, 95, 50, 0.4, 0.5, -0.2), (2.0, 82, 40, 0.6, 0.75, 0.0), (3.5, 130, 75, 0.25, 0.45, 0.25))
CLINK = ((1.0, 900, 840, 0.16, 0.16, 0.45), (3.0, 900, 840, 0.16, 0.12, -0.45))


# ------------------------------------------------------------------ Floor 1: Verdant Glade
def f1():
    s = Song("floor1_verdant_glade", 100, rt60=2.2)
    A = "G | C | G/B | D | Em | C | Am7 | D"
    th = ("D5:1 G5:.5 A5:.5 B5:2 | C6:1 B5:.5 A5:.5 G5:2 | B5:1 D6:1 B5:1 G5:1 | A5:3 D5:1 | "
          "E5:1 G5:.5 B5:.5 E6:2 | D6:1 C6:1 G5:2 | A5:1 C6:1 B5:1 A5:1 | A5:2 F#5:2")
    A2 = "G | C | G/B | D | Em | Cmaj7 | Am7 D | G"
    th2 = ("D5:1 G5:.5 A5:.5 B5:2 | C6:1 B5:.5 A5:.5 G5:2 | B5:1 D6:1 G6:1 D6:1 | F#6:3 D6:1 | "
           "E6:1 B5:1 G5:2 | G5:1 B5:1 C6:2 | C6:1 A5:1 F#5:1 A5:1 | G5:4")
    i = s.section("Gadd9 | Cmaj7 | Gadd9 | D7sus4")
    i.arp(vel=0.4, lo=50)
    i.pad(vel=0.24, att=1.6)
    tune(i, "r:2 D5:.5 G5:.5 B5:1 | r:4 | r:2 D5:.5 G5:.5 D6:1 | C6:2 A5:2", flute, "flute", 0.15, 0.6)
    a = s.section(A)
    tune(a, th, flute, "flute", 0.15, 0.75)
    a.arp(pattern=(0, 2, 1, 3, 2, 3, 1, 2), vel=0.42, lo=50)
    a.bass(vel=0.4)
    a.pad(vel=0.22)
    a.drums(vel=0.2)
    a2 = s.section(A2)
    tune(a2, th2, violins, "vln", 0.25, 0.7)
    tune(a2, th2, pluck, "pluck", 0.3, 0.45)
    a2.arp(vel=0.36, lo=50)
    a2.bass(vel=0.48)
    a2.drums(vel=0.28)
    b = s.section("Em | Bm7 | C | G | Am7 | G/B | C | D7sus4 D7")
    tune(b, "B5:3 G5:1 | F#5:2 D5:2 | E5:1 G5:1 C6:2 | B5:4 | C6:1.5 B5:.5 A5:2 | B5:1.5 D6:.5 G6:2 | E6:2 C6:2 | D6:2 A5:2",
         horn, "horn", -0.25, 0.65)
    b.arp(pattern=(0, 1, 2, 3, 2, 1, 2, 3), vel=0.3, inst=piano, bus="piano", pan=-0.05, lo=50)
    b.pad(vel=0.28, att=1.2)
    b.bass(vel=0.5)
    a3 = s.section(A2)
    a3.swell_in(2, 0.5)
    tune(a3, th2, flute, "flute", 0.15, 0.75)
    tune(a3, th2, violins, "vln", 0.25, 0.5, octave=-1)
    a3.arp(pattern=(0, 2, 1, 3, 2, 3, 1, 2), vel=0.42, lo=50)
    a3.bass(vel=0.52)
    a3.pad(vel=0.26)
    a3.drums(vel=0.32, toms=True)
    o = s.section("C | G/B | Am7 | D7sus4")
    tune(o, "E6:4 | D6:4 | C6:2 A5:2 | G5:2 A5:2", flute, "flute", 0.15, 0.5)
    o.arp(vel=0.3, lo=50)
    o.pad(vel=0.22)
    o.bass(vel=0.38)
    return s


# ------------------------------------------------------------------ Floor 2: Mistfen Marsh
def f2():
    s = Song("floor2_mistfen_marsh", 66, rt60=3.8)
    A = "Dm | G/D | Dm | Am7 | Bbmaj7 | Gm6 | Em7b5 | A7sus4"
    th = ("D5:2 F5:1 A5:1 | B4:4 | D5:1 F5:1 E5:2 | C5:2 E5:2 | D5:1.5 F5:.5 A5:2 | E5:3 D5:1 | G5:1 A#4:1 D5:2 | D5:2 E5:2")
    drips = ("r:1 A5:.5 r:1 D6:.5 r:1 | r:2.5 B5:.5 r:1 | r:1 F5:.5 r:.5 A5:.5 r:1.5 | r:3 E5:.5 r:.5 | "
             "r:1 D6:.5 r:1 A5:.5 r:1 | r:2.5 G5:.5 r:1 | r:1 A#5:.5 r:.5 G5:.5 r:1.5 | r:3 A5:.5 r:.5")
    i = s.section("Dmadd9 | Bbmaj7 | Dmadd9 | Am7")
    i.air(1.2)
    i.pad(vel=0.24, lo=50, att=2.6)
    i.bass(vel=0.3, lo=36)
    tune(i, "r:1 D5:.5 r:1 A5:.5 r:1 | r:3 F5:.5 r:.5 | r:1 E5:.5 r:1 A5:.5 r:1 | r:2 C6:.5 r:1.5", mallet, "pluck", 0.4, 0.6)
    a = s.section(A)
    tune(a, th, flute, "flute", 0.1, 0.65, octave=-1)
    tune(a, drips, mallet, "pluck", 0.4, 0.5)
    a.pad(vel=0.26, lo=50, att=1.8)
    a.bass(vel=0.4, lo=36)
    a.air(0.8)
    b = s.section("Gm | Dm/F | Em7b5 | A7 | Gm | Bbmaj7 | Em7b5 A7 | Dm")
    tune(b, "A#4:2 D5:2 | F5:3 D5:1 | G4:1 A#4:1 D5:2 | C#5:4 | D5:1.5 G5:.5 A#5:2 | A5:2 F5:2 | E5:1 G5:1 E5:1 C#5:1 | D5:4",
         violins, "vln", 0.2, 0.55)
    b.arp(pattern=(0, 2, 1, 2), step=1.0, vel=0.42, inst=mallet, bus="pluck", pan=-0.35, lo=50)
    b.pad(vel=0.26, lo=48, att=1.6)
    b.bass(vel=0.45, lo=36)
    a2 = s.section(A)
    tune(a2, th, piano, "piano", -0.05, 0.4)
    tune(a2, drips, mallet, "pluck", 0.4, 0.55)
    a2.pad(vel=0.24, lo=50, att=2.0)
    a2.bass(vel=0.4, lo=36)
    a2.shimmer(0.4)
    a2.air(0.9)
    c = s.section("Dm | Em/D | Dm | G/D | Dm | Em/D | Bbmaj7 | A7sus4")
    tune(c, "A4:4 | B4:4 | D5:2 F5:2 | G5:4 | A5:2 F5:2 | G5:2 E5:2 | D5:4 | E5:4", flute, "flute", 0.2, 0.45, octave=-1)
    c.arp(pattern=(0, 1, 3, 2), step=1.0, vel=0.34, inst=mallet, bus="pluck", pan=0.35, lo=52)
    c.pad(vel=0.22, lo=46, att=2.4)
    c.bass(vel=0.38, lo=36)
    c.air(1.1)
    return s


# ------------------------------------------------------------------ Floor 3: Sunscar Dunes
def f3():
    s = Song("floor3_sunscar_dunes", 92, rt60=2.0)
    riff = (0, 1, 2, 1, 3, 1, 2, 1)
    A = "D | Eb | D | Cm | D | Gm | Eb | D"
    th = ("D5:1.5 D#5:.25 F#5:.25 G5:1 A5:1 | A#5:2 G5:1 D#5:1 | F#5:1 G5:.5 F#5:.5 D#5:1 D5:1 | D#5:1 G5:1 C5:2 | "
          "A4:1 D5:.5 F#5:.5 A5:2 | A#5:1 A5:.5 G5:.5 D5:2 | G5:1 A#5:1 D6:1 A#5:1 | A5:.5 G5:.5 F#5:.5 D#5:.5 D5:2")
    th2 = ("A5:1.5 A#5:.25 A5:.25 F#5:1 D5:1 | D#5:1 G5:1 A#5:2 | A5:1 F#5:.5 A5:.5 D6:2 | C6:1 A#5:1 G5:2 | "
           "F#5:1 A5:1 C6:1 A5:1 | A#5:1 D6:.5 A#5:.5 G5:2 | D#5:1 G5:1 F#5:1 D#5:1 | D5:4")
    i = s.section("D | D | Eb | D")
    i.air(0.9)
    beat(i, DUNE, 0.2)
    i.arp(pattern=riff, vel=0.4, lo=50)
    i.pad(vel=0.2, att=2.0)
    a = s.section(A)
    tune(a, th, flute, "flute", 0.15, 0.75)
    a.arp(pattern=riff, vel=0.42, lo=50)
    a.bass(vel=0.45, lo=36)
    beat(a, DUNE, 0.3)
    a2 = s.section(A)
    tune(a2, th2, violins, "vln", 0.25, 0.7)
    tune(a2, th2, pluck, "pluck", 0.35, 0.5)
    a2.arp(pattern=riff, vel=0.34, lo=45)
    a2.pad(vel=0.24)
    a2.bass(vel=0.5, lo=36)
    beat(a2, DUNE, 0.36)
    b = s.section("Gm | Gm | Cm | Cm | Eb | Cm | D | D")
    tune(b, "G5:3 D5:1 | A#4:2 D5:2 | D#5:3 C5:1 | G5:4 | A#5:2 G5:2 | D#5:1 G5:1 C6:2 | A5:1 A#5:1 A5:1 F#5:1 | D#5:2 F#5:2",
         horn, "horn", -0.2, 0.6)
    b.arp(pattern=(0, 2, 3, 2), step=1.0, vel=0.34, inst=mallet, bus="pluck", pan=0.3, lo=52)
    b.pad(vel=0.3, att=1.4)
    b.bass(vel=0.45, lo=36)
    b.air(0.7)
    a3 = s.section(A)
    a3.swell_in(2, 0.6)
    tune(a3, th, flute, "flute", 0.15, 0.7)
    tune(a3, th, violins, "vln", 0.25, 0.5, octave=-1)
    a3.arp(pattern=riff, vel=0.44, lo=50)
    a3.pad(vel=0.26)
    a3.bass(vel=0.55, lo=36)
    beat(a3, DUNE, 0.4)
    o = s.section("D | Eb | D | D")
    tune(o, "D6:4 | A#5:4 | A5:2 F#5:2 | D5:4", flute, "flute", 0.2, 0.45)
    o.arp(pattern=riff, vel=0.3, lo=50)
    o.bass(vel=0.35, lo=36)
    beat(o, DUNE, 0.18)
    return s


# ------------------------------------------------------------------ Floor 4: Frostveil Peaks
def f4():
    s = Song("floor4_frostveil_peaks", 72, rt60=4.0)
    A = "Bm | Gmaj7 | D | A | Bm | Em7 | Gmaj7 | F#7"
    th = ("F#5:2 B5:1 C#6:1 | D6:3 B5:1 | A5:2 F#5:1 D5:1 | E5:4 | F#5:2 B5:1 D6:1 | E6:3 G5:1 | F#5:2 D5:2 | C#5:2 F#5:2")
    th2 = ("B5:1.5 C#6:.5 D6:2 | F#6:2 D6:2 | A5:1 D6:1 F#6:2 | E6:2 C#6:2 | D6:1.5 C#6:.5 B5:2 | G5:1 B5:1 E6:2 | D6:2 B5:2 | A#5:4")
    i = s.section("Bmadd9 | Gmaj7 | Bmadd9 | A")
    i.air(1.4)
    i.shimmer(1.0)
    tune(i, "r:2 F#6:2 | r:2 D6:2 | r:2 C#6:2 | E6:4", celesta, "bells", 0.35, 0.55)
    i.pad(vel=0.2, att=2.8)
    a = s.section(A)
    tune(a, th, celesta, "bells", 0.2, 0.75)
    a.arp(pattern=(0, 1, 2, 3, 4, 3, 2, 1), vel=0.28, inst=piano, bus="piano", pan=-0.2, lo=50)
    a.pad(vel=0.24, att=2.0)
    a.bass(vel=0.35, lo=36)
    a.air(0.8)
    a2 = s.section(A)
    tune(a2, th, flute, "flute", 0.15, 0.65)
    a2.arp(pattern=(0, 1, 2, 3, 4, 3, 2, 1), vel=0.3, lo=50)
    tune(a2, "D6:4 | B5:4 | F#5:4 | A5:4 | D6:4 | B5:4 | B5:4 | A#5:4", high_strings, "vln", 0.25, 0.4)
    a2.bass(vel=0.45, lo=36)
    a2.sparkle(every=2, vel=0.3)
    b = s.section("Gmaj7 | A | F#m7 | Bm7 | Gmaj7 | A | Dmaj7 | F#7sus4")
    tune(b, th2, violins, "vln", 0.2, 0.75)
    b.arp(pattern=(0, 2, 3, 4, 3, 2, 1, 2), vel=0.3, inst=piano, bus="piano", pan=-0.1, lo=50)
    voices(b, 0.24)
    b.bass(vel=0.5, lo=36)
    b.sparkle(every=4, vel=0.25, inst=bell)
    a3 = s.section(A)
    tune(a3, th, piano, "piano", 0.05, 0.5)
    tune(a3, th, celesta, "bells", 0.25, 0.35)
    a3.pad(vel=0.22, att=2.2)
    a3.bass(vel=0.35, lo=36)
    a3.shimmer(0.7)
    a3.air(1.0)
    o = s.section("Em7 | Gmaj7 | Bm | F#7sus4")
    tune(o, "G5:4 | F#5:4 | D5:2 F#5:2 | B5:2 C#6:2", flute, "flute", 0.15, 0.45)
    o.pad(vel=0.2, att=2.0)
    o.shimmer(1.0)
    o.air(1.2)
    return s


# ------------------------------------------------------------------ Floor 5: Cinder Depths
def f5():
    s = Song("floor5_cinder_depths", 84, rt60=3.0)
    A = "Cm | Cm | Ab | G | Cm | Fm | Db | G"
    th = ("C4:2 D#4:1 G4:1 | G#4:1.5 G4:.5 D#4:2 | G#4:2 C5:1 D#5:1 | D5:4 | C5:2 G4:1 D#4:1 | F4:1 G#4:1 C5:2 | "
          "C#5:2 G#4:2 | G4:2 B4:2")
    th2 = ("G5:1.5 D#5:.5 C5:2 | D#5:1 G5:1 C6:2 | C6:1.5 A#5:.5 G#5:2 | G5:3 D5:1 | D#5:1 G5:1 C6:1 D#6:1 | C6:2 G#5:2 | "
           "F5:1 G#5:1 C#6:2 | B5:4")
    i = s.section("Cm | Db | Cm | G")
    i.timp("C2", every=1, vel=0.45)
    i.pad(vel=0.24, lo=43, att=2.4)
    i.bass(vel=0.5, lo=36)
    i.air(0.9)
    a = s.section(A)
    a.swell_in(2, 0.7)
    tune(a, th, horn, "horn", -0.2, 0.85)
    a.ostinato(vel=0.4, pattern=(0, 0, 12, 0, 7, 0, 12, 0))
    a.pad(vel=0.24, lo=48)
    beat(a, FORGE, 0.34)
    beat(a, CLINK, 0.3)
    a2 = s.section(A)
    tune(a2, th2, violins, "vln", 0.25, 0.7)
    a2.ostinato(vel=0.48, pattern=(0, 12, 0, 7, 0, 12, 0, 1))
    a2.pad(vel=0.24, lo=48, inst="horn", bus="horn")
    a2.bass(vel=0.55, lo=36)
    beat(a2, FORGE, 0.4)
    beat(a2, CLINK, 0.34)
    b = s.section("Fm | Db | Ab | G | Fm | Db | Bbm | G")
    voices(b, 0.5, 48)
    tune(b, "F4:4 | F4:2 G#4:2 | C5:4 | B4:4 | C5:2 F5:2 | F5:2 C#5:2 | C#5:2 F5:2 | D5:4", horn, "horn", -0.15, 0.55)
    b.bass(vel=0.6, lo=34)
    b.timp("F2", every=2, vel=0.4)
    b.air(1.0)
    a3 = s.section(A)
    a3.swell_in(4, 0.9)
    tune(a3, th, horn, "horn", -0.25, 0.9)
    tune(a3, th2, violins, "vln", 0.25, 0.55)
    voices(a3, 0.3, 48)
    a3.ostinato(vel=0.52, pattern=(0, 0, 12, 0, 7, 0, 12, 0))
    a3.bass(vel=0.6, lo=36)
    beat(a3, FORGE, 0.46)
    beat(a3, CLINK, 0.36)
    a3.timp("C2", every=4, vel=0.55)
    o = s.section("Cm | Ab | Db | G")
    tune(o, "G4:4 | G#4:4 | F4:4 | D4:2 G4:2", horn, "horn", -0.2, 0.55)
    o.pad(vel=0.22, lo=43, att=1.8)
    o.bass(vel=0.45, lo=36)
    beat(o, FORGE, 0.22)
    return s


# ------------------------------------------------------------------ Floor 6: Stormreach Ruins
def f6():
    s = Song("floor6_stormreach_ruins", 112, rt60=2.6)
    drive = (0, 0, 7, 0, 10, 0, 7, 12)
    A = "F#m | D | A | E | F#m | D | Bm7 | C#7"
    th = ("F#4:1 C#5:2 B4:1 | A4:1.5 B4:.5 A4:1 F#4:1 | E4:1 A4:1 C#5:2 | B4:3 G#4:1 | F#4:1 C#5:2 E5:1 | F#5:2 D5:2 | "
          "D5:1.5 C#5:.5 B4:1 D5:1 | C#5:2 F5:2")
    th2 = ("C#6:1.5 A5:.5 F#5:2 | D6:1.5 A5:.5 F#5:2 | E6:2 C#6:1 A5:1 | B5:3 G#5:1 | C#6:1 F#6:2 E6:1 | D6:1.5 C#6:.5 A5:2 | "
           "B5:1 D6:1 F#6:2 | F6:4")
    i = s.section("F#m | F#m | D | C#7")
    i.air(1.3)
    i.ostinato(vel=0.34, pattern=drive)
    tune(i, "r:4 | r:2 C#5:2 | F#5:4 | F5:4", horn, "horn", -0.2, 0.6)
    i.timp("F#2", every=2, vel=0.4)
    a = s.section(A)
    a.swell_in(2, 0.7)
    tune(a, th, horn, "horn", -0.25, 0.85)
    a.ostinato(vel=0.48, pattern=drive)
    a.pad(vel=0.24, lo=52)
    a.drums(vel=0.34, shake=False)
    a2 = s.section(A)
    tune(a2, th2, violins, "vln", 0.25, 0.72)
    a2.pad(vel=0.28, lo=52, inst="horn", bus="horn")
    a2.ostinato(vel=0.52, pattern=drive)
    a2.bass(vel=0.5)
    a2.drums(vel=0.4, toms=True)
    b = s.section("D | E | C#m7 | F#m | Bm7 | C#m7 | D | E")
    tune(b, "A5:4 | G#5:2 B5:2 | E5:2 G#5:2 | A5:4 | D5:2 F#5:2 | E5:2 G#5:2 | F#5:2 A5:2 | B5:4", violins, "vln", 0.2, 0.7)
    b.arp(pattern=(0, 2, 3, 4, 3, 2, 1, 2), vel=0.34, inst=piano, bus="piano", pan=-0.1, lo=50)
    voices(b, 0.28)
    b.bass(vel=0.55)
    b.sparkle(every=2, vel=0.3, inst=bell)
    c = s.section("F#m | G | F#m | G | Bm7 | G | C#7sus4 | C#7")
    c.swell_in(2, 0.5)
    tune(c, "F#4:4 | G4:4 | C#5:4 | D5:4 | F#5:2 D5:2 | G5:2 D5:2 | F#5:4 | F5:4", horn, "horn", -0.2, 0.7)
    c.ostinato(vel=0.42, pattern=(0, 0, 0, 1, 0, 0, 7, 6))
    c.timp("F#2", every=1, vel=0.4)
    c.air(1.0)
    a3 = s.section(A)
    a3.swell_in(4, 0.9)
    tune(a3, th, horn, "horn", -0.25, 0.9)
    tune(a3, th2, violins, "vln", 0.25, 0.55)
    a3.ostinato(vel=0.56, pattern=drive)
    a3.pad(vel=0.26, lo=52)
    a3.bass(vel=0.6)
    a3.drums(vel=0.46, toms=True)
    a3.timp("F#2", every=4, vel=0.5)
    o = s.section("D | Bm7 | D | C#7")
    tune(o, "F#5:4 | D5:4 | A5:4 | G#5:2 F5:2", violins, "vln", 0.2, 0.55)
    o.ostinato(vel=0.36, pattern=drive)
    o.bass(vel=0.4)
    o.air(1.1)
    return s


# ------------------------------------------------------------------ Floor 7: Aether Sanctum
def f7():
    s = Song("floor7_aether_sanctum", 76, rt60=4.0)
    harp = (0, 1, 2, 3, 4, 3, 2, 1)
    A = "D | E/D | D | A/C# | Bm7 | Gmaj7 | Em7 | A7sus4"
    th = ("A5:3 F#5:1 | G#5:2 B5:2 | A5:1 D6:2 F#6:1 | E6:4 | D6:2 B5:1 F#5:1 | G5:1 B5:1 D6:2 | E6:2 D6:1 B5:1 | D6:2 E6:2")
    A2 = "D | A/C# | Bm7 | F#m7 | Gmaj7 | D/F# | Em7 A | D"
    th2 = ("F#5:1 A5:1 D6:2 | E6:3 C#6:1 | D6:1 F#6:2 D6:1 | C#6:4 | B5:1 D6:1 G6:2 | F#6:2 D6:2 | G6:2 E6:2 | D6:4")
    i = s.section("Dadd9 | Gmaj7 | Dadd9 | A7sus4")
    voices(i, 0.34)
    i.shimmer(1.0)
    tune(i, "D5:.5 A5:.5 D6:1 F#6:2 | D5:.5 B5:.5 D6:1 G6:2 | E5:.5 A5:.5 D6:1 A6:2 | G6:2 E6:2", pluck, "pluck", 0.25, 0.7)
    a = s.section(A)
    tune(a, th, flute, "flute", 0.15, 0.7)
    a.arp(pattern=harp, vel=0.44, lo=50)
    voices(a, 0.28)
    a.bass(vel=0.4)
    a.shimmer(0.5)
    a2 = s.section(A2)
    tune(a2, th2, violins, "vln", 0.25, 0.75)
    a2.arp(pattern=harp, vel=0.4, lo=50)
    a2.pad(vel=0.28, lo=53, inst="horn", bus="horn")
    voices(a2, 0.26)
    a2.bass(vel=0.5)
    a2.sparkle(every=2, vel=0.28)
    b = s.section("Bb | C | Am7 | Dm | Bb | C | Dsus4 | D")        # the sky opens: a sudden warmer key
    tune(b, "D5:2 F5:2 | E5:2 G5:2 | C6:3 A5:1 | F5:4 | F5:1 A#5:1 D6:2 | E6:2 G6:2 | G6:4 | F#6:4", horn, "horn", -0.2, 0.75, octave=0)
    voices(b, 0.5)
    b.arp(pattern=harp, vel=0.34, lo=50)
    b.bass(vel=0.58)
    b.timp("D2", every=4, vel=0.35)
    a3 = s.section(A2)
    a3.swell_in(4, 0.85)
    tune(a3, th2, horn, "horn", -0.25, 0.85)
    tune(a3, th2, violins, "vln", 0.25, 0.65)
    voices(a3, 0.4)
    a3.arp(pattern=harp, vel=0.42, lo=50)
    a3.bass(vel=0.6)
    a3.timp("D2", every=2, vel=0.4)
    a3.sparkle(every=4, vel=0.3, inst=bell)
    a4 = s.section(A)                                             # quiet again before the loop
    tune(a4, th, celesta, "bells", 0.2, 0.55)
    a4.arp(pattern=harp, vel=0.32, lo=50)
    voices(a4, 0.2)
    a4.bass(vel=0.35)
    a4.shimmer(0.8)
    o = s.section("Gmaj7 | D/F# | Em7 | A7sus4")
    tune(o, "B5:4 | A5:4 | G5:2 B5:2 | D6:4", flute, "flute", 0.15, 0.45)
    voices(o, 0.26)
    o.arp(pattern=harp, vel=0.28, lo=50)
    o.shimmer(0.9)
    return s


TRACKS = [
    (1, f1, "ชั้น 1 · Verdant Glade", "ทุ่งหญ้าสดใส ออกผจญภัย: ฟลุต เครื่องดีด กลองเบา"),
    (2, f2, "ชั้น 2 · Mistfen Marsh", "หนองหมอกกลางฝน ลึกลับ: ระนาดไม้เหมือนหยดน้ำ ฟลุตเสียงต่ำ"),
    (3, f3, "ชั้น 3 · Sunscar Dunes", "ทะเลทราย: ทำนองแบบอาหรับ กลองมือ เครื่องดีด"),
    (4, f4, "ชั้น 4 · Frostveil Peaks", "ยอดเขาหิมะ เย็นใส: เซเลสต้า เปียโน ลม"),
    (5, f5, "ชั้น 5 · Cinder Depths", "ถ้ำลาวา หนักแน่นอันตราย: กลองศึก ฮอร์นต่ำ เสียงตีเหล็ก"),
    (6, f6, "ชั้น 6 · Stormreach Ruins", "ปราการพายุ เร่งเร้า: เครื่องสายกระชั้น ฮอร์น กลองทอม"),
    (7, f7, "ชั้น 7 · Aether Sanctum", "วิหารสวรรค์ ยิ่งใหญ่ศักดิ์สิทธิ์: เสียงประสานร้อง ฮาร์ป ฮอร์น"),
]

PAGE = """<!doctype html><meta charset="utf-8"><title>Aetherspire floor music</title>
<style>body{background:#161820;color:#eee;font:16px sans-serif;max-width:680px;margin:32px auto;padding:0 16px}
div{background:#22252f;border-radius:10px;padding:16px;margin:16px 0}audio{width:100%%;margin-top:10px}small{color:#9aa}</style>
<h2>เพลงใหม่ชั้น 1-7</h2><p><small>ฟังแล้วบอกได้เลยว่าชั้นไหนผ่าน ชั้นไหนให้แก้</small></p>%s
<script>const a=[...document.querySelectorAll('audio')];a.forEach(x=>{x.volume=0.3;x.onplay=()=>a.forEach(y=>y!==x&&y.pause())});</script>
"""


def write_ogg(path, x):
    data = x.T.astype(np.float32)
    with sf.SoundFile(path, "w", SR, 2, format="OGG", subtype="VORBIS") as f:
        for k in range(0, len(data), SR):          # in blocks: libsndfile can crash on one huge vorbis write
            f.write(data[k:k + SR])


def main():
    os.makedirs(OUT, exist_ok=True)
    which = [int(a) for a in sys.argv[1:]] or [t[0] for t in TRACKS]
    cards = []
    for num, fn, title, note in TRACKS:
        path = os.path.join(OUT, f"floor{num}.ogg")
        if num in which:
            song = fn()
            x = song.render()
            write_ogg(path, x)
            print(f"{song.name}: {x.shape[1] / SR:.1f} s, {song.pos / 4:.0f} bars @ {song.bpm} BPM, peak {np.max(np.abs(x)):.2f}")
        if os.path.exists(path):
            secs = sf.info(path).duration
            cards.append(f'<div><b>{title}</b><br><small>{note} · {int(secs // 60)}:{int(secs % 60):02d} วนลูป</small>'
                         f'<audio controls loop preload="metadata" src="floor{num}.ogg"></audio></div>')
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(PAGE % "".join(cards))


if __name__ == "__main__":
    main()
