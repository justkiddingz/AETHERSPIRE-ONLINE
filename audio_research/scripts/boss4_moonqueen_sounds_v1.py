"""BOSS 4 "MOON QUEEN IDOL" SOUNDS v1 (2026-12-11, straight into the game at the user's request: "ทำเสียงแล้วเอาเข้าเกมส์").
A floating moon-white mask with a crown of ice spikes, a ragged navy veil and two armoured floating claw-hands: ice (cracks, crystal
ticks, glassy shatter), cold air (thin hiss, frost wind), cloth (veil flap), metal-ish claw blades (fast thin swish + scrape).
Noise / foley only (no tones, no instruments). Helpers of the boss 2/3 scripts + the floor 4 monster ice helpers.
Files (one per game event):
  Alert, Death (monster block of SoundClient), Rake (basic claw rake), Stab (basic claw stab),
  RendCharge (1.9 s frost gathers on both claws), Rend (X slash + spikes erupt),
  TalonCharge (2.9 s motes stream up), Talon (claws plunge, spike field erupts),
  SweepCharge (2.1 s frost wind coils), Sweep (half-moon sweep + blast),
  EclipseRise (4.3 s the moon rises and is eclipsed), Eclipse (moonlight rain hits),
  Decree (the seal locks), DecreeBreak (a mover is frozen), DecreeEnd (the seals shatter away),
  Halo (crescents thrown out and back, 2.2 s), HaloCatch (they lock back on the head)
    .venv/Scripts/python.exe scripts/boss4_moonqueen_sounds_v1.py
"""
import os

_here = os.path.dirname(os.path.abspath(__file__))
_q = open(os.path.join(_here, "boss2_queen_sounds_v1.py"), encoding="utf-8").read()
exec(_q.split("# ---------------------------------------------------------------- Alert:")[0])
OUT = os.path.join(OUTPUT, "boss4_moonqueen")
os.makedirs(OUT, exist_ok=True)


def icecrack(seed, dur, n):
    """brittle ice: very short bright noise ticks"""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        d = r.uniform(0.003, 0.012)
        b = bp(r.standard_normal(n_of(d)), 2600, r.uniform(5200, 8500)) * np.exp(-t_axis(d) / (d * 0.3))
        place(x, nrm(b), r.uniform(0, max(0.01, dur - 0.03)), r.uniform(0.3, 1.0))
    return nrm(x)


def shatter(seed, dur=0.6, n=40):
    """glassy ice shatter: a dense burst of bright ticks that thins out + a short crunch"""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        at = (r.uniform(0, 1) ** 2.2) * (dur - 0.03)
        d = r.uniform(0.004, 0.018)
        b = bp(r.standard_normal(n_of(d)), r.uniform(2200, 3600), r.uniform(6000, 9500)) * np.exp(-t_axis(d) / (d * 0.3))
        place(x, nrm(b), at, r.uniform(0.3, 1.0) * (1 - 0.6 * at / dur))
    place(x, gravel(seed + 1, min(0.25, dur), -6, 2600), 0.0, 0.5)
    return nrm(x)


def frost(seed, dur, lo=2600, hi=8000):
    """cold air: a thin icy hiss that swells and fades"""
    t = t_axis(dur)
    x = bp(rng(seed).standard_normal(len(t)), lo, hi) * wobble(seed + 1, dur, 6, 0.4)
    return nrm(x * env_ar(len(t), dur * 0.45, dur * 0.55, 1.4))


def coldwind(seed, dur, f0=300, f1=1800):
    t = t_axis(dur)
    x = moving_bp(rng(seed).standard_normal(len(t)), glide(dur, 0, f0, 0.6, f1, 1, f0 * 1.5), 2.2) * wobble(seed + 1, dur, 5, 0.5)
    return nrm(x * env_ar(len(t), dur * 0.4, dur * 0.6, 1.3))


def veil(seed, dur):
    """the ragged veil: a heavy cloth flap"""
    return nrm(lp(rustle(seed, dur, 35), 3200))


def claw(seed, dur=0.4):
    """the claw blades: a fast thin swish + a metallic-dry scrape tail"""
    x = np.zeros(n_of(dur))
    place(x, F.swish(dur * 0.7, 700, 6000, seed, 0.45, 0.2, 2.2), 0.0, 1.0)
    place(x, F.slice_tex(seed + 1, 0.06), dur * 0.4, 0.7)
    place(x, icecrack(seed + 2, dur * 0.5, 6), dur * 0.45, 0.4)
    return nrm(x)


def spikes(seed, dur, n):
    """ice spikes erupting from the floor: low crunch + rising cracks"""
    x = np.zeros(n_of(dur))
    place(x, thud(seed, 1.3), 0.0, 0.7)
    place(x, gravel(seed + 1, dur * 0.6, -6, 2400), 0.0, 0.6)
    place(x, icecrack(seed + 2, dur, n), 0.02, 0.8)
    return nrm(x)


# ---------------------------------------------------------------- Alert: the mask turns, crown ice ticks, the veil flaps, a cold breath
make2("Alert", 1.3, [(frost(9601, 1.1), 0.0, 0.7), (veil(9602, 0.8), 0.1, 0.6), (icecrack(9603, 0.9, 14), 0.15, 0.6),
                     (coldwind(9604, 1.1, 200, 900), 0.0, 0.4)], -5.5)
# ---------------------------------------------------------------- Rake (basic): fires ~at the rake hit
make2("Rake", 0.7, [(claw(9611, 0.45), 0.0, 1.0), (claw(9612, 0.4), 0.04, 0.6), (icecrack(9613, 0.4, 10), 0.12, 0.5),
                    (frost(9614, 0.5), 0.05, 0.3)], -3.0)
# ---------------------------------------------------------------- Stab (basic, 2nd hit): needles shoot out of the claws
make2("Stab", 0.6, [(F.whoosh(0.3, 9621, 1500, 7000, 0.4, 0.25), 0.0, 0.9), (icecrack(9622, 0.3, 12), 0.05, 0.8),
                    (F.slice_tex(9623, 0.05), 0.08, 0.6)], -3.5)
# ---------------------------------------------------------------- Crescent Rend wind-up (1.9 s): frost gathers on both claws, veil lifts
make2("RendCharge", 1.9, [(F.suck(1.7, 9631, 600, 4500), 0.0, 0.8), (frost(9632, 1.7), 0.1, 0.6), (icecrack(9633, 1.6, 20), 0.2, 0.5),
                          (veil(9634, 0.6), 0.0, 0.4)], -4.5)
# ---------------------------------------------------------------- Crescent Rend: two big claw slashes (X) + ice spikes burst up the arms
make2("Rend", 1.4, [(claw(9641, 0.5), 0.0, 1.0), (claw(9642, 0.5), 0.06, 0.9), (spikes(9643, 1.0, 30), 0.08, 0.9),
                    (shatter(9644, 0.6), 0.85, 0.6)], -2.5)
# ---------------------------------------------------------------- Glacial Talons wind-up (2.9 s): moon motes stream up into the raised claws
make2("TalonCharge", 2.9, [(coldwind(9651, 2.7, 250, 2000), 0.0, 0.7), (frost(9652, 2.6, 3000, 9000), 0.2, 0.6),
                           (icecrack(9653, 2.6, 26), 0.2, 0.4), (veil(9654, 0.8), 0.0, 0.4)], -4.5)
# ---------------------------------------------------------------- Glacial Talons: claws plunge, a spike field rolls out to the edge
make2("Talon", 2.2, [(thud(9661, 2.6), 0.0, 1.0), (rumble(9662, 1.8), 0.0, 0.7), (spikes(9663, 1.6, 50), 0.05, 1.0),
                     (icecrack(9664, 1.4, 40), 0.3, 0.6), (shatter(9665, 0.8, 50), 1.2, 0.6)], -2.5)
# ---------------------------------------------------------------- Moonfall Sweep wind-up (2.1 s): frost wind coils round the right claws
make2("SweepCharge", 2.1, [(coldwind(9671, 1.9, 300, 2400), 0.0, 0.8), (frost(9672, 1.8), 0.2, 0.5), (veil(9673, 0.7), 0.1, 0.4)], -4.5)
# ---------------------------------------------------------------- Moonfall Sweep: the half-moon sweep + the blast of wind that throws you
make2("Sweep", 1.6, [(bigwhoosh(0.9, 9681, 200, 3000, 0.45), 0.0, 1.0), (claw(9682, 0.5), 0.1, 0.7), (coldwind(9683, 1.3, 500, 2600), 0.15, 0.8),
                     (icecrack(9684, 0.8, 16), 0.3, 0.4)], -2.5)
# ---------------------------------------------------------------- Lunar Eclipse (4.3 s): pillars grind up, the moon rises and is eclipsed
make2("EclipseRise", 4.3, [(grind(9691, 1.2, 120, 420), 0.0, 0.7), (icecrack(9692, 1.2, 30), 0.0, 0.6), (rumble(9693, 4.0), 0.2, 0.6),
                           (airy(9694, 4.0, 0, 200, 0.85, 1500, 1, 2800), 0.3, 0.6), (frost(9695, 3.6, 3000, 9000), 0.6, 0.5)], -4.5)
# ---------------------------------------------------------------- Lunar Eclipse: moonlight crashes down over the arena, pillars shatter
make2("Eclipse", 2.4, [(thud(9701, 2.8), 0.0, 1.0), (bigwhoosh(0.8, 9702, 400, 4000, 0.4), 0.0, 0.8), (frost(9703, 1.8, 2000, 9000), 0.05, 0.8),
                       (shatter(9704, 1.0, 70), 0.45, 0.9), (rumble(9705, 1.6), 0.05, 0.5)], -2.5)
# ---------------------------------------------------------------- Frozen Decree: the seal locks under everyone (icy click + a held hiss)
make2("Decree", 1.4, [(F.dark_whoomp(9711, 0.5), 0.0, 0.8), (icecrack(9712, 0.4, 18), 0.0, 0.8), (frost(9713, 1.2, 3000, 9000), 0.1, 0.5)], -4.0)
# ---------------------------------------------------------------- Frozen Decree: someone moved - frozen solid (crunch + cracking ice shell)
make2("DecreeBreak", 1.0, [(thud(9721, 1.4), 0.0, 0.7), (icecrack(9722, 0.8, 40), 0.0, 1.0), (gravel(9723, 0.4, -6, 3000), 0.0, 0.5)], -3.0)
# ---------------------------------------------------------------- Frozen Decree: the window closes, the seals shatter upward
make2("DecreeEnd", 0.9, [(shatter(9731, 0.8, 45), 0.0, 1.0), (frost(9732, 0.6), 0.0, 0.4)], -4.0)
# ---------------------------------------------------------------- Halo Reaping: three spinning crescents fly out and come back (2.2 s)
hl = [(veil(9741, 0.6), 0.0, 0.5), (frost(9742, 2.0, 2500, 8000), 0.1, 0.5)]
for i in range(6):
    hl += [(F.swish(0.45, 600 + 80 * i, 5500, 9750 + i, 0.5, 0.25, 1.8), 0.33 * i, 0.8)]
make2("Halo", 2.2, hl, -3.0)
# ---------------------------------------------------------------- Halo Reaping: the crescents lock back onto the head
make2("HaloCatch", 0.8, [(icecrack(9761, 0.4, 20), 0.0, 0.9), (F.slice_tex(9762, 0.05), 0.0, 0.6), (frost(9763, 0.6), 0.05, 0.4)], -4.5)
# ---------------------------------------------------------------- Death: claws fall, the mask cracks, the crown and veil shatter into ice
make2("Death", 3.0, [(veil(9771, 0.9), 0.0, 0.7), (icecrack(9772, 1.0, 30), 0.2, 0.8), (thud(9773, 2.2), 0.9, 0.9),
                     (shatter(9774, 1.2, 80), 0.95, 1.0), (rumble(9775, 1.6), 0.9, 0.6), (frost(9776, 1.6), 1.2, 0.5)], -3.5)
print("sounds in", OUT)
