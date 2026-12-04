"""
Bow buff icons (Assets/Blender/scripts/bow_buff_icons_3d.py renders): game crop + comparison sheet (docs/ASSET_ART_DIRECTION.md
section 6): crop to the object, ~6% padding, square, 128 px -> Assets/Icons/Buffs/Bow/game/; sheet = every icon at
96 / 48 / 32 / 24 px on dark UI, grass and bright backgrounds -> docs/asset_art/bow_buff_icons_compare.png
Usage: python tools/icons/buff_icons_crop.py [Bow|Dagger|...]   (default Bow)
"""
import glob
import os
import sys

from PIL import Image, ImageDraw

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
WEAPON = sys.argv[1] if len(sys.argv) > 1 else "Bow"
SRC = os.path.join(REPO, "Assets", "Icons", "Buffs", WEAPON)
GAME = os.path.join(SRC, "game")
os.makedirs(GAME, exist_ok=True)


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
for p in sorted(glob.glob(os.path.join(SRC, "*.png"))):
    name = os.path.splitext(os.path.basename(p))[0]
    c = crop(Image.open(p).convert("RGBA"))
    c.save(os.path.join(GAME, name + ".png"))
    icons[name] = c

BGS = [("UI", (22, 28, 44)), ("grass", (86, 128, 64)), ("bright", (226, 228, 232))]
SIZES = [96, 48, 32, 24]
cell = 104
block_w = len(icons) * cell + 20
W = block_w * len(SIZES)
rowh = cell + 30
sheet = Image.new("RGBA", (W, rowh * len(BGS)), (0, 0, 0, 255))
d = ImageDraw.Draw(sheet)
for bi, (bn, bc) in enumerate(BGS):
    y0 = bi * rowh
    d.rectangle([0, y0, W, y0 + rowh], fill=bc)
    for si, sz in enumerate(SIZES):
        x0 = si * block_w + 10
        d.text((x0, y0 + 6), f"{bn} {sz}px", fill=(255, 80, 80))
        for c, (name, ic) in enumerate(icons.items()):
            x, y = x0 + c * cell, y0 + 24
            d.rounded_rectangle([x + (cell - sz) // 2 - 4, y + (cell - sz) // 2 - 4, x + (cell + sz) // 2 + 4,
                                 y + (cell + sz) // 2 + 4], 6, fill=(28, 34, 52), outline=(225, 228, 235))
            sheet.alpha_composite(ic.resize((sz, sz), Image.LANCZOS), (x + (cell - sz) // 2, y + (cell - sz) // 2))
os.makedirs(os.path.join(REPO, "docs", "asset_art"), exist_ok=True)
out = os.path.join(REPO, "docs", "asset_art", WEAPON.lower() + "_buff_icons_compare.png")
sheet.convert("RGB").save(out)
print("icons", len(icons), "->", GAME, "| sheet", out)
