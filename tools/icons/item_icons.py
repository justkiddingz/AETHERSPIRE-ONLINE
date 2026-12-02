"""Item icons for the inventory (user 2026-12-02) - drawn in code like the menu / skill icons.

    python tools/icons/item_icons.py      -> Assets/Icons/Items/<item_id>.png (256x256, transparent) + _sheet_items.png
The slot frame / rarity colour is drawn by the UI, so an icon is only the object: flat colour blocks with a light
top-left plane and a darker bottom-right plane (faceted look that matches the low-poly models), a dark outline and a
soft glow for magic items. Add an item: write/choose a draw function and put (item_id, fn, palette) in ICONS.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(REPO, "Assets", "Icons", "Items")
S, FINAL = 512, 256
INK = (24, 20, 30, 255)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


def poly(d, pts, col, outline=True):
    d.polygon(pts, fill=col)
    if outline:
        d.line(pts + [pts[0]], fill=INK, width=10, joint="curve")


def faceted(d, pts, col, split=None):
    """polygon with a light half and a dark half (split = index pair of the dividing diagonal)."""
    poly(d, pts, col)
    if split:
        a, b = split
        n = len(pts)
        half = [pts[(a + i) % n] for i in range(((b - a) % n) + 1)]
        d.polygon(half, fill=shade(col, 0.78))
        d.line(pts + [pts[0]], fill=INK, width=10, joint="curve")


def canvas():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def finish(img, glow=None):
    if glow:
        g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        mask = img.split()[3].filter(ImageFilter.GaussianBlur(18))
        g.paste(Image.new("RGBA", (S, S), glow + (255,)), (0, 0), mask)
        img = Image.alpha_composite(g, img)
    return img


# ---------------------------------------------------------------- weapons
def sword(p):
    img = canvas(); d = ImageDraw.Draw(img)
    blade = [(150, 362), (330, 110), (378, 92), (360, 140), (180, 392)]
    faceted(d, blade, p["blade"], split=(1, 4))
    d.line([(165, 377), (355, 117)], fill=shade(p["blade"], 1.15), width=8)
    poly(d, [(110, 340), (200, 430), (222, 408), (132, 318)], p["metal"])        # guard
    poly(d, [(150, 390), (96, 444), (118, 466), (172, 412)], p["grip"])          # grip
    d.ellipse((70, 448, 116, 494), fill=p["metal"], outline=INK, width=8)       # pommel
    return finish(img, p.get("glow"))


def bow(p):
    img = canvas(); d = ImageDraw.Draw(img)
    # limbs as a faceted arc
    pts_o, pts_i = [], []
    for k in range(9):
        a = math.radians(-60 + k * 15)
        pts_o.append((150 + math.cos(a) * 250, 256 + math.sin(a) * 250))
        pts_i.append((150 + math.cos(a) * 214, 256 + math.sin(a) * 214))
    limb = pts_o + pts_i[::-1]
    poly(d, limb, p["wood"])
    d.polygon(pts_o[4:] + pts_i[4:][::-1], fill=shade(p["wood"], 0.78))
    d.line(limb + [limb[0]], fill=INK, width=10, joint="curve")
    d.line([pts_o[0], pts_o[-1]], fill=p["string"], width=6)                     # string
    poly(d, [(372, 228), (412, 228), (412, 284), (372, 284)], p["grip"])        # grip wrap
    for tip in (pts_o[0], pts_o[-1]):                                            # glowing tips
        d.ellipse((tip[0] - 18, tip[1] - 18, tip[0] + 18, tip[1] + 18), fill=p["gem"], outline=INK, width=6)
    return finish(img, p.get("glow"))


def spear(p):
    img = canvas(); d = ImageDraw.Draw(img)
    d.line([(96, 440), (348, 160)], fill=INK, width=34)
    d.line([(96, 440), (348, 160)], fill=p["wood"], width=20)
    head = [(330, 182), (410, 74), (440, 70), (434, 102), (352, 200)]
    faceted(d, head, p["blade"], split=(1, 4))
    for k, y in enumerate((0, 1)):                                              # wind ribbons
        d.arc((250 + k * 20, 170 + k * 26, 380 + k * 20, 300 + k * 26), 200, 320, fill=p["ribbon"], width=12)
    poly(d, [(318, 196), (338, 176), (366, 204), (346, 224)], p["metal"])        # collar
    return finish(img, p.get("glow"))


# ---------------------------------------------------------------- armour
def helm(p):
    img = canvas(); d = ImageDraw.Draw(img)
    dome = [(256, 92), (360, 140), (400, 250), (392, 360), (120, 360), (112, 250), (152, 140)]
    faceted(d, dome, p["main"], split=(0, 3))
    poly(d, [(112, 330), (400, 330), (410, 380), (102, 380)], p["trim"])        # rim
    if p.get("visor"):
        poly(d, [(180, 250), (332, 250), (318, 300), (194, 300)], INK, outline=False)
    d.line([(256, 100), (256, 330)], fill=shade(p["main"], 1.15), width=10)
    return finish(img, p.get("glow"))


def armor(p):
    img = canvas(); d = ImageDraw.Draw(img)
    body = [(170, 100), (342, 100), (410, 160), (380, 250), (360, 420), (152, 420), (132, 250), (102, 160)]
    faceted(d, body, p["main"], split=(1, 5))
    poly(d, [(206, 100), (306, 100), (256, 170)], shade(p["main"], 0.6))         # neckline
    poly(d, [(152, 330), (360, 330), (360, 362), (152, 362)], p["trim"])        # belt
    d.rounded_rectangle((236, 326, 276, 366), radius=6, fill=p.get("gem", p["trim"]), outline=INK, width=6)
    return finish(img, p.get("glow"))


def gloves(p):
    img = canvas(); d = ImageDraw.Draw(img)
    for dx in (0, 120):
        hand = [(120 + dx, 170), (210 + dx, 150), (236 + dx, 260), (226 + dx, 360), (140 + dx, 372), (104 + dx, 260)]
        faceted(d, hand, p["main"], split=(1, 4))
        poly(d, [(132 + dx, 330), (232 + dx, 318), (240 + dx, 380), (136 + dx, 396)], p["trim"])
    return finish(img, p.get("glow"))


def boots(p):
    img = canvas(); d = ImageDraw.Draw(img)
    for dx in (0, 140):
        b = [(110 + dx, 110), (210 + dx, 110), (214 + dx, 300), (290 + dx, 340), (290 + dx, 400), (110 + dx, 400)]
        faceted(d, b, p["main"], split=(1, 4))
        poly(d, [(104 + dx, 104), (216 + dx, 104), (216 + dx, 150), (104 + dx, 150)], p["trim"])
        poly(d, [(110 + dx, 380), (292 + dx, 380), (292 + dx, 410), (110 + dx, 410)], shade(p["main"], 0.5))
    return finish(img, p.get("glow"))


def ring(p):
    img = canvas(); d = ImageDraw.Draw(img)
    d.ellipse((126, 176, 386, 436), outline=INK, width=62)
    d.ellipse((132, 182, 380, 430), outline=p["metal"], width=46)
    d.arc((132, 182, 380, 430), 20, 200, fill=shade(p["metal"], 0.75), width=46)
    gem = [(256, 96), (316, 150), (256, 214), (196, 150)]
    faceted(d, gem, p["gem"], split=(0, 2))
    return finish(img, p.get("glow"))


def necklace(p):
    img = canvas(); d = ImageDraw.Draw(img)
    d.arc((96, 40, 416, 380), 20, 160, fill=INK, width=24)
    d.arc((96, 40, 416, 380), 20, 160, fill=p["metal"], width=12)
    pend = p.get("fang") and [(226, 330), (286, 330), (256, 460)] or [(256, 300), (320, 370), (256, 450), (192, 370)]
    faceted(d, pend, p["gem"], split=(0, 2) if len(pend) == 4 else None)
    d.ellipse((236, 300, 276, 340), fill=p["metal"], outline=INK, width=6)
    return finish(img, p.get("glow"))


# ---------------------------------------------------------------- consumables / materials
def potion(p):
    img = canvas(); d = ImageDraw.Draw(img)
    flask = [(206, 150), (306, 150), (306, 210), (390, 300), (370, 430), (142, 430), (122, 300), (206, 210)]
    poly(d, flask, (210, 225, 240, 255))
    d.polygon([(130, 320), (382, 320), (370, 428), (142, 428)], fill=p["liquid"])
    d.polygon([(256, 320), (382, 320), (370, 428), (256, 428)], fill=shade(p["liquid"], 0.75))
    d.line(flask + [flask[0]], fill=INK, width=10, joint="curve")
    poly(d, [(196, 110), (316, 110), (316, 154), (196, 154)], (150, 100, 60, 255))  # cork
    d.line([(160, 250), (186, 222)], fill=(255, 255, 255, 220), width=10)
    return finish(img, p.get("glow"))


def pelt(p):
    img = canvas(); d = ImageDraw.Draw(img)
    pts = [(130, 140), (220, 110), (300, 130), (390, 110), (410, 220), (380, 330), (410, 420), (300, 400),
           (210, 430), (110, 400), (140, 300), (100, 210)]
    faceted(d, pts, p["main"], split=(2, 8))
    for k in range(4):
        d.line([(180 + k * 50, 180), (200 + k * 50, 360)], fill=shade(p["main"], 0.6), width=8)
    return finish(img, p.get("glow"))


def tusk(p):
    img = canvas(); d = ImageDraw.Draw(img)
    pts = [(120, 420), (160, 300), (230, 200), (330, 130), (420, 110), (340, 180), (260, 260), (200, 360), (176, 440)]
    faceted(d, pts, p["main"], split=(4, 8))
    return finish(img, p.get("glow"))


def spore(p):
    img = canvas(); d = ImageDraw.Draw(img)
    for (cx, cy, r) in ((210, 300, 110), (330, 220, 80), (330, 370, 60)):
        pts = [(cx + math.cos(math.radians(a)) * r, cy + math.sin(math.radians(a)) * r) for a in range(0, 360, 60)]
        faceted(d, pts, p["main"], split=(0, 3))
    return finish(img, p.get("glow"))


def pouch(p):
    """Gold pouch (user 2026-12-02): round drawstring sack, tied neck, coins spilling at the front."""
    img = canvas(); d = ImageDraw.Draw(img)
    body = [(256, 168), (348, 196), (410, 280), (404, 380), (340, 440), (172, 440), (108, 380), (102, 280), (164, 196)]
    faceted(d, body, p["main"], split=(0, 5))
    neck = [(204, 140), (308, 140), (296, 196), (216, 196)]
    poly(d, neck, shade(p["main"], 0.85))
    top = [(176, 92), (226, 120), (256, 96), (286, 120), (336, 92), (316, 146), (196, 146)]   # frilled opening
    poly(d, top, shade(p["main"], 1.08))
    d.line([(200, 184), (312, 184)], fill=p["rope"], width=16)                                 # drawstring
    d.line([(312, 184), (344, 236)], fill=p["rope"], width=10)
    d.ellipse((334, 228, 356, 250), fill=p["rope"], outline=INK, width=5)
    d.ellipse((206, 270, 306, 370), fill=p["coin"], outline=INK, width=8)                      # stamped coin
    d.ellipse((222, 286, 290, 354), outline=shade(p["coin"], 0.7), width=6)
    if QFONT:
        d.text((256, 322), "G", fill=(110, 62, 16, 255), font=QFONT_G, anchor="mm")       # G = Gold
    for cx, cy in ((128, 430), (176, 452), (390, 440)):                                        # spilled coins
        d.ellipse((cx - 30, cy - 16, cx + 30, cy + 16), fill=p["coin"], outline=INK, width=6)
        d.ellipse((cx - 30, cy - 22, cx + 30, cy + 10), fill=shade(p["coin"], 1.12), outline=INK, width=6)
    return finish(img, p.get("glow"))


def sack(p):
    """Loot sack (user 2026-12-02): bigger leather bag tied with rope, a patch, and a '?' tag - you only find out
    what is inside when you pick it up (the colour of the name above it shows the rarity)."""
    img = canvas(); d = ImageDraw.Draw(img)
    body = [(256, 150), (370, 176), (430, 270), (424, 400), (360, 460), (152, 460), (88, 400), (82, 270), (142, 176)]
    faceted(d, body, p["main"], split=(0, 5))
    top = [(170, 64), (220, 104), (256, 70), (292, 104), (342, 64), (328, 150), (184, 150)]
    poly(d, top, shade(p["main"], 1.1))
    poly(d, [(176, 146), (336, 146), (330, 176), (182, 176)], p["rope"])                     # rope wrap
    d.line([(330, 160), (380, 120)], fill=INK, width=18)
    d.line([(330, 160), (380, 120)], fill=p["rope"], width=10)
    poly(d, [(132, 290), (204, 270), (214, 340), (142, 360)], shade(p["main"], 0.62))         # patch
    for k in range(3):
        d.line([(140 + k * 22, 300 + k * 2), (148 + k * 22, 352 - k * 4)], fill=p["rope"], width=5)
    tag = [(262, 250), (378, 236), (392, 350), (276, 366)]                                    # '?' tag
    poly(d, tag, p["tag"])
    d.text((300, 252), "?", fill=INK, font=QFONT)
    return finish(img, p.get("glow"))


try:
    from PIL import ImageFont
    QFONT = ImageFont.truetype("arialbd.ttf", 104)
    QFONT_G = ImageFont.truetype("arialbd.ttf", 64)
except Exception:  # noqa: BLE001
    QFONT = None


LEATHER = {"main": (150, 100, 62), "trim": (92, 60, 38)}
IRON = {"main": (165, 172, 186), "trim": (96, 100, 116), "visor": True}
MOSS = {"main": (96, 140, 78), "trim": (210, 170, 90), "gem": (120, 220, 150), "glow": (90, 220, 130)}

ICONS = [
    ("sword_ember", sword, {"blade": (238, 150, 90), "metal": (215, 170, 95), "grip": (90, 50, 40), "glow": (255, 110, 40)}),
    ("bow_storm", bow, {"wood": (70, 110, 170), "string": (220, 240, 255, 255), "grip": (40, 50, 80),
                        "gem": (140, 210, 255, 255), "glow": (80, 160, 255)}),
    ("spear_gale", spear, {"wood": (120, 90, 60, 255), "blade": (200, 235, 210), "metal": (190, 160, 90),
                           "ribbon": (120, 230, 150, 255), "glow": (90, 230, 140)}),
    ("helm_leather", helm, LEATHER),
    ("helm_iron", helm, IRON),
    ("armor_leather", armor, LEATHER),
    ("armor_moss", armor, MOSS),
    ("gloves_leather", gloves, LEATHER),
    ("boots_leather", boots, LEATHER),
    ("ring_copper", ring, {"metal": (200, 120, 70), "gem": (230, 200, 160)}),
    ("ring_ember", ring, {"metal": (220, 180, 90), "gem": (255, 90, 50), "glow": (255, 110, 40)}),
    ("neck_wolf", necklace, {"metal": (150, 120, 90), "gem": (240, 232, 210), "fang": True}),
    ("neck_aether", necklace, {"metal": (235, 200, 110), "gem": (150, 220, 255), "glow": (120, 200, 255)}),
    ("potion_hp", potion, {"liquid": (220, 50, 60, 255)}),
    ("potion_mp", potion, {"liquid": (60, 110, 230, 255)}),
    ("mat_wolf_pelt", pelt, {"main": (110, 116, 140)}),
    ("mat_boar_tusk", tusk, {"main": (240, 228, 195)}),
    ("mat_spore", spore, {"main": (190, 240, 120), "glow": (170, 255, 120)}),
    ("gold_pouch", pouch, {"main": (214, 160, 70), "rope": (120, 60, 40), "coin": (255, 210, 80), "glow": (255, 200, 80)}),
    ("loot_sack", sack, {"main": (140, 96, 64), "rope": (220, 190, 130), "tag": (240, 226, 190)}),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ims = []
    for name, fn, pal in ICONS:
        pal = {k: (v + (255,) if isinstance(v, tuple) and len(v) == 3 else v) for k, v in pal.items()}
        if "glow" in pal:
            pal["glow"] = pal["glow"][:3]
        im = fn(pal).resize((FINAL, FINAL), Image.LANCZOS)
        im.save(os.path.join(OUT, name + ".png"))
        ims.append(im)
    cols = 9
    sheet = Image.new("RGBA", (cols * (FINAL // 2 + 10) + 10, ((len(ims) + cols - 1) // cols) * (FINAL // 2 + 10) + 10),
                      (40, 46, 64, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im.resize((FINAL // 2, FINAL // 2)), (10 + (i % cols) * (FINAL // 2 + 10),
                                                                     10 + (i // cols) * (FINAL // 2 + 10)))
    sheet.save(os.path.join(REPO, "Assets", "Icons", "_sheet_items.png"))
    print("wrote", len(ims), "item icons")
