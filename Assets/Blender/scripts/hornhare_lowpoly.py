"""
Aetherspire Online - Hornhare (Floor 1 zone 1, Lv1-4), low-poly faceted, same method as bear_lowpoly.py.
A chubby hare with one forward-curving horn on its forehead. Charges/headbutts with the horn.
Builds 3 colour variants (Brown/Grey/White) in their own scene "Hornhare", each in collection
"Hornhare_<V>" under an empty "<V>_Root". Units metres, Z up, front = -Y, feet at Z=0.
Separate parts (for poses in MonsterVisualClient): Body, EarL/EarR (origin at ear base),
LegFL/FR (origin at shoulder), LegBL/BR (origin at hip), Tail. Face parts are parented to Body.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion

SCENE = "Hornhare"
VARIANTS = {
    "Brown": {"fur": (0.70, 0.50, 0.33), "furDark": (0.56, 0.38, 0.24), "cream": (0.95, 0.88, 0.76)},
    "Grey":  {"fur": (0.56, 0.57, 0.60), "furDark": (0.43, 0.44, 0.48), "cream": (0.88, 0.88, 0.88)},
    "White": {"fur": (0.95, 0.94, 0.91), "furDark": (0.84, 0.83, 0.81), "cream": (0.99, 0.97, 0.94)},
}
SHARED = {"pink": (0.94, 0.62, 0.62), "dark": (0.12, 0.09, 0.09), "white": (0.98, 0.97, 0.93),
          "horn": (0.93, 0.84, 0.62), "hornTip": (0.66, 0.50, 0.30)}
for _v in VARIANTS.values():
    _v.update(SHARED)
OFFSET_X = {"Brown": 0.0, "Grey": 1.0, "White": -1.0}


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name, variant="Brown"):
    mname = f"Hornhare_{variant}_{name}"
    m = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    m.use_nodes = True
    c = VARIANTS[variant][name]
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(c), 1)
    bsdf.inputs["Roughness"].default_value = 0.85
    m.diffuse_color = (*lin(c), 1)
    return m


# ---------- own scene (do not touch other scenes)
sc = bpy.data.scenes.get(SCENE)
if sc:
    for ob in list(sc.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(sc.collection.children):
        bpy.data.collections.remove(c)
else:
    sc = bpy.data.scenes.new(SCENE)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)
bpy.context.window.scene = sc
coll = bpy.data.collections.new("Hornhare_base")
sc.collection.children.link(coll)


def link(ob):
    coll.objects.link(ob)
    return ob


def finish(ob, colname):
    ob["col"] = colname
    ob.data.materials.clear()
    ob.data.materials.append(material(colname))
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob


def apply_mods(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    me.name = ob.name
    bpy.data.meshes.remove(old)


def lowpoly(ob, faces, planar_deg=7.0):
    n = len(ob.data.polygons)
    if n > faces:
        m = ob.modifiers.new("Dec", "DECIMATE")
        m.decimate_type = "COLLAPSE"
        m.ratio = faces / n
        apply_mods(ob)
    if planar_deg:
        m = ob.modifiers.new("Planar", "DECIMATE")
        m.decimate_type = "DISSOLVE"
        m.angle_limit = math.radians(planar_deg)
        ob.modifiers.new("Tri", "TRIANGULATE")
        apply_mods(ob)
    return ob


def blob(name, shapes, voxel=0.015, origin=None):
    """Union of ellipsoids [(center, radii[, rotX_deg])] fused by voxel remesh."""
    bm = bmesh.new()
    for s in shapes:
        c, r = s[0], s[1]
        rot = Matrix.Rotation(math.radians(s[2]), 3, "X") if len(s) > 2 else Matrix.Identity(3)
        g = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
        for v in g["verts"]:
            v.co = rot @ Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) + Vector(c)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    m = ob.modifiers.new("Remesh", "REMESH")
    m.mode = "VOXEL"
    m.voxel_size = voxel
    apply_mods(ob)
    if origin is not None:
        o = Vector(origin)
        ob.data.transform(Matrix.Translation(-o))
        ob.location = o
    return ob


def gem(name, colname, center, radii, quat=None, segs=8, rings=6):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = center
    if quat is not None:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = quat
    return finish(ob, colname)


def hit(ob, x, z, y_from=-5.0, d=(0, 1, 0)):
    bpy.context.view_layer.update()
    inv = ob.matrix_world.inverted()
    o = inv @ Vector((x, y_from, z)) if y_from is not None else inv @ Vector((x, -5, z))
    dd = (inv.to_3x3() @ Vector(d)).normalized()
    ok, loc, nrm, _ = ob.ray_cast(o, dd)
    if not ok:
        raise RuntimeError(f"no hit on {ob.name} at x={x} z={z}")
    n = (ob.matrix_world.to_3x3() @ nrm).normalized()
    return ob.matrix_world @ loc, n


def decal(name, colname, src, x, z, radii, roll=0.0, segs=10, rings=6, lift=0.004, thick=0.012):
    p, n = hit(src, x, z)
    q = (-n).to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), math.radians(roll))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings * 2, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 1e-4], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * radii[0], v.co.y * 0.02, v.co.z * radii[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = q
    ob.location = p
    sw = ob.modifiers.new("Wrap", "SHRINKWRAP")
    sw.target = src
    sw.wrap_method = "NEAREST_SURFACEPOINT"
    sw.offset = lift
    so = ob.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = thick
    so.offset = 0.0
    apply_mods(ob)
    return finish(ob, colname)


def bars(name, colname, p, n, length, width, angles):
    """Crossed flat bars on the surface (X eyes, shown only in Death)."""
    bm = bmesh.new()
    for a in angles:
        q = (-n).to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), math.radians(a))
        g = bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=1.0)
        for v in g["verts"]:
            v.co = q @ Vector((v.co.x * length, v.co.y * 0.012, v.co.z * width)) + n * 0.008
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = p
    return finish(ob, colname)


def horn_mesh(name, base, length=0.24, r0=0.05, sides=6, rings=6, curl=55):
    """Tapered faceted horn growing up from base, curving forward (-Y) by `curl` degrees."""
    bm = bmesh.new()
    loops = []
    for i in range(rings + 1):
        t = i / rings
        ang = math.radians(curl * t)
        # arc in the YZ plane, starting straight up
        rad = length / math.radians(curl)
        cy, cz = -rad * (1 - math.cos(ang)), rad * math.sin(ang)
        r = r0 * (1 - t) + 0.004
        tw = math.radians(25 * t)  # slight spiral twist
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides + tw
            lx, lz = math.cos(a) * r, math.sin(a) * r
            # cross-section plane: x axis + arc normal (cos ang, sin ang) in YZ
            ring.append(bm.verts.new((lx, cy + lz * math.cos(ang), cz + lz * math.sin(ang))))
        loops.append(ring)
    for a, b in zip(loops, loops[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(list(reversed(loops[0])))
    tip = bm.verts.new(sum((v.co for v in loops[-1]), Vector()) / sides + Vector((0, -0.015, 0.0)))
    for k in range(sides):
        bm.faces.new((loops[-1][k], loops[-1][(k + 1) % sides], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = base
    return finish(ob, "horn")


# ---------- body: round haunch-heavy sitting hare, big head
body = blob("Body", [
    ((0, 0.10, 0.25), (0.25, 0.27, 0.23)),        # rump / haunches
    ((0, -0.08, 0.30), (0.20, 0.20, 0.21)),       # chest
    ((0, -0.20, 0.55), (0.20, 0.19, 0.18)),       # head
    ((-0.12, -0.27, 0.49), (0.10, 0.09, 0.085)),  # cheek fluff L
    ((0.12, -0.27, 0.49), (0.10, 0.09, 0.085)),   # cheek fluff R
    ((0, -0.13, 0.42), (0.13, 0.13, 0.12)),       # neck
])
lowpoly(body, 300)
finish(body, "fur")

# ---------- face
mz = 0.5
mp, mn = hit(body, 0, mz)
muzzle = gem("Muzzle", "cream", mp + Vector((0, 0.025, 0)), (0.095, 0.06, 0.06), segs=8, rings=6)
np_, _ = hit(muzzle, 0, mz + 0.03)
gem("Nose", "pink", np_ + Vector((0, 0.006, 0)), (0.03, 0.018, 0.022), segs=6, rings=4)
tp, _ = hit(muzzle, 0, mz - 0.03)
gem("Teeth", "white", tp + Vector((0, 0.006, -0.008)), (0.024, 0.01, 0.022), segs=6, rings=4)

for side, s in (("L", -1), ("R", 1)):
    xp, xn = hit(body, s * 0.095, 0.59)
    bars("EyeX" + side, "dark", xp, xn, 0.045, 0.011, (45, -45))
    decal("Eye" + side, "dark", body, s * 0.095, 0.59, (0.042, 0, 0.05), roll=s * 8)
    ep, en = hit(body, s * 0.085, 0.61)
    gem("Shine" + side, "white", ep + en * 0.012, (0.012, 0.006, 0.012), segs=6, rings=4)
    decal("Brow" + side, "furDark", body, s * 0.1, 0.655, (0.06, 0, 0.016), roll=-s * 24, segs=8, rings=3)

decal("Belly", "cream", body, 0, 0.27, (0.15, 0, 0.17), segs=12, rings=6)

# ---------- horn on the forehead
hp, hn = hit(body, 0, 0.67)
horn = horn_mesh("Horn", hp + Vector((0, 0.035, -0.025)), length=0.3, r0=0.058, curl=75)
horn.rotation_euler.x = math.radians(-8)
# darker band rings near the base (two flat rings)
HORN_R = 0.3 / math.radians(75)  # arc radius of the horn (length / curl)
for i, (s_, rr) in enumerate(((0.04, 0.056), (0.1, 0.044))):  # s_ = distance along the horn
    a = s_ / HORN_R
    band = gem(f"HornBand{i}", "hornTip", (0, 0, 0), (rr, rr, 0.01), segs=6, rings=3)
    band.parent = horn
    band.location = (0, -HORN_R * (1 - math.cos(a)), HORN_R * math.sin(a))
    band.rotation_euler.x = a

# ---------- ears (origin at base), long and slightly drooping out/back
for side, s in (("L", -1), ("R", 1)):
    base = (s * 0.09, -0.14, 0.68)
    ear = blob("Ear" + side, [((base[0], base[1], base[2] + 0.2), (0.06, 0.03, 0.21))],
               voxel=0.012, origin=base)
    lowpoly(ear, 60)
    finish(ear, "fur")
    inner = decal("EarIn" + side, "pink", ear, base[0], base[2] + 0.2, (0.035, 0, 0.15), segs=8, rings=4)
    inner.parent = ear
    inner.matrix_parent_inverse = ear.matrix_world.inverted()
    ear.rotation_euler = (math.radians(18), math.radians(s * 16), 0)

# ---------- legs
for name, x, y, shapes, piv in (
    ("FL", -0.085, -0.17, [((-0.085, -0.17, 0.11), (0.05, 0.055, 0.12)), ((-0.085, -0.2, 0.025), (0.055, 0.07, 0.03))], (-0.085, -0.16, 0.25)),
    ("FR", 0.085, -0.17, [((0.085, -0.17, 0.11), (0.05, 0.055, 0.12)), ((0.085, -0.2, 0.025), (0.055, 0.07, 0.03))], (0.085, -0.16, 0.25)),
    ("BL", -0.2, 0.06, [((-0.2, 0.12, 0.16), (0.09, 0.15, 0.13)), ((-0.19, -0.02, 0.035), (0.07, 0.17, 0.04))], (-0.2, 0.12, 0.22)),
    ("BR", 0.2, 0.06, [((0.2, 0.12, 0.16), (0.09, 0.15, 0.13)), ((0.19, -0.02, 0.035), (0.07, 0.17, 0.04))], (0.2, 0.12, 0.22)),
):
    leg = blob("Leg" + name, shapes, voxel=0.012, origin=piv)
    for v in leg.data.vertices:
        if v.co.z + piv[2] < 0:
            v.co.z = -piv[2]
    lowpoly(leg, 90)
    finish(leg, "furDark" if name[0] == "B" else "fur")

# ---------- puff tail
gem("Tail", "cream", (0, 0.36, 0.3), (0.085, 0.075, 0.085), segs=7, rings=5)

# ---------- body pivot + parenting
PIV = Vector((0, 0.0, 0.28))
body.data.transform(Matrix.Translation(-PIV))
body.location = PIV
bpy.context.view_layer.update()
for n in ["Muzzle", "Nose", "Teeth", "EyeL", "EyeR", "ShineL", "ShineR", "BrowL", "BrowR", "EyeXL", "EyeXR", "Belly",
          "Horn", "EarL", "EarR", "Tail"]:
    o = bpy.data.objects[n]
    mw = o.matrix_world.copy()
    o.parent = body
    o.matrix_parent_inverse = body.matrix_world.inverted()
    o.matrix_world = mw
bpy.context.view_layer.update()
base = list(coll.objects)

# ---------- colour variants
for V in VARIANTS:
    vc = bpy.data.collections.new(f"Hornhare_{V}")
    sc.collection.children.link(vc)
    root = bpy.data.objects.new(f"{V}_Root", None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 0.2
    vc.objects.link(root)
    mp_ = {}
    for o in base:
        c = o.copy()
        if o.data:
            c.data = o.data.copy()
            c.data.name = f"{V}_{o.name}"
            c.data.materials.clear()
            c.data.materials.append(material(o["col"], V))
        c.name = f"{V}_{o.name}"
        vc.objects.link(c)
        mp_[o] = c
    for o, c in mp_.items():
        if o.parent is not None:
            c.parent = mp_[o.parent]
            c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        else:
            c.parent = root
            c.matrix_parent_inverse = Matrix.Identity(4)
    root.location.x = OFFSET_X[V]
for o in base:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.collections.remove(coll)

# ---------- simple light/world for previews
if not any(o.type == "LIGHT" for o in sc.objects):
    ld = bpy.data.lights.new("HH_Sun", "SUN")
    ld.energy = 3.0
    lo = bpy.data.objects.new("HH_Sun", ld)
    lo.rotation_euler = (math.radians(50), 0, math.radians(30))
    sc.collection.objects.link(lo)
if sc.world is None:
    sc.world = bpy.data.worlds.new("HH_World")
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.45, 0.5, 0.55, 1)
bg.inputs[1].default_value = 1.0
bpy.context.view_layer.update()

tot = sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH" and o.name.startswith("Brown_"))
h = max((o.matrix_world @ Vector(c)).z for o in sc.objects if o.name.startswith("Brown_") and o.type == "MESH"
        for c in o.bound_box)
print("[HORNHARE] faces per hare", tot, "height m", round(h, 3))


# ---------- animation (preview in Blender; in-game poses are written in MonsterVisualClient)
def animate(V):
    g = lambda n: bpy.data.objects[f"{V}_{n}"]
    B, EL, ER, N = g("Body"), g("EarL"), g("EarR"), g("Nose")
    legs = {k: g("Leg" + k) for k in ("FL", "FR", "BL", "BR")}
    alive = [g(n) for n in ("EyeL", "EyeR", "ShineL", "ShineR", "BrowL", "BrowR")]
    eyex = [g("EyeXL"), g("EyeXR")]
    movers = [B, EL, ER, N, *legs.values()]
    rest = {o: (o.location.copy(), o.rotation_euler.copy()) for o in movers}
    body_rest = B.matrix_basis.copy()
    for o in movers + alive + eyex:
        o.animation_data_clear()
    prefs = bpy.context.preferences.edit

    def key(o, f, dl=(0, 0, 0), dr=(0, 0, 0)):
        l0, r0 = rest[o]
        o.location = l0 + Vector(dl)
        o.rotation_euler = (r0.x + math.radians(dr[0]), r0.y + math.radians(dr[1]), r0.z + math.radians(dr[2]))
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)

    def vis(f, dead):  # hidden parts by scale 0/1 (Roblox: Transparency)
        old = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "CONSTANT"
        for o in alive + eyex:
            on = (o in eyex) == dead
            o.scale = (1, 1, 1) if on else (0, 0, 0)
            o.keyframe_insert("scale", frame=f)
        prefs.keyframe_new_interpolation_type = old

    Z = ((0, 0, 0), (0, 0, 0))

    def pose(f, body=Z, lg=None, ears=Z, dead=False):
        """ears: one (loc, rot) mirrored to both ears, or a list [left, right]."""
        key(B, f, *body)
        # legs are not parented to Body (separate MeshParts), so carry them with the body's move/turn
        D = B.matrix_basis @ body_rest.inverted()
        lg = lg or {}
        for k, o in legs.items():
            key(o, f, *lg.get(k, Z))
            M = D @ o.matrix_basis
            o.rotation_euler = M.to_euler("XYZ", o.rotation_euler)
            o.location = M.to_translation()
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
        if isinstance(ears, list):
            el, er = ears
        else:
            el, er = ears, (ears[0], (ears[1][0], -ears[1][1], ears[1][2]))
        key(EL, f, *el)
        key(ER, f, *er)
        key(N, f)
        vis(f, dead)

    # Rotation X: + = nose down / foot swings back (+Y); - = nose up / foot swings forward (-Y).
    # ---- Idle (1-48, loop): breathing bob, look left/right, one flick per ear, sniffing nose
    for f, dz, rx, rz in ((1, 0, 0, 0), (8, 0.006, -1.5, 0), (14, 0.008, -2, 12), (20, 0.006, -1.5, 12),
                          (26, 0, 0, 0), (32, 0.006, -1.5, -10), (38, 0.008, -2, -10), (44, 0.004, -1, 0),
                          (48, 0, 0, 0)):
        key(B, f, (0, 0, dz), (rx, 0, rz))
    for o, s, t0 in ((EL, -1, 10), (ER, 1, 30)):
        for f, dr in ((1, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + 2, (-22, s * 10, 0)), (t0 + 4, (6, -s * 3, 0)),
                      (t0 + 7, (0, 0, 0)), (48, (0, 0, 0))):
            key(o, f, dr=dr)
    for i, f in enumerate([1, *range(3, 48, 3), 48]):
        key(N, f, (0, 0, 0.006 if (i % 2 and f != 48) else 0))
    for o in legs.values():
        key(o, 1)
        key(o, 48)
    vis(1, False)

    # ---- Walk (60-84, loop): two bunny hops of 12 frames - crouch, push off, airborne, front paws land
    rest_hop = ({"FL": ((0, 0, 0), (8, 0, 0)), "FR": ((0, 0, 0), (8, 0, 0)),
                 "BL": ((0, 0, 0), (-12, 0, 0)), "BR": ((0, 0, 0), (-12, 0, 0))})

    def hop(t):
        pose(t, ((0, 0, -0.02), (6, 0, 0)), rest_hop)
        pose(t + 3, ((0, 0, 0.07), (-12, 0, 0)),
             {"FL": ((0, 0, 0), (-45, 0, 0)), "FR": ((0, 0, 0), (-45, 0, 0)),
              "BL": ((0, 0, 0), (50, 0, 0)), "BR": ((0, 0, 0), (50, 0, 0))}, ((0, 0, 0), (-28, -6, 0)))
        pose(t + 6, ((0, 0, 0.1), (-2, 0, 0)),
             {"FL": ((0, 0, 0), (-30, 0, 0)), "FR": ((0, 0, 0), (-30, 0, 0)),
              "BL": ((0, 0, 0), (30, 0, 0)), "BR": ((0, 0, 0), (30, 0, 0))}, ((0, 0, 0), (-20, -4, 0)))
        pose(t + 9, ((0, 0, 0.025), (10, 0, 0)),
             {"BL": ((0, 0, 0), (-25, 0, 0)), "BR": ((0, 0, 0), (-25, 0, 0))}, ((0, 0, 0), (8, 3, 0)))
    pose(48)
    hop(60)
    hop(72)
    pose(84, ((0, 0, -0.02), (6, 0, 0)), rest_hop)

    # ---- Attack (100-136): wind up low + rump wiggle, lunge horn-first (hit 118), bounce back
    crouch = {"FL": ((0, 0.02, 0), (12, 0, 0)), "FR": ((0, 0.02, 0), (12, 0, 0)),
              "BL": ((0, 0, 0), (-18, 0, 0)), "BR": ((0, 0, 0), (-18, 0, 0))}
    back = ((0, 0, 0), (-30, -8, 0))
    pose(100)
    pose(106, ((0, 0.07, -0.05), (16, 0, 4)), crouch, back)
    pose(109, ((0, 0.07, -0.05), (16, 0, -4)), crouch, back)
    pose(112, ((0, 0.08, -0.06), (18, 0, 0)), crouch, back)
    stretch = {"FL": ((0, 0, 0.02), (-55, 0, 0)), "FR": ((0, 0, 0.02), (-55, 0, 0)),
               "BL": ((0, 0, 0), (60, 0, 0)), "BR": ((0, 0, 0), (60, 0, 0))}
    pose(115, ((0, -0.3, 0.08), (20, 0, 0)), stretch, ((0, 0, 0), (-45, -10, 0)))
    pose(118, ((0, -0.45, 0.04), (26, 0, 0)), stretch, ((0, 0, 0), (-50, -12, 0)))
    pose(122, ((0, -0.36, 0.06), (-8, 0, 0)),
         {k: ((0, 0, 0), (-20 if k[0] == "F" else 20, 0, 0)) for k in legs}, ((0, 0, 0), (15, 5, 0)))
    pose(128, ((0, -0.15, 0.0), (4, 0, 0)), None, ((0, 0, 0), (-6, 0, 0)))
    pose(136)

    # ---- Death (150-200): flinch with X eyes, topple onto its side, small bounce, ears flop, hold
    pose(150)
    pose(154, ((0, 0.06, 0.04), (-14, 0, 0)), None, ((0, 0, 0), (-30, -15, 0)), dead=True)
    limp = {"FL": ((0, 0, 0), (-25, 0, 10)), "FR": ((0, 0, 0), (-30, 0, -5)),
            "BL": ((0, 0, 0), (-35, 0, 10)), "BR": ((0, 0, 0), (-40, 0, -5))}
    side = ((0.06, 0.02, 0.01), (0, 88, 0))  # lying on its side, resting on the ground (min z ~0)
    pose(166, side, limp, ((0, 0, 0), (-10, -20, 0)), dead=True)
    pose(171, ((0.06, 0.02, 0.035), (0, 82, 0)), limp, ((0, 0, 0), (-25, -25, 0)), dead=True)
    flop = [((0, 0, 0), (-60, 25, 0)), ((0, 0, 0), (-70, -10, 0))]
    pose(176, side, limp, flop, dead=True)
    pose(200, side, limp, flop, dead=True)


for V in VARIANTS:
    animate(V)
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 200
sc.timeline_markers.clear()
for nm, f in (("Idle", 1), ("Idle_end", 48), ("Walk", 60), ("Walk_end", 84), ("Attack", 100),
              ("Attack_hit", 118), ("Attack_end", 136), ("Death", 150), ("Death_end", 200)):
    sc.timeline_markers.new(nm, frame=f)
sc.frame_set(1)
print("[HORNHARE] keyed: Idle 1-48, Walk 60-84, Attack 100-136 (hit 118), Death 150-200")
