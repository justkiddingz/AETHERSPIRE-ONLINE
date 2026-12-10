"""IoU of the render silhouettes (AngelCat/val/sil_*.png) against the reference mask (val/ref_mask_all.png). Writes val/overlay.png (grey = match, orange = in ref only, blue = in render only)."""
import cv2, numpy as np, json, os
from scipy import ndimage as ndi
D = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat"
ref = cv2.imread(os.path.join(D, "val", "ref_mask_all.png"), 0) > 0
ref = ndi.binary_fill_holes(ref)
boxes = {"front": (20, 150, 360, 580), "side": (350, 150, 740, 580)}
rep, panels = {}, []
for k, (x0, y0, x1, y1) in boxes.items():
    r = ref[y0:y1, x0:x1].copy()
    r[(430 - 5):, :] = r[(430 - 5):, :]          # keep
    s = cv2.imread(os.path.join(D, "val", "sil_%s.png" % k), 0) > 127
    s = ndi.binary_fill_holes(s)
    if s.shape != r.shape:
        s = cv2.resize(s.astype(np.uint8), (r.shape[1], r.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    inter, uni = (r & s).sum(), (r | s).sum()
    cr = np.array(np.where(r)).mean(1)[::-1]; cs = np.array(np.where(s)).mean(1)[::-1]
    def bb(m):
        ys, xs = np.where(m); return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    rep[k] = dict(IoU=round(float(inter / uni), 4), centroid_drift_px=round(float(np.linalg.norm(cr - cs)), 1), bbox_ref=bb(r), bbox_render=bb(s))
    ov = np.zeros(r.shape + (3,), np.uint8); ov[r & s] = (200, 200, 200); ov[r & ~s] = (255, 120, 0); ov[s & ~r] = (0, 160, 255)
    panels.append(cv2.resize(ov, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_NEAREST))
H = max(p.shape[0] for p in panels)
cv2.imwrite(os.path.join(D, "val", "overlay.png"), np.hstack([cv2.copyMakeBorder(p, 0, H - p.shape[0], 0, 8, cv2.BORDER_CONSTANT) for p in panels]))
print(json.dumps(rep))
