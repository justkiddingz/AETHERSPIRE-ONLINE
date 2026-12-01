"""
Aetherspire Online - Galewind Spear (low-poly faceted, same style family as greatsword_lowpoly.py / bow_lowpoly.py)
Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/spear_lowpoly.py", encoding="utf-8").read())
Builds collection "Spear" at X = OFFSET_X.

Design (user 2026-12-01): new weapon, wind / leaf / storm theme, green skill tone.
  Head    - long leaf-shaped blade, diamond cross-section (flat facets), glowing jade vein down the middle (Neon)
  Wings   - two small leaf blades swept back from the head's base (reads as "leaf" from far away)
  Socket  - gold collar + jade gem, ribbon ties
  Ribbons - two green cloth streamers hanging/curling below the head (wind)
  Shaft   - octagonal dark wood, green leather wraps at both hand positions, gold rings
  Butt    - small gold spike
Units metres, head points +Z. Origin of every part = MAIN grip (right hand), so Roblox welds it to the hand.
Each colour is a separate object (Roblox MeshPart = one colour).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

COLL = "Spear"
OFFSET_X = 7.0
COL = {  # sRGB
    "steel": (0.76, 0.79, 0.80),
    "gold": (0.86, 0.66, 0.26),
    "wood": (0.30, 0.22, 0.16),
    "wrap": (0.16, 0.36, 0.24),
    "jade": (0.30, 0.95, 0.62),
    "cloth": (0.42, 0.80, 0.45),
    "clothDark": (0.20, 0.56, 0.34),
}
SHAFT_BOT, SHAFT_TOP = -0.52, 1.08   # metres, z = 0 is the main (right hand) grip
HEAD_BASE = SHAFT_TOP + 0.10


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name):
    m = bpy.data.materials.get("SP_" + name) or bpy.data.materials.new("SP_" + name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(COL[name]), 1)
    metal = name in ("steel", "gold")
    bsdf.inputs["Metallic"].default_value = 0.8 if metal else 0.0
    bsdf.inputs["Roughness"].default_value = 0.35 if metal else 0.75
    if name == "jade":
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*lin(COL[name]), 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 3.0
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
ACC = {}


def add(colname, bm):
    """Collect geometry per colour; one object per colour at the end."""
    me = bpy.data.meshes.new("tmp")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ACC.setdefault(colname, bmesh.new()).from_mesh(me)
    bpy.data.meshes.remove(me)


def loft(bm, stations, closed_tip=None, closed_base=True):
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
        for i in range(len(last)):
            bm.faces.new((last[i], last[(i + 1) % len(last)], tip))
    else:
        bm.faces.new(rings[-1])
    return rings


def diamond(w, t):
    return [(-w, 0), (0, -t), (w, 0), (0, t)]


def octo(r):
    return [(r * math.cos(a), r * math.sin(a)) for a in [i * math.pi / 4 + math.pi / 8 for i in range(8)]]


def gem(c, r, segs=6, rings=4):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) + Vector(c)
    return bm


# ---------- head: leaf blade, diamond section (z from HEAD_BASE)
HL = 0.62
prof = [(0.00, 0.040, 0.030), (0.06, 0.075, 0.030), (0.16, 0.112, 0.028), (0.28, 0.118, 0.025),
        (0.40, 0.098, 0.021), (0.50, 0.066, 0.017), (0.57, 0.032, 0.012)]
bm = bmesh.new()
loft(bm, [(HEAD_BASE + z, diamond(w, t)) for z, w, t in prof], closed_tip=(0, 0, HEAD_BASE + HL))
add("steel", bm)

# jade vein along the centre ridge, both faces (raised strip tapering to a point)
bm = bmesh.new()
for side in (-1, 1):
    st = []
    for z, w in ((0.05, 0.010), (0.22, 0.020), (0.40, 0.014)):
        t = next(tt for zz, ww, tt in reversed(prof) if zz <= z)
        st.append((HEAD_BASE + z, [(-w, side * (t * 0.55)), (0, side * (t + 0.004)), (w, side * (t * 0.55))]))
    loft(bm, st, closed_tip=(0, side * 0.014, HEAD_BASE + 0.53))
add("jade", bm)

# leaf wings: two small blades swept back + outward from the head's base
for s in (-1, 1):
    pts = [(0.00, 0.01), (0.10, 0.06), (0.21, -0.01), (0.28, -0.15), (0.15, -0.07), (0.05, -0.04)]
    bm = bmesh.new()
    T = 0.012
    f = [bm.verts.new((s * (0.035 + x), -T, HEAD_BASE + 0.03 + z)) for x, z in pts]
    b = [bm.verts.new((s * (0.035 + x), T, HEAD_BASE + 0.03 + z)) for x, z in pts]
    bm.faces.new(f)
    bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((f[j], f[i], b[i], b[j]))
    for v in bm.verts:  # thin the edge: pinch Y toward 0 at the outer points
        k = abs(v.co.x) / 0.33
        v.co.y *= max(0.3, 1 - k)
    add("steel", bm)

# ---------- socket: gold collar + jade gem on both faces
bm = bmesh.new()
loft(bm, [(SHAFT_TOP - 0.02, octo(0.040)), (SHAFT_TOP + 0.04, octo(0.050)), (HEAD_BASE - 0.01, octo(0.046)),
          (HEAD_BASE + 0.03, octo(0.032))])
add("gold", bm)
bm = bmesh.new()
loft(bm, [(SHAFT_TOP - 0.10, octo(0.036)), (SHAFT_TOP - 0.07, octo(0.036))])
add("gold", bm)
for s in (-1, 1):
    add("jade", gem((0, s * 0.046, SHAFT_TOP + 0.05), (0.022, 0.014, 0.03), segs=6, rings=4))

# ---------- ribbons: two streamers tied under the socket, flowing down + sideways (wind)
def ribbon(side, length, width, col, phase):
    bm = bmesh.new()
    n = 7
    prev = None
    for i in range(n + 1):
        t = i / n
        z = SHAFT_TOP - 0.08 - t * length
        # starts INSIDE the knot on the shaft (x ~ 0.02) and only the tail swings out (wave grows with t)
        x = side * (0.02 + t * 0.14 + 0.05 * t * math.sin(t * 5 + phase))
        y = 0.03 * t * math.sin(t * 4 + phase)
        w = width * (1 - 0.6 * t)
        a = bm.verts.new((x - w * 0.3, y - w, z))
        b = bm.verts.new((x + w * 0.3, y + w, z))
        if prev:
            bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)
    # give it a little thickness so it shows from both sides in Roblox (single-sided meshes)
    geom = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in geom["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.x += 0.006 * side
    add(col, bm)


ribbon(1, 0.42, 0.028, "cloth", 0.0)
ribbon(-1, 0.34, 0.024, "clothDark", 1.3)
add("gold", gem((0, 0, SHAFT_TOP - 0.085), (0.042, 0.042, 0.034), segs=8, rings=3))  # knot (covers the ribbon roots)
bm = bmesh.new()  # cloth wrap the ribbons are tied with
loft(bm, [(SHAFT_TOP - 0.13, octo(0.036)), (SHAFT_TOP - 0.10, octo(0.038))])
add("cloth", bm)

# ---------- shaft: octagonal wood, slight taper
bm = bmesh.new()
loft(bm, [(SHAFT_BOT, octo(0.030)), (0.0, octo(0.033)), (SHAFT_TOP, octo(0.031))])
add("wood", bm)
# green leather wraps at both hands (main grip z=0, off hand z=0.55) + gold rings
for zc, half in ((0.0, 0.11), (0.44, 0.10)):  # main hand z=0, off hand z=0.44 (1.25 studs)
    bm = bmesh.new()
    loft(bm, [(zc - half, octo(0.037)), (zc, octo(0.039)), (zc + half, octo(0.037))])
    add("wrap", bm)
    bm = bmesh.new()
    for z in (zc - half - 0.012, zc + half + 0.012):
        loft(bm, [(z - 0.012, octo(0.042)), (z + 0.012, octo(0.042))])
    add("gold", bm)

# ---------- butt: gold cap + short spike
bm = bmesh.new()
loft(bm, [(SHAFT_BOT + 0.05, octo(0.036)), (SHAFT_BOT - 0.01, octo(0.040)), (SHAFT_BOT - 0.05, octo(0.026))],
     closed_tip=(0, 0, SHAFT_BOT - 0.16))
add("gold", bm)

# ---------- objects (one per colour), origin = main grip, placed at OFFSET_X
for colname, bm in ACC.items():
    me = bpy.data.meshes.new("Spear_" + colname)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Spear_" + colname, me)
    coll.objects.link(ob)
    ob.data.materials.append(material(colname))
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.location = (OFFSET_X, 0, 0)
ACC.clear()

bpy.context.view_layer.update()
tris = 0
for o in coll.objects:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
print("[SPEAR] parts", len(coll.objects), "tris", tris, "length", round(HEAD_BASE + HL - (SHAFT_BOT - 0.16), 3), "m")
