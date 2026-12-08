"""FLOOR 1 MONSTER SOUNDS v1 (2026-12-09). Per monster: alert ("!"), attack, death; + Rotboar charge and the two projectile
impacts. LISTENING ONLY - nothing goes in game before the user's OK.
Rules (docs/audio/SOUND_WORKFLOW.md): noise / foley layers only (no oscillators, no string models, moving-band Q <= 2.5), warm.
Timeline: melee attack files are meant to start with the monster's 0.45 s tell, so the blow sits at HIT = 0.45 s.
    .venv/Scripts/python.exe scripts/f1_monster_sounds_v1.py
"""
import json
import os
import sys

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
import preview
from dsp import OUTPUT, SR, bp, env_ar, fit, hp, lp, moving_bp, n_of, place, resample_pitch, rng, save, stretch_pitch, t_axis

OUT = os.path.join(OUTPUT, "f1_monsters_v1")
HIT = 0.45
nrm = F.nrm


# ====================================================================== layers (noise / foley only)
def wobble(seed, dur, rate, lo=0.3):
    n = int(dur * rate) + 2
    return np.interp(t_axis(dur) * rate, np.arange(n), rng(seed).uniform(lo, 1, n))


def glide(dur, *pts):
    """piecewise linear curve over 0..1 -> value"""
    u = np.linspace(0, 1, n_of(dur))
    return np.interp(u, pts[0::2], pts[1::2])


def voice(seed, dur, formant, semis=-10, rasp=34, rough=0.25, q=1.8, breath=0.8, attack=0.12):
    """an animal voice made of air: noise through two moving throat bands + the breath source, shaken irregularly (rasp)."""
    t = t_axis(dur)
    f = formant if np.ndim(formant) else np.full(len(t), float(formant))
    r = rng(seed)
    a = moving_bp(r.standard_normal(len(t)), f, q)
    b = moving_bp(r.standard_normal(len(t)), f * 2.3, q)
    src = F.S("breath_exhale")
    src = np.tile(src, int(np.ceil(n_of(dur) * 3 / len(src))) + 1)
    br = fit(resample_pitch(src[: n_of(dur) * 3], semis), dur)
    x = nrm(a) + 0.45 * nrm(b) + breath * nrm(lp(br, 2000))
    x *= wobble(seed + 1, dur, rasp, rough)
    return nrm(x * env_ar(len(t), dur * attack, dur * (1 - attack), 1.4))


def thud(seed, size=1.0):
    d = 0.3 * size
    t = t_axis(d)
    x = nrm(lp(rng(seed).standard_normal(len(t)), 260) * np.exp(-t / (0.07 * size)))
    place(x, lp(F.dark_whoomp(seed + 1, 0.8 * d), 380), 0.0, 0.7)
    return nrm(x)


def knock(seed, size=1.0):
    """dull dry knock: wood-creak slice pitched down + a tap (jaws, horn, small wood)"""
    d = 0.13 * size
    t = t_axis(d)
    c = F.S("wood_creak")
    a = int(rng(seed).uniform(0.05, 0.5) * SR)
    x = nrm(lp(fit(resample_pitch(c[a:a + n_of(0.4)], -5 - 3 * size), d), 1800) * np.exp(-t / (0.035 * size)))
    x += 0.9 * nrm(bp(rng(seed + 1).standard_normal(len(t)), 250, 1500) * np.exp(-t / (0.014 * size)))
    return nrm(x)


def rumble(seed, dur):
    t = t_axis(dur)
    return nrm(lp(rng(seed).standard_normal(len(t)), 230) * wobble(seed + 1, dur, 15) * env_ar(len(t), 0.04, dur - 0.04, 1.6))


def gravel(seed, dur=0.4, semis=-5, cut=2200):
    s = F.S("sand_pour")
    s = np.tile(s, int(np.ceil(n_of(dur) * 2 / len(s))) + 1)
    g = fit(resample_pitch(s[: n_of(dur) * 2], semis), dur)
    return nrm(lp(g, cut) * env_ar(len(g), 0.01, dur - 0.01, 2.0))


def rocks(seed, dur, n, size=1.0):
    """stones knocking into each other: short dull noise bursts, bigger first"""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        at = 0.0 if k == 0 else r.uniform(0, dur * 0.7)
        d = r.uniform(0.03, 0.09) * size
        b = bp(r.standard_normal(n_of(d)), r.uniform(120, 350), r.uniform(900, 2200)) * np.exp(-t_axis(d) / (d * 0.35))
        place(x, nrm(b), at, 1.0 if k == 0 else r.uniform(0.25, 0.75))
    return nrm(x)


def grind(seed, dur, lo=180, hi=520):
    """stone dragging on stone: rough moving band + sand"""
    t = t_axis(dur)
    x = moving_bp(rng(seed).standard_normal(len(t)), np.linspace(lo, hi, len(t)), 1.5) * wobble(seed + 1, dur, 55, 0.05)
    x = nrm(x) + 0.7 * gravel(seed + 2, dur, -8, 1400)
    return nrm(x * env_ar(len(t), dur * 0.3, dur * 0.7, 1.2))


def rustle(seed, dur, dens=40):
    """leaves: short slices of the paper source, scattered"""
    r = rng(seed)
    p = F.S("paper_flutter")
    x = np.zeros(n_of(dur))
    for _ in range(int(dens * dur) + 3):
        L = int(r.uniform(0.012, 0.05) * SR)
        a = int(r.uniform(0, len(p) - L - 1))
        place(x, nrm(resample_pitch(p[a:a + L] * np.hanning(L), r.uniform(-3, 3))), r.uniform(0, max(0.01, dur - 0.06)), r.uniform(0.2, 1))
    return nrm(bp(x, 500, 5000))


def twig(seed, n=3, dur=0.18):
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        d = r.uniform(0.006, 0.016)
        b = bp(r.standard_normal(n_of(d)), 900, 4200) * np.exp(-t_axis(d) / (d * 0.35))
        place(x, nrm(b), 0.0 if k == 0 else r.uniform(0.02, dur * 0.7), 1.0 if k == 0 else r.uniform(0.3, 0.7))
    return nrm(x)


def squish(seed, dur=0.25, up=True):
    """wet jelly being pressed / stretched"""
    t = t_axis(dur)
    f = np.linspace(300, 1100, len(t)) if up else np.linspace(1100, 260, len(t))
    wet = moving_bp(rng(seed).standard_normal(len(t)), f, 2.2) * wobble(seed + 1, dur, 38, 0.1)
    x = nrm(wet) + 0.9 * F.bubble_pops(seed + 2, dur, -7, (0.9, 1.7) if up else (1.6, 0.7))
    return nrm(lp(x, 2800) * env_ar(len(t), dur * 0.3, dur * 0.7, 1.4))


def puff(seed, dur=0.3, cut=2400):
    """soft 'pof' of spores (no tone, no explosion)"""
    t = t_axis(dur)
    r = rng(seed)
    low = lp(r.standard_normal(len(t)), 600) * env_ar(len(t), 0.008, dur * 0.5, 2.5)
    air = bp(r.standard_normal(len(t)), 900, cut) * env_ar(len(t), 0.02, dur - 0.02, 2.0)
    return nrm(nrm(low) + 0.6 * nrm(air))


def snort(seed, dur=0.2, semis=-9):
    """air forced through a snout: breath burst with a fast irregular flutter"""
    x = voice(seed, dur, glide(dur, 0, 520, 0.3, 380, 1, 210), semis, rasp=60, rough=0.03, q=1.4, breath=1.2, attack=0.06)
    return nrm(lp(x, 2200))


def squeak(seed, dur, *pts):
    """a small throaty cry: narrow-ish (Q 2.5) band noise gliding, breathy"""
    t = t_axis(dur)
    f = glide(dur, *pts)
    x = nrm(moving_bp(rng(seed).standard_normal(len(t)), f, 2.5)) + 0.4 * nrm(moving_bp(rng(seed + 1).standard_normal(len(t)), f * 1.9, 2.5))
    return nrm(lp(x * wobble(seed + 2, dur, 45, 0.45), 5000) * env_ar(len(t), dur * 0.2, dur * 0.8, 1.3))


def fall(seed, size=1.0):
    """a body dropping into grass"""
    x = np.zeros(n_of(0.45 * size))
    place(x, thud(seed, size), 0.0, 1.0)
    place(x, rustle(seed + 3, 0.2 * size), 0.01, 0.35)
    place(x, thud(seed + 5, size * 0.6), 0.14 * size, 0.4)
    return nrm(x)


# ====================================================================== mastering + listing
def master(x, peak_db, cut=6000, wet=0.08):
    x = np.asarray(x, np.float32)
    x = Pedalboard([HighpassFilter(70), LowpassFilter(cut), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=4, release_ms=90), Reverb(room_size=0.16, wet_level=wet, dry_level=1 - wet)])(x, SR)
    x = Pedalboard([Limiter(-2.0)])(x, SR).astype(np.float64)
    x[-n_of(0.03):] *= np.linspace(1, 0, n_of(0.03))
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (peak_db / 20)


SETS = {}


def make(monster, key, title, note, dur, layers, peak=-3.0):
    x = np.zeros(n_of(dur))
    for layer, at, gain in layers:
        place(x, layer, at, gain)
    save(os.path.join(OUT, monster, key + ".wav"), master(x, peak))
    SETS.setdefault(monster, []).append({"id": key, "title": title, "approach": note, "sources": [], "processing": []})


def alert(m, note, dur, layers):
    make(m, "1_%s_Alert" % m, "เจอเรา (ตอนขึ้น !)", note, dur, layers, -6.0)


def attack(m, note, dur, layers, title="โจมตี"):
    make(m, "2_%s_Attack" % m, title, note, dur, layers, -3.0)


def death(m, note, dur, layers):
    make(m, "3_%s_Death" % m, "ตาย", note, dur, layers, -3.5)


# ---------------------------------------------------------------- Slime
alert("Slime", "บลุ๊บ เด้งตัว", 0.5, [(squish(11, 0.2, True), 0.0, 0.9), (squish(12, 0.16, True), 0.22, 1.0)])
attack("Slime", "ยุบตัว -> กระโดด -> แปะใส่", 0.85, [(squish(13, 0.2, False), 0.0, 0.7), (F.whoosh(0.3, 14, 250, 1100), 0.18, 0.45),
       (F.splash(15, 0.28), HIT, 1.0), (squish(16, 0.2, False), HIT, 0.8), (thud(17, 0.6), HIT, 0.4)])
death("Slime", "แฟบละลายเป็นน้ำ", 1.2, [(squish(18, 0.3, True), 0.0, 0.8), (F.splash(19, 0.35), 0.32, 1.0),
      (squish(20, 0.5, False), 0.4, 0.8), (F.bubble_pops(21, 0.5, -9, (1.2, 0.5)), 0.65, 0.5)])

# ---------------------------------------------------------------- Hornhare
alert("Hornhare", "สูดจมูกฟืดๆ แล้วกระทืบเท้า (กระต่ายเตือนภัย)", 0.62, [(snort(31, 0.08, -2), 0.0, 0.5), (snort(32, 0.09, -2), 0.12, 0.65),
      (thud(33, 0.45), 0.28, 1.0), (thud(34, 0.45), 0.42, 0.8)])
attack("Hornhare", "ถีบตัว พุ่ง แล้วขวิดด้วยเขา", 0.75, [(gravel(35, 0.14, -3), 0.1, 0.45), (F.whoosh(0.28, 36, 400, 2200, 0.7), 0.2, 0.7),
       (F.stab(37, 0.09), HIT, 1.0), (knock(38, 0.6), HIT, 0.8), (squeak(39, 0.1, 0, 1500, 1, 2100), 0.12, 0.3)])
death("Hornhare", "ร้องสั้นๆ แล้วล้มลง", 1.1, [(squeak(40, 0.3, 0, 1700, 0.25, 2200, 1, 900), 0.0, 0.8), (fall(41, 0.75), 0.6, 1.0)])

# ---------------------------------------------------------------- Sproutling
alert("Sproutling", "ใบไม้สั่น + กิ่งดีด + เสียงจิ๊บในลม", 0.55, [(rustle(51, 0.3), 0.0, 0.9), (squeak(52, 0.12, 0, 1200, 1, 2300), 0.12, 0.7),
      (twig(53, 2, 0.1), 0.28, 0.6)])
attack("Sproutling", "ง้างกิ่ง ฟาด ใบไม้กระจาย", 0.8, [(F.hp(F.S("wood_creak")[n_of(0.1):n_of(0.4)], 500), 0.05, 0.35), (rustle(54, 0.2), 0.05, 0.4),
       (F.swish(0.24, 500, 2800, 55), 0.3, 0.8), (twig(56, 3), HIT, 0.9), (knock(57, 0.7), HIT, 0.7), (rustle(58, 0.28, 60), HIT, 0.7)])
death("Sproutling", "กิ่งหัก ใบไม้ร่วง", 1.2, [(squeak(59, 0.22, 0, 1900, 1, 900), 0.0, 0.6), (twig(60, 5, 0.3), 0.25, 0.9),
      (rustle(61, 0.8, 55), 0.35, 0.9), (fall(62, 0.5), 0.65, 0.6)])

# ---------------------------------------------------------------- Thornback Bear
alert("Bear", "คำรามต่ำในอก", 0.95, [(voice(71, 0.85, glide(0.85, 0, 150, 0.35, 330, 1, 170), -15, rasp=30, rough=0.12), 0.0, 1.0),
      (rumble(72, 0.6), 0.1, 0.35)])
attack("Bear", "ฮึดคำราม ตะปบ 3 เล็บ แล้วกระแทก", 1.0, [(voice(73, 0.45, glide(0.45, 0, 180, 1, 380), -12, rasp=36, rough=0.15), 0.0, 0.75),
       (F.swish(0.26, 250, 1500, 74), 0.25, 0.8), (F.slice_tex(75, 0.06), HIT - 0.02, 0.4), (F.slice_tex(76, 0.06), HIT + 0.03, 0.35),
       (thud(77, 1.2), HIT, 1.0), (F.stab(78, 0.1), HIT, 0.6), (gravel(79, 0.3), HIT + 0.04, 0.35)])
death("Bear", "ครางยาวเสียงตก แล้วร่างล้มหนัก", 1.7, [(voice(80, 0.9, glide(0.9, 0, 330, 0.3, 270, 1, 110), -15, rasp=24, rough=0.18), 0.0, 0.9),
      (fall(81, 1.5), 0.75, 1.0), (gravel(82, 0.4), 0.8, 0.3)])

# ---------------------------------------------------------------- Capshroom (ranged)
alert("Capshroom", "พ่นลมนุ่มๆ จากหมวกเห็ด", 0.55, [(F.suck(0.18, 91, 300, 1200), 0.0, 0.5), (puff(92, 0.3), 0.18, 1.0),
      (squish(93, 0.14, True), 0.16, 0.35)])
attack("Capshroom", "อัดลม แล้วยิงลูกสปอร์ ปุ๊", 0.6, [(F.suck(0.14, 94, 250, 1400), 0.0, 0.55), (puff(95, 0.3), 0.12, 1.0),
       (F.swish(0.25, 400, 1600, 96, 0.35), 0.14, 0.5)], "โจมตี (ตอนยิง)")
make("Capshroom", "4_Capshroom_Impact", "สปอร์โดนเรา", "แตกฟุ้ง + ซู่เบาๆ", 0.7,
     [(puff(97, 0.35), 0.0, 1.0), (squish(98, 0.16, False), 0.0, 0.6), (lp(F.sizzle(99, 0.5), 3500), 0.05, 0.3)])
death("Capshroom", "แฟบลง หมวกหลุด สปอร์ฟุ้ง", 1.2, [(voice(100, 0.45, glide(0.45, 0, 700, 1, 250), -5, rasp=20, rough=0.5, breath=0.9), 0.0, 0.7),
      (puff(101, 0.45), 0.4, 0.9), (fall(102, 0.6), 0.6, 0.8), (rustle(103, 0.4, 30), 0.65, 0.25)])

# ---------------------------------------------------------------- Rotboar
alert("Rotboar", "ฟึดฟัดสองที", 0.62, [(snort(111, 0.2, -9), 0.0, 0.85), (snort(112, 0.28, -11), 0.26, 1.0)])
attack("Rotboar", "ฮึ่ด ก้มหัว แล้วเสยด้วยงา", 0.9, [(snort(113, 0.2), 0.0, 0.7), (gravel(114, 0.16, -4), 0.18, 0.4),
       (F.swish(0.26, 300, 1700, 115, 0.65), 0.25, 0.65), (thud(116, 1.0), HIT, 0.9), (knock(117, 1.0), HIT, 0.85), (F.stab(118, 0.1), HIT + 0.02, 0.6)])
make("Rotboar", "4_Rotboar_Charge", "พุ่งชน (ตะกุยดิน -> วิ่ง -> เบรก)", "ตามจังหวะท่า: เตรียม 1.1 วิ วิ่ง 0.45 วิ", 2.2,
     [(gravel(119, 0.28, -4), 0.1, 0.65), (gravel(120, 0.28, -4), 0.55, 0.75), (snort(121, 0.35, -11), 0.7, 0.9),
      (thud(122, 0.7), 1.12, 0.8), (thud(123, 0.7), 1.23, 0.9), (thud(124, 0.7), 1.34, 0.85), (thud(125, 0.8), 1.45, 1.0),
      (F.whoosh(0.5, 126, 200, 900), 1.08, 0.55), (gravel(127, 0.5, -6), 1.55, 0.7)])
death("Rotboar", "ร้องอู๊ดเสียงตก แล้วล้ม", 1.4, [(voice(128, 0.6, glide(0.6, 0, 560, 0.2, 760, 1, 230), -6, rasp=48, rough=0.1), 0.0, 0.9),
      (fall(129, 1.2), 0.65, 1.0), (snort(130, 0.22, -13), 0.95, 0.35)])

# ---------------------------------------------------------------- Mossguard (ranged)
alert("Mossguard", "หินครูดกัน ตื่นขึ้น", 0.95, [(grind(141, 0.7, 160, 480), 0.0, 1.0), (rumble(142, 0.8), 0.05, 0.6), (rocks(143, 0.25, 3), 0.6, 0.6)])
attack("Mossguard", "ยกก้อนหิน แล้วทุ่มออกไป", 0.85, [(grind(144, 0.32, 200, 600), 0.0, 0.7), (F.whoosh(0.4, 145, 180, 900, 0.5), 0.2, 1.0),
       (thud(146, 0.9), 0.3, 0.55), (rocks(147, 0.2, 4, 0.6), 0.32, 0.4)], "โจมตี (ตอนขว้าง)")
make("Mossguard", "4_Mossguard_Impact", "ก้อนหินโดนเรา", "หินแตกกระจาย", 0.8,
     [(thud(148, 1.1), 0.0, 1.0), (rocks(149, 0.5, 11), 0.0, 0.85), (gravel(150, 0.45), 0.03, 0.45)])
death("Mossguard", "ร่างหินพังครืนเป็นกอง", 1.7, [(grind(151, 0.5, 520, 150), 0.0, 0.7), (rumble(152, 1.2), 0.2, 0.7), (rocks(153, 0.7, 9, 1.3), 0.45, 1.0),
      (thud(154, 1.4), 0.75, 0.9), (rocks(155, 0.6, 12, 0.7), 0.85, 0.6), (gravel(156, 0.6), 0.9, 0.35)])

# ---------------------------------------------------------------- Thornwolf
alert("Thornwolf", "ขู่ในลำคอ", 0.85, [(voice(161, 0.75, glide(0.75, 0, 330, 0.6, 520, 1, 420), -8, rasp=52, rough=0.05, attack=0.25), 0.0, 1.0)])
attack("Thornwolf", "แยกเขี้ยว กระโจน แล้วงับสองที", 0.95, [(voice(162, 0.35, glide(0.35, 0, 380, 1, 650), -7, rasp=60, rough=0.05), 0.0, 0.7),
       (F.whoosh(0.28, 163, 350, 1800, 0.65), 0.22, 0.65), (knock(164, 0.75), HIT, 1.0), (F.stab(165, 0.08), HIT, 0.8),
       (knock(166, 0.65), HIT + 0.17, 0.8), (F.stab(167, 0.07), HIT + 0.17, 0.55)])
death("Thornwolf", "ร้องเอ๋ง เสียงแผ่วลง แล้วล้ม", 1.35, [(squeak(168, 0.45, 0, 900, 0.18, 1400, 1, 480), 0.0, 0.9),
      (voice(169, 0.45, glide(0.45, 0, 320, 1, 180), -10, rasp=18, rough=0.4), 0.35, 0.45), (fall(170, 1.0), 0.65, 1.0)])

# ====================================================================== pages
THAI = {"Slime": "สไลม์", "Hornhare": "กระต่ายเขา (Hornhare)", "Sproutling": "ต้นกล้า (Sproutling)", "Bear": "หมี (Thornback Bear)",
        "Capshroom": "เห็ด (Capshroom)", "Rotboar": "หมูป่า (Rotboar)", "Mossguard": "โกเลมมอส (Mossguard)", "Thornwolf": "หมาป่า (Thornwolf)"}
links = []
for monster, recipes in SETS.items():
    folder = os.path.join(OUT, monster)
    with open(os.path.join(folder, "recipes.json"), "w", encoding="utf-8") as f:
        json.dump(recipes, f, ensure_ascii=False, indent=1)
    page = preview.main(folder)
    links.append((THAI[monster], os.path.relpath(page, OUT).replace("\\", "/"), recipes))

# one page with every sound: a button each
rows = []
for name, href, recipes in links:
    base = href.rsplit("/", 1)[0]
    buttons = "".join("<button onclick=\"p('%s/%s.wav')\">%s</button>" % (base, r["id"], r["title"]) for r in sorted(recipes, key=lambda r: r["id"]))
    notes = " · ".join(r["approach"] for r in sorted(recipes, key=lambda r: r["id"]))
    rows.append("<div class='m'><h3>%s</h3>%s<div class='n'>%s</div></div>" % (name, buttons, notes))
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write("<!DOCTYPE html><meta charset='utf-8'><title>เสียงมอน Floor 1</title><style>body{background:#111318;color:#e8ecf5;"
            "font:17px 'Segoe UI',Tahoma,sans-serif;padding:24px;max-width:900px}.m{background:#1b1e27;border:1px solid #333a4a;"
            "border-radius:8px;padding:6px 16px 12px;margin:12px 0}button{background:#2d6cdf;color:#fff;border:0;border-radius:6px;"
            "padding:9px 16px;margin:0 8px 6px 0;font-size:16px;cursor:pointer}.n{color:#9aa6bd;font-size:13px}</style>"
            "<h2>เสียงมอน Floor 1 (รอบ 1) ยังไม่เข้าเกม</h2><p>กดปุ่มเพื่อฟัง · ระดับเสียง <input id='v' type='range' min='0' "
            "max='100' value='40'></p>" + "".join(rows) +
            "<script>let a=null;function p(s){if(a)a.pause();a=new Audio(s);a.volume=(document.getElementById('v').value/100)**2;a.play()}</script>")
print("INDEX", os.path.join(OUT, "index.html"), sum(len(r) for r in SETS.values()), "sounds")
