"""
Aetherspire Online - LOOT BAGS (user 2026-12-02): what a monster drops on death.
  * GoldPouch - round gold drawstring pouch with a stamped coin on the front + a few spilled coins (icon gold_pouch)
  * LootSack  - bigger leather sack tied with rope, a stitched patch and a blank tag (icon loot_sack); ONE model for
                every item - the game colours the name above it by the rarity of what is inside.
Same faceted edge-loop method as the monsters (facet_lib.py): hand-placed rings, alternating diagonals, flat shading.
Units metres (in game x 2.85 studs/m), base on Z = 0, front = -Y. Own scene "LootBags".
Export: GLB per bag (one object per colour), no vertex colours -> Assets/Blender/Loot/<Bag>.glb
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/loot_bags.py", encoding="utf-8").read())
"""
import os, math, bpy
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\admin\Desktop\AETHERSPIRE-ONLINE")
SCENE = "LootBags"
SIZE = 1.0
VARIANTS = {"Base": {}}
SHARED = {"gold": (0.93, 0.66, 0.2), "goldDark": (0.66, 0.42, 0.12), "coin": (1.0, 0.86, 0.3),
          "rope": (0.47, 0.24, 0.16), "leather": (0.55, 0.38, 0.25), "leatherDark": (0.36, 0.24, 0.15),
          "twine": (0.86, 0.75, 0.51), "tag": (0.94, 0.89, 0.75), "glyph": (0.42, 0.24, 0.06)}
GLOW = {}
VERT_HOOK = None
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "facet_lib.py"), encoding="utf-8").read())


def ring(z, r, n=8, rot=0.0, sx=1.0, sy=1.0, wobble=0.0, zig=0.0, x=0.0, y=0.0):
    """horizontal ring of n verts (radius r, squash sx/sy); zig = alternate verts up/down (frilled opening)"""
    out = []
    for k in range(n):
        a = math.radians(rot + k * 360 / n)
        rr = r * (1 + RNG.uniform(-wobble, wobble))
        out.append(Vector((x + math.cos(a) * rr * sx, y + math.sin(a) * rr * sy, z + (zig if k % 2 else -zig))))
    return out


def band(z, r, h, t, col, n=10, sx=1.0, sy=1.0):
    """a thick rope / strap band around the neck (closed tube made of 4 rings)"""
    rs = [ring(z - h / 2, r, n, sx=sx, sy=sy), ring(z - h / 2, r + t, n, sx=sx, sy=sy),
          ring(z + h / 2, r + t, n, sx=sx, sy=sy), ring(z + h / 2, r, n, sx=sx, sy=sy)]
    return loft(rs + [rs[0]], lambda i, j: col, closed=True)


def disc(center, normal, r, t, col, edge_col=None, n=10):
    """a coin: flat faceted cylinder facing `normal`"""
    nrm = Vector(normal).normalized()
    sd = nrm.cross(Vector((0, 0, 1)))
    if sd.length < 1e-3:
        sd = Vector((1, 0, 0))
    sd.normalize()
    up = sd.cross(nrm).normalized()
    c = Vector(center)
    def rg(off, rr):
        return [c + nrm * off + (sd * math.cos(math.radians(k * 360 / n)) + up * math.sin(math.radians(k * 360 / n))) * rr
                for k in range(n)]
    rs = [rg(-t / 2, r), rg(t / 2, r), rg(t / 2 + 0.004, r * 0.72)]
    return loft(rs, lambda i, j: edge_col or col if i == 0 else col, cap0="flat",
                cap1=(tuple(c + nrm * (t / 2 + 0.006)), col))


def slab(pts, nrm, t, col):
    """a thin closed plate from a quad lying on a surface (Roblox meshes are single-sided: never leave open quads)"""
    nrm = Vector(nrm).normalized()
    lo = [Vector(p) - nrm * t / 2 for p in pts]
    hi = [Vector(p) + nrm * t / 2 for p in pts]
    v = lo + hi
    f = [((0, 1, 2, 3), col), ((7, 6, 5, 4), col)]
    for k in range(4):
        a, b = k, (k + 1) % 4
        f.append(((a, b, b + 4, a + 4), col))
    return v, f


def glyph_G(dst, center, nrm, r, t, col):
    """a blocky, faceted 'G' standing out of a coin face (5 bars), size ~ r"""
    nrm = Vector(nrm).normalized()
    sd = nrm.cross(Vector((0, 0, 1)))
    if sd.length < 1e-3:
        sd = Vector((1, 0, 0))
    sd = -sd.normalized()          # +x to the viewer's right when looking at the coin
    up = nrm.cross(sd).normalized()
    if up.z < 0:
        up = -up
    c = Vector(center) + nrm * t / 2
    def bar(x0, x1, y0, y1):
        q = [c + sd * x * r + up * y * r for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        add(dst, slab(q, nrm, t, col))
    bar(-0.42, 0.62, 0.62, 0.9)     # top
    bar(-0.78, -0.48, -0.62, 0.62)  # left
    bar(-0.42, 0.62, -0.9, -0.62)   # bottom
    bar(0.34, 0.62, -0.62, 0.02)    # lower right
    bar(0.02, 0.62, -0.08, 0.2)     # inner bar
    bar(-0.62, -0.38, 0.5, 0.78)    # corner chamfers (round the G a little)
    bar(-0.62, -0.38, -0.78, -0.5)


# ================================================================ GOLD POUCH (same size as the sack, user 2026-12-02)
g = ([], [])
P = [  # (z, radius) - flat bottom, round belly, pinched neck, frilled opening
    (0.0, 0.13), (0.06, 0.25), (0.18, 0.31), (0.32, 0.29), (0.43, 0.2), (0.5, 0.1), (0.54, 0.095),
]
rs = [ring(z, r, 9, rot=10, sy=0.88, wobble=0.04) for z, r in P]
rs.append(ring(0.62, 0.16, 9, rot=10, sy=0.88, zig=0.035))         # frill
v, f = loft(rs, lambda i, j: "goldDark" if i in (5, 6) else "gold", cap0="flat",
            cap1=((0, 0, 0.57), "goldDark"))   # closed top (an open mouth shows the inside in Roblox)
add(g, (v, f))
add(g, band(0.52, 0.098, 0.035, 0.022, "rope"))                       # drawstring
add(g, horn(Vector((0.1, -0.03, 0.52)), (0.6, -0.4, -0.5), (0, 0, -1), 0.16, 0.015, "rope", "rope", bend=0.6))
COIN_C, COIN_N = Vector((0, -0.29, 0.22)), Vector((0, -1, 0.15)).normalized()
add(g, disc(COIN_C, COIN_N, 0.12, 0.024, "coin", "goldDark"))                  # big stamped coin on the front
glyph_G(g, COIN_C + COIN_N * 0.016, COIN_N, 0.085, 0.016, "glyph")             # with a clear "G" = Gold
for (x, y, a) in ((-0.3, -0.18, 20), (-0.12, -0.33, -10), (0.28, -0.24, 35)):        # spilled coins
    add(g, disc((x, y, 0.012), (math.sin(math.radians(a)) * 0.15, 0, 1), 0.06, 0.018, "coin", "goldDark"))
gold = build("GoldPouch", g[0], g[1], tint=0.05)
gold.data.transform(Matrix.Scale(1.25, 4))   # as big as the loot sack

# ================================================================ LOOT SACK (~0.9 m tall)
s = ([], [])
P = [(0.0, 0.18), (0.08, 0.34), (0.24, 0.41), (0.42, 0.38), (0.56, 0.27), (0.64, 0.13), (0.69, 0.12)]
rs = [ring(z, r, 10, rot=8, sy=0.86, wobble=0.05) for z, r in P]
rs.append(ring(0.8, 0.2, 10, rot=8, sy=0.86, zig=0.045))
v, f = loft(rs, lambda i, j: "leatherDark" if i in (5, 6) or (j in (6, 7) and i < 4) else "leather", cap0="flat",
            cap1=((0, 0, 0.73), "leatherDark"))
add(s, (v, f))
add(s, band(0.665, 0.125, 0.05, 0.026, "twine"))
add(s, horn(Vector((0.12, -0.06, 0.67)), (0.7, -0.3, 0.3), (0, 0, -1), 0.2, 0.018, "twine", "twine", bend=0.8))
# stitched patch (left front) + blank tag (right front), lying on the surface
p, n = None, None
SURF_BODY = None
patch = [Vector((-0.27, -0.29, 0.18)), Vector((-0.12, -0.335, 0.2)), Vector((-0.1, -0.33, 0.34)), Vector((-0.25, -0.285, 0.33))]
add(s, slab(patch, (0, -1, 0), 0.02, "leatherDark"))
tag = [Vector((0.06, -0.35, 0.2)), Vector((0.24, -0.31, 0.17)), Vector((0.27, -0.3, 0.36)), Vector((0.08, -0.345, 0.38))]
add(s, slab(tag, (0.1, -1, 0), 0.02, "tag"))
sack = build("LootSack", s[0], s[1], tint=0.05)
for ob in (gold, sack):
    for poly_ in ob.data.polygons:
        poly_.use_smooth = False
    split_colours(ob)
gold.location.x, sack.location.x = -0.5, 0.5
for o in list(sc.objects):
    if o.parent in (gold, sack):
        o.matrix_parent_inverse = Matrix.Identity(4)
preview_light()
bpy.context.view_layer.update()


def export(root, name):
    out = os.path.join(REPO, "Assets", "Blender", "Loot")
    os.makedirs(out, exist_ok=True)
    old = root.location.copy()
    root.location = (0, 0, 0)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    objs = [root] + [o for o in sc.objects if o.parent == root]
    for o in objs:
        o.select_set(True)
    kw = dict(filepath=os.path.join(out, name + ".glb"), export_format="GLB", use_selection=True, export_apply=True,
              use_active_scene=True, export_animations=False, export_yup=True)
    try:
        bpy.ops.export_scene.gltf(**kw, export_vertex_color="NONE")
    except TypeError:
        bpy.ops.export_scene.gltf(**kw, export_colors=False)
    root.location = old
    return [o.name + ":" + o.get("col", "?") for o in objs]


print("[LOOT] gold", export(gold, "GoldPouch"))
print("[LOOT] sack", export(sack, "LootSack"))
