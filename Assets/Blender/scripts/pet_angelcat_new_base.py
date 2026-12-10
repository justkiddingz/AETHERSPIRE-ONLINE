"""
Angel Cat NEW (from scratch, 2026-12-10) - step 1: base body as a signed-distance sculpt (plain python: numpy + scikit-image + scipy; run with the TripoSG venv python).
Every size below is MEASURED from the reference turnaround ref/pets/image_b8820553.jpeg (cat = 1.10 m to the ear tips, 333.6 px per metre, torso centre = y 0):
chest front y=-0.36, rump +0.36, back top z=0.58, belly z=0.18, front paw front edge y=-0.24, hind paw back edge +0.28, head 0.60 wide x 0.49 deep, chin z=0.55, dome z=0.95,
nose y=-0.45, paws +-0.10 apart, tail sweeps right and curls up to (0.41, 0.62, 0.30).
Smooth-union of ellipsoids / round cones -> marching cubes -> light smoothing -> Assets/Blender/AngelCat/new/cat_base.obj (Blender imports it in step 2).
Run:  C:\\Users\\taego\\TripoSG_work\\.venv\\Scripts\\python.exe pet_angelcat_new_base.py
"""
import numpy as np, os
from skimage import measure
from scipy import ndimage as ndi

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\AngelCat\new"
os.makedirs(OUT, exist_ok=True)
H = 0.006
xs = np.arange(-0.62, 0.62, H, dtype=np.float32); ys = np.arange(-0.62, 0.90, H, dtype=np.float32); zs = np.arange(-0.03, 1.02, H, dtype=np.float32)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")


def ell(c, r):
    q = np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2)
    return (q - 1.0) * min(r)


def cone(a, b, ra, rb):
    a = np.array(a, np.float32); b = np.array(b, np.float32); ab = b - a
    px, py, pz = X - a[0], Y - a[1], Z - a[2]
    t = np.clip((px * ab[0] + py * ab[1] + pz * ab[2]) / float(ab @ ab), 0, 1)
    dx, dy, dz = px - t * ab[0], py - t * ab[1], pz - t * ab[2]
    return np.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * t)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


parts = []
parts += [(ell((0, 0.00, 0.38), (0.20, 0.36, 0.20)), 0.06),             # torso
          (ell((0, -0.22, 0.40), (0.19, 0.14, 0.20)), 0.06),            # chest
          (ell((0, 0.24, 0.36), (0.19, 0.13, 0.18)), 0.06),             # rump
          (cone((0, -0.20, 0.52), (0, -0.20, 0.64), 0.12, 0.13), 0.05)]  # short neck
parts += [(ell((0, -0.205, 0.745), (0.30, 0.245, 0.205)), 0.05),         # head
          (ell((0.19, -0.25, 0.65), (0.13, 0.12, 0.10)), 0.04), (ell((-0.19, -0.25, 0.65), (0.13, 0.12, 0.10)), 0.04),   # cheeks
          (ell((0, -0.43, 0.65), (0.075, 0.055, 0.05)), 0.03)]           # muzzle
for sx in (-1, 1):
    parts += [(cone((sx * 0.10, -0.17, 0.38), (sx * 0.10, -0.16, 0.07), 0.078, 0.056), 0.04),         # front leg
              (ell((sx * 0.10, -0.175, 0.037), (0.062, 0.072, 0.038)), 0.02),                         # front paw
              (ell((sx * 0.15, 0.22, 0.29), (0.10, 0.15, 0.15)), 0.05),                                # hind thigh
              (cone((sx * 0.14, 0.26, 0.24), (sx * 0.13, 0.24, 0.075), 0.075, 0.052), 0.04),          # hind lower leg
              (ell((sx * 0.13, 0.20, 0.037), (0.060, 0.080, 0.038)), 0.02)]                            # hind paw


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return [u ** 3 * p0[i] + 3 * u * u * t * p1[i] + 3 * u * t * t * p2[i] + t ** 3 * p3[i] for i in range(3)]


tp = [bez((0, 0.34, 0.32), (0.04, 0.50, 0.14), (0.28, 0.60, 0.10), (0.41, 0.60, 0.30), i / 12) for i in range(13)]
for i in range(12):
    r0 = 0.055 + 0.03 * np.sin(np.pi * i / 12); r1 = 0.055 + 0.03 * np.sin(np.pi * (i + 1) / 12)
    parts.append((cone(tp[i], tp[i + 1], r0, r1), 0.03))

d = parts[0][0]
for f, k in parts[1:]:
    d = smin(d, f, k)
d = ndi.gaussian_filter(d, 0.8)
v, f, n, _ = measure.marching_cubes(d, 0.0, spacing=(H, H, H))
v += np.array([xs[0], ys[0], zs[0]])
# light laplacian smoothing
import collections
adj = collections.defaultdict(set)
for a, b, c in f:
    adj[a].update((b, c)); adj[b].update((a, c)); adj[c].update((a, b))
for _ in range(6):
    nv = v.copy()
    for i, nb in adj.items():
        nv[i] = v[i] * 0.5 + v[list(nb)].mean(0) * 0.5
    v = nv
with open(os.path.join(OUT, "cat_base.obj"), "w") as fo:
    for p in v:
        fo.write("v %.5f %.5f %.5f\n" % tuple(p))
    for a, b, c in f:
        fo.write("f %d %d %d\n" % (a + 1, b + 1, c + 1))
np.save(os.path.join(OUT, "tail_path.npy"), np.array(tp))
print("verts", len(v), "faces", len(f), "bbox", v.min(0).round(2), v.max(0).round(2))
