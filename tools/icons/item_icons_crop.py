"""
Item icons (Assets/Blender/scripts/item_icons_3d.py renders): game crop + comparison sheet (docs/ASSET_ART_DIRECTION.md
section 6): crop to the object (ignore the faint shadow), ~6% padding, square, 128 px -> Assets/Icons/Items/F<n>/game/;
sheet = every icon at 96 / 48 / 32 px on dark UI, grass and bright backgrounds -> docs/asset_art/item_icons_F<n>_compare.png
Usage: python tools/icons/item_icons_crop.py [floor]
"""
import os
import sys

from PIL import Image, ImageDraw

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FLOOR = int(sys.argv[1]) if len(sys.argv) > 1 else 1
SRC = os.path.join(REPO, "Assets", "Icons", "Items", f"F{FLOOR}")
GAME = os.path.join(SRC, "game")
os.makedirs(GAME, exist_ok=True)
ORDER = ["Helmet", "Armor", "Gloves", "Boots", "Necklace", "Ring"]
SETS = [f"F{FLOOR}S", f"F{FLOOR}D", f"F{FLOOR}I"]


def crop(im):
    a = im.split()[3].point(lambda v: 255 if v > 90 else 0)  # the object, not the soft shadow
    box = a.getbbox() or (0, 0, im.width, im.height)
    w, h = box[2] - box[0], box[3] - box[1]
    side = int(max(w, h) * 1.12)
    cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
    out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    out.paste(im, (side // 2 - cx, side // 2 - cy), im)
    return out.resize((128, 128), Image.LANCZOS)


icons = {}
for st in SETS:
    for sl in ORDER:
        p = os.path.join(SRC, f"{st}_{sl}.png")
        if os.path.exists(p):
            c = crop(Image.open(p).convert("RGBA"))
            c.save(os.path.join(GAME, f"{st}_{sl}.png"))
            icons[(st, sl)] = c

BGS = [("UI", (22, 28, 44)), ("grass", (86, 128, 64)), ("bright", (226, 228, 232))]
SIZES = [96, 48, 32]
cell = 104
cols = len(ORDER)
rows = len(SETS)
block_w = cols * cell + 20
W = block_w * len(SIZES)
H = (rows * cell + 30) * len(BGS)
sheet = Image.new("RGBA", (W, H), (0, 0, 0, 255))
d = ImageDraw.Draw(sheet)
for bi, (bn, bc) in enumerate(BGS):
    y0 = bi * (rows * cell + 30)
    d.rectangle([0, y0, W, y0 + rows * cell + 30], fill=bc)
    for si, sz in enumerate(SIZES):
        x0 = si * block_w + 10
        d.text((x0, y0 + 6), f"{bn} {sz}px", fill=(255, 80, 80))
        for r, st in enumerate(SETS):
            for c, sl in enumerate(ORDER):
                ic = icons.get((st, sl))
                if not ic:
                    continue
                x, y = x0 + c * cell, y0 + 24 + r * cell
                # the in-game slot: dark rounded square behind every icon
                d.rounded_rectangle([x + (cell - sz) // 2 - 4, y + (cell - sz) // 2 - 4, x + (cell + sz) // 2 + 4,
                                     y + (cell + sz) // 2 + 4], 6, fill=(28, 34, 52), outline=(225, 228, 235))
                sheet.alpha_composite(ic.resize((sz, sz), Image.LANCZOS), (x + (cell - sz) // 2, y + (cell - sz) // 2))
os.makedirs(os.path.join(REPO, "docs", "asset_art"), exist_ok=True)
out = os.path.join(REPO, "docs", "asset_art", f"item_icons_F{FLOOR}_compare.png")
sheet.convert("RGB").save(out)
print("icons", len(icons), "->", GAME, "| sheet", out)
