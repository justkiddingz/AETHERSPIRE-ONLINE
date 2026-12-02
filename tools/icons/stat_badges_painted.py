"""Stat badge icons in the hand-painted medallion style of ref/stats_01.jpg (user 2026-12-02: "stat icons are just
2D pictures - paint them yourself in exactly that style"). Painted in layers with PIL at 4x, then downscaled:
  frame  : spiky bronze medallion (12 spikes) - dark outline, gradient bronze with a lit top-left rim, worn scratches,
           grain, an inner dark-iron ring, 4 brass rivets
  plate  : round dark plate with a radial glow in the stat colour (bright centre -> deep edge) + soft vignette
  symbol : painted with gradient fills, a dark outline, rim highlights and a glow behind it
STR = armoured fist (red), DEX = arrow through a wind swirl (green), INT = arcane crystal + rune ring (violet).
Output: Assets/Icons/Stats/painted/<name>.png (256 px)
    python tools/icons/stat_badges_painted.py
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Icons", "Stats", "painted")
S = 1024
C = S // 2
rng = random.Random(7)
OUTLINE = (24, 16, 12)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def layer():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def mask_poly(pts):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def mask_ellipse(box):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse(box, fill=255)
    return m


def lin_grad(c0, c1, angle_deg):
    """linear gradient over the whole canvas, c0 at the 'light' side"""
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    g = Image.new("L", (S, S))
    px = g.load()
    for y in range(0, S, 4):
        for x in range(0, S, 4):
            t = ((x - C) * dx + (y - C) * dy) / (S * 0.7) + 0.5
            v = max(0, min(255, int(t * 255)))
            for yy in range(y, min(S, y + 4)):
                for xx in range(x, min(S, x + 4)):
                    px[xx, yy] = v
    g = g.filter(ImageFilter.GaussianBlur(6))
    return Image.composite(Image.new("RGBA", (S, S), c1 + (255,)), Image.new("RGBA", (S, S), c0 + (255,)), g)


def radial(c_in, c_out, cx, cy, r, power=1.0):
    g = Image.new("L", (S, S))
    px = g.load()
    for y in range(0, S, 4):
        for x in range(0, S, 4):
            t = min(1.0, math.hypot(x - cx, y - cy) / r) ** power
            v = int(t * 255)
            for yy in range(y, min(S, y + 4)):
                for xx in range(x, min(S, x + 4)):
                    px[xx, yy] = v
    g = g.filter(ImageFilter.GaussianBlur(8))
    return Image.composite(Image.new("RGBA", (S, S), c_out + (255,)), Image.new("RGBA", (S, S), c_in + (255,)), g)


def paint(base, shape_mask, fill_img, outline=OUTLINE, ow=10, rim=(255, 240, 200), rim_a=110, shade_a=90):
    """shape with a gradient fill, a dark outline, a lit top-left rim and a shaded bottom-right edge"""
    if ow:
        ol = shape_mask.filter(ImageFilter.MaxFilter(ow * 2 + 1))
        base.paste(Image.new("RGBA", (S, S), outline + (255,)), (0, 0), ol)
    base.paste(fill_img, (0, 0), shape_mask)
    inner = shape_mask.filter(ImageFilter.MinFilter(13))
    edge = ImageChops.subtract(shape_mask, inner)
    lit = ImageChops.subtract(shape_mask, ImageChops.offset(shape_mask, 10, 10))
    lit = ImageChops.multiply(lit, shape_mask).filter(ImageFilter.GaussianBlur(3))
    hl = Image.new("RGBA", (S, S), rim + (0,))
    hl.putalpha(lit.point(lambda v: int(v * rim_a / 255)))
    base.alpha_composite(hl)
    dk = ImageChops.subtract(shape_mask, ImageChops.offset(shape_mask, -12, -12))
    dk = ImageChops.multiply(dk, shape_mask).filter(ImageFilter.GaussianBlur(4))
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.putalpha(dk.point(lambda v: int(v * shade_a / 255)))
    base.alpha_composite(sh)
    return edge


def grain(base, mask, amount=26, scale=3):
    n = Image.effect_noise((S // scale, S // scale), 60).resize((S, S), Image.BILINEAR)
    dark = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dark.putalpha(ImageChops.multiply(n.point(lambda v: max(0, 128 - v) * amount // 64), mask))
    base.alpha_composite(dark)
    lite = Image.new("RGBA", (S, S), (255, 240, 210, 0))
    lite.putalpha(ImageChops.multiply(n.point(lambda v: max(0, v - 150) * amount // 80), mask))
    base.alpha_composite(lite)


def scratches(base, mask, n=40, col=(255, 225, 170), a=90):
    sc = layer()
    d = ImageDraw.Draw(sc)
    for _ in range(n):
        x, y = rng.randint(0, S), rng.randint(0, S)
        ang = rng.uniform(0, math.pi)
        L = rng.randint(14, 50)
        d.line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang))], fill=col + (a,), width=3)
    sc.putalpha(ImageChops.multiply(sc.split()[3], mask))
    base.alpha_composite(sc)


def glow(base, mask, col, radius=30, strength=230):
    g = Image.new("RGBA", (S, S), col + (0,))
    g.putalpha(mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(radius)).point(lambda v: v * strength // 255))
    base.alpha_composite(g)


# ---------------------------------------------------------------- the medallion
def frame(base):
    pts = []
    n = 12
    for k in range(n * 2):
        a = math.radians(k * 180 / n - 90)
        r = (0.485 if k % 2 == 0 else 0.385) * S
        pts.append((C + r * math.cos(a), C + r * math.sin(a)))
    # soft drop shadow
    sh = layer()
    sh.putalpha(mask_poly([(x + 14, y + 22) for x, y in pts]).filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * 170 // 255))
    base.alpha_composite(sh)
    m = mask_poly(pts)
    paint(base, m, lin_grad((214, 160, 92), (88, 54, 30), 45), ow=12, rim=(255, 225, 160), rim_a=170, shade_a=140)
    # bevel facets: darken each spike's right half (faceted metal look)
    fac = layer()
    d = ImageDraw.Draw(fac)
    for k in range(0, n * 2, 2):
        a = math.radians(k * 180 / n - 90)
        tip = (C + 0.47 * S * math.cos(a), C + 0.47 * S * math.sin(a))
        a2 = math.radians((k + 1) * 180 / n - 90)
        val = (C + 0.4 * S * math.cos(a2), C + 0.4 * S * math.sin(a2))
        d.polygon([tip, val, (C + 0.3 * S * math.cos(a), C + 0.3 * S * math.sin(a))], fill=(40, 22, 10, 70))
    fac.putalpha(ImageChops.multiply(fac.split()[3], m))
    base.alpha_composite(fac)
    grain(base, m, 30)
    scratches(base, m, 70)
    # inner dark-iron ring
    r1 = 0.345 * S
    ring = mask_ellipse((C - r1, C - r1, C + r1, C + r1))
    paint(base, ring, lin_grad((120, 122, 128), (32, 32, 38), 45), ow=8, rim=(230, 235, 245), rim_a=150, shade_a=120)
    grain(base, ring, 20)
    # rivets
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        x, y = C + 0.395 * S * math.cos(a), C + 0.395 * S * math.sin(a)
        rm = mask_ellipse((x - 20, y - 20, x + 20, y + 20))
        paint(base, rm, radial((255, 230, 150), (120, 80, 30), x - 7, y - 7, 26), ow=5, rim_a=200)
    for ang in (0, 90, 180, 270):  # small spikes studs
        a = math.radians(ang)
        x, y = C + 0.395 * S * math.cos(a), C + 0.395 * S * math.sin(a)
        rm = mask_ellipse((x - 12, y - 12, x + 12, y + 12))
        paint(base, rm, radial((220, 220, 230), (70, 70, 80), x - 4, y - 4, 16), ow=4, rim_a=200)


def plate(base, centre, edge):
    r = 0.305 * S
    m = mask_ellipse((C - r, C - r, C + r, C + r))
    paint(base, m, radial(centre, edge, C - 20, C - 30, r * 1.05, power=0.8), ow=6, rim=(255, 255, 255), rim_a=40, shade_a=160)
    grain(base, m, 18, scale=2)
    return m


def clip(base_layer, m):
    base_layer.putalpha(ImageChops.multiply(base_layer.split()[3], m))
    return base_layer


# ---------------------------------------------------------------- symbols
def rrect(box, r):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius=r, fill=255)
    return m


def sym_str(base, pm):
    s = layer()
    glow(s, rrect((C - 150, C - 140, C + 150, C + 170), 60), (255, 90, 40), 40, 200)
    steel = lambda: lin_grad((235, 238, 245), (70, 76, 92), 55)
    # cuff (leather) + gold band
    paint(s, rrect((C - 120, C + 70, C + 130, C + 175), 26), lin_grad((150, 90, 50), (60, 32, 18), 60), ow=9)
    paint(s, rrect((C - 128, C + 62, C + 138, C + 92), 12), lin_grad((255, 220, 120), (150, 95, 25), 60), ow=8, rim_a=200)
    # back of the hand
    paint(s, rrect((C - 135, C - 60, C + 140, C + 80), 46), steel(), ow=10, rim_a=150)
    # 4 fingers (curled, seen from the front) + gold knuckle plates
    for k in range(4):
        x0 = C - 140 + k * 70
        h = 150 - abs(k - 1.5) * 16
        y0 = C - 140 + abs(k - 1.5) * 8
        paint(s, rrect((x0, y0, x0 + 66, y0 + h), 30), steel(), ow=10, rim_a=170)
        paint(s, rrect((x0 + 8, y0 + 10, x0 + 58, y0 + 48), 16), lin_grad((255, 225, 130), (150, 95, 25), 60), ow=7, rim_a=220)
    # thumb folded across
    th = layer()
    paint(th, rrect((C - 150, C + 5, C + 40, C + 70), 32), steel(), ow=10, rim_a=170)
    s.alpha_composite(th)
    # sparks
    d = ImageDraw.Draw(s)
    for _ in range(14):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(170, 230)
        x, y = C + r * math.cos(a), C + r * math.sin(a)
        rr = rng.uniform(4, 9)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, rng.randint(170, 230), 90, 230))
    base.alpha_composite(clip(s, pm.filter(ImageFilter.MaxFilter(1))))


def taper_stroke(img, pts, w0, w1, col, a=255):
    d = ImageDraw.Draw(img)
    for i in range(len(pts) - 1):
        t = i / (len(pts) - 1)
        w = w0 + (w1 - w0) * t
        d.line([pts[i], pts[i + 1]], fill=col + (a,), width=max(1, int(w)))
        d.ellipse((pts[i][0] - w / 2, pts[i][1] - w / 2, pts[i][0] + w / 2, pts[i][1] + w / 2), fill=col + (a,))


def sym_dex(base, pm):
    s = layer()
    # wind swirl (behind): two tapered strokes in a spiral, glowing
    sw = layer()
    for ph, wid in ((0, 26), (math.pi, 18)):
        pts = []
        for k in range(80):
            t = k / 79
            ang = ph + t * 1.75 * math.pi
            r = 40 + 190 * t
            pts.append((C + r * math.cos(ang), C + 0.62 * r * math.sin(ang) + 10))
        taper_stroke(sw, pts, 4, wid, (110, 255, 170))
    glow(s, sw.split()[3], (60, 255, 140), 26, 220)
    s.alpha_composite(sw)
    hi = layer()
    hi.paste(Image.new("RGBA", (S, S), (235, 255, 240, 255)), (0, 0), sw.split()[3].filter(ImageFilter.MinFilter(9)))
    s.alpha_composite(hi)
    # arrow (diagonal bottom-left -> top-right)
    a = math.radians(-40)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    def P(t, o=0.0):
        return (C + ux * t + px * o, C + uy * t + py * o)
    shaft = [P(-230, -9), P(150, -9), P(150, 9), P(-230, 9)]
    paint(s, mask_poly(shaft), lin_grad((190, 120, 70), (80, 45, 25), 45), ow=8, rim_a=160)
    head = [P(130, -36), P(250, 0), P(130, 36), P(150, 0)]
    paint(s, mask_poly(head), lin_grad((240, 245, 255), (90, 100, 120), 30), ow=9, rim_a=220)
    for side in (-1, 1):
        f = [P(-235, 0), P(-170, side * 52), P(-120, side * 50), P(-160, side * 6)]
        paint(s, mask_poly(f), lin_grad((120, 240, 140), (20, 110, 50), 45), ow=8, rim_a=150)
    base.alpha_composite(clip(s, pm))


def sym_int(base, pm):
    s = layer()
    # crystal (faceted, 2 tones per side) with a strong glow
    top, bot = (C, C - 215), (C, C + 200)
    l, r_ = (C - 105, C - 10), (C + 105, C - 10)
    mid_l, mid_r = (C - 40, C - 40), (C + 40, C - 40)
    whole = mask_poly([top, r_, bot, l])
    glow(s, whole, (150, 110, 255), 46, 255)
    paint(s, whole, lin_grad((200, 225, 255), (60, 60, 190), 50), ow=10, rim_a=0, shade_a=0)
    facets = [([top, mid_l, l], (235, 245, 255)), ([top, r_, mid_r], (120, 140, 240)), ([top, mid_r, mid_l], (190, 215, 255)),
              ([l, mid_l, (C, C + 40), bot], (110, 150, 255)), ([mid_l, mid_r, (C, C + 40)], (170, 200, 255)),
              ([mid_r, r_, bot, (C, C + 40)], (70, 70, 200))]
    fl = layer()
    d = ImageDraw.Draw(fl)
    for poly, col in facets:
        d.polygon(poly, fill=col + (150,))
    fl.putalpha(ImageChops.multiply(fl.split()[3], whole))
    s.alpha_composite(fl)
    d = ImageDraw.Draw(s)
    d.line([top, (C - 18, C - 60)], fill=(255, 255, 255, 200), width=7)
    # rune ring: ellipse band in front + glow, small rune marks
    ring = Image.new("L", (S, S), 0)
    dr = ImageDraw.Draw(ring)
    dr.ellipse((C - 215, C - 70, C + 215, C + 110), outline=255, width=20)
    front = Image.new("L", (S, S), 0)
    ImageDraw.Draw(front).rectangle((0, C + 20, S, S), fill=255)
    ring_front = ImageChops.multiply(ring, front)
    ring_back = ImageChops.subtract(ring, ring_front)
    under = layer()
    under.paste(Image.new("RGBA", (S, S), (190, 150, 255, 150)), (0, 0), ring_back)
    s2 = layer()
    s2.alpha_composite(under)
    s2.alpha_composite(s)
    glow(s2, ring_front, (190, 140, 255), 22, 255)
    s2.paste(Image.new("RGBA", (S, S), (235, 210, 255, 255)), (0, 0), ring_front)
    d2 = ImageDraw.Draw(s2)
    for k in range(7):
        ang = math.radians(20 + k * 22)
        x, y = C + 215 * math.cos(ang), C + 20 + 90 * math.sin(ang)
        d2.polygon([(x, y - 14), (x + 10, y), (x, y + 14), (x - 10, y)], fill=(255, 255, 255, 255))
    for _ in range(16):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(120, 230)
        x, y = C + rr * math.cos(a), C + rr * math.sin(a)
        q = rng.uniform(3, 8)
        d2.ellipse((x - q, y - q, x + q, y + q), fill=(220, 200, 255, 220))
    base.alpha_composite(clip(s2, pm))


BADGES = {
    "str": ((255, 110, 60), (45, 6, 6), sym_str),
    "dex": ((90, 230, 120), (4, 30, 14), sym_dex),
    "int": ((140, 110, 255), (12, 6, 40), sym_int),
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (cin, cout, fn) in BADGES.items():
        img = layer()
        frame(img)
        pm = plate(img, cin, cout)
        sym = layer()
        fn(sym, Image.new("L", (S, S), 255))
        k = 1.32  # symbols fill the plate like the reference
        big = sym.resize((int(S * k), int(S * k)), Image.LANCZOS)
        o = (int(S * k) - S) // 2
        sym = big.crop((o, o, o + S, o + S))
        sym.putalpha(ImageChops.multiply(sym.split()[3], pm))
        img.alpha_composite(sym)
        # inner shadow of the iron ring over the plate edge (depth)
        r = 0.305 * S
        inner = mask_ellipse((C - r, C - r, C + r, C + r))
        ring_sh = ImageChops.subtract(inner, mask_ellipse((C - r + 26, C - r + 30, C + r - 18, C + r - 14))).filter(ImageFilter.GaussianBlur(14))
        sh = layer()
        sh.putalpha(ring_sh.point(lambda v: v * 150 // 255))
        img.alpha_composite(sh)
        img.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))
        print("wrote", name)
