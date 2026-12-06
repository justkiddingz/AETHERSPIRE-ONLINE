"""SWORD & SHIELD (Dawnguard) SOUNDS v1 - skills + basic combo, TWO options (A / B) for every one, user picks (2026-12-05).
Identity: heavy, grounded, warm. Shield = dull leather / wood slap + low body (no metal, no clang), sword = broad air cuts,
holy light = a soft airy glow of rising grains (no bell / chime / notes), burn = faded ember crackle. Same master chain as the
dagger / bow sets. Skill files: t = 0 at key press, impact exactly on Config HitDelay. Basic-attack files: impact at LEAD = 0.20 s
(SoundClient starts them at StrikeAt - 0.18 s, like the bow v2 set).
Buff skills (Bulwark Stance, Steadfast Oath, Second Wind) use the shared buff sound, so they get no file here.
    .venv/Scripts/python.exe scripts/sws_skill_sounds_v1.py
    .venv/Scripts/python.exe scripts/preview.py output/sws_v1 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "sws_v1")
os.makedirs(OUT, exist_ok=True)
RECIPES = []
LEAD = 0.20


def master(x, room=0.18, wet=0.10):
    x = Pedalboard([HighpassFilter(80), LowpassFilter(7000), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


# ------------------------------------------------------------------ layers (all warm, organic)
def shield_slap(seed, size=1.0):
    """the shield meeting something: dull leather / wood slap = low noise body + a flat mid smack + a soft 'chuk'. size>1 heavier."""
    d = 0.28 * size
    t = t_axis(d)
    r = rng(seed)
    body = lp(r.standard_normal(len(t)), 650) * np.exp(-t / (0.055 * size))
    smack = bp(r.standard_normal(len(t)), 350, 1900) * np.exp(-t / 0.016)
    x = F.nrm(body) + 0.55 * F.nrm(smack)
    place(x, F.stab(seed + 1, 0.09) * 0.45, 0.0, 1.0)
    return F.nrm(x)


def ground_crunch(seed, dur=0.3):
    """boots / shield on stone and dust: low stab + a pour of sand grains pitched down."""
    s = F.S("sand_pour")
    g = fit(resample_pitch(s[n_of(0.1):n_of(0.1) + n_of(0.6)], -5), dur)
    g = lp(g, 2200) * np.exp(-t_axis(dur) / (dur * 0.35))
    x = F.nrm(g) * 0.7
    place(x, lp(F.stab(seed, 0.12), 1300), 0.0, 1.0)
    return F.nrm(x)


def holy_glow(seed, dur, rise=6, swell=0.6):
    """soft holy light: airy grains rising in pitch + a gentle pulled-air swell. No pitched tone."""
    s = F.suck(dur * 0.85, seed + 1, 350, 2300)
    y = np.zeros(n_of(dur))
    place(y, s, 0.0, 0.5)
    x = F.nrm(F.grain_burst(seed, dur, 0, rise, 900)) * 0.8 + y
    return F.nrm(lp(x, 4500) * env_ar(len(x), dur * swell, dur * (1 - swell), 1.5))


def ember_crackle(seed, dur):
    """burn left on the target / ground: faded ember crackle that thins out."""
    x = lp(F.sizzle(seed, dur), 3600) * np.exp(-t_axis(dur) / (dur * 0.45))
    return F.nrm(x)


def cloth_up(seed, dur=0.3, lo=300, hi=1700):
    """arm and cloak lifting: soft air swell."""
    return F.swish(dur, lo, hi, seed, peak=0.7, width=0.3)


def footfalls(seed, start, n, gap, g0=0.4):
    """soft boots in a run: n dull little thuds."""
    out = []
    for k in range(n):
        out.append((lp(F.stab(seed + k, 0.07), 1100), start + k * gap, g0 + 0.04 * k))
    return out


def pk(dur, peak, t):
    """start time that puts a swish's loudest point (peak = fraction of its length) exactly at time t"""
    return t - dur * peak


def render(path_name, events, total, design, timing, room=0.18, wet=0.10):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, path_name + ".wav"), master(x, room, wet))
    RECIPES.append({"id": path_name, "title": path_name, "approach": design, "sources": timing,
                    "processing": ["foley layers on the in-game timeline", "HPF 80", "LPF 7k", "shelf -3 dB @3k", "comp 3:1",
                                   "small room", "peak -3 dBFS, limiter"]})
    print("wrote", path_name)


# ================================================================== BASIC COMBO (impact = Strike at LEAD; real keys: slash1 0/.17/.24/.30, slash2 0/.18/.26/.32, bash 0/.22/.34/.40)
# the swing itself is only ~0.13-0.18 s long (wind-up key -> strike), so the cut swish is short and peaks ON the contact
render("B1A_Slash1_Clean", [
    (F.swish(0.18, 350, 2300, 11, peak=0.85, width=0.2), pk(0.18, 0.85, LEAD), 0.8),
    (F.slice_tex(12, 0.05), LEAD - 0.01, 0.35),
    (F.stab(13, 0.08), LEAD, 0.4),
], 0.6, "A: one broad blade cut, soft thin cut texture and a light 'chuk' at contact (cleanest)",
    ["0.04-0.20 cut swish (peak = Strike)", "0.20 contact"], 0.12, 0.06)
render("B1B_Slash1_Heavy", [
    (cloth_up(14, 0.1, 250, 1100), 0.0, 0.3),
    (F.swish(0.22, 250, 1900, 15, peak=0.85, width=0.22), pk(0.22, 0.85, LEAD), 0.9),
    (F.slice_tex(16, 0.05), LEAD - 0.01, 0.3),
    (lp(F.stab(17, 0.1), 1500), LEAD, 0.6),
    (shield_slap(18, 0.5), LEAD + 0.005, 0.2),
], 0.6, "B: a short cloak pull then a lower, heavier cut with a dull body under the contact (more weight)",
    ["0.00 cloth pull", "0.01-0.20 heavy cut", "0.20 contact + soft body"], 0.12, 0.06)
render("B2A_Slash2_Clean", [
    (F.swish(0.17, 450, 2600, 21, peak=0.85, width=0.2), pk(0.17, 0.85, LEAD), 0.75),
    (F.slice_tex(22, 0.05), LEAD - 0.01, 0.35),
    (F.stab(23, 0.08), LEAD, 0.38),
], 0.6, "A: the return cut - a touch higher and quicker than hit 1 so the two cuts alternate",
    ["0.05-0.20 cut swish", "0.20 contact"], 0.12, 0.06)
render("B2B_Slash2_Heavy", [
    (F.swish(0.21, 300, 2100, 24, peak=0.85, width=0.22), pk(0.21, 0.85, LEAD), 0.85),
    (cloth_up(25, 0.1, 400, 1300), LEAD - 0.12, 0.25),
    (F.slice_tex(26, 0.05), LEAD - 0.01, 0.3),
    (lp(F.stab(27, 0.1), 1700), LEAD, 0.55),
    (shield_slap(28, 0.5), LEAD + 0.005, 0.18),
], 0.6, "B: the return cut with a cloak flutter and a dull body under the hit",
    ["0.02-0.20 cut", "0.08 cloak flutter", "0.20 contact + soft body"], 0.12, 0.06)
render("B3A_Bash_Smack", [
    (cloth_up(30, 0.1, 250, 1000), 0.0, 0.25),
    (F.whoosh(0.15, 31, 200, 1100, peak=0.9, width=0.25), pk(0.15, 0.9, LEAD), 0.55),
    (shield_slap(32, 1.0), LEAD, 1.0),
    (F.dark_whoomp(33, 0.3), LEAD, 0.35),
], 0.7, "A: the shield smash = short push whoosh (bash key 0.22 -> 0.40) then a leather / wood slap with a low body (the finisher, biggest of the three)",
    ["0.00 cloth lean", "0.06-0.20 push whoosh", "0.20 shield slap + low body (Strike)"], 0.14, 0.08)
render("B3B_Bash_Crunch", [
    (cloth_up(34, 0.1, 250, 1000), 0.0, 0.25),
    (F.whoosh(0.17, 35, 180, 1000, peak=0.9, width=0.25), pk(0.17, 0.9, LEAD), 0.5),
    (shield_slap(36, 1.15), LEAD, 1.0),
    (ground_crunch(37, 0.3), LEAD + 0.01, 0.4),
    (F.zip_up(38, 0.1, 400, 1200), LEAD + 0.08, 0.18),
], 0.8, "B: the same smash with a boot-scuff / dust crunch under it and a tiny stun zip (heavier, grounded)",
    ["0.00 cloth lean", "0.04-0.20 push whoosh", "0.20 slap", "0.21 dust crunch", "0.28 stun zip"], 0.14, 0.08)

# ================================================================== SKILLS (times from the real moves: SwordMoves Keys / Travel / Lift + Config HitDelay)
# 1 Shield Charge. keys 0/.14 lean/.24/.32/.40 STRIKE/.58/.80; travel: 30 studs straight from 0.04 to 0.40 (steady rush), stops at the target
for tag, extra in (("A_Rush", []), ("B_Stomp", footfalls(110, 0.07, 5, 0.062, 0.35))):
    render(f"S1{tag}_ShieldCharge", [
        (F.suck(0.12, 101, 250, 1200), 0.0, 0.3),
        (F.whoosh(0.4, 102, 200, 1500, peak=0.8, width=0.3), 0.04, 0.75),
        (shield_slap(103, 1.2), 0.4, 1.0), (F.dark_whoomp(104, 0.45), 0.4, 0.5),
        (ground_crunch(105, 0.35), 0.41, 0.45),
        (F.smoke_puff(106, 0.4) * 0.5, 0.45, 0.25),
    ] + extra, 1.0, "lean-in air pull -> steady low rush whoosh behind the raised shield (30 studs in 0.36 s)" +
        (" with soft boot thuds" if extra else "") + " -> shield slam: slap + low body + dust crunch",
        ["0.00-0.14 lean in", "0.04-0.40 rush (Travel)", "0.40 slam (Strike = HitDelay)", "0.41 dust"])

# 2 Radiant Smite. keys 0/.22 arm up/.40 top of the lift/.50 STRIKE/.70 hold/1.0; the downward cut is only 0.10 s
for tag, up in (("A_Airy", holy_glow(201, 0.4, 6, 0.9)), ("B_Warm", holy_glow(202, 0.4, 3, 0.8) * 0.8)):
    render(f"S2{tag}_RadiantSmite", [
        (cloth_up(203, 0.4, 300, 1700), 0.0, 0.55),
        (up, 0.02, 0.5),
        (F.swish(0.14, 450, 2400, 204, peak=0.9, width=0.2), pk(0.14, 0.9, 0.5), 0.85),
        (F.stab(205, 0.1), 0.5, 0.6), (F.dark_whoomp(206, 0.4), 0.5, 0.5),
        (holy_glow(207, 0.5, 8, 0.15), 0.5, 0.55),
        (ember_crackle(208, 1.2), 0.56, 0.45),
    ], 1.9, "slow arm and cloak lift (0-0.40) with a soft glow gathering -> a quick 0.10 s downward cut -> light burst + low body at 0.50 -> ember crackle for the burn",
        ["0.00-0.40 lift + glow gathers", "0.40-0.50 downward cut (peak at Strike)", "0.50 impact (HitDelay) + light burst", "0.56-1.8 ember crackle (burn)"])

# 3 Shield Bash. keys 0/.30 wind-up peak/.50 push/.60 STRIKE/.90/1.2
for tag, tail in (("A_Smash", []), ("B_Double", [(shield_slap(307, 0.6), 0.66, 0.35), (lp(F.stab(308, 0.08), 1500), 0.7, 0.2)])):
    render(f"S3{tag}_ShieldBash", [
        (cloth_up(301, 0.3, 250, 1300), 0.0, 0.55),
        (F.suck(0.3, 302, 200, 1000), 0.2, 0.25),
        (F.whoosh(0.13, 303, 200, 1100, peak=0.9, width=0.25), pk(0.13, 0.9, 0.6), 0.6),
        (shield_slap(304, 1.5), 0.6, 1.0), (F.dark_whoomp(305, 0.6), 0.6, 0.7),
        (ground_crunch(306, 0.3), 0.61, 0.3),
        (F.zip_up(309, 0.14, 450, 1400), 0.68, 0.28),
    ] + tail, 1.3, "wind-up cloth pull to 0.30 and a held breath of air -> a short 0.12 s push whoosh -> HEAVY shield smash (slap + deep body) -> stun zip" +
        (", the smash rings out with a second dull rattle" if tail else ""),
        ["0.00-0.30 wind-up", "0.30-0.50 held lean", "0.48-0.60 push", "0.60 smash (Strike)", "0.68 stun zip"])

# 4 Sanctified Cleave. keys 0/.30 coil/.60 STRIKE (mid spin)/.78 spin ends/.95/1.2 - one long spin, the hit lands halfway round
for tag, ring in (("A_Spin", holy_glow(401, 0.7, 5, 0.25)), ("B_Ring", F.nrm(F.grain_burst(402, 0.8, 2, 8, 1100)) * 0.9)):
    render(f"S4{tag}_SanctifiedCleave", [
        (F.suck(0.3, 403, 250, 1500), 0.0, 0.3),
        (F.swish(0.5, 300, 2600, 404, peak=0.6, width=0.22), 0.30, 0.95),
        (F.swish(0.26, 300, 1800, 405, peak=0.3, width=0.3), 0.62, 0.4),
        (F.slice_tex(406, 0.07), 0.6, 0.4), (F.stab(407, 0.09), 0.6, 0.4),
        (ring, 0.6, 0.55),
        (ground_crunch(408, 0.25) * 0.5, 0.8, 0.25),
    ], 1.5, "air pull while the blade is coiled (0-0.30) -> ONE long sweeping spin (0.30-0.78) that is loudest when it hits at 0.60, easing off after -> thin cut texture and a ring of light" +
        (" shimmering outward" if tag.startswith("A") else " scattering as fine grains") + " -> soft boot scuff as the spin stops",
        ["0.00-0.30 coil + air pull", "0.30-0.78 spin sweep (peak 0.60 = HitDelay)", "0.60 hit + light ring", "0.80 stop scuff"])

# 5 Consecration. keys 0/.28 raise/.55 sword high, plunge starts/.70 STRIKE into the ground/1.05 hold/1.22/1.4
for tag, fan in (("A_Fan", holy_glow(501, 1.0, 7, 0.3)), ("B_Dust", F.nrm(F.grain_burst(502, 1.0, 0, 6, 700)) * 0.9)):
    render(f"S5{tag}_Consecration", [
        (cloth_up(503, 0.55, 250, 1400), 0.0, 0.5),
        (F.suck(0.3, 504, 250, 1300), 0.25, 0.3),
        (F.swish(0.15, 300, 1700, 505, peak=0.9, width=0.22), pk(0.15, 0.9, 0.7), 0.6),
        (lp(F.stab(506, 0.14), 1500), 0.7, 0.9), (ground_crunch(507, 0.35), 0.7, 0.7),
        (F.dark_whoomp(508, 0.5), 0.7, 0.5),
        (F.whoosh(0.7, 509, 200, 1100, peak=0.4, width=0.35), 0.74, 0.5),
        (fan, 0.72, 0.6),
        (ember_crackle(510, 1.6), 0.85, 0.5),
    ], 2.6, "slow raise (0-0.55) -> the sword drops 0.15 s and is driven into the ground: dull stab + stone crunch + low body at 0.70 -> the fan of light spreads out (whoosh + glow)" +
        (" -> ember crackle for the burn" ),
        ["0.00-0.55 raise", "0.55-0.70 plunge swish", "0.70 into the ground (HitDelay)", "0.72-1.7 fan spreads", "0.85-2.4 ember crackle"])

# 6 Bastion Slam. keys 0/.30 coil/.55/.70/.80 STRIKE/1.15/1.35/1.6; Lift: stays on the ground to 0.30, rises .45 (1.8) -> apex .62 (3.6) -> .72 (3.0) -> lands .80
for tag, dust in (("A_Crash", F.nrm(F.grain_burst(601, 0.8, -2, 4, 1200)) * 0.8), ("B_Quake", F.nrm(F.grain_burst(602, 1.1, -5, 2, 1000)) * 0.9)):
    render(f"S6{tag}_BastionSlam", [
        (cloth_up(603, 0.3, 250, 1200), 0.0, 0.4),
        (F.suck(0.28, 611, 200, 900), 0.02, 0.25),
        (ground_crunch(612, 0.2) * 0.8, 0.30, 0.4),
        (F.whoosh(0.3, 604, 200, 1300, peak=0.45, width=0.3), 0.31, 0.7),
        (F.suck(0.2, 605, 300, 1700), 0.55, 0.25),
        (F.whoosh(0.18, 613, 300, 1500, peak=0.95, width=0.3), pk(0.18, 0.95, 0.8), 0.55),
        (shield_slap(606, 1.7), 0.8, 1.0), (F.dark_whoomp(607, 0.8), 0.8, 0.85),
        (ground_crunch(608, 0.5), 0.8, 0.75),
        (dust, 0.82, 0.55),
        (F.whoosh(0.8, 609, 150, 800, peak=0.3, width=0.4), 0.85, 0.35),
        (F.zip_up(610, 0.14, 450, 1400), 0.9, 0.3),
    ], 1.8, "crouch and coil on the spot (0-0.30, no travel) -> take-off push + rising whoosh (0.30-0.55) -> a pulled-air hang at the apex (0.62) -> falling whoosh -> shield CRASHES down at 0.80: heaviest slap + deep body + stone crunch + " +
        ("dust bursting out" if tag.startswith("A") else "a longer rolling dust shockwave") + " -> stun zip",
        ["0.00-0.30 coil", "0.30-0.55 take-off", "0.55-0.72 apex hang", "0.62-0.80 fall", "0.80 crash (HitDelay)", "0.82-1.4 dust ring", "0.90 stun zip"])

# 7 Hold the Line (defense). keys 0/.14 shield up/.25 STRIKE plant/.38/.50
for tag, wall in (("A_Glow", holy_glow(701, 0.9, 4, 0.55)), ("B_Stone", F.nrm(F.grain_burst(702, 0.9, -3, 3, 800)) * 0.8)):
    render(f"D1{tag}_HoldTheLine", [
        (cloth_up(703, 0.14, 250, 1200), 0.0, 0.4),
        (F.swish(0.11, 250, 1100, 708, peak=0.9, width=0.3), pk(0.11, 0.9, 0.25), 0.4),
        (shield_slap(704, 1.0), 0.25, 0.9), (ground_crunch(705, 0.3), 0.25, 0.55),
        (F.dark_whoomp(706, 0.7), 0.27, 0.5),
        (wall, 0.3, 0.55),
        (F.zip_up(707, 0.2, 350, 1000), 0.4, 0.15),
    ], 1.4, "cloak drop and shield raised (0-0.14) -> shield planted hard into the ground at 0.25 (slap + crunch + low body) -> a wall of " +
        ("soft light rising around you" if tag.startswith("A") else "dust and grit settling into a solid wall"),
        ["0.00-0.14 shield up", "0.25 plant (HitDelay)", "0.30-1.2 wall rises"])

# 8 Guarded Retreat (defense). keys 0/.12 push-off/.25 STRIKE shield up (mid air)/.34/.50; Travel back 7.5 studs 0.12-0.36, lift peak .28, lands .36
for tag, up in (("A_Light", holy_glow(801, 0.4, 5, 0.4) * 0.8), ("B_Scuff", F.nrm(F.grain_burst(802, 0.3, 0, 4, 900)) * 0.7)):
    render(f"D2{tag}_GuardedRetreat", [
        (cloth_up(803, 0.12, 250, 1300), 0.0, 0.4),
        (ground_crunch(807, 0.12) * 0.7, 0.12, 0.35),
        (F.whoosh(0.26, 804, 220, 1400, peak=0.4, width=0.3), 0.11, 0.6),
        (shield_slap(805, 0.7), 0.25, 0.6),
        (up, 0.27, 0.45),
        (ground_crunch(806, 0.25) * 0.8, 0.36, 0.5),
    ], 0.9, "crouch (0-0.12) -> push-off scuff and a quick hop-back whoosh (0.12-0.36) -> the shield swung up with a dull slap at 0.25 while in the air -> a small " +
        ("flash of light" if tag.startswith("A") else "scatter of grit") + " -> soft landing scuff at 0.36",
        ["0.00-0.12 crouch", "0.12-0.36 hop back", "0.25 shield up (HitDelay)", "0.36 landing"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print(len(RECIPES), "sounds ->", OUT)
