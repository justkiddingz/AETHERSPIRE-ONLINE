"""Skill icons drawn in code (no AI image service, no Blender) - Aetherspire Online.

    python tools/icons/skill_icons.py [icon_name ...]      -> Assets/Icons/<name>.png (512x512)

Look: painted-glow fantasy MMO icon. Layers are drawn at 2x and down-sampled (smooth edges); glows = blurred copies
added on top (light), a radial-gradient background, a vignette and a bevelled frame. Sword skills use the fire
palette, bow skills the storm-blue palette (same colours as the in-game effects).
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(REPO, "Assets", "Icons")
S = 1024  # working size (2x)
FINAL = 512

STORM = {"bg0": (12, 26, 58), "bg1": (24, 70, 130), "glow": (70, 160, 255), "core": (225, 245, 255),
         "deep": (35, 80, 220), "frame": (150, 200, 245)}
FIRE = {"bg0": (40, 12, 8), "bg1": (120, 40, 12), "glow": (255, 110, 30), "core": (255, 235, 180),
        "deep": (200, 40, 15), "frame": (230, 170, 90)}


# ---------------------------------------------------------------- helpers
def blank():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def radial_bg(c0, c1, center=(0.5, 0.42), power=1.6):
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    d = np.sqrt((x - center[0]) ** 2 + (y - center[1]) ** 2) / 0.72
    t = np.clip(1 - d, 0, 1) ** power
    a, b = np.array(c0, np.float32), np.array(c1, np.float32)
    rgb = a + (b - a) * t[..., None]
    return Image.fromarray(rgb.astype(np.uint8), "RGB").convert("RGBA")


def add(base, layer, blur=0, strength=1.0):
    """additive light: base += layer (optionally blurred) * strength"""
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    if strength != 1.0:
        arr = np.array(layer, np.float32)
        arr[..., :3] *= strength
        arr[..., 3] *= min(1.0, strength)
        layer = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    # premultiply alpha, then screen-add onto the base
    la = np.array(layer, np.float32)
    rgb = la[..., :3] * (la[..., 3:4] / 255.0)
    b = np.array(base, np.float32)
    b[..., :3] = np.clip(b[..., :3] + rgb, 0, 255)
    return Image.fromarray(b.astype(np.uint8), "RGBA")


def over(base, layer):
    return Image.alpha_composite(base, layer)


def glow_pass(base, layer, blurs=((40, 0.9), (14, 1.0)), sharp=True):
    for b, s in blurs:
        base = add(base, layer, b, s)
    if sharp:
        base = over(base, layer)
    return base


def ellipse_ring(draw, cx, cy, rx, ry, color, width):
    draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=color, width=width)


def vignette(img, strength=0.75):
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    d = np.sqrt((x - 0.5) ** 2 + (y - 0.5) ** 2) / 0.707
    k = 1 - strength * np.clip(d - 0.35, 0, 1) ** 1.4 / 0.65 ** 1.4
    arr = np.array(img, np.float32)
    arr[..., :3] *= k[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def frame(img, pal):
    """bevelled square frame: dark outer edge, bright metal band, inner shadow"""
    d = ImageDraw.Draw(img)
    m = 18
    d.rectangle((0, 0, S - 1, S - 1), outline=(10, 14, 24, 255), width=m)
    fr = pal["frame"]
    for i in range(14):
        k = 1.0 - abs(i - 5) / 9.0
        c = tuple(int(fr[j] * (0.45 + 0.75 * k)) for j in range(3)) + (255,)
        d.rectangle((m + i, m + i, S - 1 - m - i, S - 1 - m - i), outline=c, width=1)
    inner = blank()
    di = ImageDraw.Draw(inner)
    di.rectangle((m + 14, m + 14, S - 1 - m - 14, S - 1 - m - 14), outline=(0, 0, 0, 200), width=10)
    img = over(img, inner.filter(ImageFilter.GaussianBlur(8)))
    # corner gems
    g = blank()
    dg = ImageDraw.Draw(g)
    for cx, cy in ((m + 7, m + 7), (S - m - 8, m + 7), (m + 7, S - m - 8), (S - m - 8, S - m - 8)):
        dg.polygon([(cx, cy - 20), (cx + 20, cy), (cx, cy + 20), (cx - 20, cy)], fill=pal["glow"] + (255,))
        dg.polygon([(cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)], fill=pal["core"] + (255,))
    return glow_pass(img, g, blurs=((12, 0.8),))


def energy_arrow(layer_core, layer_glow, tip, angle_deg, length, pal, width=1.0):
    """an energy arrow: white needle head + long shaft + fading streak tail, pointing along angle (deg, 0 = right,
    90 = down). Core goes on layer_core, a fat soft copy on layer_glow."""
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    nx, ny = -dy, dx
    tx, ty = tip
    dc, dg = ImageDraw.Draw(layer_core), ImageDraw.Draw(layer_glow)
    head_l, head_w = 70 * width, 15 * width
    hb = (tx - dx * head_l, ty - dy * head_l)
    # streak tail (tapers to nothing)
    tail_end = (tx - dx * length, ty - dy * length)
    steps = 24
    for i in range(steps):
        f0, f1 = i / steps, (i + 1) / steps
        p0 = (hb[0] + (tail_end[0] - hb[0]) * f0, hb[1] + (tail_end[1] - hb[1]) * f0)
        p1 = (hb[0] + (tail_end[0] - hb[0]) * f1, hb[1] + (tail_end[1] - hb[1]) * f1)
        w = max(1, int(9 * width * (1 - f0) ** 1.3))
        alpha = int(255 * (1 - f0) ** 1.5)
        dg.line([p0, p1], fill=pal["glow"] + (alpha,), width=w * 4)
        dc.line([p0, p1], fill=pal["core"] + (int(alpha * 0.9),), width=max(1, w // 2))
    # head: sharp leaf
    head = [(tx + dx * 6, ty + dy * 6), (hb[0] + nx * head_w, hb[1] + ny * head_w),
            (hb[0] + dx * 16, hb[1] + dy * 16), (hb[0] - nx * head_w, hb[1] - ny * head_w)]
    dg.polygon(head, fill=pal["glow"] + (255,))
    dc.polygon(head, fill=pal["core"] + (255,))
    # needle of light ahead of the tip
    dc.line([(tx, ty), (tx + dx * 60 * width, ty + dy * 60 * width)], fill=(255, 255, 255, 230), width=max(2, int(4 * width)))
    dg.ellipse((tx - 26 * width, ty - 26 * width, tx + 26 * width, ty + 26 * width), fill=pal["core"] + (200,))


def sparkle(draw, x, y, r, color):
    draw.polygon([(x, y - r), (x + r * 0.22, y), (x, y + r), (x - r * 0.22, y)], fill=color)
    draw.polygon([(x - r, y), (x, y + r * 0.22), (x + r, y), (x, y - r * 0.22)], fill=color)


def finish(img, name):
    img = vignette(img)
    pal = STORM if name.startswith("bow_") else FIRE
    img = frame(img, pal)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".png")
    img.resize((FINAL, FINAL), Image.LANCZOS).save(path)
    print("wrote", path)
    return path


# ---------------------------------------------------------------- icons
def bow_arrow_shower():
    pal = STORM
    rng = random.Random(7)
    img = radial_bg(pal["bg0"], pal["bg1"], center=(0.5, 0.25))
    # storm clouds: soft dark blobs across the top
    clouds = blank()
    dc = ImageDraw.Draw(clouds)
    for _ in range(26):
        x, y, r = rng.uniform(-50, S + 50), rng.uniform(60, 260), rng.uniform(70, 150)
        dc.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(18, 32, 70, 150))
    img = over(img, clouds.filter(ImageFilter.GaussianBlur(30)))
    # magic circle in the sky (perspective ellipse) with runes
    circ = blank()
    d = ImageDraw.Draw(circ)
    cx, cy = S * 0.5, S * 0.2
    for rx, w in ((360, 10), (300, 5), (220, 7)):
        ellipse_ring(d, cx, cy, rx, rx * 0.26, pal["glow"] + (255,), w)
    for i in range(16):
        a = i / 16 * math.tau
        x, y = cx + math.cos(a) * 330, cy + math.sin(a) * 330 * 0.26
        d.rectangle((x - 9, y - 4, x + 9, y + 4), fill=pal["core"] + (255,))
    img = glow_pass(img, circ, blurs=((36, 1.0), (12, 0.9)))
    # ground: target ring with a soft glowing disc
    ground = blank()
    dg = ImageDraw.Draw(ground)
    gx, gy = S * 0.52, S * 0.8
    dg.ellipse((gx - 330, gy - 95, gx + 330, gy + 95), fill=pal["deep"] + (70,))
    ellipse_ring(dg, gx, gy, 330, 95, pal["core"] + (255,), 9)
    ellipse_ring(dg, gx, gy, 250, 70, pal["glow"] + (200,), 4)
    img = glow_pass(img, ground, blurs=((30, 1.0), (10, 0.8)))
    # the rain: arrows falling diagonally (down-left), big ones in front
    core, glow = blank(), blank()
    hits = []
    for i in range(14):
        x = rng.uniform(S * 0.22, S * 0.86)
        y = rng.uniform(S * 0.4, S * 0.78)
        big = i < 4
        energy_arrow(core, glow, (x, y), 112 + rng.uniform(-4, 4), rng.uniform(260, 420) if big else rng.uniform(160, 260),
                     pal, 1.25 if big else 0.75)
        if y > S * 0.68:
            hits.append((x, y))
    img = add(img, glow, 26, 0.9)
    img = add(img, glow, 8, 0.6)
    img = over(img, core)
    # impact bursts on the ground
    burst = blank()
    db = ImageDraw.Draw(burst)
    for x, y in hits + [(gx - 120, gy + 10), (gx + 150, gy - 15), (gx + 20, gy + 30)]:
        for k in range(9):
            a = rng.uniform(math.pi * 1.05, math.pi * 1.95)
            L = rng.uniform(30, 75)
            db.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=pal["core"] + (255,), width=4)
        db.ellipse((x - 22, y - 10, x + 22, y + 10), fill=pal["core"] + (255,))
    img = glow_pass(img, burst, blurs=((20, 1.0),))
    # sparkles
    sp = blank()
    ds = ImageDraw.Draw(sp)
    for _ in range(30):
        sparkle(ds, rng.uniform(60, S - 60), rng.uniform(80, S - 80), rng.uniform(6, 16), pal["core"] + (220,))
    img = glow_pass(img, sp, blurs=((8, 0.8),))
    return finish(img, "bow_arrow_shower")


# ---------------------------------------------------------------- shared bow pieces
def base_bg(pal, center=(0.5, 0.42), seed=1, clouds=True):
    rng = random.Random(seed)
    img = radial_bg(pal["bg0"], pal["bg1"], center=center)
    if clouds:
        c = blank()
        dc = ImageDraw.Draw(c)
        for _ in range(18):
            x, y, r = rng.uniform(-50, S + 50), rng.uniform(-40, S + 40), rng.uniform(80, 170)
            dc.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(10, 22, 52, 110))
        img = over(img, c.filter(ImageFilter.GaussianBlur(40)))
    return img


def sparkles(img, pal, n, seed, area=(60, 60, S - 60, S - 60)):
    rng = random.Random(seed)
    sp = blank()
    ds = ImageDraw.Draw(sp)
    for _ in range(n):
        sparkle(ds, rng.uniform(area[0], area[2]), rng.uniform(area[1], area[3]), rng.uniform(6, 16), pal["core"] + (220,))
    return glow_pass(img, sp, blurs=((8, 0.8),))


def arrows_pass(img, items, pal):
    """items: list of (tip, angle, length, width)"""
    core, glow = blank(), blank()
    for tip, ang, length, w in items:
        energy_arrow(core, glow, tip, ang, length, pal, w)
    img = add(img, glow, 26, 0.9)
    img = add(img, glow, 8, 0.6)
    return over(img, core)


def impact(img, pal, pts, seed, n=9, spread=(0, math.tau), size=1.0):
    rng = random.Random(seed)
    b = blank()
    db = ImageDraw.Draw(b)
    for x, y in pts:
        for _ in range(n):
            a = rng.uniform(*spread)
            L = rng.uniform(35, 85) * size
            db.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=pal["core"] + (255,), width=int(5 * size))
        r = 20 * size
        db.ellipse((x - r, y - r, x + r, y + r), fill=pal["core"] + (255,))
    return glow_pass(img, b, blurs=((22, 1.0),))


def target_blob(img, x, y, r, pal, ring=True):
    """a dark enemy silhouette (round body + two ears/horns) with an optional glowing target ring"""
    t = blank()
    d = ImageDraw.Draw(t)
    d.ellipse((x - r, y - r * 0.85, x + r, y + r * 0.85), fill=(6, 10, 22, 235))
    d.polygon([(x - r * 0.7, y - r * 0.5), (x - r * 0.45, y - r * 1.35), (x - r * 0.2, y - r * 0.7)], fill=(6, 10, 22, 235))
    d.polygon([(x + r * 0.7, y - r * 0.5), (x + r * 0.45, y - r * 1.35), (x + r * 0.2, y - r * 0.7)], fill=(6, 10, 22, 235))
    img = over(img, t)
    if ring:
        g = blank()
        ellipse_ring(ImageDraw.Draw(g), x, y + r * 0.95, r * 1.25, r * 0.35, pal["glow"] + (255,), 6)
        img = glow_pass(img, g, blurs=((14, 0.9),))
    return img


def wind_lines(img, pal, seed, n, angle, area, length=(120, 300)):
    rng = random.Random(seed)
    a = math.radians(angle)
    l = blank()
    d = ImageDraw.Draw(l)
    for _ in range(n):
        x, y = rng.uniform(area[0], area[2]), rng.uniform(area[1], area[3])
        L = rng.uniform(*length)
        d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=pal["core"] + (rng.randint(90, 200),), width=rng.randint(2, 5))
    return glow_pass(img, l, blurs=((6, 0.7),))


def draw_bow(img, pal, cx, cy, size, rot_deg, drawn=0.0, arrow=True):
    """the Stormcaller bow: two curved limbs + string; rot = direction it shoots (deg). drawn 0..1 pulls the string."""
    a = math.radians(rot_deg)
    fx, fy = math.cos(a), math.sin(a)  # shooting direction
    nx, ny = -fy, fx  # along the limbs
    core, glow = blank(), blank()
    dc, dg = ImageDraw.Draw(core), ImageDraw.Draw(glow)
    pts = []
    for i in range(41):
        t = -1 + 2 * i / 40
        bend = (1 - t * t) * 0.3 * size  # grip forward, tips curve back toward the archer  # limbs curve toward the target
        pts.append((cx + nx * t * size + fx * bend, cy + ny * t * size + fy * bend))
    dg.line(pts, fill=pal["glow"] + (255,), width=int(size * 0.09))
    dc.line(pts, fill=(28, 50, 110, 255), width=int(size * 0.055))
    dc.line(pts, fill=pal["core"] + (255,), width=int(size * 0.02))
    top, bot = pts[0], pts[-1]
    grip = (cx + fx * size * 0.3, cy + fy * size * 0.3)
    pull = (grip[0] - fx * size * (0.3 + 0.45 * drawn), grip[1] - fy * size * (0.3 + 0.45 * drawn))
    dc.line([top, pull, bot], fill=pal["core"] + (230,), width=4)
    gx, gy = grip
    dg.ellipse((gx - size * 0.06, gy - size * 0.06, gx + size * 0.06, gy + size * 0.06), fill=pal["core"] + (255,))
    img = add(img, glow, 22, 0.9)
    img = over(img, core)
    if arrow:
        img = arrows_pass(img, [((grip[0] + fx * size * 0.4, grip[1] + fy * size * 0.4), rot_deg, size * (0.7 + 0.45 * drawn), size / 260)], pal)
    return img


def chain(img, pal, a, b):
    d = blank()
    dd = ImageDraw.Draw(d)
    dd.line([a, b], fill=pal["core"] + (255,), width=5)
    L = math.dist(a, b)
    n = max(2, int(L / 55))
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for i in range(1, n):
        x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
        r = 16
        rot = ang + (math.pi / 4 if i % 2 else 0)
        poly = [(x + math.cos(rot + k * math.pi / 2) * r * (1.5 if k % 2 == 0 else 0.8),
                 y + math.sin(rot + k * math.pi / 2) * r * (1.5 if k % 2 == 0 else 0.8)) for k in range(4)]
        dd.polygon(poly, outline=pal["glow"] + (255,), width=5)
    return glow_pass(img, d, blurs=((16, 1.0),))


# ---------------------------------------------------------------- the other bow icons
def bow_storm_nova():
    pal = STORM
    img = base_bg(pal, (0.5, 0.5), seed=2)
    c = (S / 2, S / 2)
    sw = blank()
    d = ImageDraw.Draw(sw)
    for r, w, a0 in ((150, 14, 20), (230, 9, 140), (310, 6, 260)):  # spin swirls
        d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), a0, a0 + 230, fill=pal["glow"] + (255,), width=w)
    img = glow_pass(img, sw, blurs=((24, 1.0),))
    items = []
    for i in range(10):
        ang = i * 36 + 8
        a = math.radians(ang)
        items.append(((c[0] + math.cos(a) * 400, c[1] + math.sin(a) * 400), ang, 250, 1.0))
    img = arrows_pass(img, items, pal)
    core = blank()
    ImageDraw.Draw(core).ellipse((c[0] - 70, c[1] - 70, c[0] + 70, c[1] + 70), fill=pal["core"] + (255,))
    img = glow_pass(img, core, blurs=((60, 1.0), (25, 1.0)))
    img = sparkles(img, pal, 22, 3)
    return finish(img, "bow_storm_nova")


def bow_piercing_gale():
    pal = STORM
    img = base_bg(pal, (0.35, 0.65), seed=4)
    img = wind_lines(img, pal, 5, 40, -38, (0, 250, S, S), (150, 420))
    for (x, y, r) in ((560, 500, 70), (730, 340, 60)):
        img = target_blob(img, x, y, r, pal, ring=False)
    # shock rings along the flight line
    rings = blank()
    dr = ImageDraw.Draw(rings)
    for k, (x, y) in enumerate(((420, 640), (600, 490), (770, 345))):
        r = 70 + k * 10
        dr.ellipse((x - r * 0.45, y - r, x + r * 0.45, y + r), outline=pal["core"] + (220,), width=6)
    rings = rings.rotate(-38, center=(S / 2, S / 2))
    img = glow_pass(img, rings, blurs=((14, 0.9),))
    img = arrows_pass(img, [((800, 300), -38, 820, 3.0), ((760, 400), -38, 420, 0.9), ((700, 260), -38, 380, 0.8)], pal)
    img = impact(img, pal, [(805, 296)], 6, n=12, spread=(math.radians(-130), math.radians(50)), size=1.4)
    return finish(img, "bow_piercing_gale")


def bow_triple_bolt():
    """v2: a fan of 3 arrows loosed together from the bow (lower left) toward the front"""
    pal = STORM
    img = base_bg(pal, (0.3, 0.7), seed=8)
    img = wind_lines(img, pal, 9, 18, -35, (250, 150, S, 700), (120, 260))
    # fan guide: faint wedge between the outer arrows
    w = blank()
    ox, oy = 230, 800
    d = ImageDraw.Draw(w)
    d.polygon([(ox, oy), (ox + math.cos(math.radians(-35 - 13)) * 900, oy + math.sin(math.radians(-35 - 13)) * 900),
               (ox + math.cos(math.radians(-35 + 13)) * 900, oy + math.sin(math.radians(-35 + 13)) * 900)],
              fill=pal["deep"] + (70,))
    img = add(img, w, 40, 1.0)
    items = []
    for deg, L, wd in ((-35 - 13, 600, 1.3), (-35, 700, 1.7), (-35 + 13, 600, 1.3)):
        a = math.radians(deg)
        items.append(((ox + math.cos(a) * 760, oy + math.sin(a) * 760), deg, L, wd))
    img = arrows_pass(img, items, pal)
    img = draw_bow(img, pal, 250, 770, 190, -35, drawn=0.0, arrow=False)
    flash = blank()
    ImageDraw.Draw(flash).ellipse((ox + 40, oy - 120, ox + 140, oy - 20), fill=pal["core"] + (255,))
    img = glow_pass(img, flash, blurs=((40, 1.0),), sharp=False)
    num = blank()
    d = ImageDraw.Draw(num)
    for k in range(3):  # three pips = three arrows
        x = 760 + k * 70
        d.polygon([(x, 820), (x + 26, 850), (x, 880), (x - 26, 850)], fill=pal["core"] + (255,))
    img = glow_pass(img, num, blurs=((12, 0.9),))
    img = sparkles(img, pal, 14, 10)
    return finish(img, "bow_triple_bolt")


def bow_thunderfall():
    pal = STORM
    img = base_bg(pal, (0.5, 0.15), seed=11)
    cl = blank()
    dc = ImageDraw.Draw(cl)
    rng = random.Random(12)
    for _ in range(14):
        x, y, r = rng.uniform(180, 840), rng.uniform(40, 200), rng.uniform(90, 160)
        dc.ellipse((x - r, y - r * 0.5, x + r, y + r * 0.5), fill=(28, 46, 96, 210))
    img = over(img, cl.filter(ImageFilter.GaussianBlur(22)))
    img = target_blob(img, 512, 800, 90, pal)
    img = arrows_pass(img, [((512, 760), 90, 640, 2.4), ((330, 840), 90, 260, 0.7), ((700, 850), 90, 260, 0.7),
                            ((410, 900), 90, 200, 0.6), ((620, 905), 90, 200, 0.6)], pal)
    ring = blank()
    ellipse_ring(ImageDraw.Draw(ring), 512, 850, 300, 75, pal["core"] + (255,), 9)
    img = glow_pass(img, ring, blurs=((24, 1.0),))
    img = impact(img, pal, [(512, 790)], 13, n=16, spread=(math.pi * 1.05, math.pi * 1.95), size=1.6)
    return finish(img, "bow_thunderfall")


def bow_chain_lightning():
    pal = STORM
    img = base_bg(pal, (0.5, 0.5), seed=14)
    pts = [(250, 330), (470, 640), (700, 420), (830, 760)]
    for i in range(len(pts) - 1):
        img = chain(img, pal, pts[i], pts[i + 1])
    for (x, y), r in zip(pts, (75, 70, 70, 65)):
        img = target_blob(img, x, y, r, pal)
    img = arrows_pass(img, [((230, 310), 220 - 180, 330, 1.5)], pal)
    img = impact(img, pal, pts, 15, n=8, size=0.9)
    return finish(img, "bow_chain_lightning")


def bow_static_charge():
    pal = STORM
    img = base_bg(pal, (0.5, 0.5), seed=16)
    aura = blank()
    ImageDraw.Draw(aura).ellipse((180, 180, 844, 844), fill=pal["deep"] + (120,))
    img = add(img, aura, 80, 1.0)
    img = draw_bow(img, pal, 470, 512, 330, -45, drawn=0.6)
    # charge sparks gathering along the limb
    rng = random.Random(17)
    sp = blank()
    d = ImageDraw.Draw(sp)
    for _ in range(40):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(200, 380)
        x, y = 470 + math.cos(a) * r, 512 + math.sin(a) * r
        d.line([(x, y), (x - math.cos(a) * 40, y - math.sin(a) * 40)], fill=pal["core"] + (220,), width=4)
    img = glow_pass(img, sp, blurs=((10, 0.9),))
    img = sparkles(img, pal, 26, 18)
    return finish(img, "bow_static_charge")


def bow_rapid_fire():
    pal = STORM
    img = base_bg(pal, (0.3, 0.5), seed=19)
    img = wind_lines(img, pal, 20, 30, 0, (100, 150, S, S - 150), (200, 500))
    items = []
    for k in range(7):
        y = 230 + k * 95
        x = 640 + (k % 2) * 140 + (3 - abs(k - 3)) * 60
        items.append(((x, y), 0, 420 + (3 - abs(k - 3)) * 60, 1.0))
    img = arrows_pass(img, items, pal)
    chev = blank()
    d = ImageDraw.Draw(chev)
    for k in range(3):  # speed chevrons
        x = 140 + k * 80
        d.line([(x, 420), (x + 50, 512), (x, 604)], fill=pal["core"] + (255,), width=18)
    img = glow_pass(img, chev, blurs=((16, 1.0),))
    return finish(img, "bow_rapid_fire")


def bow_ricochet_shot():
    pal = STORM
    img = base_bg(pal, (0.5, 0.5), seed=21)
    pts = [(120, 760), (420, 300), (650, 760), (900, 280)]
    path = blank()
    d = ImageDraw.Draw(path)
    for i in range(3):
        a, b = pts[i], pts[i + 1]
        for k in range(0, 20, 2):  # dashed light trail
            f0, f1 = k / 20, (k + 1) / 20
            d.line([(a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0), (a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1)],
                   fill=pal["core"] + (255,), width=8)
    img = glow_pass(img, path, blurs=((18, 1.0),))
    for x, y in pts[1:3]:
        img = target_blob(img, x, y + (90 if y > 500 else -90), 60, pal, ring=False)
    img = impact(img, pal, pts[1:3], 22, n=14, size=1.2)
    ang = math.degrees(math.atan2(pts[3][1] - pts[2][1], pts[3][0] - pts[2][0]))
    img = arrows_pass(img, [(pts[3], ang, 420, 2.2)], pal)
    return finish(img, "bow_ricochet_shot")


def bow_shadow_parry():
    pal = STORM
    img = base_bg(pal, (0.5, 0.55), seed=23)
    dome = blank()
    d = ImageDraw.Draw(dome)
    d.ellipse((150, 180, 874, 904), outline=pal["glow"] + (255,), width=12)
    d.ellipse((190, 220, 834, 864), fill=pal["deep"] + (60,))
    img = glow_pass(img, dome, blurs=((30, 1.0),))
    # incoming hits deflected off the guard
    img = impact(img, pal, [(300, 330), (720, 330)], 24, n=10, size=1.1)
    img = draw_bow(img, pal, 512, 540, 360, -90, drawn=0.0, arrow=False)
    # three counter arrows striking down at the attacker's feet
    img = arrows_pass(img, [((400, 880), 75, 300, 0.9), ((512, 900), 90, 320, 1.0), ((624, 880), 105, 300, 0.9)], pal)
    return finish(img, "bow_shadow_parry")


def figure(layer, cx, cy, scale, rot_deg, pose, color, bow_color=None):
    """a solid archer silhouette. pose: dict of 2D points (local, y down, ~unit = 100 px) for the joints:
    head, neck, hip, lhand, rhand, lknee, rknee, lfoot, rfoot (+ optional lelbow/relbow). Rotated by rot_deg."""
    a = math.radians(rot_deg)
    c, s_ = math.cos(a), math.sin(a)

    def P(k):
        x, y = pose[k]
        x, y = x * scale / 100, y * scale / 100
        return (cx + x * c - y * s_, cy + x * s_ + y * c)

    d = ImageDraw.Draw(layer)
    w = int(34 * scale / 100)

    def limb(*keys, width=w):
        pts = [P(k) for k in keys]
        d.line(pts, fill=color, width=width, joint="curve")
        for x, y in pts:
            r = width / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=color)

    limb("neck", "hip", width=int(w * 1.6))
    limb("hip", "lknee", "lfoot")
    limb("hip", "rknee", "rfoot")
    limb("neck", "lelbow" if "lelbow" in pose else "lhand", "lhand")
    limb("neck", "relbow" if "relbow" in pose else "rhand", "rhand")
    hx, hy = P("head")
    r = 30 * scale / 100
    d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=color)
    if bow_color:  # bow held in the left hand: a curved limb across the hand
        lx, ly = P("lhand")
        ang = math.atan2(P("lhand")[1] - P("neck")[1], P("lhand")[0] - P("neck")[0])
        nx, ny = -math.sin(ang), math.cos(ang)
        pts = []
        for i in range(21):
            t = -1 + i / 10
            bend = (1 - t * t) * 0.25
            pts.append((lx + nx * t * 75 * scale / 100 + math.cos(ang) * bend * 60 * scale / 100,
                        ly + ny * t * 75 * scale / 100 + math.sin(ang) * bend * 60 * scale / 100))
        d.line(pts, fill=bow_color, width=max(3, int(w * 0.35)))


STAND = {"head": (0, -165), "neck": (0, -125), "hip": (0, -35), "lhand": (-70, -85), "lelbow": (-40, -110),
         "rhand": (40, -55), "lknee": (-15, 15), "rknee": (15, 15), "lfoot": (-25, 70), "rfoot": (25, 70)}
TUCK = {"head": (0, -95), "neck": (0, -60), "hip": (0, 20), "lhand": (-55, -10), "lelbow": (-50, -50),
        "rhand": (45, 0), "relbow": (40, -40), "lknee": (-25, -30), "rknee": (25, -25), "lfoot": (-30, 30),
        "rfoot": (30, 35)}
CROUCH = {"head": (-30, -110), "neck": (-20, -75), "hip": (10, 0), "lhand": (-95, -45), "lelbow": (-60, -60),
          "rhand": (20, -20), "lknee": (-45, 20), "rknee": (55, 15), "lfoot": (-45, 70), "rfoot": (40, 70)}


def bow_gale_step():
    pal = STORM
    img = base_bg(pal, (0.5, 0.5), seed=25)
    img = wind_lines(img, pal, 26, 30, 180, (200, 300, S, 820), (150, 350))
    # ground line
    g = blank()
    ImageDraw.Draw(g).line([(90, 860), (934, 860)], fill=pal["glow"] + (160,), width=6)
    img = glow_pass(img, g, blurs=((14, 0.8),))
    # the back-flip arc swoosh (from the right, over the top, landing on the left)
    sw = blank()
    d = ImageDraw.Draw(sw)
    for k, w in enumerate((44, 24, 10)):
        r = 300 - k * 22
        d.arc((512 - r, 560 - r, 512 + r, 560 + r), 195, 345, fill=pal["core"] + (255,) if k == 2 else pal["glow"] + (255,), width=w)
    img = glow_pass(img, sw, blurs=((26, 1.0),))
    head = blank()
    a = math.radians(195)
    x, y = 512 + math.cos(a) * 300, 560 + math.sin(a) * 300
    ImageDraw.Draw(head).polygon([(x - 45, y + 85), (x - 75, y - 20), (x + 35, y + 5)], fill=pal["core"] + (255,))
    img = glow_pass(img, head, blurs=((18, 1.0),))
    # three phases: take-off (right, faint) -> upside down at the top (mid) -> landing crouch (left, bright)
    for cx, cy, rot, pose, alpha, scale in ((790, 780, 15, STAND, 90, 110), (512, 175, 180, TUCK, 170, 105),
                                            (250, 790, 0, CROUCH, 255, 120)):
        layer = blank()
        figure(layer, cx, cy, scale, rot, pose, pal["glow"] + (alpha,), bow_color=pal["core"] + (alpha,))
        img = add(img, layer, 16, 0.6)
        if alpha == 255:
            dark = blank()
            figure(dark, cx, cy, scale, rot, pose, (8, 14, 30, 255), bow_color=pal["core"] + (255,))
            img = over(img, dark)
        else:
            img = over(img, layer)
    img = sparkles(img, pal, 14, 26)
    return finish(img, "bow_gale_step")


# ---------------------------------------------------------------- Dash (shared by every weapon: neutral gold/white)
DASH = {"bg0": (20, 18, 30), "bg1": (60, 52, 80), "glow": (255, 200, 90), "core": (255, 248, 225),
        "deep": (190, 120, 40), "frame": (215, 195, 150)}


def dash():
    pal = DASH
    img = radial_bg(pal["bg0"], pal["bg1"], center=(0.62, 0.5))
    img = wind_lines(img, pal, 31, 46, 180, (120, 230, S - 80, 800), (160, 460))
    # afterimages trailing behind (left), getting fainter
    for k, (x, alpha) in enumerate(((330, 60), (450, 110), (570, 170))):
        layer = blank()
        figure(layer, x, 690, 150, 18, RUN, pal["glow"] + (alpha,))
        img = add(img, layer, 10, 0.9)
    # the dashing figure (front, dark silhouette with a bright rim)
    rim = blank()
    figure(rim, 720, 690, 150, 18, RUN, pal["core"] + (255,))
    img = glow_pass(img, rim, blurs=((22, 1.0),), sharp=False)
    body = blank()
    figure(body, 720, 690, 140, 18, RUN, (14, 12, 22, 255))
    img = over(img, body)
    # speed chevrons + burst of dust at the push-off
    ch = blank()
    d = ImageDraw.Draw(ch)
    for k in range(3):
        x = 790 + k * 55
        d.line([(x, 300), (x + 45, 360), (x, 420)], fill=pal["core"] + (255,), width=16)
    img = glow_pass(img, ch, blurs=((14, 1.0),))
    img = impact(img, pal, [(560, 840)], 32, n=10, spread=(math.pi * 0.9, math.pi * 1.4), size=1.0)
    return finish_pal(img, "dash", pal)


RUN = {"head": (20, -165), "neck": (10, -125), "hip": (-10, -35), "lhand": (70, -95), "lelbow": (45, -125),
       "rhand": (-85, -60), "relbow": (-50, -85), "lknee": (40, 0), "rknee": (-55, 10), "lfoot": (70, 55),
       "rfoot": (-110, 20)}


def finish_pal(img, name, pal):
    img = vignette(img)
    img = frame(img, pal)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".png")
    img.resize((FINAL, FINAL), Image.LANCZOS).save(path)
    print("wrote", path)
    return path


ICONS = {"bow_arrow_shower": bow_arrow_shower, "bow_storm_nova": bow_storm_nova, "bow_piercing_gale": bow_piercing_gale,
         "bow_triple_bolt": bow_triple_bolt, "bow_thunderfall": bow_thunderfall, "bow_chain_lightning": bow_chain_lightning,
         "bow_static_charge": bow_static_charge, "bow_rapid_fire": bow_rapid_fire, "bow_ricochet_shot": bow_ricochet_shot,
         "bow_shadow_parry": bow_shadow_parry, "bow_gale_step": bow_gale_step, "dash": dash}


def contact_sheet(names, path, cols=4):
    ims = [Image.open(os.path.join(OUT, n + ".png")) for n in names]
    t = 256
    rows = math.ceil(len(ims) / cols)
    sheet = Image.new("RGB", (cols * (t + 10) + 10, rows * (t + 10) + 10), (30, 30, 34))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((t, t), Image.LANCZOS), (10 + (i % cols) * (t + 10), 10 + (i // cols) * (t + 10)))
    sheet.save(path)
    print("sheet", path)

if __name__ == "__main__":
    names = sys.argv[1:] or list(ICONS)
    for n in names:
        ICONS[n]()
    contact_sheet(names, os.path.join(OUT, "_sheet.png"))
