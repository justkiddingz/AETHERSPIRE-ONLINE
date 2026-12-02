"""Angular HUD bars (user 2026-12-02: HP / MP / EXP "angular like a sleek sci-fi MMO HUD", our own design).
Slanted parallelogram bars, 9-slice images (the slanted ends stay fixed, the middle stretches):
  hud_bar_back.png  dark glassy back + thin light rim, slanted ends     SliceCenter (64, 0, 192, 64)
  hud_bar_fill.png  white fill (tinted in Roblox by ImageColor3) with a bright top band + darker bottom edge
Both 256x64, slant = 60 px over the 64 px height (about 45 deg).
    python tools/icons/hud_bars.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Icons", "UI")
W, H, SL, K = 256, 64, 60, 4


def para(w, h, sl, inset=0):
    i = inset
    return [(sl + i * 1.6, i), (w - i * 0.4, i), (w - sl - i * 1.6, h - i), (i * 0.4, h - i)]


def make_back():
    img = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(x * K, y * K) for x, y in para(W, H, SL)], fill=(200, 225, 255, 210))       # rim
    d.polygon([(x * K, y * K) for x, y in para(W, H, SL, 4)], fill=(10, 16, 30, 235))       # dark inside
    d.polygon([(x * K, y * K) for x, y in [(SL - 2, 4), (W - 6, 4), (W - 8, 12), (SL - 8, 12)]], fill=(60, 80, 120, 60))
    return img.resize((W, H), Image.LANCZOS)


def make_fill():
    img = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    m = Image.new("L", (W * K, H * K), 0)
    ImageDraw.Draw(m).polygon([(x * K, y * K) for x, y in para(W, H, SL, 6)], fill=255)
    grad = Image.new("RGBA", (W * K, H * K))
    gd = ImageDraw.Draw(grad)
    for y in range(H * K):
        t = y / (H * K)
        v = 255 if t < 0.32 else int(225 - (t - 0.32) * 120)
        gd.line([(0, y), (W * K, y)], fill=(v, v, v, 255))
    img.paste(grad, (0, 0), m)
    hl = Image.new("L", (W * K, H * K), 0)
    ImageDraw.Draw(hl).polygon([(x * K, y * K) for x, y in [(SL + 4, 8), (W - 4, 8), (W - 6, 14), (SL, 14)]], fill=120)
    img.paste(Image.new("RGBA", (W * K, H * K), (255, 255, 255, 255)), (0, 0), hl)
    return img.resize((W, H), Image.LANCZOS)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    b, f = make_back(), make_fill()
    b.save(os.path.join(OUT, "hud_bar_back.png"))
    f.save(os.path.join(OUT, "hud_bar_fill.png"))
    prev = Image.new("RGBA", (300, 120), (40, 60, 40, 255))
    for i, col in enumerate([(210, 55, 55), (60, 110, 230), (232, 190, 60)]):
        bb = b.resize((240, 30))
        prev.alpha_composite(bb, (20, 10 + i * 36))
        ff = f.resize((240, 30)).crop((0, 0, int(240 * (0.85 - i * 0.25)), 30))
        tint = Image.new("RGBA", ff.size, col + (255,))
        tint.putalpha(ff.split()[3])
        tint = Image.composite(Image.blend(tint, ff, 0.0), tint, ff.split()[3])
        from PIL import ImageChops
        t2 = ImageChops.multiply(ff.convert("RGB"), Image.new("RGB", ff.size, col)).convert("RGBA"); t2.putalpha(ff.split()[3])
        prev.alpha_composite(t2, (20, 10 + i * 36))
    prev.save(os.path.join(OUT, "_preview_hud_bars.png"))
    print("ok")
