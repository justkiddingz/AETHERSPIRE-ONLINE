"""AURELION (capital) COZY FANTASY TOWN AMBIENCE v4 (user's pasted brief) (2026-12-09). 5 looping city backgrounds for the user to LISTEN to and pick (nothing in game yet).
Rules (docs/audio/SOUND_WORKFLOW.md): noise / foley only - the 'voices' are noise through moving throat bands (no oscillators, no words),
steps = stone taps + grit, water = bubbles + hiss, warm (LPF ~5.5 kHz). Each file loops seamlessly (tail cross-faded into the head).
    .venv/Scripts/python.exe scripts/aurelion_ambience_v4.py   then   scripts/preview.py output/aurelion_ambience_v4 --open
"""
import os

_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "f1_monster_sounds_v1.py"), encoding="utf-8").read()
exec(_src.split("# ---------------------------------------------------------------- Slime")[0])
OUT = os.path.join(OUTPUT, "aurelion_ambience_v4")
LOOP = 24.0
XF = 2.0  # cross-fade length for the loop point


# ---------------------------------------------------------------- layers
VOWELS = [(730, 1090, 2440), (530, 1840, 2480), (270, 2290, 3010), (570, 840, 2410), (300, 870, 2240), (660, 1720, 2410)]  # a e i o u + eh


def syllable(r, seed, female, dur):
    """a VOICED syllable (user rejected the noise-only crowd 2026-12-09): irregular glottal pulses (jittered pitch, no steady note)
    through vowel formants + a soft consonant puff in front. Many of these at once = walla, never one clean voice."""
    from scipy import signal as sg
    n = n_of(dur)
    f0 = r.uniform(175, 255) if female else r.uniform(88, 135)
    ctr = f0 * (1 + r.uniform(-0.18, 0.18) * np.sin(np.linspace(0, np.pi * r.uniform(0.6, 1.3), n)))
    ctr = ctr * (1 + 0.02 * np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 8), r.standard_normal(8)))
    ph = np.cumsum(ctr) / SR
    pulses = np.diff(np.floor(ph), prepend=0) > 0
    src = lp(pulses.astype(float) * 1.0, 1400) + 0.25 * lp(r.standard_normal(n), 3000)
    v1, v2 = VOWELS[r.integers(0, len(VOWELS))], VOWELS[r.integers(0, len(VOWELS))]
    out = np.zeros(n)
    for fi in range(3):
        g = (1.0, 0.55, 0.25)[fi]
        fa, fb = v1[fi] * (1.12 if female else 1.0), v2[fi] * (1.12 if female else 1.0)
        half = n // 2
        for seg, f in ((slice(0, half), fa), (slice(half, n), fb)):
            sos = sg.butter(2, [f * 0.88, f * 1.14], btype="band", fs=SR, output="sos")
            out[seg] += g * sg.sosfilt(sos, src[seg])
    env = np.hanning(n) ** 0.8
    out = out * env
    c = int(0.03 * SR)
    if r.random() < 0.6 and n > 2 * c:
        puff = bp(r.standard_normal(c), r.uniform(1800, 3500), r.uniform(4500, 7000)) * np.hanning(c)
        out[:c] += 0.7 * puff / (np.max(np.abs(puff)) + 1e-9) * np.max(np.abs(out)) * 0.5
    return nrm(lp(out, 3600))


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


def walla_bed(seed, total, level=1.0, dark=0.5):
    """the classic 'rhubarb' bed: band-limited noise cut by three syllable-rate envelopes (one per formant region) that never line up,
    so it reads as endless unintelligible talking. Slow 'breathing' of the whole crowd on top."""
    t = t_axis(total)
    n = len(t)
    r = rng(seed)
    out = np.zeros(n)
    for lo, hi, rate in ((250, 800, 4.2), (800, 2000, 5.0), (2000, 3600, 6.0)):
        band = bp(r.standard_normal(n), lo, hi)
        env = np.ones(n)
        for k in range(3):
            env *= 0.25 + 0.75 * wobble(int(r.integers(1, 10**6)), total, rate * r.uniform(0.7, 1.3), 0.0)
        out += nrm(band) * env * (1.0 if lo < 800 else 0.7 if lo < 2000 else 0.35)
    breathe = 0.65 + 0.35 * wobble(seed + 9, total, 0.12, 0.0)
    return nrm(lp(out * breathe, 4600 - 2600 * dark)) * level


def cheer(seed, total, n):
    """a swell of many voices going 'aaah' for 1-2 s (crowd reacting), noise-free vowel voices stacked"""
    r = rng(seed)
    x = np.zeros(n_of(total))
    for _ in range(n):
        t0 = r.uniform(1, total - 5)
        for j in range(14):
            fem = j % 2 == 1
            d = r.uniform(1.0, 1.9)
            v = syllable(r, int(r.integers(1, 10**6)), fem, d)
            place(x, v, t0 + r.uniform(0, 0.6), r.uniform(0.3, 0.9))
    return nrm(lp(x, 3800))


def callouts(seed, total, n):
    """a few individual people standing out of the crowd: one short louder utterance, a little reverberant"""
    r = rng(seed)
    x = np.zeros(n_of(total))
    for _ in range(n):
        t0 = r.uniform(1, total - 3)
        fem = r.random() < 0.5
        tt = t0
        for _ in range(r.integers(3, 6)):
            d = r.uniform(0.12, 0.26)
            place(x, syllable(r, int(r.integers(1, 10**6)), fem, d), tt, 1.0)
            tt += d + r.uniform(0, 0.05)
    return nrm(lp(x, 4200))


def babble(seed, total, n, far=0.5, activity=0.9):
    """n individual voices (dense, almost continuous talking) = the texture; the walla bed glues them together"""
    x = np.zeros(n_of(total))
    for i in range(n):
        s = speaker(seed + i, total, i % 2 == 1, activity)
        place(x, s, 0.0, rng(seed + 500 + i).uniform(0.3, 1.0))
    return nrm(lp(x, 5000 - 2800 * far))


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
    x = master(mix, peak_db, cut=5500, wet=0.22)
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


def birds(seed, total, per_min, level=1.0):
    """small songbirds far off: short chirp phrases made of fast pitch glides (these ARE tonal - birds are; kept soft and sparse)"""
    r = rng(seed)
    x = np.zeros(n_of(total))
    for _ in range(int(per_min * total / 60) + 1):
        t0 = r.uniform(0, total - 2)
        base = r.uniform(2600, 4200)
        for j in range(r.integers(2, 7)):
            d = r.uniform(0.05, 0.12)
            u = np.linspace(0, 1, n_of(d))
            f = base * (1 + r.uniform(-0.25, 0.4) * u + 0.08 * np.sin(u * r.uniform(8, 20)))
            ph = 2 * np.pi * np.cumsum(f) / SR
            ch = np.sin(ph) * np.sin(np.pi * u) ** 1.5
            place(x, ch, t0 + j * r.uniform(0.09, 0.2), r.uniform(0.4, 1.0))
    return nrm(lp(x, 6500)) * level


def vendors(seed, total, n):
    """market vendors calling out far away: 3-5 syllables, sing-song rising end, louder than the crowd but still unintelligible"""
    r = rng(seed)
    x = np.zeros(n_of(total))
    for _ in range(n):
        t0 = r.uniform(1, total - 4)
        fem = r.random() < 0.4
        tt = t0
        for k in range(r.integers(3, 6)):
            d = r.uniform(0.16, 0.32) * (1.5 if k == 3 else 1.0)
            place(x, syllable(r, int(r.integers(1, 10**6)), fem, d), tt, 1.0 + 0.1 * k)
            tt += d + r.uniform(0.02, 0.08)
    return nrm(lp(x, 3800))


def greetings(seed, total, n):
    """two people greeting: a short bright 2-syllable hello, an answer a beat later from another voice"""
    r = rng(seed)
    x = np.zeros(n_of(total))
    for _ in range(n):
        t0 = r.uniform(1, total - 3)
        for who in range(2):
            fem = (who + int(r.integers(0, 2))) % 2 == 1
            tt = t0 + who * r.uniform(0.45, 0.8)
            for _ in range(2):
                d = r.uniform(0.12, 0.2)
                place(x, syllable(r, int(r.integers(1, 10**6)), fem, d), tt, 1.0 - 0.15 * who)
                tt += d + 0.03
    return nrm(lp(x, 4000))


add("TOWN_1_cozy_balanced", "ตามบรีฟ - สมดุล", "ทำตามบรีฟตรงๆ: ฝูงชนไกลๆ หลายเสียง ชาย/หญิง ซ้อนกัน + คนทักทาย + หัวเราะเบาๆ + พ่อค้าเรียกลูกค้าไกลๆ + ฝีเท้าบนหิน + นกร้องนานๆ ที + ของในร้านขยับ",
    (lambda T: walla_bed(60, T, 1.0, 0.5), 0.85), (lambda T: babble(61, T, 34, 0.5, 0.85), 0.75), (lambda T: greetings(62, T, 6), 0.4),
    (lambda T: laughs(63, T, 4), 0.2), (lambda T: vendors(64, T, 4), 0.35), (lambda T: steps(65, T, 12), 0.25),
    (lambda T: birds(66, T, 7), 0.3), (lambda T: cloth(67, T, 10), 0.15), (lambda T: woodknocks(68, T, 4), 0.2))

add("TOWN_2_cozy_lively", "ตามบรีฟ - คึกคักกว่า", "เหมือนแบบ 1 แต่คนเยอะขึ้น พ่อค้าและคนทักทายถี่ขึ้น นกร้องมากขึ้น ฟังเป็นเมืองที่ผู้คนพลุกพล่านกว่า",
    (lambda T: walla_bed(70, T, 1.0, 0.4), 0.9), (lambda T: babble(71, T, 48, 0.4, 0.9), 0.85), (lambda T: greetings(72, T, 12), 0.45),
    (lambda T: laughs(73, T, 8), 0.3), (lambda T: vendors(74, T, 8), 0.4), (lambda T: steps(75, T, 20), 0.3),
    (lambda T: birds(76, T, 10), 0.3), (lambda T: cloth(77, T, 16), 0.18), (lambda T: woodknocks(78, T, 6), 0.22))

add("TOWN_3_cozy_soft", "ตามบรีฟ - อบอุ่นเบาๆ", "คนน้อยลง ไกลขึ้น นุ่มกว่า นกและลมเด่นขึ้น เหมาะกับเป็นฉากหลังที่ไม่รบกวน",
    (lambda T: walla_bed(80, T, 0.9, 0.65), 0.75), (lambda T: babble(81, T, 22, 0.65, 0.75), 0.6), (lambda T: greetings(82, T, 3), 0.3),
    (lambda T: laughs(83, T, 2), 0.15), (lambda T: vendors(84, T, 2), 0.25), (lambda T: steps(85, T, 8), 0.2),
    (lambda T: birds(86, T, 12), 0.35), (lambda T: breeze(87, T), 0.12), (lambda T: cloth(88, T, 6), 0.12))

import json
json.dump(RECIPES, open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done", OUT)
