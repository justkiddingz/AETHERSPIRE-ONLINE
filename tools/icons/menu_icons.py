"""Top-right menu button icons (round badges, transparent background) - drawn in code like the skill icons.

    python tools/icons/menu_icons.py      -> Assets/Icons/menu_*.png (256x256) + Assets/Icons/_sheet_menu.png
Add a new menu entry: write a draw function (symbol on the badge) and put it in ICONS.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skill_icons import OUT, Image, ImageDraw, ImageFilter  # noqa: E402

S = 512
FINAL = 256
GOLD = (230, 190, 110)
CORE = (255, 244, 220)
GLOW = (120, 190, 255)


def badge():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c, r = S / 2, S / 2 - 16
    # soft outer glow
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((c - r, c - r, c + r, c + r), fill=GLOW + (120,))
    img = Image.alpha_composite(img, g.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.ellipse((c - r + 10, c - r + 10, c + r - 10, c + r - 10), fill=(16, 22, 40, 255))
    # inner radial shading
    for k in range(40):
        rr = (r - 24) * (1 - k / 40)
        col = (int(20 + 30 * k / 40), int(30 + 40 * k / 40), int(60 + 60 * k / 40), 255)
        d.ellipse((c - rr, c - rr * 0.95 - 8, c + rr, c + rr * 0.95 - 8), fill=col)
    d.ellipse((c - r + 10, c - r + 10, c + r - 10, c + r - 10), outline=GOLD + (255,), width=14)
    d.ellipse((c - r + 26, c - r + 26, c + r - 26, c + r - 26), outline=(255, 230, 170, 120), width=4)
    return img


def glowing(img, layer, blur=10):
    img = Image.alpha_composite(img, layer.filter(ImageFilter.GaussianBlur(blur)))
    return Image.alpha_composite(img, layer)


def more():
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    for x in (166, 256, 346):
        d.ellipse((x - 34, 222, x + 34, 290), fill=CORE + (255,))
    return glowing(img, s)


def close():
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.line([(176, 176), (336, 336)], fill=CORE + (255,), width=40)
    d.line([(336, 176), (176, 336)], fill=CORE + (255,), width=40)
    return glowing(img, s)


def settings():
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    c = S / 2
    teeth = 8
    pts = []
    for i in range(teeth * 4):
        a = i / (teeth * 4) * math.tau
        r = 150 if (i % 4) in (1, 2) else 118
        pts.append((c + math.cos(a) * r, c + math.sin(a) * r))
    d.polygon(pts, fill=CORE + (255,))
    d.ellipse((c - 56, c - 56, c + 56, c + 56), fill=(30, 44, 80, 255))
    d.ellipse((c - 56, c - 56, c + 56, c + 56), outline=GOLD + (255,), width=10)
    return glowing(img, s)


def logout():
    """Door frame + arrow pointing out of it."""
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    # door frame (open on the right side, where the arrow leaves)
    d.line([(300, 150), (170, 150), (170, 362), (300, 362)], fill=col, width=34, joint="curve")
    d.ellipse((153, 133, 187, 167), fill=col)
    d.ellipse((153, 345, 187, 379), fill=col)
    # arrow
    d.line([(225, 256), (330, 256)], fill=col, width=36)
    d.polygon([(312, 196), (372, 256), (312, 316)], fill=col)
    return glowing(img, s)


def auto():
    """Auto hunt (user 2026-12-02): two clean crossed swords in the middle, and a thin looping arrow running just
    inside the gold rim - the arrow never crosses the blades (v1 did, the user said the meaning got muddled)."""
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    c = S / 2
    # loop arrow along the rim (outside the swords' reach)
    r = 176
    d.arc((c - r, c - r, c + r, c + r), start=200, end=500, fill=col, width=16)
    a = math.radians(500 - 360)
    tip = (c + math.cos(a) * r, c + math.sin(a) * r)
    tang = (-math.sin(a), math.cos(a))
    nrm = (math.cos(a), math.sin(a))
    L, W = 46, 30
    d.polygon([(tip[0] + tang[0] * L, tip[1] + tang[1] * L), (tip[0] + nrm[0] * W, tip[1] + nrm[1] * W),
               (tip[0] - nrm[0] * W, tip[1] - nrm[1] * W)], fill=col)
    # crossed swords, kept inside r ~ 120
    for sx in (-1, 1):
        hx, hy = c - sx * 92, c + 92          # pommel end
        tx, ty = c + sx * 96, c - 96          # blade tip
        ux, uy = (tx - hx), (ty - hy)
        ln = math.hypot(ux, uy)
        ux, uy = ux / ln, uy / ln
        px, py = -uy, ux
        g = 52                                # guard position along the sword
        gx, gy = hx + ux * g, hy + uy * g
        # blade: tapered quad with a point
        bw = 15
        d.polygon([(gx + px * bw, gy + py * bw), (tx - ux * 26 + px * bw * 0.8, ty - uy * 26 + py * bw * 0.8), (tx, ty),
                   (tx - ux * 26 - px * bw * 0.8, ty - uy * 26 - py * bw * 0.8), (gx - px * bw, gy - py * bw)], fill=col)
        # grip, guard, pommel (gold)
        d.line([(hx, hy), (gx, gy)], fill=GOLD + (255,), width=16)
        d.line([(gx + px * 34, gy + py * 34), (gx - px * 34, gy - py * 34)], fill=GOLD + (255,), width=16)
        d.ellipse((hx - 14, hy - 14, hx + 14, hy + 14), fill=GOLD + (255,))
    return glowing(img, s)


def bag():
    """Inventory (user 2026-12-02): a leather satchel - body, top handle, front flap with a gold buckle."""
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    # handle (arc above the body)
    d.arc((176, 136, 336, 236), start=180, end=360, fill=col, width=22)
    # body
    d.rounded_rectangle((146, 186, 366, 378), radius=46, fill=col)
    # flap (darker, a little lower) + its outline
    d.rounded_rectangle((146, 186, 366, 286), radius=46, fill=(205, 190, 165, 255))
    d.rectangle((146, 240, 366, 286), fill=(205, 190, 165, 255))
    d.line([(150, 288), (362, 288)], fill=(120, 100, 80, 255), width=8)
    # gold buckle on the flap edge
    d.rounded_rectangle((226, 262, 286, 318), radius=10, fill=GOLD + (255,))
    d.rounded_rectangle((242, 276, 270, 304), radius=6, fill=(120, 90, 50, 255))
    return glowing(img, s)


def wardrobe():
    """Skins / wardrobe (user 2026-12-02): a coat on a hanger - hook, hanger bar, jacket with lapels + gold buttons."""
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    # hook + hanger triangle
    d.arc((232, 104, 280, 152), start=180, end=450, fill=GOLD + (255,), width=12)
    d.line([(256, 152), (256, 170)], fill=GOLD + (255,), width=12)
    d.line([(256, 170), (140, 226)], fill=GOLD + (255,), width=14)
    d.line([(256, 170), (372, 226)], fill=GOLD + (255,), width=14)
    # coat: shoulders, body, sleeves
    d.polygon([(150, 222), (362, 222), (392, 300), (360, 312), (350, 270), (350, 392), (162, 392), (162, 270),
               (152, 312), (120, 300)], fill=col)
    # lapels (darker V) + gold buttons
    sh = (205, 190, 165, 255)
    d.polygon([(214, 222), (256, 300), (298, 222), (278, 222), (256, 262), (234, 222)], fill=sh)
    d.line([(256, 300), (256, 392)], fill=(120, 100, 80, 255), width=6)
    for y in (322, 356):
        d.ellipse((268, y - 9, 286, y + 9), fill=GOLD + (255,))
    return glowing(img, s)


def passive():
    """Passive tree (user 2026-12-02): a small constellation - centre node, 5 branches with nodes, one gold notable."""
    import math as _m
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    cx, cy = 256, 262
    pts = []
    for k in range(5):
        a = _m.radians(-90 + k * 72)
        p1 = (cx + 70 * _m.cos(a), cy + 70 * _m.sin(a))
        p2 = (cx + 140 * _m.cos(a + 0.25), cy + 140 * _m.sin(a + 0.25))
        d.line([(cx, cy), p1], fill=col, width=12)
        d.line([p1, p2], fill=col, width=10)
        pts += [(p1, 20, col), (p2, 16, col)]
    for (x, y), r, c in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    gx, gy = pts[1][0]
    d.ellipse((gx - 30, gy - 30, gx + 30, gy + 30), fill=GOLD + (255,))
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=GOLD + (255,))
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(120, 90, 50, 255))
    return glowing(img, s)


ICONS = {"menu_passive": passive, "menu_wardrobe": wardrobe, "menu_bag": bag, "menu_more": more, "menu_close": close, "menu_settings": settings, "menu_logout": logout, "menu_auto": auto}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ims = []
    for name, fn in ICONS.items():
        im = fn().resize((FINAL, FINAL), Image.LANCZOS)
        im.save(os.path.join(OUT, name + ".png"))
        ims.append(im)
        print("wrote", name)
    sheet = Image.new("RGBA", (len(ims) * (FINAL + 20) + 20, FINAL + 40), (60, 66, 80, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, (20 + i * (FINAL + 20), 20))
    sheet.save(os.path.join(OUT, "_sheet_menu.png"))
