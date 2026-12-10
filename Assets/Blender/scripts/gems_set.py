"""
Aetherspire - GEM SET (plan 2026-12-10, `docs/claude-memory/project-gem-socket-plan.md`): 12 gem types x 7 tiers (T1-T7 = floor 1-7).
Attack gems (weapon): Might, Precision, Ruin, Swift, Pierce.  Defence gems (armour): Vitality, Bulwark, Mirage, Aegis, Resolve, Purity, Wellspring.
Look: TYPE = colour + cut (silhouette), TIER = richer glow + bigger + setting that grows
  T1 bare cut stone | T2 silver girdle band | T3 + 4 silver prongs | T4 gold band + 4 gold prongs | T5 + 6 prongs + gold fins
  T6 + floating halo | T7 + second halo + orbiting sparks + strongest inner glow.
Style = asset-art-direction (3/4 ortho camera, key top-left, fill front-right, cool rim behind, shadow catcher, Cycles).
Output: Assets/Blender/Gems/strip_<Type>.png (7 tiers across)  -> sheets built by gems_sheets.py (PIL).
Run in Blender: exec(open(r"<repo>/Assets/Blender/scripts/gems_set.py", encoding="utf-8").read())
Options (set before exec): GEM_ONLY = ["Might", ...] to render only some types; GEM_SAMPLES = 48.
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE"
OUT = os.path.join(REPO, "Assets", "Blender", "Gems")
os.makedirs(OUT, exist_ok=True)

# name: (hex colour, n sides, profile [(r, z)] bottom->top, squash y, girdle (r, z), tilt deg, smooth)
TYPES = {
    "Might":      ("E8382C", 6,  [(0, 0), (0.9, 0.95), (0.9, 1.05), (0.55, 1.4), (0, 1.4)], 1.0, (0.9, 1.0), 0, False),
    "Precision":  ("FFD23A", 8,  [(0, 0.1), (0.95, 0.75), (0.95, 0.85), (0.6, 1.1), (0, 1.1)], 1.0, (0.95, 0.8), 0, False),
    "Ruin":       ("A23BE6", 5,  [(0, 0), (0.55, 0.9), (0.55, 1.6), (0, 2.3)], 1.0, (0.55, 1.25), 0, False),
    "Swift":      ("38E08A", 6,  [(0, 0), (0.55, 1.0), (0.55, 1.15), (0, 2.2)], 1.0, (0.55, 1.07), 18, False),
    "Pierce":     ("8FA8C8", 6,  [(0, 0), (0.62, 1.4), (0.62, 1.6), (0.38, 1.9), (0, 1.9)], 1.0, (0.62, 1.5), 0, False),
    "Vitality":   ("FF5A8C", 10, [(0, 0), (0.35, 0.2), (0.7, 0.55), (0.9, 1.0), (0.8, 1.4), (0.45, 1.7), (0, 1.8)], 1.0, (0.9, 1.0), 0, True),
    "Bulwark":    ("E08A2B", 6,  [(0, 0.35), (0.95, 0.5), (1.0, 0.7), (0.85, 0.95), (0, 0.95)], 1.0, (1.0, 0.7), 0, False),
    "Mirage":     ("2BCFC4", 12, [(0, 0), (0.6, 0.35), (0.95, 0.75), (0.7, 1.2), (0, 1.35)], 0.62, (0.95, 0.75), 0, True),
    "Aegis":      ("3A78FF", 5,  [(0, 0.1), (0.9, 0.7), (0.9, 1.2), (0.6, 1.4), (0, 1.4)], 1.0, (0.9, 0.95), 0, False),
    "Resolve":    ("D9B25A", 4,  [(0, 0.15), (0.95, 0.5), (0.95, 1.3), (0.7, 1.55), (0, 1.55)], 1.0, (0.95, 0.9), 0, False),
    "Purity":     ("A8E83A", 4,  [(0, 0), (0.95, 0.9), (0, 1.8)], 1.0, (0.95, 0.9), 0, False),
    "Wellspring": ("4FC8FF", 10, [(0, 0), (0.5, 0.12), (0.85, 0.5), (0.95, 0.9), (0.8, 1.35), (0.45, 1.65), (0, 1.75)], 1.0, (0.95, 0.9), 0, True),
}
ORDER = list(TYPES)
ATTACK = ORDER[:5]
SPACING = 2.7
SAMPLES = globals().get("GEM_SAMPLES", 48)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


# ---------------------------------------------------------------- scene
for s in list(bpy.data.scenes):
    if s.name == "GemSet":
        bpy.data.scenes.remove(s)
sc = bpy.data.scenes.new("GemSet")
bpy.context.window.scene = sc
COLL = sc.collection


def mat(name, base, metal=0.0, rough=0.3, trans=0.0, emit=None, emit_k=0.0, coat=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k, v in (("Transmission Weight", trans), ("Coat Weight", coat), ("IOR", ior)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*(emit or base), 1)
    b.inputs["Emission Strength"].default_value = emit_k
    return m


SILVER = mat("silver", lin("D6DCE6"), metal=1.0, rough=0.22)
GOLD = mat("gold", lin("F0B445"), metal=1.0, rough=0.24)


def obj(name, me, m, smooth=False):
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    return ob


def lathe_mesh(name, profile, n, squash=1.0, rot=0.0):
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r == 0:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(rot + 2 * math.pi * i / n), r * math.sin(rot + 2 * math.pi * i / n) * squash, z))
                          for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            vs = []
            if len(a) == 1:
                vs = [a[0], b[j], b[i]]
            elif len(b) == 1:
                vs = [a[i], a[j], b[0]]
            else:
                vs = [a[i], a[j], b[j], b[i]]
            bm.faces.new(vs)
    # bottom cap when the profile does not start at the axis
    if len(rings[0]) > 1:
        bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def torus(name, R, r, m, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=8, location=loc, rotation=rot)
    ob = bpy.context.active_object
    for c in ob.users_collection:
        c.objects.unlink(ob)
    COLL.objects.link(ob)
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def cone(name, r1, r2, depth, m, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    ob = bpy.context.active_object
    for c in ob.users_collection:
        c.objects.unlink(ob)
    COLL.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def build_gem(tname, tier, cx):
    """tier 1..7; returns the list of created objects. Gem stands on z=0 at x=cx."""
    hexc, n, prof, squash, (gr, gz), tilt, smooth = TYPES[tname]
    base = lin(hexc)
    k = tier - 1
    s = 0.82 + 0.035 * k
    glow = 0.12 + 0.10 * k
    gm = mat(f"{tname}{tier}", base, rough=0.16 + (0.06 if tier == 1 else 0), trans=0.3 + 0.03 * k, emit=base, emit_k=glow, coat=1.0, ior=1.6)
    rot = math.pi / n if n in (4, 6) and tname in ("Resolve",) else (math.pi / 2 if n == 5 else 0)
    parts = []
    gem = obj(f"{tname}_T{tier}", lathe_mesh(tname, prof, n, squash, rot), gm, smooth)
    parts.append(gem)
    core = bpy.data.meshes.new("core")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.2)
    bm.to_mesh(core)
    bm.free()
    cm = mat(f"core{tname}{tier}", lin("FFFFFF"), emit=lin(hexc), emit_k=0.8 + 0.7 * k)
    c = obj("core", core, cm)
    c.location = (0, 0, gz * 0.85)
    parts.append(c)
    extra = []
    gy = squash
    if tier >= 2:
        extra.append(torus("band", gr * 1.03, 0.05, SILVER if tier < 4 else GOLD, loc=(0, 0, gz)))
        extra[-1].scale.y = gy
    npr = 0 if tier < 3 else (4 if tier < 5 else 6)
    for i in range(npr):
        a = 2 * math.pi * (i + 0.5) / npr
        extra.append(cone("prong", 0.075, 0.025, 0.7, SILVER if tier < 4 else GOLD,
                          (gr * 1.06 * math.cos(a), gr * 1.06 * math.sin(a) * gy, gz + 0.05)))
    if tier >= 5:
        for sx in (-1, 1):
            bm = bmesh.new()
            pts = [(0.0, 0, -0.1), (0.42, 0, 0.38), (0.06, 0, 0.34)]
            top = [bm.verts.new((sx * (gr * 1.05 + p[0]), 0.03, gz + p[2])) for p in pts]
            bot = [bm.verts.new((sx * (gr * 1.05 + p[0]), -0.03, gz + p[2])) for p in pts]
            bm.faces.new(top)
            bm.faces.new(bot[::-1])
            for i in range(3):
                j = (i + 1) % 3
                bm.faces.new([top[i], top[j], bot[j], bot[i]])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new("fin")
            bm.to_mesh(me)
            bm.free()
            extra.append(obj("fin", me, GOLD))
    if tier >= 6:
        extra.append(torus("halo", 1.35, 0.03, GOLD, loc=(0, 0.55, gz + 0.35), rot=(math.radians(90), 0, 0)))
    if tier >= 7:
        extra.append(torus("halo2", 1.05, 0.022, GOLD, loc=(0, 0.55, gz + 0.35), rot=(math.radians(90), 0, 0)))
        sm = mat(f"spark{tname}", lin("FFFFFF"), emit=lin(hexc), emit_k=6)
        for i in range(6):
            a = 2 * math.pi * i / 6 + 0.4
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.075 + 0.02 * (i % 2))
            me = bpy.data.meshes.new("spark")
            bm.to_mesh(me)
            bm.free()
            sp = obj("spark", me, sm)
            sp.location = (1.2 * math.cos(a) * 1.05, 0.9 * math.sin(a), gz + 0.35 + 0.7 * math.sin(i * 1.9))
            extra.append(sp)
    allp = parts + extra
    root = bpy.data.objects.new("root", None)
    COLL.objects.link(root)
    for o in allp:
        o.parent = root
    root.rotation_euler = (0, math.radians(tilt), 0)
    root.scale = (s, s, s)
    root.location = (cx, 0, 0.0)
    return root


def clear():
    for o in list(sc.objects):
        if o.type != "CAMERA" and o.type != "LIGHT" and not o.name.startswith(("Catcher",)):
            me = o.data if o.type == "MESH" else None
            bpy.data.objects.remove(o, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)


# ---------------------------------------------------------------- render rig
sc.render.engine = "CYCLES"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.cycles.transparent_max_bounces = 8
sc.render.film_transparent = True
try:
    sc.view_settings.view_transform = "Standard"
except TypeError:
    pass
W, H = 1890, 380
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"

wd = bpy.data.worlds.new("GemWorld")
wd.use_nodes = True
bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.30, 0.33, 0.42, 1)
bg.inputs["Strength"].default_value = 0.7
sc.world = wd


def light(name, kind, loc, energy, size, color, target=(0, 0, 0.9)):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    lo = bpy.data.objects.new(name, ld)
    COLL.objects.link(lo)
    lo.location = loc
    d = Vector(target) - Vector(loc)
    lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return lo


mid = 3 * SPACING * 0 + 0
light("Key", "AREA", (-14, -12, 16), 3000, 9, (1.0, 0.95, 0.86))
light("Fill", "AREA", (14, -12, 7), 900, 12, (0.78, 0.88, 1.0))
light("Rim", "AREA", (3, 6, 16), 2200, 10, (0.7, 0.85, 1.0))

cd = bpy.data.cameras.new("Cam")
cd.type = "ORTHO"
cd.ortho_scale = 7 * SPACING + 0.4
cam = bpy.data.objects.new("Cam", cd)
COLL.objects.link(cam)
el = math.radians(globals().get("GEM_EL", 24))
dist = 30
cam.location = (0, -dist * math.cos(el), dist * math.sin(el) + 1.1)
cam.rotation_euler = (math.radians(90) - el, 0, 0)
sc.camera = cam

pbm = bmesh.new()
bmesh.ops.create_grid(pbm, x_segments=1, y_segments=1, size=30)
pme = bpy.data.meshes.new("CatcherM")
pbm.to_mesh(pme)
pbm.free()
catcher = bpy.data.objects.new("Catcher", pme)
COLL.objects.link(catcher)
catcher.is_shadow_catcher = True

import time

only = globals().get("GEM_ONLY") or ORDER
if globals().get("GEM_ICON"):   # one 384 px image per gem (cropped to 128 px by gems_icons.py) -> Assets/Icons/Items/Gems/raw
    IOUT = os.path.join(REPO, "Assets", "Icons", "Items", "Gems", "raw")
    os.makedirs(IOUT, exist_ok=True)
    sc.render.resolution_x = sc.render.resolution_y = 384
    cd.ortho_scale = 3.9
    cam.location = (0, -dist * math.cos(el), dist * math.sin(el) + 1.3)
    for tname in only:
        t0 = time.time()
        for t in range(1, 8):
            clear()
            build_gem(tname, t, 0)
            sc.render.filepath = os.path.join(IOUT, f"{tname}_T{t}.png")
            bpy.ops.render.render(write_still=True)
        print("icons", tname, round(time.time() - t0, 1), "s")
    raise SystemExit
report = {}
for tname in only:
    t0 = time.time()
    clear()
    for t in range(1, 8):
        build_gem(tname, t, (t - 4) * SPACING)
    sc.render.filepath = os.path.join(OUT, f"strip_{tname}{globals().get('GEM_SUFFIX', '')}.png")
    bpy.ops.render.render(write_still=True)
    report[tname] = round(time.time() - t0, 1)
    print("rendered", tname, report[tname], "s")
print("GEM RENDER", report)
