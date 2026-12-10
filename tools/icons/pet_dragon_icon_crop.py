"""Crops the raw dragon icon renders (Assets/Icons/Pets/_dr_<variant>_raw.png, made by Assets/Blender/scripts/pet_dragon_icon.py) to square PNGs
pet_dragon_<variant>_640/256/128.png (tight crop, 12 % padding, transparent), builds pet_dragon_sheet.png (3 icons on the menu navy) and pet_dragon_small_check.png (teal at 128/96/64/48/32 px on navy / grass / bright).
Usage: python tools/icons/pet_dragon_icon_crop.py [suffix]   (suffix e.g. "_alt" writes pet_dragon_<variant>_640_alt.png etc. and keeps the raw files)"""
import os, sys
from PIL import Image
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Icons", "Pets")
SUF = sys.argv[1] if len(sys.argv) > 1 else ""
NAVY = (24, 30, 52)
out = {}
for k in ("teal", "red", "green"):
    raw = os.path.join(ROOT, f"_dr_{k}_raw.png")
    im = Image.open(raw).convert("RGBA")
    a = np.array(im)[..., 3]; ys, xs = np.where(a > 8)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w, h = x1 - x0 + 1, y1 - y0 + 1; side = int(max(w, h) * 1.12)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im.crop((x0, y0, x1 + 1, y1 + 1)), ((side - w) // 2, (side - h) // 2))
    for s in (640, 256, 128):
        sq.resize((s, s), Image.LANCZOS).save(os.path.join(ROOT, f"pet_dragon_{k}_{s}{SUF}.png"))
    out[k] = sq.resize((640, 640), Image.LANCZOS)
sheet = Image.new("RGBA", (1920, 640), NAVY + (255,))
for i, k in enumerate(("teal", "red", "green")): sheet.alpha_composite(out[k], (i * 640, 0))
sheet.convert("RGB").save(os.path.join(ROOT, f"pet_dragon_sheet{SUF}.png"))
sizes = (128, 96, 64, 48, 32)
chk = Image.new("RGB", (sum(sizes) + 10 * (len(sizes) + 1), 3 * 138 + 10), (60, 60, 60))
y = 10
for bg in (NAVY, (86, 140, 70), (236, 236, 240)):
    x = 10
    for s in sizes:
        tile = Image.new("RGBA", (s, s), bg + (255,)); tile.alpha_composite(out["teal"].resize((s, s), Image.LANCZOS))
        chk.paste(tile.convert("RGB"), (x, y)); x += s + 10
    y += 138
chk.save(os.path.join(ROOT, f"pet_dragon_small_check{SUF}.png"))
if not SUF:
    for k in out: os.remove(os.path.join(ROOT, f"_dr_{k}_raw.png"))
