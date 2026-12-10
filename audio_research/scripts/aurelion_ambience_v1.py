"""AURELION (capital) CROWD AMBIENCE v1 (2026-12-09). 5 looping city backgrounds for the user to LISTEN to and pick (nothing in game yet).
Rules (docs/audio/SOUND_WORKFLOW.md): noise / foley only - the 'voices' are noise through moving throat bands (no oscillators, no words),
steps = stone taps + grit, water = bubbles + hiss, warm (LPF ~5.5 kHz). Each file loops seamlessly (tail cross-faded into the head).
    .venv/Scripts/python.exe scripts/aurelion_ambience_v1.py   then   scripts/preview.py output/aurelion_ambience_v1 --open
"""
import os

_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "f1_monster_sounds_v1.py"), encoding="utf-8").read()
exec(_src.split("# ---------------------------------------------------------------- Slime")[0])
OUT = os.path.join(OUTPUT, "aurelion_ambience_v1")
LOOP = 24.0
XF = 2.0  # cross-fade length for the loop point


# ---------------------------------------------------------------- layers
def syllable(r, seed, female, dur):
    f1 = r.uniform(380, 820) * (1.18 if female else 1.0)
    f2 = f1 * r.uniform(0.8, 1.35)
    x = voice(seed, dur, glide(dur, 0, f1, 0.5, f2, 1, f1 * r.uniform(0.8, 1.1)), -8 if not female else -3,
              rasp=r.uniform(20, 38), rough=0.3, q=1.7, breath=0.55, attack=0.25)
    return lp(x, 3200)


def speaker(seed, total, female, activity=0.55):
    """one person talking: phrases of 3-9 syllables with pauses, never the same twice"""
    r = rng(seed)
    x = np.zeros(n_of(total))
    t = r.uniform(0, 1.5)
    k = 0
    while t < total - 0.3:
        if r.random() < activity:
            for _ in range(r.integers(3, 10)):
                d = r.uniform(0.09, 0.22)
                place(x, syllable(r, seed * 100 + k, female, d), t, r.uniform(0.45, 1.0))
                t += d + r.uniform(0.0, 0.07)
                k += 1
            t += r.uniform(0.25, 1.6)
        else:
            t += r.uniform(0.8, 2.4)
    return x


def babble(seed, total, n, far=0.5, activity=0.55):
    """n people talking; 'far' darkens it (0 near ... 1 far)"""
    x = np.zeros(n_of(total))
    for i in range(n):
        s = speaker(seed + i, total, i % 2 == 1, activity)
        place(x, s, 0.0, rng(seed + 500 + i).uniform(0.4, 1.0))
    x = lp(x, 5200 - 3000 * far)
    return nrm(x)


def steps(seed, total, per_min, cut=2600):
    """pairs of footfalls on stone, walkers passing: short clusters of taps with grit"""
    r = rng(seed)
    x = np.zeros(n_of(total))
    for _ in range(int(per_min * total / 60) + 1):
        t0 = r.uniform(0, total - 4)
        gap = r.uniform(0.38, 0.55)
        amp = r.uniform(0.3, 0.9)
        for j in range(r.integers(3, 9)):
            d = 0.09
            tt = t_axis(d)
            tap = nrm(bp(r.standard_normal(len(tt)), 300, cut) * np.exp(-tt / 0.018)) + 0.5 * nrm(lp(r.standard_normal(len(tt)), 160) * np.exp(-tt / 0.03))
            place(x, nrm(tap), t0 + j * gap + r.uniform(-0.03, 0.03), amp * r.uniform(0.7, 1.0) * (1 - 0.06 * j))
    return nrm(x)


def cloth(seed, total, n):
    r = rng(seed)
    x = np.zeros(n_of(total))
    for _ in range(n):
        place(x, rustle(int(r.integers(1, 10**6)), r.uniform(0.3, 0.8), 40), r.uniform(0, total - 1), r.uniform(0.3, 0.8))
    return nrm(x)


def woodknocks(seed, total, n):
    """carts / crates / doors a little way off"""
    r = rng(seed)
    x = np.zeros(n_of(total))
    for _ in range(n):
        t0 = r.uniform(0, total - 2)
        for j in range(r.integers(1, 4)):
            place(x, knock(int(r.integers(1, 10**6)), r.uniform(0.9, 1.6)), t0 + j * r.uniform(0.18, 0.4), r.uniform(0.4, 1.0))
        if r.random() < 0.5:
            place(x, grind(int(r.integers(1, 10**6)), r.uniform(0.4, 0.9), 140, 380), t0, 0.3)
    return nrm(x)


def laughs(seed, total, n):
    """happy huffs: 3-5 quick breathy bursts, pitch rising then falling (noise through moving bands)"""
    r = rng(seed)
    x = np.zeros(n_of(total))
    for _ in range(n):
        t0 = r.uniform(0, total - 2)
        base = r.uniform(500, 900)
        for j in range(r.integers(3, 6)):
            d = 0.11
            v = voice(int(r.integers(1, 10**6)), d, glide(d, 0, base * 1.2, 1, base), -4, rasp=10, rough=0.2, q=1.6, breath=0.8, attack=0.2)
            place(x, lp(v, 4200), t0 + j * 0.15, (1 - 0.12 * j) * r.uniform(0.7, 1.0))
    return nrm(x)


def fountain(seed, total, level=1.0):
    """water splashing into a basin: bubbles + a steady soft hiss, slowly breathing"""
    t = t_axis(total)
    hiss = bp(rng(seed).standard_normal(len(t)), 1800, 6200) * (0.55 + 0.45 * wobble(seed + 1, total, 3.0, 0.2))
    bub = F.bubble_pops(seed + 2, total, -3, (0.9, 1.5))
    low = lp(rng(seed + 3).standard_normal(len(t)), 700) * 0.5
    return nrm(nrm(hiss) + 0.6 * nrm(bub[: len(t)] if len(bub) >= len(t) else np.pad(bub, (0, len(t) - len(bub)))) + 0.4 * nrm(low)) * level


def breeze(seed, total, level=1.0):
    t = t_axis(total)
    x = moving_bp(rng(seed).standard_normal(len(t)), 300 + 500 * wobble(seed + 1, total, 0.25, 0.1), 1.3) * (0.35 + 0.65 * wobble(seed + 2, total, 0.3, 0.0))
    return nrm(lp(x, 2200)) * level


# ---------------------------------------------------------------- build + loop + master
def finish(key, mix, peak_db=-12.0):
    n_loop = n_of(LOOP)
    x = master(mix, peak_db, cut=5500, wet=0.14)
    body, tail = x[:n_loop].copy(), x[n_loop:n_loop + n_of(XF)]
    fade = np.linspace(0, 1, len(tail))
    body[: len(tail)] = body[: len(tail)] * fade + tail * (1 - fade)  # loop point: end flows into start
    save(os.path.join(OUT, key + ".wav"), body)


def layers(*parts):
    """(signal, gain) pairs -> one mix long enough for the loop + cross-fade tail"""
    total = LOOP + XF + 0.2
    mix = np.zeros(n_of(total))
    for sig, g in parts:
        place(mix, sig(total), 0.0, g) if callable(sig) else place(mix, sig, 0.0, g)
    return mix


os.makedirs(OUT, exist_ok=True)
RECIPES = []


def add(key, title, approach, *parts):
    finish(key, layers(*parts))
    RECIPES.append({"id": key, "title": title, "approach": approach, "sources": [], "processing": []})
    print("made", key)


add("AUR_1_plaza_murmur", "ลานเมืองเบาๆ", "คนคุยไกลๆ ประมาณ 10 คน + ลมแผ่ว + เสียงฝีเท้าบนหินห่างๆ — เงียบสุด ฟังเป็นฉากหลังจริงๆ",
    (lambda T: babble(10, T, 10, 0.55), 1.0), (lambda T: breeze(11, T), 0.18), (lambda T: steps(12, T, 7), 0.22))

add("AUR_2_market_busy", "ตลาดคึกคัก", "คนคุยใกล้ขึ้น 18 คน + ฝีเท้าถี่ + เสื้อผ้าเสียดสี + เสียงลังไม้/เกวียนไกลๆ + เสียงหัวเราะนานๆ ที",
    (lambda T: babble(20, T, 18, 0.3, 0.65), 1.0), (lambda T: steps(21, T, 16), 0.35), (lambda T: cloth(22, T, 14), 0.22),
    (lambda T: woodknocks(23, T, 6), 0.3), (lambda T: laughs(24, T, 3), 0.25))

add("AUR_3_fountain_plaza", "ลานน้ำพุ", "คนคุยปานกลาง 12 คน + น้ำพุไหลกระทบอ่างต่อเนื่อง + ฝีเท้าเบาๆ — เหมาะกับจุดกลางเมือง",
    (lambda T: babble(30, T, 12, 0.45), 0.9), (lambda T: fountain(31, T), 0.55), (lambda T: steps(32, T, 9), 0.2), (lambda T: breeze(33, T), 0.1))

add("AUR_4_festival_crowd", "เมืองหลวงคึกคักสุด", "ฝูงชนหนาแน่น 28 คน + หัวเราะ + ฝีเท้าถี่ + เสื้อผ้า — เสียงอื้ออึงตลอด เหมือนวันเทศกาล",
    (lambda T: babble(40, T, 28, 0.2, 0.75), 1.0), (lambda T: laughs(41, T, 7), 0.35), (lambda T: steps(42, T, 26), 0.4),
    (lambda T: cloth(43, T, 22), 0.25), (lambda T: woodknocks(44, T, 5), 0.2))

add("AUR_5_evening_quiet", "ค่ำเงียบสงบ", "คนคุยน้อย 6 คน เสียงต่ำอุ่น + ลมเย็น + น้ำพุไกลๆ + ฝีเท้านานๆ ที — เมืองตอนค่ำ",
    (lambda T: babble(50, T, 6, 0.65, 0.4), 0.85), (lambda T: breeze(51, T), 0.3), (lambda T: fountain(52, T), 0.25), (lambda T: steps(53, T, 4), 0.2))

import json
json.dump(RECIPES, open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done", OUT)
