"""
Craft orb icons (Assets/Blender/scripts/craft_stones_anime.py MODE "icons" -> Assets/Icons/Items/CraftStones/v5/):
crop to the orb, ~6% padding, 128 px -> v5/game/; compare sheet at 96 / 48 / 32 px on dark UI, grass, bright
-> docs/asset_art/craft_orbs_compare.png
"""
import os

from PIL import Image, ImageDraw

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import sys
SRC = os.path.join(REPO, "Assets", "Icons", "Items", "CraftStones", sys.argv[1] if len(sys.argv) > 1 else "v6")
GAME = os.path.join(SRC, "game")
os.makedirs(GAME, exist_ok=True)
ROWS = [["starbirth_orb", "dawnbirth_orb", "moonbirth_orb"], ["starfall_orb", "dawnfall_orb", "moonfall_orb"],
        ["starshift_orb", "dawnshift_orb", "moonshift_orb"], ["astral_orb", "bloodsun_orb"]]


def crop(im):
    a = im.split()[3].point(lambda v: 255 if v > 90 else 0)
    box = a.getbbox() or (0, 0, im.width, im.height)
    w, h = box[2] - box[0], box[3] - box[1]
    side = int(max(w, h) * 1.12)
    cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
    out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    out.paste(im, (side // 2 - cx, side // 2 - cy), im)
    return out.resize((128, 128), Image.LANCZOS)


icons = {}
for row in ROWS:
    for k in row:
        c = crop(Image.open(os.path.join(SRC, k + ".png")).convert("RGBA"))
        c.save(os.path.join(GAME, k + ".png"))
        icons[k] = c

BGS = [("UI", (22, 28, 44)), ("grass", (86, 128, 64)), ("bright", (226, 228, 232))]
SIZES = [96, 48, 32]
cell = 104
block_w = 3 * cell + 20
W = block_w * len(SIZES)
H = (len(ROWS) * cell + 30) * len(BGS)
sheet = Image.new("RGBA", (W, H), (0, 0, 0, 255))
d = ImageDraw.Draw(sheet)
for bi, (bn, bc) in enumerate(BGS):
    y0 = bi * (len(ROWS) * cell + 30)
    d.rectangle([0, y0, W, y0 + len(ROWS) * cell + 30], fill=bc)
    for si, sz in enumerate(SIZES):
        x0 = si * block_w + 10
        d.text((x0, y0 + 6), f"{bn} {sz}px", fill=(255, 80, 80))
        for r, row in enumerate(ROWS):
            for c, k in enumerate(row):
                x, y = x0 + c * cell, y0 + 24 + r * cell
                d.rounded_rectangle([x + (cell - sz) // 2 - 4, y + (cell - sz) // 2 - 4, x + (cell + sz) // 2 + 4,
                                     y + (cell + sz) // 2 + 4], 6, fill=(28, 34, 52), outline=(225, 228, 235))
                sheet.alpha_composite(icons[k].resize((sz, sz), Image.LANCZOS), (x + (cell - sz) // 2, y + (cell - sz) // 2))
out = os.path.join(REPO, "docs", "asset_art", "craft_orbs_compare.png")
sheet.convert("RGB").save(out)
print("icons", len(icons), "| sheet", out)
