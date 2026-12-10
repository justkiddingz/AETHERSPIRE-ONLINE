"""Run with normal Python (needs Pillow), NOT inside Blender:
    python grid_overlay.py <renders folder>
Reads ortho_views.json from ortho_views.py and writes ortho_<view>_grid.png with labelled Blender coordinates.
Look at those images to read the box ranges for PARTS (red lines every 1.0, blue every 0.2 studs)."""
import json, os, sys
from PIL import Image, ImageDraw
d = sys.argv[1]; meta = json.load(open(os.path.join(d, "ortho_views.json")))
for v, m in meta.items():
    im = Image.open(m["png"]).convert("RGB"); W, H = im.size; dr = ImageDraw.Draw(im); s = m["size"]
    def ticks(c):
        lo, hi = c - s / 2, c + s / 2; k = int(lo / 0.2) - 1
        while k * 0.2 <= hi + 1e-6:
            yield round(k * 0.2, 2); k += 1
    for t in ticks(m["h_centre"]):
        p = (t - m["h_centre"]) / s * W + W / 2
        major = abs(t - round(t)) < 1e-6
        dr.line([(p, 0), (p, H)], fill=(255, 0, 0) if major else (0, 140, 255), width=1)
        dr.text((p + 2, 2), f"{m['h_axis']}{t:.1f}", fill=(0, 0, 160))
    for t in ticks(m["v_centre"]):
        q = H / 2 - (t - m["v_centre"]) / s * H * m["v_sign"]
        major = abs(t - round(t)) < 1e-6
        dr.line([(0, q), (W, q)], fill=(255, 0, 0) if major else (0, 140, 255), width=1)
        dr.text((2, q + 2), f"{m['v_axis']}{t:.1f}", fill=(0, 0, 160))
    out = os.path.join(d, f"ortho_{v}_grid.png"); im.save(out); print(out)
