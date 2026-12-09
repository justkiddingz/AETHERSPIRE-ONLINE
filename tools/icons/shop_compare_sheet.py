"""Shop icon preview sheet: icons in a row on the shop's navy with the starlight glow, big + 96 px.
    python tools/icons/shop_compare_sheet.py gold_1k gold_10k gold_100k gold_1m  -> docs/asset_art/shop_<first>_row.png
"""
import os
import sys

from PIL import Image

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SHOP = os.path.join(REPO, "Assets", "Icons", "Shop")
keys = sys.argv[1:]
bg = Image.new("RGBA", (len(keys) * 250 + 20, 380), (19, 27, 54, 255))
glow = Image.open(os.path.join(SHOP, "game", "fx_glow.png")).convert("RGBA").resize((230, 230))
for i, k in enumerate(keys):
    im = Image.open(os.path.join(SHOP, k + ".png")).convert("RGBA")
    bg.alpha_composite(glow, (10 + i * 250, 10))
    bg.alpha_composite(im.resize((230, 230), Image.LANCZOS), (10 + i * 250, 10))
    bg.alpha_composite(im.resize((96, 96), Image.LANCZOS), (20 + i * 250, 270))
out = os.path.join(REPO, "docs", "asset_art", "shop_%s_row.png" % keys[0])
bg.save(out)
print(out)
