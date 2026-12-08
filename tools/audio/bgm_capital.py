"""
Aetherspire Online - THREE candidate themes for the capital Aurelion (user 2026-12-07: "make me 3 to choose from").
Original compositions, synthesized with the instruments of bgm_compose.py. Seamless loops. Nothing goes in game
until the user picks one.

    A  capital_a_royal.wav    Royal Capital   F major,  84 BPM - horns, strings, bells: proud, white-and-gold city
    B  capital_b_market.wav   Morning Market  G major, 106 BPM - plucked strings, flute, light drums: busy, cheerful
    C  capital_c_spire.wav    Aether Spire    A major,  66 BPM - celesta, piano, shimmer: calm, magical

    python tools/audio/bgm_capital.py   -> Assets/Audio/BGM/capital_options/ (+ index.html to listen)
"""
import os

import bgm_compose as bc
from bgm_compose import Song, bell, bowed, celesta, flute, horn, piano, pluck

OUT = os.path.join(bc.OUT, "capital_options")


def violins(m, d, v):
    return bowed(m, d, v, voices=4, att=0.14, rel=0.65)


def tune(sec, notes, inst, bus, pan=0.0, vel=0.7, octave=0):
    """sec.melody() with a check that every bar is 4 beats and the phrase fills the section."""
    bars = [b.split() for b in notes.split("|")]
    for i, bar in enumerate(bars):
        total = sum(float(t.split(":")[1]) for t in bar)
        assert abs(total - 4) < 1e-6, f"bar {i + 1} of '{notes[:30]}' is {total} beats"
    assert len(bars) * 4 == sec.beats, f"'{notes[:30]}': {len(bars)} bars in a {sec.beats / 4:.0f}-bar section"
    sec.melody(notes, inst, bus, pan, vel=vel, octave=octave)


# ------------------------------------------------------------------ A: Royal Capital
def royal():
    s = Song("capital_a_royal", 84, rt60=2.8)
    A = "F | C/E | Dm7 | Bb | F/A | Gm7 | C7sus4 | C"
    A2 = "F | C/E | Dm7 | Bb | Gm7 C | A7 Dm | Bb C | F"
    th = ("C5:1.5 F5:.5 A5:2 | G5:1.5 E5:.5 C5:2 | D5:1 F5:1 A5:1 C6:1 | A#5:2 F5:2 | "
          "A5:1.5 G5:.5 F5:1 C5:1 | D5:1 G5:1 A#5:1.5 A5:.5 | G5:3 F5:1 | E5:2 G5:2")
    th2 = ("C5:1.5 F5:.5 A5:2 | G5:1.5 E5:.5 C5:2 | D5:1 F5:1 A5:1 C6:1 | D6:2 A#5:2 | "
           "A5:1 G5:1 E5:1 G5:1 | C#5:1 E5:1 D5:1 F5:1 | A#5:1.5 A5:.5 G5:1 E5:1 | F5:4")

    intro = s.section("Fadd9 | Bbmaj7 | Fadd9 | C7sus4")
    intro.timp("F2", every=1, vel=0.35)
    intro.pad(vel=0.34, lo=53, att=1.6)
    intro.bass(vel=0.45, lo=36)
    tune(intro, "C5:1 F5:1 G5:2 | A5:4 | C5:1 F5:1 A5:2 | G5:4", horn, "horn", -0.2, 0.7)
    intro.sparkle(every=2, vel=0.3, inst=bell)

    a = s.section(A)
    a.swell_in(2, 0.6)
    tune(a, th, horn, "horn", -0.25, 0.8)
    a.pad(vel=0.32, lo=53)
    a.bass(vel=0.5)
    a.arp(vel=0.34, lo=52)
    a.drums(vel=0.22, shake=False)

    a2 = s.section(A2)
    tune(a2, th2, violins, "vln", 0.25, 0.8)
    tune(a2, th2, flute, "flute", 0.15, 0.4, octave=1)
    a2.pad(vel=0.28, lo=53, inst="horn", bus="horn")
    a2.bass(vel=0.55)
    a2.arp(pattern=(0, 2, 3, 4, 3, 2, 1, 2), vel=0.3, inst=piano, bus="piano", pan=0.05, lo=52)
    a2.drums(vel=0.26)

    b = s.section("Bb | C | Am7 | Dm | Gm7 | C | F/A Bb | C7sus4 C7")  # a walk under the white arches
    tune(b, "D5:2 F5:2 | E5:2 G5:2 | C5:1.5 E5:.5 A5:2 | F5:3 D5:1 | A#4:1 D5:1 G5:2 | E5:2 C5:2 | "
            "F5:1 A5:1 D6:2 | C6:2 A#5:1 G5:1", flute, "flute", 0.15, 0.65)
    b.arp(vel=0.36, lo=50)
    b.pad(vel=0.28, att=1.4)
    b.bass(vel=0.45)
    b.piano_chords(vel=0.22, beats=(0,))

    a3 = s.section(A2)
    a3.swell_in(4, 0.8)
    tune(a3, th2, horn, "horn", -0.25, 0.85)
    tune(a3, th2, violins, "vln", 0.25, 0.65)
    a3.pad(vel=0.32, lo=53)
    a3.bass(vel=0.6)
    a3.arp(vel=0.36, lo=52)
    a3.drums(vel=0.32, toms=True)
    a3.timp("F2", every=2, vel=0.4)
    a3.sparkle(every=4, vel=0.28, inst=bell)

    out = s.section("Dm7 | Bbmaj7 | Gm7 | C7sus4")
    tune(out, "A5:4 | F5:4 | D5:2 G5:2 | F5:2 E5:2", violins, "vln", 0.2, 0.55)
    out.arp(vel=0.28, lo=50)
    out.pad(vel=0.26)
    out.bass(vel=0.4)
    return s


# ------------------------------------------------------------------ B: Morning Market
def market():
    s = Song("capital_b_market", 106, rt60=1.8)
    A = "G | D/F# | Em | C | G/B | Am7 | D | D7"
    A2 = "G | D/F# | Em | C | Am7 D | B7 Em | C D | G"
    th = ("D5:.5 G5:.5 B5:1 A5:.5 G5:.5 D5:1 | F#5:1 A5:.5 F#5:.5 D5:2 | E5:.5 G5:.5 B5:1 G5:.5 E5:.5 B4:1 | "
          "C5:1 E5:1 G5:2 | B5:1 D6:.5 B5:.5 G5:1 D5:1 | C5:.5 E5:.5 A5:1 G5:1 E5:1 | F#5:1.5 E5:.5 D5:1 A4:1 | C5:1 E5:1 F#5:1 A5:1")
    th2 = ("D5:.5 G5:.5 B5:1 A5:.5 G5:.5 D5:1 | F#5:1 A5:.5 F#5:.5 D5:2 | E5:.5 G5:.5 B5:1 G5:.5 E5:.5 B4:1 | "
           "C5:1 E5:1 C6:1 B5:1 | A5:1 C6:1 B5:1 A5:1 | D#5:1 F#5:1 G5:1 E5:1 | E5:.5 G5:.5 C6:1 A5:1 F#5:1 | G5:3 r:1")

    intro = s.section("G | C | G | D7sus4")
    intro.arp(pattern=(0, 2, 1, 3, 2, 3, 1, 2), vel=0.48, lo=50)
    intro.drums(vel=0.2)
    tune(intro, "r:2 B5:.5 D6:.5 G6:1 | r:4 | r:2 B5:.5 D6:.5 G6:1 | A5:1 B5:1 C6:1 D6:1", celesta, "bells", 0.3, 0.5)

    a = s.section(A)
    tune(a, th, flute, "flute", 0.15, 0.75)
    a.arp(pattern=(0, 2, 1, 3, 2, 3, 1, 2), vel=0.45, lo=50)
    a.bass(vel=0.4)
    a.drums(vel=0.28)

    a2 = s.section(A2)
    tune(a2, th2, flute, "flute", 0.15, 0.7)
    tune(a2, th2, pluck, "pluck", 0.3, 0.5, octave=-1)
    a2.arp(vel=0.38, lo=50)
    a2.piano_chords(vel=0.3, beats=(0, 2))
    a2.bass(vel=0.45)
    a2.pad(vel=0.2)
    a2.drums(vel=0.32)

    b = s.section("Em | Bm | C | G | Am7 | Em | F | D7")  # strolling between the stalls
    tune(b, "G5:2 E5:1 G5:1 | F#5:2 D5:2 | E5:1 G5:1 C6:2 | B5:3 G5:1 | A5:1.5 G5:.5 E5:2 | G5:1.5 E5:.5 B4:2 | "
            "C5:1 F5:1 A5:2 | F#5:2 A5:2", violins, "vln", 0.25, 0.7)
    b.arp(pattern=(0, 1, 2, 3, 2, 1, 2, 3), vel=0.34, inst=piano, bus="piano", pan=-0.05, lo=50)
    b.bass(vel=0.5)
    b.drums(vel=0.2)

    a3 = s.section(A2)
    a3.swell_in(2, 0.5)
    tune(a3, th2, flute, "flute", 0.15, 0.75)
    tune(a3, th2, violins, "vln", 0.25, 0.45, octave=-1)
    a3.arp(pattern=(0, 2, 1, 3, 2, 3, 1, 2), vel=0.45, lo=50)
    a3.piano_chords(vel=0.28, beats=(0, 2))
    a3.bass(vel=0.5)
    a3.drums(vel=0.36, toms=True)
    a3.sparkle(every=4, vel=0.25)

    c = s.section("C | G/B | Am7 | D7sus4 | C | G/B | Am7 | D7")  # a quieter side street
    tune(c, "E5:1 G5:1 C6:2 | D6:2 B5:2 | C6:1 B5:1 A5:1 E5:1 | G5:4 | E5:1 G5:1 C6:2 | B5:2 G5:2 | A5:2 C6:2 | A5:2 F#5:2",
         celesta, "bells", 0.25, 0.55)
    c.arp(vel=0.34, lo=50)
    c.pad(vel=0.22)
    c.bass(vel=0.38)

    d = s.section(A)  # theme once more, then back to the intro
    tune(d, th, pluck, "pluck", 0.2, 0.75)
    tune(d, "B5:4 | A5:4 | G5:4 | G5:4 | D6:4 | C6:4 | A5:4 | F#5:4", flute, "flute", 0.2, 0.35)
    d.arp(vel=0.34, lo=50)
    d.bass(vel=0.45)
    d.drums(vel=0.28)
    return s


# ------------------------------------------------------------------ C: Aether Spire
def spire():
    s = Song("capital_c_spire", 66, rt60=3.6)
    A = "Amaj7 | B/A | G#m7 | C#m7 | F#m7 | Dmaj7 | Bm7 | E7sus4"
    A2 = "Amaj7 | B/A | G#m7 | C#m7 | F#m7 | Dmaj7 | Bm7 E | Amaj7"
    th = ("E5:2 G#5:1 C#6:1 | B5:3 F#5:1 | D#5:1.5 F#5:.5 B5:2 | G#5:4 | A5:2 C#6:1 E6:1 | C#6:2 A5:2 | B5:1.5 A5:.5 F#5:2 | A5:2 B5:2")
    th2 = ("E5:2 G#5:1 C#6:1 | B5:3 F#5:1 | D#5:1.5 F#5:.5 B5:2 | E6:4 | C#6:2 A5:1 F#5:1 | A5:2 F#5:2 | D5:1 F#5:1 G#5:1 B5:1 | A5:4")

    intro = s.section("Aadd9 | Dmaj7 | Aadd9 | E7sus4")
    intro.shimmer(1.0)
    intro.pad(vel=0.24, att=2.4)
    tune(intro, "E5:.5 A5:.5 B5:1 E6:2 | F#5:.5 A5:.5 C#6:1 F#6:2 | E5:.5 A5:.5 B5:1 E6:2 | D6:2 B5:2", celesta, "bells", 0.3, 0.55)

    a = s.section(A)
    tune(a, th, celesta, "bells", 0.2, 0.7)
    tune(a, th, piano, "piano", -0.05, 0.4, octave=-1)
    a.arp(pattern=(0, 1, 2, 3, 4, 3, 2, 1), vel=0.3, inst=piano, bus="piano", pan=-0.2, lo=50)
    a.pad(vel=0.26, att=1.8)
    a.bass(vel=0.35)
    a.shimmer(0.7)

    a2 = s.section(A2)
    tune(a2, th2, flute, "flute", 0.15, 0.65)
    a2.arp(pattern=(0, 1, 2, 3, 4, 3, 2, 1), vel=0.34, lo=50)
    a2.pad(vel=0.3, att=1.4)
    a2.bass(vel=0.45)
    a2.sparkle(every=2, vel=0.28)
    a2.shimmer(0.5)

    b = s.section("Dmaj7 | E | C#m7 | F#m7 | Bm7 | C#m7 | Dmaj7 | E7sus4")  # strings rise up the tower
    tune(b, "F#5:2 A5:2 | G#5:2 B5:2 | E5:1.5 G#5:.5 C#6:2 | A5:4 | D5:1 F#5:1 B5:2 | E5:1 G#5:1 C#6:2 | "
            "F#5:1 A5:1 D6:2 | B5:2 A5:2", violins, "vln", 0.2, 0.75)
    b.arp(pattern=(0, 2, 3, 4, 3, 2, 1, 2), vel=0.28, inst=piano, bus="piano", pan=-0.1, lo=50)
    b.pad(vel=0.3, att=1.4)
    b.bass(vel=0.5)
    b.shimmer(0.6)

    a3 = s.section(A2)
    tune(a3, th2, violins, "vln", 0.25, 0.55, octave=-1)
    tune(a3, th2, celesta, "bells", 0.2, 0.55)
    a3.arp(vel=0.3, lo=50)
    a3.pad(vel=0.28, att=1.6)
    a3.bass(vel=0.45)
    a3.sparkle(every=4, vel=0.22, inst=bell)
    a3.shimmer(0.7)

    out = s.section("F#m7 | Dmaj7 | Bm7 | E7sus4")
    tune(out, "C#6:4 | A5:4 | F#5:4 | A5:2 B5:2", piano, "piano", 0.05, 0.45)
    out.pad(vel=0.22, att=1.8)
    out.bass(vel=0.35)
    out.shimmer(0.9)
    return s


PAGE = """<!doctype html><meta charset="utf-8"><title>Aurelion music - pick one</title>
<style>body{background:#161820;color:#eee;font:16px sans-serif;max-width:640px;margin:32px auto;padding:0 16px}
div{background:#22252f;border-radius:10px;padding:16px;margin:16px 0}audio{width:100%%;margin-top:10px}small{color:#9aa}</style>
<h2>เพลงเมืองออเรเลียน - เลือก 1 เพลง</h2>%s
<script>const a=[...document.querySelectorAll('audio')];a.forEach(x=>{x.volume=0.3;x.onplay=()=>a.forEach(y=>y!==x&&y.pause())});</script>
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    cards = []
    for letter, title, note, fn in (
            ("A", "ราชนคร", "สง่า อบอุ่น: ฮอร์น เครื่องสาย ระฆัง", royal),
            ("B", "ตลาดเช้า", "สดใส คึกคัก: เครื่องดีด ฟลุต กลองเบาๆ", market),
            ("C", "หอเอเธอร์", "สงบ มีเวทมนตร์: เซเลสต้า เปียโน เสียงระยิบ", spire)):
        song = fn()
        x = song.render()
        path = os.path.join(OUT, song.name + ".wav")
        bc.write_wav(path, x)
        secs = x.shape[1] / bc.SR
        print(f"{letter} {song.name}: {secs:.1f} s, {song.pos / 4:.0f} bars @ {song.bpm} BPM")
        cards.append(f'<div><b>{letter}. {title}</b><br><small>{note} · {int(secs // 60)}:{int(secs % 60):02d} วนลูป</small>'
                     f'<audio controls loop preload="metadata" src="{song.name}.wav"></audio></div>')
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(PAGE % "".join(cards))


if __name__ == "__main__":
    main()
