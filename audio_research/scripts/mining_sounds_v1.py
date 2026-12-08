"""MINING SOUNDS v1 (user 2026-12-07: "make the digging sound and the ore breaking sound for me to choose").
What happens in game (MineClient): one swing = 1.0 s, the pickaxe lands at 0.62 s, the ore flashes red and throws chips;
10 swings, then the ore bursts into 22 crystal chips and is gone for 10 s.
So: H1-H4 = the single strike (impact at 0 s in the file, short, it repeats 10 times), K1-K4 = the ore breaking.
Organic only: noise shaped like stone (damped noise bands), sand / grit grains; warm, no ringing tones.
    .venv/Scripts/python.exe scripts/mining_sounds_v1.py
    .venv/Scripts/python.exe scripts/preview.py output/mining_v1 --open
"""
import json
import os

import numpy as np
from pedalboard import Compressor, HighShelfFilter, HighpassFilter, Limiter, LowpassFilter, Pedalboard, Reverb

import foley as F
from dsp import OUTPUT, SR, bp, env_ar, fade, fit, hp, lp, n_of, place, resample_pitch, rng, save, t_axis

OUT = os.path.join(OUTPUT, "mining_v1")
os.makedirs(OUT, exist_ok=True)
RECIPES = []


def master(x, room, wet, cut=6000):
    x = Pedalboard([HighpassFilter(60), LowpassFilter(cut), HighShelfFilter(3000, gain_db=-3),
                    Compressor(threshold_db=-18, ratio=3, attack_ms=3, release_ms=90),
                    Reverb(room_size=room, wet_level=wet, dry_level=0.95)])(np.asarray(x, np.float32), SR).astype(np.float64)
    x = fade(x, 0.001, 0.08)
    x = x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-3 / 20)
    x = Pedalboard([Limiter(-2.0)])(np.asarray(x, np.float32), SR).astype(np.float64)
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (-1.5 / 20)


def knock(seed, base, decay=0.02, dur=0.16):
    """a lump of stone struck: a few damped NOISE bands at uneven spacing (rough, no pitch to hum along to)."""
    r = rng(seed)
    t = t_axis(dur)
    x = np.zeros(len(t))
    for mult, g in ((1.0, 1.0), (1.73, 0.7), (2.9, 0.45), (4.1, 0.25)):
        f = base * mult * r.uniform(0.92, 1.08)
        x += g * F.nrm(bp(r.standard_normal(len(t)), f * 0.86, f * 1.16)) * np.exp(-t / (decay / mult ** 0.4))
    return F.nrm(x)


def thump(seed, cut=240, decay=0.06, dur=0.3):
    t = t_axis(dur)
    return F.nrm(lp(rng(seed).standard_normal(len(t)), cut) * np.exp(-t / decay))


def crunch(seed, dur=0.07):
    """the point biting into rock: a very short rough burst."""
    t = t_axis(dur)
    return F.nrm(bp(rng(seed).standard_normal(len(t)), 700, 3800) * np.exp(-t / 0.012))


def pebbles(seed, dur, n, lo=500, hi=1900, first=0.03):
    """loose stones dropping: small knocks, more at the start, getting quieter."""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for i in range(n):
        u = r.uniform(0, 1) ** 1.7
        at = first + u * (dur - first - 0.08)
        place(x, knock(seed + 31 + i, r.uniform(lo, hi), r.uniform(0.006, 0.014), 0.07), at, r.uniform(0.35, 1.0) * (1 - 0.75 * u))
    return F.nrm(x)


def grit(seed, dur, pitch=-3):
    """dust and sand running off the rock."""
    s = F.S("sand_pour")
    g = fit(resample_pitch(s[n_of(0.1):n_of(0.1) + n_of(dur * 1.6)], pitch), dur)
    return F.nrm(lp(g, 4200) * env_ar(len(g), 0.015, dur - 0.015, 2.0))


def shards(seed, dur, n, first=0.0):
    """crystal crumbling: many tiny dry ticks (noise slivers, no ringing = not a chime)."""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for i in range(n):
        u = r.uniform(0, 1) ** 2.0
        m = n_of(r.uniform(0.004, 0.012))
        f = r.uniform(2200, 4800)
        s = bp(r.standard_normal(m), f * 0.85, f * 1.15) * np.exp(-np.arange(m) / (m * 0.3))
        place(x, F.nrm(s), first + u * (dur - first - 0.03), r.uniform(0.3, 1.0) * (1 - 0.7 * u))
    return F.nrm(x)


def render(name, title, events, total, design, room=0.2, wet=0.1, cut=6000):
    x = np.zeros(n_of(total))
    for layer, at, g in events:
        place(x, layer, at, g)
    save(os.path.join(OUT, name + ".wav"), master(x, room, wet, cut))
    RECIPES.append({"id": name, "title": title, "approach": design, "sources": ["procedural foley, impact at 0.00 s"],
                    "processing": ["HPF 60", f"LPF {cut}", "shelf -3 dB @3k", "comp 3:1", f"cave room {room}", "peak -1.5 dBFS"]})


# ---- the strike (repeats 10 times per ore)
render("H1_Solid", "ฟาดหินแน่น", [
    (crunch(11), 0.0, 0.7), (knock(12, 420, 0.022), 0.0, 1.0), (thump(13, 230, 0.045), 0.0, 0.8),
    (grit(14, 0.2), 0.02, 0.18)], 0.42, "สั้น แน่น 'ชึก' ปลายอีเต้อกัดหิน ฝุ่นร่วงนิดเดียว")
render("H2_Crumbly", "ฟาดแล้วกรวดร่วง", [
    (crunch(21), 0.0, 0.9), (knock(22, 560, 0.016), 0.0, 0.85), (thump(23, 260, 0.035), 0.0, 0.5),
    (pebbles(24, 0.42, 9), 0.02, 0.5), (grit(25, 0.4), 0.03, 0.35)], 0.6, "แห้ง กรอบ มีเศษกรวดกระเด็นตกตาม")
render("H3_DeepCave", "ฟาดหนัก ก้องถ้ำ", [
    (crunch(31), 0.0, 0.45), (knock(32, 260, 0.034, 0.22), 0.0, 1.0), (thump(33, 170, 0.09, 0.45), 0.0, 1.0),
    (pebbles(34, 0.35, 3, 350, 900, 0.1), 0.0, 0.2)], 0.9, "ทุ้ม หนัก มีก้องในถ้ำ", room=0.55, wet=0.24, cut=4200)
render("H4_IronOnStone", "เหล็กกระทบหิน (ทื่อ)", [
    (crunch(41), 0.0, 0.8), (knock(42, 640, 0.018), 0.0, 0.8), (knock(43, 1450, 0.045, 0.2), 0.002, 0.5),
    (thump(44, 220, 0.04), 0.0, 0.6), (grit(45, 0.22), 0.02, 0.15)], 0.45,
    "มีเนื้อเหล็กของอีเต้อ 'แชะ' สั้นๆ แต่ไม่กังวาน")

# ---- the ore breaking (once, after the 10th strike)
render("K1_Rubble", "หินถล่มร่วง", [
    (crunch(51), 0.0, 0.8), (knock(52, 230, 0.05, 0.3), 0.0, 1.0), (thump(53, 190, 0.13, 0.6), 0.0, 1.0),
    (pebbles(54, 0.9, 24, 260, 1100, 0.05), 0.0, 0.85), (grit(55, 0.9, -6), 0.04, 0.45)], 1.2,
    "ก้อนหินแตกเป็นท่อนๆ แล้วกองลงพื้น", room=0.35, wet=0.14)
render("K2_Crystal", "คริสตัลแตกร่วน", [
    (crunch(61), 0.0, 1.0), (knock(62, 480, 0.03, 0.2), 0.0, 0.8), (thump(63, 220, 0.07, 0.35), 0.0, 0.7),
    (shards(64, 0.75, 70), 0.01, 0.75), (pebbles(65, 0.6, 8, 400, 1200, 0.08), 0.0, 0.45)], 1.05,
    "แตกแล้วมีเศษคริสตัลร่วนกรุ๊งกริ๊งแบบแห้ง (ไม่เป็นเสียงกระดิ่ง)", room=0.35, wet=0.14)
render("K3_DustBurst", "แตกฟุ้งฝุ่น", [
    (F.smoke_puff(71, 0.7), 0.0, 0.8), (knock(72, 300, 0.04, 0.25), 0.0, 0.9), (grit(73, 0.8, -4), 0.02, 0.7),
    (pebbles(74, 0.7, 10, 300, 900, 0.1), 0.0, 0.4)], 1.1, "'ฟุ่บ' ฝุ่นระเบิดออก นุ่มกว่าแบบอื่น", room=0.3, wet=0.12, cut=5000)
render("K4_CrackThenBreak", "ร้าว แล้วแตก", [
    (crunch(81), 0.0, 0.7), (knock(82, 900, 0.01, 0.08), 0.0, 0.6), (crunch(83), 0.07, 0.8), (knock(84, 700, 0.012, 0.1), 0.07, 0.7),
    (crunch(85), 0.17, 1.0), (knock(86, 240, 0.055, 0.3), 0.17, 1.0), (thump(87, 180, 0.12, 0.55), 0.17, 1.0),
    (shards(88, 0.55, 30), 0.19, 0.4), (pebbles(89, 0.75, 18, 300, 1100, 0.04), 0.17, 0.7)], 1.25,
    "รอยร้าวลั่น 2 ที แล้วค่อยแตกโครม", room=0.4, wet=0.15)

with open(os.path.join(OUT, "recipes.json"), "w", encoding="utf-8") as f:
    json.dump(RECIPES, f, ensure_ascii=False, indent=1)
print(len(RECIPES), "sounds ->", OUT)
