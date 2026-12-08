"""Soul Grimoire - IN GAME meshes (user 2026-12-07): the two chosen shadows (A3 blade dancer = hunter, B2 horned = giant) split into
body / head / arm L / arm R x colour role, plus the effect meshes (claw rake, pool, spike, rising hand, tendril, jaw, shard).
Shapes come from grim_shadow_concepts.py. Export Assets/Blender/GrimShadows/GrimGameKit.glb.  "REF" = a tiny cube at the origin
(used in Studio to measure every part's offset). Blender (x, y, z) -> Roblox (-x, z, y); shadows face -Y -> Roblox forward.
    exec(open(r"<repo>/Assets/Blender/scripts/grim_game_kit.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_src = open(os.path.join(REPO, "Assets", "Blender", "scripts", "grim_shadow_concepts.py"), encoding="utf-8").read()
_src = _src.split("# ---------------------------------------------------------------- stage")[0].replace('"GrimShadows"', '"GrimGameKit"')
exec(_src)
V = Vector
bpy.context.window.scene = SC
OUTFILE = os.path.join(REPO, "Assets", "Blender", "GrimShadows", "GrimGameKit.glb")

ROLE = {"GS_dark": "dark", "GS_mid": "mid", "GS_deep": "veil", "GS_edge": "edge", "GS_glow": "neon", "GS_claw": "neon", "GS_hot": "eye", "GS_mask": "mask"}
made = []
PIVOTS = {}


def finish(name, bm, material):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = False
    o = bpy.data.objects.new(name, me)
    assert o.name == name, name
    SC.collection.objects.link(o)
    made.append(o)
    return o


def merge(name, objs, offset_of, material):
    bm = bmesh.new()
    for o in objs:
        tmp = o.data.copy()
        tmp.transform(Matrix.Translation(offset_of(o)))
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    return finish(name, bm, material)


def remove_tree(o):
    for c in list(o.children):
        remove_tree(c)
    bpy.data.objects.remove(o, do_unlink=True)


# ---------------------------------------------------------------- shadows
for prefix, fn in (("H", hunter_dancer), ("G", giant_horned)):
    keep_pool = pool
    globals()["pool"] = lambda *a, **k: None
    root = empty("tmp_" + prefix)
    fn(root)
    globals()["pool"] = keep_pool
    for part in list(root.children):
        pname = part.name.split(".")[0]
        if pname not in ("body", "head", "armL", "armR"):
            continue
        PIVOTS[prefix + "_" + pname] = tuple(part.location)
        groups = {}
        for m in part.children:
            if m.type == "MESH":
                groups.setdefault(ROLE[m.data.materials[0].name], []).append(m)
        for role, objs in groups.items():
            merge(f"{prefix}_{pname}_{role}", objs, lambda o, p=part: V(p.location) + V(o.location), objs[0].data.materials[0])
    remove_tree(root)


# ---------------------------------------------------------------- effect meshes
def arc_blade(bm, radius, width, sweep, thick, offset=0.0):
    """tapered crescent in the XZ plane, centred on +Z (-> Roblox +Y), with a little thickness"""
    n = 22
    rows = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(90 - sweep / 2 + sweep * t)
        w = width * max(0.03, math.sin(math.pi * t) ** 0.8)
        r0, r1 = radius + offset, radius + offset - w
        rows.append([bm.verts.new((math.cos(a) * r0, 0, math.sin(a) * r0)),
                     bm.verts.new((math.cos(a) * (r0 + r1) / 2, -thick, math.sin(a) * (r0 + r1) / 2)),
                     bm.verts.new((math.cos(a) * r1, 0, math.sin(a) * r1)),
                     bm.verts.new((math.cos(a) * (r0 + r1) / 2, thick, math.sin(a) * (r0 + r1) / 2))])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])


bm = bmesh.new()
arc_blade(bm, 3.0, 0.75, 130, 0.07)
finish("GrmCrescent", bm, GLOW)
bm = bmesh.new()
for i, off in enumerate((-0.62, 0.0, 0.62)):
    arc_blade(bm, 3.0, 0.3, 112 - 8 * abs(i - 1), 0.05, off)
finish("GrmRake", bm, GLOW)


def jag_disc(name, material, r_in, r_out, seed, hole=None):
    rng = random.Random(seed)
    bm = bmesh.new()
    n = 40
    outer = []
    for i in range(n):
        a = i / n * math.tau
        r = rng.uniform(*r_in) if i % 2 else rng.uniform(*r_out)
        outer.append((math.cos(a) * r, math.sin(a) * r))
    for z in (0.0, 0.05):
        vo = [bm.verts.new((x, y, z)) for x, y in outer]
        if hole:
            vi = [bm.verts.new((x * hole, y * hole, z)) for x, y in outer]
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new([vo[i], vo[j], vi[j], vi[i]])
        else:
            bm.faces.new(vo)
    finish(name, bm, material)


jag_disc("GrmPool", POOL, (0.72, 0.84), (0.9, 1.0), 8)
jag_disc("GrmPoolRim", EDGE, (0.9, 0.96), (1.04, 1.18), 8, 0.84)


def tube(bm, pts, radii, sides):
    pts = [V(p) for p in pts]
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = d.orthogonal().normalized()
        w = d.cross(u)
        if r <= 0.001:
            rings.append([bm.verts.new(p)])
        else:
            rings.append([bm.verts.new(p + (u * math.cos(a) + w * math.sin(a)) * r) for a in (k / sides * math.tau for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            f = []
            for v in (a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]):
                if v not in f:
                    f.append(v)
            if len(f) > 2:
                try:
                    bm.faces.new(f)
                except ValueError:
                    pass
    for ring in (rings[0], rings[-1]):
        if len(ring) > 2:
            try:
                bm.faces.new(ring)
            except ValueError:
                pass


# a thorn of shadow, 4 high, base at z 0
bm = bmesh.new()
tube(bm, [(0, 0, 0), (0.18, 0, 1.4), (0.1, 0, 2.8), (-0.35, 0, 4.0)], [0.55, 0.36, 0.2, 0], 5)
finish("GrmSpike", bm, DARK)

# a clawed hand reaching out of the ground, about 4.5 high
HH, TH = 3.2, 0.42
bm = bmesh.new()
tube(bm, [(0, 0, 0), (0.2, 0, HH * 0.45), (-0.08, -0.1, HH * 0.75), (0, -0.24, HH)], [TH * 1.3, TH * 0.8, TH * 0.65, TH], 6)
tube(bm, [(0, -0.24, HH - 0.1), (0, -0.3, HH + 0.35), (0, -0.3, HH + 0.7)], [TH * 0.8, TH * 1.25, TH * 0.6], 6)
finish("GrmHand", bm, DARK)
bm = bmesh.new()
for i in range(4):
    x = (i - 1.5) * TH * 0.75
    base = V((x, -0.32, HH + 0.45))
    mid = base + V((x * 0.9, -0.2, TH * 2.0))
    tube(bm, [base, mid, mid + V((x * 0.2, -TH * 1.8, TH * 0.7))], [TH * 0.28, TH * 0.2, 0], 4)
finish("GrmHandClaws", bm, GLOW)

# tendril winding up round something (radius about 2, height 5)
pts, radii = [], []
for i in range(22):
    t = i / 21
    a = t * math.tau * 1.45
    rad = 2.0 - 0.45 * t
    pts.append(V((math.cos(a) * rad, math.sin(a) * rad, t * 5.0)))
    radii.append(0.3 * (1 - t) + 0.07 if i < 21 else 0)
bm = bmesh.new()
tube(bm, pts, radii, 5)
finish("GrmTendril", bm, DEEP)
bm = bmesh.new()
tube(bm, [V((p.x * 1.13, p.y * 1.13, p.z + 0.08)) for p in pts], [r * 0.24 for r in radii], 3)
finish("GrmTendrilGlow", bm, GLOW)

# one half of the maw: a curved gum along Y with teeth rising and curling toward -X (Roblox +X)
jaw_pts = []
for i in range(11):
    a = -1.25 + 2.5 * i / 10
    jaw_pts.append(V((-(1 - math.cos(a)) * 5.0, math.sin(a) * 5.6, 0.4)))
bm = bmesh.new()
tube(bm, jaw_pts, [0.3] + [0.9] * 9 + [0.3], 6)
finish("GrmJaw", bm, DEEP)
bm = bmesh.new()
for i, p in enumerate(jaw_pts[1:-1]):
    long = 4.0 if i % 2 else 2.7
    tube(bm, [p + V((0, 0, 0.5)), p + V((-0.5, 0, long * 0.7 + 0.5)), p + V((-1.5, 0, long + 0.9))], [0.45, 0.24, 0], 4)
finish("GrmJawTeeth", bm, GLOW)

# shard / mote
bm = bmesh.new()
tube(bm, [(0, 0, -0.5), (0, 0, 0), (0, 0, 0.9)], [0, 0.18, 0], 4)
finish("GrmShard", bm, GLOW)

bm = bmesh.new()
bmesh.ops.create_cube(bm, size=0.1)
finish("REF", bm, DARK)

for o in SC.collection.all_objects:
    o.select_set(o in made)
os.makedirs(os.path.dirname(OUTFILE), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUTFILE, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
print("[GRIM KIT]", len(made), "meshes", sum(len(o.data.polygons) for o in made), "faces ->", OUTFILE)
print("PIVOTS (roblox):", {k: (round(-v[0], 3), round(v[2], 3), round(v[1], 3)) for k, v in PIVOTS.items()})
print([o.name for o in made])
