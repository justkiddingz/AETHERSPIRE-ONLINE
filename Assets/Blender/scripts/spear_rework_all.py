"""SPEAR REWORK - all 11 skills + the new BASIC 3-hit, style C "the wind itself" (user 2026-12-08 "ทำเลย" + "อย่าลืมท่าตีธรรมดาด้วยนะ").
Every skill gets its OWN wind shape. Preview only (nothing goes to the game from here).
  exec(open(r"<repo>/Assets/Blender/scripts/spear_rework_all.py", encoding="utf-8").read())
Scene "SpearRework", side panel "SpearRework" (N): one Play button per move + 1/3 slow + play all + 2 cameras.
Also writes Assets/Blender/SpearMoves/spear_basic_moves.lua (new SpearThrust1..3, same strike times as before).
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

# ============================================================================================ character moves
src = open(os.path.join(SCR, "spear_skills.py"), encoding="utf-8").read()
src = src[:src.index("warn_all = {}")]
G = {"__name__": "spearall"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
SK, END, ST, MoveSpec, SPECS = G["SK"], G["END"], G["ST"], G["MoveSpec"], G["SPECS"]
EDGE, SIDE = G["EDGE"], G["SIDE_EDGE"]
RF_W, LF_W, RF_L, LF_L = G["RF_W"], G["LF_W"], G["RF_L"], G["LF_L"]
FWD = (-0.03, 0.04, -1.0)

# ---- BASIC 1: screwing thrust (blade rolls a half turn on the way in)
b1 = [ST,
      SK(0.11, "out", (0.07, -0.25, 0.18), (3, -36, 0), (1, -24, 0), (0.45, 0.3, -28, 0), (-0.34, -0.35, 0, 0.15), (0.85, -0.2, 0.85), (-0.16, 0.12, -1.0), EDGE, slide=1.4),
      SK(0.22, "in", (0, -0.42, -0.42), (-10, -40, 0), (-9, -22, 0), (0.45, 0.45, -32, 0), (-0.32, -1.0, 0, 0), (0.30, 0.02, -1.2), FWD, SIDE, slide=0.7),
      SK(0.32, "out", (0, -0.42, -0.42), (-10, -40, 0), (-9, -22, 0), (0.45, 0.45, -32, 0), (-0.32, -1.0, 0, 0), (0.28, 0.02, -1.25), FWD, SIDE, slide=0.7),
      END(0.55)]
# ---- BASIC 2: rising thrust, from the knee up to the face
b2 = [ST,
      SK(0.13, "out", (0.08, -0.85, 0.2), (6, -50, 0), (-8, -28, 0), (0.55, 0.45, -40, 0), (-0.42, -0.35, -8, 0), (0.80, -0.75, 0.45), (-0.2, -0.35, -1.0), EDGE, rpole=(1, -0.5, 0.6)),
      SK(0.20, "in", (0.02, -0.55, -0.15), (-4, -30, 0), (-4, -16, 0), (0.45, -0.1, -26, 0.12), (-0.4, -0.2, 0, 0), (0.55, -0.35, -0.35), (-0.1, 0.05, -1.0), EDGE, slide=1.1),
      SK(0.26, "in", (0, -0.18, -0.40), (-6, -8, 0), (2, 2, 0), (0.38, -0.7, -12, 0), (-0.42, 0.1, 10, 0), (0.18, 0.55, -1.0), (0.0, 0.42, -1.0), EDGE, slide=0.8),
      SK(0.37, "out", (0, -0.16, -0.40), (-5, -6, 0), (3, 3, 0), (0.38, -0.7, -12, 0), (-0.42, 0.1, 10, 0), (0.16, 0.62, -1.02), (0.0, 0.48, -1.0), EDGE, slide=0.8),
      END(0.60)]
# ---- BASIC 3: one twirl over the head, then the long lunge
_RT, _LT = (0.40, 0.1, -22, 0), (-0.40, -0.2, -5, 0)
b3 = [ST, SK(0.08, "out", (0.0, -0.1, 0.1), (4, -30, 0), (8, -18, 0), _RT, _LT, (0.2, 1.7, 0.1), (0.0, 0.4, -1.0), SIDE, slide=0.3)]
for i in range(1, 9):
    a = math.pi / 2 + i / 8 * math.tau
    b3.append(SK(0.08 + i * 0.025, "linear", (0.0, -0.1, 0.1), (4, -30, 0), (8, -18, 0), _RT, _LT, (0.2, 1.7, 0.1),
                 (math.cos(a), 0.4, -math.sin(a)), SIDE, slide=0.3))
b3 += [SK(0.33, "out", (0.1, -0.7, 0.4), (4, -46, 0), (4, -26, 0), (0.5, 0.55, -40, 0), (-0.4, -0.45, -5, 0), (0.95, -0.2, 0.95), (-0.2, 0.08, -1.0), EDGE, rpole=(1, -0.5, 0.6)),
       SK(0.42, "in", (0, -0.85, -0.65), (-16, -40, 0), (-11, -20, 0), RF_L, LF_L, (0.3, -0.2, -1.12), (-0.03, 0.03, -1.0)),
       SK(0.60, "out", (0, -0.85, -0.65), (-16, -40, 0), (-11, -20, 0), RF_L, LF_L, (0.3, -0.2, -1.16), (-0.03, 0.03, -1.0)),
       END(0.90)]
BASIC = [("SpearThrust1", 0.55, 0.22, b1), ("SpearThrust2", 0.60, 0.26, b2), ("SpearThrust3", 0.90, 0.42, b3)]
for name, end, strike, keys in BASIC:
    SPECS[name] = MoveSpec(name=name, scene="SpearSkills", end=end, strikes=(strike,), title="spear_rework_all.py - basic " + name, keys=keys)
    for i, k in enumerate(keys):
        G["fit_key"](name, i, k)

# preview only: Gale Wall's spin is held for a while (in game the code holds it 4 s)
_w = [ST, SPECS["SpearWall"].keys[1]]
for i in range(41):
    a = i * math.pi / 4
    _w.append(SK(0.35 + i * 0.05, "linear", (0.04, -0.7, 0.15), (2, -14, 0), (-2, -10, 0), (0.55, 0.5, -35, 0), (-0.5, -0.45, -4, 0),
                 (0.15, -0.05, -0.15), (math.sin(a) * 0.9, math.cos(a) * 0.9, -0.4), (0, 0, -1), slide=0.4))
_w.append(END(2.7))
SPECS["SpearWall"] = MoveSpec(name="SpearWall", scene="SpearSkills", end=2.7, strikes=(0.3,), title="wall preview", keys=_w)
for i, k in enumerate(_w):
    G["fit_key"]("SpearWall", i, k)

MOVES, WARN = {}, {}
for name, spec in SPECS.items():
    G["warnings"].clear()
    MOVES[name] = G["build_spear_move"](spec)
    if G["warnings"]:
        WARN[name] = list(G["warnings"])
OUT = os.path.join(REPO, "Assets", "Blender", "SpearMoves")
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "spear_basic_moves.lua"), "w", encoding="utf-8") as fh:
    for name, *_ in BASIC:
        fh.write(G["export_spear_move"](SPECS[name], MOVES[name]))

# ============================================================================================ timeline
FPS = G["FPS"]
SKILLS = [  # id, label, block seconds
    ("SpearLunge", "1 Gale Lunge", 1.6), ("SpearCyclone", "2 Cyclone Sweep", 2.3), ("SpearPin", "3 Pinning Thrust", 2.8),
    ("SpearGale", "4 Razor Gale", 2.2), ("SpearFlurry", "5 Rending Flurry", 2.5), ("SpearSkyfall", "6 Skyfall", 2.8),
    ("SpearKeen", "7 Keen Point", 3.0), ("SpearTailwind", "8 Tailwind", 3.0), ("SpearStorm", "9 Storm Avatar", 3.2),
    ("SpearVault", "10 Wind Vault", 1.8), ("SpearWall", "11 Gale Wall", 3.2), ("Basic", "Basic attack x3", 3.0)]
START, t0 = {}, 0.0
for sid, _, dur in SKILLS:
    START[sid] = (t0, dur)
    t0 += dur
BASIC_AT = [0.0, 0.75, 1.55]  # offsets inside the basic block
seq = []
for sid, _, dur in SKILLS:
    if sid == "Basic":
        for (name, *_), off in zip(BASIC, BASIC_AT):
            seq.append((SPECS[name], MOVES[name], START[sid][0] + off))
    else:
        seq.append((SPECS[sid], MOVES[sid], START[sid][0]))
G["build_spear_preview"]("SpearRework", seq, camera=((9.0, 2.0, 4.5), (0.0, -2.5, 2.0), 30), target_dist=7.0)

scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, T = G["PB"], G["to_bl"], G["T"]
GY, TIP = G["GROUND_Y"], G["SPEAR_TIP"]
for o in list(coll.objects):
    if "TipTrail" in o.name or o.name.endswith("Ground") or o.name.endswith("Camera"):
        bpy.data.objects.remove(o, do_unlink=True)

# ============================================================================================ effect kit (shared with the concepts)
helpers = open(os.path.join(SCR, "spear_rework_concepts.py"), encoding="utf-8").read()
helpers = helpers[helpers.index("def mat(name"):helpers.index("def spear_now(")]
exec(helpers)
RED = mat("SRW_Red", (0.75, 0.015, 0.04), 1.8)
TARGET = 7.0
HITP = V((0.0, GY + 3.2, -TARGET))
FLOOR = V((0.0, GY + 0.12, -TARGET))
FEET = V((0.0, GY + 0.12, 0.0))
FW = V((0, 0, -1))
UPV = V((0, 1, 0))


def yaw(a):
    return Matrix.Rotation(a, 4, "Y")


def spear_now(name, tm):
    spec = SPECS[name]
    W = G["spear_world_at"](MOVES[name], tm)
    sp = G["body_at"](spec, tm) @ W["Spear"]
    return sp.translation.copy(), sp.to_3x3().col[1].normalized()


def body_pos(name, tm):
    return G["body_at"](SPECS[name], tm).translation.copy()


def crescent(radius, width, m, span=2.2):  # blade of wind in the XY plane, bulging toward +Y
    bm = bmesh.new()
    n = 24
    rows = []
    for i in range(n + 1):
        u = i / n
        a = math.pi / 2 - span / 2 + span * u
        w = width * math.sin(math.pi * u) + 0.02
        d = V((math.cos(a), math.sin(a), 0))
        rows.append((bm.verts.new(d * radius), bm.verts.new(d * (radius - w))))
    for i in range(n):
        bm.faces.new([rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]])
    return obj(bm, m)


def disc_arm(r0, r1, sweep, width, m, phase, lift=0.0):  # flat spiral arm in the XZ plane
    bm = bmesh.new()
    n = 36
    prev = None
    for i in range(n + 1):
        u = i / n
        a = phase + u * sweep
        r = r0 + (r1 - r0) * u
        w = width * math.sin(math.pi * u) ** 0.7 + 0.03
        y = lift * u
        row = [bm.verts.new((math.cos(a) * (r + w), y, math.sin(a) * (r + w))), bm.verts.new((math.cos(a) * (r - w), y, math.sin(a) * (r - w)))]
        if prev:
            bm.faces.new([prev[0], row[0], row[1], prev[1]])
        prev = row
    return obj(bm, m)


def leaves(n, size=1.0):
    return [(diamond(0.11 * size, 0.32 * size, 0.04, MINT if i % 3 else GREEN), rng.random() * math.tau, rng.random(), rng.random()) for i in range(n)]


def orbit(list_, t, t0, t1, centre, r0, r1, height, speed=6.0):
    for o, a, ph, ph2 in list_:
        born = t0 + ph * max(0.01, (t1 - t0) - 0.5)
        u = (t - born) / 0.7
        s = (1 - ramp(u, 0.65, 1.0)) * ramp(u, 0.0, 0.15) if 0 <= u <= 1 else 0.0
        aa = a + (t - born) * speed
        r = r0 + (r1 - r0) * ph2
        put(o, at(centre + V((math.cos(aa) * r, height * (0.15 + 0.85 * ph2) * (0.4 + 0.6 * u if u > 0 else 0), math.sin(aa) * r))) @ Matrix.Rotation(aa * 2.5, 4, "X"), s)


# extra dummies for the area skills
def dummy(x, z):
    bm = bmesh.new()
    prism(bm, [(-1, -2.5, 0), (1, -2.5, 0), (1, 2.5, 0), (-1, 2.5, 0)], 1.2)
    o = obj(bm, mat("SRW_Straw", (0.33, 0.24, 0.07), 1.0))
    return o, V((x, GY + 2.5, z))


# ------------------------------------------------------------------------------------------ 1 Gale Lunge: a drill that carries you through
def fx_lunge():
    S = SPECS["SpearLunge"].strikes[0]
    drill = [helix(2.1, 0.05, 7.5, 1.7, 0.42, [MINT, GREEN, WHITE, DEEP][i], i * 1.57) for i in range(4)]
    tunnel = [ring(0.14, [MINT, WHITE, MINT, GREEN, MINT][i]) for i in range(5)]
    lines = [(rod(0.05, WHITE if i % 3 == 0 else MINT), rng.uniform(-2.0, 2.0), rng.uniform(-1.6, 2.2), rng.random()) for i in range(14)]
    hit, lv = Hit(1.3), leaves(18)

    def step(t):
        b = body_pos("SpearLunge", min(t, 0.7))
        through = 4.0 * ramp(t, S, S + 0.18)
        v = window(t, 0.04, S + 0.24, 0.05, 0.14)
        base = b + V((0, 0.3, 1.8 - through))
        for i, o in enumerate(drill):
            put(o, along(base, FW, t * 30 + i * 1.57), v, v, v)
        for i, o in enumerate(tunnel):
            born = 0.06 + i * 0.045
            r = (0.9 + 1.6 * ramp(t, born, born + 0.45)) * window(t, born, born + 0.55, 0.03, 0.3)
            put(o, along(V((0, GY + 3.0, 0.5 - i * 1.8)), FW), r, min(r, 1.0), r)
        for o, x, y, ph in lines:
            born = 0.04 + ph * 0.2
            k = ramp(t, born, born + 0.2)
            s = window(t, born, born + 0.28, 0.03, 0.1)
            put(o, along(V((x, GY + 3 + y, 3 - 10 * k)), FW), s, 2.5 * s, s)
        hit.play(t, S, HITP, FW)
        orbit(lv, t, S, S + 0.9, V((0, GY + 1, -TARGET)), 0.8, 3.0, 4.0)

    return step


# ------------------------------------------------------------------------------------------ 2 Cyclone Sweep: a wide flat disc of storm
def fx_cyclone():
    strikes = SPECS["SpearCyclone"].strikes
    arms = [disc_arm(1.6 + (i % 2) * 0.8, 10.5, 3.4, 0.75 if i % 2 == 0 else 0.35, [MINT, WHITE, GREEN, MINT, DEEP, GREEN][i], i * math.tau / 6, 0.8) for i in range(6)]
    rim = [ring(0.07, MINT), ring(0.04, WHITE)]
    head = [disc_arm(1.0, 4.2, 4.4, 0.4, [MINT, WHITE, GREEN][i], i * 2.09) for i in range(3)]
    others = [dummy(x, z) for x, z in ((6.5, 2.0), (-6.0, 4.0), (-5.5, -5.0))]
    hits = [[Hit(0.7) for _ in range(4)] for _ in strikes]
    lv = leaves(40)

    def step(t):
        pulse = sum(math.exp(-((t - s) / 0.07) ** 2) for s in strikes)
        grow = ramp(t, 0.45, strikes[0]) * (1 - ramp(t, 1.4, 1.75))
        for i, o in enumerate(arms):
            s = grow * (0.92 + 0.14 * pulse)
            put(o, at(V((0, GY + 2.2 + (i % 3) * 0.35, 0))) @ yaw(-t * 11 - i * 0.05), s, max(s, 0.0), s)
        for i, o in enumerate(head):
            s = window(t, 0.28, 1.35, 0.15, 0.25)
            put(o, at(V((0, GY + 7.2 + i * 0.25, 0))) @ yaw(-t * 16), s)
        for i, o in enumerate(rim):
            r = (6 + 5 * ramp(t, 0.5, strikes[0])) * window(t, 0.5, 1.7, 0.1, 0.3)
            put(o, at(FEET + V((0, 0.04 * i, 0))) @ yaw(t * (2 if i else -3)), r, 1.0, r)
        spots = [p for _, p in others] + [V((0, GY + 2.5, -TARGET))]
        for o, p in others:
            put(o, at(p), 1.0)
        for group, s0 in zip(hits, strikes):
            for h, p in zip(group, spots):
                h.play(t, s0, p + V((0, 0.8, 0)), V((p.x, 0, p.z)).normalized())
        orbit(lv, t, 0.5, 1.7, V((0, GY + 0.5, 0)), 2.5, 10.0, 4.0, 9.0)

    return step


# ------------------------------------------------------------------------------------------ 3 Pinning Thrust: 3 drills + a pinning pillar
def fx_pin():
    spec = SPECS["SpearPin"]
    S1, S2, S3, S4 = spec.strikes
    wrap = [helix(1.1, 0.25, 5.5, 2.2, 0.2, [MINT, WHITE, GREEN][i], i * 2.09) for i in range(3)]
    drills = [(s, [helix(1.7, 0.05, 6.5, 1.6, 0.34, [MINT, GREEN, WHITE][i], i * 2.09) for i in range(3)], [ring(0.12, MINT), ring(0.08, WHITE)]) for s in (S1, S2, S3)]
    tornado = [helix(1.6 + 0.35 * i, 3.4 + 0.3 * i, 8.0, 2.4, 0.42 - 0.05 * i, [MINT, GREEN, WHITE, MINT, DEEP][i], i * 1.26) for i in range(5)]
    nail = [blade(6.0, 1.5, MINT), blade(6.4, 0.5, WHITE, 0.2)]
    hits = [Hit(0.6), Hit(0.6), Hit(0.6), Hit(1.4)]
    floor = [ring(0.12, MINT), ring(0.07, WHITE)]
    lv = leaves(28)

    def step(t):
        pivot, axis = spear_now("SpearPin", min(t, spec.end))
        v = window(t, 0.1, 1.5, 0.15, 0.25)
        swell = 1 + 0.5 * math.exp(-((t - 0.3) / 0.15) ** 2)
        for i, o in enumerate(wrap):
            put(o, along(pivot + axis * (TIP - 4.6), axis, t * 16 + i), v * swell, v, v * swell)
        for s, hel, rings in drills:
            k = ramp(t, s - 0.05, s + 0.07)
            vv = window(t, s - 0.05, s + 0.22, 0.04, 0.12)
            open_ = 1 + 0.4 * ramp(t, s + 0.05, s + 0.2)
            for i, o in enumerate(hel):
                put(o, along(V((0, HITP.y, -TARGET + 5.2 - 5.0 * k)), FW, t * 26 + i * 2.09), vv * open_, vv, vv * open_)
            for i, o in enumerate(rings):
                r = (0.6 + 2.2 * ramp(t, s, s + 0.2)) * window(t, s, s + 0.24, 0.02, 0.12)
                put(o, along(HITP + FW * (i * 2.2 - 0.4), FW), r, min(r, 1.0), r)
        for s0, h in zip((S1, S2, S3), hits[:3]):
            h.play(t, s0, HITP, FW)
        tv = window(t, S4 - 0.06, 2.35, 0.1, 0.3)
        rise = ramp(t, S4 - 0.06, S4 + 0.2)
        for i, o in enumerate(tornado):
            put(o, at(V((0, GY, -TARGET))) @ yaw(-t * (9 + i)), tv, tv * (0.2 + 0.8 * rise), tv)
        drop = ramp(t, S4 - 0.12, S4 + 0.02)
        nv = window(t, S4 - 0.14, 2.2, 0.03, 0.25)
        for i, o in enumerate(nail):
            put(o, along(V((0, GY + 20.0 - 13.6 * drop + 0.4 * i, -TARGET)), -UPV), nv)
        hits[3].play(t, S4 + 0.02, V((0, GY + 1.0, -TARGET)), UPV)
        for i, o in enumerate(floor):
            r = (1 + (6 - 2 * i) * ramp(t, S4, S4 + 0.3)) * (1 - ramp(t, 2.0, 2.4)) if t >= S4 else 0.0
            put(o, at(FLOOR + V((0, 0.05 * i, 0))), r, 1.0, r)
        orbit(lv, t, S4, 2.4, V((0, GY + 0.3, -TARGET)), 1.2, 3.4, 7.0, 8.0)

    return step


# ------------------------------------------------------------------------------------------ 4 Razor Gale: crescent wind blades in a cone
def fx_gale():
    strikes = SPECS["SpearGale"].strikes
    angles = (-34, 22, -8, 36, -24, 6)
    blades = []
    for i, s in enumerate(strikes):
        tilt = math.radians((-38, 38, -14, 24, -30, 12)[i])
        blades.append((s, math.radians(angles[i]), tilt, crescent(3.5, 1.35, MINT), crescent(3.42, 0.5, WHITE), crescent(2.5, 0.45, RED), crescent(4.1, 0.34, GREEN)))
    cone = [rod(0.07, MINT), rod(0.07, MINT)]
    others = [dummy(x, z) for x, z in ((4.6, -7.4), (-4.4, -8.2))]
    hits = [Hit(0.55) for _ in strikes]
    last = Hit(0.8), Hit(0.8)
    drops = leaves(1)
    red = [(diamond(0.1, 0.28, 0.05, RED), rng.uniform(-1.2, 1.2), rng.uniform(-0.8, 1.4), rng.random()) for _ in range(16)]
    lv = leaves(24)

    def step(t):
        for o, p in others:
            put(o, at(p), 1.0)
        for s, a, tilt, m, w, r, g in blades:
            k = (t - (s - 0.03)) / 0.3
            vis = (1 - ramp(k, 0.7, 1.0)) * ramp(k, 0.0, 0.12) if 0 <= k <= 1 else 0.0
            d = V((math.sin(a), 0, -math.cos(a)))
            pos = V((0, GY + 3.1, -1.5)) + d * (1.0 + 10.0 * sm(k))
            # the crescent's bulge (+Y) points along the flight, its width lies across it, tilted
            M = along(pos - d * 3.5, d) @ yaw(1.15 + tilt)  # stood up so the curve reads from the side and from behind
            sc = vis * (0.65 + 0.65 * sm(k))
            for o in (m, w, r, g):
                put(o, M, sc)
        for i, o in enumerate(cone):
            a = math.radians(-45 if i == 0 else 45)
            d = V((math.sin(a), 0, -math.cos(a)))
            v = window(t, 0.45, 1.45, 0.1, 0.25)
            put(o, along(FEET + d * 1.5, d), v, 10.0 * ramp(t, 0.45, 0.65), v)
        for h, s in zip(hits, strikes):
            h.play(t, s + 0.1, HITP + V((rng.uniform(-0.1, 0.1), 0, 0)), FW)
        for h, (o, p) in zip(last, others):
            h.play(t, strikes[-1] + 0.1, p + V((0, 0.8, 0)), FW)
        for o, x, y, ph in red:
            born = strikes[0] + 0.15 + ph * 0.9
            u = (t - born) / 0.45
            s = 1 - ramp(u, 0.7, 1.0) if 0 <= u <= 1 else 0.0
            put(o, at(HITP + V((x, y - 3.0 * max(0, u) ** 2, 0.6))), s)
        orbit(lv, t, 0.5, 1.8, V((0, GY + 1, -6)), 1.0, 5.0, 3.5)

    return step


# ------------------------------------------------------------------------------------------ 5 Rending Flurry: coils bind the target, then rip off
def fx_flurry():
    strikes = SPECS["SpearFlurry"].strikes
    jabs, heavy = strikes[:5], strikes[5]
    coils = [(helix(1.95, 1.95, 0.55, 1.05, 0.16, MINT if i % 2 == 0 else GREEN, i * 1.3), helix(1.98, 1.98, 0.55, 0.5, 0.07, WHITE, i * 1.3)) for i in range(5)]
    stabs = [(rod(0.09, WHITE), rod(0.22, MINT), rng.uniform(-0.6, 0.6), rng.uniform(-0.7, 0.9)) for _ in jabs]
    hits = [Hit(0.5) for _ in jabs]
    big = Hit(1.5)
    rip = [crescent(2.8, 0.9, [MINT, RED, WHITE, GREEN][i]) for i in range(4)]
    drill = [helix(1.8, 0.05, 7.0, 1.6, 0.4, [MINT, GREEN, WHITE][i], i * 2.09) for i in range(3)]
    red = [(diamond(0.13, 0.4, 0.07, RED), rng.random() * math.tau, rng.uniform(1.5, 4.5), rng.uniform(0.0, 3.0)) for _ in range(22)]
    lv = leaves(20)

    def step(t):
        for i, (s, (r1, r2, x, y), h) in enumerate(zip(jabs, stabs, hits)):
            h.play(t, s, HITP + V((x, y, 0.5)), FW)
            v = window(t, s - 0.04, s + 0.1, 0.02, 0.06)
            tip = HITP + V((x, y, 1.2 - 2.6 * ramp(t, s - 0.04, s + 0.03)))
            put(r1, along(tip + V((0, 0, 4.0)), FW), v, 4.0 * v, v)
            put(r2, along(tip + V((0, 0, 3.0)), FW), v, 2.6 * v, v)
        tight = ramp(t, 1.06, heavy)
        gone = ramp(t, heavy, heavy + 0.14)
        for i, ((c1, c2), s) in enumerate(zip(coils, jabs)):
            on = ramp(t, s, s + 0.09)
            r = (1.6 - 0.6 * on) * (1 - 0.42 * tight) + 1.8 * gone
            vis = (1.0 if t >= s else 0.0) * (1 - gone)
            M = at(V((0, GY + 0.5 + i * 0.95, -TARGET))) @ yaw(t * (7 if i % 2 == 0 else -7)) @ Matrix.Rotation(0.18 * (-1) ** i, 4, "X")
            for o in (c1, c2):
                put(o, M, r * vis, vis, r * vis)
        v = window(t, heavy - 0.1, heavy + 0.2, 0.04, 0.1)
        for i, o in enumerate(drill):
            put(o, along(V((0, HITP.y, -TARGET + 6.0 - 5.5 * ramp(t, heavy - 0.08, heavy + 0.04))), FW, t * 26 + i * 2.09), v)
        big.play(t, heavy, HITP, FW)
        for i, o in enumerate(rip):
            k = ramp(t, heavy, heavy + 0.3)
            vis = window(t, heavy, heavy + 0.42, 0.02, 0.2)
            a = i * math.pi / 2 + 0.5
            d = V((math.cos(a), math.sin(a), 0))
            put(o, along(HITP + d * (0.3 + 2.6 * k) - d * 2.8, d), vis * (0.6 + 0.6 * k))
        for o, a, r, y in red:
            u = (t - heavy) / 0.7
            s = 1 - ramp(u, 0.6, 1.0) if 0 <= u <= 1 else 0.0
            d = V((math.cos(a), 0, math.sin(a)))
            put(o, along(FLOOR + d * r * sm(u) + V((0, 3.0 + y * 0.6 - 4.0 * max(0, u) ** 2, 0)), d + V((0, 0.4, 0))), s)
        orbit(lv, t, jabs[0], 2.2, V((0, GY + 0.5, -TARGET)), 1.6, 2.8, 5.0, 10.0)

    return step


# ------------------------------------------------------------------------------------------ 6 Skyfall: ride a column of wind down
def fx_skyfall():
    S = SPECS["SpearSkyfall"].strikes[0]
    lift = [ring(0.16, MINT), ring(0.09, WHITE)]
    jet = [helix(1.7, 0.5, 4.5, 1.5, 0.28, [MINT, WHITE, GREEN][i], i * 2.09) for i in range(3)]
    ride = [helix(0.5, 2.0, 5.0, 1.3, 0.3, [MINT, GREEN, WHITE][i], i * 2.09) for i in range(3)]
    column = [helix(2.9 - 0.3 * i, 1.4 + 0.5 * i, 22.0, 3.6, 0.65 - 0.08 * i, [MINT, GREEN, WHITE, DEEP, MINT][i], i * 1.26) for i in range(5)]
    wave = [ring(0.13, MINT), ring(0.08, WHITE), ring(0.2, GREEN)]
    spikes = [(blade(rng.uniform(2.0, 4.6), 0.8, GREEN if i % 2 else MINT), i / 14 * math.tau) for i in range(14)]
    others = [dummy(x, z) for x, z in ((6.0, -9.0), (-5.5, -4.0))]
    hits = [Hit(1.8), Hit(0.8), Hit(0.8)]
    lv = leaves(36, 1.2)

    def step(t):
        for o, p in others:
            put(o, at(p), 1.0)
        for i, o in enumerate(lift):
            r = (0.8 + (3.4 - i) * ramp(t, 0.3 + 0.04 * i, 0.55)) * window(t, 0.3 + 0.04 * i, 0.7, 0.02, 0.2)
            put(o, at(FEET + V((0, 0.05 * i, 0))), r, 1.0, r)
        v = window(t, 0.3, 0.66, 0.04, 0.18)
        for i, o in enumerate(jet):
            put(o, at(FEET) @ yaw(t * 18 + i), v, v * ramp(t, 0.3, 0.5), v)
        b = body_pos("SpearSkyfall", min(t, SPECS["SpearSkyfall"].end))
        v = window(t, 0.5, S + 0.04, 0.08, 0.05)
        for i, o in enumerate(ride):
            put(o, at(b + V((0, -1.6, 0))) @ yaw(-t * 20 + i), v)
        cv = window(t, S - 0.14, 1.75, 0.05, 0.35)
        fall = ramp(t, S - 0.14, S + 0.02)
        thin = 1 - 0.75 * ramp(t, 1.2, 1.75)
        for i, o in enumerate(column):
            put(o, at(V((0, GY + 22.0 * (1 - fall), -TARGET))) @ yaw(-t * (10 + i)), cv * thin, cv, cv * thin)
        hits[0].play(t, S, V((0, GY + 1.2, -TARGET)), UPV)
        for h, (o, p) in zip(hits[1:], others):
            h.play(t, S + 0.12, p, UPV)
        for i, o in enumerate(wave):
            born = S + 0.05 * i
            r = (1.5 + (9.5 - 1.5 * i) * ramp(t, born, born + 0.35)) * (1 - ramp(t, 1.7, 2.2)) if t >= born else 0.0
            put(o, at(FLOOR + V((0, 0.05 * i, 0))) @ yaw(t * (i - 1)), r, 1.0, r)
        for o, a in spikes:
            s = ramp(t, S + 0.03, S + 0.16) * (1 - ramp(t, 1.7, 2.2))
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, along(FLOOR + out * 4.2, V((out.x * 0.6, 1, out.z * 0.6))), s)
        orbit(lv, t, S, 2.5, V((0, GY + 0.3, -TARGET)), 2.0, 8.0, 5.0, 6.0)

    return step


# ------------------------------------------------------------------------------------------ buffs: emblem flat to the screen + wind on the body only
EMBLEMS = []


def emblem(symbol):
    pivot = bpy.data.objects.new("SRW_EmblemPivot_%d" % len(EMBLEMS), None)
    coll.objects.link(pivot)
    pivot.location = to_bl(T(0, GY + 10.6, 0)).translation
    con = pivot.constraints.new("COPY_ROTATION")
    EMBLEMS.append((pivot, con))

    def flat(pts, m, depth, spin=0.0, name="E"):
        bm = bmesh.new()
        for quad in pts:
            prism(bm, [(x, y, 0) for x, y in quad], 0.04)
        _n[0] += 1
        me = bpy.data.meshes.new("SRW_E%d" % _n[0])
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        o = bpy.data.objects.new(me.name, me)
        coll.objects.link(o)
        o.parent = pivot
        o.location = (0, 0, depth)
        return o, spin

    def arc(r0, r1, a0, a1, n=24):
        out = []
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            out.append([(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0),
                        (math.cos(b) * r1, math.sin(b) * r1), (math.cos(a) * r1, math.sin(a) * r1)])
        return out

    disc = [[(0, 0), (math.cos(i / 32 * math.tau) * 1.75, math.sin(i / 32 * math.tau) * 1.75), (math.cos((i + 1) / 32 * math.tau) * 1.75, math.sin((i + 1) / 32 * math.tau) * 1.75)] for i in range(32)]
    teeth = [[(math.cos(a - 0.13) * 2.02, math.sin(a - 0.13) * 2.02), (math.cos(a + 0.13) * 2.02, math.sin(a + 0.13) * 2.02), (math.cos(a + 0.1) * 2.38, math.sin(a + 0.1) * 2.38)]
             for a in [i / 8 * math.tau for i in range(8)]]
    parts = [flat(disc, DEEP, -0.1), flat(arc(1.8, 2.05, 0, math.tau, 48) + teeth, MINT, 0.0, 1.2),
             flat(arc(1.45, 1.68, 0.3, 2.9), WHITE, 0.03, -2.4), flat(arc(1.5, 1.62, 3.5, 5.6), GREEN, 0.04, -2.4)]
    if symbol == "needle":
        parts.append(flat([[(0, 1.5), (0.42, 0.35), (0, 0.55), (-0.42, 0.35)], [(-0.1, 0.55), (0.1, 0.55), (0.1, -1.3), (-0.1, -1.3)],
                           [(-0.62, -0.2), (-0.1, -0.55), (-0.1, -0.85)], [(0.62, -0.2), (0.1, -0.55), (0.1, -0.85)]], WHITE, 0.12))
    elif symbol == "swift":
        chev = []
        for y, x in ((0.65, -0.1), (-0.05, 0.2), (-0.75, -0.1)):
            chev += [[(x - 0.9, y + 0.1), (x + 0.35, y + 0.1), (x + 0.35, y - 0.1), (x - 0.9, y - 0.1)],
                     [(x + 0.2, y + 0.42), (x + 1.0, y), (x + 0.2, y - 0.42), (x + 0.5, y)]]
        parts.append(flat(chev, WHITE, 0.12))
    else:  # storm spiral
        sp = []
        for k in range(3):
            for i in range(14):
                u, w = i / 14, (i + 1) / 14
                a, b = k * 2.09 + u * 3.4, k * 2.09 + w * 3.4
                ra, rb = 0.15 + 1.15 * u, 0.15 + 1.15 * w
                ha, hb = 0.22 * (1 - u) + 0.02, 0.22 * (1 - w) + 0.02
                sp.append([(math.cos(a) * (ra - ha), math.sin(a) * (ra - ha)), (math.cos(b) * (rb - hb), math.sin(b) * (rb - hb)),
                           (math.cos(b) * (rb + hb), math.sin(b) * (rb + hb)), (math.cos(a) * (ra + ha), math.sin(a) * (ra + ha))])
        parts.append(flat(sp, WHITE, 0.12, -3.0))
    born = [False]

    def play(t, t0, t1):
        f = C.frame
        if not born[0]:
            born[0] = True
            if C.start > 0:
                for o, _ in parts:
                    o.hide_viewport = o.hide_render = True
                    o.keyframe_insert("hide_viewport", frame=0)
        v = window(t, t0, t1, 0.12, 0.25) * (1 + 0.45 * math.exp(-((t - t0 - 0.12) / 0.08) ** 2))
        for o, spin in parts:
            o.hide_viewport = o.hide_render = v < 0.02
            o.keyframe_insert("hide_viewport", frame=f)
            o.keyframe_insert("hide_render", frame=f)
            o.scale = (v * 0.8, v * 0.8, 1)
            o.rotation_euler = (0, 0, spin * t)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    return play


def feet_rings():
    rs = [ring(0.12, MINT), ring(0.07, WHITE)]

    def play(t, t0, t1):
        for i, o in enumerate(rs):
            r = (1.6 + 1.5 * ramp(t, t0, t0 + 0.3) - 0.5 * i) * window(t, t0, t1, 0.1, 0.3)
            put(o, at(FEET + V((0, 0.05 * i, 0))) @ yaw(t * (2.5 if i == 0 else -3.5)), r, 1.0, r)

    return play


def fx_keen():
    S = SPECS["SpearKeen"].strikes[0]
    squeeze = [ring(0.16, [MINT, WHITE, GREEN, MINT][i]) for i in range(4)]
    sheath = [blade(4.2, 0.95, MINT, 0.08), blade(4.6, 0.3, WHITE, 0.14)]
    coil = [helix(0.75, 0.05, 4.5, 2.4, 0.1, [MINT, WHITE][i], i * math.pi) for i in range(2)]
    em, feet, lv = emblem("needle"), feet_rings(), leaves(14, 0.8)
    flash = burst(WHITE)

    def step(t):
        pivot, axis = spear_now("SpearKeen", min(t, SPECS["SpearKeen"].end))
        for i, o in enumerate(squeeze):
            born = 0.15 + i * 0.1
            k = ramp(t, born, born + 0.22)
            r = (2.4 - 2.1 * k) * window(t, born, born + 0.26, 0.04, 0.06)
            put(o, along(pivot + axis * (0.8 + i * 1.1), axis), r, min(1, r), r)
        v = ramp(t, S - 0.05, S + 0.08) * (1 - ramp(t, 2.5, 2.9))
        for i, o in enumerate(sheath):
            put(o, along(pivot + axis * (TIP - 1.9 + 0.1 * i), axis, t * 3), v)
        for i, o in enumerate(coil):
            put(o, along(pivot + axis * (TIP - 3.6), axis, t * 12 + i * math.pi), v)
        s = window(t, S, S + 0.14, 0.02, 0.09)
        put(flash, along(pivot + axis * TIP, V((1, 0, 0))), 1.6 * s)
        em(t, S, 2.8)
        feet(t, S - 0.2, 2.8)
        orbit(lv, t, 0.2, 2.6, V((0, GY + 0.3, 0)), 1.2, 2.2, 4.0, 7.0)

    return step


def fx_tailwind():
    S = SPECS["SpearTailwind"].strikes[0]
    legs = [disc_arm(1.7 + 0.25 * (i % 3), 1.5 + 0.2 * (i % 3), 3.6, 0.16 if i % 2 else 0.28, [MINT, WHITE, GREEN, MINT, GREEN, WHITE][i], i * 1.05, 0.5) for i in range(6)]
    wings_ = [(crescent(1.7, 0.5, MINT, 1.9), -1), (crescent(1.7, 0.5, MINT, 1.9), 1), (crescent(1.2, 0.3, WHITE, 1.7), -1), (crescent(1.2, 0.3, WHITE, 1.7), 1)]
    stomp = ring(0.2, MINT)
    em, feet, lv = emblem("swift"), feet_rings(), leaves(22)

    def step(t):
        v = ramp(t, S - 0.1, S + 0.15) * (1 - ramp(t, 2.5, 2.9))
        for i, o in enumerate(legs):
            put(o, at(V((0, GY + 0.4 + (i % 3) * 0.55, 0))) @ yaw(t * (8 + i % 2 * 2)), v)
        for i, (o, side) in enumerate(wings_):
            s = v * (0.9 + 0.1 * math.sin(t * 7 + i))
            high = 0.0 if i < 2 else -0.5
            # ankle wings: swept back from the heels
            M = at(V((side * 0.7, GY + 1.0 + high, 0.6))) @ Matrix.Rotation(-side * 1.2, 4, "Z") @ yaw(side * 1.1)
            put(o, M, s)
        r = (0.8 + 3.0 * ramp(t, S, S + 0.3)) * window(t, S, S + 0.34, 0.02, 0.2)
        put(stomp, at(FEET), r, 1.0, r)
        em(t, S, 2.8)
        feet(t, S - 0.1, 2.8)
        orbit(lv, t, S, 2.7, V((0, GY + 0.2, 0)), 1.4, 2.4, 3.0, 11.0)

    return step


def fx_storm():
    S = SPECS["SpearStorm"].strikes[0]
    armor = [helix(2.3 - 0.15 * i, 1.5 + 0.2 * i, 6.6, 1.5, 0.3 - 0.03 * i, [MINT, GREEN, WHITE, MINT][i], i * 1.57) for i in range(4)]
    halos = [ring(0.09, MINT), ring(0.06, WHITE), ring(0.12, GREEN)]
    up = [helix(0.9, 0.1, 7.0, 2.6, 0.22, [MINT, WHITE][i], i * math.pi) for i in range(2)]
    crash = ring(0.2, WHITE)
    em, feet, lv = emblem("storm"), feet_rings(), leaves(40)

    def step(t):
        pivot, axis = spear_now("SpearStorm", min(t, SPECS["SpearStorm"].end))
        v = window(t, 0.3, S + 0.35, 0.2, 0.2)
        for i, o in enumerate(up):
            put(o, along(pivot - axis * 1.5, axis, t * 16 + i * math.pi), v)
        a = ramp(t, S - 0.05, S + 0.2) * (1 - ramp(t, 2.7, 3.1))
        for i, o in enumerate(armor):
            put(o, at(V((0, GY + 0.2, 0))) @ yaw(-t * (7 + i)), a, a, a)
        for i, o in enumerate(halos):
            r = (2.3 + 0.2 * i) * a
            put(o, at(V((0, GY + 1.2 + i * 1.7, 0))) @ yaw(t * (4 - i * 3)) @ Matrix.Rotation(0.22 * (i - 1), 4, "X"), r, 1.0 if a > 0.02 else 0.0, r)
        r = (1 + 5 * ramp(t, S, S + 0.35)) * window(t, S, S + 0.4, 0.02, 0.2)
        put(crash, at(FEET), r, 1.0, r)
        em(t, S, 3.0)
        feet(t, S - 0.2, 3.0)
        orbit(lv, t, S - 0.2, 3.0, V((0, GY + 0.3, 0)), 1.8, 3.0, 6.5, 8.0)

    return step


# ------------------------------------------------------------------------------------------ defence
def fx_vault():
    kick = [ring(0.2, MINT), ring(0.1, WHITE), ring(0.14, GREEN)]
    spring = [helix(1.9, 0.6, 3.4, 1.6, 0.34, [MINT, WHITE, GREEN][i], i * 2.09) for i in range(3)]
    under = [disc_arm(0.5, 2.4, 3.8, 0.35, [MINT, WHITE, GREEN][i], i * 2.09, -0.9) for i in range(3)]
    land = [ring(0.14, MINT), ring(0.07, WHITE)]
    lv = leaves(20)

    def step(t):
        b = body_pos("SpearVault", min(t, 0.9))
        for i, o in enumerate(kick):
            born = 0.28 + 0.04 * i
            r = (0.7 + (3.2 - 0.6 * i) * ramp(t, born, born + 0.25)) * window(t, born, born + 0.32, 0.02, 0.18)
            put(o, at(FEET + V((0, 0.3 * i, 0))), r, 1.0, r)
        v = window(t, 0.28, 0.62, 0.04, 0.2)
        for i, o in enumerate(spring):
            put(o, at(FEET) @ yaw(t * 20 + i), v, v * (0.3 + 0.7 * ramp(t, 0.28, 0.45)), v)
        v = window(t, 0.36, 0.8, 0.06, 0.12)
        for i, o in enumerate(under):
            put(o, at(b + V((0, -1.7, 0))) @ yaw(-t * 18), v)
        for i, o in enumerate(land):
            born = 0.74 + 0.04 * i
            r = (0.8 + 2.6 * ramp(t, born, born + 0.3)) * window(t, born, born + 0.35, 0.02, 0.22)
            put(o, at(FEET + V((0, 0.05 * i, 0))), r, 1.0, r)
        orbit(lv, t, 0.28, 1.4, V((0, GY + 0.2, 0)), 1.0, 2.8, 3.5, 9.0)

    return step


def fx_wall():
    walls = [helix(3.7, 3.7, 6.4, 1.15, 0.24 - 0.05 * (i % 3), [MINT, GREEN, WHITE, MINT, GREEN, DEEP][i], i * math.tau / 6) for i in range(6)]
    bands = [ring(0.06, MINT), ring(0.04, WHITE), ring(0.08, GREEN)]
    foot = ring(0.16, MINT)
    lv = leaves(44)

    def step(t):
        v = ramp(t, 0.18, 0.38) * (1 - ramp(t, 2.35, 2.7))
        burst_ = ramp(t, 2.35, 2.7)
        for i, o in enumerate(walls):
            s = v + (1.0 if burst_ > 0 else 0.0) * 0.0
            r = 1 + 0.45 * burst_
            put(o, at(V((0, GY + 0.1 + (i % 2) * 0.3, 0))) @ yaw((-1 if i % 3 == 2 else 1) * t * 11), s * r, v * ramp(t, 0.18, 0.45), s * r)
        for i, o in enumerate(bands):
            r = 3.75 * v
            put(o, at(V((0, GY + 1.0 + i * 2.4, 0))) @ yaw(t * (5 - i * 4)), r, 1.0 if v > 0.02 else 0.0, r)
        r = 4.2 * ramp(t, 0.2, 0.4) * (1 - ramp(t, 2.4, 2.7))
        put(foot, at(FEET), r, 1.0, r)
        orbit(lv, t, 0.25, 2.7, V((0, GY + 0.2, 0)), 3.5, 4.3, 6.0, 7.0)

    return step


# ------------------------------------------------------------------------------------------ basic attack
def fx_basic():
    groups = []
    for (name, end, strike, _), off in zip(BASIC, BASIC_AT):
        wrap = [helix(0.95, 0.12, 3.8, 1.8, 0.2, [MINT, WHITE][i], i * math.pi) for i in range(2)]
        groups.append((name, end, strike, off, wrap, Hit(0.62 if name != "SpearThrust3" else 1.1), ring(0.13, MINT)))
    rise = [crescent(1.9, 0.6, MINT), crescent(1.85, 0.2, WHITE)]
    twirl = [disc_arm(1.2, 3.8, 4.2, 0.3, [MINT, WHITE, GREEN][i], i * 2.09) for i in range(3)]
    drill = [helix(1.3, 0.05, 5.0, 1.5, 0.26, [MINT, GREEN, WHITE][i], i * 2.09) for i in range(3)]
    tail = [ring(0.1, WHITE), ring(0.14, GREEN)]
    lv = leaves(16, 0.8)

    def step(t):
        for name, end, strike, off, wrap, hit, r1 in groups:
            tm = t - off
            pivot, axis = spear_now(name, max(0.0, min(tm, end)))
            v = window(tm, strike - 0.12, strike + 0.14, 0.05, 0.08)
            for i, o in enumerate(wrap):
                put(o, along(pivot + axis * (TIP - 3.2), axis, t * 20 + i * math.pi), v)
            point = pivot + axis * TIP
            _, saxis = spear_now(name, strike)
            sp, _a = spear_now(name, strike)
            contact = sp + saxis * TIP
            hit.play(t, off + strike, contact, saxis)
            r = (0.4 + 1.5 * ramp(tm, strike, strike + 0.18)) * window(tm, strike, strike + 0.22, 0.02, 0.12)
            put(r1, along(contact, saxis), r, min(1.0, r), r)
        # 2nd hit: a rising crescent
        s2, off2 = BASIC[1][2], BASIC_AT[1]
        k = ramp(t, off2 + s2 - 0.04, off2 + s2 + 0.18)
        v = window(t, off2 + s2 - 0.04, off2 + s2 + 0.22, 0.03, 0.12)
        for o in rise:
            d = V((0, 0.55, -1)).normalized()
            put(o, along(V((0, GY + 2.2, -2.5)) + d * (3.5 * k) - d * 1.9, d) @ yaw(1.25), v * (0.7 + 0.4 * k))
        # 3rd hit: the twirl overhead, then a small drill through
        s3, off3 = BASIC[2][2], BASIC_AT[2]
        v = window(t, off3 + 0.06, off3 + 0.34, 0.06, 0.1)
        for i, o in enumerate(twirl):
            put(o, at(V((0, GY + 7.0 + 0.2 * i, 0))) @ yaw(-t * 22), v)
        k = ramp(t, off3 + s3 - 0.06, off3 + s3 + 0.08)
        v = window(t, off3 + s3 - 0.06, off3 + s3 + 0.22, 0.03, 0.12)
        sp, ax = spear_now("SpearThrust3", s3)
        for i, o in enumerate(drill):
            put(o, along(sp + ax * (TIP - 5.5 + 4.0 * k), ax, t * 26 + i * 2.09), v)
        for i, o in enumerate(tail):
            r = (0.7 + 2.2 * ramp(t, off3 + s3, off3 + s3 + 0.25)) * window(t, off3 + s3, off3 + s3 + 0.3, 0.02, 0.15)
            put(o, along(sp + ax * (TIP + 0.5 + i * 1.8), ax), r, min(1.0, r), r)
        orbit(lv, t, off3 + s3, 2.9, V((0, GY + 1, -6)), 0.6, 2.2, 3.0)

    return step


FX = {"SpearLunge": fx_lunge, "SpearCyclone": fx_cyclone, "SpearPin": fx_pin, "SpearGale": fx_gale, "SpearFlurry": fx_flurry,
      "SpearSkyfall": fx_skyfall, "SpearKeen": fx_keen, "SpearTailwind": fx_tailwind, "SpearStorm": fx_storm, "SpearVault": fx_vault,
      "SpearWall": fx_wall, "Basic": fx_basic}
SPANS = {}
for sid, _, dur in SKILLS:
    a = int(round(START[sid][0] * FPS))
    b = int(round((START[sid][0] + dur) * FPS))
    SPANS[sid] = (a, b - 1)
    C.start = a
    before = set(o.name for o in coll.objects)
    step = FX[sid]()
    for f in range(a, b):
        C.frame = f
        step((f - a) / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b)
            o.keyframe_insert("hide_render", frame=b)
scn.timeline_markers.clear()
for sid, label, _ in SKILLS:
    scn.timeline_markers.new(label, frame=SPANS[sid][0])

me = bpy.data.meshes.new("SRW_Floor2")
me.from_pydata([tuple(PB @ V(p)) for p in ((-20, 0, 14), (20, 0, 14), (20, 0, -28), (-20, 0, -28))], [], [(0, 1, 2, 3)])
me.materials.append(mat("SRW_Ground", (0.045, 0.065, 0.06), 1.0))
floor_ob = bpy.data.objects.new("SRW_Floor2", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))

p0 = to_bl(T(0, GY, 0)).translation
p1 = to_bl(T(0, GY, -TARGET)).translation
fwd = (p1 - p0).normalized()
side = fwd.cross(V((0, 0, 1))).normalized()
up = V((0, 0, 1))


def camera(name, loc, look_, lens):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (look_ - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


mid = p0 + fwd * 4.0
CAMS = (camera("SRA_Side", mid + side * 33 + up * 12, mid + up * 4.6, 42),
        camera("SRA_Game", p0 - fwd * 21 + side * 11 + up * 17, p0 + fwd * 6 + up * 3.0, 38))


def face_emblems(cam):
    for _, con in EMBLEMS:
        con.target = cam


scn.camera = CAMS[0]
face_emblems(CAMS[0])
scn.sync_mode = "FRAME_DROP"
if not scn.world:
    scn.world = bpy.data.worlds.new("SRW_World")


def setup_view():
    for area in bpy.context.window_manager.windows[0].screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.shading.type = "SOLID"
            sp.shading.color_type = "MATERIAL"
            sp.shading.background_type = "VIEWPORT"
            sp.shading.background_color = (0.02, 0.035, 0.03)
            sp.overlay.show_overlays = False
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 28
            sp.region_3d.view_camera_offset = (0.0, 0.0)
            sp.show_region_ui = True
            area.tag_redraw()


LIST = [(sid, label) for sid, label, _ in SKILLS]
LIST = [LIST[-1]] + LIST[:-1]  # basic first


class SRW_OT_play(bpy.types.Operator):
    bl_idname = "spearrw.play"
    bl_label = "Play"
    sid: bpy.props.StringProperty(default="")
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["SpearRework"]
        context.window.scene = s
        if self.cam:
            s.camera = bpy.data.objects[self.cam]
            face_emblems(s.camera)
            return {"FINISHED"}
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        if self.sid == "all":
            s.frame_start, s.frame_end = 0, max(b for _, b in SPANS.values())
        else:
            s.frame_start, s.frame_end = SPANS[self.sid]
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class SRW_PT_panel(bpy.types.Panel):
    bl_label = "Spear rework (wind)"
    bl_idname = "SRW_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "SpearRework"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.2
        for sid, label in LIST:
            if sid in ("SpearLunge", "SpearKeen", "SpearVault"):
                col.separator()
            row = col.row(align=True)
            op = row.operator("spearrw.play", text=label, icon="PLAY")
            op.sid, op.slow, op.cam = sid, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("spearrw.play", text="1/3")
            op.sid, op.slow, op.cam = sid, True, ""
        col.separator()
        op = col.operator("spearrw.play", text="Play all", icon="PLAY")
        op.sid, op.slow, op.cam = "all", False, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "SRA_Side"), ("Game view", "SRA_Game")):
            op = row.operator("spearrw.play", text=text, icon="CAMERA_DATA")
            op.sid, op.slow, op.cam = "", False, cam
        self.layout.label(text="Space = pause")


for cls in (SRW_OT_play, SRW_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
setup_view()
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "SpearRework"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = SPANS["Basic"]
scn.frame_set(SPANS["Basic"][0])
print("[SPEAR REWORK] objects", len(coll.objects), "| IK warnings:", WARN or "none")
print("[SPEAR REWORK] spans", SPANS)
