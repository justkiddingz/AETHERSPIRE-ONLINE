"""Greatsword skill icons (fire palette) - same drawing kit as skill_icons.py (bow icons).

    python tools/icons/sword_icons.py [name ...]     -> Assets/Icons/sword_*.png + Assets/Icons/_sheet_sword.png
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skill_icons import (FIRE, OUT, S, Image, ImageDraw, ImageFilter, add, base_bg, blank, contact_sheet,  # noqa: E402
                         finish, glow_pass, impact, over, sparkles, target_blob)


def draw_sword(img, pal, tip, angle, length, width=1.0, burning=False):
    """Ember Greatsword: wide steel blade with a glowing ember core line, gold guard, dark grip. angle = tip direction"""
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    nx, ny = -dy, dx
    tx, ty = tip
    bw = 34 * width
    base = (tx - dx * length, ty - dy * length)
    core, glow = blank(), blank()
    dc, dg = ImageDraw.Draw(core), ImageDraw.Draw(glow)

    def blade_poly(k, tipback):
        return [(tx - dx * tipback * 0.4, ty - dy * tipback * 0.4),
                (tx - dx * tipback + nx * bw * k, ty - dy * tipback + ny * bw * k),
                (base[0] + nx * bw * k, base[1] + ny * bw * k), (base[0] - nx * bw * k, base[1] - ny * bw * k),
                (tx - dx * tipback - nx * bw * k, ty - dy * tipback - ny * bw * k)]

    outer = blade_poly(1.0, 60 * width)
    dg.polygon(outer, fill=pal["glow"] + (255,))
    dc.polygon(outer, fill=(70, 62, 66, 255))
    dc.polygon(blade_poly(0.62, 70 * width), fill=(178, 174, 182, 255))
    dc.line([(tx - dx * 50, ty - dy * 50), (base[0] + dx * 10, base[1] + dy * 10)], fill=pal["glow"] + (255,), width=int(9 * width))
    dc.line([(tx - dx * 60, ty - dy * 60), (base[0] + dx * 20, base[1] + dy * 20)], fill=pal["core"] + (255,), width=max(2, int(3 * width)))
    gw = bw * 2.4  # guard
    dc.line([(base[0] + nx * gw, base[1] + ny * gw), (base[0] - nx * gw, base[1] - ny * gw)], fill=(205, 150, 60, 255), width=int(22 * width))
    r = 16 * width
    dc.ellipse((base[0] - r, base[1] - r, base[0] + r, base[1] + r), fill=pal["deep"] + (255,))
    hb = (base[0] - dx * 150 * width, base[1] - dy * 150 * width)
    dc.line([base, hb], fill=(70, 40, 28, 255), width=int(18 * width))
    r = 18 * width
    dc.ellipse((hb[0] - r, hb[1] - r, hb[0] + r, hb[1] + r), fill=(205, 150, 60, 255))
    img = add(img, glow, 30 if burning else 18, 1.0 if burning else 0.7)
    return over(img, core)


def crescent(img, pal, cx, cy, r, a0, a1, width):
    """a crescent slash: arc a0 -> a1 (deg), thickest in the middle, razor-thin at both ends"""
    steps = 60

    def band(k):
        o, i = [], []
        for n in range(steps + 1):
            t = n / steps
            ang = math.radians(a0 + (a1 - a0) * t)
            w = width * k * math.sin(math.pi * t) ** 0.8
            o.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
            i.append((cx + math.cos(ang) * (r - w), cy + math.sin(ang) * (r - w)))
        return o + i[::-1]

    layer = blank()
    ImageDraw.Draw(layer).polygon(band(1.0), fill=pal["glow"] + (255,))
    core = blank()
    ImageDraw.Draw(core).polygon(band(0.4), fill=pal["core"] + (255,))
    img = add(img, layer, 34, 1.0)
    img = over(img, layer)
    return glow_pass(img, core, blurs=((10, 0.8),))


def flames(img, pal, cx, cy, w, h, seed, n=14):
    """a bed of flame tongues rising from (cx, cy) across width w"""
    rng = random.Random(seed)
    outer, inner = blank(), blank()
    do, di = ImageDraw.Draw(outer), ImageDraw.Draw(inner)
    for _ in range(n):
        x = cx + rng.uniform(-w / 2, w / 2)
        fh = h * rng.uniform(0.45, 1.0) * max(0.25, 1 - abs(x - cx) / (w * 0.7))
        fw = rng.uniform(28, 55)
        lean = rng.uniform(-25, 25)
        do.polygon([(x - fw, cy), (x - fw * 0.5 + lean * 0.3, cy - fh * 0.5), (x + lean, cy - fh),
                    (x + fw * 0.5 + lean * 0.3, cy - fh * 0.5), (x + fw, cy)], fill=pal["glow"] + (230,))
        di.polygon([(x - fw * 0.45, cy), (x + lean * 0.6, cy - fh * 0.6), (x + fw * 0.45, cy)], fill=pal["core"] + (255,))
    img = add(img, outer, 30, 1.0)
    img = over(img, outer.filter(ImageFilter.GaussianBlur(3)))
    return glow_pass(img, inner, blurs=((12, 0.8),))


def embers(img, pal, n, seed, area=(80, 80, S - 80, S - 80)):
    rng = random.Random(seed)
    e = blank()
    d = ImageDraw.Draw(e)
    for _ in range(n):
        x, y, r = rng.uniform(area[0], area[2]), rng.uniform(area[1], area[3]), rng.uniform(3, 8)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(pal["core"] if rng.random() < 0.4 else pal["glow"]) + (255,))
    return glow_pass(img, e, blurs=((8, 0.9),))


def pips(img, pal, n, x0=150, y=860):
    p = blank()
    d = ImageDraw.Draw(p)
    for k in range(n):
        x = x0 + k * 70
        d.polygon([(x, y - 30), (x + 26, y), (x, y + 30), (x - 26, y)], fill=pal["core"] + (255,))
    return glow_pass(img, p, blurs=((12, 0.9),))


def arrows(img, pal, xs, y0, y1):
    """big up/down motion arrows (direction = from y0 to y1)"""
    a = blank()
    d = ImageDraw.Draw(a)
    s = 1 if y1 > y0 else -1
    for x in xs:
        d.line([(x, y0), (x, y1 - s * 30)], fill=pal["core"] + (255,), width=12)
        d.polygon([(x - 28, y1 - s * 40), (x, y1 + s * 10), (x + 28, y1 - s * 40)], fill=pal["core"] + (255,))
    return glow_pass(img, a, blurs=((14, 1.0),))


def crater(img, pal, cx=512, cy=850, rx=360, ry=90):
    c = blank()
    d = ImageDraw.Draw(c)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=pal["deep"] + (255,))
    d.ellipse((cx - rx * 0.7, cy - ry * 0.55, cx + rx * 0.7, cy + ry * 0.55), fill=pal["core"] + (255,))
    return glow_pass(img, c, blurs=((50, 1.0), (20, 1.0)))


# ---------------------------------------------------------------- the 11 greatsword icons
def sword_power_slash():
    pal = FIRE
    img = base_bg(pal, (0.5, 0.5), seed=40)
    for r, a0, w in ((390, 30, 50), (305, 160, 42), (220, 290, 34)):  # three spins
        img = crescent(img, pal, 512, 512, r, a0, a0 + 250, w)
    img = draw_sword(img, pal, (760, 300), -40, 330, 0.9)
    img = embers(img, pal, 30, 41)
    return finish(img, "sword_power_slash")


def sword_flame_wave():
    pal = FIRE
    img = base_bg(pal, (0.5, 0.75), seed=42)
    for k, (x, h) in enumerate(((330, 260), (540, 380), (760, 520))):  # the wave grows as it runs forward
        img = flames(img, pal, x, 880, 250, h, 43 + k, n=12)
    img = draw_sword(img, pal, (200, 880), 100, 320, 0.85, burning=True)  # cut down into the ground
    img = arrows(img, pal, [], 0, 0)
    fw = blank()
    d = ImageDraw.Draw(fw)
    d.line([(300, 560), (860, 560)], fill=FIRE["core"] + (255,), width=12)
    d.polygon([(840, 520), (910, 560), (840, 600)], fill=FIRE["core"] + (255,))
    img = glow_pass(img, fw, blurs=((14, 1.0),))
    img = embers(img, pal, 25, 44)
    return finish(img, "sword_flame_wave")


def sword_leap_slam():
    pal = FIRE
    img = base_bg(pal, (0.5, 0.75), seed=45)
    img = crater(img, pal)
    rng = random.Random(46)
    rocks = blank()
    d = ImageDraw.Draw(rocks)
    for i in range(9):
        a = math.radians(200 + i * 17)
        x, y = 512 + math.cos(a) * 330, 850 + math.sin(a) * 80
        h = rng.uniform(120, 260)
        d.polygon([(x - 40, y + 20), (x - 15, y - h), (x + 25, y - h * 0.8), (x + 45, y + 20)],
                  fill=(70, 34, 28, 255), outline=pal["glow"] + (255,), width=6)
    img = over(img, rocks)
    img = draw_sword(img, pal, (512, 850), 90, 560, 1.15, burning=True)  # plunged straight down
    img = impact(img, pal, [(512, 850)], 47, n=16, spread=(math.pi * 1.05, math.pi * 1.95), size=1.6)
    img = embers(img, pal, 40, 48)
    return finish(img, "sword_leap_slam")


def sword_cinder_cleave():
    pal = FIRE
    img = base_bg(pal, (0.6, 0.5), seed=49)
    img = target_blob(img, 640, 520, 110, pal)
    img = crescent(img, pal, 560, 640, 320, 210, 320, 42)  # rising cut
    img = crescent(img, pal, 720, 400, 320, 30, 140, 42)  # down cut
    img = draw_sword(img, pal, (900, 520), 0, 520, 0.9, burning=True)  # the thrust through
    img = impact(img, pal, [(900, 520)], 50, n=14, spread=(math.radians(-70), math.radians(70)), size=1.4)
    img = pips(img, pal, 3)
    return finish(img, "sword_cinder_cleave")


def sword_searing_uppercut():
    pal = FIRE
    img = base_bg(pal, (0.5, 0.6), seed=51)
    img = flames(img, pal, 560, 920, 330, 820, 52, n=16)  # column of fire
    img = crescent(img, pal, 820, 620, 420, 150, 245, 58)  # vertical rising crescent
    img = target_blob(img, 560, 250, 90, pal, ring=False)  # launched up
    img = arrows(img, pal, [400, 720], 520, 330)
    img = embers(img, pal, 30, 53)
    return finish(img, "sword_searing_uppercut")


def sword_inferno_slam():
    pal = FIRE
    img = base_bg(pal, (0.5, 0.75), seed=54)
    img = crater(img, pal, rx=350, ry=80)
    img = flames(img, pal, 512, 860, 640, 240, 55, n=14)
    img = target_blob(img, 512, 720, 120, pal, ring=False)  # slammed into the crater
    hand = blank()  # the gripping fist coming down on it
    d = ImageDraw.Draw(hand)
    d.rectangle((462, 120, 562, 340), fill=(40, 22, 18, 255), outline=pal["glow"] + (255,), width=8)
    d.rounded_rectangle((400, 330, 624, 520), 50, fill=(40, 22, 18, 255), outline=pal["glow"] + (255,), width=8)
    for k in range(4):
        x = 420 + k * 52
        d.rounded_rectangle((x, 480, x + 44, 590), 20, fill=(40, 22, 18, 255), outline=pal["glow"] + (255,), width=6)
    img = add(img, hand, 20, 0.8)
    img = over(img, hand)
    img = arrows(img, pal, [300, 724], 300, 580)
    img = impact(img, pal, [(512, 830)], 56, n=14, spread=(math.pi * 1.05, math.pi * 1.95), size=1.5)
    return finish(img, "sword_inferno_slam")


def sword_blazing_blade():
    pal = FIRE
    img = base_bg(pal, (0.5, 0.45), seed=57)
    img = draw_sword(img, pal, (512, 120), -90, 640, 1.2, burning=True)
    rng = random.Random(58)  # flames licking up the whole blade
    fl = blank()
    d = ImageDraw.Draw(fl)
    for _ in range(22):
        y = rng.uniform(170, 720)
        x = 512 + rng.uniform(-40, 40)
        h = rng.uniform(90, 170)
        side = rng.choice((-1, 1))
        d.polygon([(x - 26, y), (x + side * 40, y - h * 0.6), (x + side * 22, y - h), (x + 26, y)], fill=pal["glow"] + (200,))
    img = add(img, fl, 22, 1.0)
    img = over(img, fl.filter(ImageFilter.GaussianBlur(4)))
    img = embers(img, pal, 45, 59)
    return finish(img, "sword_blazing_blade")


def sword_battle_focus():
    pal = FIRE
    gold = dict(pal, glow=(255, 205, 80), core=(255, 245, 200))
    img = base_bg(pal, (0.5, 0.5), seed=60)
    circ = blank()
    d = ImageDraw.Draw(circ)
    for r, w in ((400, 10), (330, 5), (230, 8)):
        d.ellipse((512 - r, 512 - r, 512 + r, 512 + r), outline=gold["glow"] + (255,), width=w)
    for k in range(2):  # hexagram
        pts = [(512 + math.cos(math.radians(90 + k * 60 + i * 120)) * 230, 512 + math.sin(math.radians(90 + k * 60 + i * 120)) * 230)
               for i in range(3)]
        d.polygon(pts, outline=gold["core"] + (255,), width=6)
    for i in range(16):
        a = math.radians(i * 22.5)
        x, y = 512 + math.cos(a) * 365, 512 + math.sin(a) * 365
        d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=gold["core"] + (255,))
    img = glow_pass(img, circ, blurs=((30, 1.0), (10, 0.8)))
    eye = blank()  # crit reticle / focused eye
    d = ImageDraw.Draw(eye)
    d.ellipse((392, 432, 632, 592), outline=gold["core"] + (255,), width=12)
    d.ellipse((462, 462, 562, 562), fill=gold["glow"] + (255,))
    d.ellipse((492, 492, 532, 532), fill=(30, 12, 6, 255))
    for a in (0, 90, 180, 270):
        r = math.radians(a)
        d.line([(512 + math.cos(r) * 150, 512 + math.sin(r) * 150), (512 + math.cos(r) * 200, 512 + math.sin(r) * 200)],
               fill=gold["core"] + (255,), width=12)
    img = glow_pass(img, eye, blurs=((24, 1.0),))
    img = sparkles(img, gold, 24, 61)
    return finish(img, "sword_battle_focus")


def sword_ember_heart():
    blood = dict(FIRE, glow=(235, 45, 55), core=(255, 200, 190), deep=(150, 20, 30), bg0=(36, 8, 10), bg1=(110, 22, 30))
    img = base_bg(blood, (0.5, 0.5), seed=62)
    pts = []
    for i in range(80):
        t = i / 80 * math.tau
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((512 + x * 19, 470 - y * 19))
    heart = blank()
    ImageDraw.Draw(heart).polygon(pts, fill=blood["glow"] + (255,))
    img = add(img, heart, 60, 1.0)
    img = over(img, heart)
    core = blank()
    ImageDraw.Draw(core).polygon([(512 + (x - 512) * 0.55, 455 + (y - 470) * 0.55) for x, y in pts], fill=blood["core"] + (255,))
    img = glow_pass(img, core, blurs=((30, 1.0),))
    beat = blank()  # heartbeat line
    ImageDraw.Draw(beat).line([(90, 830), (330, 830), (380, 750), (440, 910), (500, 710), (560, 830), (934, 830)],
                              fill=blood["core"] + (255,), width=10, joint="curve")
    img = glow_pass(img, beat, blurs=((14, 1.0),))
    img = embers(img, blood, 30, 63)
    return finish(img, "sword_ember_heart")


def sword_parry():
    pal = FIRE
    img = base_bg(pal, (0.5, 0.5), seed=64)
    img = draw_sword(img, pal, (790, 240), -45, 640, 1.0)  # low diagonal guard
    b = blank()  # an incoming blow glancing off the blade
    d = ImageDraw.Draw(b)
    d.line([(170, 170), (500, 430)], fill=pal["core"] + (200,), width=10)
    d.line([(560, 470), (270, 760)], fill=pal["core"] + (255,), width=12)
    d.polygon([(250, 700), (210, 800), (310, 760)], fill=pal["core"] + (255,))
    img = glow_pass(img, b, blurs=((16, 1.0),))
    img = impact(img, pal, [(540, 455)], 65, n=22, size=1.8)
    img = crescent(img, pal, 560, 470, 330, 100, 200, 36)  # the counter cut
    return finish(img, "sword_parry")


def sword_bulwark():
    pal = FIRE
    blue = dict(pal, glow=(90, 180, 255), core=(220, 240, 255), deep=(30, 80, 200))
    img = base_bg(pal, (0.5, 0.5), seed=66)
    hexl = blank()  # hexagonal armour lattice
    d = ImageDraw.Draw(hexl)
    R = 70
    for row in range(-5, 6):
        for col in range(-5, 6):
            cx = 512 + col * R * 1.5
            cy = 520 + row * R * 1.732 + (col % 2) * R * 0.866
            if (cx - 512) ** 2 + (cy - 520) ** 2 > 390 ** 2:
                continue
            pts = [(cx + math.cos(math.radians(60 * k)) * R * 0.92, cy + math.sin(math.radians(60 * k)) * R * 0.92) for k in range(6)]
            d.polygon(pts, outline=blue["glow"] + (230,), width=5)
    img = glow_pass(img, hexl, blurs=((16, 0.9),))
    img = draw_sword(img, pal, (512, 160), -90, 560, 1.25)  # the blade held up as a shield
    sh = blank()
    ImageDraw.Draw(sh).arc((140, 200, 884, 960), 200, 340, fill=blue["core"] + (255,), width=18)
    img = glow_pass(img, sh, blurs=((24, 1.0),))
    img = impact(img, blue, [(250, 360), (790, 360)], 67, n=10, size=1.0)
    return finish(img, "sword_bulwark")


ICONS = {f.__name__: f for f in (sword_power_slash, sword_flame_wave, sword_leap_slam, sword_cinder_cleave,
                                 sword_searing_uppercut, sword_inferno_slam, sword_blazing_blade, sword_battle_focus,
                                 sword_ember_heart, sword_parry, sword_bulwark)}

if __name__ == "__main__":
    names = sys.argv[1:] or list(ICONS)
    for n in names:
        ICONS[n]()
    contact_sheet(list(ICONS), os.path.join(OUT, "_sheet_sword.png"))
