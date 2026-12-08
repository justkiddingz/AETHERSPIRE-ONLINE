"""GREATSWORD theme concept 1 "BLOOD RAGE" (user 2026-12-08 "1 ลองดูหน่อย", instead of the fire). Preview only.
Crimson-black RAGE ENERGY, not liquid blood (no pools / gore - that would raise the game's Roblox maturity rating):
  slash  = a solid cut swept along the REAL blade path (black rim, blood body, crimson edge) with needles torn off it
  aura   = thin streaks welling up round the body, a coated blade, burning eyes
  slam   = a crown of dark spikes, crimson cracks, shards
  exec(open(r"<repo>/Assets/Blender/scripts/gs_blood_concept.py", encoding="utf-8").read())
Scene "Idle_GsBlood", side panel "Blood" (N): one Play button per move + 1/3 slow + 2 cameras.
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

src = open(os.path.join(SCR, "greatsword_skills_v2.py"), encoding="utf-8").read()
src = src[:src.rindex("GS_SPEC, GS_SEQ, GS_MOVES = run_gs()")]
G = {"__name__": "gsblood"}
BLOCKS = [("A  Slash combo", 3.8, (("GsBasic1", 0.0), ("GsBasic2", 1.1), ("GsBasic3", 2.2))),
          ("B  Rage aura", 3.2, (("GsBloodfireRage", 0.0),)),
          ("C  Leap Slam", 3.0, (("GsLeapSlam", 0.0),))]
STARTS = [sum(b[1] for b in BLOCKS[:i]) for i in range(len(BLOCKS))]
TOTAL = sum(b[1] for b in BLOCKS)
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
    T = G["T"]
    G["ORDER"] = [m for b in BLOCKS for m, _ in b[2]]
    G["BODY"] = {}
    moves = G["build_gs"]()
    IDLE0 = G["IDLE0"]
    keys = []

    def idle_key(t):
        keys.append({"t": round(t, 4), "ease": "linear", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE0.items()}})

    for i, (_, dur, uses) in enumerate(BLOCKS):
        for name, off in uses:
            first = True
            for k in moves[name]["Keys"]:
                kk = dict(k)
                kk["t"] = round(k["t"] + STARTS[i] + off, 4)
                if first and keys:
                    kk["ease"] = "linear"
                    if kk["t"] - keys[-1]["t"] < 1e-3:
                        keys.pop()
                first = False
                keys.append(kk)
        idle_key(STARTS[i] + dur - 0.02)
    seq = {"Strike": 0, "Keys": keys}
    LIFT = [(0.0, 0), (0.30, 0), (0.46, 2.3), (0.62, 3.6), (0.72, 3.4), (0.80, 0), (3.0, 0)]
    base_iwa = G["_orig_iwa"]

    def lifted(spec_, seq_, t):
        W = base_iwa(spec_, seq_, t)
        u = t - STARTS[2]
        if u >= 0:
            B = T(0, G["curve_v"](LIFT, u), 0)
            return {k: B @ v for k, v in W.items()}
        return W

    G["idle_world_at"] = lifted
    spec = G["IdleSpec"]("GsBlood", "Greatsword blood rage", TOTAL, 1, G["axe_pose"], holdR=G["HOLD_R"], meshesR=("Greatsword",),
                         camera=((-9.0, -11.5, 4.4), (0.0, -1.5, 2.2), 34))
    spec.ref_torso = None
    G["build_idle_preview"](spec, seq)

scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, FPS, GY = G["PB"], G["to_bl"], G["FPS"], G["GROUND_Y"]
for o in list(coll.objects):
    if o.name.endswith("Ground") or o.name.endswith("Camera"):
        bpy.data.objects.remove(o, do_unlink=True)

helpers = open(os.path.join(SCR, "spear_rework_concepts.py"), encoding="utf-8").read()
exec(helpers[helpers.index("def mat(name"):helpers.index("def spear_now(")])
BLACK = mat("GBL_Black", (0.012, 0.0, 0.004), 1.0)
DARK = mat("GBL_Dark", (0.13, 0.0, 0.008), 1.0)
BLOOD = mat("GBL_Blood", (0.50, 0.0, 0.012), 1.3)
CRIM = mat("GBL_Crimson", (1.0, 0.02, 0.035), 2.2)
HOT = mat("GBL_Hot", (1.0, 0.42, 0.36), 3.0)
DEEP, GREEN, MINT, WHITE = DARK, BLOOD, CRIM, HOT  # the shared Hit flash uses these names

UP = V((0, 1, 0))
TARGET = 4.6
FEET = V((0.0, GY + 0.12, 0.0))
HITP = V((0.0, GY + 3.0, -TARGET))
FLOORM = Matrix.Rotation(-math.pi / 2, 4, "X")


def yaw(a):
    return Matrix.Rotation(a, 4, "Y")


def world(t):
    with contextlib.redirect_stdout(io.StringIO()):
        return G["idle_world_at"](spec, seq, t)


def needle(w, m):  # a four-sided spike from y 0 to y 1, widest low down
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((0, 0, 0), (w, 0.22, 0), (0, 0.22, w), (-w, 0.22, 0), (0, 0.22, -w), (0, 1, 0))]
    for i in range(4):
        a, b = v[1 + i], v[1 + (i + 1) % 4]
        bm.faces.new([v[0], a, b])
        bm.faces.new([v[5], b, a])
    return obj(bm, m)


def stick(o, p, d, length, s=1.0, spin=0.0):  # a needle based at p pointing along d
    put(o, along(p, d, spin), s, length * s, s)


def cracks(n, length, m, width):
    paths = []
    for i in range(n):
        a = i / n * math.tau + rng.uniform(-0.2, 0.2)
        p, pts = V((0, 0, 0)), [V((0, 0, 0))]
        for _ in range(4):
            a2 = a + rng.uniform(-0.55, 0.55)
            p = p + V((math.cos(a2), math.sin(a2), 0)) * length / 4 * rng.uniform(0.75, 1.15)
            pts.append(p)
        paths.append(pts)
    bm = bmesh.new()
    for pts in paths:
        for j, (a, b) in enumerate(zip(pts, pts[1:])):
            d = (b - a).normalized()
            side = V((-d.y, d.x, 0))
            w0, w1 = width * (1 - j / 4), width * (1 - (j + 1) / 4) + 0.01
            prism(bm, [a + side * w0, b + side * w1, b - side * w1, a - side * w0], 0.05)
    return obj(bm, m)


# ------------------------------------------------------------------ the cut: swept along the real blade path
def blade_points(t):
    M = world(t)["MountR"]
    return (M @ T(0, 1.6, 0)).translation.copy(), (M @ T(0, 4.7, 0)).translation.copy()


def make_cut(strike, big=1.0):
    n = 14
    t0, t1 = strike - 0.11, strike + 0.07
    raw = [blade_points(t0 + (t1 - t0) * i / n) for i in range(n + 1)]
    layers = ((BLACK, 0.56, 0.20, 1.14), (BLOOD, 0.68, 0.28, 1.05), (CRIM, 0.87, 0.33, 1.02), (HOT, 0.96, 0.36, 1.0))
    segs = []
    for i in range(n):
        for m, inner_k, th, out_k in layers:
            quad = []
            for j in (i, i + 1):
                base, tip = raw[j]
                u = j / n
                taper = math.sin(math.pi * min(0.97, max(0.04, u * 0.9 + 0.06))) ** 0.6
                inner = tip + (base - tip) * ((1 - inner_k) * 1.15 * taper * big + 0.03)
                outer = base + (tip - base) * out_k * (1 + 0.10 * big * taper)
                if m in (BLACK, BLOOD) and j % 3 == 1:
                    outer = base + (outer - base) * 1.13  # torn edge
                quad.append((inner, outer))
            (i0, o0), (i1, o1) = quad
            normal = (o0 - i0).cross(i1 - i0)
            normal = normal.normalized() if normal.length > 1e-5 else V((0, 1, 0))
            half = normal * th * 0.5 * big
            mid = (i0 + o0 + i1 + o1) / 4
            bm = bmesh.new()
            ring_ = [bm.verts.new(p - mid) for p in (i0, i1, o1, o0)]
            top = bm.verts.new((o0 + o1) / 2 * 0.65 + (i0 + i1) / 2 * 0.35 + half - mid)
            bot = bm.verts.new((o0 + o1) / 2 * 0.65 + (i0 + i1) / 2 * 0.35 - half - mid)
            for a in range(4):
                b = (a + 1) % 4
                bm.faces.new([ring_[a], ring_[b], top])
                bm.faces.new([ring_[b], ring_[a], bot])
            segs.append((obj(bm, m), mid, t0 + (t1 - t0) * (i + 0.5) / n))
    torn = []
    for i in range(1, n, 2):
        base, tip = raw[i]
        prev = raw[i - 1][1]
        d = (tip - prev).normalized() * 1.0 + (tip - base).normalized() * 0.7
        torn.append((needle(0.09 * big, CRIM if i % 4 == 1 else BLACK), tip, d.normalized(), t0 + (t1 - t0) * i / n, rng.uniform(0.9, 2.2) * big))

    def step(t):
        for o, mid, born in segs:
            age = t - born
            s = (1 - ramp(age, 0.10, 0.30)) if age >= 0 else 0.0
            put(o, at(mid + V((0, 0.5 * max(0.0, age - 0.1), 0))), s)
        for o, p, d, born, length in torn:
            age = t - born
            s = window(t, born, born + 0.36, 0.03, 0.2)
            stick(o, p + d * (3.0 * max(0.0, age)), d, length, s)

    return step


def splash(strike, p, size):  # energy needles and shards thrown out of the thing that was hit
    spikes = []
    for i in range(14):
        a = i / 14 * math.tau
        d = V((math.cos(a), math.sin(a), rng.uniform(-0.5, 0.5))).normalized()
        spikes.append((needle(0.13 * size, (CRIM, BLACK, BLOOD)[i % 3]), d, rng.uniform(1.6, 3.4) * size))
    shards = [(diamond(0.10, 0.32, 0.07, (CRIM, BLOOD, HOT)[i % 3]), rng.random() * math.tau, rng.uniform(2, 6) * size, rng.uniform(2, 8))
              for i in range(int(16 * size))]
    hit = Hit(1.2 * size)

    def step(t):
        k = ramp(t, strike, strike + 0.1)
        s = window(t, strike, strike + 0.3, 0.02, 0.2)
        for o, d, length in spikes:
            stick(o, p + d * (0.2 + 1.6 * k * size), d, length * (0.35 + 0.65 * k), s)
        for o, a, r, h in shards:
            u = (t - strike) / 0.65
            q = 1 - ramp(u, 0.55, 1.0) if 0 <= u <= 1 else 0.0
            d = V((math.cos(a), 0, math.sin(a)))
            put(o, along(p + d * r * 0.7 * sm(u) + UP * (h * 0.7 * u - 5.0 * u * u), d + UP * (0.8 - 1.8 * u)), q)
        hit.play(t, strike, p, V((0, 0, -1)))

    return step


def concept_slash(base):
    steps = []
    for strike, big in ((base + 0.36, 0.85), (base + 1.1 + 0.34, 0.85), (base + 2.2 + 0.52, 1.15)):
        steps.append(make_cut(strike, big))
        steps.append(splash(strike, HITP + V((0, -0.2, 0)), big * 0.85))
    gash = cracks(9, 5.0, CRIM, 0.2)
    gash2 = cracks(9, 6.2, BLACK, 0.4)

    def step(t):
        for s in steps:
            s(t)
        S = base + 2.72
        q = window(t, S, base + 3.7, 0.05, 0.4)
        put(gash2, at(V((0, GY + 0.04, -TARGET + 0.6))) @ FLOORM, q * ramp(t, S, S + 0.1))
        put(gash, at(V((0, GY + 0.1, -TARGET + 0.6))) @ FLOORM, q * ramp(t, S, S + 0.14))

    return step


# ------------------------------------------------------------------ the aura
def concept_aura(base):
    strike = base + moves["GsBloodfireRage"]["Strike"]
    streaks = [(needle(rng.uniform(0.07, 0.15), (CRIM, BLACK, BLOOD, BLACK)[i % 4]), rng.random() * math.tau, rng.uniform(0.9, 1.9),
                rng.uniform(0.45, 0.8), rng.random(), rng.uniform(0.9, 2.1)) for i in range(34)]
    burstn = [(needle(0.2, CRIM if i % 2 else BLACK), i / 16 * math.tau) for i in range(16)]
    ground = cracks(10, 3.6, CRIM, 0.16)
    rings = [ring(0.12, BLOOD), ring(0.05, CRIM)]
    wave = [ring(0.16, BLACK, False), ring(0.07, CRIM, False)]
    coat = [needle(0.34, BLACK), needle(0.2, CRIM)]
    eyes = [needle(0.07, HOT), needle(0.07, HOT)]

    def step(t):
        on = window(t, base + 0.12, base + 3.1, 0.25, 0.35)
        power = 1 + 0.7 * window(t, strike, strike + 0.6, 0.06, 0.4)
        W = world(t)
        for o, a, r, period, phase, length in streaks:
            p = ((t - base) / period + phase) % 1
            ang = a + t * 1.3
            pos = V((math.cos(ang) * r * (1 - 0.25 * p), GY + 0.1 + 3.6 * p * power, math.sin(ang) * r * (1 - 0.25 * p)))
            lean = V((-math.sin(ang) * 0.18, 1, math.cos(ang) * 0.18))
            stick(o, pos, lean, length * power, on * math.sin(math.pi * p))
        M = W["MountR"]
        axis = (M.to_3x3() @ UP).normalized()
        root = (M @ T(0, 0.9, 0)).translation
        stick(coat[0], root - axis * 0.1, axis, 4.9, on, t * 5)
        stick(coat[1], root, axis, 4.4 + 0.35 * math.sin(t * 17), on, -t * 7)
        H = W["Head"]
        fwd = (H.to_3x3() @ V((0, 0, -1))).normalized()
        for i, o in enumerate(eyes):
            eye = (H @ T(0.24 if i else -0.24, 0.05, -0.64)).translation
            stick(o, eye, -fwd + UP * 0.5 + (H.to_3x3() @ V((0.6 if i else -0.6, 0, 0))), 0.9 + 0.2 * math.sin(t * 21 + i), on)
        put(ground, at(V((0, GY + 0.08, 0))) @ FLOORM, on * ramp(t, base + 0.15, strike))
        for i, o in enumerate(rings):
            r = (1.9 + 0.35 * i) * on
            put(o, at(FEET + V((0, 0.1 * i, 0))) @ yaw(t * (2.5 if i else -1.6)), r, 1, r)
        k = ramp(t, strike, strike + 0.18)
        for o, a in burstn:
            d = V((math.sin(a), 0.35, math.cos(a))).normalized()
            stick(o, V((0, GY + 0.3, 0)) + d * (1.2 + 3.6 * k), d, 2.4, window(t, strike, strike + 0.45, 0.03, 0.3))
        for i, o in enumerate(wave):
            r = (1 + (7.5 - 1.5 * i) * ramp(t, strike + 0.03 * i, strike + 0.35)) * window(t, strike, strike + 0.55, 0.02, 0.3)
            put(o, at(FEET + V((0, 0.3 + 0.1 * i, 0))), r, 1, r)

    return step


# ------------------------------------------------------------------ the slam
def concept_slam(base):
    S = base + 0.8
    crown = []
    for radius, count, h, lag in ((3.6, 9, 3.4, 0.0), (7.2, 15, 4.6, 0.09)):
        for i in range(count):
            a = i / count * math.tau + rng.uniform(-0.12, 0.12)
            tall = h * rng.uniform(0.7, 1.15)
            crown.append((needle(0.62, BLACK), needle(0.34, BLOOD), needle(0.15, CRIM), a, radius * rng.uniform(0.93, 1.07), tall, lag))
    big = cracks(12, 10.0, CRIM, 0.28)
    shade = cracks(12, 11.0, BLACK, 0.55)
    wave = [ring(0.16, BLACK, False), ring(0.08, CRIM, False)]
    fall = make_cut(S - 0.02, 0.9)
    boom = splash(S, V((0, GY + 0.9, -2.4)), 1.3)
    trail = [(needle(0.2, (CRIM, BLACK)[i % 2]), rng.uniform(-0.9, 0.9), rng.uniform(-0.6, 0.9), 0.3 + 0.036 * i) for i in range(12)]

    def step(t):
        fall(t)
        boom(t)
        for o, x, z, born in trail:  # streaks left hanging along the leap
            p = V((x, GY + G["curve_v"](LIFT, born) + 2.0, z))
            stick(o, p, V((0, -1, 0.15)), 2.2, window(t - base, born, born + 0.3, 0.03, 0.2))
        for outer_, body_, core, a, radius, tall, lag in crown:
            q = ramp(t, S + lag, S + lag + 0.1)
            s = 1 - ramp(t, base + 2.3, base + 2.8)
            d = V((math.sin(a) * 0.45, 1, math.cos(a) * 0.45)).normalized()
            p = V((math.sin(a) * radius, GY, math.cos(a) * radius))
            side = V((math.sin(a), 0, math.cos(a))) * 0.24
            stick(outer_, p, d, tall * q, s if q > 0.02 else 0.0, a)
            stick(body_, p - side, d, tall * 0.82 * q, s if q > 0.02 else 0.0, a)
            stick(core, p - side * 1.7, d, tall * 0.6 * q, s if q > 0.02 else 0.0, a)
        v = window(t, S, base + 2.9, 0.06, 0.4)
        put(shade, at(V((0, GY + 0.03, 0))) @ FLOORM, v * ramp(t, S, S + 0.12))
        put(big, at(V((0, GY + 0.1, 0))) @ FLOORM, v * ramp(t, S, S + 0.14))
        for i, o in enumerate(wave):
            r = (1.5 + (9.5 - 2.0 * i) * ramp(t, S + 0.04 * i, S + 0.32)) * window(t, S, S + 0.8, 0.02, 0.35)
            put(o, at(FEET + V((0, 0.3 + 0.1 * i, 0))), r, 1, r)

    return step


CONCEPTS = [(BLOCKS[0][0], concept_slash), (BLOCKS[1][0], concept_aura), (BLOCKS[2][0], concept_slam)]
SPANS = []
for i, (label, make) in enumerate(CONCEPTS):
    a, b = int(round(STARTS[i] * FPS)), int(round((STARTS[i] + BLOCKS[i][1]) * FPS))
    SPANS.append((a, b - 1))
    C.start = a
    before = set(o.name for o in coll.objects)
    step = make(STARTS[i])
    for f in range(a, b):
        C.frame = f
        step(f / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b)
            o.keyframe_insert("hide_render", frame=b)

# floor + target dummy + cameras
me = bpy.data.meshes.new("GBL_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-20, 0, 14), (20, 0, 14), (20, 0, -28), (-20, 0, -28))], [], [(0, 1, 2, 3)])
me.materials.append(mat("GBL_Ground", (0.16, 0.15, 0.19), 1.0))
floor_ob = bpy.data.objects.new("GBL_Floor", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))
bm = bmesh.new()
prism(bm, [(-1, -2.5, 0), (1, -2.5, 0), (1, 2.5, 0), (-1, 2.5, 0)], 1.2)
dum = obj(bm, mat("GBL_Straw", (0.45, 0.34, 0.12), 1.0))
dum.matrix_world = to_bl(Matrix.Translation((0, GY + 2.5, -TARGET)))

p0 = to_bl(T(0, GY, 0)).translation
fwd = (to_bl(T(0, GY, -TARGET)).translation - p0).normalized()
side = fwd.cross(V((0, 0, 1))).normalized()
up = V((0, 0, 1))


def camera(name, loc, look_, lens):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (look_ - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


mid_ = p0 + fwd * 2.5
CAMS = (camera("GBL_Side", mid_ + side * 27 + up * 11, mid_ + up * 3.6, 42),
        camera("GBL_Game", p0 - fwd * 19 + side * 17 + up * 15, p0 + fwd * 3.0 + up * 2.8, 42))
scn.camera = CAMS[1]
scn.sync_mode = "FRAME_DROP"


class GBL_OT_play(bpy.types.Operator):
    bl_idname = "gsblood.play"
    bl_label = "Play"
    idx: bpy.props.IntProperty(default=0)
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_GsBlood"]
        context.window.scene = s
        if self.cam:
            s.camera = bpy.data.objects[self.cam]
            return {"FINISHED"}
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        s.frame_start, s.frame_end = SPANS[self.idx] if self.idx >= 0 else (0, SPANS[-1][1])
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GBL_PT_panel(bpy.types.Panel):
    bl_label = "Blood rage"
    bl_idname = "GBL_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Blood"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.4
        for i, (label, _) in enumerate(CONCEPTS):
            row = col.row(align=True)
            op = row.operator("gsblood.play", text=label, icon="PLAY")
            op.idx, op.slow, op.cam = i, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("gsblood.play", text="1/3")
            op.idx, op.slow, op.cam = i, True, ""
        col.separator()
        op = col.operator("gsblood.play", text="Play all", icon="PLAY")
        op.idx, op.slow, op.cam = -1, False, ""
        row = col.row(align=True)
        for text, cam in (("Side view", "GBL_Side"), ("Game view", "GBL_Game")):
            op = row.operator("gsblood.play", text=text, icon="CAMERA_DATA")
            op.idx, op.slow, op.cam = 0, False, cam
        self.layout.label(text="Space = pause")


for cls in (GBL_OT_play, GBL_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.color_type = "MATERIAL"
        sp.shading.background_type = "VIEWPORT"
        sp.shading.background_color = (0.09, 0.085, 0.11)
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.region_3d.view_camera_zoom = 28
        sp.region_3d.view_camera_offset = (0.0, 0.0)
        sp.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "Blood"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = SPANS[0]
scn.frame_set(0)
print("[GS BLOOD] objects", len(coll.objects), "| warnings", G["warnings"] or "none", "| spans", SPANS, "| rage strike", moves["GsBloodfireRage"]["Strike"])
