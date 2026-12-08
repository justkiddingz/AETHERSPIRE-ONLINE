"""
Aetherspire - Floor 1 MATERIAL icons as STYLIZED 3D RENDERS (docs/ASSET_ART_DIRECTION.md: 3/4 ortho camera, key light top-left,
cool rim, contact shadow, material-correct Cycles). User 2026-12-03: option "a" = new Blender icons for the 5 missing materials.
  mat_hare_horn   (ivory ridged horn, darker root)      mat_slime_gel  (glossy blue gel blob, bubbles, puddle)
  mat_sprout_leaf (two folded leaves on a stem)         mat_bear_claw  (big dark curved claws, pale base)
  mat_moss_core   (faceted stone, glowing green core, moss clumps)
Scene "MatIcons3D"; renders -> Assets/Icons/Items/Mats/<name>.png (256 px). Crop: python tools/icons/mat_icons_crop.py
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/mat_icons_3d.py", encoding="utf-8").read())
Globals before exec: ONLY = ["mat_bear_claw", ...] renders just those.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Icons", "Items", "Mats")
os.makedirs(OUT, exist_ok=True)
RES = 256
ONLY = globals().get("ONLY")

sc = bpy.data.scenes.get("MatIcons3D") or bpy.data.scenes.new("MatIcons3D")
for ob in list(sc.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
bpy.context.window.scene = sc
COLL = sc.collection


def lin(c):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 for x in c)


def mat(name, base, metal=0.0, rough=0.4, emit=None, emit_k=0.0, trans=0.0, coat=0.0, ior=1.45, sss=0.0):
    m = bpy.data.materials.get("MI_" + name) or bpy.data.materials.new("MI_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k, v in (("Transmission Weight", trans), ("Coat Weight", coat), ("IOR", ior), ("Subsurface Weight", sss)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*(emit or base), 1)
    b.inputs["Emission Strength"].default_value = emit_k
    return m


def mesh_obj(name, bm, mats, parent=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def empty(name):
    e = bpy.data.objects.new(name, None)
    COLL.objects.link(e)
    return e


def sweep(path, radius, segs=14, n=28, ratio=1.0, mat_of=None, ridge=0.0, ridge_f=40, cap_start=True):
    """tube along path(t)->Vector (XZ plane), radius(t); ends in a point; rings are ellipses (ratio = depth/width)"""
    bm = bmesh.new()
    rings = []
    for i in range(n + 1):
        t = i / n
        c = path(t)
        tan = (path(min(1, t + 0.01)) - path(max(0, t - 0.01))).normalized()
        side = tan.cross(Vector((0, 1, 0))).normalized()   # in-plane normal
        depth = Vector((0, 1, 0))
        r = radius(t) * (1 + ridge * math.sin(t * ridge_f))
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            ring.append(bm.verts.new(c + side * (math.cos(a) * r) + depth * (math.sin(a) * r * ratio)))
        rings.append(ring)
    for i in range(n):
        for k in range(segs):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
            if mat_of:
                f.material_index = mat_of((i + 0.5) / n)
    if cap_start:
        bm.faces.new(rings[0][::-1]).material_index = mat_of(0) if mat_of else 0
    tip = bm.verts.new(path(1.0))
    for k in range(segs):
        f = bm.faces.new((rings[n][k], rings[n][(k + 1) % segs], tip))
        if mat_of:
            f.material_index = mat_of(1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def blob(bm, center, rad, sq=(1, 1, 1), sub=2, seed=None, jitter=0.0, flat=False):
    r = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=rad)
    vs = r["verts"]
    rnd = random.Random(seed)
    for v in vs:
        if jitter:
            v.co *= 1 + rnd.uniform(-jitter, jitter)
        v.co = Vector((v.co.x * sq[0], v.co.y * sq[1], v.co.z * sq[2])) + Vector(center)
    return vs


# ---------------------------------------------------------------- materials
IVORY = mat("ivory", lin((240, 226, 190)), rough=0.38, coat=0.35, sss=0.2)
IVORY_ROOT = mat("ivory_root", lin((170, 128, 92)), rough=0.6)
GEL = mat("gel", lin((70, 170, 255)), rough=0.04, trans=0.85, emit=lin((60, 160, 255)), emit_k=0.5, coat=1.0, ior=1.38)
GEL_DEEP = mat("gel_deep", lin((40, 110, 230)), rough=0.05, trans=0.6, emit=lin((40, 110, 255)), emit_k=0.6, coat=1.0)
BUBBLE = mat("bubble", lin((190, 235, 255)), rough=0.03, trans=0.8, emit=lin((170, 230, 255)), emit_k=1.2, coat=1.0)
LEAF_A = mat("leaf_a", lin((110, 205, 70)), rough=0.45, sss=0.4, coat=0.15)
LEAF_B = mat("leaf_b", lin((70, 165, 60)), rough=0.5, sss=0.3)
VEIN = mat("vein", lin((200, 240, 140)), rough=0.5)
STEM = mat("stem", lin((90, 170, 60)), rough=0.5)
CLAW_BASE = mat("claw_base", lin((205, 170, 120)), rough=0.4, coat=0.3)
CLAW_DARK = mat("claw_dark", lin((52, 36, 32)), rough=0.22, coat=0.8)
CLAW_MID = mat("claw_mid", lin((105, 72, 50)), rough=0.3, coat=0.6)
STONE = mat("stone", lin((86, 100, 104)), rough=0.8)
STONE_DK = mat("stone_dk", lin((56, 66, 72)), rough=0.85)
CORE = mat("core", lin((120, 255, 140)), rough=0.06, trans=0.4, emit=lin((90, 255, 120)), emit_k=5.0, coat=1.0)
MOSS = mat("moss", lin((95, 165, 55)), rough=0.9, sss=0.3)
MOSS_DK = mat("moss_dk", lin((55, 120, 45)), rough=0.9)
MOTE = mat("mote", lin((190, 255, 190)), emit=lin((170, 255, 170)), emit_k=8.0)


# ---------------------------------------------------------------- objects (each ~2 units)
def make_horn():
    r = empty("ICON_hare_horn")
    path = lambda t: Vector((0.75 * t ** 2.0 - 0.2, 0, -0.95 + 1.9 * t))
    bm = sweep(path, lambda t: 0.34 * (1 - t) ** 0.85 + 0.01, segs=18, n=36, ratio=0.95,
               mat_of=lambda t: 1 if t < 0.1 else 0, ridge=0.045, ridge_f=46)
    mesh_obj("horn", bm, [IVORY, IVORY_ROOT], r, smooth=True)
    r.rotation_euler = (0, math.radians(-14), math.radians(-10))
    return r


def make_gel():
    r = empty("ICON_slime_gel")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        spread = 1 + 0.38 * max(0.0, -z)
        v.co.x *= spread * 0.95
        v.co.y *= spread * 0.95
        if z > 0.15:   # soft drip point on top
            k = (z - 0.15) / 0.85
            t = (1 - k) ** 1.3
            v.co.x *= 0.25 + 0.75 * t
            v.co.y *= 0.25 + 0.75 * t
            v.co.z = 0.15 + k * 1.05
            v.co.x += 0.18 * k * k
        else:
            v.co.z = z * 0.72 + (0.15 if z > 0 else 0) * 0
    mesh_obj("body", bm, GEL, r, smooth=True)
    # puddle + side droplet
    bm = bmesh.new()
    blob(bm, (0.15, 0.05, -0.74), 1.0, sq=(1.45, 1.2, 0.09), sub=3)
    mesh_obj("puddle", bm, GEL_DEEP, r, smooth=True)
    bm = bmesh.new()
    blob(bm, (1.12, -0.28, -0.62), 0.2, sq=(1, 1, 0.75), sub=2)
    mesh_obj("drop", bm, GEL, r, smooth=True)
    # bubbles inside
    for i, (x, y, z, s) in enumerate(((-0.25, -0.2, -0.1, 0.17), (0.2, -0.1, 0.25, 0.11), (0.28, -0.25, -0.35, 0.09), (-0.05, 0.0, 0.5, 0.07))):
        bm = bmesh.new()
        blob(bm, (x, y, z), s, sub=2)
        mesh_obj(f"bubble{i}", bm, BUBBLE, r, smooth=True)
    r.location.z = 0.1
    return r


def leaf(name, length, width, fold, curl, mats, parent, loc, rot):
    """a pointed leaf: grid with a folded midrib, curled tip, thickened"""
    bm = bmesh.new()
    nu, nv = 9, 14
    grid = []
    for j in range(nv + 1):
        v = j / nv
        w = width * math.sin(math.pi * min(1, v ** 0.7)) ** 0.9 + 0.004
        row = []
        for i in range(nu + 1):
            u = (i / nu) * 2 - 1
            x = u * w
            y = v * length
            z = abs(u) * w * fold - curl * v * v * length * 0.35
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    ob = mesh_obj(name, bm, mats, parent, smooth=True)
    sol = ob.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.045
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def make_sprout():
    r = empty("ICON_sprout_leaf")
    bm = sweep(lambda t: Vector((0.1 * math.sin(t * 2.2), 0, -0.95 + 1.0 * t)), lambda t: 0.075 * (1 - 0.35 * t) + 0.004,
               segs=8, n=10)
    mesh_obj("stem", bm, STEM, r, smooth=True)
    top = Vector((0.1 * math.sin(2.2), 0, 0.05))
    leaf("leafL", 1.35, 0.5, 0.35, 0.9, LEAF_A, r, top, (math.radians(52), 0, math.radians(62)))
    leaf("leafR", 1.2, 0.46, 0.35, 0.9, LEAF_B, r, top, (math.radians(58), 0, math.radians(-68)))
    leaf("bud", 0.6, 0.22, 0.3, 0.5, LEAF_A, r, top, (math.radians(10), 0, math.radians(-4)))
    # midribs
    for nm, (ln, ang, rx) in (("ribL", (1.25, 62, 52)), ("ribR", (1.1, -68, 58))):
        bm = sweep(lambda t, ln=ln: Vector((0, ln * t, -0.9 * 0.35 * ln * t * t * 0.0)), lambda t: 0.022 * (1 - t) + 0.003, segs=5, n=8)
        ob = mesh_obj(nm, bm, VEIN, r, smooth=True)
        ob.location = top + Vector((0, 0, 0.03))
        ob.rotation_euler = (math.radians(rx), 0, math.radians(ang))
    r.rotation_euler = (0, 0, math.radians(-8))
    return r


def make_claw():
    r = empty("ICON_bear_claw")

    def one(name, scale, loc, rot):
        R = 1.25 * scale
        path = lambda t: Vector((R * (1 - math.cos(t * 1.15)), 0, -0.95 * scale + R * math.sin(t * 1.15)))
        bm = sweep(path, lambda t: scale * (0.27 * (1 - t) ** 0.75 + 0.008), segs=16, n=34, ratio=0.7,
                   mat_of=lambda t: 0 if t < 0.2 else (1 if t < 0.45 else 2), ridge=0.03, ridge_f=30)
        ob = mesh_obj(name, bm, [CLAW_BASE, CLAW_MID, CLAW_DARK], r, smooth=True)
        ob.location = loc
        ob.rotation_euler = rot
        return ob

    one("claw_main", 1.0, (-0.3, 0, -0.1), (0, math.radians(-8), 0))
    one("claw_side", 0.78, (0.35, 0.28, -0.12), (0, math.radians(-8), math.radians(-14)))
    r.rotation_euler = (0, math.radians(-4), math.radians(-6))
    return r


def make_core():
    r = empty("ICON_moss_core")
    rnd = random.Random(7)
    bm = bmesh.new()
    vs = blob(bm, (0, 0, 0), 0.95, sq=(1.05, 0.95, 0.9), sub=2, seed=3, jitter=0.12)
    mesh_obj("rock", bm, STONE, r, smooth=False)
    # glowing core crystal bursting from the front (faceted, pointed)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.28, radius2=0.28, depth=0.55)
    for v in bm.verts:
        v.co.z += 0.0
    top = max(v.co.z for v in bm.verts)
    tip = bm.verts.new((0, 0, top + 0.38))
    tf = [f for f in bm.faces if all(abs(v.co.z - top) < 1e-6 for v in f.verts)][0]
    ring = sorted(tf.verts, key=lambda v: math.atan2(v.co.y, v.co.x))
    bmesh.ops.delete(bm, geom=[tf], context="FACES_ONLY")
    for i in range(6):
        bm.faces.new((ring[i], ring[(i + 1) % 6], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    core = mesh_obj("core", bm, CORE, r)
    core.rotation_euler = (math.radians(-100), 0, math.radians(15))     # points toward the camera (-Y)
    core.location = (-0.05, -0.62, 0.05)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.16, radius2=0.16, depth=0.35)
    top = max(v.co.z for v in bm.verts)
    tip = bm.verts.new((0, 0, top + 0.25))
    tf = [f for f in bm.faces if all(abs(v.co.z - top) < 1e-6 for v in f.verts)][0]
    ring = sorted(tf.verts, key=lambda v: math.atan2(v.co.y, v.co.x))
    bmesh.ops.delete(bm, geom=[tf], context="FACES_ONLY")
    for i in range(6):
        bm.faces.new((ring[i], ring[(i + 1) % 6], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    c2 = mesh_obj("core2", bm, CORE, r)
    c2.rotation_euler = (math.radians(-70), 0, math.radians(-30))
    c2.location = (0.3, -0.62, -0.3)
    # moss clumps on top and sides
    for i, (x, y, z, s, sq) in enumerate(((-0.35, 0.05, 0.78, 0.46, (1.2, 1, 0.55)), (0.3, -0.1, 0.72, 0.36, (1.2, 1, 0.55)),
                                          (-0.78, -0.2, 0.2, 0.3, (0.8, 1, 0.9)), (0.78, 0.0, -0.15, 0.3, (0.9, 1, 0.8)),
                                          (-0.25, -0.5, -0.62, 0.28, (1.3, 1, 0.55)), (0.05, 0.2, 0.95, 0.26, (1, 1, 0.6)))):
        bm = bmesh.new()
        blob(bm, (x, y, z), s, sq=sq, sub=2, seed=20 + i, jitter=0.18)
        mesh_obj(f"moss{i}", bm, MOSS if i % 2 == 0 else MOSS_DK, r, smooth=True)
    # floating motes
    for i, (x, y, z) in enumerate(((0.9, -0.5, 0.7), (-0.9, -0.55, 0.55), (0.55, -0.9, 0.2))):
        bm = bmesh.new()
        blob(bm, (x, y, z), 0.06, sub=1)
        mesh_obj(f"mote{i}", bm, MOTE, r, smooth=True)
    r.rotation_euler = (0, 0, math.radians(-10))
    return r


# ---- the 3 older Floor 1 materials, redone in 3D (user 2026-12-03: remove the old flat icons)
TUSK_TIP = mat("tusk_tip", lin((236, 222, 178)), rough=0.35, coat=0.35)
TUSK_MID = mat("tusk_mid", lin((196, 166, 104)), rough=0.45, coat=0.25)
TUSK_ROT = mat("tusk_rot", lin((92, 82, 52)), rough=0.8)
SPORE_CAP = mat("spore_cap", lin((120, 80, 190)), rough=0.45, sss=0.3, coat=0.3)
SPORE_GLOW = mat("spore_glow", lin((60, 230, 110)), rough=0.1, trans=0.2, emit=lin((40, 230, 90)), emit_k=1.4, coat=1.0)
SPORE_SPOT = mat("spore_spot", lin((235, 235, 210)), rough=0.5)
PELT = mat("pelt", lin((120, 128, 142)), rough=0.95, sss=0.1)
PELT_DK = mat("pelt_dk", lin((70, 76, 90)), rough=0.95)
PELT_HIDE = mat("pelt_hide", lin((92, 70, 60)), rough=0.8)
THORN = mat("thorn", lin((48, 40, 38)), rough=0.3, coat=0.6)


def make_tusk():
    r = empty("ICON_boar_tusk")

    def one(name, scale, loc, rot):
        R = 1.0 * scale
        path = lambda t: Vector((R * (1 - math.cos(t * 1.55)), 0, -0.9 * scale + R * math.sin(t * 1.55)))
        bm = sweep(path, lambda t: scale * (0.3 * (1 - t) ** 0.7 + 0.01), segs=16, n=34, ratio=0.9,
                   mat_of=lambda t: 0 if t < 0.16 else (1 if t < 0.5 else 2), ridge=0.025, ridge_f=26)
        ob = mesh_obj(name, bm, [TUSK_ROT, TUSK_MID, TUSK_TIP], r, smooth=True)
        ob.location = loc
        ob.rotation_euler = rot
        return ob

    one("tusk_main", 1.0, (-0.45, 0, -0.05), (0, 0, 0))
    one("tusk_small", 0.7, (0.5, 0.3, -0.2), (0, 0, math.radians(8)))
    r.rotation_euler = (0, 0, math.radians(-6))
    return r


def make_spore():
    r = empty("ICON_spore")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    for v in list(bm.verts):
        v.co.z = max(v.co.z, 0.0) * 0.6 if v.co.z > 0 else v.co.z * 0.05
        v.co.x *= 0.72
        v.co.y *= 0.72
        v.co.z *= 0.8
    mesh_obj("cap", bm, SPORE_CAP, r, smooth=True)
    for i, (x, y, s) in enumerate(((-0.25, -0.2, 0.15), (0.22, -0.3, 0.12), (0.0, -0.45, 0.1), (0.4, 0.05, 0.1))):
        bm = bmesh.new()
        blob(bm, (x, y, 0.4 * (1 - (x * x + y * y) / 0.55) + 0.05), s, sq=(1, 1, 0.5), sub=2)
        mesh_obj(f"spot{i}", bm, SPORE_SPOT, r, smooth=True)
    for i, (x, y, z, s) in enumerate(((0.0, -0.1, 0.95, 0.26), (-0.5, -0.2, 0.8, 0.16), (0.52, -0.25, 0.9, 0.18),
                                      (-0.18, -0.3, 1.4, 0.11), (0.32, -0.1, 1.35, 0.08), (-0.72, -0.3, 1.2, 0.07))):
        bm = bmesh.new()
        blob(bm, (x, y, z), s, sub=2)
        mesh_obj(f"orb{i}", bm, SPORE_GLOW, r, smooth=True)
    r.location.z = -0.7
    return r


def make_pelt():
    r = empty("ICON_wolf_pelt")
    rnd = random.Random(11)
    bm = bmesh.new()
    n = 22
    outline = []
    for k in range(n):
        a = 2 * math.pi * k / n
        rr = 1.0 + 0.16 * math.sin(3 * a + 0.5) + rnd.uniform(-0.07, 0.07)
        outline.append((rr * math.cos(a) * 1.1, rr * math.sin(a) * 0.85))
    hide_verts = [bm.verts.new((x, y, 0)) for x, y in outline]
    bm.faces.new(hide_verts)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    ob = mesh_obj("hide", bm, PELT_HIDE, r)
    sol = ob.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.1
    # fur: many small tapered tufts over the top, longer at the edge, with a few dark thorn spikes
    bm = bmesh.new()
    for i in range(900):
        a = rnd.uniform(0, 2 * math.pi)
        rad = math.sqrt(rnd.uniform(0, 1)) * 0.98
        x, y = rad * math.cos(a) * 1.05, rad * math.sin(a) * 0.82
        h = 0.14 + 0.1 * rad + rnd.uniform(0, 0.06)
        base = Vector((x, y, 0.06))
        lean = Vector((rnd.uniform(-0.05, 0.05) + 0.03, rnd.uniform(-0.12, 0.0), 0))
        c = bmesh.ops.create_cone(bm, cap_ends=False, segments=4, radius1=0.075, radius2=0.004, depth=h)
        for v in c["verts"]:
            t = (v.co.z / h) + 0.5
            v.co = Vector((v.co.x, v.co.y, 0)) + base + lean * t * t + Vector((0, 0, t * h))
    mesh_obj("fur", bm, PELT, r, smooth=True)
    bm = bmesh.new()
    for i, (x, y) in enumerate(((-0.55, -0.1), (-0.15, 0.2), (0.3, -0.15), (0.65, 0.12), (0.05, -0.4))):
        c = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.07, radius2=0.004, depth=0.36)
        for v in c["verts"]:
            v.co = Vector((v.co.x + x, v.co.y + y, v.co.z + 0.3 + 0.1 * (i % 2)))
    mesh_obj("thorns", bm, THORN, r, smooth=True)
    r.rotation_euler = (math.radians(72), 0, math.radians(-12))
    return r


# ---------------------------------------------------------------- Floor 2 materials (2026-12-09)
WART = mat("wart", lin((104, 148, 62)), rough=0.35, sss=0.35, coat=0.5)
WART_TIP = mat("wart_tip", lin((214, 190, 96)), rough=0.3, sss=0.4, coat=0.6)
WART_UNDER = mat("wart_under", lin((226, 208, 140)), rough=0.5, sss=0.3)
LGEL = mat("lgel", lin((196, 52, 92)), rough=0.04, trans=0.6, emit=lin((150, 30, 70)), emit_k=0.4, coat=1.0, ior=1.38)
LGEL_DK = mat("lgel_dk", lin((88, 36, 100)), rough=0.06, trans=0.4, coat=1.0)
MIST = mat("mist", lin((120, 188, 240)), rough=0.08, trans=0.55, emit=lin((70, 165, 235)), emit_k=0.45, coat=1.0, ior=1.2)
MIST_CORE = mat("mist_core", lin((225, 250, 255)), emit=lin((170, 240, 255)), emit_k=1.8)
SCALE_A = mat("scale_a", lin((92, 136, 86)), rough=0.3, coat=0.8)
SCALE_B = mat("scale_b", lin((58, 94, 68)), rough=0.35, coat=0.7)
SCALE_RIM = mat("scale_rim", lin((206, 184, 118)), metal=0.4, rough=0.35)
POD = mat("pod", lin((150, 66, 128)), rough=0.5, sss=0.35, coat=0.3)
POD_GLOW = mat("pod_glow", lin((190, 235, 60)), rough=0.15, emit=lin((160, 230, 40)), emit_k=1.5, coat=0.8)
PLUME = mat("plume", lin((92, 122, 172)), rough=0.65, sss=0.2)
PLUME_DK = mat("plume_dk", lin((44, 56, 96)), rough=0.7)
PLUME_RED = mat("plume_red", lin((200, 64, 70)), rough=0.6, sss=0.2)
QUILL = mat("quill", lin((236, 236, 240)), rough=0.35, coat=0.4)
CLAY = mat("clay", lin((132, 92, 60)), rough=0.6, coat=0.25)
CLAY_DK = mat("clay_dk", lin((86, 58, 40)), rough=0.5, coat=0.4)
PETAL = mat("petal", lin((250, 158, 194)), rough=0.5, sss=0.4)
FIN = mat("fin", lin((172, 92, 250)), rough=0.25, trans=0.25, emit=lin((120, 60, 220)), emit_k=0.4, coat=0.8)
FIN_RIB = mat("fin_rib", lin((52, 40, 92)), rough=0.4, coat=0.5)
VOLT = mat("volt", lin((255, 220, 50)), rough=0.2, emit=lin((255, 210, 30)), emit_k=4.0)


def ball(r, name, center, rad, m, sq=(1, 1, 1), sub=2, jitter=0.0, seed=1, smooth=True):
    bm = bmesh.new()
    blob(bm, center, rad, sq=sq, sub=sub, jitter=jitter, seed=seed)
    return mesh_obj(name, bm, m, r, smooth=smooth)


def make_wart():
    r = empty("ICON_toad_wart")
    ball(r, "body", (0, 0, 0), 0.9, WART, sq=(1.15, 1.0, 0.8), sub=3, jitter=0.03)
    ball(r, "under", (0, -0.05, -0.38), 0.72, WART_UNDER, sq=(1.15, 1.05, 0.55), sub=3)
    for i, (x, y, z, s) in enumerate(((-0.35, -0.6, 0.38, 0.27), (0.38, -0.62, 0.2, 0.2), (0.05, -0.3, 0.68, 0.22),
                                      (0.6, -0.15, 0.48, 0.17), (-0.72, -0.35, 0.05, 0.16), (-0.5, 0.1, 0.62, 0.18), (0.1, -0.84, -0.02, 0.12))):
        ball(r, "w%d" % i, (x, y, z), s, WART)
        ball(r, "t%d" % i, (x * 1.13, y * 1.13 - 0.03, z * 1.13 + 0.03), s * 0.55, WART_TIP)
    return r


def make_leech_slime():
    r = make_gel()
    r.name = "ICON_leech_slime"
    for ob in r.children:
        ob.data.materials[0] = LGEL_DK if ob.name.startswith("puddle") else (BUBBLE if ob.name.startswith("bubble") else LGEL)
    r.rotation_euler = (0, math.radians(-10), 0)
    return r


def make_mist():
    r = empty("ICON_mist_essence")
    ball(r, "orb", (0, 0, 0), 0.72, MIST, sub=3)
    ball(r, "core", (0, 0, 0), 0.24, MIST_CORE)
    for k, (turn, h) in enumerate(((0.0, -0.45), (2.6, 0.2))):
        path = lambda t, turn=turn, h=h: Vector(((1.08 - 0.25 * t) * math.cos(turn + 3.6 * t), (1.08 - 0.25 * t) * math.sin(turn + 3.6 * t), h + 0.7 * t))
        mesh_obj("swirl%d" % k, sweep(path, lambda t: 0.12 * math.sin(math.pi * min(0.97, t + 0.03)) + 0.004, segs=10, n=40), MIST, r, smooth=True)
    for i, (x, y, z, s) in enumerate(((0.7, -0.5, 0.75, 0.09), (-0.85, -0.4, 0.5, 0.07), (-0.5, -0.7, -0.75, 0.06))):
        ball(r, "m%d" % i, (x, y, z), s, MIST_CORE, sub=1)
    return r


def scale_one(r, name, loc, size, m, tilt):
    bm = bmesh.new()
    n = 24
    ring, inner = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        x, z = math.sin(a), math.cos(a)
        tip = 1 + 0.35 * max(0.0, -z) ** 4
        ring.append(bm.verts.new((x * 0.72 * size, 0, z * size * tip)))
        inner.append(bm.verts.new((x * 0.58 * size, -0.1 * size, z * size * 0.82 * tip)))
    ridge = bm.verts.new((0, -0.3 * size, -0.1 * size))
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((ring[k], ring[j], inner[j], inner[k])).material_index = 1
        bm.faces.new((inner[k], inner[j], ridge)).material_index = 0
    bm.faces.new(ring[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, [m, SCALE_RIM], r)
    ob.location = loc
    ob.rotation_euler = (0, math.radians(tilt), 0)
    return ob


def make_scale():
    r = empty("ICON_lurker_scale")
    for i, (x, y, z, sz, m, tilt) in enumerate(((-0.52, 0.45, 0.5, 0.62, SCALE_B, 22), (0.52, 0.45, 0.5, 0.62, SCALE_B, -22),
                                                (0.0, -0.1, -0.2, 0.82, SCALE_A, 0))):
        scale_one(r, "s%d" % i, (x, y, z), sz, m, tilt)
        mesh_obj("keel%d" % i, sweep(lambda t, x=x, y=y, z=z, sz=sz: Vector((x, y - (0.2 + 0.16 * math.sin(math.pi * t)) * sz, z + (0.6 - 1.5 * t) * sz)),
                                     lambda t, sz=sz: (0.09 * math.sin(math.pi * min(0.96, t + 0.04)) + 0.004) * sz, segs=8, n=14),
                 SCALE_RIM, r, smooth=True)
    return r


def make_bloat_spore():
    r = empty("ICON_bloat_spore")
    ball(r, "pod", (0, 0, -0.1), 0.8, POD, sq=(1.05, 1, 0.95), sub=3, jitter=0.05)
    for i in range(7):
        a = 2 * math.pi * i / 7
        ball(r, "lip%d" % i, (0.33 * math.cos(a), 0.33 * math.sin(a) - 0.1, 0.62), 0.17, POD, sq=(1, 1, 1.25))
    for i, (x, y, z, s) in enumerate(((0, -0.1, 0.75, 0.27), (-0.3, -0.3, 1.1, 0.15), (0.34, -0.2, 1.15, 0.17), (0.05, -0.2, 1.45, 0.1),
                                      (-0.55, -0.62, -0.1, 0.13), (0.45, -0.68, 0.1, 0.16), (0.1, -0.78, -0.42, 0.11), (0.8, -0.2, 0.75, 0.08))):
        ball(r, "g%d" % i, (x, y, z), s, POD_GLOW)
    r.location.z = -0.25
    return r


def make_plume():
    r = empty("ICON_stalker_plume")
    up = math.radians(90)
    leaf("vane", 2.0, 0.4, 0.18, 0.25, PLUME, r, (0, 0, -0.85), (up, 0, 0))
    leaf("vaneB", 1.45, 0.27, 0.18, 0.25, PLUME_DK, r, (0.05, 0.14, -0.7), (up, math.radians(17), 0))
    leaf("tip", 0.62, 0.17, 0.2, 0.2, PLUME_RED, r, (0, -0.07, 0.62), (up, 0, 0))
    mesh_obj("quill", sweep(lambda t: Vector((0.04 * math.sin(3 * t), -0.1, -1.35 + 2.4 * t)), lambda t: 0.055 * (1 - t) + 0.006,
                            segs=8, n=24), QUILL, r, smooth=True)
    r.rotation_euler = (0, math.radians(32), 0)
    return r


def make_clay():
    r = empty("ICON_bog_clay")
    ball(r, "lump", (0, 0, 0), 0.9, CLAY, sq=(1.15, 0.95, 0.78), sub=2, jitter=0.13, seed=5, smooth=False)
    ball(r, "lump2", (0.75, -0.25, -0.35), 0.42, CLAY_DK, sq=(1, 1, 0.8), sub=2, jitter=0.15, seed=9, smooth=False)
    ball(r, "puddle", (0.05, -0.05, -0.64), 1.0, CLAY_DK, sq=(1.4, 1.15, 0.1), sub=3, jitter=0.05, seed=3)
    for i, (x, y, z, s) in enumerate(((-0.45, 0.0, 0.62, 0.34), (0.05, 0.15, 0.7, 0.24))):
        ball(r, "moss%d" % i, (x, y, z), s, MOSS if i == 0 else MOSS_DK, sq=(1.25, 1, 0.5), jitter=0.2, seed=30 + i)
    for i in range(5):
        a = 2 * math.pi * i / 5
        ball(r, "p%d" % i, (-0.42 + 0.14 * math.cos(a), -0.16 + 0.14 * math.sin(a), 0.83), 0.12, PETAL, sq=(1, 1, 0.45))
    ball(r, "pc", (-0.42, -0.16, 0.87), 0.07, WART_TIP)
    return r


def make_volt_gill():
    r = empty("ICON_volt_gill")
    for i, ang in enumerate((-62, -31, 0, 31, 62)):
        ln = 1.65 - 0.22 * abs(i - 2)
        a = math.radians(ang)
        leaf("fin%d" % i, ln, 0.3, 0.2, 0.15, FIN, r, (0, 0.03 * abs(i - 2), -0.7), (math.radians(90), a, 0))
        mesh_obj("rib%d" % i, sweep(lambda t, a=a, ln=ln: Vector((math.sin(a) * ln * t, -0.09, -0.7 + math.cos(a) * ln * t)),
                                    lambda t: 0.05 * (1 - t) + 0.006, segs=6, n=8), FIN_RIB, r, smooth=True)
    ball(r, "root", (0, 0, -0.75), 0.3, FIN_RIB, sq=(1.3, 0.9, 0.8))
    pts = [(-0.75, 0.95), (-0.25, 0.4), (-0.48, 0.34), (0.1, -0.35)]
    for k in range(3):
        a, b = Vector((pts[k][0], -0.45, pts[k][1])), Vector((pts[k + 1][0], -0.45, pts[k + 1][1]))
        mesh_obj("bolt%d" % k, sweep(lambda t, a=a, b=b: a.lerp(b, t), lambda t, k=k: 0.075 * (1 - t * (0.9 if k == 2 else 0.2)),
                                     segs=6, n=6), VOLT, r)
    return r


ICONS = {"mat_boar_tusk": make_tusk, "mat_spore": make_spore, "mat_wolf_pelt": make_pelt,
         "mat_hare_horn": make_horn, "mat_slime_gel": make_gel, "mat_sprout_leaf": make_sprout,
         "mat_bear_claw": make_claw, "mat_moss_core": make_core,
         "mat_toad_wart": make_wart, "mat_leech_slime": make_leech_slime, "mat_mist_essence": make_mist,
         "mat_lurker_scale": make_scale, "mat_bloat_spore": make_bloat_spore, "mat_stalker_plume": make_plume,
         "mat_bog_clay": make_clay, "mat_volt_gill": make_volt_gill}
if ONLY:
    ICONS = {k: v for k, v in ICONS.items() if k in ONLY}
roots = {k: fn() for k, fn in ICONS.items()}
for i, rt in enumerate(roots.values()):
    rt.location.x += i * 6

# ---------------------------------------------------------------- render setup
try:
    sc.render.engine = "CYCLES"
except TypeError:
    pass
sc.cycles.samples = 96
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
try:
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
except Exception:
    pass
if not sc.world:
    sc.world = bpy.data.worlds.new("MI_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.36, 0.45, 1)
bg.inputs[1].default_value = 0.6

cam_data = bpy.data.cameras.new("MI_cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("MI_cam", cam_data)
COLL.objects.link(cam)
sc.camera = cam


def light(name, kind, energy, color, size=1.0):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


key = light("MI_key", "AREA", 330, (1.0, 0.96, 0.9), 3.5)
rim = light("MI_rim", "AREA", 220, (0.75, 0.85, 1.0), 1.5)
fill = light("MI_fill", "AREA", 50, (0.8, 0.85, 1.0), 3.0)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3)
catcher = mesh_obj("MI_shadow", bm, mat("catch", (1, 1, 1)))
catcher.is_shadow_catcher = True


def aim(ob, target):
    d = (target - ob.location).normalized()
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


for name, rt in roots.items():
    for other in roots.values():
        hide = other is not rt
        for ob in [other] + list(other.children_recursive):
            ob.hide_render = hide
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in rt.children_recursive if ob.type in ("MESH", "CURVE") for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    size = max(hi - lo)
    cam.location = c + Vector((-0.55, -1.0, 0.42)).normalized() * 8
    aim(cam, c)
    cam_data.ortho_scale = size * 1.1
    key.location = c + Vector((-2.4, -2.0, 5.2))
    aim(key, c)
    rim.location = c + Vector((2.6, 2.6, 1.2))
    aim(rim, c)
    fill.location = c + Vector((2.5, -3.0, -0.5))
    aim(fill, c)
    catcher.location = (c.x, c.y, lo.z - 0.02)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("rendered", name)
for rt in roots.values():
    for ob in [rt] + list(rt.children_recursive):
        ob.hide_render = False
print("[MatIcons3D] done ->", OUT)
