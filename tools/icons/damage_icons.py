"""Small icons drawn in front of floating damage numbers (user 2026-12-02: elements + crit, Ragnarok-like readability).
  dmg_phys (sword edge), dmg_fire (flame), dmg_thunder (bolt), dmg_wind (swirl), dmg_frost (snowflake), dmg_crit (burst)
Each: 128x128 RGBA, coloured shape + dark outline (readable over grass / snow / effects). Output: Assets/Icons/Damage/
    python tools/icons/damage_icons.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Icons", "Damage")
S = 512
OUTLINE = (18, 16, 22, 255)


def _mix(c, t, k):
    return tuple(int(c[i] + (t[i] - c[i]) * k) for i in range(3))


def _shift(mask, dx, dy):
    m = Image.new("L", (S, S), 0)
    m.paste(mask, (dx, dy))
    return m


def _sub(a, b):
    from PIL import ImageChops
    return ImageChops.subtract(a, b)


def _mul(a, b):
    from PIL import ImageChops
    return ImageChops.multiply(a, b)


def finish(shape: Image.Image, col, small=False):
    """shape = white mask -> a shaded 'gem / enamel' icon with depth (user 2026-12-02: not flat single colours):
    outer glow in the element colour, dark outline, vertical gradient fill (light top -> deep bottom), bevel (bright
    top-left rim, dark bottom-right rim), an inner core glow and a glossy highlight on the upper part."""
    a = shape.split()[3]
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if not small:
        glow = a.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(22))
        g = Image.new("RGBA", (S, S), col + (0,))
        g.putalpha(glow.point(lambda v: int(v * 0.75)))
        out.alpha_composite(g)
        ol = a.filter(ImageFilter.MaxFilter(37))
        out.paste(Image.new("RGBA", (S, S), OUTLINE), (0, 0), ol)
    # gradient fill
    top, bot = _mix(col, (255, 255, 255), 0.22), _mix(col, (0, 0, 0), 0.42)
    grad = Image.new("RGBA", (S, S))
    gd = ImageDraw.Draw(grad)
    for y in range(S):
        k = y / (S - 1)
        gd.line([(0, y), (S, y)], fill=_mix(top, bot, k) + (255,))
    out.paste(grad, (0, 0), a)
    # inner core glow (brighter centre)
    core = a.filter(ImageFilter.MinFilter(51)).filter(ImageFilter.GaussianBlur(28))
    cc = Image.new("RGBA", (S, S), _mix(col, (255, 255, 255), 0.35) + (0,))
    cc.putalpha(_mul(core, a).point(lambda v: int(v * 0.45)))
    out.alpha_composite(cc)
    # bevel: dark rim bottom-right, bright rim top-left
    dark = _sub(a, _shift(a, -14, -14)).filter(ImageFilter.GaussianBlur(4))
    dd = Image.new("RGBA", (S, S), _mix(col, (0, 0, 0), 0.7) + (0,))
    dd.putalpha(_mul(dark, a).point(lambda v: int(v * 0.85)))
    out.alpha_composite(dd)
    lite = _sub(a, _shift(a, 12, 12)).filter(ImageFilter.GaussianBlur(3))
    ll = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    ll.putalpha(_mul(lite, a).point(lambda v: int(v * 0.8)))
    out.alpha_composite(ll)
    # glossy highlight on the upper part
    gloss = Image.new("L", (S, S), 0)
    ImageDraw.Draw(gloss).ellipse((S * 0.15, S * -0.05, S * 0.85, S * 0.36), fill=75)
    gloss = _mul(gloss.filter(ImageFilter.GaussianBlur(10)), a.filter(ImageFilter.MinFilter(21)))
    gl = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    gl.putalpha(gloss)
    out.alpha_composite(gl)
    return out.resize((128, 128), Image.LANCZOS)


def blank():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def fire():
    im, d = blank()
    # teardrop pointing up: round base + a tall tip leaning a little, plus two side tongues
    d.ellipse((126, 220, 386, 470), fill="white")
    d.polygon([(132, 330), (270, 30), (380, 330)], fill="white")
    d.polygon([(140, 360), (110, 170), (220, 300)], fill="white")
    d.polygon([(372, 360), (405, 200), (300, 300)], fill="white")
    # inner hollow makes it read as fire, not a blob
    inner = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    di = ImageDraw.Draw(inner)
    di.ellipse((206, 330, 306, 430), fill="white")
    di.polygon([(208, 380), (262, 230), (304, 380)], fill="white")
    out = finish(im, (255, 90, 20))
    core = finish(inner, (255, 248, 190), small=True)
    out.alpha_composite(core)
    return out


def thunder():
    im, d = blank()
    d.polygon([(300, 40), (130, 290), (240, 290), (190, 470), (380, 200), (270, 200), (330, 40)], fill="white")
    return finish(im, (255, 214, 30))


def wind():
    im, d = blank()
    for y, w, r in ((170, 300, 60), (280, 360, 70), (380, 240, 50)):
        d.rounded_rectangle((90, y - 22, 90 + w, y + 22), radius=22, fill="white")
        cx = 90 + w
        d.arc((cx - r, y - 2 * r + 22, cx + r, y + 22), start=90, end=330, fill="white", width=44)
    return finish(im, (60, 225, 160))


def frost():
    im, d = blank()
    for k in range(3):
        a = math.radians(90 + k * 60)
        dx, dy = 200 * math.cos(a), 200 * math.sin(a)
        d.line([(256 - dx, 256 - dy), (256 + dx, 256 + dy)], fill="white", width=46)
        for sgn in (1, -1):
            for f in (0.55,):
                bx, by = 256 + sgn * dx * f, 256 + sgn * dy * f
                for side in (1, -1):
                    b = a + side * math.radians(50) + (math.pi if sgn < 0 else 0)
                    d.line([(bx, by), (bx + 80 * math.cos(b), by + 80 * math.sin(b))], fill="white", width=34)
    d.ellipse((216, 216, 296, 296), fill="white")
    return finish(im, (90, 190, 255))


def phys():
    im, d = blank()
    d.polygon([(380, 60), (450, 60), (450, 130), (210, 370), (140, 300)], fill="white")    # blade
    d.polygon([(110, 270), (240, 400), (200, 440), (70, 310)], fill="white")                # guard
    d.rounded_rectangle((60, 380, 140, 460), radius=20, fill="white")                       # pommel / grip
    return finish(im, (215, 215, 225))


def crit():
    im, d = blank()
    pts = []
    for k in range(16):
        r = 240 if k % 2 == 0 else 110
        a = math.radians(k * 22.5 - 90)
        pts.append((256 + r * math.cos(a), 256 + r * math.sin(a)))
    d.polygon(pts, fill="white")
    return finish(im, (255, 150, 20))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    sheet = Image.new("RGBA", (6 * 140 + 20, 160), (70, 110, 70, 255))
    for i, (name, fn) in enumerate((("dmg_phys", phys), ("dmg_fire", fire), ("dmg_thunder", thunder), ("dmg_wind", wind),
                                    ("dmg_frost", frost), ("dmg_crit", crit))):
        im = fn()
        im.save(os.path.join(OUT, name + ".png"))
        sheet.alpha_composite(im, (20 + i * 140, 16))
        print("wrote", name)
    sheet.save(os.path.join(OUT, "_sheet_damage.png"))
