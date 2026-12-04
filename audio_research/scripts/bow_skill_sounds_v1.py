"""BOW SKILL SOUNDS v1 - ONE skill at a time (user rule). Round 1 = S1 Somersault Volley only.
Bow identity: string 'thup' (soft damped string + fingers/cloth, no pitched note), thin arrow whistle through air, light air
whooshes for the archer's body. Same master chain as the dagger set. t = 0 at key press, shots at Config HitTimes.
    .venv/Scripts/python.exe scripts/bow_skill_sounds_v1.py
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, lp, n_of, place, rng, resample_pitch, save, t_axis

OUT = os.path.join(OUTPUT, "bow_skills_v1")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def master(x):
    x = Pedalboard([HighpassFilter(80), LowpassFilter(7000), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=0.18, wet_level=0.1, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def string_release(seed, size=1.0):
    """bowstring let go: a soft damped 'thup' - low noise body + a very short damped rattle of the string against cloth.
    No pitched tone. size > 1 = heavier draw (lower, longer)."""
    d = 0.14 * size
    t = t_axis(d)
    r = rng(seed)
    body = bp(r.standard_normal(len(t)), 180, 900 / size ** 0.5) * np.exp(-t / (0.022 * size))
    rattle = bp(r.standard_normal(len(t)), 900, 2600) * np.exp(-t / 0.012) * (0.5 + 0.5 * np.sin(2 * np.pi * 70 * t))
    c = F.S("cloth_swish")[n_of(0.3):n_of(0.42)]
    cl = fit(resample_pitch(c, -4), d) * np.exp(-t / 0.02)
    return F.nrm(F.nrm(body) + 0.45 * F.nrm(rattle) + 0.3 * F.nrm(cl))


def arrow_whistle(seed, dur=0.22, f0=2600, f1=1500):
    """arrow cutting air away from the archer: thin narrow band noise gliding down (Doppler-ish), fast fade."""
    t = np.linspace(0, 1, n_of(dur))
    x = F.moving_bp(rng(seed).standard_normal(len(t)), f0 + (f1 - f0) * t, 5) * env_ar(len(t), 0.01, dur - 0.01, 1.6)
    return F.nrm(lp(x, 4800))


def skill(slot, sid, title, total, events, design, timing):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    name = f"B{len(RECIPES) + 1:02d}_{slot}_{sid}"
    save(os.path.join(OUT, name + ".wav"), master(x))
    RECIPES.append({"id": name, "title": f"{slot} {title}", "approach": design, "sources": timing,
                    "processing": ["foley layers on the in-game timeline", "HPF 80", "LPF 7k", "shelf -3 dB @3k", "comp 3:1",
                                   "small room 10 %", "peak -3 dBFS, limiter"]})
    print("wrote", name)


# S1 Somersault Volley: sprint in (to ~0.3), back-flip, 3 arrows at 0.38 / 0.44 / 0.50 (3rd biggest), land ~0.75
skill("S1", "SomersaultVolley", "Somersault Volley", 1.0, [
    (F.whoosh(0.34, 301, 300, 1500, peak=0.65, width=0.3), 0.0, 0.7),
    (F.swish(0.3, 500, 2600, 302, peak=0.45, width=0.25), 0.28, 0.55),
    (string_release(303, 0.9), 0.38, 0.8), (arrow_whistle(304, 0.2), 0.385, 0.5),
    (string_release(305, 1.0), 0.44, 0.85), (arrow_whistle(306, 0.2, 2700, 1500), 0.445, 0.55),
    (string_release(307, 1.35), 0.50, 1.0), (arrow_whistle(308, 0.28, 2400, 1200), 0.505, 0.7),
    (F.smoke_puff(309, 0.3) * 0.5, 0.74, 0.3),
    (F.grain_burst(310, 0.25, -6, -10, 500), 0.76, 0.18),
], "sprint whoosh -> cloth flip swish -> THREE string 'thup' + thin arrow whistles, third one heavier -> soft boot landing",
    ["0.00 sprint whoosh", "0.28 flip swish (cloth/air)", "0.38 / 0.44 / 0.50 string release + arrow whistle (= HitTimes)",
     "0.74 landing scuff"])


def draw_creak(seed, dur=0.5, rise=True):
    """v2 (user: v1 sounded like a fart = low wobbly rumble): NO low body. Fine dry wood-fibre ticks that speed up and rise
    as the limbs bend + a thin cloth/string rub, everything high-passed above 600 Hz, quiet and short-grained."""
    r = rng(seed)
    n = n_of(dur)
    x = np.zeros(n)
    c = F.S("wood_creak")
    t = 0.0
    while t < dur - 0.03:
        u = t / dur
        L = int(r.uniform(0.012, 0.03) * SR)
        st = int(r.uniform(0, len(c) - L - 1))
        g = F.hp(c[st:st + L], 700) * np.hanning(L)
        g = resample_pitch(g, 2 + 5 * u) if len(g) > 8 else g
        place(x, F.nrm(g) * (0.3 + 0.7 * u) * r.uniform(0.5, 1), t, 1.0)
        t += r.uniform(0.02, 0.06) * (1 - 0.6 * u)
    rub = F.moving_bp(r.standard_normal(n), 1200 + 1200 * np.linspace(0, 1, n), 3) * env_ar(n, dur * 0.8, dur * 0.2, 1.5) * 0.25
    return F.nrm(lp(F.hp(F.nrm(x) + rub, 600), 4500))


def rain_patter(seed, dur=3.0, dens=18):
    """arrows falling on the ground/water: sparse thin ticks (fibre + soft thunk) and tiny water ripple pops, level fades out."""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for _ in range(int(dens * dur)):
        at = r.uniform(0, dur - 0.1)
        tick = F.stab(int(r.integers(0, 10 ** 6)), 0.05) * r.uniform(0.3, 0.9)
        place(x, lp(tick, 3500), at, (1 - at / dur) ** 0.6 * 0.5)
        if r.random() < 0.45:
            place(x, F.bubble_pops(int(r.integers(0, 10 ** 6)), 0.12, 2, (1.4, 2.0)) * 0.5, at + 0.02, (1 - at / dur) * 0.3)
    return F.nrm(x)


# A1 Arrow Rain: sink + draw, ONE arrow to the sky at 0.50-0.6, bursts above target, rains 4.5 s (0.5 s waves)
skill("A1", "ArrowRain", "Arrow Rain", 4.2, [
    (draw_creak(401, 0.45), 0.05, 0.5),
    (F.swish(0.3, 400, 1800, 402, peak=0.5, width=0.3), 0.15, 0.4),
    (string_release(403, 1.3), 0.52, 1.0),
    (arrow_whistle(404, 0.55, 3000, 1000), 0.53, 0.55),
    (F.suck(0.25, 405, 600, 2500), 0.75, 0.35),
    (F.smoke_puff(406, 0.5) * 0.5, 1.05, 0.4),
    (F.grain_burst(407, 0.6, 2, -4, 900), 1.05, 0.4),
    (rain_patter(408, 3.0), 1.15, 0.85),
], "draw -> one heavy string 'thup' skyward + long fading whistle -> soft burst up in the sky -> arrows pattering down with tiny water pops, thinning out",
    ["0.05 draw creak", "0.52 release (HitDelay 0.6 = strike)", "1.05 burst above the circle", "1.15-4.15 arrow patter, one wave per 0.5 s, fading"])

# D1 Evasive Roll: crouch, low backward roll, push-off 0.14, land ~0.55, iframes 1.5 s - light
skill("D1", "EvasiveRoll", "Evasive Roll", 0.8, [
    (F.swish(0.18, 300, 1500, 411, peak=0.4, width=0.3), 0.0, 0.4),
    (F.whoosh(0.4, 412, 250, 1300, peak=0.45, width=0.3), 0.14, 0.65),
    (F.grain_burst(413, 0.3, -6, -9, 500), 0.16, 0.2),
    (F.swish(0.2, 400, 1700, 414, peak=0.5, width=0.3), 0.3, 0.45),
    (F.smoke_puff(415, 0.3) * 0.4, 0.5, 0.35),
], "cloth crouch -> low tumble whoosh with a ground scuff -> soft landing puff (light, nothing sharp)",
    ["0.00 crouch cloth", "0.14 push-off + roll whoosh (HitDelay)", "0.30 body turn swish", "0.50 landing puff"])

# S2 Pinning Shot: 5 rapid arrows 0.30..0.62, vines burst and bind, stun
skill("S2", "PinningShot", "Pinning Shot", 1.4, [
    (draw_creak(421, 0.25), 0.05, 0.4),
    *[(string_release(422 + k, 0.8), at, 0.7 + 0.05 * k) for k, at in enumerate((0.30, 0.38, 0.46, 0.54, 0.62))],
    *[(arrow_whistle(430 + k, 0.14, 2600, 1700), at + 0.005, 0.4) for k, at in enumerate((0.30, 0.38, 0.46, 0.54, 0.62))],
    *[(F.stab(440 + k, 0.06), at + 0.12, 0.35) for k, at in enumerate((0.30, 0.38, 0.46, 0.54, 0.62))],
    (draw_creak(445, 0.5) * 0.8, 0.78, 0.55),
    (F.grain_burst(446, 0.5, 0, 6, 700), 0.8, 0.35),
    (F.zip_up(447, 0.14, 500, 1500), 0.85, 0.3),
], "five quick light 'thup' + whistles, each ends in a soft stake 'chuk' -> vines creaking and rustling up the legs -> small stun zip",
    ["0.30-0.62 five releases (= HitTimes)", "0.42-0.74 stake thuds", "0.78 vines creak + leaf rustle", "0.85 stun zip"])

# A2 Barbed Volley: 3 sweeps, 7 arrows each, shots at 0.30/0.64/0.98 with 0.04 gap
bar = []
for sw, t0 in enumerate((0.30, 0.64, 0.98)):
    bar.append((F.swish(0.3, 500, 2200, 450 + sw, peak=0.5, width=0.3), t0 - 0.05, 0.4))
    for k in range(7):
        at = t0 + 0.04 * k
        bar.append((string_release(460 + sw * 10 + k, 0.7), at, 0.5 + 0.03 * k))
        bar.append((arrow_whistle(500 + sw * 10 + k, 0.12, 2800 - 100 * k, 1700), at + 0.005, 0.25))
skill("A2", "BarbedVolley", "Barbed Volley", 1.7, [
    (F.suck(0.2, 449, 300, 1200), 0.0, 0.3), *bar,
    (F.stab(551, 0.08), 0.60, 0.4), (F.stab(552, 0.08), 0.94, 0.4), (F.stab(553, 0.08), 1.28, 0.45),
    (F.bubble_pops(554, 0.4, -6, (0.8, 1.0)), 1.35, 0.2),
], "3 sweeps of 7 rapid arrows = a ripple of tiny 'thup-thup-thup' with a swish between, soft hits on each volley, faint drip tail for the bleed",
    ["0.30 / 0.64 / 0.98 start of each sweep (ShotTimes), 7 arrows 0.04 s apart", "0.60 / 0.94 / 1.28 volley impacts (HitTimes + flight)", "1.35 bleed drip"])

# D2 Mirage Step: dash to the target's flank, leaves a mirage - airy
skill("D2", "MirageStep", "Mirage Step", 0.9, [
    (F.suck(0.14, 561, 300, 1400), 0.0, 0.4),
    (F.whoosh(0.4, 562, 300, 1700, peak=0.4, width=0.28), 0.12, 0.7),
    (F.grain_burst(563, 0.6, 2, -6, 800), 0.14, 0.3),
    (F.zip_up(564, 0.2, 400, 1200)[::-1], 0.2, 0.25),
    (F.smoke_puff(565, 0.4) * 0.4, 0.5, 0.3),
], "a quick air pull and side-dash whoosh, a veil of fine grains left behind where the mirage stands (airy, no hit)",
    ["0.00 air pull", "0.12 side-dash whoosh (HitDelay 0.14)", "0.14 mirage grains falling", "0.50 settle"])

# S3 Serrated Arrow: deepest draw, hold, heavy release 0.52, arrow stays stuck, bleed
skill("S3", "SerratedArrow", "Serrated Arrow", 1.5, [
    (draw_creak(571, 0.5), 0.0, 0.65),
    (F.suck(0.45, 572, 300, 1400), 0.05, 0.25),
    (string_release(573, 1.7), 0.52, 1.0),
    (arrow_whistle(574, 0.3, 2000, 900), 0.53, 0.65),
    (F.stab(575, 0.12), 0.74, 0.7), (F.slice_tex(576), 0.74, 0.4),
    (F.dark_whoomp(577, 0.3), 0.74, 0.25),
    (F.slice_tex(578, 0.07), 0.95, 0.2),
    (F.bubble_pops(579, 0.5, -8, (0.8, 1.0)), 1.0, 0.2),
], "slow heavy draw creak + breath of air -> ONE big deep 'thup' -> thick arrow whistle -> meaty 'chuk' with saw-tooth rasp, the stuck arrow twitches, low drip",
    ["0.00-0.50 deep draw", "0.52 release (HitDelay)", "0.74 impact + rasp", "0.95 stuck-arrow jerk", "1.00 bleed drip"])

# A3 Shockwave Arrow: lean back, aim up, hold, lob at 0.50, flight 0.45, ground spear + ring at ~0.95
skill("A3", "ShockwaveArrow", "Shockwave Arrow", 2.0, [
    (draw_creak(581, 0.45), 0.0, 0.6),
    (F.suck(0.4, 582, 300, 1300), 0.08, 0.25),
    (string_release(583, 1.6), 0.50, 1.0),
    (arrow_whistle(584, 0.45, 1800, 1100), 0.51, 0.55),
    (F.stab(585, 0.14), 0.95, 0.8),
    (F.dark_whoomp(586, 0.7), 0.95, 0.7),
    (F.grain_burst(587, 0.7, 0, -6, 1400), 0.97, 0.5),
    (F.whoosh(0.7, 588, 200, 900, peak=0.3, width=0.35), 0.98, 0.35),
    (F.zip_up(589, 0.14, 500, 1500), 1.05, 0.3),
], "deep draw upward -> heavy lob 'thup' + long arcing whistle -> arrow spears the ground: dull stab + low whoomp + dust ring spreading + small stun zip",
    ["0.00-0.45 draw", "0.50 release (HitDelay)", "0.95 landing (HitDelay + FlightTime 0.45)", "0.98 ring spreads (~1 s)", "1.05 stun zip"])

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
