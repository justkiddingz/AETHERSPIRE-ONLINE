"""Mouse cursor = a white gloved pointing hand (user 2026-12-02: "a white glove like classic MMOs"). Our own drawing:
white cartoon glove, index finger pointing up-left, other fingers curled, thumb tucked, a cuff with a seam.
  cursor_glove_normal : the glove
  cursor_glove_hover  : finger slightly pressed forward + a small gold sparkle at the fingertip (over clickables)
Roblox draws UserInputService.MouseIcon CENTRED on the mouse -> the FINGERTIP is at the image centre (32, 32) of
the 64x64 image; the hand fills the lower-right quarter. Drawn at 8x and downscaled.
Output: Assets/Icons/Cursor/cursor_glove_*.png
    python tools/icons/cursor_glove.py
"""
import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Icons", "Cursor")
K = 8
S = 64 * K
TIP = (S / 2, S / 2)
INK = (28, 26, 34)
WHITE = (252, 252, 255)
SHADE = (196, 202, 220)


def xf(x, y, ang, push):
    """local glove space (px at 64 scale, tip at 0,0, finger pointing -y) -> image space"""
    y -= push
    x, y = x * 0.98, y * 0.98
    a = math.radians(ang)
    return (TIP[0] + (x * math.cos(a) - y * math.sin(a)) * K, TIP[1] + (x * math.sin(a) + y * math.cos(a)) * K)


def shape_mask(ang, push, shapes):
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    for kind, args in shapes:
        if kind == "rr":   # rounded rect: x0, y0, x1, y1, r  (drawn as a polygon of its outline)
            x0, y0, x1, y1, r = args
            pts = []
            for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
                for k in range(0, 91, 10):
                    a = math.radians(a0 + k)
                    pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            d.polygon([xf(x, y, ang, push) for x, y in pts], fill=255)
        elif kind == "circle":
            cx, cy, r = args
            pts = [(cx + r * math.cos(math.radians(k)), cy + r * math.sin(math.radians(k))) for k in range(0, 360, 10)]
            d.polygon([xf(x, y, ang, push) for x, y in pts], fill=255)
    return m


def glove(hover):
    ang = -22
    push = 0.8 if hover else 0.0
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    parts = {
        "cuff": [("rr", (-6.5, 23.5, 13.5, 30, 2.2))],
        "palm": [("rr", (-5, 10.5, 13, 25, 4.5))],
        "curl": [("rr", (2.5, 11.5, 14.5, 15.5, 2)), ("rr", (3, 15.2, 14.8, 19.2, 2)), ("rr", (3.5, 18.9, 14.5, 22.6, 1.9))],
        "thumb": [("rr", (-9.5, 14.5, -0.5, 21, 3.2))],
        "index": [("rr", (-3.8, 0, 3.8, 16, 3.8))],
    }
    masks = {k: shape_mask(ang, push, v) for k, v in parts.items()}
    whole = Image.new("L", (S, S), 0)
    for m in masks.values():
        whole = ImageChops.lighter(whole, m)
    # drop shadow
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.putalpha(ImageChops.offset(whole, int(1.5 * K), int(2.2 * K)).filter(ImageFilter.GaussianBlur(1.6 * K)).point(lambda v: v * 150 // 255))
    img.alpha_composite(sh)
    if hover:
        halo = Image.new("RGBA", (S, S), (255, 214, 120, 0))
        halo.putalpha(whole.filter(ImageFilter.MaxFilter(int(2 * K) | 1)).filter(ImageFilter.GaussianBlur(1.8 * K)).point(lambda v: v * 120 // 255))
        img.alpha_composite(halo)
    # each part: thick ink outline then white fill with a soft bottom-right shade (painted back to front)
    for key in ("cuff", "palm", "curl", "thumb", "index"):
        m = masks[key]
        ol = m.filter(ImageFilter.MaxFilter(int(1.6 * K) | 1))
        img.paste(Image.new("RGBA", (S, S), INK + (255,)), (0, 0), ol)
        img.paste(Image.new("RGBA", (S, S), (WHITE if key != "cuff" else (236, 238, 246)) + (255,)), (0, 0), m)
        shade = ImageChops.multiply(ImageChops.subtract(m, ImageChops.offset(m, -int(1.4 * K), -int(1.6 * K))), m)
        sl = Image.new("RGBA", (S, S), SHADE + (0,))
        sl.putalpha(shade.filter(ImageFilter.GaussianBlur(0.8 * K)).point(lambda v: v * 120 // 255))
        img.alpha_composite(sl)
    # cuff seam + knuckle stitches
    d = ImageDraw.Draw(img)
    d.line([xf(-5, 26.6, ang, push), xf(12, 26.6, ang, push)], fill=(150, 156, 175, 255), width=int(0.9 * K))
    for y in (8.5,):
        d.line([xf(-1.6, y, ang, push), xf(1.6, y, ang, push)], fill=(170, 176, 195, 255), width=int(0.7 * K))
    if hover:  # gold sparkle at the fingertip
        cx, cy = xf(0, -0.5, ang, push)
        for a, L in ((0, 4.6), (90, 4.6), (45, 2.6), (135, 2.6)):
            r = math.radians(a)
            d.line([(cx - L * K * math.cos(r), cy - L * K * math.sin(r)), (cx + L * K * math.cos(r), cy + L * K * math.sin(r))],
                   fill=(255, 222, 130, 230), width=int(0.9 * K))
    return img.resize((64, 64), Image.LANCZOS)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    n, h = glove(False), glove(True)
    n.save(os.path.join(OUT, "cursor_glove_normal.png"))
    h.save(os.path.join(OUT, "cursor_glove_hover.png"))
    sheet = Image.new("RGBA", (420, 150), (60, 90, 50, 255))
    ImageDraw.Draw(sheet).rectangle((210, 0, 420, 150), fill=(20, 26, 46, 255))
    for i, im in enumerate((n, h, n, h)):
        sheet.alpha_composite(im.resize((128, 128), Image.NEAREST) if i < 2 else im, (10 + i * 105, 10))
    sheet.save(os.path.join(OUT, "_sheet_glove.png"))
    print("ok")
