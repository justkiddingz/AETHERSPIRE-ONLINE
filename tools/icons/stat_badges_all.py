"""All stat badges in the painted medallion style (approved on STR / DEX / INT, user 2026-12-02).
Reuses the frame / plate / paint helpers of stat_badges_painted.py; adds a painted symbol per stat.
Writes Assets/Icons/Stats/painted/<name>.png (256 px) and the game atlas Assets/Icons/Stats/stat_atlas_painted.png
(6 x 6 cells of 128 px, same ORDER as Shared.StatIcons).
    python tools/icons/stat_badges_all.py
"""
import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
L = {"__name__": "stat_badges_lib", "__file__": os.path.join(HERE, "stat_badges_painted.py")}
exec(open(os.path.join(HERE, "stat_badges_painted.py"), encoding="utf-8").read(), L)
S, C = L["S"], L["C"]
layer, paint, glow, grain = L["layer"], L["paint"], L["glow"], L["grain"]
mask_poly, mask_ellipse, rrect, taper_stroke = L["mask_poly"], L["mask_ellipse"], L["rrect"], L["taper_stroke"]

# ---- fast numpy gradients (replace the slow pure-python ones)
YY, XX = np.mgrid[0:S, 0:S].astype(np.float32)


def lin_grad(c0, c1, angle_deg):
    a = math.radians(angle_deg)
    t = np.clip(((XX - C) * math.cos(a) + (YY - C) * math.sin(a)) / (S * 0.7) + 0.5, 0, 1)[..., None]
    rgb = np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t
    return Image.fromarray(np.dstack([rgb, np.full((S, S, 1), 255, np.float32)]).astype(np.uint8), "RGBA")


def radial(c_in, c_out, cx, cy, r, power=1.0):
    t = (np.clip(np.hypot(XX - cx, YY - cy) / r, 0, 1) ** power)[..., None]
    rgb = np.array(c_in, np.float32) * (1 - t) + np.array(c_out, np.float32) * t
    return Image.fromarray(np.dstack([rgb, np.full((S, S, 1), 255, np.float32)]).astype(np.uint8), "RGBA")


L["lin_grad"], L["radial"] = lin_grad, radial


def rot(pts, deg, cx=C, cy=C):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


STEEL = lambda: lin_grad((238, 242, 250), (70, 78, 95), 55)
GOLD = lambda: lin_grad((255, 228, 140), (150, 92, 22), 55)
WOOD = lambda: lin_grad((190, 120, 70), (80, 45, 25), 45)
LEATHER = lambda: lin_grad((150, 90, 50), (60, 32, 18), 60)


def P(pts, fill, ow=9, rim_a=170, base=None):
    paint(base, mask_poly(pts), fill, ow=ow, rim_a=rim_a)


def E(box, fill, base, ow=9, rim_a=170):
    paint(base, mask_ellipse(box), fill, ow=ow, rim_a=rim_a)


def sword_at(s, cx, cy, ang, length=430, width=46, scale=1.0):
    w, l = width * scale, length * scale
    blade = [(cx - w / 2, cy - l * 0.2), (cx + w / 2, cy - l * 0.2), (cx + w / 2, cy - l * 0.82), (cx, cy - l), (cx - w / 2, cy - l * 0.82)]
    P(rot(blade, ang, cx, cy), STEEL(), base=s, rim_a=220)
    fuller = [(cx - 5 * scale, cy - l * 0.24), (cx + 5 * scale, cy - l * 0.24), (cx + 5 * scale, cy - l * 0.78), (cx - 5 * scale, cy - l * 0.78)]
    f = layer()
    ImageDraw.Draw(f).polygon(rot(fuller, ang, cx, cy), fill=(80, 90, 110, 160))
    s.alpha_composite(f)
    guard = [(cx - 110 * scale, cy - l * 0.2), (cx + 110 * scale, cy - l * 0.2), (cx + 95 * scale, cy - l * 0.12), (cx - 95 * scale, cy - l * 0.12)]
    P(rot(guard, ang, cx, cy), GOLD(), base=s, rim_a=220)
    grip = [(cx - 18 * scale, cy - l * 0.12), (cx + 18 * scale, cy - l * 0.12), (cx + 18 * scale, cy + l * 0.12), (cx - 18 * scale, cy + l * 0.12)]
    P(rot(grip, ang, cx, cy), LEATHER(), base=s)
    px, py = rot([(cx, cy + l * 0.16)], ang, cx, cy)[0]
    E((px - 30 * scale, py - 30 * scale, px + 30 * scale, py + 30 * scale), GOLD(), s)


def star_pts(n, ro, ri, cx=C, cy=C, rot0=-90):
    return [(cx + (ro if k % 2 == 0 else ri) * math.cos(math.radians(rot0 + k * 180 / n)),
             cy + (ro if k % 2 == 0 else ri) * math.sin(math.radians(rot0 + k * 180 / n))) for k in range(2 * n)]


def drop_pts(cx, cy, r, h):
    pts = []
    for k in range(0, 361, 6):
        a = math.radians(k)
        pts.append((cx + r * math.sin(a), cy + r * 0.95 * math.cos(a)))
    tip = [(cx - r * 0.72, cy - r * 0.6), (cx, cy - h), (cx + r * 0.72, cy - r * 0.6)]
    return pts, tip


def sparkle(s, n, col, rmin=150, rmax=240):
    d = ImageDraw.Draw(s)
    for _ in range(n):
        a = L["rng"].uniform(0, 2 * math.pi)
        r = L["rng"].uniform(rmin, rmax)
        x, y = C + r * math.cos(a), C + r * math.sin(a)
        q = L["rng"].uniform(4, 9)
        d.ellipse((x - q, y - q, x + q, y + q), fill=col + (220,))


# ================================================================ symbols
def s_heart(s, _):
    pts = []
    for k in range(80):
        t = 2 * math.pi * k / 80
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((C + x * 13, C - y * 13 + 10))
    m = mask_poly(pts)
    glow(s, m, (255, 80, 90), 34, 200)
    paint(s, m, lin_grad((255, 120, 120), (130, 10, 25), 50), ow=11, rim_a=200)
    E((C - 120, C - 120, C - 50, C - 70), lin_grad((255, 235, 235), (255, 170, 170), 50), s, ow=0, rim_a=0)


def s_mana(s, _):
    body, tip = drop_pts(C, C + 40, 150, 250)
    m = ImageChops.lighter(mask_poly(body), mask_poly(tip))
    glow(s, m, (80, 150, 255), 34, 220)
    paint(s, m, lin_grad((170, 220, 255), (20, 60, 190), 50), ow=11, rim_a=200)
    E((C - 80, C - 20, C - 30, C + 60), lin_grad((255, 255, 255), (200, 230, 255), 50), s, ow=0)


def s_sword(s, _):
    sword_at(s, C + 70, C + 80, 40, length=520, width=62, scale=1.3)


def s_hammer(s, _):
    head = rot([(C - 170, C - 160), (C + 170, C - 160), (C + 170, C - 30), (C - 170, C - 30)], -30)
    handle = rot([(C - 22, C - 40), (C + 22, C - 40), (C + 22, C + 230), (C - 22, C + 230)], -30)
    P(handle, WOOD(), base=s)
    P(head, STEEL(), base=s, ow=11, rim_a=220)
    band = rot([(C - 40, C - 168), (C + 40, C - 168), (C + 40, C - 22), (C - 40, C - 22)], -30)
    P(band, GOLD(), base=s)


def round_shield(s, r=200, cy=C):
    E((C - r, cy - r, C + r, cy + r), lin_grad((120, 140, 170), (35, 45, 70), 50), s, ow=11)
    ring = ImageChops.subtract(mask_ellipse((C - r, cy - r, C + r, cy + r)), mask_ellipse((C - r + 30, cy - r + 30, C + r - 30, cy + r - 30)))
    paint(s, ring, GOLD(), ow=0, rim_a=220)
    E((C - 50, cy - 50, C + 50, cy + 50), GOLD(), s)


def s_shield(s, _):
    round_shield(s)


def s_helmet(s, _):
    dome = [(C + 190 * math.cos(math.radians(a)), C + 40 - 220 * math.sin(math.radians(a))) for a in range(0, 181, 6)]
    dome += [(C - 190, C + 160), (C + 190, C + 160)]
    P(dome[:-2] + [(C - 190, C + 150), (C - 140, C + 180), (C + 140, C + 180), (C + 190, C + 150)], STEEL(), base=s, ow=11, rim_a=210)
    P([(C - 150, C + 10), (C + 150, C + 10), (C + 150, C + 50), (C - 150, C + 50)], lin_grad((60, 60, 70), (10, 10, 15), 90), base=s, ow=6, rim_a=40)
    P([(C - 22, C - 190), (C + 22, C - 190), (C + 22, C + 160), (C - 22, C + 160)], GOLD(), base=s)
    P([(C - 10, C - 185), (C + 10, C - 185), (C + 70, C - 300), (C + 40, C - 300)], lin_grad((255, 90, 70), (130, 15, 20), 45), base=s)


def s_crit(s, _):
    m = mask_poly(star_pts(8, 230, 95))
    glow(s, m, (255, 190, 60), 36, 240)
    paint(s, m, lin_grad((255, 245, 170), (220, 120, 10), 50), ow=11, rim_a=220)
    E((C - 45, C - 45, C + 45, C + 45), lin_grad((255, 255, 255), (255, 230, 160), 50), s, ow=0)


def s_critdmg(s, _):
    m = mask_poly(star_pts(8, 230, 95))
    glow(s, m, (255, 70, 40), 36, 240)
    paint(s, m, lin_grad((255, 200, 150), (180, 20, 10), 50), ow=11, rim_a=220)
    d = ImageDraw.Draw(s)
    for a in (20, 140, 250):
        x, y = C + 140 * math.cos(math.radians(a)), C + 140 * math.sin(math.radians(a))
        d.line([(C, C), (x, y)], fill=(70, 10, 5, 230), width=9)
    E((C - 40, C - 40, C + 40, C + 40), lin_grad((255, 255, 230), (255, 200, 120), 50), s, ow=0)


def s_daggers(s, _):
    sword_at(s, C - 30, C + 120, 35, length=360, width=40, scale=0.85)
    sword_at(s, C + 30, C + 120, -35, length=360, width=40, scale=0.85)
    taper_stroke(s, [(C - 220 + k * 10, C - 120 - 60 * math.sin(k / 44 * math.pi)) for k in range(45)], 4, 16, (160, 230, 255), 220)


def hourglass(s, sand_top, sand_bot):
    P([(C - 170, C - 240), (C + 170, C - 240), (C + 170, C - 200), (C - 170, C - 200)], GOLD(), base=s)
    P([(C - 170, C + 200), (C + 170, C + 200), (C + 170, C + 240), (C - 170, C + 240)], GOLD(), base=s)
    glass = layer()
    paint(glass, mask_poly([(C - 130, C - 200), (C + 130, C - 200), (C + 20, C), (C + 130, C + 200), (C - 130, C + 200), (C - 20, C)]),
          lin_grad((220, 240, 255), (120, 150, 190), 50), ow=8, rim_a=200)
    glass.putalpha(glass.split()[3].point(lambda v: v * 150 // 255))
    s.alpha_composite(glass)
    P([(C - 75, C - 120), (C + 75, C - 120), (C + 12, C - 10), (C - 12, C - 10)], sand_top, base=s, ow=5)
    P([(C - 12, C + 120), (C + 12, C + 120), (C + 120, C + 195), (C - 120, C + 195)], sand_bot, base=s, ow=5)
    P([(C - 5, C - 10), (C + 5, C - 10), (C + 5, C + 125), (C - 5, C + 125)], sand_top, base=s, ow=0)
    for x in (C - 150, C + 150):
        P([(x - 12, C - 205), (x + 12, C - 205), (x + 12, C + 205), (x - 12, C + 205)], GOLD(), base=s, ow=6)


def s_hourglass(s, _):
    hourglass(s, lin_grad((255, 220, 130), (200, 130, 40), 50), lin_grad((255, 210, 120), (190, 120, 30), 50))


def s_hourglass_cast(s, _):
    hourglass(s, lin_grad((220, 170, 255), (120, 60, 220), 50), lin_grad((210, 160, 255), (110, 50, 210), 50))


def s_magic(s, _):
    P([(C - 120, C + 130), (C + 120, C + 130), (C + 80, C + 210), (C - 80, C + 210)], GOLD(), base=s)
    m = mask_ellipse((C - 170, C - 230, C + 170, C + 110))
    glow(s, m, (180, 100, 255), 40, 230)
    paint(s, m, radial((240, 210, 255), (90, 30, 180), C - 50, C - 110, 260), ow=11, rim_a=120)
    taper_stroke(s, [(C - 100 + 200 * k / 40, C - 60 + 60 * math.sin(k / 40 * 6.0)) for k in range(41)], 3, 14, (250, 230, 255), 200)
    E((C - 95, C - 170, C - 45, C - 120), lin_grad((255, 255, 255), (230, 210, 255), 50), s, ow=0)


def s_critres(s, _):
    round_shield(s)
    m = mask_poly(star_pts(6, 150, 62))
    paint(s, m, lin_grad((255, 240, 160), (220, 120, 10), 50), ow=8, rim_a=220)


def feather(s, cx, cy, ang, length, width, fill, tip_fill=None):
    pts = []
    for k in range(0, 361, 8):
        a = math.radians(k)
        pts.append((cx + width * math.sin(a), cy - length / 2 + length / 2 * math.cos(a)))
    P(rot(pts, ang, cx, cy + length / 2), fill, base=s, ow=8)
    if tip_fill:
        tp = [(cx + width * 0.8 * math.sin(math.radians(k)), cy - length * 0.85 + length * 0.15 * math.cos(math.radians(k))) for k in range(0, 361, 10)]
        P(rot(tp, ang, cx, cy + length / 2), tip_fill, base=s, ow=0)
    spine = rot([(cx, cy - length * 0.95), (cx, cy + length * 0.5)], ang, cx, cy + length / 2)
    ImageDraw.Draw(s).line(spine, fill=(240, 225, 190, 255), width=7)


def s_wing(s, _):
    for k in range(5):
        feather(s, C - 40, C - 40 + k * 8, -60 + k * 24, 300 - k * 25, 52, lin_grad((255, 255, 255), (170, 190, 220), 50),
                lin_grad((150, 220, 255), (50, 140, 230), 50))


def s_feather(s, _):
    feather(s, C, C - 60, 28, 440, 115, lin_grad((180, 255, 220), (30, 150, 110), 50), lin_grad((90, 220, 170), (20, 110, 80), 50))


def s_elem(s, _):
    cols = [((255, 170, 90), (190, 50, 10)), ((255, 240, 120), (200, 150, 10)), ((170, 255, 210), (30, 160, 110)),
            ((200, 235, 255), (50, 130, 230))]
    E((C - 70, C - 70, C + 70, C + 70), radial((255, 255, 255), (210, 200, 255), C, C, 80), s, ow=8)
    for k, (a, b) in enumerate(cols):
        ang = math.radians(-135 + 90 * k)
        x, y = C + 150 * math.cos(ang), C + 150 * math.sin(ang)
        m = mask_ellipse((x - 70, y - 70, x + 70, y + 70))
        glow(s, m, b, 22, 200)
        paint(s, m, radial(a, b, x - 20, y - 20, 90), ow=8, rim_a=180)


def arrow_sym(s, ang=-40, length=1.0):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux

    def Q(t, o=0.0):
        return (C + ux * t * length + px * o, C + uy * t * length + py * o)
    P([Q(-230, -10), Q(150, -10), Q(150, 10), Q(-230, 10)], WOOD(), base=s)
    P([Q(130, -40), Q(255, 0), Q(130, 40), Q(152, 0)], STEEL(), base=s, rim_a=220)
    for side in (-1, 1):
        P([Q(-238, 0), Q(-172, side * 56), Q(-118, side * 54), Q(-160, side * 6)], lin_grad((255, 120, 110), (150, 20, 20), 45), base=s)


def s_arrow(s, _):
    arrow_sym(s)


def s_book(s, _):
    P([(C - 170, C - 200), (C + 170, C - 200), (C + 170, C + 210), (C - 170, C + 210)], lin_grad((140, 70, 170), (50, 20, 70), 50), base=s, ow=11)
    P([(C + 130, C - 185), (C + 175, C - 185), (C + 175, C + 195), (C + 130, C + 195)], lin_grad((250, 240, 210), (190, 170, 130), 0), base=s, ow=6)
    for x, y in ((C - 170, C - 200), (C + 130, C - 200), (C - 170, C + 170), (C + 130, C + 170)):
        P([(x, y), (x + 42, y), (x + 42, y + 40), (x, y + 40)], GOLD(), base=s, ow=6)
    m = mask_poly(star_pts(6, 95, 42, C - 15, C))
    glow(s, m, (120, 220, 255), 22, 230)
    paint(s, m, lin_grad((230, 250, 255), (80, 180, 255), 50), ow=6, rim_a=150)


def s_orbit(s, _):
    ring_back = layer()
    d = ImageDraw.Draw(ring_back)
    d.ellipse((C - 230, C - 80, C + 230, C + 80), outline=(255, 215, 120, 255), width=18)
    ring_back = ring_back.rotate(-20, center=(C, C))
    s.alpha_composite(ring_back)
    m = mask_ellipse((C - 120, C - 120, C + 120, C + 120))
    glow(s, m, (80, 230, 255), 34, 230)
    paint(s, m, radial((210, 255, 255), (20, 130, 190), C - 40, C - 40, 160), ow=10, rim_a=150)
    front = layer()
    ImageDraw.Draw(front).arc((C - 230, C - 80, C + 230, C + 80), 10, 170, fill=(255, 225, 140, 255), width=18)
    s.alpha_composite(front.rotate(-20, center=(C, C)))
    E((C + 160, C + 10, C + 210, C + 60), radial((240, 210, 255), (120, 60, 220), C + 175, C + 25, 40), s, ow=7)


def s_area(s, _):
    for r, w, a in ((230, 22, 255), (160, 18, 230), (95, 14, 210)):
        ring = layer()
        ImageDraw.Draw(ring).ellipse((C - r, C + 40 - r * 0.45, C + r, C + 40 + r * 0.45), outline=(255, 170, 60, a), width=w)
        glow(s, ring.split()[3], (255, 120, 30), 16, 200)
        s.alpha_composite(ring)
    m = mask_poly(star_pts(8, 130, 55, C, C - 40))
    glow(s, m, (255, 190, 80), 30, 240)
    paint(s, m, lin_grad((255, 250, 210), (255, 140, 30), 50), ow=8, rim_a=200)


def s_poison(s, _):
    body, tip = drop_pts(C - 20, C + 50, 145, 240)
    m = ImageChops.lighter(mask_poly(body), mask_poly(tip))
    glow(s, m, (120, 255, 60), 32, 220)
    paint(s, m, lin_grad((210, 255, 140), (40, 130, 20), 50), ow=11, rim_a=200)
    for x, y, r in ((C + 150, C - 90, 38), (C + 185, C + 20, 26), (C - 175, C - 140, 22)):
        E((x - r, y - r, x + r, y + r), radial((230, 255, 180), (60, 160, 30), x - 8, y - 8, r * 1.2), s, ow=6)


def s_chain(s, _):
    for k, (dx, dy, ang) in enumerate(((-130, 110, 0), (0, 0, 90), (130, -110, 0))):
        cx, cy = C + dx, C + dy
        outer = mask_ellipse((cx - 110, cy - 70, cx + 110, cy + 70)).rotate(-45 + ang, center=(cx, cy))
        inner = mask_ellipse((cx - 70, cy - 32, cx + 70, cy + 32)).rotate(-45 + ang, center=(cx, cy))
        paint(s, ImageChops.subtract(outer, inner), STEEL(), ow=9, rim_a=220)


def s_pen(s, _):
    P(rot([(C - 150, C - 190), (C + 150, C - 190), (C + 150, C + 190), (C - 150, C + 190)], 10), lin_grad((150, 160, 175), (55, 60, 72), 50), base=s, ow=11)
    d = ImageDraw.Draw(s)
    for a in (0, 70, 150, 220, 300):
        d.line([(C, C), (C + 120 * math.cos(math.radians(a)), C + 120 * math.sin(math.radians(a)))], fill=(30, 25, 25, 230), width=8)
    arrow_sym(s, ang=-35, length=1.08)


def s_ward(s, _):
    m = mask_ellipse((C - 220, C - 220, C + 220, C + 220))
    bub = layer()
    paint(bub, m, radial((200, 235, 255), (40, 110, 220), C - 70, C - 70, 300), ow=8, rim_a=200)
    bub.putalpha(bub.split()[3].point(lambda v: v * 150 // 255))
    s.alpha_composite(bub)
    gem = [(C, C - 110), (C + 85, C - 20), (C, C + 120), (C - 85, C - 20)]
    gm = mask_poly(gem)
    glow(s, gm, (90, 170, 255), 26, 230)
    paint(s, gm, lin_grad((220, 240, 255), (40, 100, 230), 50), ow=8, rim_a=180)
    E((C - 150, C - 160, C - 90, C - 110), lin_grad((255, 255, 255), (220, 240, 255), 50), s, ow=0)


def s_tower(s, _):
    P([(C - 170, C - 220), (C + 170, C - 220), (C + 170, C + 60), (C, C + 240), (C - 170, C + 60)], STEEL(), base=s, ow=11, rim_a=210)
    P([(C - 22, C - 180), (C + 22, C - 180), (C + 22, C + 170), (C - 22, C + 170)], GOLD(), base=s, ow=6)
    P([(C - 120, C - 70), (C + 120, C - 70), (C + 120, C - 28), (C - 120, C - 28)], GOLD(), base=s, ow=6)


def s_res(s, _):
    round_shield(s)
    cols = [((255, 170, 90), (190, 50, 10)), ((255, 240, 120), (200, 150, 10)), ((170, 255, 210), (30, 160, 110)), ((200, 235, 255), (50, 130, 230))]
    for k, (a, b) in enumerate(cols):
        ang = math.radians(-135 + 90 * k)
        x, y = C + 120 * math.cos(ang), C + 120 * math.sin(ang)
        E((x - 36, y - 36, x + 36, y + 36), radial(a, b, x - 10, y - 10, 46), s, ow=6)


def flame(s, cx, cy, w, h, c_in, c_out, ow=10):
    pts = []
    for k in range(0, 181, 6):
        a = math.radians(k)
        pts.append((cx - w * math.cos(a), cy + w * 0.9 * math.sin(a)))
    pts = pts[::-1]
    tongue = [(cx - w, cy), (cx - w * 0.9, cy - h * 0.45), (cx - w * 0.55, cy - h * 0.3), (cx - w * 0.3, cy - h * 0.8),
              (cx, cy - h * 0.55), (cx + w * 0.15, cy - h), (cx + w * 0.55, cy - h * 0.5), (cx + w * 0.8, cy - h * 0.62), (cx + w, cy)]
    m = ImageChops.lighter(mask_poly(tongue + pts), mask_ellipse((cx - w, cy - w * 0.9, cx + w, cy + w * 0.9)))
    paint(s, m, lin_grad(c_in, c_out, 90), ow=ow, rim_a=120)
    return m


def s_fire(s, _):
    m = flame(s, C, C + 90, 190, 430, (255, 200, 80), (210, 40, 10), 11)
    glow(s, m, (255, 110, 20), 30, 160)
    flame(s, C, C + 110, 120, 300, (255, 245, 170), (255, 140, 30), 0)
    flame(s, C, C + 130, 60, 170, (255, 255, 240), (255, 230, 150), 0)


def s_thunder(s, _):
    bolt = [(C + 50, C - 250), (C - 150, C + 20), (C - 20, C + 20), (C - 90, C + 260), (C + 160, C - 40), (C + 30, C - 40), (C + 110, C - 250)]
    m = mask_poly(bolt)
    glow(s, m, (255, 220, 60), 40, 255)
    paint(s, m, lin_grad((255, 255, 210), (240, 170, 10), 30), ow=11, rim_a=220)


def s_wind(s, _):
    sw = layer()
    for ph, wid in ((0, 34), (2.1, 26), (4.2, 20)):
        pts = []
        for k in range(90):
            t = k / 89
            ang = ph + t * 1.9 * math.pi
            r = 30 + 200 * t
            pts.append((C + r * math.cos(ang), C + 0.8 * r * math.sin(ang)))
        taper_stroke(sw, pts, 4, wid, (120, 255, 190))
    glow(s, sw.split()[3], (40, 230, 150), 26, 230)
    s.alpha_composite(sw)
    hi = layer()
    hi.paste(Image.new("RGBA", (S, S), (240, 255, 245, 255)), (0, 0), sw.split()[3].filter(ImageFilter.MinFilter(11)))
    s.alpha_composite(hi)


def s_frost(s, _):
    for cx, cy, w, h, ang in ((C - 110, C + 70, 60, 260, -25), (C + 110, C + 70, 60, 260, 25), (C, C + 40, 85, 380, 0)):
        pts = [(cx - w, cy + h * 0.35), (cx - w, cy - h * 0.35), (cx, cy - h * 0.6), (cx + w, cy - h * 0.35), (cx + w, cy + h * 0.35)]
        pts = rot(pts, ang, cx, cy + h * 0.35)
        m = mask_poly(pts)
        glow(s, m, (110, 190, 255), 22, 200)
        paint(s, m, lin_grad((240, 250, 255), (60, 130, 230), 50), ow=10, rim_a=220)
        half = layer()
        ImageDraw.Draw(half).polygon(rot([(cx, cy - h * 0.6), (cx + w, cy - h * 0.35), (cx + w, cy + h * 0.35), (cx, cy + h * 0.35)], ang, cx, cy + h * 0.35), fill=(40, 80, 180, 70))
        s.alpha_composite(half)


# plate colours (centre, edge) + symbol
BADGES = {
    "heart": ((255, 90, 90), (50, 6, 10), s_heart), "mana": ((80, 150, 255), (6, 16, 50), s_mana),
    "sword": ((150, 180, 230), (14, 20, 40), s_sword), "hammer": ((240, 140, 70), (45, 18, 6), s_hammer),
    "shield": ((120, 160, 220), (10, 18, 40), s_shield), "helmet": ((90, 200, 200), (6, 30, 34), s_helmet),
    "crit": ((255, 200, 70), (50, 30, 4), s_crit), "critdmg": ((255, 90, 50), (50, 8, 4), s_critdmg),
    "daggers": ((90, 210, 255), (4, 26, 44), s_daggers), "hourglass": ((255, 190, 80), (48, 26, 6), s_hourglass),
    "hourglass_cast": ((180, 120, 255), (24, 8, 48), s_hourglass_cast), "magic": ((170, 110, 255), (20, 6, 44), s_magic),
    "critres": ((220, 190, 120), (38, 30, 14), s_critres), "wing": ((140, 210, 255), (8, 26, 48), s_wing),
    "feather": ((90, 230, 170), (4, 34, 24), s_feather), "elem": ((200, 160, 255), (24, 14, 44), s_elem),
    "arrow": ((150, 220, 110), (16, 34, 8), s_arrow), "book": ((120, 120, 255), (12, 10, 44), s_book),
    "orbit": ((80, 220, 255), (4, 30, 44), s_orbit), "area": ((255, 150, 60), (48, 18, 4), s_area),
    "poison": ((140, 240, 70), (12, 36, 6), s_poison), "chain": ((150, 170, 200), (16, 20, 30), s_chain),
    "pen": ((220, 110, 100), (40, 12, 10), s_pen), "ward": ((90, 170, 255), (6, 18, 50), s_ward),
    "tower": ((150, 170, 210), (14, 18, 34), s_tower), "res": ((100, 210, 190), (6, 30, 28), s_res),
    "fire": ((255, 120, 40), (54, 10, 4), s_fire), "thunder": ((255, 220, 80), (48, 34, 4), s_thunder),
    "wind": ((90, 240, 180), (4, 34, 24), s_wind), "frost": ((130, 200, 255), (6, 22, 48), s_frost),
}
ORDER = ["heart", "mana", "sword", "hammer", "shield", "helmet", "crit", "critdmg", "daggers", "hourglass", "hourglass_cast",
         "magic", "critres", "wing", "feather", "str", "dex", "int", "elem", "arrow", "book", "orbit", "area", "poison", "chain",
         "pen", "ward", "tower", "res", "fire", "thunder", "wind", "frost"]

if __name__ == "__main__":
    OUT = L["OUT"]
    os.makedirs(OUT, exist_ok=True)
    for name, (cin, cout, fn) in BADGES.items():
        img = layer()
        L["frame"](img)
        pm = L["plate"](img, cin, cout)
        sym = layer()
        fn(sym, None)
        k = 1.12
        big = sym.resize((int(S * k), int(S * k)), Image.LANCZOS)
        o = (int(S * k) - S) // 2
        sym = big.crop((o, o, o + S, o + S))
        sym.putalpha(ImageChops.multiply(sym.split()[3], pm))
        img.alpha_composite(sym)
        r = 0.305 * S
        inner = mask_ellipse((C - r, C - r, C + r, C + r))
        ring_sh = ImageChops.subtract(inner, mask_ellipse((C - r + 26, C - r + 30, C + r - 18, C + r - 14))).filter(ImageFilter.GaussianBlur(14))
        sh = layer()
        sh.putalpha(ring_sh.point(lambda v: v * 150 // 255))
        img.alpha_composite(sh)
        img.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))
        print("wrote", name, flush=True)
    atlas = Image.new("RGBA", (6 * 128, 6 * 128), (0, 0, 0, 0))
    for i, n in enumerate(ORDER):
        atlas.alpha_composite(Image.open(os.path.join(OUT, n + ".png")).resize((128, 128), Image.LANCZOS), ((i % 6) * 128, (i // 6) * 128))
    atlas.save(os.path.join(HERE, "..", "..", "Assets", "Icons", "Stats", "stat_atlas_painted.png"))
    print("atlas done")
