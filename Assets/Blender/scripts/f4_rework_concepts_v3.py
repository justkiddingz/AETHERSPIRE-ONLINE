"""
Aetherspire Online - FLOOR 4 (Frostveil Peaks) monster concept set v3 (user 2026-12-09: "นายเลือกมาหรือไม่ก็ปั้นมาเป็นชุดให้ฉันเลือก").
Brief (user): strong SILHOUETTE readable from the shadow alone, un-animal proportions, MMO-quality character, personality, ONE fused mass (not parts stuck
together), designed face / eyes / pose.  Method: ellipsoids fused by voxel remesh into ONE surface (like the bear), faceted, painted in 2-3 tones by region,
face placed on the real surface by ray cast.  Three clearly different candidates:
  A  TSURARA    - icicle judge: inverted cone balanced on a needle tip, huge stern face, drip arms, ice moustache
  B  DUMPLING   - snowball bully: all head, stubby legs, two giant ice fists, cheeky grin with a cold-blue glow inside
  C  HERMIT     - moraine hermit: a mountain with a grumpy sleepy face in a cave mouth and long spidery arms
Output -> Assets/Blender/Floor4Rework/v3 (lineup.png, silhouette.png, faces.png).
Run: exec(open(r"<repo>/Assets/Blender/scripts/f4_rework_concepts_v3.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "Floor4Rework", "v3")
os.makedirs(OUT, exist_ok=True)
SCENE = "F4V3"
if SCENE in bpy.data.scenes:
    s = bpy.data.scenes[SCENE]
    for o in list(s.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    if len(bpy.data.scenes) > 1:
        bpy.data.scenes.remove(s)
sc = bpy.data.scenes.new(SCENE)
bpy.context.window.scene = sc


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def M(name, rgb, rough=0.6, emit=0.0, metal=0.0):
    key = "F4V3_" + name
    m = bpy.data.materials.get(key) or bpy.data.materials.new(key)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(rgb), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*lin(rgb), 1)
    b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*lin(rgb), 1)
    return m


# palette ---------------------------------------------------------------------------------------------
ICE_L = M("iceL", (0.86, 0.95, 1.0), 0.35)
ICE = M("ice", (0.58, 0.80, 0.96), 0.35)
ICE_D = M("iceD", (0.30, 0.50, 0.80), 0.4)
SNOW = M("snow", (0.95, 0.97, 1.0), 0.9)
SNOW_S = M("snowShade", (0.70, 0.78, 0.92), 0.9)
ROCK = M("rock", (0.46, 0.50, 0.60), 0.9)
ROCK_D = M("rockD", (0.30, 0.33, 0.44), 0.9)
ROCK_W = M("rockWarm", (0.55, 0.47, 0.44), 0.9)
SKIN = M("skin", (0.78, 0.84, 0.92), 0.7)
INK = M("ink", (0.04, 0.05, 0.10), 0.2)
WHITE = M("white", (1, 1, 1), 0.2, 0.6)
GLOW = M("glow", (0.45, 0.90, 1.0), 0.25, 3.0)
GLOW_S = M("glowSoft", (0.60, 0.95, 1.0), 0.25, 1.4)
CHEEK = M("cheek", (1.0, 0.55, 0.60), 0.8)
TOOTH = M("tooth", (1.0, 0.97, 0.88), 0.5)
CAVE = M("cave", (0.10, 0.11, 0.18), 0.95)


# geometry --------------------------------------------------------------------------------------------
def link(o):
    sc.collection.objects.link(o)
    return o


def ellipsoids(shapes, name):
    """shapes: (centre, radii[, yaw_deg, pitch_deg]) -> one bmesh object (not remeshed yet)"""
    bm = bmesh.new()
    for sh in shapes:
        c, r = sh[0], sh[1]
        rot = Matrix.Rotation(math.radians(sh[2]), 3, "Z") if len(sh) > 2 else Matrix.Identity(3)
        if len(sh) > 3:
            rot = rot @ Matrix.Rotation(math.radians(sh[3]), 3, "X")
        g = bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1.0)
        for v in g["verts"]:
            v.co = rot @ Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) + Vector(c)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me))


def fuse(ob, voxel=0.045, smooth=3, faces=1700, mats=()):
    """voxel remesh = ONE surface, relax, decimate to a faceted low-poly shell, flat shading"""
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    m = ob.modifiers.new("rm", "REMESH")
    m.mode = "VOXEL"
    m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(ob.data)
    bm.free()
    n = len(ob.data.polygons)
    d = ob.modifiers.new("dec", "DECIMATE")
    d.ratio = min(1.0, faces / max(n, 1))
    bpy.ops.object.modifier_apply(modifier=d.name)
    for p in ob.data.polygons:
        p.use_smooth = False
    for mt in mats:
        ob.data.materials.append(mt)
    ob.select_set(False)
    return ob


def paint(ob, rule):
    """rule(centre(Vector), normal(Vector)) -> material index (one fused mass, 2-3 tones by region)"""
    for p in ob.data.polygons:
        p.material_index = rule(p.center, p.normal)


def surf(ob, x, z, y_from=-8.0):
    """front surface point + normal at (x, z)"""
    bpy.context.view_layer.update()
    ok, loc, nrm, _ = ob.ray_cast(Vector((x, y_from, z)), Vector((0, 1, 0)))
    if not ok:
        raise RuntimeError("no surface at %.2f %.2f on %s" % (x, z, ob.name))
    return loc, nrm


def ell(c, r, mat, rot=(0, 0, 0), name="e", seg=(16, 10)):
    bm = bmesh.new()
    g = bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1.0)
    for v in g["verts"]:
        v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.location = c
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    for p in me.polygons:
        p.use_smooth = True
    return o


def eye(body, x, z, w, h, tilt=0.0, glow=None, lid=0.0, name="eye"):
    """glossy dark almond on the surface + two white highlights; optional glowing iris; lid = flat top cut (sleepy)"""
    loc, n = surf(body, x, z)
    c = loc + n * (h * 0.15)
    ell(c, (w, h * 0.45, h), INK, rot=(0, math.copysign(tilt, x) if x else tilt, 0), name=name)
    if glow:
        ell(c + Vector((0, -h * 0.25, -h * 0.1)), (w * 0.55, h * 0.3, h * 0.55), glow, name=name + "_iris")
    else:
        ell(c + Vector((w * 0.25, -h * 0.5, h * 0.4)), (w * 0.22, h * 0.12, w * 0.22), WHITE, name=name + "_hi")
        ell(c + Vector((-w * 0.28, -h * 0.5, -h * 0.4)), (w * 0.1, h * 0.08, w * 0.1), WHITE, name=name + "_hi2")
    if lid:
        ell(c + Vector((0, -h * 0.3, h * (1 - lid))), (w * 1.25, h * 0.55, h * lid + 0.01), None or SKIN, name=name + "_lid")


def brow(body, x, z, length, thick, angle_deg, mat, name="brow"):
    loc, n = surf(body, x, z)
    o = ell(loc + n * thick * 0.4, (length, thick, thick * 0.9), mat, rot=(0, -angle_deg if x > 0 else angle_deg, 0), name=name)
    return o


def smile(body, cx, cz, width, depth, mat, n=9, thick=0.04, open_glow=None):
    pts = []
    for i in range(n):
        t = i / (n - 1) * 2 - 1
        x, z = cx + t * width, cz - depth * (1 - t * t)
        loc, nr = surf(body, x, z)
        pts.append(loc)
        ell(loc + nr * 0.01, (thick * 1.2, thick, thick), mat, name="mouth")


# scene helpers ---------------------------------------------------------------------------------------
def ground(x, radius=1.9):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=radius, segments=48)
    me = bpy.data.meshes.new("pad")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M("pad", (0.88, 0.94, 1.0), 0.9))
    o = link(bpy.data.objects.new("pad", me))
    o.location = (x, 0, -0.01)
    return o


# =========================================================================================================
# A  TSURARA - icicle judge
# =========================================================================================================
def tsurara(X=-5.0):
    S = []
    chain = [(0.00, 0.06), (0.30, 0.12), (0.70, 0.22), (1.15, 0.36), (1.6, 0.5)]            # body: cone, tip down
    for z, r in chain:
        S.append(((X, 0.0, 0.1 + z), (r, r * 0.85, 0.3)))
    S.append(((X, 0.0, 2.15), (0.78, 0.6, 0.45)))                                            # shoulders / chest
    S.append(((X, -0.02, 2.75), (0.62, 0.56, 0.58)))                                         # HUGE head
    for s in (-1, 1):
        S.append(((X + s * 0.78, 0.0, 2.05), (0.26, 0.26, 0.26)))                            # shoulder knobs
        for z, r, l in ((1.7, 0.11, 0.38), (1.2, 0.085, 0.36), (0.78, 0.055, 0.3), (0.5, 0.03, 0.2)):
            S.append(((X + s * (0.86 + 0.02 * (1.7 - z)), 0.0, z), (r, r, l)))               # long drip arms
        for z, r, l in ((2.38, 0.09, 0.22), (1.98, 0.075, 0.32), (1.55, 0.05, 0.3), (1.3, 0.03, 0.18)):
            S.append(((X + s * 0.2, -0.5, z), (r, r, l)))                                    # ice moustache drips from the chin
    S.append(((X, -0.05, 3.28), (0.14, 0.14, 0.42)))                                         # crown spike (judge's cap)
    for s in (-1, 1):
        S.append(((X + s * 0.32, 0.0, 3.2), (0.1, 0.1, 0.34), 0, s * 14))
    body = ellipsoids(S, "Tsurara")
    fuse(body, voxel=0.04, smooth=3, faces=2200, mats=(ICE, ICE_L, ICE_D))
    paint(body, lambda c, n: 1 if c.z > 2.45 else (2 if c.z < 1.0 else 0))
    # face
    for s in (-1, 1):
        eye(body, X + s * 0.22, 2.78, 0.1, 0.085, tilt=0.35, glow=GLOW, lid=0.45, name="eye")
        brow(body, X + s * 0.24, 2.98, 0.17, 0.055, 24, ICE_D, name="brow")
    loc, n = surf(body, X, 2.55)
    ell(loc + n * 0.03, (0.07, 0.05, 0.1), ICE_D, name="nose")
    smile(body, X, 2.4, 0.14, -0.02, INK, n=5, thick=0.022)                                 # flat stern mouth
    # glowing heart seen through the chest
    loc, n = surf(body, X, 1.85)
    ell(loc + n * 0.0, (0.15, 0.05, 0.26), GLOW, name="heart")
    for k, z in enumerate((1.45, 1.1, 0.75)):                                                # cracks of light down the body
        loc, n = surf(body, X + (0.06 if k % 2 else -0.06), z)
        ell(loc, (0.012, 0.012, 0.14), GLOW_S, rot=(0, 18 if k % 2 else -18, 0), name="crack")
    ground(X)
    return body


# =========================================================================================================
# B  DUMPLING - snowball bully
# =========================================================================================================
def dumpling(X=0.0):
    S = [((X, 0.0, 1.05), (1.0, 0.92, 0.9)),                                                  # the big head-body
         ((X, -0.1, 1.45), (0.78, 0.7, 0.55)),
         ((X, 0.05, 0.55), (0.82, 0.8, 0.45))]
    for s in (-1, 1):
        S.append(((X + s * 0.45, -0.05, 0.22), (0.3, 0.34, 0.22)))                            # stubby feet
        S.append(((X + s * 1.0, -0.05, 0.95), (0.3, 0.26, 0.26)))                             # shoulders
        S.append(((X + s * 1.32, -0.28, 0.72), (0.52, 0.5, 0.48)))                            # GIANT fists
        S.append(((X + s * 1.58, -0.38, 0.9), (0.2, 0.2, 0.2)))                               # knuckle bumps
        S.append(((X + s * 1.5, -0.62, 0.7), (0.2, 0.2, 0.2)))
        S.append(((X + s * 0.55, 0.15, 1.78), (0.18, 0.18, 0.16)))                            # ear tufts
    S.append(((X, 0.0, 1.98), (0.1, 0.1, 0.3)))                                               # one ice curl on top
    S.append(((X + 0.08, 0.0, 2.2), (0.06, 0.06, 0.2), 0, 25))
    body = ellipsoids(S, "Dumpling")
    fuse(body, voxel=0.045, smooth=3, faces=1800, mats=(SNOW, SNOW_S, ICE))
    paint(body, lambda c, n: 2 if abs(c.x - X) > 0.85 and c.z < 1.3 and c.y < 0.2 else (1 if c.z < 0.62 or n.z < -0.3 else 0))
    for s in (-1, 1):
        eye(body, X + s * 0.38, 1.38, 0.14, 0.2, tilt=0.0, name="eye")
        brow(body, X + s * 0.38, 1.7, 0.24, 0.07, -22, INK, name="brow")                     # cheeky arched brows
        loc, n = surf(body, X + s * 0.66, 1.08)
        ell(loc + n * 0.01, (0.14, 0.04, 0.09), CHEEK, name="cheek")
    # wide cheeky grin with a cold glow inside
    loc, n = surf(body, X, 1.03)
    ell(loc + n * -0.01, (0.46, 0.06, 0.2), GLOW, name="mouthGlow")
    smile(body, X, 1.12, 0.48, 0.2, INK, n=11, thick=0.034)
    for s in (-1, 1):
        loc, n = surf(body, X + s * 0.14, 1.0)
        ell(loc + n * 0.02, (0.08, 0.04, 0.1), TOOTH, name="tooth")
    ground(X)
    return body


# =========================================================================================================
# C  MORAINE HERMIT - a grumpy mountain
# =========================================================================================================
def hermit(X=5.2):
    S = [((X, 0.1, 0.62), (1.45, 1.2, 0.62)),
         ((X, 0.12, 1.2), (1.12, 0.95, 0.62)),
         ((X, 0.18, 1.8), (0.74, 0.62, 0.55)),
         ((X + 0.05, 0.2, 2.3), (0.4, 0.36, 0.42)),
         ((X - 0.3, 0.1, 1.5), (0.5, 0.5, 0.5))]
    for s in (-1, 1):
        S.append(((X + s * 1.05, -0.15, 1.35), (0.34, 0.34, 0.34)))                            # shoulders
        S.append(((X + s * 1.3, -0.45, 1.0), (0.16, 0.16, 0.5), 0, 28 * s * 0))                # long thin arms
        S.append(((X + s * 1.55, -0.95, 0.55), (0.13, 0.13, 0.5), 0, -35))
        S.append(((X + s * 1.62, -1.45, 0.16), (0.34, 0.4, 0.15)))                             # big palm on the ground
        for k in (-1, 0, 1):
            S.append(((X + s * 1.62 + k * 0.15, -1.82, 0.13), (0.07, 0.2, 0.07)))              # fingers
    S.append(((X, -0.95, 0.88), (0.42, 0.42, 0.42)))                                           # the head poking out
    S.append(((X, -1.18, 0.55), (0.3, 0.2, 0.22)))                                             # snow beard
    body = ellipsoids(S, "Hermit")
    fuse(body, voxel=0.05, smooth=2, faces=2200, mats=(ROCK, ROCK_D, SNOW, SKIN, ROCK_W, CAVE))
    def rule(c, n):
        if (abs(c.x - X) < 0.5 and c.y < -0.7 and 0.55 < c.z < 1.3 and c.y > -1.3):
            return 3                                                                           # the hermit's face = skin
        if c.y < -1.0 and c.z < 0.35:
            return 3                                                                           # hands
        if c.z > 1.85 or (c.z > 1.45 and n.z > 0.55):
            return 2                                                                           # snow cap
        band = int((c.z + 5) * 3.2) % 3
        return (0, 1, 4)[band]
    paint(body, rule)
    loc, n = surf(body, X, 1.02)
    ell((X, -0.78, 0.95), (0.62, 0.4, 0.62), CAVE, name="caveMouth")                          # dark cave mouth behind the face
    ell((X, -0.7, 0.58), (0.7, 0.4, 0.14), SNOW, name="snowLip")
    for s in (-1, 1):
        eye(body, X + s * 0.16, 0.95, 0.1, 0.11, tilt=0.3, glow=GLOW, lid=0.6, name="eye")      # sleepy glowing eyes
        brow(body, X + s * 0.18, 1.12, 0.2, 0.07, -28, ROCK_D, name="brow")                    # heavy furrowed brows
    loc, n = surf(body, X, 0.83)
    ell(loc + n * 0.03, (0.07, 0.06, 0.07), SKIN, name="nose")
    smile(body, X, 0.62, 0.13, -0.05, INK, n=5, thick=0.025)                                  # grumpy frown
    for k, (x, z, a) in enumerate(((-0.55, 1.65, 20), (0.5, 1.45, -25), (-0.7, 1.1, -15), (0.72, 0.85, 22), (0.0, 1.9, 8))):
        loc, nn = surf(body, X + x, z)
        ell(loc + nn * 0.01, (0.014, 0.014, 0.2), GLOW_S, rot=(0, a, 0), name="crack")           # cracks that glow when angry
    ground(X, 2.1)
    return body


# build ---------------------------------------------------------------------------------------------------
bodies = [tsurara(), dumpling(), hermit()]
names = ["A  TSURARA", "B  DUMPLING", "C  MORAINE HERMIT"]
subs = ["icicle judge", "snowball bully", "grumpy mountain"]

# lights / world / labels
w = bpy.data.worlds.new("F4V3_World")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (*lin((0.62, 0.72, 0.9)), 1)
bg.inputs["Strength"].default_value = 1.1
sc.world = w
for nm, loc, e, col in (("key", (-5, -6, 8), 2.6, (1.0, 0.97, 0.92)), ("fill", (6, -5, 4), 1.1, (0.8, 0.88, 1.0)), ("rim", (0, 7, 6), 2.0, (0.75, 0.9, 1.0))):
    ld = bpy.data.lights.new(nm, "SUN")
    ld.energy = e
    ld.color = col
    lo = link(bpy.data.objects.new(nm, ld))
    lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def label(text, x, size=0.28, y=-2.7, z=0.0):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = text
    cu.size = size
    cu.align_x = "CENTER"
    ob = link(bpy.data.objects.new("lbl", cu))
    ob.location = (x, y, z)
    ob.rotation_euler = (math.radians(70), 0, 0)
    ob.data.materials.append(M("lbl", (0.1, 0.15, 0.3), 0.8))


for x, t, s in zip((-5.0, 0.0, 5.2), names, subs):
    label(t, x, 0.3, -2.3)
    label(s, x, 0.17, -2.75)

cam = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
sc.camera = cam
cam.data.lens = 40


def aim(frm, to):
    cam.location = frm
    cam.rotation_euler = (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()


def render(file, w=2400, h=1000):
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
        try:
            r.engine = eng
            break
        except TypeError:
            continue
    r.filepath = os.path.join(OUT, file)
    bpy.ops.render.render(write_still=True)


aim((0.2, -17.5, 5.2), (0.2, 0, 1.55))
render("lineup.png")

# silhouette sheet: everything pure black on white
saved = {}
for o in sc.objects:
    if o.type == "MESH" and o.name != "pad":
        saved[o] = [s.material for s in o.material_slots]
sil = M("sil", (0, 0, 0), 1.0)
for o in saved:
    for s in o.material_slots:
        s.material = sil
for o in sc.objects:
    if o.name == "pad" or o.name == "lbl":
        o.hide_render = True
bg.inputs["Color"].default_value = (1, 1, 1, 1)
bg.inputs["Strength"].default_value = 1.0
render("silhouette.png", 2400, 800)
for o, ms in saved.items():
    for s, m in zip(o.material_slots, ms):
        s.material = m
for o in sc.objects:
    o.hide_render = False
bg.inputs["Color"].default_value = (*lin((0.62, 0.72, 0.9)), 1)

# face close-ups
for i, (x, z) in enumerate(((-5.0, 2.75), (0.0, 1.2), (5.2, 1.0))):
    aim((x, -4.2, z + 0.3), (x, 0, z))
    render("face_%d.png" % i, 900, 900)
print("F4V3 built ->", OUT)
