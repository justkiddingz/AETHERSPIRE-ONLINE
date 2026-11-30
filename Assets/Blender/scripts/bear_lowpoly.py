"""
Aetherspire Online - Thornback Bear v2 (low-poly faceted, ref: monster_ref/bear.png)
Run inside Blender (live MCP or headless). Builds 3 colour variants (Brown/Black/White), each in its
own collection "ThornbackBear_<V>" under an empty "<V>_Root", with keyframed animations on one timeline:
  Idle 1-48 (loop) | Attack 60-96 (hit frame 78) | Death 110-160 (ends lying down)
Hidden parts toggled by scale 0/1 (in Roblox: Transparency): Mouth(+Fangs) in Attack, EyeX in Death.

Method: overlapping ellipsoids fused by voxel remesh (one organic body, no stuck-on balloons) ->
collapse decimate to a target face count -> planar merge -> flat shading (faceted low-poly look).
Each colour is a separate object (Roblox MeshPart = one colour).
Units metres, Z up, front = -Y, feet at Z=0. Legs have their origin at the hip, Body at the belly centre.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion

COLL = "ThornbackBear_base"
VARIANTS = {  # sRGB picked from the ref (incl. its colour-variant panel)
    "Brown": {"fur": (0.56, 0.31, 0.21), "furDark": (0.42, 0.22, 0.15), "cream": (0.91, 0.76, 0.62),
              "pink": (0.91, 0.64, 0.55), "dark": (0.15, 0.09, 0.08)},
    "Black": {"fur": (0.24, 0.23, 0.26), "furDark": (0.17, 0.16, 0.19), "cream": (0.47, 0.45, 0.48),
              "pink": (0.72, 0.48, 0.50), "dark": (0.06, 0.05, 0.06)},
    "White": {"fur": (0.93, 0.92, 0.90), "furDark": (0.80, 0.79, 0.78), "cream": (0.84, 0.80, 0.76),
              "pink": (0.93, 0.66, 0.64), "dark": (0.13, 0.11, 0.12)},
}
SHARED = {"mouth": (0.62, 0.20, 0.20), "white": (0.97, 0.95, 0.90)}
for _v in VARIANTS.values():
    _v.update(SHARED)
OFFSET_X = {"Brown": 0.0, "Black": 2.0, "White": -2.0}


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name, variant="Brown"):
    mname = f"Bear_{variant}_{name}"
    m = bpy.data.materials.get(mname)
    if not m:
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
    c = VARIANTS[variant][name]
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(c), 1)
    bsdf.inputs["Roughness"].default_value = 0.85
    m.diffuse_color = (*lin(c), 1)
    return m


# ---------- reset
for ob in list(bpy.data.objects):
    if ob.name == "Cube" or any(c.name.startswith("ThornbackBear") for c in ob.users_collection):
        bpy.data.objects.remove(ob, do_unlink=True)
for c in list(bpy.data.collections):
    if c.name.startswith("ThornbackBear"):
        bpy.data.collections.remove(c)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)
coll = bpy.data.collections.new(COLL)
bpy.context.scene.collection.children.link(coll)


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
    if planar_deg:  # merge near-coplanar tris into bigger facets (ref look)
        m = ob.modifiers.new("Planar", "DECIMATE")
        m.decimate_type = "DISSOLVE"
        m.angle_limit = math.radians(planar_deg)
        ob.modifiers.new("Tri", "TRIANGULATE")  # keep faces planar (Roblox + shrinkwrap safe)
        apply_mods(ob)
    return ob


def blob(name, shapes, voxel=0.03, origin=None):
    """Union of ellipsoids [(center, radii)] fused into one surface by voxel remesh."""
    bm = bmesh.new()
    for c, r in shapes:
        g = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
        for v in g["verts"]:
            v.co = Vector((v.co.x * r[0] + c[0], v.co.y * r[1] + c[1], v.co.z * r[2] + c[2]))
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
    """Low-segment ellipsoid = naturally faceted small part. Thin axis = local Y."""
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


def hit(ob, x, z, y_from=-5.0):
    """Front surface point + normal of ob (world) at x,z, shooting +Y."""
    bpy.context.view_layer.update()
    inv = ob.matrix_world.inverted()
    o = inv @ Vector((x, y_from, z))
    d = (inv.to_3x3() @ Vector((0, 1, 0))).normalized()
    ok, loc, nrm, _ = ob.ray_cast(o, d)
    if not ok:
        raise RuntimeError(f"no hit on {ob.name} at x={x} z={z}")
    n = (ob.matrix_world.to_3x3() @ nrm).normalized()
    return ob.matrix_world @ loc, n


def decal(name, colname, src, x, z, radii, roll=0.0, segs=10, rings=6, lift=0.008, thick=0.025):
    """Patch wrapped onto src's surface around (x,z): a dome cap shrinkwrapped to the surface,
    then given a little thickness. radii = (half width, unused, half height)."""
    p, n = hit(src, x, z)
    q = (-n).to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), math.radians(roll))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings * 2, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 1e-4], context="VERTS")  # keep front cap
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
    so.use_even_offset = False
    apply_mods(ob)
    return finish(ob, colname)


def bars(name, colname, p, n, length, width, angles):
    """Crossed flat bars on the surface (X eyes)."""
    bm = bmesh.new()
    for a in angles:
        q = (-n).to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), math.radians(a))
        g = bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=1.0)
        for v in g["verts"]:
            v.co = q @ Vector((v.co.x * length, v.co.y * 0.02, v.co.z * width)) + n * 0.015
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = p
    return finish(ob, colname)


# ---------- body: huge chibi head, chunky hunched torso, ears, cheeks, stub tail
body = blob("Body", [
    ((0, 0.15, 0.62), (0.5, 0.62, 0.45)),     # torso / rump
    ((0, -0.2, 0.66), (0.5, 0.45, 0.48)),     # chest
    ((0, 0.0, 0.86), (0.46, 0.5, 0.36)),      # shoulder hump
    ((0, -0.5, 1.16), (0.57, 0.47, 0.49)),    # head
    ((-0.36, -0.66, 1.0), (0.22, 0.2, 0.2)),  # cheek L
    ((0.36, -0.66, 1.0), (0.22, 0.2, 0.2)),   # cheek R
    ((-0.39, -0.47, 1.6), (0.18, 0.1, 0.18)), # ear L
    ((0.39, -0.47, 1.6), (0.18, 0.1, 0.18)),  # ear R
    ((0, 0.78, 0.72), (0.15, 0.14, 0.15)),    # tail
])
lowpoly(body, 380)
finish(body, "fur")

# ---------- face
mz = 1.02
mp, mn = hit(body, 0, mz)
muzzle = gem("Muzzle", "cream", mp + Vector((0, 0.04, 0)), (0.27, 0.17, 0.17), segs=8, rings=6)
np_, nn = hit(muzzle, 0, mz + 0.08)
gem("Nose", "dark", np_ + Vector((0, 0.01, 0)), (0.1, 0.05, 0.06),
    Quaternion((1, 0, 0), math.radians(-20)), segs=6, rings=4)

# open mouth + fangs (hidden except in Attack)
mfront = muzzle.location.y - 0.17
mouth = gem("Mouth", "mouth", (0, mfront + 0.035, mz - 0.075), (0.13, 0.05, 0.075), segs=8, rings=4)
fb = bmesh.new()
for fx in (-0.065, 0.065):
    g = bmesh.ops.create_cone(fb, cap_ends=True, cap_tris=True, segments=4, radius1=0.022, radius2=0.0, depth=0.06)
    for v in g["verts"]:  # tip pointing down, at the top lip of the mouth
        v.co = Vector((v.co.x + fx, v.co.y - 0.035, -v.co.z + 0.035))
fme = bpy.data.meshes.new("Fangs")
fb.to_mesh(fme)
fb.free()
fangs = link(bpy.data.objects.new("Fangs", fme))
fangs.location = mouth.location
finish(fangs, "white")

for side, s in (("L", -1), ("R", 1)):
    ep, en = hit(body, s * 0.22, 1.2)
    bars("EyeX" + side, "dark", ep, en, 0.085, 0.02, (45, -45))  # hidden except in Death
    decal("Eye" + side, "dark", body, s * 0.22, 1.2, (0.085, 0, 0.075), roll=s * 10)
    decal("Brow" + side, "dark", body, s * 0.22, 1.31, (0.14, 0, 0.035), roll=-s * 26, segs=8, rings=3)
    decal("EarIn" + side, "pink", body, s * 0.39, 1.63, (0.08, 0, 0.08), segs=8, rings=3)

# ---------- belly patch
decal("Belly", "cream", body, 0, 0.55, (0.33, 0, 0.27), segs=12, rings=6)

# ---------- legs (origin at hip) + claws
HIP = 0.6
for name, x, y in (("FL", -0.3, -0.28), ("FR", 0.3, -0.28), ("BL", -0.31, 0.44), ("BR", 0.31, 0.44)):
    leg = blob("Leg" + name, [
        ((x, y, 0.4), (0.2, 0.22, 0.3)),
        ((x, y - 0.04, 0.1), (0.22, 0.26, 0.12)),
    ], voxel=0.025, origin=(x, y, HIP))
    for v in leg.data.vertices:  # flat sole
        if v.co.z + HIP < 0:
            v.co.z = -HIP
    lowpoly(leg, 120)
    finish(leg, "furDark")
    cb = bmesh.new()
    for cx in (-0.09, 0.0, 0.09):
        p, _ = hit(leg, x + cx, 0.07)
        g = bmesh.ops.create_cone(cb, cap_ends=True, cap_tris=True, segments=4, radius1=0.035, radius2=0.0, depth=0.09)
        rot = Matrix.Rotation(math.radians(105), 4, "X")  # point forward, slightly down
        for vv in g["verts"]:
            vv.co = rot @ vv.co + Vector((x + cx, p.y - 0.015, 0.06)) - leg.location
    cme = bpy.data.meshes.new("Claws" + name)
    cb.to_mesh(cme)
    cb.free()
    claws = link(bpy.data.objects.new("Claws" + name, cme))
    claws.location = leg.location
    finish(claws, "dark")

# ---------- body pivot (belly centre) for tilting
PIV = Vector((0, 0.1, 0.62))
body.data.transform(Matrix.Translation(-PIV))
body.location = PIV
bpy.context.view_layer.update()

PARENT = {"Fangs": "Mouth", **{f"Claws{k}": f"Leg{k}" for k in ("FL", "FR", "BL", "BR")}}
for n in ["Muzzle", "Nose", "Mouth", "EyeL", "EyeR", "BrowL", "BrowR", "EyeXL", "EyeXR",
          "EarInL", "EarInR", "Belly"]:
    PARENT[n] = "Body"

for cn, pn in PARENT.items():
    o, par = bpy.data.objects[cn], bpy.data.objects[pn]
    o.parent = par
    o.matrix_parent_inverse = par.matrix_world.inverted()
bpy.context.view_layer.update()
base = list(coll.objects)

# ---------- colour variants
for V in VARIANTS:
    vc = bpy.data.collections.new(f"ThornbackBear_{V}")
    bpy.context.scene.collection.children.link(vc)
    root = bpy.data.objects.new(f"{V}_Root", None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 0.4
    vc.objects.link(root)
    mp_ = {}
    for o in base:
        c = o.copy()
        c.data = o.data.copy()
        c.name = c.data.name = f"{V}_{o.name}"
        c.data.materials.clear()
        c.data.materials.append(material(o["col"], V))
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
bpy.context.view_layer.update()


# ---------- animation
def animate(V):
    g = lambda n: bpy.data.objects[f"{V}_{n}"]
    B = g("Body")
    legs = {k: g("Leg" + k) for k in ("FL", "FR", "BL", "BR")}
    eyes, brows, eyex = [g("EyeL"), g("EyeR")], [g("BrowL"), g("BrowR")], [g("EyeXL"), g("EyeXR")]
    mouth = g("Mouth")
    movers = [B, *legs.values()]
    rest = {o: (o.location.copy(), o.rotation_euler.copy()) for o in movers}
    for o in movers + eyes + brows + eyex + [mouth]:
        o.animation_data_clear()
    prefs = bpy.context.preferences.edit

    def key_tr(o, f, d):
        dl, dr = d
        l0, r0 = rest[o]
        o.location = l0 + Vector(dl)
        o.rotation_euler = (r0.x + math.radians(dr[0]), r0.y + math.radians(dr[1]), r0.z + math.radians(dr[2]))
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)

    def key_vis(o, f, on):
        old = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "CONSTANT"
        o.scale = (1, 1, 1) if on else (0, 0, 0)
        o.keyframe_insert("scale", frame=f)
        prefs.keyframe_new_interpolation_type = old

    Z = ((0, 0, 0), (0, 0, 0))

    def pose(f, body=Z, lg=None, mouth_open=False, dead=False):
        key_tr(B, f, body)
        lg = lg or {}
        for k, o in legs.items():
            key_tr(o, f, lg.get(k, Z))
        key_vis(mouth, f, mouth_open)
        for o in eyes + brows:
            key_vis(o, f, not dead)
        for o in eyex:
            key_vis(o, f, dead)

    # Idle (1-48, loops): breathing bob + slight sway
    pose(1)
    pose(12, ((0, 0, 0.012), (-0.8, 1.5, 0)))
    pose(24, ((0, 0, 0.025), (-1.5, 0, 0)))
    pose(36, ((0, 0, 0.012), (-0.8, -1.5, 0)))
    pose(48)

    # Attack (60-96): rear up + roar, slam both paws down (hit = 78), recover
    up = {"FL": ((0, 0.02, 0.3), (-60, 0, -10)), "FR": ((0, 0.02, 0.3), (-60, 0, 10)),
          "BL": ((0, 0, 0), (8, 0, 0)), "BR": ((0, 0, 0), (8, 0, 0))}
    pose(60)
    pose(70, ((0, 0.08, 0.18), (-25, 0, 0)), up, mouth_open=True)
    pose(74, ((0, 0.09, 0.2), (-27, 0, 0)), up, mouth_open=True)
    slam = {"FL": ((0, -0.2, -0.04), (-20, 0, 0)), "FR": ((0, -0.2, -0.04), (-20, 0, 0)),
            "BL": ((0, 0, 0), (-10, 0, 0)), "BR": ((0, 0, 0), (-10, 0, 0))}
    pose(78, ((0, -0.18, 0), (10, 0, 0)), slam, mouth_open=True)
    pose(84, ((0, -0.12, 0), (6, 0, 0)),
         {k: ((0, -0.14, -0.02), (-14, 0, 0)) for k in ("FL", "FR")}, mouth_open=True)
    pose(90, ((0, -0.05, 0), (2, 0, 0)), {k: ((0, -0.05, 0), (-5, 0, 0)) for k in ("FL", "FR")})
    pose(96)

    # Death (110-160): flinch with X eyes, collapse onto the belly, small bounce, hold
    pose(110)
    pose(115, ((0, 0.06, 0.03), (-8, 0, 0)), dead=True)
    down = {"FL": ((0, -0.05, -0.42), (-80, 0, -8)), "FR": ((0, -0.05, -0.42), (-80, 0, 8)),
            "BL": ((0, 0.05, -0.42), (80, 0, -8)), "BR": ((0, 0.05, -0.42), (80, 0, 8))}
    pose(130, ((0, 0, -0.17), (4, 6, 0)), down, dead=True)
    pose(136, ((0, 0, -0.13), (3, 5, 0)), down, dead=True)
    pose(142, ((0, 0, -0.17), (4, 6, 0)), down, dead=True)
    pose(160, ((0, 0, -0.17), (4, 6, 0)), down, dead=True)


for V in VARIANTS:
    animate(V)

sc = bpy.context.scene
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 160
sc.timeline_markers.clear()
for nm, f in (("Idle", 1), ("Idle_end", 48), ("Attack", 60), ("Attack_hit", 78), ("Attack_end", 96),
              ("Death", 110), ("Death_end", 160)):
    sc.timeline_markers.new(nm, frame=f)
sc.frame_set(1)

tot = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Brown_"))
print("[BEAR2] variants", list(VARIANTS), "faces per bear", tot,
      "objects per bear", len(bpy.data.collections["ThornbackBear_Brown"].objects))
