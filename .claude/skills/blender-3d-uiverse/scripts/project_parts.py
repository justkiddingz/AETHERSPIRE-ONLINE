# Runs INSIDE Blender. Splits the cleaned full-detail mesh into colourable PARTS (as material slots).
# Set before exec:
#   NAME  = "Bear"                         object made by blender_cleanup.py (run it with TRIS = 0)
#   IMAGE = r"...\Bear_raw_nobg.png"       the background-removed image hy3d_shape.py saved
#   PARTS = [                              first entry = the base part (everything not claimed)
#     {"name": "Body",  "hex": "A84A2A"},
#     {"name": "Cream", "hex": "F7D08A", "mode": "color", "box": {"y": [-3.0, -0.6], "z": [0.9, 3.0]}},
#     {"name": "Nose",  "hex": "3A1A10", "mode": "box",   "box": {"ax": [0, 0.43], "z": [4.08, 4.55], "y": [-9, -3.72]}},
#   ]
#   mode "color": face joins the part when its projected image colour is closest to this hex (inside box if given)
#   mode "box":   every face inside the box joins the part, whatever the image says (use for eyes, teeth, nose...)
#   box keys: x y z (position), ax (= |x|, both sides at once), nx ny nz (face normal). Each [min, max].
#   Later entries win. The same name may appear several times (e.g. Cream by colour + Cream by box).
#   VIEW = None (auto-match the camera to the image) or (azimuth, elevation) in degrees.
#   SYMMETRIC = True   hidden faces copy the colour from the mirror side (x -> -x).
import bpy, bmesh, math, mathutils, colorsys
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
g = globals(); NAME = g["NAME"]; IMAGE = g["IMAGE"]; PARTS = g["PARTS"]
VIEW = g.get("VIEW"); SYMMETRIC = g.get("SYMMETRIC", True)
ob = bpy.data.objects[NAME]; me = ob.data
bvh = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
img = bpy.data.images.load(IMAGE, check_existing=True); W, H = img.size
px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)[::-1]
mask = px[..., 3] > 0.5
ys, xs = np.nonzero(mask); iy0, iy1, ix0, ix1 = ys.min(), ys.max(), xs.min(), xs.max()
img_asp = (ix1 - ix0) / (iy1 - iy0)
co = np.array([v.co[:] for v in me.vertices])
def basis(az, el):
    a, e = math.radians(az), math.radians(el)
    d = mathutils.Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    f = -d; r = f.cross(mathutils.Vector((0, 0, 1))).normalized(); u = r.cross(f).normalized()
    X = co @ np.array(r); Y = co @ np.array(u)
    return d, f, r, u, (X.min(), X.max(), Y.min(), Y.max())
def score(az, el, G=64):
    d, f, r, u, (x0, x1, y0, y1) = basis(az, el)
    hit = np.zeros((G, G), bool)
    for i in range(G):
        for j in range(G):
            o = r * (x0 + (j + .5) / G * (x1 - x0)) + u * (y1 - (i + .5) / G * (y1 - y0)) + d * 100
            hit[i, j] = bvh.ray_cast(o, f)[0] is not None
    ii = (iy0 + (np.arange(G) + .5) / G * (iy1 - iy0)).astype(int); jj = (ix0 + (np.arange(G) + .5) / G * (ix1 - ix0)).astype(int)
    m = mask[np.ix_(ii, jj)]; iou = (hit & m).sum() / (hit | m).sum(); asp = (x1 - x0) / (y1 - y0)
    return iou * min(asp, img_asp) / max(asp, img_asp)
if VIEW is None:   # camera on the front half only (front = -Y), so the mirror twin from behind can't win
    best = max(((score(az, el), az, el) for el in (0, 10, 20, 30) for az in range(190, 360, 10)))
    best = max(((score(az, el), az, el) for el in range(max(0, best[2] - 6), best[2] + 7, 3)
                for az in range(best[1] - 8, best[1] + 9, 2)))
    VIEW = (best[1], best[2]); print(f"auto view az={VIEW[0]} el={VIEW[1]} fit={best[0]:.3f}")
d, f, r, u, (x0, x1, y0, y1) = basis(*VIEW)
nf = len(me.polygons)
C = np.array([p.center[:] for p in me.polygons]); N = np.array([p.normal[:] for p in me.polygons])
rgb = np.full((nf, 3), np.nan)
for p in me.polygons:
    c = p.center
    if p.normal.dot(d) < 0.05: continue
    hit = bvh.ray_cast(c + d * 100, f)
    if hit[0] is None or (hit[2] != p.index and (hit[0] - c).length > 0.03): continue
    j = ix0 + (c.dot(r) - x0) / (x1 - x0) * (ix1 - ix0); i = iy0 + (y1 - c.dot(u)) / (y1 - y0) * (iy1 - iy0)
    i, j = int(np.clip(i, 1, H - 2)), int(np.clip(j, 1, W - 2))
    rgb[p.index] = px[i - 1:i + 2, j - 1:j + 2, :3].reshape(-1, 3).mean(0)
seen = ~np.isnan(rgb[:, 0]); print("faces seen in image", int(seen.sum()), "of", nf)
if SYMMETRIC and seen.any():
    vis = np.nonzero(seen)[0]; kd = KDTree(len(vis))
    for k, fi in enumerate(vis): kd.insert(C[fi], k)
    kd.balance(); lim = 0.02 * float(np.ptp(co, 0).max())
    for fi in np.nonzero(~seen)[0]:
        _, k, dist = kd.find((-C[fi, 0], C[fi, 1], C[fi, 2]))
        if dist < lim: rgb[fi] = rgb[vis[k]]
has = ~np.isnan(rgb[:, 0])
names = []
for pt in PARTS:
    if pt["name"] not in names: names.append(pt["name"])
hexof = {}
for pt in PARTS: hexof.setdefault(pt["name"], pt["hex"])
def hsv(hx): return colorsys.rgb_to_hsv(*[int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def cdist(a, b):
    dh = abs(a[0] - b[0]); dh = min(dh, 1 - dh) * 2
    return dh * 3 * min(a[1], b[1]) + abs(a[1] - b[1]) + 0.5 * abs(a[2] - b[2])
cand = [0] + [names.index(pt["name"]) for pt in PARTS[1:] if pt.get("mode", "color") == "color"]
cand = sorted(set(cand)); cand_hsv = [hsv(hexof[names[k]]) for k in cand]
near = np.zeros(nf, int)
for fi in np.nonzero(has)[0]:
    h = colorsys.rgb_to_hsv(*np.clip(rgb[fi], 0, 1)); near[fi] = cand[int(np.argmin([cdist(h, c) for c in cand_hsv]))]
def inbox(box):
    m = np.ones(nf, bool)
    for k, (lo, hi) in (box or {}).items():
        v = {"x": C[:, 0], "y": C[:, 1], "z": C[:, 2], "ax": np.abs(C[:, 0]), "nx": N[:, 0], "ny": N[:, 1], "nz": N[:, 2]}[k]
        m &= (v >= lo) & (v <= hi)
    return m
lab = np.zeros(nf, int); locked = np.zeros(nf, bool)
for pt in PARTS[1:]:
    k = names.index(pt["name"]); m = inbox(pt.get("box"))
    if pt.get("mode", "color") == "box": lab[m] = k; locked[m] = True
    else: sel = m & has & (near == k) & ~locked; lab[sel] = k
# tidy the colour-picked areas: drop lone faces, fill pin-holes
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
nb = [[gf.index for e in fc.edges for gf in e.link_faces if gf.index != fc.index] for fc in bm.faces]; bm.free()
for it in range(4):
    new = lab.copy()
    for fi in np.nonzero(~locked)[0]:
        n = lab[nb[fi]]
        if len(n) == 0: continue
        same = (n == lab[fi]).sum(); cnt = np.bincount(n, minlength=len(names)); top = cnt.argmax()
        if same <= 1 and top != lab[fi] and cnt[top] >= 2: new[fi] = top
    lab = new
def lin(hx):
    c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
me.materials.clear()
for n in names:
    m = bpy.data.materials.get(f"{NAME}_{n}") or bpy.data.materials.new(f"{NAME}_{n}")
    m.diffuse_color = lin(hexof[n]); m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf: bsdf.inputs["Base Color"].default_value = lin(hexof[n])
    me.materials.append(m)
me.polygons.foreach_set("material_index", lab.astype(np.int32)); me.update()
print("parts:", {n: int((lab == i).sum()) for i, n in enumerate(names)})
