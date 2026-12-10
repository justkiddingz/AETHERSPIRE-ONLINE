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


def alt_mouse():
    """HOLD ALT = free the mouse cursor (user 2026-12-05): same badge as AUTO, just a big mouse pointer arrow in the middle
    (no key cap in the picture - the words HOLD ALT are written under the icon in game)."""
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    c = S / 2
    k = 1.25
    arrow = [(0, 0), (0, 218), (52, 170), (92, 252), (128, 236), (88, 156), (158, 156)]
    w = max(x for x, _ in arrow) * k
    h = max(y for _, y in arrow) * k
    ox, oy = c - w / 2 + 15, c - h / 2 - 3   # optical centre (bbox centre and centre of mass averaged)
    d.polygon([(ox + x * k, oy + y * k) for x, y in arrow], fill=col)
    return glowing(img, s)


def lock_target():
    """LOCK = lock-on (Caps Lock, user 2026-12-05): same badge as AUTO; a target reticle (ring, 4 ticks, centre dot) with the word LOCK
    written INSIDE the icon under it."""
    from PIL import ImageFont
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    cx, cy, r = S / 2, S / 2 - 44, 84
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=15)
    for ang in (0, 90, 180, 270):          # four ticks poking through the ring
        a = math.radians(ang)
        x0, y0 = cx + math.cos(a) * (r - 34), cy + math.sin(a) * (r - 34)
        x1, y1 = cx + math.cos(a) * (r + 30), cy + math.sin(a) * (r + 30)
        d.line([(x0, y0), (x1, y1)], fill=col, width=15)
    d.ellipse([cx - 19, cy - 19, cx + 19, cy + 19], fill=col)
    font = ImageFont.truetype("arialbd.ttf", 82)
    d.text((cx, S / 2 + 118), "LOCK", fill=col, font=font, anchor="mm")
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


def mount():
    """Mounts (user 2026-12-05): a horseshoe (open end down) with nail holes + a small gold riding star - not a horse picture."""
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    cx, cy, R, w = 256, 250, 112, 52
    d.arc((cx - R, cy - R, cx + R, cy + R), start=180 - 62, end=360 + 62 - 360 + 360, fill=col, width=w) if False else None
    d.arc((cx - R, cy - R, cx + R, cy + R), start=-242, end=62, fill=col, width=w)
    # heel ends (square calks)
    for sx in (-1, 1):
        x = cx + sx * (R - w / 2 + 2) * math.cos(math.radians(62))
        y = cy + (R - w / 2) * math.sin(math.radians(62)) + 6
        d.rounded_rectangle((x - 30, y - 6, x + 30, y + 44), radius=8, fill=col)
    # nail holes
    for a in (-200, -165, -130, -95, -60, -25, 20):
        x = cx + (R - w / 2 + 1) * math.cos(math.radians(a))
        y = cy + (R - w / 2 + 1) * math.sin(math.radians(a))
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(120, 100, 80, 255))
    # gold star in the opening
    pts = []
    for k in range(10):
        r = 40 if k % 2 == 0 else 17
        a = math.radians(-90 + k * 36)
        pts.append((cx + r * math.cos(a), cy + 28 + r * math.sin(a)))
    d.polygon(pts, fill=GOLD + (255,))
    return glowing(img, s)


def pets():
    """PETS (user 2026-12-10): the Peach Poling - a round jelly with a sprout, two shiny eyes and a little gold satchel (same glowing
    cream-on-navy badge as the other menu icons)."""
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    navy = (22, 32, 62, 255)
    cx, base = 246, 372
    # body: a squat dome (flat base, soft top)
    d.pieslice((cx - 138, base - 200, cx + 138, base + 40), start=180, end=360, fill=col)
    d.rounded_rectangle((cx - 138, base - 80, cx + 138, base + 2), radius=36, fill=col)
    d.ellipse((cx - 138, base - 76, cx + 138, base + 26), fill=col)
    # sprout
    d.line([(cx, base - 198), (cx + 4, base - 232)], fill=GOLD + (255,), width=12)
    d.ellipse((cx - 62, base - 262, cx + 2, base - 226), fill=GOLD + (255,))
    d.ellipse((cx + 2, base - 270, cx + 70, base - 232), fill=GOLD + (255,))
    # eyes + shine + smile + blush
    for ex in (-52, 52):
        d.ellipse((cx + ex - 20, base - 118, cx + ex + 20, base - 56), fill=navy)
        d.ellipse((cx + ex - 12, base - 108, cx + ex + 2, base - 92), fill=(255, 255, 255, 255))
        d.ellipse((cx + ex - 84 if ex < 0 else cx + ex + 44, base - 60, cx + ex - 44 if ex < 0 else cx + ex + 84, base - 32), fill=(255, 168, 160, 255))
    d.arc((cx - 20, base - 70, cx + 20, base - 36), start=20, end=160, fill=navy, width=7)
    # satchel on the right hip with a strap over the shoulder
    d.line([(cx + 96, base - 130), (cx + 134, base - 38)], fill=GOLD + (255,), width=14)
    d.rounded_rectangle((cx + 100, base - 52, cx + 190, base + 22), radius=16, fill=GOLD + (255,))
    d.rounded_rectangle((cx + 100, base - 52, cx + 190, base - 20), radius=14, fill=(255, 226, 150, 255))
    d.ellipse((cx + 138, base - 36, cx + 152, base - 22), fill=navy)
    return glowing(img, s)


def ride():
    """RIDE = mount key hint (user 2026-12-05): same badge as LOCK; a rider seated on a horse (side silhouette, gold saddle) with the word
    RIDE written INSIDE the icon under it."""
    from PIL import ImageFont
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sym = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(sym)
    col = CORE + (255,)
    dy = -52
    P = lambda pts: [(x, y + dy) for x, y in pts]
    # tail, legs, body, neck, head, ear
    d.polygon(P([(172, 214), (150, 232), (126, 280), (140, 284), (168, 246), (186, 232)]), fill=col)
    for x in (178, 204, 296, 322):
        d.rounded_rectangle((x - 9, 250 + dy, x + 9, 322 + dy), radius=7, fill=col)
    d.rounded_rectangle((160, 196 + dy, 346, 266 + dy), radius=34, fill=col)
    d.polygon(P([(306, 214), (336, 142), (372, 134), (360, 246), (318, 262)]), fill=col)
    d.polygon(P([(336, 144), (412, 178), (406, 206), (372, 204), (350, 178)]), fill=col)
    d.polygon(P([(342, 140), (350, 112), (362, 138)]), fill=col)
    d.ellipse((384 - 5, 182 + dy - 5, 384 + 5, 182 + dy + 5), fill=(16, 22, 40, 255))   # eye
    # saddle (gold) + rider (cream, a little darker than the horse so it reads)
    d.rounded_rectangle((208, 190 + dy, 284, 210 + dy), radius=9, fill=GOLD + (255,))
    rc = (205, 190, 165, 255)
    d.polygon(P([(236, 196), (226, 124), (262, 124), (270, 196)]), fill=rc)                 # torso
    d.ellipse((230, 76 + dy, 272, 118 + dy), fill=rc)                                       # head
    d.line(P([(262, 140), (296, 168), (318, 160)]), fill=rc, width=14)                      # arm to the reins
    d.line(P([(250, 196), (276, 236), (262, 282)]), fill=rc, width=18)                      # leg
    sym = sym.resize((int(S * 0.8), int(S * 0.8)), Image.LANCZOS)
    s.alpha_composite(sym, (int(S * 0.1) - 4, int(S * 0.1) + 44))
    d = ImageDraw.Draw(s)
    font = ImageFont.truetype("arialbd.ttf", 82)
    d.text((S / 2, S / 2 + 118), "RIDE", fill=col, font=font, anchor="mm")
    return glowing(img, s)


def shop():
    """Shop (user 2026-12-09): a market stall - striped awning (cream / gold) with a scalloped edge, counter below, a gold coin."""
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    gold = GOLD + (255,)
    dark = (205, 190, 165, 255)
    # roof ridge + awning (trapezoid, 5 stripes)
    top_y, bot_y = 136, 236
    xl_t, xr_t, xl_b, xr_b = 186, 326, 120, 392
    d.rounded_rectangle((176, 118, 336, 142), radius=10, fill=gold)
    n = 5
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        poly = [(xl_t + (xr_t - xl_t) * t0, top_y), (xl_t + (xr_t - xl_t) * t1, top_y),
                (xl_b + (xr_b - xl_b) * t1, bot_y), (xl_b + (xr_b - xl_b) * t0, bot_y)]
        d.polygon(poly, fill=col if k % 2 == 0 else gold)
        # scallop under each stripe
        cx, w = xl_b + (xr_b - xl_b) * (t0 + t1) / 2, (xr_b - xl_b) / n
        d.pieslice((cx - w / 2, bot_y - w / 2, cx + w / 2, bot_y + w / 2), start=0, end=180, fill=col if k % 2 == 0 else gold)
    # posts
    for x in (150, 362):
        d.rounded_rectangle((x - 11, 250, x + 11, 386), radius=6, fill=dark)
    # counter
    d.rounded_rectangle((128, 318, 384, 392), radius=16, fill=col)
    d.rectangle((128, 318, 384, 336), fill=dark)
    # gold coin on the counter front
    d.ellipse((222, 336 - 4, 290, 404 - 4), fill=gold)
    d.ellipse((238, 352 - 4, 274, 388 - 4), outline=(120, 90, 50, 255), width=7)
    return glowing(img, s)


def merchant():
    """Merchant (NPC shop window, user 2026-12-10): a coin pouch - cloth body, gold tie with ruffle, a gold coin on the front and
    two coins spilling out. (menu_shop = the Robux market stall, a different thing.)"""
    img = badge()
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    col = CORE + (255,)
    gold = GOLD + (255,)
    dark = (205, 190, 165, 255)
    line = (120, 100, 80, 255)
    coin_dark = (120, 90, 50, 255)
    # spilled coins on the ground (behind the pouch, right side)
    d.ellipse((318, 340, 410, 380), fill=gold)
    d.ellipse((332, 322, 424, 362), fill=gold)
    d.ellipse((344, 332, 398, 352), outline=coin_dark, width=5)
    # ruffle above the tie (two cloth lobes)
    d.polygon([(214, 206), (170, 132), (214, 150), (256, 112), (298, 150), (342, 132), (298, 206)], fill=col)
    d.polygon([(214, 206), (256, 150), (298, 206)], fill=dark)
    # pouch body (round) + darker lower shade
    d.ellipse((136, 204, 376, 424), fill=col)
    d.pieslice((136, 204, 376, 424), start=20, end=160, fill=dark)
    d.ellipse((136, 204, 376, 424), outline=line, width=6)
    # neck narrowing + gold tie band with knot ends
    d.rounded_rectangle((206, 196, 306, 228), radius=14, fill=gold)
    d.line([(256, 222), (226, 262)], fill=gold, width=12)
    d.line([(256, 222), (290, 262)], fill=gold, width=12)
    d.ellipse((216, 256, 240, 280), fill=gold)
    d.ellipse((276, 256, 304, 284), fill=gold)
    # big gold coin on the pouch front
    d.ellipse((206, 280, 306, 380), fill=gold)
    d.ellipse((222, 296, 290, 364), outline=coin_dark, width=9)
    d.rounded_rectangle((248, 314, 264, 348), radius=6, fill=coin_dark)
    return glowing(img, s)


ICONS = {"menu_pets": pets, "menu_merchant": merchant, "menu_shop": shop, "menu_ride": ride, "menu_mount": mount, "menu_passive": passive, "menu_wardrobe": wardrobe, "menu_bag": bag, "menu_more": more, "menu_close": close, "menu_settings": settings, "menu_logout": logout, "menu_auto": auto, "menu_alt": alt_mouse, "menu_lock": lock_target}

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
