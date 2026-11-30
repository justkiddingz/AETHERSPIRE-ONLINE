"""
Aetherspire Online - Slime v2 (ref: monster_ref/slime.png). Same pipeline standard as bear_lowpoly.py.
Run inside Blender (live MCP or headless). Builds 3 colour variants (Blue / Green / Purple), each in its own
collection "Slime_<V>" under an empty "<V>Slime_Root", with keyframed preview animations on one timeline:
  Idle 1-48 (loop) | Attack 60-96 (windup squash 60-78, splat 82) | Death 110-150 (melt)
Expression parts are toggled by scale 0/1 (in Roblox: Transparency):
  Eyes(+EyeShine) normal | Brows angry (attack windup) | EyeHurt "> <" | EyeX dead.

Shape: the ref slime is smooth and glossy (not faceted) -> lathed teardrop dome, smooth shading.
Units metres, Z up, front = -Y, bottom at Z = 0, origin of the body = ground centre (squash pivot).
Each colour is a separate object (Roblox MeshPart = one colour).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion

VARIANTS = {  # sRGB
    "Blue": {"body": (0.38, 0.68, 1.00), "core": (0.20, 0.45, 0.92)},
    "Green": {"body": (0.55, 0.88, 0.45), "core": (0.27, 0.62, 0.25)},
    "Purple": {"body": (0.78, 0.58, 1.00), "core": (0.52, 0.30, 0.85)},
}
SHARED = {"eye": (0.07, 0.09, 0.30), "white": (1.0, 1.0, 1.0)}
for _v in VARIANTS.values():
    _v.update(SHARED)
ROW_Y = 4.0
OFFSET_X = {"Blue": 0.0, "Green": -2.0, "Purple": 2.0}
BASE = "Slime_base"


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def material(name, variant="Blue"):
    mname = f"Slime_{variant}_{name}"
    m = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    m.use_nodes = True
    c = VARIANTS[variant][name]
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(c), 1)
    bsdf.inputs["Roughness"].default_value = 0.15 if name in ("body", "eye") else 0.4
    a = 0.78 if name == "body" else 1.0  # preview only: see the core through the jelly (Roblox: Transparency)
    bsdf.inputs["Alpha"].default_value = a
    if a < 1 and hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
        m.use_backface_culling = True
    m.diffuse_color = (*lin(c), a)
    return m


# ---------- reset
for ob in list(bpy.data.objects):
    if any(c.name.startswith("Slime_") for c in ob.users_collection):
        bpy.data.objects.remove(ob, do_unlink=True)
for c in list(bpy.data.collections):
    if c.name.startswith("Slime_"):
        bpy.data.collections.remove(c)
coll = bpy.data.collections.new(BASE)
bpy.context.scene.collection.children.link(coll)


def link(ob):
    coll.objects.link(ob)
    return ob


def finish(ob, colname, smooth=True):
    ob["col"] = colname
    ob.data.materials.clear()
    ob.data.materials.append(material(colname))
    for p in ob.data.polygons:
        p.use_smooth = smooth
    return ob


def apply_mods(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    me.name = ob.name
    bpy.data.meshes.remove(old)


# ---------- body: lathed teardrop dome (fat base, rounded lip, tip leaning back)
H = 0.885
PROFILE = [(0.0, 0.0), (0.5, 0.0), (0.6, 0.03), (0.635, 0.1), (0.63, 0.2), (0.6, 0.32), (0.54, 0.45),
           (0.45, 0.57), (0.35, 0.665), (0.24, 0.74), (0.15, 0.79), (0.085, 0.825), (0.04, 0.86), (0.0, H)]


def lathe(name, profile, segs=40, scale=1.0, zoff=0.0):
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z * scale + zoff))])
        else:
            rings.append([bm.verts.new((r * scale * math.cos(a), r * scale * math.sin(a), z * scale + zoff))
                          for a in [i * 2 * math.pi / segs for i in range(segs)]])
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
    # tip leans back (+Y) and the face side is a touch flatter
    for v in bm.verts:
        t = max(0.0, v.co.z / H)
        v.co.y += 0.13 * t ** 3
        if v.co.y < 0:
            v.co.y *= 0.96
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me))


body = finish(lathe("Body", PROFILE), "body")
core = finish(lathe("Core", PROFILE, segs=24, scale=0.72, zoff=0.04), "core")


def hit(ob, x, z, y_from=-5.0):
    bpy.context.view_layer.update()
    inv = ob.matrix_world.inverted()
    o = inv @ Vector((x, y_from, z))
    d = (inv.to_3x3() @ Vector((0, 1, 0))).normalized()
    ok, loc, nrm, _ = ob.ray_cast(o, d)
    if not ok:
        raise RuntimeError(f"no hit on {ob.name} at x={x} z={z}")
    return ob.matrix_world @ loc, (ob.matrix_world.to_3x3() @ nrm).normalized()


def decal_bm(src, x, z, rx, rz, roll=0.0, segs=16, rings=5, lift=0.006, thick=0.016):
    """Patch wrapped onto src around (x,z) -> returns a temp object (modifiers applied)."""
    p, n = hit(src, x, z)
    q = (-n).to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), math.radians(roll))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings * 2, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 1e-4], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * rx, v.co.y * 0.02, v.co.z * rz))
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new("tmp", me))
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
    return ob


def combine(name, colname, objs, smooth=True):
    """Merge temp objects (world space) into one object with origin at the world origin."""
    bm = bmesh.new()
    for o in objs:
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return finish(link(bpy.data.objects.new(name, me)), colname, smooth)


EX, EZ = 0.19, 0.42  # eye centre (half spacing, height)
eyes, shines, brows, xs, hurt = [], [], [], [], []
for s in (-1, 1):
    eyes.append(decal_bm(body, s * EX, EZ, 0.075, 0.13))
    shines.append(decal_bm(body, s * EX - 0.02, EZ + 0.055, 0.026, 0.038, lift=0.016, segs=10, rings=3))
    brows.append(decal_bm(body, s * EX, EZ + 0.17, 0.1, 0.024, roll=-s * 24, segs=10, rings=3))
    for a in (45, -45):
        xs.append(decal_bm(body, s * EX, EZ, 0.095, 0.022, roll=a, segs=10, rings=3))
    # "> <": two strokes meeting at a tip that points to the face centre
    for k in (1, -1):  # upper / lower stroke
        roll = (35 if k == 1 else -35) * (-s)
        hurt.append(decal_bm(body, s * EX, EZ + k * 0.038, 0.075, 0.02, roll=roll, segs=10, rings=3))
combine("Eyes", "eye", eyes)
combine("EyeShine", "white", shines)
combine("Brows", "eye", brows)
combine("EyeX", "eye", xs)
combine("EyeHurt", "eye", hurt)
# glossy highlights (upper left, like the ref)
combine("Gloss", "white", [decal_bm(body, -0.24, 0.68, 0.13, 0.065, roll=35, lift=0.008),
                           decal_bm(body, -0.42, 0.46, 0.05, 0.04, lift=0.008, segs=10, rings=3)])

PARENT_TO_BODY = ["Core", "Eyes", "EyeShine", "Brows", "EyeX", "EyeHurt", "Gloss"]
for n in PARENT_TO_BODY:
    o = bpy.data.objects[n]
    o.parent = body
    o.matrix_parent_inverse = body.matrix_world.inverted()
bpy.context.view_layer.update()
base = list(coll.objects)

# ---------- colour variants
for V in VARIANTS:
    vc = bpy.data.collections.new(f"Slime_{V}")
    bpy.context.scene.collection.children.link(vc)
    root = bpy.data.objects.new(f"{V}Slime_Root", None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 0.3
    vc.objects.link(root)
    mp = {}
    for o in base:
        c = o.copy()
        c.data = o.data.copy()
        c.name = c.data.name = f"{V}Slime_{o.name}"
        c.data.materials.clear()
        c.data.materials.append(material(o["col"], V))
        vc.objects.link(c)
        mp[o] = c
    for o, c in mp.items():
        if o.parent is not None:
            c.parent = mp[o.parent]
            c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        else:
            c.parent = root
            c.matrix_parent_inverse = Matrix.Identity(4)
    root.location = (OFFSET_X[V], ROW_Y, 0)
for o in base:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.collections.remove(coll)


# ---------- preview animation (the game re-creates it in MonsterVisualClient)
def animate(V):
    g = lambda n: bpy.data.objects[f"{V}Slime_{n}"]
    B = g("Body")
    face = {n: g(n) for n in ("Eyes", "EyeShine", "Brows", "EyeX", "EyeHurt")}
    for o in [B, *face.values()]:
        o.animation_data_clear()
    prefs = bpy.context.preferences.edit
    rest = B.location.copy()

    def key(f, sx=1.0, sz=1.0, fwd=0.0, lift=0.0, mode="normal"):
        B.scale = (sx, sx, sz)
        B.location = rest + Vector((0, -fwd, lift))
        B.keyframe_insert("scale", frame=f)
        B.keyframe_insert("location", frame=f)
        old = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "CONSTANT"
        vis = {"Eyes": mode in ("normal", "angry"), "EyeShine": mode in ("normal", "angry"),
               "Brows": mode == "angry", "EyeX": mode == "dead", "EyeHurt": mode == "hurt"}
        for n, o in face.items():
            o.scale = (1, 1, 1) if vis[n] else (0, 0, 0)
            o.keyframe_insert("scale", frame=f)
        prefs.keyframe_new_interpolation_type = old

    # Idle (1-48): breathing squash
    key(1)
    key(24, 1.03, 0.95)
    key(48)
    # Attack (60-96): angry windup squash + tremble, quick lunge, splat flat forward, wobble back
    key(60)
    key(76, 1.2, 0.68, mode="angry")
    key(79, 0.9, 1.28, fwd=0.15, lift=0.25, mode="angry")
    key(82, 1.65, 0.38, fwd=0.35, mode="angry")
    key(88, 0.92, 1.12, fwd=0.15, mode="angry")
    key(92, 1.05, 0.96)
    key(96)
    # hurt flash on the way (frames 100-106)
    key(100, mode="hurt")
    key(103, 1.12, 0.86, mode="hurt")
    key(106)
    # Death (110-150): X eyes, melt into a puddle
    key(110)
    key(112, mode="dead")
    key(126, 1.55, 0.18, mode="dead")
    key(150, 1.6, 0.16, mode="dead")


for V in VARIANTS:
    animate(V)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 160
sc.frame_set(1)
tris = 0
for o in bpy.data.collections["Slime_Blue"].objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
print("[SLIME2] variants", list(VARIANTS), "tris per slime", tris)
