"""SWORD & SHIELD rework - 3 LOOK concepts (holy gold-white), each shown on Radiant Smite + Bastion Slam. Preview only.
  A giant sword + shield (the weapon itself, magnified)   B fortress of light (pillar + ramparts)   C the sun (halo, rays, wings)
  exec(open(r"<repo>/Assets/Blender/scripts/sws_rework_concepts.py", encoding="utf-8").read())
Scene "Idle_SwsRework", side panel "SwsRework" (N): one Play button per concept + 1/3 slow + 2 cameras.
"""
import bpy, bmesh, math, os, io, contextlib, random, tempfile
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

src = open(os.path.join(SCR, "sws_skills.py"), encoding="utf-8").read()
src = src.replace("SW_SPEC, SW_SEQ, SW_MOVES = run()", "").replace('"SwsCombo", "SwsSkills"', '"SwsCombo", "SwsRework"')
G = {"__name__": "swsrw"}
BLOCK = 3.6
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
    G["COMBO"] = ["SwsSmite", "SwsBastion"] * 3
    G["INTERVAL"] = 1.8
    G["OUT_DIR"] = os.path.join(tempfile.gettempdir(), "sws_rework_preview")  # never overwrite the game's move file
    _orig_world = G["idle_world_at"]
    T = G["T"]

    def lift_at(t):  # Bastion Slam's jump lives in game code: fake it here
        u = (t % BLOCK) - 1.8
        if u < 0.3 or u > 0.8:
            return 0.0
        return 3.5 * math.sin(math.pi * (u - 0.3) / 0.5) ** 0.8

    def lifted(spec, seq, t):
        L = lift_at(t)
        return {k: T(0, L, 0) @ m for k, m in _orig_world(spec, seq, t).items()}

    G["idle_world_at"] = lifted
    spec, seq, moves = G["run"]()

scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, FPS, GY = G["PB"], G["to_bl"], G["FPS"], G["GROUND_Y"]
for o in list(coll.objects):
    if o.name.endswith("Ground") or o.name.endswith("Camera"):
        bpy.data.objects.remove(o, do_unlink=True)

helpers = open(os.path.join(SCR, "spear_rework_concepts.py"), encoding="utf-8").read()
helpers = helpers[helpers.index("def mat(name"):helpers.index("def spear_now(")]
exec(helpers)
DEEP = mat("SWR_Deep", (0.13, 0.06, 0.004), 1.0)
GREEN = mat("SWR_Gold", (0.85, 0.40, 0.02), 1.2)
MINT = mat("SWR_Pale", (1.0, 0.72, 0.20), 1.7)
WHITE = mat("SWR_White", (1.0, 0.94, 0.72), 2.8)
GOLD, PALE = GREEN, MINT

UP = V((0, 1, 0))
TARGET = 6.0
HITP = V((0.0, GY + 3.0, -TARGET))
FEET = V((0.0, GY + 0.12, 0.0))


def yaw(a):
    return Matrix.Rotation(a, 4, "Y")


def world(t):
    return lifted(spec, seq, t)


def flat_shape(pts, m, th):
    bm = bmesh.new()
    prism(bm, [(x, y, 0) for x, y in pts], th)
    return obj(bm, m)


# ------------------------------------------------------------------ shapes
def great_sword():  # grip at y 0, blade up to y 10, plate in the XY plane
    parts = [
        flat_shape([(-0.75, 1.1), (0.75, 1.1), (0.62, 8.4), (0, 10.2), (-0.62, 8.4)], GOLD, 0.18),
        flat_shape([(-0.2, 1.3), (0.2, 1.3), (0.14, 8.2), (0, 9.3), (-0.14, 8.2)], WHITE, 0.3),
        flat_shape([(-2.1, 1.3), (-1.4, 0.8), (0, 0.6), (1.4, 0.8), (2.1, 1.3), (1.3, 1.25), (0, 1.15), (-1.3, 1.25)], PALE, 0.4),
        flat_shape([(-0.2, -0.9), (0.2, -0.9), (0.2, 0.6), (-0.2, 0.6)], DEEP, 0.36),
        flat_shape([(0, -1.6), (0.42, -1.1), (0, -0.7), (-0.42, -1.1)], PALE, 0.4),
    ]
    return parts


SHIELD_OUT = [(0, -4.2), (2.3, -2.2), (3.0, 0.4), (3.0, 3.0), (1.5, 2.6), (0, 3.6), (-1.5, 2.6), (-3.0, 3.0), (-3.0, 0.4), (-2.3, -2.2)]


def great_shield():  # centre at 0, face in the XY plane
    rim = bmesh.new()
    for i in range(len(SHIELD_OUT)):
        a, b = V((*SHIELD_OUT[i], 0)), V((*SHIELD_OUT[(i + 1) % len(SHIELD_OUT)], 0))
        prism(rim, [a, b, b * 0.86, a * 0.86], 0.35)
    return [
        flat_shape([(x * 0.86, y * 0.86) for x, y in SHIELD_OUT], DEEP, 0.12),
        obj(rim, GOLD),
        flat_shape([(-0.35, -2.9), (0.35, -2.9), (0.35, 2.4), (-0.35, 2.4)], PALE, 0.42),
        flat_shape([(-2.2, 0.5), (2.2, 0.5), (2.2, 1.2), (-2.2, 1.2)], PALE, 0.42),
        flat_shape([(0, 0.0), (0.8, 0.85), (0, 1.7), (-0.8, 0.85)], WHITE, 0.6),
    ]


def rampart():  # a crenellated wall panel, base at y 0, 3.4 wide
    return [
        flat_shape([(-1.7, 0), (1.7, 0), (1.7, 4.2), (1.0, 4.2), (1.0, 3.6), (0.35, 3.6), (0.35, 4.2), (-0.35, 4.2),
                    (-0.35, 3.6), (-1.0, 3.6), (-1.0, 4.2), (-1.7, 4.2)], DEEP, 0.2),
        flat_shape([(-1.7, 0), (1.7, 0), (1.7, 0.35), (-1.7, 0.35)], GOLD, 0.36),
        flat_shape([(-1.7, 3.05), (1.7, 3.05), (1.7, 3.35), (-1.7, 3.35)], PALE, 0.36),
        flat_shape([(-0.18, 0.8), (0.18, 0.8), (0.18, 2.7), (-0.18, 2.7)], WHITE, 0.34),
        flat_shape([(-0.75, 1.9), (0.75, 1.9), (0.75, 2.2), (-0.75, 2.2)], WHITE, 0.34),
    ]


def feather(m):
    return flat_shape([(0, 0), (0.38, 0.9), (0.28, 3.2), (0, 4.4), (-0.18, 2.6)], m, 0.07)


def cross_floor():
    return [flat_shape([(-0.45, -2.2), (0.45, -2.2), (0.2, 5.5), (-0.2, 5.5)], PALE, 0.05),
            flat_shape([(-3.0, 1.0), (3.0, 1.0), (3.0, 1.55), (-3.0, 1.55)], WHITE, 0.05)]


def group(parts, M, s, sy=None, sz=None):
    for p in parts:
        put(p, M, s, sy, sz)


def sparks(n, m=None):
    return [(diamond(0.12, 0.45, 0.07, m or (WHITE if i % 3 == 0 else PALE)), rng.random() * math.tau, rng.uniform(2, 8), rng.uniform(2, 8)) for i in range(n)]


def spray(sp, t, t0, p):
    for o, a, r, h in sp:
        u = (t - t0) / 0.6
        s = 1 - ramp(u, 0.6, 1.0) if 0 <= u <= 1 else 0.0
        d = V((math.cos(a), 0, math.sin(a)))
        pos = p + d * r * 0.6 * sm(u) + UP * (h * 0.8 * u - 5.0 * u * u)
        put(o, along(pos, d + UP * 0.8), s)


FLOORM = Matrix.Rotation(-math.pi / 2, 4, "X")  # XY shape laid on the ground, +y = forward
S1, S2 = 0.5, 1.8 + 0.8  # strike times inside a block (Smite, Bastion)


# ------------------------------------------------------------------ A: the weapon itself, magnified
def concept_a(base):
    sword, shield = great_sword(), great_shield()
    hit, boom = Hit(1.5), Hit(2.0)
    cross = cross_floor()
    rings = [ring(0.1, PALE), ring(0.06, WHITE)]
    wave = [ring(0.12, GOLD), ring(0.08, PALE)]
    slabs = [(blade(rng.uniform(2.6, 4.2), 1.1, GOLD if i % 2 else PALE), i / 12 * math.tau) for i in range(12)]
    sp1, sp2 = sparks(24), sparks(30)

    def step(t):
        W = world(base + t)
        s = ramp(t, 0.08, 0.34) * (1 - ramp(t, 1.0, 1.25))
        grow = 1 + 0.18 * math.exp(-((t - S1) / 0.08) ** 2)
        # the great sword copies the chop: cocked back over the head, then down onto the target
        ang = math.radians(-35 * ramp(t, 0.1, 0.38) + 145 * ramp(t, S1 - 0.1, S1) ** 1.0)
        d = V((0, math.cos(ang), -math.sin(ang)))
        pivot = V((1.6, GY + 4.6, 0.4))
        M = along(pivot, d, math.pi / 2)
        group(sword, M, s * grow)
        hit.play(t, S1, V((0, GY + 1.2, -TARGET)), UP)
        cs = ramp(t, S1, S1 + 0.1) * (1 - ramp(t, 1.15, 1.45))
        group(cross, Matrix.Translation(V((0, GY + 0.15, -TARGET + 1.5))) @ FLOORM, cs)
        r = (1 + 4.5 * ramp(t, S1, S1 + 0.3)) * window(t, S1, S1 + 0.45, 0.02, 0.2)
        put(rings[0], at(V((0, GY + 0.2, -TARGET))), r, 1, r)
        put(rings[1], at(V((0, GY + 0.25, -TARGET))), r * 0.7, 1, r * 0.7)
        spray(sp1, t, S1, V((0, GY + 1, -TARGET)))
        # Bastion: the shield swells over the head, then is stamped into the ground in front
        s2 = ramp(t, 1.95, 2.2) * (1 - ramp(t, 3.25, 3.55))
        hand = (W["MountL"] @ T(0, 0, -0.4))
        planted = Matrix.Translation(V((0, GY + 3.6, -3.4))) @ Matrix.Rotation(-0.08, 4, "X")
        k = ramp(t, S2 - 0.1, S2)
        pos = hand.translation.lerp(planted.translation, k)
        rot = hand.to_quaternion().slerp(planted.to_quaternion(), k)
        M = Matrix.LocRotScale(pos, rot, None) @ yaw(0.7 * ramp(t, 2.1, 2.3))
        group(shield, M, s2 * (0.55 + 0.45 * ramp(t, 2.1, S2)))
        boom.play(t, S2, V((0, GY + 0.8, -3.4)), UP)
        for i, o in enumerate(wave):
            r = (1.5 + (9.5 - 2 * i) * ramp(t, S2 + 0.04 * i, S2 + 0.35)) * (1 - ramp(t, 3.1, 3.5)) if t >= S2 else 0.0
            put(o, at(FEET + V((0, 0.06 * i, 0))), r, 1, r)
        for o, a in slabs:
            q = ramp(t, S2 + 0.03, S2 + 0.16) * (1 - ramp(t, 3.0, 3.45))
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, along(FEET + out * 6.0, V((out.x * 0.35, 1, out.z * 0.35))), q)
        spray(sp2, t, S2, V((0, GY + 0.8, -3.4)))

    return step


# ------------------------------------------------------------------ B: fortress of light
def concept_b(base):
    pillar = [rod(0.95, GOLD, 4), rod(0.55, PALE, 4), rod(0.25, WHITE, 4)]
    halos = [ring(0.14, PALE), ring(0.1, WHITE), ring(0.14, GOLD)]
    seal = [ring(0.08, PALE), ring(0.05, WHITE), ring(0.1, GOLD)]
    hit, boom = Hit(1.2), Hit(1.6)
    cross = cross_floor()
    walls = [rampart() for _ in range(8)]
    towers = [(rod(0.45, GOLD, 4), rod(0.2, WHITE, 4), i / 8 * math.tau + math.pi / 8) for i in range(8)]
    dome = [ring(0.04, PALE), ring(0.04, PALE)]
    sp1, sp2 = sparks(20), sparks(26)

    def step(t):
        # Smite: a square pillar of light drops with the sword
        drop = ramp(t, S1 - 0.14, S1)
        v = window(t, S1 - 0.16, 1.3, 0.04, 0.3)
        thin = 1 - 0.8 * ramp(t, 0.8, 1.3)
        for i, o in enumerate(pillar):
            put(o, at(V((0, GY + 18 * (1 - drop), -TARGET))) @ yaw(t * (3 - i * 2.2)), v * thin * (1 + 0.05 * i), 18 * v, v * thin * (1 + 0.05 * i))
        for i, o in enumerate(halos):
            born = 0.2 + i * 0.1
            k = ramp(t, born, S1 + 0.1)
            r = (2.6 - 0.3 * i) * window(t, born, 1.2, 0.08, 0.3)
            put(o, at(V((0, GY + 9.0 - (6.5 - i * 2.4) * k, -TARGET))) @ yaw(t * (4 if i % 2 else -4)), r, 1, r)
        hit.play(t, S1, HITP, UP)
        group(cross, Matrix.Translation(V((0, GY + 0.15, -TARGET - 1.0))) @ FLOORM, ramp(t, S1, S1 + 0.1) * (1 - ramp(t, 1.15, 1.45)) * 0.8)
        spray(sp1, t, S1, V((0, GY + 1, -TARGET)))
        # Bastion: ramparts rise all round on the landing
        for i, o in enumerate(seal):
            r = (7.6 - i * 1.5) * window(t, 2.0 + 0.1 * i, 3.55, 0.2, 0.3)
            put(o, at(FEET + V((0, 0.05 * i, 0))) @ yaw(t * (0.8 if i % 2 else -0.8)), r, 1, r)
        for i, w in enumerate(walls):
            a = i / 8 * math.tau
            rise = ramp(t, S2 + 0.015 * i, S2 + 0.16 + 0.015 * i)
            down = ramp(t, 3.15, 3.5)
            out = V((math.sin(a), 0, math.cos(a)))
            M = Matrix.Translation(FEET + out * 7.4 + V((0, -4.4 * (1 - rise) - 4.4 * down, 0))) @ yaw(a)
            group(w, M, 1.0 if rise > 0.02 and down < 0.98 else 0.0)
        for o1, o2, a in towers:
            q = ramp(t, S2 + 0.06, S2 + 0.2) * (1 - ramp(t, 3.15, 3.5))
            p = FEET + V((math.sin(a) * 7.4, 0, math.cos(a) * 7.4))
            put(o1, at(p) @ yaw(math.pi / 4), q, 6.0 * q, q)
            put(o2, at(p + V((0, 6.0 * q, 0))), q, 1.2 * q, q)
        for i, o in enumerate(dome):
            q = window(t, S2 + 0.1, 3.4, 0.15, 0.3)
            M = at(V((0, GY + 0.2, 0))) @ yaw(i * math.pi / 2 + t * 0.7) @ Matrix.Rotation(math.pi / 2, 4, "X")
            put(o, M, 7.4 * q, 1, 7.4 * q)
        boom.play(t, S2, V((0, GY + 1.0, -2.0)), UP)
        spray(sp2, t, S2, V((0, GY + 0.8, -2.0)))

    return step


# ------------------------------------------------------------------ C: the sun - halo, rays, wings of light
def concept_c(base):
    disc = [ring(0.12, PALE, False), ring(0.07, WHITE), ring(0.2, GOLD)]
    rays = [(blade(1.0, 1.0, PALE if i % 2 else WHITE, 0.05), i / 16 * math.tau, 2.6 if i % 2 else 1.6) for i in range(16)]
    arc_ = [flat_shape([(math.cos(a) * 4.2, math.sin(a) * 4.2) for a in [0.35 + i * 0.2 for i in range(13)]]
                       + [(math.cos(a) * 3.0, math.sin(a) * 3.0 - 0.5) for a in [2.75 - i * 0.2 for i in range(13)]], m, th)
            for m, th in ((GOLD, 0.1), (WHITE, 0.04))]
    fan = [(blade(rng.uniform(5.0, 8.0), 0.7, PALE if i % 2 else GOLD, 0.06), -0.7 + 1.4 * i / 8) for i in range(9)]
    hit, boom = Hit(1.5), Hit(2.0)
    wings = [(feather(WHITE if i % 3 == 0 else PALE if i % 3 == 1 else GOLD), side, i) for side in (-1, 1) for i in range(7)]
    burst_floor = [(blade(1.0, 1.0, GOLD if i % 2 else PALE, 0.06), i / 20 * math.tau, 10.0 if i % 2 else 7.0) for i in range(20)]
    wave = [ring(0.1, PALE), ring(0.06, WHITE)]
    sp1, sp2 = sparks(26), sparks(34)

    def step(t):
        # Smite: a sun forms behind the raised sword, the chop throws its light forward
        v = window(t, 0.08, 0.85, 0.2, 0.25)
        centre = V((0, GY + 6.2, 1.4))
        face = Matrix.Translation(centre) @ yaw(0.75) @ Matrix.Rotation(math.pi / 2, 4, "X")
        for i, o in enumerate(disc):
            r = (2.2 - i * 0.5) * v
            put(o, face @ yaw(t * (2 if i % 2 else -2)), r, 1, r)
        for o, a, length in rays:
            a2 = a + t * 1.3
            d = yaw(0.75) @ V((math.cos(a2), math.sin(a2), 0))
            put(o, along(centre + d * 2.5 * v, d), v * 0.7, length * v * (1 + 0.5 * math.exp(-((t - S1) / 0.08) ** 2)), v * 0.7)
        k = ramp(t, S1 - 0.04, S1 + 0.16)
        av = window(t, S1 - 0.04, S1 + 0.3, 0.03, 0.14)
        for o in arc_:
            M = Matrix.Translation(V((0, GY + 2.8, -1.0 - 6.0 * k))) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Rotation(0.0, 4, "Z")
            put(o, M, av * (0.5 + 0.6 * k))
        for o, a in fan:
            q = ramp(t, S1, S1 + 0.12) * (1 - ramp(t, 0.9, 1.3))
            d = V((math.sin(a), 0.06, -math.cos(a)))
            put(o, along(V((0, GY + 0.2, -2.0)), d), q)
        hit.play(t, S1, HITP, V((0, 0, -1)))
        spray(sp1, t, S1, HITP)
        # Bastion: wings of light open in the leap, the landing is a sunburst
        W = world(base + t)
        torso = W["UpperTorso"].translation
        wv = ramp(t, 2.05, 2.3) * (1 - ramp(t, 3.0, 3.35))
        folded = ramp(t, S2 - 0.1, S2 + 0.05)
        for o, side, i in wings:
            ang = side * (0.45 + i * 0.27 + 0.55 * folded * (i / 7))
            M = Matrix.Translation(torso + V((0, 0.2, 0.9))) @ yaw(0.7) @ Matrix.Translation((side * 0.5, 0, 0)) @ Matrix.Rotation(-ang, 4, "Z")
            if side < 0:
                M = M @ yaw(math.pi)
            put(o, M, wv * (1.35 - i * 0.09))
        for o, a, length in burst_floor:
            q = ramp(t, S2, S2 + 0.16) * (1 - ramp(t, 3.1, 3.5))
            d = V((math.cos(a), 0, math.sin(a)))
            put(o, along(FEET + d * 1.6, d), q * 0.9, length * q, q * 0.9)
        for i, o in enumerate(wave):
            r = (1.5 + (9.5 - 2.5 * i) * ramp(t, S2, S2 + 0.35)) * window(t, S2, 3.4, 0.02, 0.4)
            put(o, at(FEET + V((0, 0.1 + 0.05 * i, 0))), r, 1, r)
        boom.play(t, S2, V((0, GY + 1.2, 0)), UP)
        spray(sp2, t, S2, V((0, GY + 0.8, 0)))

    return step


CONCEPTS = [("A  Giant sword + shield", concept_a), ("B  Fortress of light", concept_b), ("C  Sun and wings", concept_c)]
SPANS = []
for i, (label, make) in enumerate(CONCEPTS):
    a, b = int(round(i * BLOCK * FPS)), int(round((i + 1) * BLOCK * FPS))
    SPANS.append((a, b - 1))
    C.start = a
    before = set(o.name for o in coll.objects)
    step = make(i * BLOCK)
    for f in range(a, b):
        C.frame = f
        step((f - a) / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b)
            o.keyframe_insert("hide_render", frame=b)
scn.timeline_markers.clear()
for i, (label, _) in enumerate(CONCEPTS):
    scn.timeline_markers.new(label, frame=SPANS[i][0])

# floor + target dummy + cameras
me = bpy.data.meshes.new("SWR_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-20, 0, 14), (20, 0, 14), (20, 0, -28), (-20, 0, -28))], [], [(0, 1, 2, 3)])
me.materials.append(mat("SWR_Ground", (0.05, 0.05, 0.065), 1.0))
floor_ob = bpy.data.objects.new("SWR_Floor", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))
bm = bmesh.new()
prism(bm, [(-1, -2.5, 0), (1, -2.5, 0), (1, 2.5, 0), (-1, 2.5, 0)], 1.2)
dum = obj(bm, mat("SWR_Straw", (0.30, 0.22, 0.08), 1.0))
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


mid = p0 + fwd * 3.0
CAMS = (camera("SWR_Side", mid + side * 31 + up * 12, mid + up * 4.4, 40),
        camera("SWR_Game", p0 - fwd * 19 + side * 22 + up * 16, p0 + fwd * 3.5 + up * 3.6, 40))
scn.camera = CAMS[1]
scn.sync_mode = "FRAME_DROP"


class SWR_OT_play(bpy.types.Operator):
    bl_idname = "swsrw.play"
    bl_label = "Play"
    idx: bpy.props.IntProperty(default=0)
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_SwsRework"]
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


class SWR_PT_panel(bpy.types.Panel):
    bl_label = "Sword + shield looks"
    bl_idname = "SWR_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "SwsRework"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.4
        for i, (label, _) in enumerate(CONCEPTS):
            row = col.row(align=True)
            op = row.operator("swsrw.play", text=label, icon="PLAY")
            op.idx, op.slow, op.cam = i, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("swsrw.play", text="1/3")
            op.idx, op.slow, op.cam = i, True, ""
        col.separator()
        op = col.operator("swsrw.play", text="Play all", icon="PLAY")
        op.idx, op.slow, op.cam = -1, False, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "SWR_Side"), ("Game view", "SWR_Game")):
            op = row.operator("swsrw.play", text=text, icon="CAMERA_DATA")
            op.idx, op.slow, op.cam = 0, False, cam
        self.layout.label(text="Space = pause")


for cls in (SWR_OT_play, SWR_PT_panel):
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
        sp.shading.background_color = (0.03, 0.028, 0.04)
        sp.overlay.show_overlays = False
        sp.region_3d.view_perspective = "CAMERA"
        sp.region_3d.view_camera_zoom = 28
        sp.region_3d.view_camera_offset = (0.0, 0.0)
        sp.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "SwsRework"
                except (AttributeError, TypeError):
                    pass
        area.tag_redraw()
scn.frame_start, scn.frame_end = SPANS[0]
scn.frame_set(0)
print("[SWS REWORK] objects", len(coll.objects), "| warnings", G["warnings"] or "none", "| spans", SPANS)
