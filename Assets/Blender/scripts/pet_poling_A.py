"""
Aetherspire Online - starter PET "Peach Poling" (design A picked by the user 2026-12-10), v2: better satchel + body strap.
User: "make the bag better, adjust the strap too, nothing may sink into the skin".
Rules for this version:
  - the satchel is a real bag (rounded box, lighter flap, gold clasp, front pocket, stitch dashes, hanging coin charm) standing ON the
    skin along the surface normal (touching, never inside the jelly);
  - the strap is a flat belt wrapped on the skin: every sample is ray-cast onto the body and lifted along the normal, so it hugs the dome
    and nothing is buried; stitch lines on top.
Re-uses the helpers + palette of pet_poling_concepts.py. Output: Assets/Blender/Pet/poling_A_views.png (3 views: front 3/4, side, back).
"""
import bpy, bmesh, math, os
from mathutils import Vector, Quaternion

_src = open(r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\pet_poling_concepts.py", encoding="utf-8").read()
exec(_src.split("# ------------------------------------------------------------------ scene")[0])  # helpers, PALETTE, mat(), lathe()...

P = PALETTE["A"]
CREAM = (0.97, 0.90, 0.70)
DARK = (0.30, 0.17, 0.09)
BODY_PROFILE = [(0.0, 0.0), (0.44, 0.0), (0.56, 0.03), (0.615, 0.12), (0.63, 0.25), (0.605, 0.40), (0.55, 0.54), (0.46, 0.66),
                (0.35, 0.745), (0.23, 0.80), (0.12, 0.83), (0.04, 0.845), (0.0, 0.85)]


for _ob in list(bpy.data.objects):
    bpy.data.objects.remove(_ob, do_unlink=True)
for _blk in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
    for _it in list(_blk):
        if _it.users == 0:
            _blk.remove(_it)
_mats.clear()


def root(name, x):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = (x, 0, 0)
    return e


def rbox(name, dims, r, m, parent, loc, quat, segs=4):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * dims[0], v.co.y * dims[1], v.co.z * dims[2]))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, offset_type="OFFSET", segments=segs, profile=0.5, affect="EDGES")
    ob = from_bm(bm, name)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = quat
    ob.location = loc
    return put(ob, m, parent)


def ribbon(name, pts, nrms, hw, lat, off0, off1, m, parent):
    """flat belt along pts (on the skin): width 2*hw, centred `lat` to the side, from `off0` to `off1` above the skin."""
    bm = bmesh.new()
    n = len(pts)
    rings = []
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        b = nrms[i].cross(t).normalized()
        c = pts[i] + b * lat
        rings.append([bm.verts.new(c + nrms[i] * off1 - b * hw), bm.verts.new(c + nrms[i] * off1 + b * hw),
                      bm.verts.new(c + nrms[i] * off0 + b * hw), bm.verts.new(c + nrms[i] * off0 - b * hw)])
    for a, b2 in zip(rings, rings[1:]):
        bm.faces.new((a[0], a[1], b2[1], b2[0]))   # top
        bm.faces.new((a[1], a[2], b2[2], b2[1]))   # side
        bm.faces.new((a[3], a[0], b2[0], b2[3]))   # side
    for r_ in (rings[0], rings[-1]):                # end caps
        bm.faces.new((r_[0], r_[1], r_[2], r_[3]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = from_bm(bm, name)
    return put(ob, m, parent)


def build_A(x, yaw_deg, label):
    r = root(label, x)
    r.rotation_euler = (0, 0, math.radians(yaw_deg))
    body = lathe("Body", BODY_PROFILE, mat(P["body"], 0.18, sss=0.35), r, lean=0.05)
    bpy.context.view_layer.update()
    face(body, r, blush_col=P["blush"])
    # leaf sprout
    blob("Stem", (0.0, 0.05, 0.93), (0.018, 0.018, 0.10), mat(P["stem"], 0.5), r, rot=(math.radians(8), 0, 0), segs=10, rings=6)
    blob("LeafL", (-0.11, 0.06, 1.04), (0.14, 0.035, 0.065), mat(P["leaf"], 0.35), r, rot=(0, math.radians(-28), math.radians(8)), segs=16, rings=8)
    blob("LeafR", (0.11, 0.06, 1.045), (0.15, 0.035, 0.07), mat(P["leaf"], 0.35), r, rot=(0, math.radians(30), math.radians(-6)), segs=16, rings=8)

    C = Vector((0, 0, 0.32))

    def surf(d):
        d = d.normalized()
        ok, loc, nrm, _ = body.ray_cast(C + d * 4.0, -d)
        return (loc, nrm.normalized()) if ok else (None, None)

    # ---------------- satchel: stands on the skin along its normal (right hip)
    a = math.radians(24)
    p0, n0 = surf(Vector((math.cos(a), -math.sin(a), 0.0)) * 1.0 + Vector((0, 0, -0.01)))
    q = n0.to_track_quat("X", "Z")
    gap = 0.004
    S = 1.25  # bag size factor (user: make the bag better)
    BD, BW, BH = 0.17 * S, 0.34 * S, 0.27 * S   # depth (out), width, height

    def at(lx, ly, lz):
        return p0 + q @ Vector((gap + lx, ly, lz))

    leather = mat(P["bag"], 0.55)
    light = mat(P["flap"], 0.5)
    rbox("SatchelBody", (BD, BW, BH), 0.045 * S, leather, r, at(BD / 2, 0, 0.0), q)
    rbox("SatchelFlap", (BD + 0.03, BW + 0.03, 0.15 * S), 0.04 * S, light, r, at((BD + 0.03) / 2, 0, BH / 2 - 0.06 * S), q)
    rbox("SatchelPocket", (0.05, 0.19 * S, 0.12 * S), 0.022, light, r, at(BD + 0.022, 0, -0.065 * S), q, segs=3)
    rbox("Clasp", (0.03, 0.075 * S, 0.065 * S), 0.014, mat(P["gold"], 0.25, 1.0), r, at(BD + 0.03 + 0.008, 0, BH / 2 - 0.115 * S), q, segs=3)
    blob("ClaspDot", at(BD + 0.03 + 0.026, 0, BH / 2 - 0.115 * S), (0.012, 0.012, 0.012), mat(DARK, 0.4), r, segs=10, rings=6)
    for i in range(9):  # stitch dashes along the flap's lower edge
        y = (-0.125 + i * 0.03125) * S
        rbox("Stitch", (0.006, 0.016, 0.006), 0.002, mat(CREAM, 0.6), r, at(BD + 0.03 + 0.001, y, BH / 2 - 0.125 * S), q, segs=1)
    # hanging coin charm on a tiny chain (outside the pocket, clear of the skin)
    for k in range(3):
        blob("ChainLink", at(BD * 0.5, BW / 2 + 0.012, -BH / 2 + 0.07 - k * 0.03), (0.011, 0.011, 0.011), mat(P["gold"], 0.25, 1.0), r, segs=8, rings=5)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.05, radius2=0.05, depth=0.012)
    coin = from_bm(bm, "Charm")
    coin.rotation_mode = "QUATERNION"
    coin.rotation_quaternion = q @ Quaternion((0, 1, 0), math.radians(90))
    coin.location = at(BD * 0.5, BW / 2 + 0.012, -BH / 2 - 0.05)
    put(coin, mat(P["gold"], 0.3, 0.7), r)

    # ---------------- strap: a flat belt on the skin, from behind the bag's top over the shoulder
    T = at(BD / 2, 0, BH / 2 - 0.02)
    r["bagT"], r["bagQ"] = tuple(T), tuple(q)   # pivots for the animation rig (pet_poling_anim.py)
    r["charmP"] = tuple(at(BD * 0.5, BW / 2 + 0.012, -BH / 2 + 0.10))
    u1 = (T - C).normalized()
    u2 = Vector((0.10, 0.62, 0.78)).normalized()
    nv = u1.cross(u2).normalized()
    e2 = nv.cross(u1).normalized()
    pts, nrs = [], []
    for i in range(0, 361, 3):
        th = math.radians(i)
        d = u1 * math.cos(th) + e2 * math.sin(th)
        p, nn = surf(d)
        if p is None or p.z < 0.05:
            if len(pts) > 6:
                break
            pts, nrs = [], []
            continue
        pts.append(p)
        nrs.append(nn)
    if len(pts) > 6:
        ribbon("Strap", pts, nrs, 0.036, 0.0, 0.003, 0.020, mat(P["bag"], 0.55), r)
        for lat in (-0.021, 0.021):
            ribbon("StrapStitch", pts, nrs, 0.0035, lat, 0.0185, 0.0215, mat(CREAM, 0.6), r)
    return r


build_A(-2.2, -22, "PolingA_front")
build_A(0.0, -100, "PolingA_side")
build_A(2.2, 150, "PolingA_back")

# ---------- stage + render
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
    ob.rotation_euler = (Vector((0, 0, 0.5)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


area("Key", (-6.0, -6.0, 8.0), 650, 5.0, (1.0, 0.96, 0.9))
area("Fill", (6.0, -6.0, 3.5), 150, 6.0, (0.85, 0.92, 1.0))
area("Rim", (2.0, 7.0, 4.5), 500, 3.0, (0.8, 0.9, 1.0))
cd = bpy.data.cameras.new("Cam")
cd.type = "ORTHO"
cd.ortho_scale = 5.9
cam = bpy.data.objects.new("Cam", cd)
bpy.context.scene.collection.objects.link(cam)
cam.location = (0, -10.0, 4.2)
cam.rotation_euler = (Vector((0, 0, 0.70)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc = bpy.context.scene
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples = 32
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1400, 600
sc.view_settings.view_transform = "Standard"
sc.render.filepath = os.path.join(OUT, "poling_A_views.png")
if os.path.exists(sc.render.filepath):
    os.remove(sc.render.filepath)


def _go():
    bpy.ops.render.render(write_still=True)
    return None


bpy.app.timers.register(_go, first_interval=1.0)
print("render queued", sc.render.filepath)
