"""
Aetherspire Online - shared MONSTER kit (the Thornback Bear / Hornhare standard, see bear_lowpoly.py and
hornhare_lowpoly.py): faceted low-poly chibi made of voxel-fused ellipsoids -> collapse decimate -> planar merge 7 deg
-> triangulate -> flat shading; decals shrinkwrapped on the body; small parts are low-segment gems; one colour per part;
moving parts are separate objects with their origin at the joint; 3 colour variants; Idle / Walk / Attack / Death keyed
in Blender for preview (the game ports the same pose tables into MonsterVisualClient).

Usage in a monster script:
    LIB = dict(scene="Sproutling", variants={...}, shared={...})
    exec(open(r"<repo>/Assets/Blender/scripts/monster_lib.py", encoding="utf-8").read())
    ... build parts with blob/gem/decal/spike/... then
    finalize(body, piv, parented_names)  ->  make_variants(offsets)  ->  animate per variant with Animator
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion

SCENE = LIB["scene"]
VARIANTS = LIB["variants"]
for _v in VARIANTS.values():
    _v.update(LIB.get("shared", {}))
FIRST = next(iter(VARIANTS))


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


GLOWS = set(LIB.get("glow", ()))


def material(name, variant=None):
    variant = variant or FIRST
    mname = f"{SCENE}_{variant}_{name}"
    m = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    m.use_nodes = True
    c = VARIANTS[variant][name]
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*lin(c), 1)
    bsdf.inputs["Roughness"].default_value = 0.85
    if name in GLOWS:
        for k in ("Emission Color", "Emission"):
            if k in bsdf.inputs:
                bsdf.inputs[k].default_value = (*lin(c), 1)
                break
        bsdf.inputs["Emission Strength"].default_value = 2.0
    m.diffuse_color = (*lin(c), 1)
    return m


# ---------- own scene (never touches other scenes)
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
coll = bpy.data.collections.new(f"{SCENE}_base")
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


def blob(name, shapes, voxel=0.015, origin=None, faces=None, col=None, floor=None, segs=(32, 20), planar=7.0):
    """Union of ellipsoids [(center, radii[, (rotX, rotY, rotZ) deg[, (u, v) segments]])] fused by voxel remesh.
    Low segments (e.g. (4, 2) = octahedron, (6, 4)) give hard-edged, angular shapes instead of round ones.
    faces -> lowpoly(); col -> finish(); floor = clamp z (world) so feet sit flat on the ground."""
    bm = bmesh.new()
    for s in shapes:
        c, r = s[0], s[1]
        rot = Matrix.Identity(3)
        if len(s) > 2 and s[2] is not None:
            rx, ry, rz = s[2] if isinstance(s[2], (tuple, list)) else (s[2], 0, 0)
            rot = (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
                   @ Matrix.Rotation(math.radians(rx), 3, "X"))
        u, v = s[3] if len(s) > 3 else segs
        g = bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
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
    if floor is not None:
        for v in ob.data.vertices:
            if v.co.z < floor:
                v.co.z = floor
    if origin is not None:
        o = Vector(origin)
        ob.data.transform(Matrix.Translation(-o))
        ob.location = o
    if faces:
        lowpoly(ob, faces, planar)
    if col:
        finish(ob, col)
    return ob


def gem(name, colname, center, radii, quat=None, segs=8, rings=6, rot=None):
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
    if rot is not None:
        ob.rotation_euler = [math.radians(a) for a in rot]
    return finish(ob, colname)


def hit(ob, x, z, y_from=-5.0, d=(0, 1, 0)):
    bpy.context.view_layer.update()
    inv = ob.matrix_world.inverted()
    o = inv @ Vector((x, y_from, z))
    dd = (inv.to_3x3() @ Vector(d)).normalized()
    ok, loc, nrm, _ = ob.ray_cast(o, dd)
    if not ok:
        raise RuntimeError(f"no hit on {ob.name} at x={x} z={z}")
    n = (ob.matrix_world.to_3x3() @ nrm).normalized()
    return ob.matrix_world @ loc, n


def hit_dir(ob, origin, d):
    """hit from an arbitrary origin/direction (world)"""
    bpy.context.view_layer.update()
    inv = ob.matrix_world.inverted()
    ok, loc, nrm, _ = ob.ray_cast(inv @ Vector(origin), (inv.to_3x3() @ Vector(d)).normalized())
    if not ok:
        raise RuntimeError(f"no hit on {ob.name} from {origin}")
    return ob.matrix_world @ loc, (ob.matrix_world.to_3x3() @ nrm).normalized()


def decal(name, colname, src, x, z, radii, roll=0.0, segs=10, rings=6, lift=0.004, thick=0.012, y_from=-5.0, d=(0, 1, 0)):
    p, n = hit(src, x, z, y_from, d)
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


def spike(name, colname, base, direction, length, r0, sides=5, curl=0.0, curl_axis=(1, 0, 0), tip_r=0.003):
    """Faceted tapered cone / horn / thorn from `base` along `direction`, optionally curling."""
    d = Vector(direction).normalized()
    ax = Vector(curl_axis).normalized()
    bm = bmesh.new()
    rings = []
    N = 4
    x = d.orthogonal().normalized()
    y = d.cross(x)
    pos, dirv = Vector(base), d.copy()
    for i in range(N + 1):
        t = i / N
        r = r0 * (1 - t) + tip_r
        ring = [bm.verts.new(pos + (x * math.cos(k * math.tau / sides) + y * math.sin(k * math.tau / sides)) * r) for k in range(sides)]
        rings.append(ring)
        R = Matrix.Rotation(math.radians(curl / N), 3, ax)
        dirv = R @ dirv
        x, y = R @ x, R @ y
        pos = pos + dirv * (length / N)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new(pos)
    for k in range(sides):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % sides], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    return finish(ob, colname)


def leaf_card(name, colname, base, direction, length, width, normal=(0, 0, 1), thick=0.012, fold=0.25):
    """Chunky faceted leaf (diamond outline with a midrib fold), thickness so it reads from both sides."""
    d = Vector(direction).normalized()
    n = Vector(normal) - d * Vector(normal).dot(d)
    n = n.normalized() if n.length > 1e-4 else d.orthogonal().normalized()
    s = d.cross(n)
    b = Vector(base)
    bm = bmesh.new()
    pts = [(0, 0), (0.55, 0.42), (0.35, 0.75), (0, 1.0), (-0.35, 0.75), (-0.55, 0.42)]
    top = [bm.verts.new(b + d * (v * length) + s * (u * width) + n * (thick / 2 + fold * width * (1 - abs(u) / 0.55) * (u != 0)))
           for u, v in pts]
    bot = [bm.verts.new(b + d * (v * length) + s * (u * width) - n * thick / 2) for u, v in pts]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((top[j], top[i], bot[i], bot[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    return finish(ob, colname)


def set_origin(ob, origin):
    o = Vector(origin)
    ob.data.transform(Matrix.Translation(ob.location - o))
    ob.location = o
    return ob


def parent_keep(child, parent):
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = mw


def finalize(body, piv, parented):
    """body pivot at `piv`; listed objects follow the body (face, ears, decals...)."""
    PIV = Vector(piv)
    body.data.transform(Matrix.Translation(body.location - PIV))
    body.location = PIV
    bpy.context.view_layer.update()
    for n in parented:
        parent_keep(bpy.data.objects[n], bpy.data.objects[n.split("/")[0]] if "/" in n else body)
    bpy.context.view_layer.update()


def parent_to(child_name, parent_name):
    parent_keep(bpy.data.objects[child_name], bpy.data.objects[parent_name])


def make_variants(spacing=1.2):
    base = list(coll.objects)
    for i, V in enumerate(VARIANTS):
        vc = bpy.data.collections.new(f"{SCENE}_{V}")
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
        root.location.x = (i - (len(VARIANTS) - 1) / 2) * spacing
    for o in base:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(coll)
    # preview light / world
    if not any(o.type == "LIGHT" for o in sc.objects):
        ld = bpy.data.lights.new(f"{SCENE}_Sun", "SUN")
        ld.energy = 3.0
        lo = bpy.data.objects.new(f"{SCENE}_Sun", ld)
        lo.rotation_euler = (math.radians(50), 0, math.radians(30))
        sc.collection.objects.link(lo)
    if sc.world is None:
        sc.world = bpy.data.worlds.new(f"{SCENE}_World")
    sc.world.use_nodes = True
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.45, 0.5, 0.55, 1)
    bg.inputs[1].default_value = 1.0
    bpy.context.view_layer.update()
    tot = sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH" and o.name.startswith(FIRST + "_"))
    h = max((o.matrix_world @ Vector(c)).z for o in sc.objects if o.name.startswith(FIRST + "_") and o.type == "MESH" for c in o.bound_box)
    print(f"[{SCENE}] faces per monster", tot, "height m", round(h, 3))


class Animator:
    """Key poses for one variant. Rotation X: + = nose down / limb swings back (+Y); - = up / forward (-Y).
    `carried` = parts that are NOT parented to the body (legs) - they ride along with the body's move/turn."""

    def __init__(self, V, body, movers, carried=(), alive=(), dead=()):
        g = lambda n: bpy.data.objects[f"{V}_{n}"]
        self.B = g(body)
        self.parts = {n: g(n) for n in movers}
        self.carried = {n: g(n) for n in carried}
        self.alive = [g(n) for n in alive]
        self.deadp = [g(n) for n in dead]
        allm = [self.B, *self.parts.values(), *self.carried.values()]
        self.rest = {o: (o.location.copy(), o.rotation_euler.copy()) for o in allm}
        self.body_rest = self.B.matrix_basis.copy()
        for o in allm + self.alive + self.deadp:
            o.animation_data_clear()

    def _key(self, o, f, dl=(0, 0, 0), dr=(0, 0, 0)):
        l0, r0 = self.rest[o]
        o.location = l0 + Vector(dl)
        o.rotation_euler = (r0.x + math.radians(dr[0]), r0.y + math.radians(dr[1]), r0.z + math.radians(dr[2]))
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)

    def vis(self, f, dead):
        prefs = bpy.context.preferences.edit
        old = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "CONSTANT"
        for o in self.alive + self.deadp:
            on = (o in self.deadp) == dead
            o.scale = (1, 1, 1) if on else (0, 0, 0)
            o.keyframe_insert("scale", frame=f)
        prefs.keyframe_new_interpolation_type = old

    def pose(self, f, body=None, parts=None, dead=False):
        Z = ((0, 0, 0), (0, 0, 0))
        self._key(self.B, f, *(body or Z))
        D = self.B.matrix_basis @ self.body_rest.inverted()
        parts = parts or {}
        for n, o in self.parts.items():
            self._key(o, f, *parts.get(n, Z))
        for n, o in self.carried.items():
            self._key(o, f, *parts.get(n, Z))
            M = D @ o.matrix_basis
            o.rotation_euler = M.to_euler("XYZ", o.rotation_euler)
            o.location = M.to_translation()
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
        self.vis(f, dead)


def markers(marks, end):
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, end
    sc.timeline_markers.clear()
    for nm, f in marks:
        sc.timeline_markers.new(nm, frame=f)
    sc.frame_set(1)


def preview_camera(target=(0, 0, 0.4), dist=4.0, lens=50):
    cam = bpy.data.objects.get(f"{SCENE}_Cam") or bpy.data.objects.new(f"{SCENE}_Cam", bpy.data.cameras.new(f"{SCENE}_Cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    t = Vector(target)
    cam.location = t + Vector((0.45, -1, 0.35)).normalized() * dist
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
