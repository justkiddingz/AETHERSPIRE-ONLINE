"""FLOOR 1 MONSTER MATERIALS - new set (user 2026-12-09: "ปั้น model วัตถุดิบ monster floor1 ใหม่").
Style = the hand-drawn anime cel look the user picked for the enhance anvil (flat paint tones + painted highlight band + ink outline),
3/4 orthographic view, key light top-left. One model per material, in a 4 x 2 sheet:
  mat_bear_claw (Thornback Bear)   mat_spore (Capshroom)      mat_hare_horn (Hornhare)   mat_moss_core (Mossguard)
  mat_boar_tusk (Rotboar)          mat_slime_gel (Slime)      mat_sprout_leaf (Sproutling) mat_wolf_pelt (Thornwolf)
Run in Blender:  exec(open(r"C:/Users/taego/Desktop/AETHERSPIRE ONLINE/Assets/Blender/scripts/mat_f1_anime.py", encoding="utf-8").read())
Preview sheet -> Assets/Blender/Loot/v3_anime/sheet.png.  Objects are named <mat id>__<part> and parented to an Empty "<mat id>".
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

REPO = r"C:/Users/taego/Desktop/AETHERSPIRE ONLINE"
OUT = REPO + "/Assets/Blender/Loot/v3_anime"
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)
rng = random.Random(11)


# ----------------------------------------------------------------------------- toon material (3 paint tones + highlight band)
def toon(name, shadow, mid, light, hi=None, steps=(0.38, 0.72), emit=None, paint=0.035):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if emit:  # glowing parts: flat bright colour, a bit of ramp so it still reads as a gem
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*emit, 1)
        em.inputs["Strength"].default_value = 2.2
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return m
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(s2r.outputs["Color"], bw.inputs["Color"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.0
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ma = nt.nodes.new("ShaderNodeMath")
    ma.operation = "MULTIPLY_ADD"
    ma.inputs[1].default_value = paint
    ma.inputs[2].default_value = -paint * 0.5
    nt.links.new(noise.outputs["Fac"], ma.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "ADD"
    nt.links.new(bw.outputs["Val"], ad.inputs[0])
    nt.links.new(ma.outputs["Value"], ad.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*shadow, 1)
    e1 = el.new(steps[0])
    e1.color = (*mid, 1)
    e2 = el.new(steps[1])
    e2.color = (*light, 1)
    if hi:
        e3 = el.new(0.93)
        e3.color = (*hi, 1)
    nt.links.new(ad.outputs["Value"], ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def tone(base, k=(0.42, 1.0, 1.28)):
    return tuple(tuple(min(1.0, c * f) for c in base) for f in k)


def tm(name, hexc, hi=None, shade=(0.42, 1.0, 1.28)):
    s, m_, l = tone(rgb(hexc), shade)
    return toon(name, s, m_, l, hi=hi)


# ----------------------------------------------------------------------------- geometry helpers
def finish(o, mat, parent, smooth=True):
    o.data.materials.append(mat)
    o.parent = parent
    if smooth:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.shade_smooth()
        o.select_set(False)
    return o


def prim(kind, name, mat, parent, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), **kw):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=kw.get("seg", 24), ring_count=kw.get("ring", 14), location=loc, rotation=rot)
    elif kind == "ico":
        bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=kw.get("sub", 1), location=loc, rotation=rot)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=kw.get("seg", 16), radius1=kw.get("r1", 1), radius2=kw.get("r2", 0), depth=kw.get("depth", 1), location=loc, rotation=rot)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=kw.get("seg", 16), radius=1, depth=kw.get("depth", 1), location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    return finish(o, mat, parent, kw.get("smooth", True))


def arc_tube(name, mat, parent, r0, r1, R, deg, t0=0.0, t1=1.0, segs=28, ring=14, ridges=0, amp=0.0, tip_round=False):
    """a tapered curved tube (claw / tusk / horn): arc of radius R spanning `deg`, radius r0 -> r1, in the XZ plane, between t0..t1."""
    bm = bmesh.new()
    rings = []
    n = max(2, int(segs * (t1 - t0)) + 1)
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n - 1)
        a = math.radians(deg) * t
        cx, cz = R * (1 - math.cos(a)), R * math.sin(a)  # grows upward (+Z), curls toward +X
        nx, nz = math.cos(a), -math.sin(a)  # ring normal in plane
        r = r0 + (r1 - r0) * t
        if ridges:
            r *= 1 + amp * math.sin(t * ridges * math.tau)
        pts = []
        for k in range(ring):
            ph = math.tau * k / ring
            rr = r
            pts.append(bm.verts.new((cx + rr * math.cos(ph) * nx, rr * math.sin(ph), cz + rr * math.cos(ph) * nz)))
        rings.append(pts)
    for i in range(len(rings) - 1):
        for k in range(ring):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % ring], rings[i + 1][(k + 1) % ring], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return finish(o, mat, parent)


def holder(mid, x, y):
    e = bpy.data.objects.new(mid, None)
    sc.collection.objects.link(e)
    e.location = (x, y, 0)
    return e


# ----------------------------------------------------------------------------- the eight materials
def bear_claw(h, mid):
    dark = tm(mid + "_dark", "#2b2430", hi=(0.75, 0.72, 0.85))
    pale = tm(mid + "_pale", "#d8c9a6", hi=(1, 1, 0.92))
    for i, (dx, rz, sc_) in enumerate(((-0.95, 10, 1.0), (0.0, 0, 1.15), (0.95, -10, 1.0))):
        g = bpy.data.objects.new(f"{mid}_c{i}", None)
        sc.collection.objects.link(g)
        g.parent = h
        g.location = (dx, 0, 0)
        g.rotation_euler = (0, math.radians(rz), 0)
        g.scale = (sc_, sc_, sc_)
        arc_tube(mid + "__base", pale, g, 0.26, 0.3, 1.9, 14, 0.0, 0.2, 8, 14)
        arc_tube(mid + "__claw", dark, g, 0.3, 0.012, 1.9, 82, 0.0, 1.0, 30, 14)
    # fur tuft at the root
    prim("sphere", mid + "__fur", tm(mid + "_fur", "#6b4a32"), h, (0, 0, -0.06), (1.15, 0.45, 0.28))


def spore(h, mid):
    cap = tm(mid + "_cap", "#2fa89a", hi=(0.85, 1, 0.95))
    dot = tm(mid + "_dot", "#fff3c8", hi=(1, 1, 1))
    stem = tm(mid + "_stem", "#efe2c4", hi=(1, 1, 0.95))
    prim("cyl", mid + "__stem", stem, h, (0, 0, 0.55), (0.3, 0.3, 1), depth=1.1, seg=20)
    prim("sphere", mid + "__cap", cap, h, (0, 0, 1.25), (1.05, 1.05, 0.62), seg=28, ring=16)
    for i, (a, d, z, s) in enumerate(((0.3, 0.55, 1.62, 0.16), (2.2, 0.62, 1.5, 0.2), (4.0, 0.5, 1.58, 0.14), (5.2, 0.7, 1.35, 0.18), (1.2, 0.2, 1.84, 0.15))):
        prim("sphere", mid + f"__dot{i}", dot, h, (math.cos(a) * d, math.sin(a) * d, z), (s, s, s * 0.6), seg=12, ring=8)
    glow = toon(mid + "_glow", (0, 0, 0), (0, 0, 0), (0, 0, 0), emit=(0.55, 1.0, 0.7))
    for i in range(7):
        a = rng.random() * math.tau
        d = 0.5 + rng.random() * 0.7
        s = 0.07 + rng.random() * 0.07
        prim("sphere", mid + f"__spore{i}", glow, h, (math.cos(a) * d, math.sin(a) * d, 2.0 + rng.random() * 0.9), (s, s, s), seg=10, ring=6)


def hare_horn(h, mid):
    ivory = tm(mid + "_ivory", "#efe3c2", hi=(1, 1, 0.95))
    root = tm(mid + "_root", "#8a5b3a")
    arc_tube(mid + "__horn", ivory, h, 0.34, 0.015, 7.5, 24, 0.0, 1.0, 40, 16, ridges=7, amp=0.09)
    arc_tube(mid + "__root", root, h, 0.38, 0.4, 7.5, 24, 0.0, 0.1, 6, 16)
    prim("sphere", mid + "__fur", tm(mid + "_fur", "#cdbca2"), h, (0, 0, -0.08), (0.62, 0.5, 0.2))


def moss_core(h, mid):
    stone = tm(mid + "_stone", "#6f7f86", hi=(0.9, 0.97, 1))
    moss = tm(mid + "_moss", "#4aa84a", hi=(0.85, 1, 0.8))
    gem = toon(mid + "_gem", (0, 0, 0), (0, 0, 0), (0, 0, 0), emit=(0.35, 1.0, 0.55))
    o = prim("ico", mid + "__rock", stone, h, (0, 0, 0.8), (1.0, 0.9, 0.85), sub=2, smooth=False)
    for v in o.data.vertices:  # chunky, uneven stone
        f = 1 + (rng.random() - 0.5) * 0.28
        v.co *= f
    # glowing core crystal bursting out of the front
    prim("cone", mid + "__gem", gem, h, (0.1, -0.78, 0.95), (0.55, 0.55, 1.3), rot=(math.radians(100), 0, math.radians(10)), depth=0.9, seg=6, r1=1, r2=0.2, smooth=False)
    prim("cone", mid + "__gem2", gem, h, (-0.45, -0.7, 0.68), (0.36, 0.36, 1), rot=(math.radians(90), 0, math.radians(-30)), depth=0.6, seg=6, r1=1, r2=0.2, smooth=False)
    for i, (x, y, z, s) in enumerate(((0.0, 0.1, 1.55, 0.5), (0.55, 0.15, 1.35, 0.32), (-0.55, 0.25, 1.28, 0.3), (0.7, -0.35, 0.45, 0.25), (-0.65, -0.3, 0.35, 0.22))):
        prim("sphere", mid + f"__moss{i}", moss, h, (x, y, z), (s * 1.3, s, s * 0.55), seg=14, ring=8)


def boar_tusk(h, mid):
    ivory = tm(mid + "_ivory", "#ead8a0", hi=(1, 1, 0.9))
    root = tm(mid + "_root", "#5f4a2c")
    for i, (dx, rz, mirror) in enumerate(((-1.2, 10, 1), (1.2, -10, -1))):
        g = bpy.data.objects.new(f"{mid}_t{i}", None)
        sc.collection.objects.link(g)
        g.parent = h
        g.location = (dx, 0, 0)
        g.rotation_euler = (0, math.radians(rz), 0)
        g.scale = (mirror, 1, 1)
        arc_tube(mid + "__tusk", ivory, g, 0.36, 0.02, 0.95, 80, 0.0, 1.0, 34, 16)
        arc_tube(mid + "__root", root, g, 0.4, 0.42, 0.95, 80, 0.0, 0.14, 6, 16)
    prim("sphere", mid + "__gum", tm(mid + "_gum", "#8a4a58"), h, (0, 0, -0.1), (1.35, 0.5, 0.22))


def slime_gel(h, mid):
    gel = tm(mid + "_gel", "#3aa4ff", hi=(0.95, 1, 1), shade=(0.5, 1.0, 1.25))
    puddle = tm(mid + "_puddle", "#2d86e6", hi=(0.9, 1, 1))
    prim("sphere", mid + "__body", gel, h, (0, 0, 0.75), (1.0, 1.0, 0.82), seg=32, ring=18)
    prim("cone", mid + "__drop", gel, h, (0, 0, 1.55), (0.62, 0.62, 1), depth=0.9, seg=24, r1=1, r2=0.0)
    prim("cyl", mid + "__puddle", puddle, h, (0, 0, 0.04), (1.55, 1.3, 1), depth=0.08, seg=32)
    bub = tm(mid + "_bub", "#bfe6ff", hi=(1, 1, 1))
    for i, (x, y, z, s) in enumerate(((0.35, -0.55, 0.8, 0.16), (-0.4, -0.45, 0.55, 0.11), (0.1, -0.7, 1.15, 0.09))):
        prim("sphere", mid + f"__b{i}", bub, h, (x, y, z), (s, s, s), seg=14, ring=8)


def sprout_leaf(h, mid):
    leaf = tm(mid + "_leaf", "#58c94a", hi=(0.9, 1, 0.8))
    leaf2 = tm(mid + "_leaf2", "#3fae44", hi=(0.85, 1, 0.8))
    stem = tm(mid + "_stem", "#4f9a3a")
    arc_tube(mid + "__stem", stem, h, 0.07, 0.05, 2.6, 28, 0.0, 1.0, 14, 10)
    prim("sphere", mid + "__leafA", leaf, h, (-0.75, 0, 1.55), (0.95, 0.07, 0.42), rot=(0, math.radians(-25), math.radians(8)), seg=24, ring=12)
    prim("sphere", mid + "__leafB", leaf2, h, (0.75, 0.05, 1.7), (0.95, 0.07, 0.42), rot=(0, math.radians(28), math.radians(-6)), seg=24, ring=12)
    prim("sphere", mid + "__soil", tm(mid + "_soil", "#6a4a32"), h, (0, 0, 0.0), (0.5, 0.42, 0.14))


def wolf_pelt(h, mid):
    hide = tm(mid + "_hide", "#6b4a32")
    fur = tm(mid + "_fur", "#9aa6b8", hi=(0.95, 0.98, 1), shade=(0.7, 1.0, 1.2))
    fur2 = tm(mid + "_fur2", "#c4ccd8", hi=(1, 1, 1), shade=(0.75, 1.0, 1.15))
    thorn = tm(mid + "_thorn", "#f0ead8", hi=(1, 1, 1), shade=(0.7, 1.0, 1.1))
    prim("sphere", mid + "__hide", hide, h, (0, 0, 0.1), (1.7, 1.2, 0.14), seg=28, ring=10)
    for i, (x, y, z, sx, sy, sz, rz) in enumerate(((-0.8, 0.1, 0.4, 0.75, 0.6, 0.3, 20), (0.0, -0.3, 0.42, 0.8, 0.6, 0.32, -15), (0.85, 0.0, 0.4, 0.7, 0.6, 0.3, 10),
                                                   (-0.35, 0.45, 0.5, 0.7, 0.5, 0.3, -25), (0.4, 0.5, 0.5, 0.7, 0.5, 0.28, 18), (0.0, 0.1, 0.62, 0.8, 0.55, 0.3, 0))):
        prim("sphere", mid + f"__tuft{i}", fur if i % 2 else fur2, h, (x, y, z), (sx, sy, sz), rot=(0, 0, math.radians(rz)), seg=16, ring=10)
    for i in range(5):
        prim("cone", mid + f"__thorn{i}", thorn, h, (-0.95 + i * 0.48, 0.05, 0.95), (0.16, 0.16, 1), rot=(0, math.radians(-12 + i * 6), 0), depth=0.75, seg=6, r1=1, r2=0.0, smooth=False)


ITEMS = [("mat_bear_claw", bear_claw), ("mat_spore", spore), ("mat_hare_horn", hare_horn), ("mat_moss_core", moss_core),
         ("mat_boar_tusk", boar_tusk), ("mat_slime_gel", slime_gel), ("mat_sprout_leaf", sprout_leaf), ("mat_wolf_pelt", wolf_pelt)]
SP = 4.2
for i, (mid, fn) in enumerate(ITEMS):
    h = holder(mid, (i % 4) * SP, -(i // 4) * SP)
    fn(h, mid)

# ----------------------------------------------------------------------------- stage: backdrop, light, camera, ink lines
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.04, 0.06, 0.14, 1)
bg.inputs["Strength"].default_value = 1.0
sun_d = bpy.data.lights.new("Key", "SUN")
sun_d.energy = 3.0
sun = bpy.data.objects.new("Key", sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))  # from the top-left-front

cd = bpy.data.cameras.new("Cam")
cd.type, cd.ortho_scale = "ORTHO", 19.0
cam = bpy.data.objects.new("Cam", cd)
sc.collection.objects.link(cam)
ctr = Vector((1.5 * SP, -SP / 2, 0.9))
cam.location = ctr + Vector((5.0, -14.0, 9.0))
cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1800, 900
sc.view_settings.view_transform = "Standard"
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        continue
try:
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = 2.0
    for vl in sc.view_layers:
        vl.use_freestyle = True
        ls = vl.freestyle_settings.linesets[0]
        ls.linestyle.color = (0.07, 0.04, 0.06)
        ls.linestyle.thickness = 2.0
        vl.freestyle_settings.crease_angle = 2.2
except Exception as e:
    print("freestyle:", e)
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT + "/sheet.png"
bpy.ops.render.render(write_still=True)
print("mat_f1_anime ready")


# ----------------------------------------------------------------------------- per-item transparent icons (256 px)
ICON_DIR = REPO + "/Assets/Icons/Items/Mats_v3"
os.makedirs(ICON_DIR, exist_ok=True)
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 256
cd.ortho_scale = 4.6
def _kids(o):
    for c in o.children_recursive:
        yield c
    yield o
for i, (mid, _) in enumerate(ITEMS):
    for ob in sc.objects:
        if ob.type == "MESH":
            ob.hide_render = True
    h = bpy.data.objects[mid]
    for c in h.children_recursive:
        c.hide_render = False
    pts = [o.matrix_world @ Vector(v) for o in h.children_recursive if o.type == "MESH" for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi_ = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c0 = (lo + hi_) / 2
    cam.location = c0 + Vector((3.2, -6.4, 4.6))
    cam.rotation_euler = (c0 - cam.location).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = max(0.8, (hi_ - lo).length * 0.9)
    sc.render.filepath = ICON_DIR + "/" + mid + ".png"
    bpy.ops.render.render(write_still=True)
for ob in sc.objects:
    ob.hide_render = False
print("icons done")
