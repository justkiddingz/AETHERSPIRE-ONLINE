"""Stitch Assets/Blender/Gems/strip_<Type>.png into two labelled sheets (attack / defence) on a dark UI background.
Run: python -I gems_sheets.py   (system python with Pillow)"""
import os

from PIL import Image, ImageDraw, ImageFont

D = os.path.join(os.path.dirname(__file__), "..", "Gems")
ATTACK = [("Might", "Damage %"), ("Precision", "Crit rate"), ("Ruin", "Crit damage"), ("Swift", "Attack speed"), ("Pierce", "Armor pen")]
DEFENCE = [("Vitality", "HP %"), ("Bulwark", "DEF %"), ("Mirage", "Evasion %"), ("Aegis", "Ward %"), ("Resolve", "Crit resist"),
           ("Purity", "Status resist"), ("Wellspring", "MP regen")]
BG = (22, 28, 48)
LABEL_W = 230


def font(sz):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def sheet(rows, title, out):
    strips = [(n, e, Image.open(os.path.join(D, f"strip_{n}.png")).convert("RGBA")) for n, e in rows]
    w, h = strips[0][2].size
    top = 90
    im = Image.new("RGBA", (LABEL_W + w, top + h * len(strips)), BG + (255,))
    dr = ImageDraw.Draw(im)
    dr.text((20, 18), title, font=font(34), fill=(240, 200, 100))
    cw = w / 7 * (7 * 2.7) / (7 * 2.7 + 0.4)
    for t in range(7):
        cx = LABEL_W + w / 2 + (t - 3) * (w * 2.7 / (7 * 2.7 + 0.4))
        dr.text((cx - 16, 52), f"T{t + 1}", font=font(26), fill=(200, 215, 240))
    for i, (n, e, s) in enumerate(strips):
        y = top + i * h
        if i % 2:
            dr.rectangle([0, y, im.width, y + h], fill=(27, 34, 58))
        dr.text((18, y + h // 2 - 30), n, font=font(30), fill=(255, 255, 255))
        dr.text((18, y + h // 2 + 8), e, font=font(20), fill=(150, 170, 205))
        im.alpha_composite(s, (LABEL_W, y))
    im.convert("RGB").save(out)
    print("saved", out, im.size)


sheet(ATTACK, "ATTACK GEMS (weapon)  -  tier = floor", os.path.join(D, "sheet_attack.png"))
sheet(DEFENCE, "DEFENCE GEMS (armour)  -  tier = floor", os.path.join(D, "sheet_defence.png"))
