"""Weapon icons (Assets/Blender/scripts/weapon_icons_3d.py): 128 px game crops -> Assets/Icons/Items/Weapons/game/, sheet -> docs/asset_art/weapon_icons_compare.png
Usage: python tools/icons/weapon_icons_crop.py"""
import os
from PIL import Image
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SRC = os.path.join(REPO, "Assets", "Icons", "Items", "Weapons")
GAME = os.path.join(SRC, "game"); os.makedirs(GAME, exist_ok=True)
KEYS = ["Axe", "SwordShield", "Daggers", "Staff", "Bow", "Grimoire", "Spear"]

def crop(im):
    a = im.split()[3].point(lambda v: 255 if v > 90 else 0)
    box = a.getbbox() or (0, 0, im.width, im.height)
    w, h = box[2] - box[0], box[3] - box[1]
    side = int(max(w, h) * 1.12)
    cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
    out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    out.paste(im, (side // 2 - cx, side // 2 - cy), im)
    return out.resize((128, 128), Image.LANCZOS)

sheet = Image.new("RGBA", (128 * 7, 128 * 7), (40, 44, 54, 255))
for f in range(1, 8):
    for i, k in enumerate(KEYS):
        c = crop(Image.open(os.path.join(SRC, f"F{f}_{k}.png")).convert("RGBA"))
        c.save(os.path.join(GAME, f"F{f}_{k}.png"))
        sheet.alpha_composite(c, (i * 128, (f - 1) * 128))
sheet.save(os.path.join(REPO, "docs", "asset_art", "weapon_icons_compare.png"))
print("ok")
