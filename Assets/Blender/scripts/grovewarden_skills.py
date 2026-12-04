"""
Grovewarden (Thornlord) boss skills: ANIMATION + VFX preview, built in Blender scene "GwThorn" (user 2026-12-04: "draw the animation of every
move and model the VFX in Blender first so I can see it").   Run:  exec(open(this).read())   then  render_clip("RootSwipe") ...
1 Blender unit = 1 metre = 2.85 studs.  The boss faces -Y.  Game numbers (Config.Bosses.Grovewarden.Skills, studs) are divided by U.
Clips (24 fps, after the idle at 1-48):  RootSwipe 210 | SporeBreath 260 | BloomBurst 420 | ThornLines 580 | Overgrowth 740
Output stills: Assets/Blender/GwSkills/<Clip>_<n>.png (sheets are made by the caller with PIL).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
OUT = os.path.join(REPO, "Assets", "Blender", "GwSkills")
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes["GwThorn"]
bpy.context.window.scene = sc
PFX, SIZE, U = "Thornlord_", 2.5, 2.85
BOSS = Vector((-5.2, -1.0, 0.0))  # where the boss stands (variant offset x = -5.2)

# ------------------------------------------------------------------ rig: rest pose + pose()
sc.frame_set(1)
MOV = [o for o in sc.objects if o.name.startswith(PFX) and o.animation_data]
REST = {o.name[len(PFX):]: (o.location.copy(), o.rotation_euler.copy()) for o in MOV}
OBJ = {o.name[len(PFX):]: o for o in MOV}
BODY = "Hip"
MESHES = [o for o in sc.objects if o.name.startswith(PFX) and o.type == "MESH"]


def pose(f, body=((0, 0, 0), (0, 0, 0)), parts=None):
    parts = parts or {}
    for n, o in OBJ.items():
        if n == BODY:
            dl, dr = body
        else:
            v = parts.get(n, (0, 0, 0))
            dl, dr = (v if isinstance(v[0], tuple) else ((0, 0, 0), v))
        l0, r0 = REST[n]
        o.location = l0 + Vector(dl) * SIZE
        o.rotation_euler = (r0.x + math.radians(dr[0]), r0.y + math.radians(dr[1]), r0.z + math.radians(dr[2]))
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    bpy.context.view_layer.update()
    low = min((o.matrix_world @ v.co).z for o in MESHES for v in o.data.vertices)
    if low < 0:
        b = OBJ[BODY]
        b.location.z -= low
        b.keyframe_insert("location", frame=f)


def S(base, rx=0, ry=0, rz=0):
    """both sides of a part pair (…R / …L), Y and Z mirrored."""
    return {base + "R": (rx, ry, rz), base + "L": (rx, -ry, -rz)}


def M(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = tuple(a + b for a, b in zip(out.get(k, (0, 0, 0)), v)) if not isinstance(v[0], tuple) else v
    return out


def neck(a, b, c, skull=0, jaw=0, k=0.4):
    """neck chain rotations are cumulative (A->B->C->skull): scaled by k so the numbers below read as 'strength'."""
    return {"NeckA": (a * k, 0, 0), "NeckB": (b * k, 0, 0), "NeckC": (c * k, 0, 0), "Skull": (skull * k, 0, 0), "Jaw": (jaw, 0, 0)}


def spine(h=0, b=0, c=0):
    return {"Barrel": (b, 0, 0), "Chest": (c, 0, 0)}, (h)


def legs_front(up, fore, can, hoof=0, side="R", spread=0):
    sd = 1 if side == "R" else -1
    return {"FUp" + side: (up, 0, sd * spread), "FFore" + side: (fore, 0, 0), "FCan" + side: (can, 0, 0), "FHoof" + side: (hoof, 0, 0)}


def legs_hind(up, shin, can, hoof=0, side="R"):
    return {"HUp" + side: (up, 0, 0), "HShin" + side: (shin, 0, 0), "HCan" + side: (can, 0, 0), "HHoof" + side: (hoof, 0, 0)}


def antlers(x=0, spread=0):
    d = {}
    for sd, side in ((1, "R"), (-1, "L")):
        for nm in ("AntA", "AntB", "AntC"):
            d[nm + side] = (x, 0, sd * spread)
        for nm in ("BrowA", "BrowB", "RearA", "RearB", "ForkA", "ForkB"):
            d[nm + side] = (x, 0, sd * spread)
    return d


def tail(a=0, b=0, c=0):
    return {"TailA": (a, 0, 0), "TailB": (b, 0, 0), "TailC": (c, 0, 0)}


def clip(f0, keys):
    for lf, body, parts in keys:
        pose(f0 + lf, body, parts)


# ------------------------------------------------------------------ the five clips
def build_anims():
    # ---- 1 ROOT SWIPE (basic): rises on the left foreleg, draws the right foreleg back, rakes it down and across. strike at +22 (0.9 s)
    rest = ((0, 0, 0), (0, 0, 0))
    clip(210, [
        (0, rest, {}),
        (14, ((0, 0.04, 0.02), (-2, 0, 0)), M(
            {"Chest": (-6, 0, 4)}, neck(-8, -7, -5, -4, 10), legs_front(-48, 74, 22, side="R", spread=20),
            legs_front(8, -6, 0, side="L"), tail(8, 6, 4), antlers(-4))),
        (22, ((0, -0.20, -0.04), (3, 0, 0)), M(
            {"Chest": (10, 0, -6)}, neck(10, 8, 6, 6, 20), legs_front(18, -10, -12, side="R", spread=-30),
            legs_front(-4, 4, 0, side="L"), tail(-6, -4, -2), antlers(4))),
        (27, ((0, -0.22, -0.05), (3, 0, 0)), M(
            {"Chest": (8, 0, -5)}, neck(8, 7, 5, 5, 14), legs_front(14, -8, -8, side="R", spread=-26), tail(-4, -3, -2))),
        (42, rest, {}),
    ])
    # ---- 2 SPORE BREATH: long slow inhale (rears the head back, chest swells, jaw opens), then a forward-down exhale
    clip(260, [
        (0, rest, {}),
        (36, ((0, 0.04, 0.02), (-2, 0, 0)), M({"Chest": (-6, 0, 0)}, neck(-10, -8, -6, -4, 14), legs_front(5, 0, 0, side="R"), legs_front(5, 0, 0, side="L"), antlers(-3))),
        (74, ((0, 0.08, 0.05), (-4, 0, 0)), M(
            {"Chest": (-10, 0, 0)}, neck(-18, -16, -12, -9, 30), legs_front(7, 0, 0, side="R"), legs_front(7, 0, 0, side="L"),
            antlers(-7, 3), tail(10, 8, 6))),
        (80, ((0, 0.09, 0.06), (-4, 0, 0)), M(
            {"Chest": (-11, 0, 0)}, neck(-20, -17, -13, -10, 34), legs_front(8, 0, 0, side="R"), legs_front(8, 0, 0, side="L"),
            antlers(-8, 4), tail(12, 9, 7))),
        (86, ((0, -0.16, -0.05), (4, 0, 0)), M(
            {"Chest": (10, 0, 0)}, neck(16, 14, 10, 8, 42), legs_front(-6, 0, 0, side="R"), legs_front(-6, 0, 0, side="L"),
            antlers(5, -2), tail(-6, -4, -3))),
        (112, ((0, -0.12, -0.04), (3, 0, 0)), M(
            {"Chest": (8, 0, 0)}, neck(13, 11, 8, 6, 38), antlers(4), tail(-4, -3, -2))),
        (150, rest, {}),
    ])
    # ---- 3 BLOOM BURST: crouch, rear up on the hind legs (forelegs folded), slam down. slam lands at +84 (3.5 s)
    clip(420, [
        (0, rest, {}),
        (30, ((0, 0.02, -0.12), (5, 0, 0)), M(
            {"Chest": (8, 0, 0)}, neck(8, 8, 6, 4, 6), legs_hind(-16, 30, -14, side="R"), legs_hind(-16, 30, -14, side="L"),
            legs_front(-6, 12, 0, side="R"), legs_front(-6, 12, 0, side="L"), tail(10, 8, 6))),
        (64, ((0, 0.12, 0.16), (-18, 0, 0)), M(
            {"Chest": (-8, 0, 0)}, neck(-20, -16, -10, -12, 26), legs_front(-62, 88, 34, side="R", spread=10),
            legs_front(-62, 88, 34, side="L", spread=10), legs_hind(8, -10, 6, side="R"), legs_hind(8, -10, 6, side="L"),
            antlers(-10, 5), tail(14, 12, 10))),
        (74, ((0, 0.14, 0.18), (-21, 0, 0)), M(
            {"Chest": (-10, 0, 0)}, neck(-24, -18, -12, -14, 30), legs_front(-70, 94, 36, side="R", spread=14),
            legs_front(-70, 94, 36, side="L", spread=14), legs_hind(10, -12, 8, side="R"), legs_hind(10, -12, 8, side="L"),
            antlers(-12, 6), tail(16, 14, 12))),
        (84, ((0, -0.10, -0.06), (6, 0, 0)), M(
            {"Chest": (12, 0, 0)}, neck(24, 20, 14, 10, 14), legs_front(14, -10, -6, side="R"), legs_front(14, -10, -6, side="L"),
            legs_hind(-6, 8, -4, side="R"), legs_hind(-6, 8, -4, side="L"), antlers(8, -4), tail(-10, -8, -6))),
        (92, ((0, -0.06, -0.04), (4, 0, 0)), M({"Chest": (8, 0, 0)}, neck(16, 14, 10, 7, 10), antlers(5), tail(-6, -4, -3))),
        (116, rest, {}),
    ])
    # ---- 4 THORN LINES: lowers the antlers (head down, antlers fanned), shakes, then tosses the head up - roots lance out. toss at +96 (4 s)
    clip(580, [
        (0, rest, {}),
        (44, ((0, -0.04, -0.08), (4, 0, 0)), M(
            {"Chest": (8, 0, 0)}, neck(14, 16, 12, 12, 8), legs_front(-8, 14, 0, side="R"), legs_front(-8, 14, 0, side="L"),
            antlers(8, 8), tail(6, 4, 3))),
        (78, ((0, -0.05, -0.10), (5, 0, 0)), M(
            {"Chest": (10, 0, 0)}, neck(18, 20, 16, 16, 6), legs_front(-10, 18, 0, side="R"), legs_front(-10, 18, 0, side="L"),
            antlers(12, 12), tail(8, 6, 4))),
        (90, ((0, -0.03, -0.12), (6, 0, 0)), M(
            {"Chest": (12, 0, 0)}, neck(20, 22, 18, 18, 4), antlers(14, 14))),
        (98, ((0, -0.18, 0.02), (-6, 0, 0)), M(
            {"Chest": (-8, 0, 0)}, neck(-26, -22, -16, -14, 20), legs_front(-18, 8, 0, side="R"), legs_front(-18, 8, 0, side="L"),
            antlers(-8, 6), tail(-6, -4, -3))),
        (108, ((0, -0.14, 0), (-4, 0, 0)), M({"Chest": (-6, 0, 0)}, neck(-20, -16, -12, -10, 16), antlers(-6, 4))),
        (144, rest, {}),
    ])
    # ---- 5 OVERGROWTH: rises slowly to full height, head thrown back, roars; stomps both forelegs at +144 (6 s) and the thorns erupt
    clip(740, [
        (0, rest, {}),
        (50, ((0, 0.06, 0.12), (-14, 0, 0)), M(
            {"Chest": (-8, 0, 0)}, neck(-14, -12, -8, -6, 12), legs_front(-40, 60, 24, side="R", spread=8),
            legs_front(-40, 60, 24, side="L", spread=8), antlers(-6, 4), tail(8, 6, 4))),
        (110, ((0, 0.12, 0.16), (-18, 0, 0)), M(
            {"Chest": (-12, 0, 0)}, neck(-22, -20, -14, -16, 40), legs_front(-70, 96, 38, side="R", spread=16),
            legs_front(-70, 96, 38, side="L", spread=16), legs_hind(8, -10, 6, side="R"), legs_hind(8, -10, 6, side="L"),
            antlers(-12, 8), tail(14, 12, 10))),
        (134, ((0, 0.14, 0.18), (-21, 0, 0)), M(
            {"Chest": (-14, 0, 0)}, neck(-26, -22, -16, -18, 44), legs_front(-76, 100, 40, side="R", spread=18),
            legs_front(-76, 100, 40, side="L", spread=18), legs_hind(10, -12, 8, side="R"), legs_hind(10, -12, 8, side="L"),
            antlers(-14, 10), tail(16, 14, 12))),
        (146, ((0, -0.12, -0.08), (7, 0, 0)), M(
            {"Chest": (14, 0, 0)}, neck(24, 20, 14, 10, 30), legs_front(16, -12, -8, side="R"), legs_front(16, -12, -8, side="L"),
            legs_hind(-8, 10, -6, side="R"), legs_hind(-8, 10, -6, side="L"), antlers(9, -5), tail(-12, -9, -7))),
        (160, ((0, -0.06, -0.04), (4, 0, 0)), M({"Chest": (8, 0, 0)}, neck(14, 12, 9, 7, 24), antlers(5))),
        (200, rest, {}),
    ])
    sc.frame_start, sc.frame_end = 1, 960


# ------------------------------------------------------------------ materials + shapes (VFX)
def mat(name, col, emit=0.0, alpha=1.0, rough=0.7):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (col[0] * 0.1, col[1] * 0.1, col[2] * 0.1, 1)
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Roughness"].default_value = rough
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


C_RED, C_RED2, C_SPORE, C_SPORE2 = (1.0, 0.07, 0.05), (1.0, 0.32, 0.10), (0.50, 1.0, 0.22), (0.80, 1.0, 0.55)
C_THORN, C_TIP, C_PETAL, C_WHITE = (0.10, 0.45, 0.12), (1.0, 0.12, 0.08), (1.0, 0.35, 0.50), (0.95, 1.0, 0.95)
M_RED = mat("GWFX_red", C_RED, 1.0, 0.45)
M_RED2 = mat("GWFX_redfill", C_RED2, 1.0, 0.6)
M_SPORE = mat("GWFX_spore", C_SPORE, 1.0, 0.55)
M_SPORE2 = mat("GWFX_spore2", C_SPORE2, 1.0, 0.85)
M_THORN = mat("GWFX_thorn", C_THORN, 0.4, 1.0, 0.5)
M_TIP = mat("GWFX_tip", C_TIP, 1.2, 1.0)
M_PETAL = mat("GWFX_petal", C_PETAL, 1.0, 0.85)
M_WHITE = mat("GWFX_white", C_WHITE, 1.0, 0.6)
M_GROUND = mat("GWFX_ground", (0.045, 0.075, 0.04), 0.0, 1.0, 0.95)
M_SLASH = mat("GWFX_slash", (0.55, 1.0, 0.4), 1.0, 0.9)

FX = bpy.data.collections.get("GW_FX") or bpy.data.collections.new("GW_FX")
if FX.name not in sc.collection.children:
    sc.collection.children.link(FX)
_MESH = {}


def mesh_of(key, builder):
    if key not in _MESH or _MESH[key].name not in bpy.data.meshes:
        me = bpy.data.meshes.new("GWFX_" + key)
        bm = bmesh.new()
        builder(bm)
        bm.to_mesh(me)
        bm.free()
        _MESH[key] = me
    return _MESH[key]


def b_disc(bm, r=1.0, h=0.03):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=64, radius1=r, radius2=r, depth=h)


def b_cone(bm, r=0.3, h=1.0, seg=6):
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=seg, radius1=r, radius2=0.0, depth=h)
    for v in res["verts"]:
        v.co.z += h / 2


def b_sphere(bm, r=1.0):
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)


def b_box(bm, x=1, y=1, z=1):
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= x
        v.co.y *= y
        v.co.z *= z


def b_tri(bm, a, b, c):
    vs = [bm.verts.new((*p, 0.0)) for p in (a, b, c)]
    bm.faces.new(vs)


def b_arc(bm, r0, r1, a0, a1, n=24, z=0.0, taper=True):
    """a crescent ribbon: outer radius r1, inner r0, between angles a0..a1 (rad); tapers to a point at both ends."""
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        a = a0 + (a1 - a0) * t
        w = math.sin(math.pi * t) ** 0.7 if taper else 1.0
        ro = r0 + (r1 - r0) * 0.5 + (r1 - r0) * 0.5 * w
        ri = r0 + (r1 - r0) * 0.5 - (r1 - r0) * 0.5 * w
        top.append(bm.verts.new((math.cos(a) * ro, math.sin(a) * ro, z)))
        bot.append(bm.verts.new((math.cos(a) * ri, math.sin(a) * ri, z)))
    for i in range(n):
        try:
            bm.faces.new((top[i], top[i + 1], bot[i + 1], bot[i]))
        except ValueError:
            pass


def fx_obj(name, me, material, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    o = bpy.data.objects.new(name, me)
    FX.objects.link(o)
    o.data.materials.clear()
    o.data.materials.append(material)
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    o["bs"] = tuple(scale)
    return o


def aim(o, direction):
    o.rotation_euler = Vector(direction).normalized().to_track_quat("Z", "Y").to_euler()


def key_fx(o, keys, loc_to=None):
    """keys [(frame, scale multiplier)] LINEAR; scale 0 before the first key. loc_to = {frame: Vector} optional movement."""
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    bs = Vector(o["bs"])
    if keys[0][0] > 1:
        o.scale = (0, 0, 0)
        o.keyframe_insert("scale", frame=1)
        o.scale = (0, 0, 0)
        o.keyframe_insert("scale", frame=keys[0][0] - 1)
    if loc_to:
        l0 = o.location.copy()
        o.location = l0
        o.keyframe_insert("location", frame=1)
    for f, s in keys:
        o.scale = bs * s
        o.keyframe_insert("scale", frame=f)
    if loc_to:
        for f, p in loc_to.items():
            o.location = p
            o.keyframe_insert("location", frame=f)
    prefs.keyframe_new_interpolation_type = old


def clear_fx():
    for o in list(FX.objects):
        bpy.data.objects.remove(o, do_unlink=True)


# ------------------------------------------------------------------ stage: ground, camera, light
def stage():
    for c in sc.collection.children:
        if c.name in ("GwThorn_Cinderbark", "GwThorn_Nightshade"):
            c.hide_render = True
            c.hide_viewport = True
    g = bpy.data.objects.get("GW_Ground")
    if g is None:
        me = bpy.data.meshes.new("GW_Ground")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=96, radius1=26, radius2=26, depth=0.05)
        bm.to_mesh(me)
        bm.free()
        g = bpy.data.objects.new("GW_Ground", me)
        sc.collection.objects.link(g)
        g.data.materials.append(M_GROUND)
    g.location = (BOSS.x, BOSS.y, -0.03)
    cam = bpy.data.objects.get("GW_Cam")
    if cam is None:
        cd = bpy.data.cameras.new("GW_Cam")
        cd.lens = 35
        cam = bpy.data.objects.new("GW_Cam", cd)
        sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    w = sc.world
    if w and w.use_nodes:
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value = (0.05, 0.075, 0.085, 1)
        bg.inputs[1].default_value = 1.0
    for n in ("GwThorn_Key", "GwThorn_Rim"):
        if n in bpy.data.objects:
            bpy.data.objects[n].data.energy = 3.2 if n.endswith("Key") else 2.2
    return cam


def look(cam, loc, target):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


# ------------------------------------------------------------------ VFX per skill
def fx_rootswipe():
    f0 = 210
    o = BOSS + Vector((0, -2.6, 0))
    d = Vector((0, -1, 0))
    L, half = 15 / U, math.radians(50)
    pts = [(o.x, o.y), (o.x + math.sin(half) * L, o.y - math.cos(half) * L), (o.x - math.sin(half) * L, o.y - math.cos(half) * L)]
    t = fx_obj("RS_zone", mesh_of("rs_tri", lambda bm: b_tri(bm, *[(p[0] - o.x, p[1] - o.y) for p in pts])), M_RED, (o.x, o.y, 0.04))
    key_fx(t, [(f0, 1), (f0 + 22, 1), (f0 + 23, 0)])
    fill = fx_obj("RS_fill", mesh_of("rs_tri", lambda bm: b_tri(bm, *[(p[0] - o.x, p[1] - o.y) for p in pts])), M_RED2, (o.x, o.y, 0.06), scale=(1, 1, 1))
    key_fx(fill, [(f0, 0.02), (f0 + 22, 1), (f0 + 23, 0)])
    # claw slash: 3 parallel crescents in the YZ plane in front of the claw (rake from high to low)
    for k, dx in enumerate((-0.55, 0.0, 0.55)):
        arc = fx_obj(f"RS_slash{k}", mesh_of("rs_arc", lambda bm: b_arc(bm, 2.15, 2.65, math.radians(-168), math.radians(-14), 28)), M_SLASH,
                     (o.x + 0.55 + dx, o.y - 0.6, 2.1), (0, math.radians(90), 0))
        key_fx(arc, [(f0 + 22, 0.3), (f0 + 24, 1.0), (f0 + 30, 1.1), (f0 + 34, 0)])
    random.seed(4)
    for i in range(12):
        a = random.uniform(-0.8, 0.8)
        sp = fx_obj(f"RS_shard{i}", mesh_of("shard", lambda bm: b_cone(bm, 0.07, 0.5, 4)), M_SLASH, (o.x, o.y - 0.8, 1.6))
        aim(sp, (math.sin(a), -math.cos(a), random.uniform(-0.1, 0.3)))
        key_fx(sp, [(f0 + 22, 0.6), (f0 + 27, 1.0), (f0 + 31, 0)],
               {f0 + 22: sp.location.copy(), f0 + 31: Vector((o.x + math.sin(a) * random.uniform(3, 5.2), o.y - math.cos(a) * random.uniform(3, 5.2), random.uniform(0.3, 1.8)))})


def fx_sporebreath():
    f0 = 260
    o = BOSS + Vector((0, -2.6, 0))
    L, half = 48 / U, math.radians(45)
    pts = [(0, 0), (math.sin(half) * L, -math.cos(half) * L), (-math.sin(half) * L, -math.cos(half) * L)]
    t = fx_obj("SB_zone", mesh_of("sb_tri", lambda bm: b_tri(bm, *pts)), M_RED, (o.x, o.y, 0.04))
    key_fx(t, [(f0, 1), (f0 + 86, 1), (f0 + 87, 0)])
    for i in range(1, 8):  # grow-fill cone (stepped like the in-game fill)
        r = i / 7
        p2 = [(0, 0), (math.sin(half) * L * r, -math.cos(half) * L * r), (-math.sin(half) * L * r, -math.cos(half) * L * r)]
        fl = fx_obj(f"SB_fill{i}", mesh_of(f"sb_tri{i}", lambda bm, p2=p2: b_tri(bm, *p2)), M_RED2, (o.x, o.y, 0.06))
        a = f0 + round(86 * i / 7)
        key_fx(fl, [(a - 1, 0.0), (a, 1), (f0 + 86, 1), (f0 + 87, 0)] if i > 1 else [(a, 1), (f0 + 86, 1), (f0 + 87, 0)])
    # inhale: spores gather toward the mouth
    mouth = Vector((BOSS.x, BOSS.y - 3.1, 3.9))
    random.seed(7)
    for i in range(26):
        v = Vector((random.uniform(-1, 1), random.uniform(-1, 0.2), random.uniform(-0.2, 1))).normalized() * random.uniform(2.0, 3.6)
        sp = fx_obj(f"SB_in{i}", mesh_of("puffS", lambda bm: b_sphere(bm, 0.11)), M_SPORE2, mouth + v)
        s0 = random.randint(18, 40)
        key_fx(sp, [(f0 + s0, 1.0), (f0 + 80, 0.6), (f0 + 82, 0)], {f0 + s0: mouth + v, f0 + 80: mouth + Vector((0, -0.05, -0.05))})
    # exhale: the cloud pours down the cone
    random.seed(11)
    for i in range(70):
        r = random.uniform(0.04, 1.0) ** 0.8
        a = random.uniform(-half, half) * r
        d = Vector((math.sin(a), -math.cos(a), 0))
        end = Vector((o.x, o.y, 0)) + d * L * r + Vector((0, 0, random.uniform(0.3, 2.4)))
        big = random.random() < 0.3
        sp = fx_obj(f"SB_out{i}", mesh_of("puffB" if big else "puffM", lambda bm, big=big: b_sphere(bm, 0.5 if big else 0.22)), M_SPORE if big else M_SPORE2, mouth)
        st = f0 + 86 + random.randint(0, 6)
        key_fx(sp, [(st, 0.3), (st + 10, 1.0), (f0 + 134, 1.6 if big else 1.0), (f0 + 148, 0)], {st: mouth, st + 22 + int(r * 14): end, f0 + 148: end + d * 1.0 + Vector((0, 0, 0.8))})


def fx_bloomburst():
    f0 = 420
    c = BOSS + Vector((0, -9.5, 0))
    R = 20 / U
    t = fx_obj("BB_zone", mesh_of("bb_disc", lambda bm: b_disc(bm, 1.0, 0.03)), M_RED, (c.x, c.y, 0.04), scale=(R, R, 1))
    key_fx(t, [(f0, 1), (f0 + 84, 1), (f0 + 85, 0)])
    fl = fx_obj("BB_fill", mesh_of("bb_disc", lambda bm: b_disc(bm, 1.0, 0.03)), M_RED2, (c.x, c.y, 0.06), scale=(R, R, 1))
    key_fx(fl, [(f0, 0.03), (f0 + 84, 1), (f0 + 85, 0)])
    # the bloom: a flower of 14 petal blades + a ring of thorns rising + glow heart
    n = 14
    for i in range(n):
        a = math.tau * i / n
        d = Vector((math.cos(a), math.sin(a), 0))
        pt = fx_obj(f"BB_petal{i}", mesh_of("petal", lambda bm: b_cone(bm, 0.5, 4.8, 4)), M_PETAL, c + d * 0.4)
        aim(pt, Vector((d.x * 0.6, d.y * 0.6, 1.0)))
        key_fx(pt, [(f0 + 84, 0.05), (f0 + 90, 1.0), (f0 + 100, 1.05), (f0 + 112, 0)])
    for i in range(36):
        a = math.tau * i / 36 + 0.05
        rr = R * (0.55 + 0.38 * (i % 3) / 2)
        th = fx_obj(f"BB_thorn{i}", mesh_of("thornS", lambda bm: b_cone(bm, 0.28, 2.2, 5)), M_THORN, c + Vector((math.cos(a) * rr, math.sin(a) * rr, 0)))
        aim(th, Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 1.0)))
        key_fx(th, [(f0 + 85, 0.05), (f0 + 91, 1.0), (f0 + 104, 1.0), (f0 + 114, 0)])
        tp = fx_obj(f"BB_tip{i}", mesh_of("tip", lambda bm: b_sphere(bm, 0.14)), M_TIP, c + Vector((math.cos(a) * rr, math.sin(a) * rr, 2.2)))
        key_fx(tp, [(f0 + 85, 0.05), (f0 + 91, 1.0), (f0 + 104, 1.0), (f0 + 114, 0)], {f0 + 85: c + Vector((math.cos(a) * rr, math.sin(a) * rr, 0)), f0 + 91: c + Vector((math.cos(a) * rr, math.sin(a) * rr, 2.2))})
    he = fx_obj("BB_heart", mesh_of("heart", lambda bm: b_sphere(bm, 1.0)), M_SPORE2, c + Vector((0, 0, 0.9)), scale=(1, 1, 1.5))
    key_fx(he, [(f0 + 84, 0.1), (f0 + 90, 1.4), (f0 + 104, 1.0), (f0 + 114, 0)])
    rg = fx_obj("BB_ring", mesh_of("ring", lambda bm: b_arc(bm, 0.9, 1.0, 0, math.tau - 0.001, 64, 0.0, False)), M_WHITE, (c.x, c.y, 0.1), scale=(R, R, 1))
    key_fx(rg, [(f0 + 84, 0.1), (f0 + 94, 1.1), (f0 + 100, 1.2), (f0 + 104, 0)])


def fx_thornlines():
    f0 = 580
    o = BOSS + Vector((0, -2.6, 0))
    Ln, W = 66 / U, 7 / U
    dirs = [-26, -13, 0, 13, 26]
    random.seed(3)
    for k, ang in enumerate(dirs):
        a = math.radians(ang)
        d = Vector((math.sin(a), -math.cos(a), 0))
        mid = o + d * Ln / 2
        bar = fx_obj(f"TL_zone{k}", mesh_of("tl_bar", lambda bm: b_box(bm, 1, 1, 0.03)), M_RED, (mid.x, mid.y, 0.04), (0, 0, a), (W, Ln, 1))
        key_fx(bar, [(f0, 1), (f0 + 96, 1), (f0 + 97, 0)])
        fl = fx_obj(f"TL_fill{k}", mesh_of("tl_bar", lambda bm: b_box(bm, 1, 1, 0.03)), M_RED2, (o.x, o.y, 0.06), (0, 0, a), (W, Ln, 1))
        key_fx(fl, [(f0, 0.01), (f0 + 96, 1.0), (f0 + 97, 0)], {f0: o + d * 0.05, f0 + 96: mid})
        # thorns lance up along the line one after another; they fill the WHOLE red bar (everything inside the zone is hit, nothing outside)
        n = 20
        side_v = Vector((d.y, -d.x, 0))
        for j in range(n):
            along = Ln * (j + 0.5) / n
            for ci, off in enumerate((-W * 0.3, 0.0, W * 0.3)):
                q = o + d * (along + random.uniform(-0.15, 0.15)) + side_v * (off + random.uniform(-0.12, 0.12))
                th = fx_obj(f"TL_th{k}_{j}_{ci}", mesh_of("thornT", lambda bm: b_cone(bm, 0.30, 2.6, 5)), M_THORN, q)
                aim(th, (d.x * 0.25, d.y * 0.25, 1.0))
                st = f0 + 97 + int(j * 1.5)
                key_fx(th, [(st, 0.05), (st + 4, random.uniform(0.85, 1.15)), (f0 + 132, 1.0), (f0 + 142, 0)])
                tp = fx_obj(f"TL_tp{k}_{j}_{ci}", mesh_of("tip", lambda bm: b_sphere(bm, 0.12)), M_TIP, q + Vector((d.x * 0.25, d.y * 0.25, 1.0)).normalized() * 2.6)
                key_fx(tp, [(st, 0.05), (st + 4, 1.0), (f0 + 132, 1.0), (f0 + 142, 0)], {st: q, st + 4: q + Vector((d.x * 0.25, d.y * 0.25, 1.0)).normalized() * 2.6})


def fx_overgrowth():
    f0 = 740
    C = Vector((BOSS.x, BOSS.y, 0))
    R = 66 / U
    zone = fx_obj("OG_zone", mesh_of("og_disc", lambda bm: b_disc(bm, 1.0, 0.03)), M_RED, (C.x, C.y, 0.04), scale=(R, R, 1))
    key_fx(zone, [(f0, 1), (f0 + 146, 1), (f0 + 147, 0)])
    safe = [Vector((-9, -5, 0)), Vector((8, -11, 0)), Vector((9, 8, 0)), Vector((-6, 11, 0)), Vector((1, -16, 0))]
    sr = 9 / U
    for i, s in enumerate(safe):
        p = C + s * 0.78
        sw = fx_obj(f"OG_safe{i}", mesh_of("og_safe", lambda bm: b_disc(bm, 1.0, 0.03)), M_WHITE, (p.x, p.y, 0.09), scale=(sr, sr, 1))
        key_fx(sw, [(f0 + 2, 0.05), (f0 + 12, 1), (f0 + 146, 1), (f0 + 147, 0)])
        rg = fx_obj(f"OG_safering{i}", mesh_of("ring", lambda bm: b_arc(bm, 0.9, 1.0, 0, math.tau - 0.001, 64, 0.0, False)), M_WHITE, (p.x, p.y, 0.12), scale=(sr * 1.12, sr * 1.12, 1))
        key_fx(rg, [(f0 + 2, 0.05), (f0 + 12, 1), (f0 + 196, 1), (f0 + 210, 0)])
    # the eruption: thorn vines everywhere outside the white circles
    random.seed(21)
    n = 0
    while n < 150:
        a, d = random.uniform(0, math.tau), math.sqrt(random.random()) * (R - 1)
        p = C + Vector((math.cos(a) * d, math.sin(a) * d, 0))
        if any((p - (C + s * 0.78)).length < sr + 0.9 for s in safe) or (p - C).length < 2.5:
            continue
        h = random.uniform(1.6, 3.4)
        th = fx_obj(f"OG_th{n}", mesh_of("thornO", lambda bm: b_cone(bm, 0.34, 1.0, 5)), M_THORN, p, scale=(1, 1, h))
        aim(th, (random.uniform(-0.25, 0.25), random.uniform(-0.25, 0.25), 1.0))
        th["bs"] = (1, 1, h)
        st = f0 + 147 + int((p - C).length * 0.55)
        key_fx(th, [(st, 0.05), (st + 4, 1.0), (f0 + 196, 1.0), (f0 + 210, 0)])
        if n % 2 == 0:
            tp = fx_obj(f"OG_tp{n}", mesh_of("tip", lambda bm: b_sphere(bm, 0.14)), M_TIP, p + Vector((0, 0, h)))
            key_fx(tp, [(st, 0.05), (st + 4, 1.0), (f0 + 196, 1.0), (f0 + 210, 0)])
        n += 1
    ring = fx_obj("OG_wave", mesh_of("ring", lambda bm: b_arc(bm, 0.93, 1.0, 0, math.tau - 0.001, 96, 0.0, False)), M_SPORE2, (C.x, C.y, 0.15), scale=(1, 1, 1))
    key_fx(ring, [(f0 + 146, 1.5), (f0 + 170, R), (f0 + 172, 0)])


FXFN = {"RootSwipe": fx_rootswipe, "SporeBreath": fx_sporebreath, "BloomBurst": fx_bloomburst, "ThornLines": fx_thornlines, "Overgrowth": fx_overgrowth}
# clip -> (start frame, local frames to render, camera location, camera target)
SHOTS = {
    "RootSwipe": (210, [0, 14, 20, 23, 27, 42], (BOSS.x + 12, BOSS.y - 4, 4.2), (BOSS.x, BOSS.y - 3.6, 2.3)),
    "SporeBreath": (260, [0, 40, 80, 90, 104, 136], (BOSS.x + 24, BOSS.y - 9, 8.5), (BOSS.x, BOSS.y - 8, 2.0)),
    "BloomBurst": (420, [0, 30, 70, 85, 92, 114], (BOSS.x + 24, BOSS.y - 6, 9.0), (BOSS.x, BOSS.y - 6, 2.6)),
    "ThornLines": (580, [0, 60, 90, 104, 118, 136], (BOSS.x + 26, BOSS.y - 12, 11.0), (BOSS.x, BOSS.y - 10, 1.5)),
    "Overgrowth": (740, [0, 100, 134, 150, 164, 196], (BOSS.x + 50, BOSS.y - 6, 52.0), (BOSS.x, BOSS.y - 1, 0.0)),
}


def build_all():
    cam = stage()
    clear_fx()
    build_anims()
    for fn in FXFN.values():
        fn()
    return cam


def render_clip(name):
    f0, frames, cl, ct = SHOTS[name]
    cam = bpy.data.objects["GW_Cam"]
    look(cam, cl, ct)
    sc.render.filepath = os.path.join(OUT, "tmp.png")
    paths = []
    for i, lf in enumerate(frames):
        sc.frame_set(f0 + lf)
        p = os.path.join(OUT, f"{name}_{i}.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    return paths


print("[grovewarden_skills] loaded: build_all(), render_clip(name)")
