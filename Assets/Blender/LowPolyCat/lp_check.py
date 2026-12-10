"""python lp_check.py <render.png> <tag>   (run with the TripoSG venv python: needs cv2/numpy)
IoU of the render's alpha silhouette against ref_mask.png (same 768x768 camera), centre drift, bbox error; writes <tag>_overlay.png (ref | render | overlay) and <tag>_check.png."""
import sys, cv2, numpy as np, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rp, tag = sys.argv[1], sys.argv[2]
ref = cv2.imread("ref_mask.png", 0) > 127
rim = cv2.imread(rp, cv2.IMREAD_UNCHANGED)
ren = rim[:, :, 3] > 127
inter, uni = (ref & ren).sum(), (ref | ren).sum()
def bb(m):
    ys, xs = np.where(m); return xs.min(), xs.max(), ys.min(), ys.max()
def cen(m):
    ys, xs = np.where(m); return xs.mean(), ys.mean()
rb, mb = bb(ref), bb(ren)
(cx0, cy0), (cx1, cy1) = cen(ref), cen(ren)
print(f"{tag}: IoU {inter/uni:.3f} | centre drift {np.hypot(cx1-cx0, cy1-cy0):.1f}px | bbox ref {rb} render {mb} | area ref {ref.sum()} render {ren.sum()}")
src = cv2.imread("ref.png")
ov = np.zeros((768, 768, 3), np.uint8) + 235
ov[ref & ren] = (120, 200, 120)       # green = both
ov[ref & ~ren] = (80, 80, 230)        # red = in the ref only (model too small here)
ov[~ref & ren] = (230, 160, 60)       # blue = model only (too big here)
col = cv2.cvtColor(rim, cv2.COLOR_BGRA2BGR).copy(); col[~ren] = (200, 200, 200)
cv2.imwrite(f"{tag}_check.png", np.hstack([src, col, ov]))
