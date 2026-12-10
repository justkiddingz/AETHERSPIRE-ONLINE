"""Silhouette IoU of the SimpleDragon renders (dv_*.png) vs the reference crops (ref_*.png): colour-saturation masks, bottom-aligned / centred / scaled to the same height.
Run with python (PIL, numpy, scipy) inside Assets/Blender/Pet/SimpleDragon. Writes ov_*.png (red = ref only, blue = render only, grey = both) and cmp.png."""
from PIL import Image
import numpy as np
from scipy.ndimage import binary_fill_holes, binary_opening
def mask(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(float) / 255
    mx = im.max(2); mn = im.min(2); sat = (mx - mn) / (mx + 1e-6)
    m = binary_fill_holes(binary_opening((sat > 0.22) & (mx > 0.15), iterations=1))
    if "ref_side" in path:                       # the side crop catches the neighbouring back view's wing at the top right
        m[:180, 290:] = False
    return m
def norm(m, S=400):
    ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    c = m[y0:y1 + 1, x0:x1 + 1]; h, w = c.shape; s = S / max(h, w)
    im = Image.fromarray((c * 255).astype(np.uint8)).resize((max(1, int(w * s)), max(1, int(h * s))))
    out = np.zeros((S, S), bool); a = np.asarray(im) > 127; hh, ww = a.shape
    out[S - hh:, (S - ww) // 2:(S - ww) // 2 + ww] = a
    return out
res = {}
sheet = Image.new("RGB", (1600, 800), (120, 120, 125))
for i, n in enumerate(["front", "side", "back", "q34"]):
    r = norm(mask(f"ref_{n}.png")); d = norm(mask(f"dv_{n}.png"))
    res[n] = round(float((r & d).sum() / (r | d).sum()), 3)
    ov = np.zeros((400, 400, 3), np.uint8); ov[r] = (255, 80, 80); ov[d] = ov[d] + np.array([0, 0, 180], np.uint8); ov[r & d] = (200, 200, 200)
    Image.fromarray(ov).save(f"ov_{n}.png")
    rr = Image.open(f"ref_{n}.png").convert("RGB"); rr.thumbnail((400, 400))
    sheet.paste(rr, (i * 400, 0)); sheet.paste(Image.open(f"dv_{n}.png").convert("RGB").resize((400, 400)), (i * 400, 400))
sheet.save("cmp.png")
print(res)
