"""Bow energy-arrow FX kit (2026-12-01): ONE arrow shape used by every Stormcaller Bow skill.

User: "based on the crescent slash, but sharp/pointed like an arrow" - so the arrow is a long needle-sharp head
with two crescent blades swept back from it (a crescent bent into an arrowhead / chevron), plus a long tapering
light wake. No lightning.

Axes: the arrow points along Blender -Y. GLB import maps Blender (x, y, z) -> Roblox (-x, z, y), so in Studio the
TIP POINTS ALONG -Z (= CFrame.lookAt(from, to) LookVector). Flat in Blender XY = flat in Roblox XZ when level.
Units: 1 Blender unit = 1 stud. Total length ~4 studs, span ~2.4 studs (scaled in Studio per skill).

Objects (one material each -> separate MeshParts, colours / Neon set in Studio):
  FX_ArrowHead   - sharp leaf-shaped head (core, brightest)
  FX_ArrowShaft  - long thin shaft (v2: real-arrow proportions, ~4.4 studs total)
  FX_ArrowFletch - 3 small feathers at the back
  FX_ArrowWake   - thin flat streak behind the tail (light trail)
v1 had crescent wings; the user asked to remove them (2026-12-01): "like a real arrow".
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/arrow_fx_kit.py", encoding="utf-8").read())
Outputs: scene "ArrowFX", Assets/Blender/ArrowFX/ArrowFX.glb
"""
import math
import os

import bmesh
import bpy

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT_DIR = os.path.join(REPO, "Assets", "Blender", "ArrowFX")


def fresh_scene():
    scn = bpy.data.scenes.get("ArrowFX")
    if scn:
        for ob in list(scn.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    for ob in list(bpy.data.objects):  # leftovers of earlier runs (FX_Arrow*.001 ...)
        if ob.name.startswith("FX_Arrow"):
            bpy.data.objects.remove(ob, do_unlink=True)
    else:
        scn = bpy.data.scenes.new("ArrowFX")
    bpy.context.window.scene = scn
    return scn


def mat(name, rgb, emit=3.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


def to_obj(name, bm, material, coll):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    if bpy.data.meshes.get(name):
        bpy.data.meshes.remove(bpy.data.meshes[name])
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def lofted(bm, sections):
    """sections: list of (y, half_width, half_height) along the arrow -> a diamond cross-section loft
    (sharp edges left/right and top/bottom). width/height 0 = a point."""
    rings = []
    for y, w, h in sections:
        if w <= 0 and h <= 0:
            rings.append([bm.verts.new((0, y, 0))])
        else:
            rings.append([bm.verts.new((w, y, 0)), bm.verts.new((0, y, h)), bm.verts.new((-w, y, 0)),
                          bm.verts.new((0, y, -h))])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for i in range(4):
                bm.faces.new((a[0], b[(i + 1) % 4], b[i]))
        elif len(b) == 1:
            for i in range(4):
                bm.faces.new((a[i], a[(i + 1) % 4], b[0]))
        else:
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((a[i], a[j], b[j], b[i]))


def crescent_blade(bm, side):
    """one crescent blade: starts at the head's shoulder, curves outward and back to a sharp hooked point.
    Built as an outer arc and an inner arc (a moon crescent) extruded slightly in Z with a sharp rim."""
    n = 14
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        # outer edge: from the shoulder (y -0.9) bulging out to the side and sweeping back to the barb tip
        a = math.pi * 0.5 * t
        ox = side * (0.25 + 0.95 * math.sin(a))
        oy = -1.25 + 1.75 * (1 - math.cos(a)) ** 1.25
        # inner edge: same curve pulled toward the shaft -> fat crescent in the middle, razor thin at both ends
        thick = 0.62 * math.sin(math.pi * t ** 0.85) ** 0.8
        ix = ox - side * thick * 0.8
        iy = oy + thick * 0.15
        outer.append((ox, oy))
        inner.append((ix, iy))
    zt = 0.07
    top_o = [bm.verts.new((x, y, 0)) for x, y in outer]
    top_i = [bm.verts.new((x, y, zt)) for x, y in inner]
    bot_i = [bm.verts.new((x, y, -zt)) for x, y in inner]
    for i in range(n):
        j = i + 1
        q = (top_o[i], top_o[j], top_i[j], top_i[i])
        q2 = (top_o[j], top_o[i], bot_i[i], bot_i[j])
        q3 = (top_i[i], top_i[j], bot_i[j], bot_i[i])
        for f in (q, q2, q3):
            bm.faces.new(f if side > 0 else tuple(reversed(f)))


def fletch(bm, angle, y0, y1):
    """one feather of the fletching: a thin swept quad-ish blade standing out from the shaft at `angle`"""
    c, s_ = math.cos(angle), math.sin(angle)
    pts = [(0.03, y0), (0.26, y0 + 0.25), (0.26, y1), (0.03, y1 + 0.12)]  # (radial, along the arrow)
    vs_top = [bm.verts.new((r * c, y, r * s_ + 0.0)) for r, y in pts]
    off = (-s_ * 0.02, 0, c * 0.02)
    vs_bot = [bm.verts.new((v.co.x + off[0], v.co.y, v.co.z + off[2])) for v in vs_top]
    bm.faces.new(vs_top)
    bm.faces.new(list(reversed(vs_bot)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vs_top[i], vs_top[j], vs_bot[j], vs_bot[i]))


def build(scn):
    coll = scn.collection
    core = mat("AF_Core", (0.85, 0.96, 1.0), 5)
    blue = mat("AF_Blue", (0.3, 0.65, 1.0), 3)
    deep = mat("AF_Deep", (0.15, 0.4, 1.0), 2)

    # v2 (user 2026-12-01): no crescent wings - a REAL arrow: sharp leaf head, long shaft, small fletching.
    # head: needle tip at y = -2.0, widest at y = -1.55, back end at y = -1.2
    bm = bmesh.new()
    lofted(bm, [(-2.0, 0, 0), (-1.7, 0.16, 0.06), (-1.42, 0.23, 0.07), (-1.25, 0.1, 0.05), (-1.15, 0.05, 0.05)])
    to_obj("FX_ArrowHead", bm, core, coll)

    # long thin shaft
    bm = bmesh.new()
    lofted(bm, [(-1.25, 0.045, 0.045), (2.35, 0.045, 0.045), (2.4, 0, 0)])
    to_obj("FX_ArrowShaft", bm, core, coll)

    # fletching: 3 small feathers near the back
    bm = bmesh.new()
    for k in range(3):
        fletch(bm, math.pi / 2 + k * 2 * math.pi / 3, 1.75, 2.3)
    to_obj("FX_ArrowFletch", bm, blue, coll)

    # wake: thin flat streak behind the tail (stretched / faded in Studio)
    bm = bmesh.new()
    lofted(bm, [(2.3, 0, 0), (2.5, 0.12, 0.01), (4.2, 0, 0)])
    to_obj("FX_ArrowWake", bm, deep, coll)

    sun = bpy.data.objects.new("AF_Sun", bpy.data.lights.new("AF_Sun", "SUN"))
    sun.data.energy = 2
    sun.rotation_euler = (math.radians(40), 0, math.radians(20))
    coll.objects.link(sun)
    cam = bpy.data.objects.new("AF_Camera", bpy.data.cameras.new("AF_Camera"))
    coll.objects.link(cam)
    cam.location = (4.0, 1.0, 3.0)
    from mathutils import Vector
    cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 35
    scn.camera = cam
    if not scn.world:
        scn.world = bpy.data.worlds.new("AF_World")


def export(scn):
    os.makedirs(OUT_DIR, exist_ok=True)
    for ob in bpy.data.objects:  # (objects of other scenes may still be selected)
        try:
            ob.select_set(False)
        except RuntimeError:
            pass
    for ob in scn.objects:
        ob.select_set(ob.type == "MESH")
    path = os.path.join(OUT_DIR, "ArrowFX.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True,
                              export_animations=False)
    return path


scn = fresh_scene()
build(scn)
print("exported", export(scn))
