"""STAFF (Mage, arcane / frost cyan) SOUNDS v1 - basic orb combo + 6 attack skills + 2 defense skills, TWO options (A airy / B heavy).
Identity: arcane = a soft airy shimmer of rising grains and pulled air (no bell, no synth note); frost = fine dry ice ticks,
cold wind, a glassy crack that stays below 6 kHz; impacts = crack + shatter grains, B adds a low body. No metal, no melodic tone.
Times from the real moves (SwordMoves keys, Config HitDelay). Skill files: t = 0 at key press, the spell is released / lands at
HitDelay; projectiles land a little later (client flight 0.14-0.4 s, here ~0.2 s). Basic files: release at LEAD = 0.20 s,
SoundClient starts them at StrikeAt - 0.18 s. Buff skills use the shared buff sound.
    .venv/Scripts/python.exe scripts/staff_skill_sounds_v1.py
    .venv/Scripts/python.exe scripts/preview.py output/staff_v1 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, hp, lp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "staff_v1")
os.makedirs(OUT, exist_ok=True)
RECIPES = []
LEAD = 0.20


def master(x, room=0.2, wet=0.12):
    x = Pedalboard([HighpassFilter(80), LowpassFilter(7000), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def pk(dur, peak, t):
    return t - dur * peak


# ------------------------------------------------------------------ layers
def shimmer(seed, dur, rise=7, swell=0.7, dens=900):
    """arcane gathering / glow: bright airy grains rising in pitch + a pulled-air swell. No tone."""
    g = F.nrm(F.grain_burst(seed, dur, 1, rise, dens))
    y = np.zeros(n_of(dur))
    place(y, F.suck(dur * 0.9, seed + 1, 500, 3200), 0.0, 0.45)
    x = g * 0.8 + y
    return F.nrm(lp(x, 5500) * env_ar(len(x), dur * swell, dur * (1 - swell), 1.4))


def frost_ticks(seed, dur, dens=18, decay=0.5):
    """fine dry ice ticks (frost forming / biting): sparse fibre ticks, high but capped, thinning out."""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for _ in range(int(dens * dur)):
        at = r.uniform(0, dur - 0.05)
        place(x, F.slice_tex(int(r.integers(0, 10 ** 6)), 0.04) * r.uniform(0.3, 1), at, np.exp(-at / (dur * decay)))
    return F.nrm(lp(x, 5200))


def ice_crack(seed, size=1.0):
    """a glassy crack: short band burst + a quick fibre tick, low shelf removed."""
    d = 0.12 * size
    t = t_axis(d)
    burst = bp(rng(seed).standard_normal(len(t)), 900, 4200) * np.exp(-t / (0.02 * size))
    tick = fit(F.slice_tex(seed + 1, 0.05), d)
    return F.nrm(F.nrm(burst) + 0.6 * F.nrm(tick))


def shatter(seed, dur=0.5, dens=1500):
    """ice breaking into shards: bright grains falling in pitch + a few crack ticks."""
    x = F.nrm(F.grain_burst(seed, dur, 8, 1, dens)) * 0.8
    for k in range(4):
        place(x, ice_crack(seed + 10 + k, 0.5) * 0.5, k * dur * 0.12, 1.0)
    return F.nrm(x)


def cold_wind(seed, dur, lo=300, hi=2200, peak=0.5, width=0.3):
    g = F.S("wind_gust")
    g = fit(g[n_of(0.05):n_of(0.05) + n_of(max(dur, 0.4))], dur)
    t = np.linspace(0, 1, len(g))
    env = np.exp(-((t - peak) / width) ** 2)
    return F.nrm(lp(F.moving_bp(g, lo + (hi - lo) * env, 1.2) * env ** 0.8, 5000))


def orb_fly(seed, dur=0.25, f0=2400, f1=900):
    """orb / needle flying away: soft band noise gliding down (Doppler), fast fade."""
    t = np.linspace(0, 1, n_of(dur))
    x = F.moving_bp(rng(seed).standard_normal(len(t)), f0 + (f1 - f0) * t, 3) * env_ar(len(t), 0.02, dur - 0.02, 1.5)
    return F.nrm(lp(x, 4800))


def body(seed, dur=0.5):
    return F.dark_whoomp(seed, dur)


def render(name, events, total, design, timing, room=0.2, wet=0.12):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), master(x, room, wet))
    RECIPES.append({"id": name, "title": name, "approach": design, "sources": timing,
                    "processing": ["foley layers on the in-game timeline", "HPF 80", "LPF 7k", "shelf -3 dB @3k", "comp 3:1",
                                   "small room", "peak -3 dBFS, limiter"]})
    print("wrote", name)


# ================================================================== BASIC COMBO (orb light / curve / big; release at LEAD, lands ~0.2 s later)
for tag, heavy in (("A", False), ("B", True)):
    kind = "airy" if not heavy else "heavier, with body"
    render(f"B1{tag}_OrbLight", [
        (shimmer(11, 0.2, 5, 0.9, 700), 0.0, 0.5),
        (orb_fly(12, 0.22, 2400, 1100), LEAD, 0.6),
        (ice_crack(13, 0.6), LEAD + 0.2, 0.4), (shatter(14, 0.25, 900), LEAD + 0.2, 0.3),
    ] + ([(body(15, 0.25), LEAD + 0.2, 0.3)] if heavy else []), 0.8,
        f"{tag}: a small orb - a short airy gather, a thin fly-away and a tiny ice crack on contact ({kind})",
        ["0.00-0.20 gather", "0.20 release (Strike)", "0.40 impact"], 0.14, 0.08)
    render(f"B2{tag}_OrbCurve", [
        (shimmer(21, 0.2, 6, 0.9, 700), 0.0, 0.5),
        (orb_fly(22, 0.28, 2000, 1500), LEAD, 0.6),
        (F.swish(0.2, 600, 2200, 23, peak=0.5, width=0.3), LEAD + 0.04, 0.2),
        (ice_crack(24, 0.6), LEAD + 0.24, 0.4), (shatter(25, 0.25, 900), LEAD + 0.24, 0.3),
    ] + ([(body(26, 0.25), LEAD + 0.24, 0.3)] if heavy else []), 0.85,
        f"{tag}: the curving orb - the same gather, a longer arcing fly-away with a small side swish, tiny ice crack ({kind})",
        ["0.00-0.20 gather", "0.20 release", "0.44 impact"], 0.14, 0.08)
    render(f"B3{tag}_OrbBig", [
        (F.suck(0.3, 31, 400, 2600), 0.0, 0.35),
        (shimmer(32, 0.36, 8, 0.9, 1100), 0.0, 0.65),
        (orb_fly(33, 0.3, 2200, 800), LEAD + 0.1, 0.75),
        (ice_crack(34, 1.3), LEAD + 0.4, 0.75), (shatter(35, 0.5, 1400), LEAD + 0.4, 0.5),
        (body(36, 0.5), LEAD + 0.4, 0.5 if heavy else 0.3),
    ], 1.1,
        f"{tag}: the big orb (finisher) - a longer pulled-air swell with the shimmer building, release, a heavier fly-away, bigger crack and shards ({kind})",
        ["0.00-0.30 swell + shimmer", "0.20 release (3rd cast strikes 0.44 in game)", "0.60 impact"], 0.16, 0.1)

# ================================================================== SKILLS
# 1 Aether Orb: keys 0/.14 gather/.30 release (HitDelay)/.50/.85; orb swells 0.1 s then flies ~0.2 s
for tag, heavy in (("A", False), ("B", True)):
    render(f"S1{tag}_AetherOrb", [
        (F.suck(0.28, 101, 300, 2400), 0.0, 0.35),
        (shimmer(102, 0.34, 8, 0.9, 1200), 0.0, 0.7),
        (orb_fly(103, 0.3, 2400, 800), 0.34, 0.75),
        (ice_crack(104, 1.3), 0.58, 0.75), (shatter(105, 0.6, 1600), 0.58, 0.55),
        (body(106, 0.6), 0.58, 0.65 if heavy else 0.4),
        (shimmer(107, 0.5, 3, 0.2, 600), 0.6, 0.3),
    ], 1.4, "air pulled in and a shimmer gathers over the staff (0-0.30) -> release -> the big orb flies away -> crack + a crown of shards on landing, shimmer fading",
        ["0.00-0.30 gather", "0.30 release (HitDelay)", "0.58 impact", "0.60 shimmer fades"])

# 2 Rime Needle: keys 0/.12/.24 throw (HitDelay)/.38/.70; frostbite 6 s
for tag, heavy in (("A", False), ("B", True)):
    render(f"S2{tag}_RimeNeedle", [
        (frost_ticks(201, 0.24, 30, 0.8), 0.0, 0.35),
        (F.suck(0.2, 202, 600, 3000), 0.04, 0.25),
        (orb_fly(203, 0.2, 3400, 1600), 0.24, 0.7),
        (ice_crack(204, 0.9), 0.42, 0.7), (F.stab(205, 0.08), 0.42, 0.3),
        (frost_ticks(206, 1.2, 26, 0.5), 0.45, 0.5),
    ] + ([(body(207, 0.3), 0.42, 0.3)] if heavy else []), 1.8,
        "frost ticks collect on the staff -> a thin needle thrown away -> a sharp crack where it lands -> frostbite ticks creeping over the target and fading",
        ["0.00-0.24 frost gathers", "0.24 throw (HitDelay)", "0.42 hit", "0.45-1.6 frostbite ticks"])

# 3 Ice Shackle: keys 0/.16/.28 (HitDelay)/.55/.85; stun 4 s
for tag, heavy in (("A", False), ("B", True)):
    render(f"S3{tag}_IceShackle", [
        (shimmer(301, 0.28, 5, 0.9, 700), 0.0, 0.45),
        (frost_ticks(302, 0.5, 40, 0.9), 0.24, 0.6),
        (F.suck(0.2, 303, 400, 2400), 0.12, 0.3),
        (ice_crack(304, 1.2), 0.28, 0.8), (ice_crack(305, 0.9), 0.38, 0.6), (ice_crack(306, 1.0), 0.48, 0.6),
        (F.zip_up(307, 0.14, 450, 1400), 0.55, 0.3),
        (shatter(308, 0.3, 700), 0.52, 0.25),
    ] + ([(body(309, 0.5), 0.3, 0.45)] if heavy else []), 1.2,
        "a cold shimmer gathers -> the shackle grips: three cracks of ice closing round the target, ticks of frost climbing -> freeze snap and a stun zip",
        ["0.00-0.28 gather", "0.28 grip (HitDelay)", "0.38 / 0.48 cracks", "0.55 stun zip"])

# 4 Arcane Comet: keys 0/.15/.30 (HitDelay = lands)/.55/.95; r15
for tag, heavy in (("A", False), ("B", True)):
    render(f"S4{tag}_ArcaneComet", [
        (shimmer(401, 0.18, 5, 0.9, 700), 0.0, 0.45),
        (orb_fly(402, 0.2, 3000, 800)[::-1] * 0.0 + F.swish(0.2, 500, 3200, 403, peak=0.95, width=0.25), pk(0.2, 0.95, 0.3), 0.7),
        (lp(F.stab(404, 0.16), 1500), 0.3, 0.9), (ice_crack(405, 1.4), 0.3, 0.6),
        (body(406, 0.9), 0.3, 0.85 if heavy else 0.55),
        (F.nrm(F.grain_burst(407, 0.9, -2, 5, 1300)) * 0.8, 0.32, 0.55),
        (shatter(408, 0.6, 1400), 0.32, 0.4),
        (cold_wind(409, 0.8, 200, 1100, 0.3, 0.4), 0.35, 0.3),
        (shimmer(410, 0.6, 3, 0.2, 500), 0.4, 0.3),
    ], 1.5, "a quick shimmer marks the spot -> the comet's falling whistle lands at 0.30: crash + crack + deep body + grit and shards flying out -> a wash of cold wind and fading shimmer",
        ["0.00-0.15 mark", "0.10-0.30 comet falls", "0.30 crash (HitDelay)", "0.32-1.0 debris, wind"])

# 5 Blizzard: keys 0/.16/.30/.44/.62 (HitDelay)/.85/1.20; storm lingers
for tag, heavy in (("A", False), ("B", True)):
    render(f"S5{tag}_Blizzard", [
        (F.suck(0.4, 501, 300, 2000), 0.1, 0.3),
        (shimmer(502, 0.5, 5, 0.9, 800), 0.1, 0.5),
        (cold_wind(503, 2.4, 250, 2600, 0.35, 0.4), 0.3, 0.9),
        (F.nrm(F.grain_burst(504, 2.0, 2, 8, 1600)) * 0.7, 0.62, 0.45),
        (frost_ticks(505, 2.0, 32, 0.6), 0.62, 0.55),
        (ice_crack(506, 1.2), 0.62, 0.6),
        (body(507, 0.9), 0.62, 0.5 if heavy else 0.3),
    ], 2.9, "air drawn up and a shimmer gathers (0.10-0.60) -> the storm breaks at 0.62: a long howling cold wind, driven snow grains and frost ticks, a crack at the start -> thinning out",
        ["0.10-0.60 gather", "0.30-2.7 storm wind", "0.62 breaks (HitDelay)", "0.62-2.6 snow + frost ticks"], 0.24, 0.14)

# 6 Glacial Slam: keys 0/.18 warp/.40 slam (HitDelay)/.80/1.15; r15, stun 3.5 s
for tag, heavy in (("A", False), ("B", True)):
    render(f"S6{tag}_GlacialSlam", [
        (F.suck(0.18, 601, 300, 2800), 0.0, 0.4),
        (F.zip_up(602, 0.12, 700, 2600), 0.14, 0.3),
        (shimmer(603, 0.25, 6, 0.5, 900), 0.12, 0.5),
        (F.swish(0.14, 400, 2200, 604, peak=0.9, width=0.25), pk(0.14, 0.9, 0.4), 0.6),
        (lp(F.stab(605, 0.14), 1500), 0.4, 0.9), (ice_crack(606, 1.5), 0.4, 0.8),
        (body(607, 0.9), 0.4, 0.9 if heavy else 0.6),
        (F.whoosh(0.8, 608, 200, 1700, peak=0.3, width=0.35), 0.42, 0.55),
        (shatter(609, 0.7, 1500), 0.44, 0.45),
        (frost_ticks(610, 0.8, 30, 0.5), 0.5, 0.4),
        (F.zip_up(611, 0.14, 450, 1400), 0.6, 0.3),
    ], 1.4, "air pulled in and a warp zip to the target (0-0.18) -> the staff slams at 0.40: stab + crack + deep body -> the ice wave rushes out (whoosh, shards, frost ticks) -> stun zip",
        ["0.00-0.18 warp", "0.40 slam (HitDelay)", "0.42-1.2 wave spreads", "0.60 stun zip"])

# 7 Frost Barrier (defense): keys 0/.16/.34 (HitDelay) raise/.60/.95; shield 8 s
for tag, heavy in (("A", False), ("B", True)):
    render(f"D1{tag}_FrostBarrier", [
        (shimmer(701, 0.34, 5, 0.9, 700), 0.0, 0.45),
        (frost_ticks(702, 0.6, 45, 0.9), 0.14, 0.6),
        (ice_crack(703, 1.2), 0.34, 0.7), (ice_crack(704, 0.9), 0.44, 0.5),
        (body(705, 0.8), 0.34, 0.7 if heavy else 0.4),
        (shimmer(706, 0.5, 3, 0.2, 500), 0.38, 0.35),
        (cold_wind(707, 0.5, 250, 1200, 0.3, 0.4), 0.4, 0.25),
    ], 1.1, "frost ticks climb as a shimmer builds -> the barrier snaps up at 0.34 with cracks and a low body -> a soft shimmer settles round you",
        ["0.00-0.34 frost builds", "0.34 barrier up (HitDelay)", "0.38 settle"])

# 8 Blink Away (defense): keys 0/.12/.25 (HitDelay) blink/.45/.75
for tag, heavy in (("A", False), ("B", True)):
    render(f"D2{tag}_BlinkAway", [
        (F.suck(0.25, 801, 300, 3000), 0.0, 0.45),
        (shimmer(802, 0.2, 6, 0.8, 800), 0.05, 0.4),
        (F.zip_up(803, 0.1, 800, 2800), 0.22, 0.35),
        (F.swish(0.12, 500, 2400, 804, peak=0.5, width=0.3), 0.2, 0.4),
        (shimmer(805, 0.5, 3, 0.2, 700), 0.26, 0.45),
        (frost_ticks(806, 0.5, 24, 0.5), 0.28, 0.35),
        (ice_crack(807, 0.6), 0.27, 0.3),
    ] + ([(body(808, 0.3), 0.25, 0.3)] if heavy else []), 0.9,
        "air pulled in -> a quick vanish zip and a thin streak -> the blink at 0.25 and a shimmer settling at the new spot with a few frost ticks",
        ["0.00-0.25 gather", "0.22 vanish zip", "0.25 blink (HitDelay)", "0.26-0.7 shimmer settles"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print(len(RECIPES), "sounds ->", OUT)
