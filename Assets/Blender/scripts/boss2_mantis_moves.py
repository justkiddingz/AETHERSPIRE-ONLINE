"""
Aetherspire Online - Floor 2 boss "Mist Wing Queen" (concept E3, picked 2026-12-11): MOVE + RANGE preview so the user can decide the
skill set (user: "ลองทำ blender ให้ฉันดูให้เห็นท่าและระยะชัดๆ จะตัดสินใจ"). Draft-2 skills: every AREA keeps the Floor 1 boss size
(cone 90/48, circle r20, lines 7x66, safe circles r9, basic arc 100/15 - studs), but each move is DODGED differently:
  Twin Scythe   - two slashes L then R (basic, no warning)
  Gale Pursuit  - cone at you, then she turns and fires a 2nd cone where you moved (dodge twice)
  Lotus Pounce  - leaps ONTO your spot, circle bursts round the landing (wait for the marker, then run)
  Mirage Grid   - mist clones dash 3 vertical lines, then 2 horizontal lines (safe gaps change)
  Moonveil Drift- she flies up; the whole arena is hit except rune-ring shadows that DRIFT (walk with them)
Arena + ranges at real scale: 1 m = 2.85 studs. Red = warning area, darker red fill grows over the warning time, white flash = hit.
The blue figure = a player dodging. Side panel (N > "Mantis"): one Play button per move, cameras, label toggle.
Run: exec(open(r"<repo>/Assets/Blender/scripts/boss2_mantis_moves.py", encoding="utf-8").read(), {})   (scene "Boss2MantisMoves")
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
_ns = globals()
_ns["B2M_HELPERS_ONLY"] = True
exec(open(os.path.join(REPO, "Assets", "Blender", "scripts", "boss2_mantis_v2.py"), encoding="utf-8").read(), _ns)
V = Vector
SCENE = "Boss2MantisMoves"
ST = 1 / 2.85                      # studs -> metres
FPS = 24

# ranges (studs, = Floor 1 boss) and warnings (seconds, draft 2)
CONE_A, CONE_L = 90, 48 * ST
NOVA_R = 20 * ST
LINE_W, LINE_L = 7 * ST, 66 * ST
SAFE_R = 9 * ST
ARC_A, ARC_L = 100, 15 * ST
ARENA_R = 69 * ST
W_GALE, W_POUNCE, W_GRID, W_DRIFT = 1.6, 1.6, 2.0, 3.2

CLIPS = {}   # name -> (start, end, label)


# ---------------------------------------------------------------- mesh helpers
def mesh_from_acc(name, acc, pivot=V((0, 0, 0)), single_mat=None):
    """merge every colour of an Acc into ONE mesh (one material slot per colour), verts relative to pivot"""
    bm_all = bmesh.new()
    mats = []
    for col, data in acc.acc.items():
        me = bpy.data.meshes.new("tmp")
        if isinstance(data, tuple):
            me.from_pydata([tuple(v) for v in data[0]], [], data[1])
        else:
            data.to_mesh(me)
        idx = len(mats)
        mats.append(single_mat or material(col))
        for p in me.polygons:
            p.material_index = idx
        bm_all.from_mesh(me)
        bpy.data.meshes.remove(me)
    bmesh.ops.translate(bm_all, vec=-pivot, verts=bm_all.verts)
    me = bpy.data.meshes.new(name)
    bm_all.to_mesh(me)
    bm_all.free()
    for m in mats:
        me.materials.append(m)
    if single_mat:
        for p in me.polygons:
            p.material_index = 0
    return me


def new_ob(name, me, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, me)
    bpy.context.window.scene.collection.objects.link(ob)
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


def empty(name, parent=None, loc=(0, 0, 0)):
    return new_ob(name, None, parent, loc)


def flat_mat(name, rgb, alpha=1.0, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Roughness"].default_value = 0.9
    if emit > 0:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs:
                b.inputs[k].default_value = (*rgb, 1)
                break
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
            except (AttributeError, TypeError):
                pass
        try:
            m.use_transparency_overlap = True
        except AttributeError:
            pass
    m.diffuse_color = (*rgb, alpha)
    return m


def shape_mesh(name, kind, a=0.0, b=0.0, z=0.0, segs=40):
    """flat shapes on the ground, local origin = apex (sector) / centre (disc, rect, ring); front = -Y"""
    bm = bmesh.new()
    if kind == "sector":          # a = radius, b = angle deg
        c = bm.verts.new((0, 0, z))
        n = max(8, int(b / 4))
        pts = []
        for i in range(n + 1):
            t = math.radians(-b / 2 + b * i / n)
            pts.append(bm.verts.new((math.sin(t) * a, -math.cos(t) * a, z)))
        for i in range(n):
            bm.faces.new((c, pts[i + 1], pts[i]))
    elif kind == "disc":          # a = radius
        c = bm.verts.new((0, 0, z))
        pts = [bm.verts.new((math.cos(i * math.tau / segs) * a, math.sin(i * math.tau / segs) * a, z)) for i in range(segs)]
        for i in range(segs):
            bm.faces.new((c, pts[i], pts[(i + 1) % segs]))
    elif kind == "ring":          # a = radius, b = thickness
        o = [bm.verts.new((math.cos(i * math.tau / segs) * (a + b / 2), math.sin(i * math.tau / segs) * (a + b / 2), z)) for i in range(segs)]
        n = [bm.verts.new((math.cos(i * math.tau / segs) * (a - b / 2), math.sin(i * math.tau / segs) * (a - b / 2), z)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((n[i], o[i], o[j], n[j]))
    elif kind == "rect":          # a = width (x), b = length (y), centred
        vs = [bm.verts.new((x, y, z)) for x, y in ((-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2))]
        bm.faces.new(vs)
    elif kind == "sector_edge":   # outline of a sector: a = radius, b = angle
        n = max(8, int(b / 4))
        th = 0.08
        for i in range(n):
            t0, t1 = math.radians(-b / 2 + b * i / n), math.radians(-b / 2 + b * (i + 1) / n)
            q = [bm.verts.new((math.sin(t) * r, -math.cos(t) * r, z)) for t, r in ((t0, a - th), (t0, a + th), (t1, a + th), (t1, a - th))]
            bm.faces.new(q)
        for t in (math.radians(-b / 2), math.radians(b / 2)):
            d, s = V((math.sin(t), -math.cos(t), 0)), V((math.cos(t), math.sin(t), 0)) * th
            q = [bm.verts.new(tuple(p)) for p in (s + V((0, 0, z)), d * a + s + V((0, 0, z)), d * a - s + V((0, 0, z)), -s + V((0, 0, z)))]
            bm.faces.new(q)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------- keyframe helpers
def key(ob, f, loc=None, rot=None, sc=None):
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert("location", frame=f)
    if rot is not None:
        ob.rotation_euler = rot
        ob.keyframe_insert("rotation_euler", frame=f)
    if sc is not None:
        ob.scale = (sc, sc, sc) if isinstance(sc, (int, float)) else sc
        ob.keyframe_insert("scale", frame=f)


def vis(ob, spans):
    """visible only inside the frame spans [(a, b), ...]"""
    ob.hide_viewport = ob.hide_render = True
    ob.keyframe_insert("hide_viewport", frame=0)
    ob.keyframe_insert("hide_render", frame=0)
    for a, b in spans:
        ob.hide_viewport = ob.hide_render = False
        ob.keyframe_insert("hide_viewport", frame=a)
        ob.keyframe_insert("hide_render", frame=a)
        ob.hide_viewport = ob.hide_render = True
        ob.keyframe_insert("hide_viewport", frame=b)
        ob.keyframe_insert("hide_render", frame=b)
    ob.hide_viewport = ob.hide_render = False


def face_yaw(frm, to):
    d = V(to) - V(frm)
    return math.atan2(d.x, -d.y)


def fwd(yaw):
    return V((math.sin(yaw), -math.cos(yaw), 0))


def sec(s):
    return int(round(s * FPS))


# ---------------------------------------------------------------- build the boss (E3) as posable parts
def build_boss():
    rng = random.Random(53)
    S = dict(body="e_pale", bodyD="e_paleD", plate="e_paleD", trim="m_lotus", spine="m_lotus", arm="e_pale", leg="e_paleD",
             blade="e_silk", edge="m_glow")
    root = empty("Q_Root")
    body = Acc("q_body")
    abdomen(body, S, rng)
    thorax(body, S)
    H = head(body, S, "m_lure")
    walk_legs(body, S)
    for k in range(5):
        a = math.pi / 2 + (k - 2) * 0.45
        leaf(body, "m_lotus" if k % 2 else "m_lotusL", H + P(0, 0.1, 0.45), V((math.cos(a) * 0.7, 0.3, 1.0)), 1.0 - abs(k - 2) * 0.15, 0.35)
    rock(body, "m_lure", H + P(0, 0.05, 0.62), 0.12, seed=2, jit=0.0)
    new_ob("Q_Body", mesh_from_acc("Q_Body", body), root)
    parts = {"root": root}
    for sx, nm in ((-1, "L"), (1, "R")):
        arm = Acc("q_arm" + nm)
        e, w, tip = raptorial(arm, S, sx, raise_=1.3)
        mid = w.lerp(tip, 0.45)
        ring(arm, "m_glow", mid, 0.75, 0.03, 26, 1.1)
        ring(arm, "m_lotus", mid, 0.58, 0.02, 22, 1.1)
        piv = P(sx * 0.42, -0.45, 4.3)
        parts["arm" + nm] = new_ob("Q_Arm" + nm, mesh_from_acc("Q_Arm" + nm, arm, piv), root, piv)
        wg = Acc("q_wing" + nm)
        wing(wg, "m_wing", "m_glow", P(sx * 0.35, 0.65, 3.45), V((sx * 1.0, 0.55, 0.75)), 5.0, 1.5, veins=6)
        wing(wg, "e_wingP", "m_glow", P(sx * 0.32, 0.95, 3.3), V((sx * 1.0, 0.9, 0.3)), 4.1, 1.2, veins=5)
        piv = P(sx * 0.35, 0.75, 3.4)
        parts["wing" + nm] = new_ob("Q_Wing" + nm, mesh_from_acc("Q_Wing" + nm, wg, piv), root, piv)
    # one static "mist clone" mesh (whole body, ghost material) for Mirage Grid
    ghost = Acc("q_ghost")
    abdomen(ghost, S, rng)
    thorax(ghost, S)
    head(ghost, S, "m_lure")
    walk_legs(ghost, S)
    for sx in (-1, 1):
        raptorial(ghost, S, sx, raise_=0.6)
        wing(ghost, "m_wing", "m_glow", P(sx * 0.35, 0.65, 3.45), V((sx * 0.6, 1.0, 0.25)), 4.4, 1.3, veins=0)
    parts["ghost_me"] = mesh_from_acc("Q_Ghost", ghost, single_mat=flat_mat("Q_GhostMat", (0.55, 1.0, 0.95), 0.35, 1.5))
    return parts


def build_player():
    acc = Acc("q_player")
    hero(acc, 0, 0)
    return new_ob("Player", mesh_from_acc("Player", acc))


# ---------------------------------------------------------------- arena
def build_arena():
    floor = Acc("q_floor")
    spun_at(floor, "m_stoneD", 0, 0, [(26.5, -0.6), (26.0, 0.0), (0.0, 0.0)], segs=48)
    spun_at(floor, "m_water", 0, 0, [(26.0, 0.0), (26.0, 0.01), (ARENA_R, 0.01), (ARENA_R, 0.0)], segs=48)
    ring(floor, "m_bone", (0, 0, 0.02), ARENA_R, 0.06, 64, math.pi / 2)
    rng = random.Random(7)
    for k in range(14):                                   # bone ribs round the edge (the arena cage, kept low)
        a = k * math.tau / 14
        if abs(math.sin(a)) > 0.97:
            continue                                      # doorway gaps at +-Y
        x, y = math.cos(a) * 25.6, math.sin(a) * 25.6
        h = rng.uniform(4, 6.5)
        limb(floor, "m_bone", [P(x, y, -0.3), P(x * 1.02, y * 1.02, h * 0.6), P(x * 0.93, y * 0.93, h)], [0.4, 0.32, 0.1], 6)
    for k in range(10):
        a = rng.uniform(0, math.tau)
        lilypad(floor, (math.cos(a) * 25.0, math.sin(a) * 25.0, 0.02), rng.uniform(0.4, 0.8))
    new_ob("Arena", mesh_from_acc("Arena", floor))
    # 10-stud scale ruler at the front edge
    rul = new_ob("Ruler10", shape_mesh("Ruler10", "rect", 10 * ST, 0.25, 0.03), loc=(-6, -21.5, 0))
    rul.data.materials.append(flat_mat("Q_White", (1, 1, 1), 1.0, 1.0))
    txt(" 10 studs", (-6, -22.6, 0.05), 0.7, flat=True)


def txt(body, loc, size, flat=False, name=None):
    cu = bpy.data.curves.new(name or ("T_" + body[:12]), "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    ob = bpy.data.objects.new(name or ("T_" + body[:12]), cu)
    bpy.context.window.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (0, 0, 0) if flat else (math.radians(70), 0, 0)
    cu.materials.append(flat_mat("Q_White", (1, 1, 1), 1.0, 1.0))
    return ob


# ---------------------------------------------------------------- zones
RED = None
FILL = None
HIT = None
EDGE = None


def zone(name, kind, a, b, loc, yaw, warn_from, hit_at, flash=6, fill=True, hit_mat=None):
    """red warning area (warn_from..hit_at), fill grows over the warning, white flash at the hit"""
    z = new_ob(name, shape_mesh(name, kind, a, b, 0.04), loc=loc)
    z.rotation_euler = (0, 0, yaw)
    z.data.materials.append(RED)
    vis(z, [(warn_from, hit_at)])
    if fill and hit_at > warn_from:
        f = new_ob(name + "_fill", shape_mesh(name + "_fill", kind, a, b, 0.05), loc=loc)
        f.rotation_euler = (0, 0, yaw)
        f.data.materials.append(FILL)
        key(f, warn_from, sc=0.02)
        key(f, hit_at, sc=1.0)
        vis(f, [(warn_from, hit_at)])
    if kind in ("sector",):
        e = new_ob(name + "_edge", shape_mesh(name + "_edge", "sector_edge", a, b, 0.06), loc=loc)
        e.rotation_euler = (0, 0, yaw)
        e.data.materials.append(EDGE)
        vis(e, [(warn_from, hit_at + flash)])
    h = new_ob(name + "_hit", shape_mesh(name + "_hit", kind, a, b, 0.07), loc=loc)
    h.rotation_euler = (0, 0, yaw)
    h.data.materials.append(hit_mat or HIT)
    vis(h, [(hit_at, hit_at + flash)])
    return z


def label(clip, text, a, b):
    t = txt(text, (0, 16, 9.5), 1.25, name="Label_" + clip)
    vis(t, [(a, b)])


# ---------------------------------------------------------------- moves
def rest_pose(p, f, loc=(0, 0, 0), yaw=0.0):
    key(p["root"], f, loc=loc, rot=(0, 0, yaw))
    for s in ("L", "R"):
        key(p["arm" + s], f, rot=(0, 0, 0))
        key(p["wing" + s], f, rot=(0, 0, 0))


def idle(p, pl, f0):
    f1 = f0 + 48
    rest_pose(p, f0)
    key(pl, f0, loc=(0, -11, 0))
    key(p["root"], f0 + 24, loc=(0, 0, 0.12))
    key(p["root"], f1, loc=(0, 0, 0))
    for s, sx in (("L", -1), ("R", 1)):
        key(p["arm" + s], f0 + 24, rot=(-0.08, 0, 0))
        key(p["arm" + s], f1, rot=(0, 0, 0))
        key(p["wing" + s], f0 + 24, rot=(0, sx * 0.08, 0))
        key(p["wing" + s], f1, rot=(0, 0, 0))
    CLIPS["Idle"] = (f0, f1, "Idle (breathing)")
    label("Idle", "MIST WING QUEEN  -  idle", f0, f1)


def twin_scythe(p, pl, f0):
    f1 = f0 + 60
    rest_pose(p, f0)
    key(pl, f0, loc=(0, -4.2, 0))
    hitR, hitL = f0 + 16, f0 + 28
    # right arm: raise -> slash across
    key(p["armR"], f0 + 8, rot=(-0.55, 0, -0.2))
    key(p["armR"], hitR, rot=(0.75, 0, 0.55))
    key(p["armR"], f0 + 40, rot=(0, 0, 0))
    key(p["armL"], f0 + 14, rot=(-0.55, 0, 0.2))
    key(p["armL"], hitL, rot=(0.75, 0, -0.55))
    key(p["armL"], f0 + 48, rot=(0, 0, 0))
    key(p["root"], hitR, rot=(0, 0, -0.12))
    key(p["root"], hitL, rot=(0, 0, 0.12))
    key(p["root"], f0 + 48, rot=(0, 0, 0))
    zone("Z_Basic1", "sector", ARC_L, ARC_A, (0, 0, 0), 0.0, hitR, hitR, flash=6, fill=False)
    zone("Z_Basic2", "sector", ARC_L, ARC_A, (0, 0, 0), 0.0, hitL, hitL, flash=6, fill=False)
    CLIPS["TwinScythe"] = (f0, f1, "Basic: Twin Scythe (2 hits, no warning)")
    label("TwinScythe", "TWIN SCYTHE  (basic)  -  arc 100 deg x 15 studs, hit L then R, no warning", f0, f1)


def gale_pursuit(p, pl, f0):
    w = sec(W_GALE)
    P1, P2, P3 = V((0, -9, 0)), V((9, -6, 0)), V((-2.5, -10, 0))
    a1 = f0 + 6
    h1 = a1 + w
    yaw2 = face_yaw((0, 0, 0), P2)
    a2 = h1 + 14
    h2 = a2 + w
    f1 = h2 + 30
    rest_pose(p, f0)
    key(pl, f0, loc=P1)
    key(pl, h1 - 16, loc=P1)
    key(pl, h1 - 2, loc=P2)                               # dodge 1 (sideways out of the cone)
    key(pl, a2 + 14, loc=P2)
    key(pl, h2 - 4, loc=P3)                               # dodge 2
    key(pl, f1, loc=P3)
    for s, sx in (("L", -1), ("R", 1)):                   # wing beats: cock back during the warning, beat at the hit
        key(p["wing" + s], a1, rot=(0, 0, 0))
        key(p["wing" + s], h1 - 3, rot=(0.25, sx * -0.55, 0))
        key(p["wing" + s], h1 + 3, rot=(-0.2, sx * 0.5, 0))
        key(p["wing" + s], a2, rot=(0, 0, 0))
        key(p["wing" + s], h2 - 3, rot=(0.25, sx * -0.55, 0))
        key(p["wing" + s], h2 + 3, rot=(-0.2, sx * 0.5, 0))
        key(p["wing" + s], f1, rot=(0, 0, 0))
        key(p["arm" + s], a1, rot=(-0.4, 0, 0))
    key(p["root"], h1, loc=(0, 0, 0.6), rot=(0, 0, 0))
    key(p["root"], h1 + 10, loc=(0, 0, 0), rot=(0, 0, 0))
    key(p["root"], a2, loc=(0, 0, 0), rot=(0, 0, yaw2))  # turns to where you went
    key(p["root"], h2, loc=(0, 0, 0.6), rot=(0, 0, yaw2))
    key(p["root"], f1, loc=(0, 0, 0), rot=(0, 0, yaw2))
    zone("Z_Gale1", "sector", CONE_L, CONE_A, tuple(fwd(0) * 1.5), 0.0, a1, h1)
    zone("Z_Gale2", "sector", CONE_L, CONE_A, tuple(fwd(yaw2) * 1.5), yaw2, a2, h2)
    CLIPS["GalePursuit"] = (f0, f1, "Skill 1: Gale Pursuit (cone x2, 2nd follows you)")
    label("GalePursuit", f"GALE PURSUIT  -  cone 90 deg x 48 studs, TWICE: 2nd cone aims where you moved  (warn {W_GALE}s each)", f0, f1)


def lotus_pounce(p, pl, f0):
    w = sec(W_POUNCE)
    T = V((-2.5, -10, 0))
    yaw = face_yaw((0, 0, 0), T)
    a = f0 + 6
    hit = a + w
    f1 = hit + 36
    rest_pose(p, f0)
    key(pl, f0, loc=T)
    key(pl, a + 8, loc=T)                                # waits for the marker...
    key(pl, hit - 4, loc=T + V((8.5, -3.5, 0)))          # ...then runs out
    key(pl, f1, loc=T + V((8.5, -3.5, 0)))
    key(p["root"], a, loc=(0, 0, 0), rot=(0, 0, yaw))
    key(p["root"], a + 10, loc=(0, 0, -0.5), rot=(0.12, 0, yaw))   # crouch
    mid = (V((0, 0, 0)) + T) / 2
    key(p["root"], a + 22, loc=mid + V((0, 0, 7.5)), rot=(-0.15, 0, yaw))   # leap
    key(p["root"], hit, loc=T, rot=(0.2, 0, yaw))       # lands on your spot
    key(p["root"], hit + 14, loc=T, rot=(0, 0, yaw))
    key(p["root"], f1, loc=T, rot=(0, 0, yaw))
    for s in ("L", "R"):
        key(p["arm" + s], a + 10, rot=(-0.7, 0, 0))
        key(p["arm" + s], hit, rot=(0.9, 0, 0))          # both scythes stab down
        key(p["arm" + s], hit + 18, rot=(0.9, 0, 0))
        key(p["arm" + s], f1, rot=(0, 0, 0))
        key(p["wing" + s], a + 12, rot=(0, 0, 0))
        key(p["wing" + s], a + 20, rot=(-0.3, (0.6 if s == "R" else -0.6), 0))
        key(p["wing" + s], hit + 6, rot=(0, 0, 0))
    zone("Z_Pounce", "disc", NOVA_R, 0, tuple(T), 0.0, a, hit)
    CLIPS["LotusPounce"] = (f0, f1, "Skill 2: Lotus Pounce (lands on YOU, circle r20)")
    label("LotusPounce", f"LOTUS POUNCE  -  leaps onto your spot, circle radius 20 studs  (warn {W_POUNCE}s)", f0, f1)


def mirage_grid(p, pl, f0):
    w = sec(W_GRID)
    a1 = f0 + 8
    h1 = a1 + w
    a2 = h1 + 4
    h2 = a2 + w
    f1 = h2 + 30
    B = V((0, 7, 0))
    rest_pose(p, f0, loc=B)
    key(pl, f0, loc=(3.5, -8, 0))
    key(pl, h1 + 2, loc=(3.5, -8, 0))
    key(pl, h2 - 14, loc=(3.5, -5, 0))                    # gap changes for wave 2
    key(pl, f1, loc=(3.5, -5, 0))
    for s in ("L", "R"):                                  # she raises both scythes and the clones go
        key(p["arm" + s], a1, rot=(-0.8, 0, 0))
        key(p["arm" + s], h2, rot=(-0.8, 0, 0))
        key(p["arm" + s], f1, rot=(0, 0, 0))
    cy = -6.0
    xs = (-7.0, 0.0, 7.0)
    for i, x in enumerate(xs):                            # wave 1: 3 lines along Y
        zone(f"Z_GridV{i}", "rect", LINE_W, LINE_L, (x, cy, 0), 0.0, a1, h1)
    ys = (-8.5, -1.5)
    for i, y in enumerate(ys):                            # wave 2: 2 lines along X
        zone(f"Z_GridH{i}", "rect", LINE_L, LINE_W, (0, y, 0), 0.0, a2, h2)
    # mist clones dash along the lines at the hit
    for i, x in enumerate(xs):
        g = new_ob(f"Q_CloneV{i}", p["ghost_me"])
        g.scale = (0.8, 0.8, 0.8)
        key(g, h1 - 6, loc=(x, cy + LINE_L / 2, 0), rot=(0, 0, 0))
        key(g, h1 + 6, loc=(x, cy - LINE_L / 2, 0), rot=(0, 0, 0))
        vis(g, [(h1 - 6, h1 + 8)])
    for i, y in enumerate(ys):
        g = new_ob(f"Q_CloneH{i}", p["ghost_me"])
        g.scale = (0.8, 0.8, 0.8)
        key(g, h2 - 6, loc=(-LINE_L / 2, y, 0), rot=(0, 0, math.pi / 2))
        key(g, h2 + 6, loc=(LINE_L / 2, y, 0), rot=(0, 0, math.pi / 2))
        vis(g, [(h2 - 6, h2 + 8)])
    CLIPS["MirageGrid"] = (f0, f1, "Skill 3: Mirage Grid (3 lines, then 2 across)")
    label("MirageGrid", f"MIRAGE GRID  -  lines 7 x 66 studs: 3 down, then 2 across - move between waves  (warn {W_GRID}s each)", f0, f1)


def moonveil_drift(p, pl, f0):
    w = sec(W_DRIFT)
    up = f0 + 24
    a = f0 + 20
    hit = a + w
    f1 = hit + 50
    rest_pose(p, f0)
    key(p["root"], up, loc=(0, 0, 7.0), rot=(-0.25, 0, 0))
    key(p["root"], hit + 14, loc=(0, 0, 7.0), rot=(-0.25, 0, 0))
    key(p["root"], f1 - 6, loc=(0, 0, 0), rot=(0, 0, 0))
    for s, sx in (("L", -1), ("R", 1)):
        key(p["wing" + s], up, rot=(-0.2, sx * 0.55, 0))
        for k in range(6):                                # hovering beats
            ff = up + 6 + k * 12
            if ff < hit + 14:
                key(p["wing" + s], ff, rot=(-0.2, sx * (0.2 if k % 2 else 0.6), 0))
        key(p["wing" + s], f1, rot=(0, 0, 0))
        key(p["arm" + s], up, rot=(-1.0, 0, sx * 0.3))
        key(p["arm" + s], hit, rot=(0.6, 0, 0))
        key(p["arm" + s], f1, rot=(0, 0, 0))
    zone("Z_Drift", "disc", ARENA_R, 0, (0, 0, 0), 0.0, a, hit, flash=10, fill=False,
         hit_mat=flat_mat("Q_HitSoft", (1.0, 0.55, 0.5), 0.45, 1.2))
    starts = [V((-8, -8, 0)), V((8, -6, 0)), V((0, 9, 0))]
    ends = [V((-3.5, -13, 0)), V((13, -1.5, 0)), V((-6, 11, 0))]
    safe_m = flat_mat("Q_Safe", (0.2, 0.95, 0.55), 0.8, 1.0)
    ring_m = flat_mat("Q_Rune", (0.6, 1.0, 0.95), 1.0, 3.0)
    for i, (s0, s1) in enumerate(zip(starts, ends)):
        d = new_ob(f"Q_Safe{i}", shape_mesh(f"Q_Safe{i}", "disc", SAFE_R, 0, 0.09))
        d.data.materials.append(safe_m)
        r = new_ob(f"Q_SafeRing{i}", shape_mesh(f"Q_SafeRing{i}", "ring", SAFE_R, 0.18, 0.1))
        r.data.materials.append(ring_m)
        sky = new_ob(f"Q_SkyRune{i}", shape_mesh(f"Q_SkyRune{i}", "ring", SAFE_R, 0.12, 0.0))
        sky.data.materials.append(ring_m)
        for ob, z in ((d, 0), (r, 0), (sky, 11.0)):
            key(ob, a, loc=s0 + V((0, 0, z)))
            key(ob, hit, loc=s1 + V((0, 0, z)))       # the safe shadows DRIFT
            vis(ob, [(a, hit + 10)])
    key(pl, f0, loc=(-8, -9, 0))
    key(pl, a + 10, loc=(-8, -8.5, 0))
    key(pl, hit - 2, loc=(-3.7, -13, 0))               # walks with its shadow
    key(pl, f1, loc=(-3.7, -13, 0))
    # light blades falling everywhere outside the final safe circles
    bl = Acc("q_blades")
    rng = random.Random(11)
    n = 0
    while n < 70:
        x, y = rng.uniform(-ARENA_R, ARENA_R), rng.uniform(-ARENA_R, ARENA_R)
        q = V((x, y, 0))
        if q.length > ARENA_R - 0.5 or any((q - e).length < SAFE_R + 0.6 for e in ends):
            continue
        spike(bl, "m_glow", (x, y, 0.0), (x, y, 2.6), 0.18, 4)
        n += 1
    blades = new_ob("Q_Blades", mesh_from_acc("Q_Blades", bl))
    key(blades, hit - 6, loc=(0, 0, 14))
    key(blades, hit, loc=(0, 0, 0))
    vis(blades, [(hit - 6, hit + 12)])
    CLIPS["MoonveilDrift"] = (f0, f1, "Skill 4: Moonveil Drift (safe circles DRIFT)")
    label("MoonveilDrift", f"MOONVEIL DRIFT  -  whole arena except safe circles r9 that DRIFT - walk with them  (warn {W_DRIFT}s)", f0, f1)


def death(p, pl, f0):
    f1 = f0 + 60
    rest_pose(p, f0)
    key(pl, f0, loc=(0, -11, 0))
    key(p["root"], f0 + 30, loc=(0, 0, -0.6), rot=(0.0, 0.25, 0.1))
    key(p["root"], f1, loc=(0, 0, -1.2), rot=(0.0, 1.25, 0.15))
    for s, sx in (("L", -1), ("R", 1)):
        key(p["arm" + s], f1, rot=(1.1, 0, sx * -0.3))
        key(p["wing" + s], f1, rot=(0.6, sx * -0.4, 0))
    CLIPS["Death"] = (f0, f1, "Death")
    label("Death", "DEATH", f0, f1)


# ---------------------------------------------------------------- scene + panel
def build():
    global RED, FILL, HIT, EDGE
    scn = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    bpy.context.window.scene = scn
    for ob in list(scn.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    scn.render.fps = FPS
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    RED = flat_mat("Q_Red", (0.95, 0.12, 0.1), 0.38, 0.6)
    FILL = flat_mat("Q_RedFill", (0.75, 0.05, 0.04), 0.5, 0.4)
    HIT = flat_mat("Q_Hit", (1.0, 0.96, 0.9), 0.75, 2.5)
    EDGE = flat_mat("Q_Edge", (1.0, 0.35, 0.3), 1.0, 1.5)
    prefs = bpy.context.preferences.edit
    old_interp = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        build_arena()
        parts = build_boss()
        pl = build_player()
        f = 1
        for fn in (idle, twin_scythe, gale_pursuit, lotus_pounce, mirage_grid, moonveil_drift, death):
            fn(parts, pl, f)
            f = max(c[1] for c in CLIPS.values()) + 20
    finally:
        prefs.keyframe_new_interpolation_type = old_interp
    w = bpy.data.worlds.get("B2C_World") or bpy.data.worlds.new("B2C_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.42, 0.56, 0.6, 1.0)
    scn.world = w
    for name, energy, colour, rot in (("key", 4.0, (1.0, 0.97, 0.9), (52, 0, -38)), ("rim", 3.6, (0.55, 1.0, 0.9), (68, 0, 145)),
                                      ("fill", 2.0, (0.8, 0.8, 1.0), (70, 0, 40))):
        sun = bpy.data.objects.new("Q_" + name, bpy.data.lights.new("Q_" + name, "SUN"))
        sun.data.energy, sun.data.color = energy, colour
        sun.rotation_euler = tuple(math.radians(a) for a in rot)
        sun.data.use_shadow = (name == "key")
        sun.data.angle = math.radians(3)
        scn.collection.objects.link(sun)
    for cn, target, off, lens in (("Q_CamWide", V((0, -2, 0)), V((0, -36, 30)), 30), ("Q_CamClose", V((0, -2, 3.5)), V((11, -17, 7)), 40),
                                  ("Q_CamTop", V((0, -1, 0)), V((0, -0.01, 62)), 33)):
        cam = bpy.data.objects.new(cn, bpy.data.cameras.new(cn))
        scn.collection.objects.link(cam)
        aim(cam, target, off, lens)
    scn.camera = bpy.data.objects["Q_CamWide"]
    scn.frame_start, scn.frame_end = CLIPS["Idle"][0], CLIPS["Idle"][1]
    return scn


ORDER = ["Idle", "TwinScythe", "GalePursuit", "LotusPounce", "MirageGrid", "MoonveilDrift", "Death"]


class MANTIS_OT_play(bpy.types.Operator):
    bl_idname = "mantis.play"
    bl_label = "Play mantis move"
    clip: bpy.props.StringProperty(default="Idle")

    def execute(self, context):
        sc = bpy.data.scenes[SCENE]
        context.window.scene = sc
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        a, b, _ = CLIPS[self.clip]
        sc.frame_start, sc.frame_end = a, b
        sc.frame_set(a)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class MANTIS_OT_cam(bpy.types.Operator):
    bl_idname = "mantis.cam"
    bl_label = "Mantis camera"
    cam: bpy.props.StringProperty(default="Q_CamWide")

    def execute(self, context):
        bpy.data.scenes[SCENE].camera = bpy.data.objects[self.cam]
        return {"FINISHED"}


class MANTIS_OT_labels(bpy.types.Operator):
    bl_idname = "mantis.labels"
    bl_label = "Toggle labels"

    def execute(self, context):
        for ob in bpy.data.scenes[SCENE].objects:
            if ob.name.startswith("Label_"):
                ob.hide_set(not ob.hide_get())
        return {"FINISHED"}


class MANTIS_PT_panel(bpy.types.Panel):
    bl_label = "Mist Wing Queen: moves"
    bl_idname = "MANTIS_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Mantis"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.35
        for k in ORDER:
            if k in CLIPS:
                col.operator("mantis.play", text=CLIPS[k][2], icon="PLAY").clip = k
        self.layout.label(text="Space = pause / play")
        self.layout.label(text="Red = warning, dark fill = time left, white = hit")
        self.layout.separator()
        self.layout.label(text="Camera")
        c2 = self.layout.column(align=True)
        for label_, cn in (("Wide (arena)", "Q_CamWide"), ("Close", "Q_CamClose"), ("Top view", "Q_CamTop")):
            c2.operator("mantis.cam", text=label_).cam = cn
        self.layout.operator("mantis.labels", text="Show / hide labels", icon="HIDE_OFF")


def register_panel():
    for n in ("MANTIS_PT_panel", "MANTIS_OT_play", "MANTIS_OT_cam", "MANTIS_OT_labels"):
        old = getattr(bpy.types, n, None)
        if old:
            bpy.utils.unregister_class(old)
    for cls in (MANTIS_OT_play, MANTIS_OT_cam, MANTIS_OT_labels, MANTIS_PT_panel):
        bpy.utils.register_class(cls)
    sc = bpy.data.scenes[SCENE]
    for area in bpy.context.window.screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.shading.type = "MATERIAL"
            sp.region_3d.view_perspective = "CAMERA"
            sp.show_region_ui = True
            for r in area.regions:
                r.tag_redraw()
    sc.frame_set(CLIPS["Idle"][0])


if not globals().get("B2MM_HELPERS_ONLY"):
    build()
    register_panel()
    print("mantis moves ready: N > Mantis;", {k: v[:2] for k, v in CLIPS.items()})
