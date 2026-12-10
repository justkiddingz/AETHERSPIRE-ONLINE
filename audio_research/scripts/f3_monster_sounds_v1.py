"""FLOOR 3 MONSTER SOUNDS v1 (2026-12-09). Per monster: alert ("!"), basic attack, death; + the heavy moves and the two ranged impacts.
Straight into the game at the user's request ("ทำท่าโจมตีและเสียง และเอาเข้าเกมได้เลย"), same layers / mastering as Floors 1-2
(helper part of f1_monster_sounds_v1.py reused: noise / foley only, no tones).
Timeline: basic melee files start with the 0.45 s tell (blow at HIT); HEAVY files start with the red warning and the blow sits at the
move's wind-up time (Config: Lizard Flame 1.2, Scorpion Sting 1.0, Sentinel Slam 1.4 s).
    .venv/Scripts/python.exe scripts/f3_monster_sounds_v1.py
"""
import os

_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "f1_monster_sounds_v1.py"), encoding="utf-8").read()
exec(_src.split("# ---------------------------------------------------------------- Slime")[0])
OUT = os.path.join(OUTPUT, "f3_monsters_v1")


def heavy(m, note, dur, layers):
    make(m, "4_%s_Heavy" % m, "ท่าหนัก", note, dur, layers, -2.5)


def hiss(seed, dur=0.5):
    t = t_axis(dur)
    x = bp(rng(seed).standard_normal(len(t)), 1100, 4200) * wobble(seed + 1, dur, 42, 0.4)
    return nrm(x * env_ar(len(t), dur * 0.25, dur * 0.75, 1.3))


def airy(seed, dur, *pts):
    t = t_axis(dur)
    x = moving_bp(rng(seed).standard_normal(len(t)), glide(dur, *pts), 2.4) * wobble(seed + 1, dur, 7, 0.45)
    return nrm(x * env_ar(len(t), dur * 0.35, dur * 0.65, 1.3))


def clicks(seed, n, dur, lo=1500, hi=4200):
    """dry shell / chitin ticks: short bright noise clicks"""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        d = r.uniform(0.008, 0.02)
        b = bp(r.standard_normal(n_of(d)), lo, r.uniform(lo * 1.6, hi)) * np.exp(-t_axis(d) / (d * 0.3))
        place(x, nrm(b), r.uniform(0, max(0.01, dur - 0.04)), r.uniform(0.4, 1.0))
    return nrm(x)


def crackle(seed, dur, n):
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        d = r.uniform(0.003, 0.014)
        b = bp(r.standard_normal(n_of(d)), 1400, r.uniform(3800, 6500)) * np.exp(-t_axis(d) / (d * 0.3))
        place(x, nrm(b), r.uniform(0, max(0.01, dur - 0.03)), r.uniform(0.25, 1.0))
    return nrm(x)


def sand_fall(seed, size=1.0):
    """a body dropping onto sand"""
    x = np.zeros(n_of(0.6 * size))
    place(x, thud(seed, size), 0.0, 1.0)
    place(x, gravel(seed + 1, 0.4 * size, -4, 2600), 0.02, 0.7)
    place(x, thud(seed + 2, size * 0.5), 0.16 * size, 0.35)
    return nrm(x)


def fire_whoosh(seed, dur, lo=200, hi=1800):
    x = F.whoosh(dur, seed, lo, hi, 0.6) + 0.5 * lp(F.sizzle(seed + 1, dur), 3600)
    return nrm(x)


# ---------------------------------------------------------------- Dune Scuttler
alert("DuneScuttler", "กระดองหินเคาะกริ๊กๆ + ทรายไหล", 0.8, [(clicks(401, 5, 0.5), 0.0, 0.9), (gravel(402, 0.4, -6, 1800), 0.12, 0.6),
      (knock(403, 0.8), 0.3, 0.5)])
attack("DuneScuttler", "ก้ามกางกร๊อบ แล้วหนีบปัง", 0.95, [(clicks(404, 3, 0.2), 0.05, 0.5), (F.swish(0.2, 300, 1500, 405), 0.22, 0.55),
       (knock(406, 1.3), HIT, 1.0), (F.stab(407, 0.08), HIT, 0.7), (rocks(408, 0.25, 4, 0.7), HIT + 0.01, 0.5), (gravel(409, 0.2, -3, 2800), HIT + 0.03, 0.4)])
death("DuneScuttler", "ขาลีบรัวๆ กระดองร่วงแตก ทรายกอง", 1.4, [(clicks(410, 9, 0.6), 0.0, 0.7), (rocks(411, 0.7, 7, 1.1), 0.25, 0.8),
      (sand_fall(412, 1.2), 0.5, 1.0), (gravel(413, 0.5, -6, 1800), 0.7, 0.5)])

# ---------------------------------------------------------------- Sand Jerboa
alert("SandJerboa", "จิ๊ดๆ แหลมสั้น + หูกระดิก", 0.6, [(squeak(421, 0.14, 0, 2400, 1, 3200), 0.0, 0.9), (squeak(422, 0.18, 0, 2900, 1, 2300), 0.2, 1.0),
      (rustle(423, 0.2, 30), 0.1, 0.4)])
attack("SandJerboa", "ย่อตัว ดีดกระโดด เตะดังผั่วะ", 0.9, [(gravel(424, 0.14, 2, 3200), 0.08, 0.6), (F.whoosh(0.3, 425, 300, 1900), 0.2, 0.7),
       (thud(426, 0.8), HIT, 1.0), (F.swish(0.1, 800, 3500, 427), HIT - 0.04, 0.6), (gravel(428, 0.25, -1, 3000), HIT + 0.02, 0.5)])
death("SandJerboa", "ร้องจิ๊ดสั้นตกเสียง ตัวเบาล้มแผละ", 1.1, [(squeak(429, 0.4, 0, 2600, 1, 700), 0.0, 0.9), (F.whoosh(0.2, 430, 600, 1500), 0.3, 0.35),
      (sand_fall(431, 0.7), 0.45, 1.0)])

# ---------------------------------------------------------------- Pricklet (ranged)
alert("Pricklet", "ใบหนามสั่นกรอบแกรบ + หนามคลิกๆ", 0.8, [(rustle(441, 0.5, 55), 0.0, 0.8), (clicks(442, 4, 0.4, 2500, 5200), 0.15, 0.7)])
attack("Pricklet", "ยกไม้เท้า หนามหมุนวน แล้วยิงพรึ่บ", 0.85, [(F.suck(0.3, 443, 500, 2200), 0.0, 0.55), (clicks(444, 6, 0.3, 2600, 5500), 0.1, 0.6),
       (F.swish(0.14, 1200, 4500, 445), 0.34, 0.9), (puff(446, 0.22, 3600), 0.4, 0.8), (twig(447, 4, 0.12), 0.42, 0.5)])
make("Pricklet", "5_Pricklet_Impact", "หนามปักโดนเรา", "ปึกๆ เบาๆ แล้วหักกรอบ", 0.6,
     [(F.stab(448, 0.07), 0.0, 1.0), (twig(449, 5, 0.2), 0.01, 0.8), (rustle(450, 0.2, 40), 0.05, 0.4)])
death("Pricklet", "ลมรั่วฟืดๆ ใบหนามร่วงกรอบแกรบ ไม้เท้าล้ม", 1.3, [(voice(451, 0.5, glide(0.5, 0, 700, 1, 220), -6, rasp=26, rough=0.3, breath=1.0), 0.0, 0.7),
      (rustle(452, 0.7, 60), 0.15, 0.9), (twig(453, 6, 0.4), 0.3, 0.5), (knock(454, 1.0), 0.8, 0.6), (sand_fall(455, 0.8), 0.7, 0.7)])

# ---------------------------------------------------------------- Sunscale Lizard
alert("SunscaleLizard", "ฟ่อแห้งๆ + เกล็ดครูดกัน", 0.9, [(hiss(461, 0.55), 0.0, 0.8), (voice(462, 0.5, glide(0.5, 0, 420, 0.5, 700, 1, 380), -8, rasp=50, rough=0.1, q=2.2), 0.18, 0.8),
      (clicks(463, 3, 0.3), 0.3, 0.4)])
attack("SunscaleLizard", "ง้างกรงเล็บ แล้วตวัดข่วน", 0.9, [(F.swish(0.22, 300, 1800, 464), 0.2, 0.7), (F.stab(465, 0.1), HIT, 0.9),
       (knock(466, 0.7), HIT, 0.7), (rustle(467, 0.12, 60), HIT, 0.5), (hiss(468, 0.25), HIT + 0.02, 0.4)])
heavy("SunscaleLizard", "สูดลมเฮือก หน้าเงย แล้วพ่นไฟฟู่", 2.1, [(F.suck(0.9, 469, 200, 1500), 0.1, 0.8), (voice(470, 0.5, glide(0.5, 0, 220, 1, 380), -12, rasp=34, rough=0.2), 0.45, 0.4),
      (fire_whoosh(471, 0.9, 200, 1900), 1.18, 1.0), (lp(F.sizzle(472, 0.9), 4200), 1.22, 0.6), (crackle(473, 0.6, 24), 1.3, 0.35), (thud(474, 0.6), 1.2, 0.4)])
death("SunscaleLizard", "ฟ่อครางยาว ทรุด ไม้เท้าตกกระทบ", 1.6, [(voice(475, 0.8, glide(0.8, 0, 600, 1, 180), -11, rasp=36, rough=0.15, q=2.2), 0.0, 0.9),
      (hiss(476, 0.4), 0.4, 0.4), (sand_fall(477, 1.3), 0.7, 1.0), (knock(478, 0.9), 1.0, 0.6)])

# ---------------------------------------------------------------- Dust Jackal
def snarl(seed, dur=0.4):
    x = voice(seed, dur, glide(dur, 0, 300, 0.4, 520, 1, 260), -9, rasp=30, rough=0.12, q=2.0, breath=0.9, attack=0.1)
    return nrm(lp(x, 2800))


alert("DustJackal", "คำรามต่ำ + หอบฮึ่ม", 0.8, [(snarl(481, 0.5), 0.0, 1.0), (snort(482, 0.2, -8), 0.45, 0.6)])
attack("DustJackal", "ง้างดาบโค้ง แล้วฟันวืดฉับ", 0.9, [(F.swish(0.2, 500, 3600, 483), 0.2, 0.9), (F.stab(484, 0.08), HIT, 1.0), (knock(485, 0.6), HIT, 0.5),
       (clicks(486, 2, 0.12, 2800, 6000), HIT, 0.5), (snarl(487, 0.2), HIT - 0.12, 0.5), (gravel(488, 0.15, 0, 3000), HIT + 0.02, 0.3)])
death("DustJackal", "เห่าครางตกเสียง ดาบ โล่ตกกระทบ", 1.4, [(voice(489, 0.55, glide(0.55, 0, 900, 1, 280), -8, rasp=24, rough=0.12), 0.0, 0.9),
      (knock(490, 1.2), 0.45, 0.6), (clicks(491, 3, 0.2, 2000, 4200), 0.5, 0.4), (sand_fall(492, 1.1), 0.65, 1.0)])

# ---------------------------------------------------------------- Scorch Scorpion
alert("ScorchScorpion", "ก้ามเคาะกริ๊กๆ + ไฟแผ่วฟู่", 0.9, [(clicks(501, 6, 0.55), 0.0, 0.8), (lp(F.sizzle(502, 0.6), 3500), 0.1, 0.4), (hiss(503, 0.4), 0.3, 0.4)])
attack("ScorchScorpion", "กางก้าม แล้วหนีบดังปึก", 0.95, [(clicks(504, 3, 0.2), 0.05, 0.5), (F.swish(0.2, 300, 1500, 505), 0.22, 0.55),
       (knock(506, 1.3), HIT, 1.0), (F.stab(507, 0.08), HIT, 0.65), (rocks(508, 0.25, 4, 0.7), HIT + 0.01, 0.45), (lp(F.sizzle(509, 0.3), 3500), HIT, 0.3)])
heavy("ScorchScorpion", "ชักหางไฟขึ้นสั่น แล้วแทงฉึก", 1.8, [(F.suck(0.7, 510, 300, 1800), 0.15, 0.5), (clicks(511, 10, 0.7), 0.2, 0.5),
      (lp(F.sizzle(512, 0.7), 4000), 0.3, 0.5), (F.swish(0.12, 700, 4200, 513), 0.9, 0.95), (F.stab(514, 0.1), 1.0, 1.0), (thud(515, 0.8), 1.0, 0.6),
      (lp(F.sizzle(516, 0.5), 4500), 1.04, 0.6), (crackle(517, 0.4, 16), 1.1, 0.4)])
death("ScorchScorpion", "ขากระตุกรัว ไฟหางดับฟู่ ตัวทรุด", 1.5, [(clicks(518, 12, 0.7), 0.0, 0.7), (lp(F.sizzle(519, 0.7), 3200), 0.3, 0.6),
      (hiss(520, 0.5), 0.35, 0.4), (sand_fall(521, 1.2), 0.65, 1.0)])

# ---------------------------------------------------------------- Sandstone Sentinel
alert("SandstoneSentinel", "หินครูดหินตื่น ทรายร่วงจากไหล่", 1.1, [(rumble(531, 0.9), 0.0, 0.7), (grind(532, 0.6, 120, 400), 0.1, 0.8), (gravel(533, 0.5, -8, 1500), 0.3, 0.5)])
heavy("SandstoneSentinel", "ยกกำปั้นทั้งสอง (หินครูด) แล้วฟาดพื้นสะเทือน", 2.4, [(grind(534, 0.9, 150, 480), 0.1, 0.7), (rumble(535, 1.2), 0.2, 0.5),
      (F.whoosh(0.4, 536, 140, 700, 0.55), 1.05, 0.7), (thud(537, 1.9), 1.4, 1.0), (F.dark_whoomp(538, 0.7), 1.4, 0.8), (rocks(539, 0.5, 9, 1.3), 1.42, 0.8),
      (gravel(540, 0.6, -8, 1800), 1.45, 0.6)])
death("SandstoneSentinel", "ร่างหินร้าวครืน ทรุดเป็นกองหิน", 2.0, [(grind(541, 0.5, 400, 140), 0.0, 0.6), (rumble(542, 1.6), 0.1, 0.7), (rocks(543, 1.0, 12, 1.4), 0.4, 0.9),
      (thud(544, 1.7), 0.9, 1.0), (gravel(545, 0.9, -8, 1600), 1.0, 0.6)])

# ---------------------------------------------------------------- Mirage Djinn (ranged)
alert("MirageDjinn", "ลมกระซิบหวิวๆ + ทรายสะบัด", 0.9, [(airy(551, 0.85, 0, 700, 0.5, 1700, 1, 800), 0.0, 1.0), (gravel(552, 0.3, 2, 3400), 0.2, 0.4)])
attack("MirageDjinn", "หมุนมือวนลม แล้วสะบัดพายุทรายพุ่งไป", 0.85, [(airy(553, 0.45, 0, 500, 1, 1800), 0.0, 0.7), (F.suck(0.3, 554, 300, 1800), 0.1, 0.5),
       (puff(555, 0.35, 3400), 0.34, 1.0), (airy(556, 0.4, 0, 1800, 1, 600), 0.34, 0.6), (gravel(557, 0.3, 3, 3600), 0.36, 0.5)])
make("MirageDjinn", "5_MirageDjinn_Impact", "พายุทรายโดนเรา", "ฟุ้งทรายวูบ", 0.7,
     [(puff(558, 0.45, 3600), 0.0, 1.0), (gravel(559, 0.4, 2, 3200), 0.0, 0.7), (airy(560, 0.45, 0, 1500, 1, 500), 0.04, 0.5)])
death("MirageDjinn", "ลมคลายตัวหวิวลง ไหเคาะกึกเบาๆ แล้วเงียบ", 1.5, [(airy(561, 1.0, 0, 1800, 1, 300), 0.0, 1.0), (knock(562, 0.9), 0.8, 0.5),
      (gravel(563, 0.6, -2, 2400), 0.6, 0.5), (puff(564, 0.4), 0.85, 0.5)])

print(sum(len(r) for r in SETS.values()), "sounds in", OUT)
