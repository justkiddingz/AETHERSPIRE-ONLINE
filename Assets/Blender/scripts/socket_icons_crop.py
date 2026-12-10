"""Crop the raw socket icon renders (Assets/Icons/Items/Socket/raw/*.png, 512 px) to 128 px game icons (tight, ~6 % padding) ->
Assets/Icons/Items/Socket/game/, plus a comparison sheet docs/asset_art/socket_icons_compare.png (128 / 48 / 32 px on dark + bright).
Run: python -I socket_icons_crop.py"""
import os
from PIL import Image

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
RAW = os.path.join(R, "Assets", "Icons", "Items", "Socket", "raw")
GAME = os.path.join(R, "Assets", "Icons", "Items", "Socket", "game")
os.makedirs(GAME, exist_ok=True)
ORDER = ["stone_drill", "stone_boss", "ic_drill", "ic_boss", "ic_robux", "ic_put", "ic_take", "ic_combine"]
for n in ORDER:
    p = os.path.join(RAW, n + ".png")
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert("RGBA")
    a = im.split()[3].point(lambda v: 255 if v > 100 else 0)
    x0, y0, x1, y1 = a.getbbox()
    side = max(x1 - x0, y1 - y0) * 1.12
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box = (int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))
    out = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    out.paste(im.crop(box), (-min(0, box[0]) if False else 0, 0))
    out = im.crop(box).resize((128, 128), Image.LANCZOS)
    out.save(os.path.join(GAME, n + ".png"))
os.makedirs(os.path.join(R, "docs", "asset_art"), exist_ok=True)
names = [n for n in ORDER if os.path.exists(os.path.join(GAME, n + ".png"))]
W = 10 + len(names) * 140
sheet = Image.new("RGB", (W, 300), (22, 28, 48))
bright = Image.new("RGB", (W, 80), (205, 210, 220))
sheet.paste(bright, (0, 220))
for i, n in enumerate(names):
    g = Image.open(os.path.join(GAME, n + ".png"))
    x = 10 + i * 140
    sheet.paste(g, (x, 5), g)
    s2 = g.resize((48, 48), Image.LANCZOS)
    sheet.paste(s2, (x, 140), s2)
    s3 = g.resize((32, 32), Image.LANCZOS)
    sheet.paste(s3, (x + 60, 148), s3)
    sheet.paste(s2, (x, 232), s2)
    sheet.paste(s3, (x + 60, 240), s3)
sheet.save(os.path.join(R, "docs", "asset_art", "socket_icons_compare.png"))
print("ok", names)
