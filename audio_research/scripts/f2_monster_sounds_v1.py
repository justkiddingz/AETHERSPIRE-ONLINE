"""FLOOR 2 MONSTER SOUNDS v1 (2026-12-09). Per monster: alert ("!"), basic attack, death; + the heavy moves and the mist
ball impact. The user asked to put them straight in game this time ("เสียงให้ครบถ้วนแล้วเอาเข้าเกมได้เลย").
Same layers / mastering as Floor 1 (the helper part of f1_monster_sounds_v1.py is reused: noise / foley only).
Timeline: basic melee files start with the 0.45 s tell (blow at HIT); HEAVY files start with the red warning and the blow
sits at the move's wind-up time (Config: Bogtoad 0.9, Lurker 1.1, Bloatcap 1.5, Golem 1.5, Eel 1.2 s).
    .venv/Scripts/python.exe scripts/f2_monster_sounds_v1.py
"""
import os

_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "f1_monster_sounds_v1.py"), encoding="utf-8").read()
exec(_src.split("# ---------------------------------------------------------------- Slime")[0])
OUT = os.path.join(OUTPUT, "f2_monsters_v1")


def heavy(m, note, dur, layers):
    make(m, "4_%s_Heavy" % m, "ท่าหนัก", note, dur, layers, -2.5)


def crackle(seed, dur, n):
    """electric snaps: very short bright noise clicks (no tone)"""
    r = rng(seed)
    x = np.zeros(n_of(dur))
    for k in range(n):
        d = r.uniform(0.003, 0.014)
        b = bp(r.standard_normal(n_of(d)), 1400, r.uniform(3800, 6500)) * np.exp(-t_axis(d) / (d * 0.3))
        place(x, nrm(b), r.uniform(0, max(0.01, dur - 0.03)), r.uniform(0.25, 1.0))
    return nrm(x)


def wet_fall(seed, size=1.0):
    """a body dropping into mud"""
    x = np.zeros(n_of(0.55 * size))
    place(x, thud(seed, size), 0.0, 1.0)
    place(x, F.splash(seed + 1, 0.25 * size), 0.01, 0.7)
    place(x, squish(seed + 2, 0.18 * size, False), 0.05, 0.5)
    return nrm(x)


# ---------------------------------------------------------------- Bogtoad
def croak(seed, dur=0.28):
    x = voice(seed, dur, glide(dur, 0, 260, 0.4, 430, 1, 200), -9, rasp=26, rough=0.02, q=2.2, breath=0.7, attack=0.08)
    return nrm(lp(x, 2400))


alert("Bogtoad", "อ๊บ สองที", 0.7, [(croak(201, 0.22), 0.0, 0.8), (croak(202, 0.34), 0.28, 1.0)])
attack("Bogtoad", "ย่อตัว กระโดด แล้วทับลงโคลน", 0.95, [(squish(203, 0.18, False), 0.0, 0.5), (F.whoosh(0.28, 204, 220, 900), 0.18, 0.5),
       (thud(205, 1.2), HIT, 1.0), (F.splash(206, 0.3), HIT, 0.8), (squish(207, 0.2, False), HIT + 0.02, 0.5)])
heavy("Bogtoad", "อ้าปาก แลบลิ้นแปะ แล้วกระชาก", 1.5, [(F.suck(0.45, 208, 200, 900), 0.2, 0.5), (croak(209, 0.2), 0.3, 0.5),
      (F.swish(0.14, 500, 2600, 210), 0.82, 0.9), (squish(211, 0.1, True), 0.9, 1.0), (knock(212, 0.5), 0.9, 0.6),
      (F.whoosh(0.28, 213, 900, 250), 0.98, 0.65), (squish(214, 0.16, False), 1.16, 0.6)])
death("Bogtoad", "ร้องอ๊บเสียงตก พลิกหงายลงโคลน", 1.3, [(voice(215, 0.55, glide(0.55, 0, 430, 1, 150), -10, rasp=18, rough=0.05, q=2.2), 0.0, 0.9),
      (wet_fall(216, 1.2), 0.6, 1.0), (F.bubble_pops(217, 0.4, -9, (1.1, 0.6)), 0.85, 0.35)])

# ---------------------------------------------------------------- Mire Leech
alert("MireLeech", "ตัวเหนียวยืดขึ้น + ขู่เบาๆ", 0.65, [(squish(221, 0.28, True), 0.0, 0.9), (F.hp(puff(222, 0.35, 4200), 900), 0.22, 0.7)])
attack("MireLeech", "ง้างหัว ฉกงับ แล้วดูดจ๊วบๆ", 1.2, [(squish(223, 0.24, True), 0.05, 0.55), (F.swish(0.18, 350, 1500, 224), 0.3, 0.55),
       (squish(225, 0.16, False), HIT, 1.0), (F.stab(226, 0.08), HIT, 0.6), (F.suck(0.2, 227, 300, 1500), HIT + 0.12, 0.7),
       (squish(228, 0.14, True), HIT + 0.3, 0.7), (squish(229, 0.14, True), HIT + 0.48, 0.55)])
death("MireLeech", "แฟบ ละลายเป็นเมือก", 1.3, [(squish(230, 0.35, True), 0.0, 0.8), (squish(231, 0.5, False), 0.35, 1.0),
      (F.splash(232, 0.3), 0.55, 0.7), (F.bubble_pops(233, 0.5, -10, (1.0, 0.5)), 0.7, 0.5)])


# ---------------------------------------------------------------- Mistwisp (ranged)
def airy(seed, dur, *pts):
    t = t_axis(dur)
    x = moving_bp(rng(seed).standard_normal(len(t)), glide(dur, *pts), 2.4) * wobble(seed + 1, dur, 7, 0.45)
    return nrm(x * env_ar(len(t), dur * 0.35, dur * 0.65, 1.3))


alert("Mistwisp", "ลมกระซิบวูบ", 0.85, [(airy(241, 0.8, 0, 600, 0.45, 1500, 1, 700), 0.0, 1.0), (F.suck(0.3, 242, 500, 1900), 0.05, 0.35)])
attack("Mistwisp", "ยกโคม รวบหมอก แล้วปล่อยลูกหมอก", 0.8, [(F.suck(0.3, 243, 300, 1700), 0.0, 0.6), (puff(244, 0.35, 3200), 0.3, 1.0),
       (airy(245, 0.4, 0, 1700, 1, 600), 0.3, 0.6)])
make("Mistwisp", "5_Mistwisp_Impact", "ลูกหมอกโดนเรา", "แตกฟุ้งเย็นๆ", 0.7,
     [(puff(246, 0.45, 3600), 0.0, 1.0), (F.splash(247, 0.16), 0.0, 0.3), (airy(248, 0.45, 0, 1400, 1, 500), 0.04, 0.5)])
death("Mistwisp", "หมอกคลายตัว โคมตกแตกเบาๆ", 1.4, [(airy(249, 0.9, 0, 1600, 1, 300), 0.0, 1.0), (knock(250, 0.7), 0.75, 0.6),
      (twig(251, 4, 0.16), 0.76, 0.5), (puff(252, 0.4), 0.8, 0.5)])


# ---------------------------------------------------------------- Swamp Lurker
def hiss(seed, dur=0.5):
    t = t_axis(dur)
    x = bp(rng(seed).standard_normal(len(t)), 1100, 4200) * wobble(seed + 1, dur, 42, 0.4)
    return nrm(x * env_ar(len(t), dur * 0.25, dur * 0.75, 1.3))


alert("SwampLurker", "ฟ่อ + ครางในคอต่ำๆ", 0.95, [(hiss(261, 0.55), 0.0, 0.7),
      (voice(262, 0.7, glide(0.7, 0, 160, 0.5, 260, 1, 150), -15, rasp=44, rough=0.05), 0.18, 1.0)])
attack("SwampLurker", "อ้าปากกว้าง พุ่ง แล้วงับดังป๊อบ", 0.9, [(hiss(263, 0.3), 0.02, 0.5), (F.whoosh(0.26, 264, 250, 1200), 0.22, 0.55),
       (knock(265, 1.2), HIT, 1.0), (F.stab(266, 0.1), HIT, 0.75), (thud(267, 0.8), HIT, 0.6), (F.splash(268, 0.2), HIT + 0.03, 0.4)])
heavy("SwampLurker", "ขดตัว แล้วหมุนฟาดหางรอบตัว", 1.8, [(voice(269, 0.5, glide(0.5, 0, 180, 1, 330), -13, rasp=40, rough=0.1), 0.1, 0.7),
      (gravel(270, 0.3, -5), 0.5, 0.45), (F.whoosh(0.5, 271, 200, 1300, 0.65), 0.72, 1.0), (thud(272, 1.1), 1.1, 0.9),
      (F.splash(273, 0.35), 1.1, 0.8), (gravel(274, 0.45, -6), 1.14, 0.55)])
death("SwampLurker", "ครางยาว พลิกตะแคงล้ม", 1.6, [(voice(275, 0.8, glide(0.8, 0, 300, 1, 110), -15, rasp=22, rough=0.15), 0.0, 0.9),
      (hiss(276, 0.4), 0.45, 0.3), (wet_fall(277, 1.4), 0.75, 1.0)])

# ---------------------------------------------------------------- Bloatcap
alert("Bloatcap", "พุงเดือดปุดๆ แล้วพ่นลม", 0.75, [(F.bubble_pops(281, 0.45, -11, (0.8, 1.4)), 0.0, 0.8), (squish(282, 0.2, True), 0.15, 0.6),
      (puff(283, 0.3), 0.4, 0.9)])
heavy("Bloatcap", "พองตัว สั่น แล้วระเบิดสปอร์", 2.3, [(F.suck(1.2, 284, 160, 1100), 0.15, 0.75), (F.bubble_pops(285, 1.2, -10, (0.6, 1.9)), 0.25, 0.6),
      (squish(286, 0.5, True), 0.9, 0.5), (puff(287, 0.6, 3000), 1.5, 1.0), (thud(288, 1.2), 1.5, 0.9), (F.dark_whoomp(289, 0.45), 1.5, 0.7),
      (lp(F.sizzle(290, 0.6), 3200), 1.58, 0.35)])
death("Bloatcap", "ลมรั่วฟืด แฟบ หมวกหลุด", 1.5, [(voice(291, 0.65, glide(0.65, 0, 800, 1, 220), -5, rasp=24, rough=0.4, breath=1.0), 0.0, 0.8),
      (puff(292, 0.45), 0.5, 0.7), (wet_fall(293, 0.9), 0.7, 0.9), (knock(294, 0.8), 0.95, 0.4)])

# ---------------------------------------------------------------- Marsh Stalker
alert("MarshStalker", "แควก! สะบัดปีก", 0.7, [(voice(301, 0.3, glide(0.3, 0, 800, 0.25, 1300, 1, 750), -2, rasp=70, rough=0.08, q=2.3), 0.0, 1.0),
      (rustle(302, 0.3, 45), 0.22, 0.7), (F.whoosh(0.2, 303, 300, 1100), 0.24, 0.4)])
attack("MarshStalker", "หดคอ แล้วจิกพุ่งด้วยจะงอย", 0.75, [(rustle(304, 0.22, 40), 0.05, 0.45), (F.swish(0.16, 600, 3200, 305), 0.32, 0.8),
       (F.stab(306, 0.09), HIT, 1.0), (knock(307, 0.55), HIT, 0.9), (twig(308, 2, 0.08), HIT + 0.01, 0.45)])
death("MarshStalker", "ร้องแหบ ปีกตี แล้วล้ม", 1.5, [(voice(309, 0.55, glide(0.55, 0, 1200, 1, 500), -4, rasp=55, rough=0.1, q=2.3), 0.0, 0.9),
      (rustle(310, 0.6, 55), 0.3, 0.8), (F.whoosh(0.22, 311, 350, 900), 0.4, 0.35), (wet_fall(312, 0.9), 0.8, 0.9)])

# ---------------------------------------------------------------- Bog Golem
alert("BogGolem", "โคลนหนืดลุกขึ้น หินครูด", 1.1, [(squish(321, 0.5, True), 0.0, 0.7), (rumble(322, 0.9), 0.05, 0.8),
      (grind(323, 0.55, 140, 380), 0.2, 0.6), (F.bubble_pops(324, 0.5, -12, (0.7, 1.1)), 0.4, 0.45)])
attack("BogGolem", "ยกกำปั้น แล้วทุบพื้นโคลน", 1.2, [(grind(325, 0.35, 150, 400), 0.0, 0.5), (F.whoosh(0.3, 326, 160, 700, 0.55), 0.2, 0.7),
       (thud(327, 1.5), HIT, 1.0), (F.splash(328, 0.35), HIT, 0.75), (rocks(329, 0.3, 6), HIT + 0.02, 0.55), (gravel(330, 0.4, -7), HIT + 0.05, 0.35)])
heavy("BogGolem", "ควักโคลน เหวี่ยง แล้วก้อนโคลนตกกระแทก", 2.2, [(squish(331, 0.4, True), 0.15, 0.8), (grind(332, 0.4, 160, 420), 0.2, 0.45),
      (F.whoosh(0.5, 333, 160, 850, 0.6), 0.78, 0.8), (F.splash(334, 0.45), 1.5, 1.0), (thud(335, 1.2), 1.5, 0.9),
      (squish(336, 0.3, False), 1.52, 0.7), (F.bubble_pops(337, 0.35, -10, (1.0, 0.6)), 1.65, 0.3)])
death("BogGolem", "ร่างโคลนทรุดครืนเป็นกอง", 1.8, [(grind(338, 0.5, 400, 130), 0.0, 0.6), (rumble(339, 1.3), 0.15, 0.7),
      (squish(340, 0.6, False), 0.4, 0.9), (rocks(341, 0.6, 7, 1.3), 0.6, 0.7), (wet_fall(342, 1.6), 0.8, 1.0)])

# ---------------------------------------------------------------- Voltgill Eel
alert("VoltgillEel", "ฟ่อ + ไฟช็อตแปล๊บ", 0.7, [(hiss(351, 0.4), 0.0, 0.7), (crackle(352, 0.3, 16), 0.18, 0.9), (squish(353, 0.16, True), 0.02, 0.4)])
heavy("VoltgillEel", "ชูคอ สะสมไฟ แล้วปล่อยสายฟ้า", 2.0, [(F.suck(0.9, 354, 400, 2600), 0.2, 0.5), (crackle(355, 0.9, 38), 0.25, 0.55),
      (hiss(356, 0.5), 0.65, 0.35), (crackle(357, 0.3, 60), 1.2, 1.0), (F.swish(0.18, 700, 3800, 358), 1.18, 0.7), (thud(359, 0.9), 1.2, 0.85),
      (lp(F.sizzle(360, 0.5), 4500), 1.24, 0.55), (crackle(361, 0.4, 12), 1.5, 0.35)])
death("VoltgillEel", "ไฟรั่วแปล๊บๆ แล้วฟุบลง", 1.5, [(squeak(362, 0.35, 0, 1500, 1, 600), 0.0, 0.7), (crackle(363, 0.9, 20), 0.15, 0.6),
      (wet_fall(364, 1.1), 0.75, 1.0)])

print(sum(len(r) for r in SETS.values()), "sounds in", OUT)
