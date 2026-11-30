"""
Aetherspire Online - Ember Greatsword (low-poly faceted, same style family as bear_lowpoly.py)
Run inside Blender (live MCP or headless). Builds collection "Greatsword" at X = OFFSET_X.

Design: two-handed greatsword, fire theme (sword skills are red/fire).
  Blade   - hexagonal cross-section (flat faces + bevelled edges), flame-notch flare at the base, long point
  Ember   - glowing inlay along the fuller on both faces (Neon in Roblox)
  Guard   - dark iron, wide, horn-like tips sweeping up toward the blade, chamfered
  Gem     - red crystal in the guard centre, gold setting
  Grip    - long octagonal leather grip with gold rings
  Pommel  - angular gold pommel + small ember gem
Units metres, blade points +Z, flat of the blade faces +-Y, the guard spans X.
Origin of every part = grip centre (Z = GRIP_C), so Roblox can weld the grip to the hand.
Each colour is a separate object (Roblox MeshPart = one colour).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

COLL = "Greatsword"
OFFSET_X = 5.0
COL = {  # sRGB
    "steel": (0.72, 0.74, 0.78),
    "iron": (0.30, 0.27, 0.32),
    "gold": (0.86, 0.63, 0.22),
    "leather": (0.32, 0.17, 0.10),
    "ember": (1.00, 0.36, 0.08),
    "ruby": (0.85, 0.08, 0.10),
}
GRIP_TOP, GRIP_BOT = -0.05, -0.50
GRIP_C = (GRIP_TOP + GRIP_BOT) / 2


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name):
    m = bpy.data.materials.get("GS_" + name) or bpy.data.materials.new("GS_" + name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(COL[name]), 1)
    metal = name in ("steel", "gold", "iron")
    bsdf.inputs["Metallic"].default_value = 0.8 if metal else 0.0
    bsdf.inputs["Roughness"].default_value = 0.35 if metal else 0.7
    if name in ("ember", "ruby"):
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*lin(COL[name]), 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 3.0 if name == "ember" else 1.0
    m.diffuse_color = (*lin(COL[name]), 1)
    return m


# ---------- reset
old = bpy.data.collections.get(COLL)
if old:
    for ob in list(old.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(COLL)
bpy.context.scene.collection.children.link(coll)


def make(name, colname, bm, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if bevel:
        m = ob.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 1
        m.limit_method = "ANGLE"
        m.angle_limit = math.radians(30)
        deps = bpy.context.evaluated_depsgraph_get()
        nm = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
        ob.modifiers.clear()
        oldme = ob.data
        ob.data = nm
        nm.name = name
        bpy.data.meshes.remove(oldme)
    ob.data.materials.append(material(colname))
    for p in ob.data.polygons:
        p.use_smooth = False
    # origin at the grip centre, then place the whole sword at OFFSET_X
    ob.data.transform(Matrix.Translation((0, 0, -GRIP_C)))
    ob.location = (OFFSET_X, 0, GRIP_C)
    return ob


def loft(bm, stations, closed_tip=None, closed_base=True):
    """stations: list of (z, [(x, y), ...]) rings with the same vertex count -> quads between rings."""
    rings = []
    for z, pts in stations:
        rings.append([bm.verts.new((x, y, z)) for x, y in pts])
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if closed_base:
        bm.faces.new(list(reversed(rings[0])))
    if closed_tip is not None:
        tip = bm.verts.new(closed_tip)
        last = rings[-1]
        n = len(last)
        for i in range(n):
            bm.faces.new((last[i], last[(i + 1) % n], tip))
    else:
        bm.faces.new(rings[-1])
    return rings


def hexsec(w, t, flat=0.5):
    """Blade cross-section: edges at +-w, flat faces of half-width w*flat at +-t."""
    return [(-w, 0), (-w * flat, -t), (w * flat, -t), (w, 0), (w * flat, t), (-w * flat, t)]


# ---------- blade (z = 0 at the guard top)
BL = 1.38
prof = [  # z, half width, half thickness
    (0.00, 0.110, 0.032),
    (0.10, 0.120, 0.032),
    (0.19, 0.178, 0.031),   # flame flare (hook) - above the langet so it reads
    (0.27, 0.118, 0.030),   # notch
    (0.34, 0.138, 0.029),
    (0.60, 0.142, 0.027),
    (1.02, 0.138, 0.023),
    (1.18, 0.115, 0.020),
    (1.29, 0.060, 0.016),   # clipped point
]
bm = bmesh.new()
loft(bm, [(z, hexsec(w, t)) for z, w, t in prof], closed_tip=(0, 0, BL))
blade = make("Blade", "steel", bm)

# ember inlay along the fuller, both faces (thin raised strip that tapers to a point)
bm = bmesh.new()
for side in (-1, 1):
    st = []
    for z, w in ((0.30, 0.020), (0.68, 0.024), (1.02, 0.018)):
        t = next(tt for zz, ww, tt in reversed(prof) if zz <= z)
        y0 = side * (t + 0.002)
        y1 = side * (t - 0.004)
        st.append((z, [(-w, y1), (-w * 0.6, y0), (w * 0.6, y0), (w, y1)]))
    loft(bm, st, closed_tip=(0, side * 0.021, 1.17))
make("Ember", "ember", bm)

# ---------- crossguard (dark iron, horn tips sweeping up toward the blade)
half = [(0.0, -0.065), (0.12, -0.065), (0.25, -0.035), (0.34, 0.04), (0.38, 0.18),
        (0.31, 0.115), (0.23, 0.065), (0.13, 0.055), (0.0, 0.055)]
outline = [(x, z) for x, z in half] + [(-x, z) for x, z in reversed(half) if x > 0]
bm = bmesh.new()
T = 0.052
front = [bm.verts.new((x, -T, z)) for x, z in outline]
back = [bm.verts.new((x, T, z)) for x, z in outline]
bm.faces.new(front)
bm.faces.new(list(reversed(back)))
n = len(outline)
for i in range(n):
    bm.faces.new((front[(i + 1) % n], front[i], back[i], back[(i + 1) % n]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=bm.faces)
make("Guard", "iron", bm, bevel=0.012)


def gemmesh(c, r, segs=6, rings=4, rot=None):
    bm = bmesh.new()
    g = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in g["verts"]:
        co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
        if rot:
            co = rot @ co
        v.co = co + Vector(c)
    return bm


# gold langet: V-shaped plate over the blade base on both faces, ruby set in its centre
lang = [(-0.11, 0.04), (0.11, 0.04), (0.07, 0.17), (0.0, 0.24), (-0.07, 0.17)]
bm = bmesh.new()
for side in (-1, 1):
    y0, y1 = side * 0.026, side * 0.044
    f = [bm.verts.new((x, y1, z)) for x, z in lang]
    b = [bm.verts.new((x, y0, z)) for x, z in lang]
    bm.faces.new(f)
    bm.faces.new(list(reversed(b)))
    n = len(lang)
    for i in range(n):
        bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=bm.faces)
make("Langet", "gold", bm, bevel=0.006)
make("Gem", "ruby", gemmesh((0, 0, 0.12), (0.038, 0.058, 0.05), segs=6, rings=4))
make("GemSetting", "gold", gemmesh((0, 0, -0.005), (0.06, 0.062, 0.05), segs=8, rings=4))

# ---------- grip: octagonal leather + gold rings
bm = bmesh.new()
oct_ = lambda r: [(r * math.cos(a), r * math.sin(a)) for a in [i * math.pi / 4 + math.pi / 8 for i in range(8)]]
loft(bm, [(GRIP_BOT, oct_(0.035)), (GRIP_C, oct_(0.038)), (GRIP_TOP, oct_(0.035))])
make("Grip", "leather", bm)
bm = bmesh.new()
for z in (GRIP_TOP - 0.02, GRIP_C, GRIP_BOT + 0.03):
    loft(bm, [(z - 0.013, oct_(0.044)), (z + 0.013, oct_(0.044))])
make("GripRings", "gold", bm)

# ---------- pommel: angular gold + ember gem at the end
make("Pommel", "gold", gemmesh((0, 0, GRIP_BOT - 0.05), (0.07, 0.07, 0.08), segs=6, rings=4))
make("PommelGem", "ruby", gemmesh((0, 0, GRIP_BOT - 0.135), (0.03, 0.03, 0.045), segs=4, rings=4))

bpy.context.view_layer.update()
tris = 0
for o in coll.objects:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
print("[GS] parts", len(coll.objects), "tris", tris, "length", round(BL - (GRIP_BOT - 0.16), 3), "m")
