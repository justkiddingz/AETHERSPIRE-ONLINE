"""
Robux shop icons (Assets/Blender/scripts/robux_shop_icons.py SHOP_MODE "icons" -> Assets/Icons/Shop/):
crop to the object, ~6% padding, 128 px -> Assets/Icons/Shop/game/. Shop ITEMS (bag / vault) get a soft white starlight
glow + 4-point sparkles BEHIND the object (user 2026-12-09: "พื้นหลังแต่ละ items ให้มีแสงขาวๆ ... เหมือนเป็นแสงของดวงดาว");
the top-bar button (shop_button) stays plain. Compare sheet at 96 / 48 / 32 / 24 px on dark UI, grass, bright
-> docs/asset_art/robux_shop_icons_compare.png
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SRC = os.path.join(REPO, "Assets", "Icons", "Shop")
GAME = os.path.join(SRC, "game")
os.makedirs(GAME, exist_ok=True)
KEYS = ["bag_expand", "vault_expand", "shop_button"]
GLOW = {"bag_expand", "vault_expand"}


def crop(im, pad=1.12):
    a = im.split()[3].point(lambda v: 255 if v > 90 else 0)
    box = a.getbbox() or (0, 0, im.width, im.height)
    w, h = box[2] - box[0], box[3] - box[1]
    side = int(max(w, h) * pad)
    cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
    out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    out.paste(im, (side // 2 - cx, side // 2 - cy), im)
    return out


def sparkle(d, cx, cy, r, alpha):
    """4-point star: two thin diamonds + a small round core"""
    w = r * 0.22
    col = (255, 255, 255, alpha)
    d.polygon([(cx, cy - r), (cx + w, cy), (cx, cy + r), (cx - w, cy)], fill=col)
    d.polygon([(cx - r, cy), (cx, cy - w), (cx + r, cy), (cx, cy + w)], fill=col)
    d.ellipse([cx - w * 1.1, cy - w * 1.1, cx + w * 1.1, cy + w * 1.1], fill=col)


def starlight(size):
    S = size * 4  # draw big, scale down = smooth edges
    bg = Image.new("RGBA", (S, S), (255, 255, 255, 0))  # transparent WHITE: a black base would turn the glow grey
    # soft radial glow: white centre fading out (slightly cool tint at the edge)
    glow = Image.new("L", (S, S), 0)
    gd = ImageDraw.Draw(glow)
    steps = 60
    for i in range(steps):
        t = i / steps
        r = S * 0.5 * (1 - t)
        gd.ellipse([S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r], fill=int(235 * (t ** 1.15)))
    glow = glow.filter(ImageFilter.GaussianBlur(S * 0.03))
    bg.paste(Image.new("RGBA", (S, S), (255, 255, 255, 255)), (0, 0), glow)
    # sparkles round the edge (fixed layout = same on both icons)
    d = ImageDraw.Draw(bg)
    for fx, fy, fr, al in ((0.14, 0.2, 0.085, 235), (0.86, 0.14, 0.06, 220), (0.9, 0.62, 0.05, 200), (0.1, 0.72, 0.045, 190),
                           (0.5, 0.06, 0.035, 180), (0.3, 0.92, 0.03, 160), (0.74, 0.9, 0.035, 170)):
        sparkle(d, fx * S, fy * S, fr * S, al)
    return bg.resize((size, size), Image.LANCZOS)


icons = {}
for k in KEYS:
    obj = crop(Image.open(os.path.join(SRC, k + ".png")).convert("RGBA"), 1.12 if k not in GLOW else 1.3)
    obj = obj.resize((128, 128), Image.LANCZOS)
    if k in GLOW:
        out = starlight(128)
        out.alpha_composite(obj)
    else:
        out = obj
    icons[k] = out
    out.save(os.path.join(GAME, k + ".png"))

BGS = [(19, 27, 54), (70, 110, 50), (225, 225, 215)]
SIZES = [96, 48, 32, 24]
cell = 110
sheet = Image.new("RGB", (len(BGS) * len(SIZES) * cell, len(KEYS) * cell), (30, 30, 30))
for r, k in enumerate(KEYS):
    for b, bg in enumerate(BGS):
        for s_, sz in enumerate(SIZES):
            x0 = (b * len(SIZES) + s_) * cell
            ImageDraw.Draw(sheet).rectangle([x0, r * cell, x0 + cell - 1, r * cell + cell - 1], fill=bg)
            im = icons[k].resize((sz, sz), Image.LANCZOS)
            sheet.paste(im, (x0 + (cell - sz) // 2, r * cell + (cell - sz) // 2), im)
sheet.save(os.path.join(REPO, "docs", "asset_art", "robux_shop_icons_compare.png"))
print("ok")

# --- sway sprite sheets (user 2026-12-09: "เปลี่ยนจาก 2D เป็น 3D ลอยขึ้นลงช้าๆ") ------------------------------------
# robux_shop_icons.py SHOP_MODE "sway" renders 16 frames per item (gentle +-16 deg yaw). One crop box for all 16 frames
# (no jitter), 128 px cells in a 4x4 sheet -> game/<key>_sway.png (512x512); the starlight is a separate still image
# game/starlight.png drawn BEHIND the moving item (RobuxShopClient plays the frames + a slow float).
SWAY = os.path.join(SRC, "sway")
if os.path.isdir(SWAY):
    starlight(128).save(os.path.join(GAME, "starlight.png"))
    for k in ("bag_expand", "vault_expand"):
        frames = [Image.open(os.path.join(SWAY, "%s_%02d.png" % (k, f))).convert("RGBA") for f in range(16)]
        box = None
        for fr in frames:
            b = fr.split()[3].point(lambda v: 255 if v > 90 else 0).getbbox()
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        side = int(max(box[2] - box[0], box[3] - box[1]) * 1.3)
        cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
        sheet = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        for f, fr in enumerate(frames):
            c = Image.new("RGBA", (side, side), (0, 0, 0, 0))
            c.paste(fr, (side // 2 - cx, side // 2 - cy), fr)
            sheet.alpha_composite(c.resize((128, 128), Image.LANCZOS), ((f % 4) * 128, (f // 4) * 128))
        sheet.save(os.path.join(GAME, k + "_sway.png"))
    print("sway sheets ok")

# --- shop VFX pieces (user 2026-12-09: "แสงเอฟเฟคให้เป็น VFX ในเกมแทน ให้มันเด่นๆ") ------------------------------------
# the game animates these behind the floating item (RobuxShopClient): fx_glow pulses, fx_rays turns slowly,
# fx_sparkle twinkles at several spots and rises as small motes. White on transparent WHITE (tinted in game).
def fx_glow(size=256):
    S = size
    im = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    g = Image.new("L", (S, S), 0)
    gd = ImageDraw.Draw(g)
    for i in range(80):
        t = i / 80
        r = S * 0.5 * (1 - t)
        gd.ellipse([S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r], fill=int(255 * (t ** 1.6)))
    im.paste(Image.new("RGBA", (S, S), (255, 255, 255, 255)), (0, 0), g.filter(ImageFilter.GaussianBlur(S * 0.02)))
    return im


def fx_rays(size=256, n=12):
    S = size * 2
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    c = S / 2
    for k in range(n):
        a = 2 * math.pi * k / n
        w = 0.13 if k % 2 == 0 else 0.08
        L = S * (0.5 if k % 2 == 0 else 0.4)
        d.polygon([(c, c), (c + L * math.cos(a - w), c + L * math.sin(a - w)), (c + L * math.cos(a + w), c + L * math.sin(a + w))], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(S * 0.012))
    # fade towards the tips
    fade = Image.new("L", (S, S), 0)
    fd = ImageDraw.Draw(fade)
    for i in range(80):
        t = i / 80
        r = S * 0.5 * (1 - t)
        fd.ellipse([c - r, c - r, c + r, c + r], fill=int(255 * t ** 0.8))
    from PIL import ImageChops
    m = ImageChops.multiply(m, fade)
    im = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    im.paste(Image.new("RGBA", (S, S), (255, 255, 255, 255)), (0, 0), m)
    return im.resize((size, size), Image.LANCZOS)


def fx_sparkle(size=64):
    S = size * 4
    im = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    halo = Image.new("L", (S, S), 0)
    ImageDraw.Draw(halo).ellipse([S * 0.3, S * 0.3, S * 0.7, S * 0.7], fill=150)
    im.paste(Image.new("RGBA", (S, S), (255, 255, 255, 255)), (0, 0), halo.filter(ImageFilter.GaussianBlur(S * 0.08)))
    sparkle(ImageDraw.Draw(im), S / 2, S / 2, S * 0.48, 255)
    return im.resize((size, size), Image.LANCZOS)


fx_glow().save(os.path.join(GAME, "fx_glow.png"))
fx_rays().save(os.path.join(GAME, "fx_rays.png"))
fx_sparkle().save(os.path.join(GAME, "fx_sparkle.png"))
print("fx ok")

# --- still shop items (EXP boosts, Gold packs; user 2026-12-09): object-only 128 px, the game adds the VFX behind
for k in ("exp_x2", "exp_x3", "gold_1k", "gold_10k", "gold_100k", "gold_1m"):
    p = os.path.join(SRC, k + ".png")
    if os.path.exists(p):
        crop(Image.open(p).convert("RGBA"), 1.12).resize((128, 128), Image.LANCZOS).save(os.path.join(GAME, k + ".png"))
print("items ok")
