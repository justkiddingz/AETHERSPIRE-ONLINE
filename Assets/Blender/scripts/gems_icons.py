"""Crop the raw gem renders (Assets/Icons/Items/Gems/raw/<Type>_T<n>.png, 384 px) to game icons: tight to the object (alpha > 100,
the faint contact shadow is ignored), ~6 % padding, square, 128 px -> Assets/Icons/Items/Gems/game/. Also writes a comparison sheet
(96 / 48 / 32 px on dark UI + bright) docs/asset_art/gem_icons_compare.png.  Run: python -I gems_icons.py [Type ...]"""
import os
import sys

from PIL import Image

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
RAW = os.path.join(R, "Assets", "Icons", "Items", "Gems", "raw")
GAME = os.path.join(R, "Assets", "Icons", "Items", "Gems", "game")
os.makedirs(GAME, exist_ok=True)
ORDER = ["Might", "Precision", "Ruin", "Swift", "Pierce", "Vitality", "Bulwark", "Mirage", "Aegis", "Resolve", "Purity", "Wellspring"]
types = sys.argv[1:] or ORDER
for t in types:
    for n in range(1, 8):
        im = Image.open(os.path.join(RAW, f"{t}_T{n}.png")).convert("RGBA")
        a = im.split()[3].point(lambda v: 255 if v > 100 else 0)
        bb = a.getbbox()
        x0, y0, x1, y1 = bb
        side = max(x1 - x0, y1 - y0)
        pad = side * 0.06
        side = side + 2 * pad
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        box = (int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))
        out = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
        out.paste(im.crop(box), (0, 0))
        out = out.resize((128, 128), Image.LANCZOS)
        out.save(os.path.join(GAME, f"{t}_T{n}.png"))
# comparison sheet of whatever exists
os.makedirs(os.path.join(R, "docs", "asset_art"), exist_ok=True)
sizes = [96, 48, 32]
rows = [t for t in ORDER if os.path.exists(os.path.join(GAME, f"{t}_T7.png"))]
W = 7 * 100 + 20
sheet = Image.new("RGB", (W, len(rows) * 150 + 10), (22, 28, 48))
for i, t in enumerate(rows):
    for n in range(1, 8):
        g = Image.open(os.path.join(GAME, f"{t}_T{n}.png"))
        x = 10 + (n - 1) * 100
        y = 5 + i * 150
        sheet.paste(g.resize((96, 96), Image.LANCZOS), (x, y), g.resize((96, 96), Image.LANCZOS))
        s2 = g.resize((48, 48), Image.LANCZOS)
        sheet.paste(s2, (x, y + 100), s2)
        s3 = g.resize((32, 32), Image.LANCZOS)
        sheet.paste(s3, (x + 56, y + 108), s3)
sheet.save(os.path.join(R, "docs", "asset_art", "gem_icons_compare.png"))
print("ok", types)
