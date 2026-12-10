"""
Aetherspire Online - starter loot PET "Poling" - 3 concept designs (user 2026-12-10).
A cute round jelly blob (Poring-like) that carries a bag and picks up loot. Concepts only: not rigged, not in game.
  A  Peach Poling : pink jelly, leaf sprout, brown satchel on the side with a gold clasp
  B  Dew Poling   : aqua jelly with a little tail tip, navy backpack with gold buckles, a floating gold star
  C  Honey Poling : honey-gold jelly, wears a tied treasure sack like a hat, a gold coin sticking out
Run inside Blender (MCP): exec(open(path).read()). Units metres, Z up, pet faces -Y, bottom at Z = 0.
Every colour is its own object (so each can become one Roblox MeshPart later).
Output: Assets/Blender/Pet/poling_concepts.png  (3/4 view, Cycles, key light top-left, rim light behind).
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

OUT = r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\Pet"
os.makedirs(OUT, exist_ok=True)

PALETTE = {
    "A": {"body": (1.00, 0.66, 0.76), "blush": (1.00, 0.42, 0.55), "leaf": (0.42, 0.78, 0.33), "stem": (0.30, 0.60, 0.25),
          "bag": (0.66, 0.42, 0.22), "flap": (0.80, 0.58, 0.32), "gold": (1.00, 0.80, 0.25)},
    "B": {"body": (0.42, 0.80, 1.00), "blush": (1.00, 0.55, 0.70), "bag": (0.24, 0.36, 0.82), "strap": (0.16, 0.24, 0.60),
          "gold": (1.00, 0.80, 0.25), "star": (1.00, 0.88, 0.40)},
    "C": {"body": (1.00, 0.84, 0.42), "blush": (1.00, 0.55, 0.40), "sack": (0.84, 0.66, 0.40), "rope": (0.52, 0.32, 0.18),
          "gold": (1.00, 0.80, 0.25), "coinEdge": (0.85, 0.60, 0.12)},
}
EYE = (0.07, 0.08, 0.26)
WHITE = (1, 1, 1)
MOUTH = (0.35, 0.12, 0.18)


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


_mats = {}


def mat(col, rough=0.28, metal=0.0, sss=0.0, emit=0.0):
    key = (tuple(col), rough, metal, sss, emit)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new("PetMat")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss and "Subsurface Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.5, 0.25, 0.2)
    if emit and "Emission Strength" in b.inputs:
        b.inputs["Emission Color"].default_value = (*lin(col), 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*lin(col), 1)
    _mats[key] = m
    return m


def put(ob, m, parent, smooth=True):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = smooth
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob


def from_bm(bm, name):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return bpy.data.objects.new(name, me)


def blob(name, loc, scale, m, parent, rot=(0, 0, 0), segs=24, rings=14, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    ob = from_bm(bm, name)
    ob.location, ob.scale, ob.rotation_euler = loc, scale, rot
    return put(ob, m, parent, smooth)


def lathe(name, profile, m, parent, segs=40, lean=0.0, front_flat=0.96):
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in [i * 2 * math.pi / segs for i in range(segs)]])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for i in range(len(b)):
                bm.faces.new((a[0], b[(i + 1) % len(b)], b[i]))
        elif len(b) == 1:
            for i in range(len(a)):
                bm.faces.new((a[i], a[(i + 1) % len(a)], b[0]))
        else:
            n = len(a)
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    top = max(z for _, z in profile)
    for v in bm.verts:
        t = max(0.0, v.co.z / top)
        v.co.y += lean * t ** 3
        if v.co.y < 0:
            v.co.y *= front_flat
    ob = from_bm(bm, name)
    return put(ob, m, parent)


def hit(ob, x, z, y_from=-6.0):
    """point + normal of ob's front surface at (x, z) (ray along +Y, evaluated in the object's local space = world, no rotation yet)."""
    ok, loc, nrm, _ = ob.ray_cast(Vector((x, y_from, z)), Vector((0, 1, 0)))
    if not ok:
        raise RuntimeError(f"no hit {ob.name} x={x} z={z}")
    return loc, nrm.normalized()


def curve_line(name, pts, radius, m, parent):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.resolution_u = 8
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    ob.parent = parent
    return ob


def face(body, parent, eye_x=0.215, eye_z=0.40, eye_s=1.0, smile_z=0.255, smile_w=0.07, cat=False, blush_z=0.30, blush_col=(1, 0.5, 0.6)):
    """eyes with 2 shines, smile, blush patches wrapped on the body front."""
    for sx in (-1, 1):
        p, n = hit(body, sx * eye_x, eye_z)
        c = p + n * 0.004
        blob("Eye", c, (0.072 * eye_s, 0.03, 0.098 * eye_s), mat(EYE, 0.12), parent)
        blob("EyeShine", c + Vector((-sx * 0.022 * eye_s, -0.028, 0.038 * eye_s)), (0.028 * eye_s, 0.012, 0.032 * eye_s), mat(WHITE, 0.05, emit=1.2), parent, segs=12, rings=8)
        blob("EyeShine2", c + Vector((sx * 0.025 * eye_s, -0.026, -0.03 * eye_s)), (0.014 * eye_s, 0.008, 0.014 * eye_s), mat(WHITE, 0.05, emit=1.0), parent, segs=10, rings=6)
        p2, n2 = hit(body, sx * (eye_x + 0.14), blush_z)
        blob("Blush", p2 + n2 * 0.002, (0.075, 0.012, 0.042), mat(blush_col, 0.5), parent, rot=(0, 0, sx * 0.0), segs=16, rings=8)
    pts = []
    if cat:  # ":3" mouth
        xs = [-2 * smile_w, -smile_w, 0.0, smile_w, 2 * smile_w]
        zs = [smile_z + 0.022, smile_z - 0.004, smile_z + 0.022, smile_z - 0.004, smile_z + 0.022]
        # two small arcs meeting in the middle
        xs = [-1.7 * smile_w, -0.85 * smile_w, 0.0, 0.85 * smile_w, 1.7 * smile_w]
        zs = [smile_z + 0.02, smile_z - 0.012, smile_z + 0.012, smile_z - 0.012, smile_z + 0.02]
    else:
        xs = [-smile_w, -smile_w * 0.5, 0.0, smile_w * 0.5, smile_w]
        zs = [smile_z + 0.02, smile_z - 0.004, smile_z - 0.016, smile_z - 0.004, smile_z + 0.02]
    for x, z in zip(xs, zs):
        p, n = hit(body, x, z)
        pts.append(p + n * 0.006)
    curve_line("Mouth", pts, 0.0095, mat(MOUTH, 0.4), parent)


def sphere_on(body, parent, name, x, z, scale, m, push=0.0, segs=16, rings=10):
    p, n = hit(body, x, z)
    return blob(name, p + n * push, scale, m, parent, segs=segs, rings=rings)


# ------------------------------------------------------------------ scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for blk in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
    for it in list(blk):
        if it.users == 0:
            blk.remove(it)
_mats.clear()

BODY_PROFILE = [(0.0, 0.0), (0.44, 0.0), (0.56, 0.03), (0.615, 0.12), (0.63, 0.25), (0.605, 0.40), (0.55, 0.54), (0.46, 0.66),
                (0.35, 0.745), (0.23, 0.80), (0.12, 0.83), (0.04, 0.845), (0.0, 0.85)]
TEAR_PROFILE = [(0.0, 0.0), (0.44, 0.0), (0.55, 0.03), (0.60, 0.12), (0.61, 0.25), (0.58, 0.40), (0.52, 0.54), (0.43, 0.67),
                (0.32, 0.78), (0.21, 0.88), (0.12, 0.96), (0.055, 1.02), (0.0, 1.06)]


def root(name, x):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = (x, 0, 0)
    e.rotation_euler = (0, 0, math.radians(-22))
    return e


# ---------- A : Peach Poling
P = PALETTE["A"]
rA = root("Poling_A", -2.15)
bodyA = lathe("Body", BODY_PROFILE, mat(P["body"], 0.18, sss=0.35), rA, lean=0.05)
bpy.context.view_layer.update()
face(bodyA, rA, blush_col=P["blush"])
# leaf sprout
blob("Stem", (0.0, 0.05, 0.93), (0.018, 0.018, 0.10), mat(P["stem"], 0.5), rA, rot=(math.radians(8), 0, 0), segs=10, rings=6)
blob("LeafL", (-0.11, 0.06, 1.04), (0.14, 0.035, 0.065), mat(P["leaf"], 0.35), rA, rot=(0, math.radians(-28), math.radians(8)), segs=16, rings=8)
blob("LeafR", (0.11, 0.06, 1.045), (0.15, 0.035, 0.07), mat(P["leaf"], 0.35), rA, rot=(0, math.radians(30), math.radians(-6)), segs=16, rings=8)
# satchel on the right side (strap = torus round the body)
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.5, radius2=0.5, depth=0.04)
ob = from_bm(bm, "Strap")
ob.location, ob.rotation_euler = (0.0, 0.0, 0.46), (math.radians(16), math.radians(-18), 0)
ob.scale = (1.18, 1.18, 1.0)
bm2 = bmesh.new()
bmesh.ops.create_cone(bm2, cap_ends=False, segments=48, radius1=0.5, radius2=0.5, depth=0.06)
ob2 = from_bm(bm2, "Strap")
ob2.location, ob2.rotation_euler = (0.0, 0.0, 0.40), (math.radians(14), math.radians(-18), 0)
ob2.scale = (1.20, 1.14, 1.0)
for o in (ob2,):
    put(o, mat(P["bag"], 0.55), rA)
bpy.data.objects.remove(ob, do_unlink=True)
bag = blob("Satchel", (0.60, -0.04, 0.27), (0.25, 0.16, 0.21), mat(P["bag"], 0.55), rA, rot=(0, math.radians(-12), math.radians(8)), segs=24, rings=14)
blob("SatchelFlap", (0.605, -0.12, 0.39), (0.255, 0.14, 0.115), mat(P["flap"], 0.5), rA, rot=(math.radians(-14), math.radians(-12), math.radians(8)), segs=24, rings=12)
blob("Clasp", (0.605, -0.26, 0.335), (0.05, 0.024, 0.05), mat(P["gold"], 0.25, 1.0), rA, segs=14, rings=8)

# ---------- B : Dew Poling
P = PALETTE["B"]
rB = root("Poling_B", 0.0)
bodyB = lathe("Body", TEAR_PROFILE, mat(P["body"], 0.14, sss=0.45), rB, lean=0.20, front_flat=0.94)
bpy.context.view_layer.update()
face(bodyB, rB, eye_x=0.20, eye_z=0.43, eye_s=1.08, smile_z=0.275, smile_w=0.062, cat=True, blush_z=0.32, blush_col=P["blush"])
# backpack on the back-right side so the 3/4 camera sees it, gold buckle badge on the front shoulder
blob("Pack", (0.58, 0.20, 0.34), (0.30, 0.17, 0.30), mat(P["bag"], 0.5), rB, rot=(0, 0, math.radians(-30)), segs=28, rings=16)
blob("PackFlap", (0.60, 0.22, 0.53), (0.30, 0.18, 0.13), mat(P["strap"], 0.5), rB, rot=(math.radians(10), 0, math.radians(-30)), segs=28, rings=12)
blob("PackBuckle", (0.74, 0.07, 0.43), (0.05, 0.022, 0.05), mat(P["gold"], 0.25, 1.0), rB, rot=(0, 0, math.radians(-30)), segs=14, rings=8)
blob("PackPocket", (0.80, -0.02, 0.24), (0.12, 0.06, 0.12), mat(P["strap"], 0.5), rB, rot=(0, 0, math.radians(-30)), segs=18, rings=10)
# floating sparkle (two crossed diamonds), faces the camera
for rot_y, sc_ in ((0, (0.16, 0.025, 0.05)), (0, (0.05, 0.025, 0.16))):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    st = from_bm(bm, "Star")
    st.location, st.scale = (-0.62, -0.10, 1.18), sc_
    put(st, mat(P["star"], 0.2, emit=1.2), rB, smooth=False)

# ---------- C : Honey Poling
P = PALETTE["C"]
rC = root("Poling_C", 2.15)
bodyC = lathe("Body", BODY_PROFILE, mat(P["body"], 0.18, sss=0.35), rC, lean=0.0)
bpy.context.view_layer.update()
face(bodyC, rC, eye_x=0.19, eye_z=0.38, eye_s=1.0, smile_z=0.24, smile_w=0.06, blush_z=0.28, blush_col=P["blush"])
# tied treasure sack worn like a hat
SACK = [(0.0, 0.0), (0.22, 0.0), (0.33, 0.06), (0.37, 0.16), (0.33, 0.28), (0.24, 0.38), (0.14, 0.44), (0.08, 0.50), (0.12, 0.55), (0.10, 0.60), (0.0, 0.62)]
sack = lathe("Sack", SACK, mat(P["sack"], 0.65), rC, segs=32, lean=0.0)
sack.location = (0.0, 0.08, 0.70)
sack.rotation_euler = (math.radians(-10), 0, math.radians(-8))
sack.scale = (1.35, 1.35, 1.35)
rope_pts = [(0.115 * math.cos(a), 0.115 * math.sin(a), 0.0) for a in [i * 2 * math.pi / 20 for i in range(21)]]
rp = curve_line("Rope", rope_pts, 0.022, mat(P["rope"], 0.7), rC)
rp.parent = sack
rp.location = (0.0, 0.0, 0.485)
rp.scale = (1.0, 1.0, 1.0)
def coin_disc(name, loc, r, rot):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r, radius2=r, depth=r * 0.22)
    c = from_bm(bm, name)
    c.location, c.rotation_euler = loc, rot
    put(c, mat(P["gold"], 0.3, 0.55), rC)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r * 0.72, radius2=r * 0.72, depth=r * 0.26)
    c2 = from_bm(bm, name + "Inner")
    c2.location, c2.rotation_euler = loc, rot
    put(c2, mat(P["coinEdge"], 0.4, 0.4), rC)
coin_disc("CoinTop", (0.22, 0.02, 1.60), 0.17, (math.radians(90), 0, math.radians(0)))
coin_disc("CoinSide", (0.36, -0.70, 0.17), 0.16, (math.radians(78), 0, math.radians(15)))
coin_disc("CoinSide2", (-0.40, -0.72, 0.10), 0.13, (math.radians(88), 0, math.radians(-20)))
# tiny stubby hands
for sx in (-1, 1):
    blob("Hand", (sx * 0.60, -0.14, 0.22), (0.11, 0.10, 0.11), mat(P["body"], 0.2, sss=0.35), rC, segs=16, rings=10)

# ------------------------------------------------------------------ stage, light, camera, render
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.001))
ground = bpy.context.object
ground.name = "Ground"
ground.data.materials.append(mat((0.55, 0.62, 0.82), 0.9))

w = bpy.context.scene.world or bpy.data.worlds.new("World")
bpy.context.scene.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (*lin((0.70, 0.76, 0.92)), 1)
bg.inputs["Strength"].default_value = 0.45


def area(name, loc, energy, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, col
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector((0, 0, 0.5)) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


area("Key", (-6.0, -6.0, 8.0), 650, 5.0, (1.0, 0.96, 0.9))
area("Fill", (6.0, -6.0, 3.5), 150, 6.0, (0.85, 0.92, 1.0))
area("Rim", (2.0, 7.0, 4.5), 500, 3.0, (0.8, 0.9, 1.0))

cam_d = bpy.data.cameras.new("Cam")
cam_d.type = "ORTHO"
cam_d.ortho_scale = 5.9
cam = bpy.data.objects.new("Cam", cam_d)
bpy.context.scene.collection.objects.link(cam)
cam.location = (0, -10.0, 4.2)
cam.rotation_euler = (Vector((0, 0, 0.70)) - cam.location).to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.camera = cam

sc = bpy.context.scene
for eng in ("CYCLES", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
if sc.render.engine == "CYCLES":
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    try:
        sc.cycles.device = "GPU"
    except Exception:
        pass
sc.render.resolution_x, sc.render.resolution_y = 1400, 600
sc.render.film_transparent = False
try:
    sc.view_settings.view_transform = "Standard"
except TypeError:
    pass
sc.render.filepath = os.path.join(OUT, "poling_concepts.png")
if os.path.exists(sc.render.filepath):
    os.remove(sc.render.filepath)
def _go():
    bpy.ops.render.render(write_still=True)
    return None
bpy.app.timers.register(_go, first_interval=1.0)
print("render queued", sc.render.filepath)
