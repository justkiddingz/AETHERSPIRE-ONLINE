"""SPEAR (Galewind) SOUNDS v1 - basic 3-thrust combo + 6 attack skills + 2 defense skills, TWO options (A airy / B heavy) each.
Identity (wind green, thrust = one straight line): thin fast air needle, a sharp short wind 'pop' at the point of contact, gale
texture from the wind-gust source, a little leaf rustle. No metal, no notes. B = same moves with more body (low whomp, ground crunch).
Times come from the real moves (SwordMoves keys / Travel + Config HitDelay / HitTimes). Skill files: t=0 at key press.
Basic files: impact at LEAD = 0.20 s, SoundClient starts them at StrikeAt - 0.18 s.
Buff skills (Keen Point, Tailwind, Storm Avatar) use the shared buff sound.
    .venv/Scripts/python.exe scripts/spear_skill_sounds_v1.py
    .venv/Scripts/python.exe scripts/preview.py output/spear_v1 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "spear_v1")
os.makedirs(OUT, exist_ok=True)
RECIPES = []
LEAD = 0.20


def master(x, room=0.16, wet=0.09):
    x = Pedalboard([HighpassFilter(80), LowpassFilter(7000), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def pk(dur, peak, t):
    """start time that puts a swish's loudest point at t"""
    return t - dur * peak


# ------------------------------------------------------------------ layers
def needle(seed, dur=0.16, lo=700, hi=3400, peak=0.88):
    """the spear point cutting air in a straight line: narrow, fast, thin."""
    return F.swish(dur, lo, hi, seed, peak=peak, width=0.17, q=2.4)


def wind_pop(seed, size=1.0):
    """sharp short wind 'pop' where the point lands: tight band burst + a quick zip, soft (no click)."""
    d = 0.1 * size
    t = t_axis(d)
    burst = bp(rng(seed).standard_normal(len(t)), 600, 3200) * np.exp(-t / (0.016 * size))
    return F.nrm(F.nrm(burst) + 0.5 * fit(F.zip_up(seed + 1, 0.05, 700, 2200), d))


def gale(seed, dur, lo=300, hi=1900, peak=0.5, width=0.3):
    """gale texture: the wind-gust source through a moving band, swelling and fading."""
    g = F.S("wind_gust")
    g = fit(g[n_of(0.05):n_of(0.05) + n_of(max(dur, 0.4))], dur)
    t = np.linspace(0, 1, len(g))
    c = lo + (hi - lo) * np.exp(-((t - peak) / width) ** 2)
    x = F.moving_bp(g, c, 1.2) * np.exp(-((t - peak) / width) ** 2) ** 0.8
    return F.nrm(lp(x, 5200))


def leaves(seed, dur=0.5, dens=700):
    """leaf rustle: paper/sand grains, bright and dry, thinning out."""
    return F.nrm(F.grain_burst(seed, dur, 3, 9, dens))


def body(seed, dur=0.35):
    """B only: low, soft weight under a contact (no tonal boom)."""
    return F.dark_whoomp(seed, dur)


def ground(seed, dur=0.3):
    """spear point into earth: low stab + pitched-down sand."""
    s = F.S("sand_pour")
    g = fit(resample_pitch(s[n_of(0.1):n_of(0.1) + n_of(0.6)], -4), dur)
    x = F.nrm(lp(g, 2400) * np.exp(-t_axis(dur) / (dur * 0.35))) * 0.7
    place(x, lp(F.stab(seed, 0.12), 1500), 0.0, 1.0)
    return F.nrm(x)


def bleed(seed, dur=0.8):
    """the cut left on the target: faint wet drip + thin slice ticks, fading."""
    x = F.bubble_pops(seed, dur, -6, (0.8, 1.0)) * np.exp(-t_axis(dur) / (dur * 0.5))
    place(x, F.slice_tex(seed + 1, 0.06) * 0.5, 0.0, 1.0)
    return F.nrm(x)


def render(name, events, total, design, timing, room=0.16, wet=0.09):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), master(x, room, wet))
    RECIPES.append({"id": name, "title": name, "approach": design, "sources": timing,
                    "processing": ["foley layers on the in-game timeline", "HPF 80", "LPF 7k", "shelf -3 dB @3k", "comp 3:1",
                                   "small room", "peak -3 dBFS, limiter"]})
    print("wrote", name)


def thrust(seed, at, heavy, size=1.0, dur=0.16):
    """one thrust ending at `at`: needle air peaking on contact, wind pop, (heavy) body."""
    ev = [(needle(seed, dur), pk(dur, 0.88, at), 0.8 * size),
          (wind_pop(seed + 1, size), at, 0.65 * size)]
    if heavy:
        ev.append((lp(F.stab(seed + 2, 0.1), 1400), at, 0.4 * size))
        ev.append((body(seed + 3, 0.25), at, 0.28 * size))
    return ev


# ================================================================== BASIC COMBO (Strike 0.22 / 0.26 / 0.42, impact at LEAD)
for tag, heavy in (("A", False), ("B", True)):
    kind = "airy clean" if not heavy else "heavier, with body"
    render(f"B1{tag}_Thrust1", thrust(11, LEAD, heavy, 0.9), 0.6,
           f"{tag}: first thrust, a quick air needle and a small wind pop ({kind})", ["0.04-0.20 needle", "0.20 pop (Strike)"], 0.1, 0.05)
    render(f"B2{tag}_Thrust2", thrust(21, LEAD, heavy, 1.0, 0.15) + [(F.swish(0.12, 300, 1200, 29, peak=0.6, width=0.3), 0.0, 0.2)], 0.6,
           f"{tag}: second thrust, a touch quicker with a small cloth swish before it ({kind})", ["0.00 cloth", "0.05-0.20 needle", "0.20 pop"], 0.1, 0.05)
    render(f"B3{tag}_Thrust3", [(F.suck(0.16, 31, 300, 1300), 0.0, 0.25), (gale(32, 0.3, 300, 1700, 0.8, 0.3), 0.0, 0.4)]
           + thrust(33, LEAD, heavy, 1.35, 0.2) + [(leaves(34, 0.4, 600), LEAD + 0.02, 0.3)], 0.8,
           f"{tag}: the finisher - air gathered into the point, a long thrust and a big wind pop with a puff of leaves ({kind})",
           ["0.00-0.16 gather", "0.00-0.20 thrust", "0.20 big pop (Strike)", "0.22 leaves"], 0.12, 0.07)

# ================================================================== SKILLS
# 1 Gale Lunge: keys 0/.04/.16/.28/.46/.70, Travel 30 studs 0.04 -> 0.28 (dash on a wind line), hit 0.28
for tag, heavy in (("A", False), ("B", True)):
    render(f"S1{tag}_GaleLunge", [
        (F.suck(0.1, 101, 300, 1400), 0.0, 0.3),
        (gale(102, 0.3, 300, 2300, 0.8, 0.3), 0.04, 0.8),
        (needle(103, 0.26, 600, 3200, 0.95), pk(0.26, 0.95, 0.28), 0.75),
        *thrust(104, 0.28, heavy, 1.25, 0.12),
        (leaves(105, 0.5, 700), 0.3, 0.3),
        (gale(106, 0.5, 250, 1200, 0.2, 0.4), 0.3, 0.3),
    ], 1.0, "short air pull -> a line of gale as the dash runs 30 studs (0.04-0.28) -> thin needle -> wind pop on contact at 0.28 -> leaves blown past",
        ["0.00 pull", "0.04-0.28 dash (Travel)", "0.28 contact (HitDelay)", "0.30 leaves"])

# 2 Cyclone Sweep: raise 0.25-0.50, spin over the head 0.50-1.10 (3 turns), hits 0.70 / 0.90 / 1.10, radius 11
for tag, heavy in (("A", False), ("B", True)):
    ev = [(F.suck(0.25, 201, 300, 1400), 0.0, 0.25),
          (gale(202, 0.7, 300, 2600, 0.7, 0.3), 0.45, 0.75)]
    for k, at in enumerate((0.70, 0.90, 1.10)):
        ev += [(F.swish(0.22, 400, 2800, 210 + k, peak=0.7, width=0.25), pk(0.22, 0.7, at), 0.55 + 0.1 * k),
               (F.slice_tex(215 + k, 0.06), at - 0.01, 0.35), (wind_pop(220 + k, 1.0 + 0.15 * k), at, 0.45 + 0.1 * k)]
        if heavy:
            ev.append((body(225 + k, 0.25), at, 0.22 + 0.06 * k))
    ev += [(leaves(230, 0.7, 900), 1.1, 0.35), (gale(231, 0.5, 250, 1200, 0.2, 0.4), 1.12, 0.3)]
    render(f"S2{tag}_CycloneSweep", ev, 1.7,
           "air drawn in as the spear lifts -> a rising gale while it whirls over the head -> three cutting passes (0.70 / 0.90 / 1.10), each a bit bigger -> leaves flung out and the wind easing off",
           ["0.00-0.25 lift", "0.45-1.15 whirl gale", "0.70 / 0.90 / 1.10 cut passes (HitTimes)", "1.10 leaves"])

# 3 Pinning Thrust: raise 0.25-0.50, four stabs down 0.50 / 0.68 / 0.86 / 1.08 (last pins, stun 4 s)
for tag, heavy in (("A", False), ("B", True)):
    ev = [(F.suck(0.25, 301, 300, 1300), 0.0, 0.3)]
    for k, at in enumerate((0.50, 0.68, 0.86)):
        ev += thrust(310 + 4 * k, at, heavy, 1.0 + 0.05 * k, 0.12) + [(ground(315 + k, 0.15) * 0.7, at + 0.01, 0.3)]
    ev += [(needle(330, 0.2, 500, 2800, 0.9), pk(0.2, 0.9, 1.08), 0.8), (lp(F.stab(331, 0.14), 1500), 1.08, 0.8),
           (ground(332, 0.4), 1.08, 0.7), (body(333, 0.6), 1.08, 0.6), (wind_pop(334, 1.5), 1.08, 0.6),
           (F.zip_up(335, 0.14, 450, 1400), 1.16, 0.28), (leaves(336, 0.5, 800), 1.12, 0.3)]
    render(f"S3{tag}_PinningThrust", ev, 1.6,
           "spear lifted (air pull) -> three quick stabs down into the target, each with a small earth thud -> the fourth, deepest stab pins it: wind pop + ground crunch + low body -> stun zip",
           ["0.00-0.50 lift", "0.50 / 0.68 / 0.86 stabs", "1.08 pinning stab (HitTime 4)", "1.16 stun zip"])

# 4 Razor Gale: draw back 0-0.50, six jabs 0.58 ... 1.08 every 0.10, spear shadows tear the cone, bleed 8 s
for tag, heavy in (("A", False), ("B", True)):
    ev = [(F.suck(0.5, 401, 250, 1200), 0.0, 0.3)]
    for k in range(6):
        at = 0.58 + 0.10 * k
        ev += [(needle(410 + k, 0.1, 800 + 80 * k, 3400, 0.9), pk(0.1, 0.9, at), 0.7),
               (wind_pop(420 + k, 0.8 + 0.05 * k), at, 0.5 + 0.03 * k),
               (F.slice_tex(430 + k, 0.05), at, 0.3)]
        if heavy:
            ev.append((body(440 + k, 0.2), at, 0.16))
    ev += [(gale(450, 0.7, 400, 2800, 0.5, 0.3), 0.58, 0.55), (leaves(451, 0.6, 800), 1.08, 0.3), (bleed(452, 0.8), 1.2, 0.35)]
    render(f"S4{tag}_RazorGale", ev, 2.0,
           "long air draw -> six rapid jabs every 0.10 s, each a needle + small pop, a gale of spear shadows tearing through the cone under them -> leaves -> faint bleed drip",
           ["0.00-0.50 draw", "0.58-1.08 six jabs (HitTimes)", "0.58-1.28 shadow gale", "1.20 bleed"])

# 5 Rending Flurry: coil 0-0.50, five stabs 0.50 / 0.62 / 0.74 / 0.86 / 0.98, heavy finisher 1.22, bleed 10 s
for tag, heavy in (("A", False), ("B", True)):
    ev = [(F.suck(0.45, 501, 250, 1300), 0.02, 0.3)]
    for k, at in enumerate((0.50, 0.62, 0.74, 0.86, 0.98)):
        ev += thrust(510 + 4 * k, at, heavy, 0.85, 0.11) + [(F.slice_tex(530 + k, 0.05), at, 0.3)]
    ev += [(F.suck(0.18, 540, 300, 1500), 1.02, 0.3),
           (needle(541, 0.22, 500, 3000, 0.92), pk(0.22, 0.92, 1.22), 0.9),
           (lp(F.stab(542, 0.14), 1500), 1.22, 0.8), (body(543, 0.6), 1.22, 0.65), (wind_pop(544, 1.6), 1.22, 0.65),
           (F.slice_tex(545, 0.08), 1.22, 0.4), (ground(546, 0.3), 1.23, 0.4),
           (leaves(547, 0.6, 900), 1.24, 0.3), (bleed(548, 1.0), 1.35, 0.4)]
    render(f"S5{tag}_RendingFlurry", ev, 2.2,
           "coil -> five quick stabs into one spot, each a needle + small pop with slice ticks -> a held breath -> the heavy finisher: long needle, big pop, low body, ground crunch, leaves -> bleed drip",
           ["0.00-0.50 coil", "0.50-0.98 five stabs (HitTimes)", "1.02 breath", "1.22 finisher (HitTime 6)", "1.35 bleed"])

# 6 Skyfall: coil 0-0.30, leap 0.30-0.90 (Travel 30 studs), slam at 0.90 (r11, stun 5 s)
for tag, heavy in (("A", False), ("B", True)):
    render(f"S6{tag}_Skyfall", [
        (F.suck(0.3, 601, 200, 1000), 0.0, 0.3),
        (ground(602, 0.2) * 0.8, 0.30, 0.4),
        (gale(603, 0.55, 250, 2300, 0.5, 0.3), 0.32, 0.8),
        (F.suck(0.2, 604, 400, 1900), 0.6, 0.25),
        (needle(605, 0.3, 500, 3200, 0.97), pk(0.3, 0.97, 0.9), 0.8),
        (lp(F.stab(606, 0.14), 1400), 0.9, 0.9), (ground(607, 0.5), 0.9, 0.8),
        (body(608, 0.8), 0.9, 0.85 if heavy else 0.6), (wind_pop(609, 1.7), 0.9, 0.6),
        (F.nrm(F.grain_burst(610, 0.9, -3, 3, 1100)) * 0.8, 0.92, 0.5),
        (gale(611, 0.8, 200, 1000, 0.3, 0.4), 0.95, 0.4),
        (F.zip_up(612, 0.14, 450, 1400), 1.0, 0.3),
    ], 1.9, "crouch -> a long rising gale as it leaps 0.30-0.90 -> a pulled-air hang -> falling needle -> the spear drives into the ground at 0.90: stab, crunch, " +
        ("deep body" if heavy else "soft body") + ", dust ring and a wind burst -> stun zip",
        ["0.00-0.30 coil", "0.30-0.90 leap (Travel)", "0.60-0.90 fall", "0.90 impact (HitDelay)", "1.00 stun zip"])

# 7 Wind Vault (defense): push 0.20-0.35, Travel 15 studs 0.35-0.60 in a held direction, +40% dodge
for tag, heavy in (("A", False), ("B", True)):
    render(f"D1{tag}_WindVault", [
        (F.suck(0.18, 701, 250, 1100), 0.0, 0.3),
        (ground(702, 0.15) * 0.7, 0.20, 0.4),
        (gale(703, 0.5, 300, 2000, 0.45, 0.3), 0.30, 0.8),
        (needle(704, 0.2, 500, 2400, 0.8), pk(0.2, 0.8, 0.5), 0.35),
        (leaves(705, 0.5, 800), 0.35, 0.3),
        (ground(706, 0.2) * (0.8 if heavy else 0.55), 0.62, 0.4),
    ], 1.0, "crouch -> a push off the spear and a gust that carries the vault 0.35-0.60 -> leaves in its wake -> soft landing scuff",
        ["0.00-0.20 crouch", "0.20 push-off", "0.35-0.60 vault", "0.62 landing"])

# 8 Gale Wall (defense): coil 0.30, spin 0.35-1.05 (wall of wind), +80% dodge
for tag, heavy in (("A", False), ("B", True)):
    ev = [(F.suck(0.3, 801, 250, 1200), 0.0, 0.3),
          (gale(802, 0.8, 300, 2600, 0.5, 0.3), 0.30, 0.85),
          (leaves(803, 0.9, 900), 0.4, 0.35)]
    for k, at in enumerate((0.5, 0.7, 0.9)):
        ev.append((F.swish(0.2, 400, 2200, 810 + k, peak=0.5, width=0.3), pk(0.2, 0.5, at), 0.4))
    if heavy:
        ev.append((body(820, 0.9), 0.35, 0.3))
    ev.append((gale(821, 0.5, 250, 1000, 0.2, 0.4), 1.05, 0.3))
    render(f"D2{tag}_GaleWall", ev, 1.7,
           "air pulled in -> the spear spins faster and a wall of gale builds around you (0.35-1.05) with leaves whirling and three passes of the shaft -> the wind settles",
           ["0.00-0.30 coil", "0.35-1.05 spin wall", "1.05 settle"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print(len(RECIPES), "sounds ->", OUT)
