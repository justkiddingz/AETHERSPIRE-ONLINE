"""
Aetherspire Online - floating CRYSTAL kit after ref/crystals.jpg (user 2026-12-01).
Low-poly faceted gems: irregular convex chunks, flat-shaded, pointed bottom, a lighter top and a richer lower half.
8 shapes (CR1..CR8, each different like the ref), and every shape is split into 3 tone meshes by facet so the
game can colour the facets in 3 shades of one colour (Roblox meshes import without vertex colours):
    <Shape>_Light  (top / upward facets, highlight)   <Shape>_Mid  (body)   <Shape>_Dark  (lower / shadow facets)
Colourways in game: Shrine = red, fountain statue = green, waystone active = aether blue, inactive = orange.
Shapes are authored ~1 unit tall around the origin (centre of the gem), scaled in Roblox.
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/crystal_kit.py", encoding="utf-8").read())
Builds scene "CrystalKit" (export row + 4 colourway preview rows) and exports Assets/Blender/Crystals/Crystals.glb
"""
import os, math, random
import bpy, bmesh
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "Crystals", "Crystals.glb")
scn = bpy.data.scenes.get("CrystalKit") or bpy.data.scenes.new("CrystalKit")
bpy.context.window.scene = scn
for ob in list(scn.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for c in list(scn.collection.children):
    scn.collection.children.unlink(c)
try:
    scn.view_settings.view_transform = "Standard"
except TypeError:
    pass

EXPORT = bpy.data.collections.get("CrystalExport") or bpy.data.collections.new("CrystalExport")
for ob in list(EXPORT.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
scn.collection.children.link(EXPORT)
PREVIEW = scn.collection

# (seed, width, depth, bottom, top, rings[(z, radius_k, n)], top_pts, lean)  - one per ref gem
SHAPES = {
    "CR1": (11, 0.36, 0.3, -0.55, 0.42, [(-0.05, 0.95, 6), (0.22, 1.0, 6)], 3, 0.0),     # chunky, long point (red)
    "CR2": (23, 0.32, 0.27, -0.55, 0.45, [(0.0, 1.0, 5), (0.25, 0.85, 5)], 2, 0.12),     # jagged leaning top (yellow)
    "CR3": (37, 0.34, 0.28, -0.52, 0.44, [(0.02, 1.0, 5), (0.3, 0.9, 4)], 1, -0.1),      # wedge with slanted top (green)
    "CR4": (41, 0.36, 0.32, -0.5, 0.45, [(-0.15, 0.9, 7), (0.1, 1.0, 7), (0.3, 0.8, 6)], 2, 0.0),  # many facets (cyan)
    "CR5": (53, 0.34, 0.26, -0.5, 0.5, [(0.0, 1.0, 6)], 1, 0.0),                         # bipyramid diamond (blue)
    "CR6": (67, 0.33, 0.3, -0.5, 0.42, [(-0.2, 0.85, 7), (0.05, 1.0, 7), (0.28, 0.85, 6)], 4, 0.0),  # oval (purple)
    "CR7": (71, 0.33, 0.3, -0.55, 0.4, [(-0.05, 0.95, 6), (0.22, 0.95, 6)], 5, 0.05),    # egg, long tip (magenta)
    "CR8": (89, 0.34, 0.3, -0.5, 0.48, [(-0.18, 0.85, 6), (0.08, 1.0, 7), (0.3, 0.75, 5)], 1, 0.0),  # pointed both ends (pink)
}


def gem(seed, w, d, zb, zt, rings, top_pts, lean):
    rnd = random.Random(seed)
    pts = [Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), zb))]
    for z, k, n in rings:
        off = rnd.uniform(0, math.tau)
        for i in range(n):
            a = off + i * math.tau / n + rnd.uniform(-0.25, 0.25)
            r = k * rnd.uniform(0.82, 1.08)
            pts.append(Vector((math.cos(a) * w * r + lean * (z - zb), math.sin(a) * d * r, z + rnd.uniform(-0.06, 0.06))))
    for i in range(top_pts):  # crown: one apex or a small cluster of high points (blunt / jagged tops like the ref)
        a = rnd.uniform(0, math.tau)
        r = 0.0 if top_pts == 1 else rnd.uniform(0.25, 0.55)
        pts.append(Vector((math.cos(a) * w * r + lean * (zt - zb), math.sin(a) * d * r, zt - rnd.uniform(0, 0.08))))
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    # tone per facet: height + upward-facing + a little noise -> light / mid / dark
    zs = [v.co.z for v in bm.verts]
    lo, hi = min(zs), max(zs)
    tones = {}
    for f in bm.faces:
        h = (f.calc_center_median().z - lo) / (hi - lo)
        v = 0.65 * h + 0.35 * (f.normal.z * 0.5 + 0.5) + rnd.uniform(-0.12, 0.12)
        tones[f.index] = "Light" if v > 0.68 else ("Dark" if v < 0.42 else "Mid")
    return bm, tones


def split(bm, tones, name, coll, loc):
    out = {}
    for tone in ("Light", "Mid", "Dark"):
        b2 = bm.copy()
        b2.faces.ensure_lookup_table()
        kill = [f for f in b2.faces if tones[f.index] != tone]
        bmesh.ops.delete(b2, geom=kill, context="FACES")
        me = bpy.data.meshes.new(f"{name}_{tone}")
        b2.to_mesh(me)
        b2.free()
        for p in me.polygons:
            p.use_smooth = False
        ob = bpy.data.objects.new(f"{name}_{tone}", me)
        ob.location = loc
        coll.objects.link(ob)
        out[tone] = ob
    return out


def mat(name, rgb, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.25
    for k in ("Emission Color", "Emission"):
        if k in b.inputs:
            b.inputs[k].default_value = (*rgb, 1)
            break
    b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


def srgb(r, g, b):
    f = lambda c: (c / 255) ** 2.2
    return (f(r), f(g), f(b))


# colourways: (light, mid, dark) in sRGB 0-255 - the same values go into Roblox
WAYS = {
    "Red": ((255, 150, 130), (240, 70, 55), (190, 35, 40)),          # Shrine
    "Green": ((225, 255, 120), (150, 225, 40), (80, 170, 30)),       # fountain statue
    "Aether": ((200, 250, 255), (110, 232, 255), (40, 160, 220)),    # waystone active (Config/WaystoneClient AETHER)
    "Orange": ((255, 200, 110), (255, 120, 30), (215, 70, 15)),      # waystone inactive (WaystoneClient ORANGE)
}

meshes = {}
for i, (name, prm) in enumerate(SHAPES.items()):
    bm, tones = gem(*prm)
    meshes[name] = (bm, tones)
    parts = split(bm, tones, name, EXPORT, (i * 1.1, 0, 0))
    for o in parts.values():
        o.data.materials.append(mat("CRK_Grey", (0.6, 0.6, 0.6)))
for r, (way, cols) in enumerate(WAYS.items()):
    mats = {t: mat(f"CRK_{way}_{t}", srgb(*c), emit=0.6) for t, c in zip(("Light", "Mid", "Dark"), cols)}
    for i, (name, (bm, tones)) in enumerate(meshes.items()):
        parts = split(bm, tones, f"PV_{way}_{name}", PREVIEW, (i * 1.1, 0, 1.6 + r * 1.5))
        for t, o in parts.items():
            o.data.materials.append(mats[t])
for bm, _ in meshes.values():
    bm.free()
EXPORT.hide_viewport = True
EXPORT.hide_render = True

# preview: dark background like the ref, camera facing the grid
w = bpy.data.worlds.get("CRK_World") or bpy.data.worlds.new("CRK_World")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.03, 0.03, 0.035, 1)
scn.world = w
sun = bpy.data.objects.new("CRK_Sun", bpy.data.lights.new("CRK_Sun", "SUN"))
sun.data.energy = 3
sun.rotation_euler = (math.radians(35), math.radians(-20), math.radians(-25))
scn.collection.objects.link(sun)
cam = bpy.data.objects.new("CRK_Cam", bpy.data.cameras.new("CRK_Cam"))
scn.collection.objects.link(cam)
cam.location = (3.85, -11, 3.85)
cam.rotation_euler = (math.radians(90), 0, 0)
cam.data.lens = 50
scn.camera = cam
scn.render.resolution_x, scn.render.resolution_y = 1600, 1200

# export the grey tone meshes (one object per shape+tone, at the origin)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
for o in bpy.context.view_layer.objects:
    o.select_set(False)
EXPORT.hide_viewport = False
saved = {}
for o in EXPORT.objects:
    saved[o.name] = o.location.copy()
    o.location = (0, 0, 0)
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, use_active_scene=True)
for o in EXPORT.objects:
    o.location = saved[o.name]
EXPORT.hide_viewport = True
tris = sum(len(o.data.polygons) for o in EXPORT.objects)
print("[CRYSTALS] shapes", len(SHAPES), "export objects", len(EXPORT.objects), "tris", tris, "->", OUT)
