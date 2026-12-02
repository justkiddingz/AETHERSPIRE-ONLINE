"""Passive tree LAYOUT SKETCH (user 2026-12-02, proposal - not the final tree).
3 big corners STR / DEX / INT (the frame: atk / def / speed spread evenly), 5 damage types laid ACROSS the corners,
a small Mastery cluster per weapon (8 weapons) at the edge where it fits, Keystones on the outer ring, start in the
centre. Output: docs/passive_tree_sketch.png

    python tools/design/passive_tree_sketch.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "passive_tree_sketch.png")
W = H = 2100
C = (W // 2, H // 2 + 60)
rnd = random.Random(4)


def font(size, bold=False):
    for f in (("tahomabd.ttf" if bold else "tahoma.ttf"), "LeelaUIb.ttf" if bold else "LeelawUI.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(os.path.join("C:/Windows/Fonts", f), size)
        except OSError:
            continue
    return ImageFont.load_default()


def pol(r, deg):
    a = math.radians(deg)
    return (C[0] + r * math.cos(a), C[1] + r * math.sin(a))


STR_C, DEX_C, INT_C = (235, 90, 80), (90, 210, 120), (130, 120, 255)
CORNERS = {"STR": (-90, STR_C), "DEX": (30, DEX_C), "INT": (150, INT_C)}
GOLD = (236, 196, 112)
BG = (12, 16, 30)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def corner_color(deg):
    """colour of the sector at an angle (blends between the two nearest corners)"""
    pts = [(-90, STR_C), (30, DEX_C), (150, INT_C), (270, STR_C)]
    d = (deg + 90) % 360 - 90
    for (a0, c0), (a1, c1) in zip(pts, pts[1:]):
        if a0 <= d <= a1:
            return mix(c0, c1, (d - a0) / (a1 - a0))
    return STR_C


img = Image.new("RGB", (W, H), BG)
# ---------------------------------------------------------------- sector glow
glow = Image.new("RGB", (W, H), BG)
gd = ImageDraw.Draw(glow)
for deg in range(0, 360, 2):
    col = mix(BG, corner_color(deg), 0.32)
    gd.pieslice((C[0] - 720, C[1] - 720, C[0] + 720, C[1] + 720), deg - 1, deg + 2, fill=col)
glow = glow.filter(ImageFilter.GaussianBlur(40))
img = Image.blend(img, glow, 0.9)
d = ImageDraw.Draw(img, "RGBA")

# ---------------------------------------------------------------- element bands (across the corners)
ELEMENTS = [  # name, start deg, end deg, colour, status
    ("Fire  (Burn)", -120, -62, (255, 120, 40), "ไฟ"),
    ("Wind  (Knockback)", -58, -8, (150, 240, 200), "ลม"),
    ("Storm  (Shock)", 8, 62, (90, 180, 255), "ฟ้า"),
    ("Frost  (Chill)", 118, 178, (160, 225, 255), "น้ำแข็ง"),
    ("Physical  (Bleed)", 182, 238, (200, 200, 210), "กายภาพ"),
    ("Physical  (Bleed)", 66, 112, (200, 200, 210), "กายภาพ"),
]
label_jobs = []
for name, a0, a1, col, th in ELEMENTS:
    for r in range(395, 455, 2):
        d.arc((C[0] - r, C[1] - r, C[0] + r, C[1] + r), a0, a1, fill=col + (70,), width=2)
    x, y = pol(425, (a0 + a1) / 2)
    f = font(24, True)
    label_jobs.append((x, y, th + "  " + name.split("  ")[1], col))

# ---------------------------------------------------------------- the web: rings of small nodes + spokes
RINGS = [130, 230, 330, 425, 520]
nodes = []
for ri, r in enumerate(RINGS):
    n = 12 + ri * 10
    off = rnd.uniform(0, 360 / n)
    ring = []
    for k in range(n):
        deg = off + k * 360 / n + rnd.uniform(-3, 3)
        ring.append((r + rnd.uniform(-10, 10), deg))
    nodes.append(ring)
# arcs between neighbours on a ring (with gaps = choices)
for ri, ring in enumerate(nodes):
    for k in range(len(ring)):
        if rnd.random() < 0.72:
            r1, a1 = ring[k]
            r2, a2 = ring[(k + 1) % len(ring)]
            d.line([pol(r1, a1), pol(r2, a2)], fill=(200, 190, 160, 110), width=3)
# spokes between rings
for ri in range(len(nodes) - 1):
    inner, outer = nodes[ri], nodes[ri + 1]
    for r1, a1 in outer:
        if rnd.random() < 0.55:
            r0, a0 = min(inner, key=lambda p: abs(((p[1] - a1 + 180) % 360) - 180))
            d.line([pol(r0, a0), pol(r1, a1)], fill=(200, 190, 160, 110), width=3)
# start node connections
for r, a in nodes[0]:
    d.line([C, pol(r, a)], fill=(236, 196, 112, 150), width=3)
for ring in nodes:
    for r, a in ring:
        x, y = pol(r, a)
        col = corner_color(a)
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=mix(col, (255, 255, 255), 0.25) + (255,), outline=(20, 20, 30, 255),
                  width=2)

for x, y, t, col in label_jobs:
    bb = d.textbbox((x, y), t, font=font(24, True), anchor="mm")
    d.rounded_rectangle((bb[0] - 10, bb[1] - 6, bb[2] + 10, bb[3] + 6), 8, fill=(12, 16, 30, 230), outline=col + (255,), width=2)
    d.text((x, y), t, font=font(24, True), fill=col + (255,), anchor="mm")

# ---------------------------------------------------------------- keystones (outer ring, diamonds)
KEYS = [(-110, "Blood Pact", "ใช้ HP แทน MP"), (-70, "Unbreakable", "ถึกมาก แต่ช้าลง"),
        (0, "Wind Walker", "ยิ่งเดินเร็วยิ่งแรง"), (55, "Glass Edge", "คริ x2 แต่ HP -40%"),
        (100, "Shadow Step", "หลบแล้วคริแน่นอน"), (140, "Aether Heart", "MP เป็นโล่"),
        (190, "Legion", "orb +2 ลูก แต่อ่อนลง"), (235, "Holy Bulwark", "บล็อกเวทได้")]
for deg, nm, th in KEYS:
    x, y = pol(700, deg)
    r = 26
    d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=(255, 215, 120, 255), outline=(90, 60, 20, 255))
    d.line([pol(615, deg), (x, y)], fill=(236, 196, 112, 160), width=4)
    tx, ty = pol(790, deg)
    d.text((tx, ty - 12), nm, font=font(20, True), fill=(255, 225, 150), anchor="mm")
    d.text((tx, ty + 14), th, font=font(18), fill=(225, 215, 190), anchor="mm")

# ---------------------------------------------------------------- weapon mastery clusters (8 weapons)
WEAPONS = [(-90, "ดาบใหญ่", "GS", "STR · Fire"), (-45, "หอก", "SP", "STR/DEX · Wind"),
           (-15, "หน้าไม้", "XB", "STR/DEX · เจาะเกราะ"), (30, "ธนู", "BW", "DEX · Storm"),
           (88, "ดาบคู่สั้น", "DG", "DEX/INT · Bleed"), (135, "คทา", "ST", "INT · Frost"),
           (168, "Summoner Orb", "OR", "INT · orb ยิงเอง"), (212, "ดาบโล่", "SH", "STR/INT · Block")]
for deg, th, en, tag in WEAPONS:
    cx, cy = pol(590, deg)
    col = corner_color(deg)
    # small mastery nodes around the notable
    for k in range(5):
        a = math.radians(deg + 90 + k * 72)
        nx, ny = cx + 52 * math.cos(a), cy + 52 * math.sin(a)
        d.line([(cx, cy), (nx, ny)], fill=col + (200,), width=3)
        d.ellipse((nx - 8, ny - 8, nx + 8, ny + 8), fill=col + (255,), outline=(20, 20, 30, 255), width=2)
    d.line([pol(520, deg), (cx, cy)], fill=col + (220,), width=5)
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(20, 26, 48, 255), outline=col + (255,), width=6)
    d.text((cx, cy), en, font=font(24, True), fill=col, anchor="mm")
    lx, ly = pol(590, deg)
    off = 62
    ly2 = ly + (off if math.sin(math.radians(deg)) >= -0.2 else -off)
    d.text((lx, ly2 - 12 if ly2 > ly else ly2 - 20), th, font=font(24, True), fill=(255, 255, 255), anchor="mm")
    d.text((lx, ly2 + 14 if ly2 > ly else ly2 + 6), tag, font=font(18), fill=mix(col, (255, 255, 255), 0.4), anchor="mm")

# ---------------------------------------------------------------- corner titles
for nm, (deg, col) in CORNERS.items():
    x, y = pol(880 if nm == "STR" else 830, deg)
    sub = {"STR": "HP · Defense · Block · กายภาพ", "DEX": "Evasion · Crit · Attack speed · Move speed",
           "INT": "MP · Aether Ward · CDR · Cast speed"}[nm]
    d.text((x, y - 18), nm, font=font(56, True), fill=col, anchor="mm")
    d.text((x, y + 26), sub, font=font(22), fill=mix(col, (255, 255, 255), 0.5), anchor="mm")

# ---------------------------------------------------------------- start node
d.ellipse((C[0] - 46, C[1] - 46, C[0] + 46, C[1] + 46), fill=(30, 36, 64, 255), outline=GOLD + (255,), width=6)
d.text(C, "START", font=font(22, True), fill=GOLD, anchor="mm")

# ---------------------------------------------------------------- title + legend
d.text((40, 30), "Aetherspire - Passive Tree (ร่างผัง)", font=font(42, True), fill=GOLD)
d.text((40, 84), "เริ่มกลาง แล้วเดินเส้นไปทางไหนก็ได้ · 1 แต้ม / 2 เลเวล (+1 ต่อบอสชั้นแรก) ≈ 57 แต้ม · ทั้งต้น ~150-180 โหนด",
       font=font(22), fill=(210, 215, 235))
lg = [((220, 215, 190), "โหนดเล็ก (+ค่าเล็ก ๆ เช่น +8% Fire, +5 STR)", "dot"),
      ((236, 196, 112), "กลุ่ม Mastery ของอาวุธ (5 โหนด + Notable)", "big"),
      ((255, 215, 120), "Keystone ขอบนอก (เปลี่ยนกติกา ได้อย่างเสียอย่าง)", "dia"),
      ((255, 160, 80), "แถบธาตุ (พาดข้ามมุม ใครก็เดินไปเอาได้)", "band")]
y0 = H - 190
for i, (col, txt, kind) in enumerate(lg):
    y = y0 + i * 40
    x = 50
    if kind == "dot":
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=col)
    elif kind == "big":
        d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=col, width=5)
    elif kind == "dia":
        d.polygon([(x, y - 14), (x + 14, y), (x, y + 14), (x - 14, y)], fill=col)
    else:
        d.rectangle((x - 16, y - 7, x + 16, y + 7), fill=col + (140,))
    d.text((x + 30, y), txt, font=font(22), fill=(225, 228, 240), anchor="lm")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.save(OUT)
print("wrote", OUT)
