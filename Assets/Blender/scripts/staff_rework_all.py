"""STAFF REWORK - the whole set in one preview (user 2026-12-08: likes B + C -> "ทำใน blender ให้ดูครบทุกท่าเลย รวมถึงตีธรรมดาด้วย").
Language: SPELL RINGS (B) = things that fly / fall from above, PRISMS + light lines (C) = pin, guard, burst from the ground.
Arcane / frost cyan. New basic 3-cast and new multi-beat release moves (same basic StrikeAt 0.26 / 0.26 / 0.44).
One Play button per move (N panel, tab StaffRework). Preview only, writes no game files.
    exec(open(r"<repo>/Assets/Blender/scripts/staff_rework_all.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")

# ============================================================================================ rig + existing moves
src = open(os.path.join(SCR, "staff_skills.py"), encoding="utf-8").read()
src = src.replace('.replace("StaffCombo", "StaffSkills")', '.replace("StaffCombo", "StaffReworkAll")')
head, tail = src.rsplit("SC_SPEC, SC_SEQ, SC_MOVES = run()", 1)
G = {"__name__": "staffall"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(head + tail, G)
K, RA, RB, RD, UP, FREE_FWD, MS = (G[n] for n in ("K", "RA", "RB", "RD", "UP", "FREE_FWD", "MOVES_SRC"))
OLD = dict(MS)
G["FPS"] = FPS = 30


def idle(t, ease="inout"):
    return {"t": t, "ease": ease, "idle": True}


def aim(t, ease, grip, head, left=None, root=((0.0, -0.14, -0.10), (5, 4, 0)), waist=(-5, 6, 0), neck=(-2, 4, 0),
        rf=(0.45, 0.08, -12, 0), lf=(-0.45, -0.06, 14, 0)):
    return K(t, ease, root, waist, rf, lf, (grip, head, (1, 0, 0)),
             left or ("free", (-0.65, -0.2, -0.6), (-0.3, 0.2, -1.0), UP), neck=neck)


def two(t, ease, grip, head, y=-0.2, z=-0.1, lean=6, slide=-0.8, neck=(0, 3, 0), turn=0):
    return K(t, ease, ((0.0, y, z), (lean, turn, 0)), (-6, turn, 0), (0.47, 0.12, -16, 0), (-0.47, 0.06, 16, 0),
             (grip, head, (1, 0, 0)), ("on", slide), neck=neck)


# ------------------------------------------------------------------ basic attack (same strike times as the live combo)
BASIC = {
    # 1) coil to the right, lunge: the crystal punches straight through the ring
    "B1": (0.26, [idle(0.0, None),
                  aim(0.14, "out", (0.95, -0.15, 0.15), (0.10, 0.55, -0.85), root=((0.05, -0.20, 0.18), (3, -34, 0)), waist=(-3, -24, 0), neck=(-2, 30, 0), rf=(0.45, 0.30, -34, 0)),
                  aim(0.26, "in", (0.62, 0.20, -1.12), (-0.05, 0.28, -1.0), root=((-0.02, -0.34, -0.36), (12, 14, 0)), waist=(-8, 14, 0), neck=(-4, -8, 0), lf=(-0.45, -0.42, 18, 0)),
                  aim(0.40, "out", (0.64, 0.18, -1.05), (-0.05, 0.32, -1.0), root=((-0.02, -0.32, -0.32), (11, 12, 0)), waist=(-7, 12, 0), neck=(-4, -6, 0), lf=(-0.45, -0.42, 18, 0)),
                  idle(0.72)]),
    # 2) backhand: from across the body, the crystal sweeps out and flicks to the target
    "B2": (0.26, [idle(0.0, None),
                  aim(0.14, "out", (0.05, 0.35, -0.75), (-1.0, 0.55, -0.15), left=("free", (-0.75, -0.3, -0.25), (-0.4, 0.2, -1.0), UP), root=((-0.04, -0.20, 0.05), (4, 30, 0)), waist=(-3, 24, 0), neck=(-2, -26, 0)),
                  aim(0.26, "in", (0.95, 0.30, -0.85), (0.15, 0.35, -1.0), root=((0.04, -0.22, -0.16), (7, -12, 0)), waist=(-6, -12, 0), neck=(-3, 12, 0)),
                  aim(0.42, "out", (1.08, 0.20, -0.60), (0.80, 0.45, -0.60), root=((0.05, -0.20, -0.10), (6, -20, 0)), waist=(-5, -18, 0), neck=(-3, 18, 0)),
                  idle(0.74)]),
    # 3) the staff whirls once at the side, then both hands drive it forward
    "B3": (0.44, [idle(0.0, None),
                  aim(0.08, "out", (0.95, 0.40, -0.55), (0.3, 1.0, 0.1), root=((0.05, -0.16, 0.05), (-2, -20, 0)), waist=(-2, -14, 0), neck=(-4, 18, 0), left=FREE_FWD),
                  aim(0.14, "linear", (0.95, 0.40, -0.55), (0.4, 0.1, -1.0), root=((0.05, -0.16, 0.05), (-2, -20, 0)), waist=(-2, -14, 0), neck=(-4, 18, 0), left=FREE_FWD),
                  aim(0.2, "linear", (0.95, 0.40, -0.55), (0.35, -0.95, -0.1), root=((0.05, -0.16, 0.05), (-2, -20, 0)), waist=(-2, -14, 0), neck=(-4, 18, 0), left=FREE_FWD),
                  aim(0.26, "linear", (0.95, 0.40, -0.55), (0.4, -0.1, 0.95), root=((0.05, -0.16, 0.05), (-2, -20, 0)), waist=(-2, -14, 0), neck=(-4, 18, 0), left=FREE_FWD),
                  aim(0.31, "linear", (0.95, 0.40, -0.55), (0.3, 0.8, 0.6), root=((0.05, -0.16, 0.05), (-2, -20, 0)), waist=(-2, -14, 0), neck=(-4, 18, 0), left=FREE_FWD),
                  two(0.36, "out", (0.55, 0.80, -0.40), (0.05, 1.0, 0.15), y=-0.18, z=0.12, lean=-8, neck=(-10, 6, 0)),
                  two(0.44, "in", (0.52, 0.25, -1.08), (0.0, 0.30, -1.0), y=-0.40, z=-0.38, lean=12, neck=(4, 2, 0)),
                  two(0.66, "linear", (0.54, 0.22, -1.04), (0.0, 0.36, -1.0), y=-0.38, z=-0.34, lean=11, neck=(4, 2, 0)),
                  idle(1.0)]),
}

# ------------------------------------------------------------------ releases: (style, cast seconds, [strikes], keys relative to the release, effect length)
READY = {"atk": RA, "buff": RB, "def": RD}


def old_rel(name):
    return [dict(k) for k in OLD[name]["Keys"][1:]]


def punch(t, y=0.30, deep=False):  # two-hand pump toward the spot
    return two(t, "in", (0.52, y, -1.02), (0.0, -0.45 if deep else -0.18, -1.0), y=-0.48 if deep else -0.32, z=-0.30 if deep else -0.22,
               lean=16 if deep else 10, neck=(4, 2, 0))


def pull(t, y=0.62):
    return two(t, "out", (0.52, y, -0.72), (0.0, 0.75, -0.65), y=-0.18, z=0.02, lean=-3, neck=(-6, 2, 0))


SKILLS = {
    "Orb": ("atk", 1.0, [0.30], old_rel("StfOrb")[:2] + [pull(0.55), punch(0.80), pull(1.05, 0.5), punch(1.42, 0.25, True), idle(1.85)], 2.7),
    "Needle": ("atk", 0.8, [0.18, 0.40, 0.62], [
        aim(0.08, "out", (0.95, 0.55, -0.20), (0.45, 1.0, 0.25), root=((0.04, -0.14, 0.08), (2, -20, 0)), waist=(-3, -16, 0), neck=(-2, 18, 0)),
        aim(0.18, "in", (0.80, 0.45, -0.95), (0.10, 0.25, -1.0)),
        aim(0.30, "out", (0.60, 0.80, -0.35), (-0.05, 1.0, 0.20), root=((0.0, -0.12, 0.06), (0, 0, 0)), waist=(-2, 0, 0)),
        aim(0.40, "in", (0.65, 0.30, -1.05), (-0.05, 0.10, -1.0)),
        aim(0.52, "out", (0.10, 0.55, -0.60), (-0.85, 0.80, 0.0), root=((-0.02, -0.14, 0.04), (3, 20, 0)), waist=(-3, 16, 0), neck=(-2, -16, 0)),
        aim(0.62, "in", (0.50, 0.15, -1.05), (-0.25, 0.05, -1.0), root=((-0.02, -0.24, -0.20), (9, 8, 0)), waist=(-7, 8, 0)),
        aim(0.95, "linear", (0.52, 0.15, -1.0), (-0.22, 0.10, -1.0), root=((-0.02, -0.22, -0.18), (8, 8, 0)), waist=(-7, 8, 0)),
        idle(1.30)], 2.5),
    "Shackle": ("atk", 1.0, [0.22, 0.46, 0.70, 1.05], [
        aim(0.12, "out", (0.95, 0.55, -0.40), (0.55, 0.95, -0.15), root=((0.04, -0.14, 0.05), (2, -22, 0)), waist=(-3, -18, 0), neck=(-2, 20, 0)),
        aim(0.22, "in", (0.95, 0.20, -0.85), (0.45, -0.25, -1.0), root=((0.04, -0.22, -0.10), (6, -18, 0)), waist=(-5, -14, 0), neck=(-2, 14, 0)),
        aim(0.36, "out", (0.55, 0.65, -0.70), (-0.10, 0.95, -0.40)),
        aim(0.46, "in", (0.35, 0.18, -0.95), (-0.55, -0.25, -1.0), root=((-0.04, -0.22, -0.10), (6, 20, 0)), waist=(-5, 16, 0), neck=(-2, -14, 0)),
        aim(0.60, "out", (0.62, 0.70, -0.65), (0.05, 1.0, -0.35)),
        aim(0.70, "in", (0.68, 0.15, -1.0), (0.0, -0.30, -1.0), root=((0.0, -0.24, -0.16), (8, 2, 0))),
        two(0.90, "out", (0.50, 0.85, -0.55), (0.0, 0.95, -0.30), y=-0.14, z=0.06, lean=-6, neck=(-8, 2, 0)),
        two(1.05, "in", (0.15, 0.08, -0.85), (0.0, -0.75, -0.66), y=-0.75, z=-0.20, lean=14, slide=-0.25, neck=(8, 2, 0)),
        two(1.45, "linear", (0.15, 0.07, -0.83), (0.0, -0.75, -0.66), y=-0.75, z=-0.18, lean=14, slide=-0.25, neck=(8, 2, 0)),
        idle(1.90)], 2.9),
    "Comet": ("atk", 1.4, [0.30], old_rel("StfComet")[:2] + [pull(0.48), punch(0.57), pull(0.82), punch(0.92), pull(1.17), punch(1.27),
              two(1.52, "out", (0.52, 1.05, -0.30), (0.05, 1.0, 0.20), y=-0.15, z=0.10, lean=-10, neck=(-12, 4, 0)), punch(1.65, 0.12, True),
              punch(2.0, 0.12, True), idle(2.5)], 3.2),
    "Blizzard": ("atk", 1.5, [0.40], [
        two(0.16, "out", (0.55, 1.02, -0.30), (0.45, 1.0, 0.0), y=-0.18, z=0.06, lean=-8, neck=(-10, 6, 0)),
        two(0.34, "inout", (0.55, 1.02, -0.30), (0.0, 1.0, -0.45), y=-0.18, z=0.06, lean=-8, neck=(-10, 0, 0)),
        two(0.52, "inout", (0.35, 1.02, -0.30), (-0.45, 1.0, 0.0), y=-0.18, z=0.06, lean=-8, neck=(-10, -4, 0), slide=-0.3),
        two(0.70, "inout", (0.45, 1.02, -0.30), (0.0, 1.0, 0.40), y=-0.18, z=0.06, lean=-8, neck=(-10, 0, 0)),
        two(0.88, "inout", (0.55, 1.02, -0.30), (0.45, 1.0, 0.0), y=-0.18, z=0.06, lean=-8, neck=(-10, 6, 0)),
        two(1.06, "inout", (0.55, 1.02, -0.30), (0.0, 1.0, -0.45), y=-0.18, z=0.06, lean=-8, neck=(-10, 0, 0)),
        two(1.24, "inout", (0.35, 1.02, -0.30), (-0.45, 1.0, 0.0), y=-0.18, z=0.06, lean=-8, neck=(-10, -4, 0), slide=-0.3),
        two(1.45, "out", (0.52, 1.05, -0.30), (0.05, 1.0, 0.20), y=-0.15, z=0.10, lean=-10, neck=(-12, 4, 0)),
        punch(1.62, 0.15, True), punch(2.05, 0.15, True), idle(2.55)], 3.6),
    "Slam": ("atk", 1.2, [0.42], old_rel("StfSlam")[:3] + [idle(1.30)], 2.8),
    "Intellect": ("buff", 0.7, [0.35], old_rel("StfIntellect"), 2.7),
    "Flow": ("buff", 0.7, [0.45], old_rel("StfFlow"), 2.7),
    "Surge": ("buff", 0.7, [0.35], old_rel("StfSurge"), 2.7),
    "Barrier": ("def", 0.7, [0.34], old_rel("StfBarrier"), 2.9),
    "Blink": ("def", 0.45, [0.22], old_rel("StfBlink"), 2.0),
}

LIST = [("Basic", "Basic attack x3"), ("Orb", "1 Aether Orb"), ("Needle", "2 Rime Needle"), ("Shackle", "3 Ice Shackle"),
        ("Comet", "4 Arcane Comet"), ("Blizzard", "5 Blizzard"), ("Slam", "6 Glacial Slam"), ("Intellect", "7 Arcane Intellect"),
        ("Flow", "8 Temporal Flow"), ("Surge", "9 Mana Surge"), ("Barrier", "10 Frost Barrier"), ("Blink", "11 Blink Away")]
BASIC_AT = [0.0, 0.9, 1.8]
BASIC_LEN = 3.6

# build the character moves
MS.clear()
for name, (strike, keys) in BASIC.items():
    MS[name] = {"Strike": strike, "Keys": keys}
for name, (style, cast, strikes, rel, length) in SKILLS.items():
    R = READY[style]
    keys = [idle(0.0, None), R(0.25)]
    if cast >= 0.9:
        wave = {"atk": dict(head=(0.55, 1.0, -0.05), grip=(0.90, 0.60, -0.30)), "buff": dict(head=(0.10, 1.0, 0.0), grip=(0.34, 0.66, -0.74)),
                "def": dict(head=(-1.0, 0.25, -0.10), grip=(0.80, 0.24, -0.75))}[style]
        keys.append(R((0.25 + cast) / 2, "inout", **wave))
    keys.append(R(cast, "inout"))
    keys += [dict(k, t=round(k["t"] + cast, 4)) for k in rel]
    MS[name] = {"Strike": cast + strikes[0], "Keys": keys}
G["warnings"].clear()
MOVES = G["build_moves"]()
WARN = list(G["warnings"])

START, BLOCK, t0 = {}, {}, 0.0
for sid, _ in LIST:
    dur = BASIC_LEN if sid == "Basic" else SKILLS[sid][1] + SKILLS[sid][4]
    START[sid], BLOCK[sid] = t0, dur
    t0 = round(t0 + dur, 4)
TOTAL = t0
IDLE0 = G["IDLE0"]
seq_keys = []


def push(key):
    if seq_keys and key["t"] <= seq_keys[-1]["t"] + 1e-3:
        seq_keys.pop()
    seq_keys.append(key)


for sid, _ in LIST:
    parts = [("B1", BASIC_AT[0]), ("B2", BASIC_AT[1]), ("B3", BASIC_AT[2])] if sid == "Basic" else [(sid, 0.0)]
    for name, off in parts:
        for i, k in enumerate(MOVES[name]["Keys"]):
            push(dict(k, t=round(START[sid] + off + k["t"], 4), ease="linear" if i == 0 else k["ease"]))
    push({"t": round(START[sid] + BLOCK[sid] - 0.04, 4), "ease": "linear", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE0.items()}})
SEQ = {"Strike": 0, "Keys": seq_keys}

T = G["T"]
_iwa = G["idle_world_at"]


def body_off(t):
    """warps are code in the game: Glacial Slam lands 14 studs ahead, Blink Away goes 15 studs back"""
    for sid, z in (("Slam", -14.0), ("Blink", 15.0)):
        cast = SKILLS[sid][1]
        a = START[sid] + cast + (0.04 if sid == "Slam" else 0.16)
        if a <= t < START[sid] + BLOCK[sid] - 0.05:
            return V((0, 0, z))
    return V((0, 0, 0))


V = Vector


def moved(spec, move, t):
    W = _iwa(spec, move, t)
    off = body_off(t)
    if off.length > 0:
        B = T(off.x, off.y, off.z)
        W = {k: B @ v for k, v in W.items()}
    return W


G["idle_world_at"] = moved
spec = G["IdleSpec"]("StaffReworkAll", "Mage staff rework", TOTAL, 1, G["staff_pose"], holdR=dict(G["IDLES"]["Staff"].holdR),
                     meshesR=("Staff",), camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
spec.ref_torso = None
G["build_idle_preview"](spec, SEQ)

scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, GY = G["PB"], G["to_bl"], G["GROUND_Y"]
for o in list(coll.objects):
    if o.name.endswith("Ground") or o.name.endswith("Camera"):
        bpy.data.objects.remove(o, do_unlink=True)

# ============================================================================================ effect kit (shared with the concepts)
helpers = open(os.path.join(SCR, "staff_rework_concepts.py"), encoding="utf-8").read()
helpers = helpers[helpers.index("def mat(name"):helpers.index("# ------------------------------------------------------------------ A: your staff")]
rng = random.Random(23)
UPV = V((0, 1, 0))
FW = V((0, 0, -1))
TARGET, R_, END, FIN, CAST, STRIKE = 16.0, 15.0, 3.0, 1.0, 1.0, 1.3
R = R_
FLOOR = V((0.0, GY + 0.1, -TARGET))
exec(helpers)
FEET = V((0.0, GY + 0.1, 0.0))
V0 = V((0, 0, 0))


def spot(dist, radius, end):
    """the globals Shock / Glacier read: where the ground effect is, how wide, when it must be gone"""
    global FLOOR, R, END, TARGET
    TARGET, R, END = dist, radius, end
    FLOOR = V((0.0, GY + 0.1, -dist))


def staff_tip(t_global):
    W = G["idle_world_at"](spec, SEQ, t_global)
    return (W["MountR"] @ T(0.0, 3.68, 0.0)).translation.copy()


def bell(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


class Ring:
    """a spell ring (B): outer band, broken inner band, star glyph, crystal teeth. normal = d"""

    def __init__(self, r, pts=6, skip=2, main=CYAN, glyph=CYAN, gems=True, thick=1.0):
        self.r = r
        self.outer = torus(r, (0.03 + r * 0.022) * thick, main, 40)
        self.inner = torus(r * 0.8, (0.02 + r * 0.01) * thick, BLUE, 40, gaps=6)
        self.glyph = star(r * 0.8, (0.015 + r * 0.01) * thick, glyph, pts, skip)
        self.gems = [crystal(0.25 + r * 0.17, 0.06 + r * 0.035) for _ in range(pts)] if gems else []

    def play(self, p, d, s, spin=0.0):
        M = along(p, d)
        put(self.outer, M @ Matrix.Rotation(spin, 4, "Y"), s)
        put(self.inner, M @ Matrix.Rotation(-spin * 1.6, 4, "Y"), s)
        put(self.glyph, M @ Matrix.Rotation(spin * 1.3, 4, "Y"), s)
        for j, o in enumerate(self.gems):
            a = j / len(self.gems) * math.tau + spin
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, M @ T(*(out * self.r * s)) @ along(V0, out), s)


class Prism:
    """a floating crystal with a white heart and a gold band (C). base = its lower tip, d = its axis"""

    def __init__(self, h, r=None):
        r = r or h * 0.15
        self.h = h
        self.p = [crystal(h, r, ICE, 6, 0.4), crystal(h * 1.07, r * 0.26, (WHITE,), 6, 0.45), torus(r * 1.35, r * 0.12, GOLD, 18)]

    def play(self, base, d, s, spin=0.0):
        d = d.normalized()
        put(self.p[0], along(base, d, spin), s)
        put(self.p[1], along(base - d * self.h * 0.035 * s, d), s)
        put(self.p[2], along(base + d * self.h * 0.5 * s, d, spin * 3), s)


class Burst:
    """impact: two short rings across the hit + shards thrown off"""

    def __init__(self, size, n=8):
        self.s = size
        self.a, self.b = torus(1.0, 0.09, WHITE, 28), torus(1.0, 0.06, CYAN, 28)
        self.bits = [(crystal(rng.uniform(0.5, 1.1) * size, 0.13 * size, (CYAN, WHITE, BLUE)), V((rng.uniform(-1, 1), rng.uniform(-0.4, 1), rng.uniform(-1, 1))).normalized()) for _ in range(n)]

    def play(self, t, t0, p, d=FW):
        on = t0 <= t < t0 + 0.45
        k = ramp(t, t0, t0 + 0.22)
        r = (0.3 + 2.0 * self.s * k) * (1 - ramp(t, t0 + 0.14, t0 + 0.3)) if on else 0.0
        put(self.a, along(p, d), r)
        put(self.b, along(p, d.orthogonal() + d * 0.4), r * 0.75)
        for o, u in self.bits:
            v = 1 - ramp(t, t0 + 0.18, t0 + 0.42) if on else 0.0
            put(o, along(p + u * (0.3 + 2.4 * self.s * ramp(t, t0, t0 + 0.35)), u), v)


class Circle:
    """the caster's casting circle at the feet + motes gathering on the staff crystal"""

    def __init__(self, motes=7):
        self.a, self.b, self.c = torus(3.0, 0.07, CYAN, 56), torus(2.5, 0.04, BLUE, 56, gaps=6), star(2.5, 0.04, BLUE, 6, 2)
        self.motes = [(crystal(0.55, 0.12, (CYAN, WHITE)), i / motes * math.tau, i * 0.13) for i in range(motes)]

    def play(self, t, cast, tg, centre=FEET):
        v = ramp(t, 0.1, 0.4) * (1 - ramp(t, cast + 0.15, cast + 0.5))
        put(self.a, at(centre, t * 0.8), v)
        put(self.b, at(centre, -t * 1.3), v)
        put(self.c, at(centre, t * 0.6), v * ramp(t, 0.3, cast))
        head = staff_tip(tg)
        for o, a, ph in self.motes:
            u = (t * 1.4 + ph) % 1.0
            s = ramp(u, 0, 0.15) * (1 - ramp(u, 0.8, 1.0)) * window(t, 0.15, cast + 0.2, 0.1, 0.1)
            aa = a + t * 4
            p = head + V((math.cos(aa), 0.5 * math.sin(aa * 0.7), math.sin(aa))) * (2.0 * (1 - u) + 0.15)
            put(o, along(p, head - p + V((0, 0.001, 0))), s)


class Dummies:
    def __init__(self, spots):
        self.items = []
        for x, z in spots:
            bm = bmesh.new()
            for cx, cy, cz, sx, sy, sz in ((0, 2.0, 0, 0.45, 4.0, 0.45), (0, 2.8, 0, 1.6, 1.8, 1.0), (0, 4.4, 0, 1.1, 1.1, 1.1), (0, 3.2, 0, 3.6, 0.4, 0.4)):
                res = bmesh.ops.create_cube(bm, size=1.0)
                bmesh.ops.transform(bm, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)), verts=res["verts"])
            self.items.append((obj(bm, STRAW), V((x, GY - 0.05, z))))

    def play(self, hits=(), t=0.0):
        for o, p in self.items:
            shake = sum(bell(t, h + 0.04, 0.05) for h in hits)
            put(o, at(p) @ Matrix.Rotation(0.16 * shake, 4, "X"))


STRAW = mat("STW_Straw", (0.35, 0.24, 0.08), 1.0)
ONE = ((0.0, -16.0),)
PACK = ((1.5, -15.0), (-5.5, -20.0), (6.5, -22.0), (-4.0, -27.0), (8.0, -13.0))
HITP = V((0.0, GY + 3.0, -16.0))


# ------------------------------------------------------------------------------------------ basic: a small ring at the crystal, a bolt
def fx_basic(tg0):
    strikes = [(BASIC_AT[0] + 0.26, 1.4), (BASIC_AT[1] + 0.26, 1.4), (BASIC_AT[2] + 0.44, 1.95)]
    dm = Dummies(ONE)
    shots = []
    for i, (s, size) in enumerate(strikes):
        rings = [Ring(0.8 * size, 6, 2, gems=False, thick=1.3)] + ([Ring(1.15, 6, 2, WHITE, WHITE, gems=True)] if i == 2 else [])
        bolt = [crystal(1.9 * size, 0.34 * size, ICE, 6, 0.55), crystal(1.1 * size, 0.15 * size, (WHITE,), 6, 0.55)]
        trail = helix(0.38 * size, 0.04, 2.6 * size, 1.2, 0.05 * size, CYAN)
        escorts = [crystal(1.1, 0.2, (CYAN, WHITE)) for _ in range(3)] if i == 2 else []
        shots.append((s, size, rings, bolt, trail, escorts, Burst(0.85 if i < 2 else 1.4, 7 if i < 2 else 13), staff_tip(tg0 + s)))
    spikes = Shock(3.6, 9, 1.8)

    def step(t, tg):
        spot(16.0, 3.6, BASIC_LEN - 0.2)
        dm.play([s + 0.2 for s, _ in strikes], t)
        for i, (s, size, rings, bolt, trail, escorts, hit, a) in enumerate(shots):
            d = (HITP - a).normalized()
            for j, ring_ in enumerate(rings):
                ring_.play(a + d * (0.5 + 1.7 * j), d, window(t, s - 0.14, s + 0.22, 0.08, 0.12) * (1 + 0.3 * bell(t, s + 0.02 * j, 0.04)), t * 5 * (1 - 2 * j))
            k = max(0.0, min(1.0, (t - s) / 0.2))
            v = 1.0 if s <= t < s + 0.2 else 0.0
            p = a.lerp(HITP, k)
            for j, o in enumerate(bolt):
                put(o, along(p - d * (1.3 - 0.4 * j) * size, d, t * 12), v)
            put(trail, along(p - d * 3.2 * size, d, -t * 22), v * ramp(t, s, s + 0.06))
            for j, o in enumerate(escorts):
                aa = j / 3 * math.tau + t * 20
                side = d.orthogonal().normalized()
                off = Matrix.Rotation(aa, 3, d) @ side * (1.0 * math.sin(math.pi * k) + 0.2)
                put(o, along(p + off - d * 0.8, d), v)
            hit.play(t, s + 0.2, HITP)
        spikes.play(t, strikes[2][0] + 0.2, 0.7)

    return step


# ------------------------------------------------------------------------------------------ 1 Aether Orb: grows through 3 rings, rings squeeze the target
def fx_orb(tg0):
    cast = SKILLS["Orb"][1]
    S = cast + 0.30
    hit = S + 0.45
    beats, fin = [hit, hit + 0.27, hit + 0.54], cast + 1.42
    dm, circle = Dummies(ONE), Circle()
    line = [(Ring(r, 6 + 2 * i, 2 + i % 2, CYAN, WHITE if i == 2 else CYAN), V((0.0, GY + 3.3, z))) for i, (r, z) in enumerate(((1.8, -3.6), (2.4, -6.4), (3.0, -9.4)))]
    orb = [crystal(2.6, 1.1, ICE, 7, 0.5), crystal(3.2, 0.55, (WHITE,), 6, 0.5)]
    petals = [crystal(2.0, 0.3, (BLUE, CYAN)) for _ in range(6)]
    orbit_ = [torus(1.5, 0.07, CYAN, 28), torus(1.8, 0.05, WHITE, 28, gaps=4)]
    squeeze = [Ring(2.6, 6, 2, CYAN, WHITE, gems=True) for _ in range(3)]
    bursts = [Burst(0.7), Burst(0.7), Burst(0.7), Burst(1.8, 18)]
    ground = Shock(5.5, 14, 2.8, (WHITE, CYAN))

    def step(t, tg):
        spot(16.0, 5.5, SKILLS["Orb"][4] + cast - 0.2)
        circle.play(t, cast, tg)
        dm.play(beats + [fin], t)
        for i, (ring_, p) in enumerate(line):
            born = 0.25 + 0.2 * i
            passed = S + 0.1 + 0.11 * i
            s = ramp(t, born, born + 0.2) * (1 + 0.35 * bell(t, passed, 0.05)) * (1 - ramp(t, passed + 0.2, passed + 0.4))
            ring_.play(p, FW, s, t * (2.0 if i % 2 else -2.0))
        mouth = staff_tip(tg0 + S)
        k = max(0.0, min(1.0, (t - S) / 0.45))
        p = mouth.lerp(HITP, k)
        size = 0.45 + 0.2 * ramp(t, S + 0.08, S + 0.14) + 0.25 * ramp(t, S + 0.19, S + 0.25) + 0.35 * ramp(t, S + 0.3, S + 0.36)
        v = size * ramp(t, cast - 0.3, S) * (1 - ramp(t, hit, hit + 0.05))
        if t < S:
            p = staff_tip(tg) + FW * 0.4
        for i, o in enumerate(orb):
            put(o, along(p - FW * (-1.3 - 0.3 * i) * v, FW, t * 9), v)
        for i, o in enumerate(petals):
            a = i / 6 * math.tau + t * 11
            out = V((math.cos(a), math.sin(a), 0))
            put(o, along(p + out * 0.8 * v, V((out.x * 0.5, out.y * 0.5, 1))), v)
        for i, o in enumerate(orbit_):
            put(o, at(p) @ Matrix.Rotation(t * 8 + i * 1.6, 4, "X") @ Matrix.Rotation(t * 5, 4, "Z"), v)
        for i, (ring_, b) in enumerate(zip(squeeze, beats)):
            d = (V((0, 1, 0)), V((0.9, 0.45, 0)), V((-0.9, 0.45, 0)))[i]
            k = ramp(t, b - 0.12, b + 0.04)
            s = window(t, b - 0.14, fin + 0.08, 0.05, 0.1) * (1.7 - 1.0 * k)
            ring_.play(HITP, d.normalized(), s, t * 6 * (-1) ** i)
        for b, burst_ in zip(beats + [fin], bursts):
            burst_.play(t, b, HITP)
        ground.play(t, fin, 0.7)

    return step


# ------------------------------------------------------------------------------------------ 2 Rime Needle: 3 rings over the shoulders, 3 needles, a frost bloom
def fx_needle(tg0):
    cast, strikes = SKILLS["Needle"][1], SKILLS["Needle"][2]
    shots = [cast + s for s in strikes]
    fin = shots[-1] + 0.45
    dm, circle = Dummies(ONE), Circle()
    posts = [V((3.0, GY + 5.8, -0.6)), V((0.2, GY + 8.2, 0.4)), V((-3.0, GY + 5.8, -0.6))]
    rings, needles, hits, stuck = [], [], [], []
    for i, p in enumerate(posts):
        rings.append(Ring(1.35, 6, 2, CYAN, WHITE))
        needles.append([crystal(4.2, 0.28, ICE, 6, 0.55), crystal(2.8, 0.1, (WHITE,), 6, 0.55), helix(0.45, 0.03, 3.0, 1.4, 0.045, CYAN)])
        hits.append(Burst(0.65))
        stuck.append(crystal(2.6, 0.22, ICE))
    flake = [torus(1.0, 0.04, WHITE, 36), star(1.0, 0.05, CYAN, 6, 3)]
    bloom = [(crystal(rng.uniform(1.8, 3.2), 0.32), V((math.cos(i / 12 * math.tau), rng.uniform(-0.4, 0.9), math.sin(i / 12 * math.tau))).normalized()) for i in range(12)]
    frost = [(crystal(0.6, 0.13, (CYAN, WHITE)), i / 8 * math.tau, i / 8) for i in range(8)]
    big = Burst(1.4, 14)

    def step(t, tg):
        spot(16.0, 4.0, SKILLS["Needle"][4] + cast - 0.2)
        circle.play(t, cast, tg)
        dm.play([s + 0.16 for s in shots] + [fin], t)
        end = BLOCK["Needle"] - 0.25
        for i, (p, s) in enumerate(zip(posts, shots)):
            d = (HITP - p).normalized()
            born = 0.2 + 0.18 * i
            kick = bell(t, s, 0.045)
            rings[i].play(p - d * 0.5 * kick, d, ramp(t, born, born + 0.2) * (1 + 0.3 * kick) * (1 - ramp(t, s + 0.18, s + 0.34)), t * 3)
            k = max(0.0, min(1.0, (t - s) / 0.16))
            tip = p.lerp(HITP + d * 0.9, k)
            v = ramp(t, s - 0.18, s) * (1 - ramp(t, s + 0.16, s + 0.17))
            put(needles[i][0], along(tip - d * 4.2, d, t * 14), v)
            put(needles[i][1], along(tip - d * 2.8, d), v)
            put(needles[i][2], along(tip - d * 6.4, d, -t * 20), v if t > s else 0.0)
            sv = (1 - ramp(t, fin, fin + 0.05)) if t >= s + 0.16 else 0.0
            put(stuck[i], along(HITP - d * 2.2, d), sv)
            hits[i].play(t, s + 0.16, HITP, d)
        k = ramp(t, fin, fin + 0.2)
        v = window(t, fin, fin + 0.8, 0.03, 0.3)
        for i, o in enumerate(flake):
            r = (0.6 + 3.4 * k) * v
            put(o, along(HITP, V((0.0, 0.35, 1.0))) @ Matrix.Rotation(t * (2 - 4 * i), 4, "Y"), r)
        for o, d in bloom:
            s = window(t, fin, fin + 0.75, 0.08, 0.25)
            put(o, along(HITP + d * 0.4, d), s)
        big.play(t, fin, HITP)
        for o, a, ph in frost:  # frostbite stays on the target
            u = (t * 0.8 + ph) % 1.0
            s = window(t, fin + 0.2, end, 0.2, 0.3) * (1 - ramp(u, 0.8, 1.0)) * ramp(u, 0, 0.2)
            put(o, at(V((math.cos(a + t) * 1.7, GY + 4.6 - 3.8 * u, -16.0 + math.sin(a + t) * 1.7)), t * 3), s)

    return step


# ------------------------------------------------------------------------------------------ 3 Ice Shackle: 3 prisms, light lines, they close into a cage
def fx_shackle(tg0):
    cast, strikes = SKILLS["Shackle"][1], SKILLS["Shackle"][2]
    beats, fin = [cast + s for s in strikes[:3]], cast + strikes[3]
    dm, circle = Dummies(ONE), Circle()
    angs = [math.radians(a) for a in (20, 160, 270)]
    prisms = [Prism(6.4, 0.75) for _ in range(3)]
    low = [rod(0.11, CYAN) for _ in range(3)]
    high = [rod(0.08, WHITE) for _ in range(3)]
    crown = [rod(0.07, CYAN) for _ in range(3)]
    marks = [torus(1.0, 0.06, WHITE, 24) for _ in range(3)]
    hits = [Burst(0.55, 6) for _ in range(3)]
    shard = [(crystal(rng.uniform(0.9, 1.9), 0.25), rng.random() * math.tau, rng.uniform(0.9, 2.0)) for _ in range(14)]
    big = Burst(1.5, 14)
    bind = [Ring(2.2, 6, 2, CYAN, WHITE, gems=False), Ring(1.7, 6, 2, WHITE, CYAN, gems=False)]

    def step(t, tg):
        spot(16.0, 4.0, BLOCK["Shackle"] - 0.2)
        circle.play(t, cast, tg)
        dm.play(beats + [fin], t)
        end = BLOCK["Shackle"] - 0.2
        close = ramp(t, fin - 0.08, fin + 0.04)
        gone = ramp(t, end - 0.2, end)
        foots, tops = [], []
        for i, (pr, b, a) in enumerate(zip(prisms, beats, angs)):
            out = V((math.cos(a), 0, math.sin(a)))
            foot = V((0, GY, -16.0)) + out * (4.0 - 1.2 * close)
            d = (V((0, 1, 0)) - out * 0.42 * close).normalized()
            fall = ramp(t, b - 0.14, b)
            p = foot + V((0, 12.0 * (1 - fall) - 0.7, 0))
            s = (1 - gone) if t >= b - 0.14 else 0.0
            pr.play(p, d, s, t * (6 * (1 - fall)))
            foots.append(foot + V((0, 0.15, 0)))
            tops.append(foot + V((0, -0.7, 0)) + d * 6.4)
            r = (0.8 + 2.0 * ramp(t, b, b + 0.2)) * window(t, b, b + 0.3, 0.02, 0.15)
            put(marks[i], at(foot + V((0, 0.2, 0))), r)
            hits[i].play(t, b, foot + V((0, 0.6, 0)), UPV)
        for i in range(3):
            j = (i + 1) % 3
            v = window(t, max(beats[i], beats[j]) + 0.03, end, 0.04, 0.2)
            link(low[i], foots[i], foots[j], ramp(t, max(beats[i], beats[j]), max(beats[i], beats[j]) + 0.15), v)
            link(high[i], tops[i], tops[j], ramp(t, fin, fin + 0.12), window(t, fin, end, 0.04, 0.2))
            link(crown[i], tops[i], V((0, GY + 8.2, -16.0)), ramp(t, fin + 0.04, fin + 0.18), window(t, fin + 0.04, end, 0.04, 0.2))
        for o, a, r in shard:
            s = ramp(t, fin, fin + 0.1) * (1 - gone) if t >= fin else 0.0
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, along(V((0, GY - 0.3, -16.0)) + out * r, V((-out.x * 0.3, 1, -out.z * 0.3))), s)
        for i, ring_ in enumerate(bind):  # the stun reads on the body
            ring_.play(V((0, GY + 1.6 + 2.2 * i, -16.0)), UPV, window(t, fin, end, 0.1, 0.2), t * (3 - 6 * i))
        big.play(t, fin, HITP)

    return step


# ------------------------------------------------------------------------------------------ 4 Arcane Comet: the approved B look
def fx_comet(tg0):
    cast = SKILLS["Comet"][1]
    S = cast + 0.30
    b1, b2, b3, fin = S + 0.1, S + 0.45, S + 0.8, S + 1.25
    dm, circle = Dummies(PACK), Circle()
    area = [torus(15.0, 0.09, CYAN, 72), torus(12.9, 0.05, BLUE, 72, gaps=6), star(12.9, 0.05, BLUE, 12, 5)]
    levels = [(19.0, 7.5, b1, 6, 2), (13.0, 6.0, b2, 8, 3), (7.0, 4.6, b3, 5, 2)]
    rings = [Ring(r, pts, skip, CYAN, WHITE if i == 1 else CYAN) for i, (h, r, _, pts, skip) in enumerate(levels)]
    flares = [torus(r * 1.18, 0.06, WHITE, 48, gaps=4) for (h, r, *_x) in levels]
    heads = [crystal(4.2, 1.2, ICE, 6, 0.5), crystal(2.6, 0.55, (WHITE,), 6, 0.5)]
    fins = [crystal(5.0, 0.6, (BLUE, CYAN)) for _ in range(5)]
    tails = [helix(1.5, 0.05, 9.0, 1.3, 0.14, m, i * 2.09) for i, m in enumerate((CYAN, WHITE, BLUE))]
    waves = [Shock(4.5, 8, 1.8), Shock(8.0, 12, 2.2), Shock(11.5, 16, 2.6)]
    final = Shock(15.0, 26, 4.2, (WHITE, CYAN, BLUE))
    glacier = Glacier(8.0)
    tethers = [rod(0.07, WHITE) for _ in range(6)]

    def step(t, tg):
        spot(19.0, 15.0, BLOCK["Comet"] - 0.2)
        circle.play(t, cast, tg)
        dm.play([b1, b2, b3, fin], t)
        v = ramp(t, 0.15, 0.5) * (1 - ramp(t, END - 0.35, END))
        k = ramp(t, 0.15, cast)
        for i, o in enumerate(area):
            s = v * (0.35 + 0.65 * k if i == 0 else k) * (1 - ramp(t, fin, fin + 0.3) if i == 2 else 1)
            put(o, at(FLOOR, t * (0.5, -0.8, 0.35)[i]), s)
        for i, ((h, r, beat, pts, skip), ring_, flare) in enumerate(zip(levels, rings, flares)):
            born = 0.35 + i * 0.3
            hitk = bell(t, beat, 0.07)
            fall = ramp(t, fin, fin + 0.2)
            grow = 1 + 0.22 * hitk + fall * (15.0 / r * (1 - 0.22 * i) - 1)
            c = V((0, GY + h * (1 - fall) + 0.2 * (i + 1) * fall, -19.0))
            s = ramp(t, born, born + 0.22) * (1 - ramp(t, fin + 0.25, fin + 0.6))
            ring_.play(c, UPV, s * grow, t * (0.7 + i * 0.3))
            fl = window(t, beat, beat + 0.3, 0.02, 0.2)
            put(flare, at(c), fl * (1 + 0.8 * ramp(t, beat, beat + 0.25)))
        keys = [(S - 0.05, 27.0), (b1, 19.0), (b2, 13.0), (b3, 7.0), (fin - 0.18, 6.2), (fin, 0.5)]
        y = G["curve_at"](keys, max(t, S - 0.05))
        size = 0.55 + 0.2 * ramp(t, b1, b1 + 0.06) + 0.25 * ramp(t, b2, b2 + 0.06) + 0.35 * ramp(t, b3, b3 + 0.3)
        v = window(t, S - 0.1, fin + 0.06, 0.08, 0.05) * size
        p = V((0, GY + y, -19.0))
        for i, o in enumerate(heads):
            put(o, at(p + V((0, (-2.1, -1.3)[i] * size, 0)), t * 5), v)
        for i, o in enumerate(fins):
            a = i / 5 * math.tau + t * 5
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, along(p + out * 0.9 * size, V((out.x * 0.35, 1, out.z * 0.35))), v)
        for o in tails:
            put(o, at(p, -t * 9), v)
        for b, w in zip((b1, b2, b3), waves):
            w.play(t, b, fin - b + 0.1)
        for i, o in enumerate(tethers):
            a = i / 6 * math.tau
            s = window(t, b3, fin, 0.08, 0.06)
            link(o, V((math.cos(a) * 4.6, GY + 7.0, -19.0 + math.sin(a) * 4.6)), on_circle(a, 12.9, 0.1), ramp(t, b3, b3 + 0.25), s)
        final.play(t, fin, END - fin - 0.45)
        glacier.play(t, fin + 0.02)

    return step


# ------------------------------------------------------------------------------------------ 5 Blizzard: prisms hang round the area, a sky ring pours the storm
def fx_blizzard(tg0):
    cast = SKILLS["Blizzard"][1]
    S = cast + 0.40
    waves_t = [S, S + 0.34, S + 0.68, S + 1.02]
    fin = cast + 1.62
    dm, circle = Dummies(PACK), Circle()
    area = [torus(15.0, 0.09, CYAN, 72), torus(12.9, 0.05, BLUE, 72, gaps=6)]
    sky = [Ring(11.0, 6, 2, CYAN, WHITE, thick=0.8), Ring(6.5, 12, 5, WHITE, CYAN, gems=False)]
    prisms = [Prism(4.2) for _ in range(6)]
    drops = []
    for w in waves_t:
        group = []
        for _ in range(18):
            a, r = rng.random() * math.tau, math.sqrt(rng.random()) * 13.5
            group.append((crystal(rng.uniform(1.6, 2.8), 0.24, (CYAN, WHITE, BLUE), 5, 0.6), a, r, rng.random() * 0.16, torus(1.0, 0.07, CYAN, 16)))
        drops.append((w, group))
    gusts = [helix(13.0 - 2.5 * i, 8.0 - 1.5 * i, 4.5 + i, 0.8, 0.12, (WHITE, CYAN, BLUE)[i], i * 2.09) for i in range(3)]
    flakes = [(crystal(0.7, 0.16, (WHITE, CYAN)), rng.random() * math.tau, rng.uniform(2.0, 14.0), rng.random()) for _ in range(46)]
    edges = [rod(0.13, CYAN) for _ in range(6)]
    final = Shock(15.0, 30, 3.6, (WHITE, CYAN, BLUE))
    stand = [Shock(r, n, h) for r, n, h in ((5.0, 8, 3.0), (10.0, 12, 2.6))]

    def foot(i):
        return on_circle(i / 6 * math.tau + math.pi / 6, 12.5, 0.12)

    def step(t, tg):
        spot(19.0, 15.0, BLOCK["Blizzard"] - 0.2)
        circle.play(t, cast, tg)
        dm.play(waves_t + [fin], t)
        v = ramp(t, 0.15, 0.5) * (1 - ramp(t, END - 0.35, END))
        for i, o in enumerate(area):
            put(o, at(FLOOR, t * (0.5, -0.8)[i]), v * (0.35 + 0.65 * ramp(t, 0.15, cast)))
        drop_k = ramp(t, fin - 0.12, fin + 0.04)
        for i, ring_ in enumerate(sky):
            born = 0.5 + 0.35 * i
            s = ramp(t, born, born + 0.35) * (1 - ramp(t, fin, fin + 0.25))
            punch_ = sum(bell(t, w, 0.07) for w in waves_t)
            ring_.play(V((0, GY + 17.0 + 1.6 * i - 15.0 * drop_k, -19.0)), UPV, s * (1 + 0.12 * punch_), t * (1.6 if i else -1.0))
        for i, pr in enumerate(prisms):
            born = 0.25 + i * 0.1
            k = ramp(t, born, born + 0.5)
            a = i / 6 * math.tau + math.pi / 6
            hang = on_circle(a, 12.5, 8.0 + 0.5 * math.sin(t * 3 + i))
            p = staff_tip(tg).lerp(hang, k)
            p = p.lerp(foot(i) + V((0, -0.9, 0)), ramp(t, fin - 0.1, fin))
            s = (0.25 + 0.75 * k) * (1 - ramp(t, END - 0.3, END)) if t >= born else 0.0
            pr.play(p, V((0, 1, 0)), s, t * 2)
        for w, group in drops:
            for o, a, r, delay, mark in group:
                land = w + delay + 0.22
                k = (t - (w + delay)) / 0.22
                s = 1.0 if 0 <= k < 1 else 0.0
                start = on_circle(a + 0.5, r * 0.6, 16.0)
                goal = on_circle(a, r, 0.0)
                d = (goal - start).normalized()
                put(o, along(start.lerp(goal, max(0.0, min(1.0, k))) - d * 2.0, d), s)
                m = window(t, land, land + 0.26, 0.02, 0.16)
                put(mark, at(goal + V((0, 0.15, 0))), (0.3 + 1.2 * ramp(t, land, land + 0.2)) * m)
        for i, o in enumerate(gusts):
            s = window(t, S - 0.1, fin + 0.1, 0.3, 0.3)
            put(o, at(FLOOR + V((0, 0.6 + 1.5 * i, 0)), -t * (4.5 + i)), s)
        for o, a, r, ph in flakes:
            u = (t * 0.7 + ph) % 1.0
            s = window(t, S - 0.2, END - 0.2, 0.3, 0.3) * ramp(u, 0, 0.15) * (1 - ramp(u, 0.85, 1.0))
            aa = a + t * 2.6
            put(o, at(on_circle(aa, r, 11.0 * (1 - u)), t * 5) @ Matrix.Rotation(0.7, 4, "X"), s)
        for i, o in enumerate(edges):
            s = window(t, fin, END - 0.1, 0.04, 0.3)
            link(o, foot(i), foot((i + 2) % 6), ramp(t, fin, fin + 0.18), s)
        for i, sh in enumerate(stand):
            sh.play(t, waves_t[1 + i * 2], END - waves_t[1 + i * 2] - 0.45)
        final.play(t, fin, END - fin - 0.45)

    return step


# ------------------------------------------------------------------------------------------ 6 Glacial Slam: warp through a ring, slam, the C burst round you
def fx_slam(tg0):
    cast = SKILLS["Slam"][1]
    warp, S = cast + 0.04, cast + 0.42
    beats, fin = [S, S + 0.18, S + 0.36], S + 0.62
    LAND = 14.0
    dm, circle = Dummies(((5.0, -17.0), (-6.0, -12.0), (3.0, -23.0), (-4.0, -21.0), (9.0, -9.0))), Circle()
    gates = [Ring(3.2, 8, 3, CYAN, WHITE), Ring(3.2, 8, 3, WHITE, CYAN)]
    streak = [rod(0.1, WHITE) for _ in range(5)]
    prisms = [Prism(5.2, 0.8) for _ in range(6)]
    order = {0: beats[0], 3: beats[0], 1: beats[1], 4: beats[1], 2: beats[2], 5: beats[2]}
    marks = [torus(1.0, 0.07, WHITE, 24) for _ in range(6)]
    edges = [rod(0.13, CYAN) for _ in range(6)]
    spokes = [rod(0.1, WHITE) for _ in range(6)]
    first = Shock(5.0, 10, 2.4, (WHITE, CYAN))
    final = Shock(15.0, 30, 4.8, (WHITE, CYAN, BLUE))
    frozen = [Ring(2.1, 6, 2, CYAN, WHITE, gems=False) for _ in range(5)]
    ice = [[(crystal(rng.uniform(1.2, 2.4), 0.3), rng.random() * math.tau) for _ in range(4)] for _ in range(5)]
    hit = Burst(1.8, 16)

    def foot(i):
        return on_circle(i / 6 * math.tau, 8.0, 0.12)

    def step(t, tg):
        spot(LAND, 15.0, BLOCK["Slam"] - 0.2)
        circle.play(t, cast, tg)
        dm.play(beats + [fin], t)
        for i, ring_ in enumerate(gates):
            z = -1.6 if i == 0 else -LAND + 1.2
            born = cast - 0.4 + 0.2 * i
            s = window(t, born, warp + 0.22 + 0.15 * i, 0.15, 0.15)
            ring_.play(V((0, GY + 3.2, z)), FW, s, t * (4 - 8 * i))
        for i, o in enumerate(streak):
            y = GY + 0.8 + i * 1.1
            s = window(t, warp, warp + 0.2, 0.02, 0.14)
            link(o, V(((i % 3 - 1) * 0.8, y, -1.6)), V(((i % 3 - 1) * 0.8, y, -LAND + 1.2)), ramp(t, warp - 0.02, warp + 0.06), s)
        hit.play(t, S, V((0, GY + 0.8, -LAND - 1.6)), UPV)
        first.play(t, S, END - S - 0.45)
        for i, pr in enumerate(prisms):
            b = order[i]
            a = i / 6 * math.tau
            out = V((math.cos(a), 0, math.sin(a)))
            up = ramp(t, b - 0.02, b + 0.1)
            s = (1 - ramp(t, END - 0.35, END)) * ramp(t, b - 0.02, b + 0.04) if t >= b - 0.02 else 0.0
            pr.play(foot(i) + V((0, -5.5 + 4.7 * up, 0)), V((out.x * 0.32, 1, out.z * 0.32)), s, i)
            r = (0.8 + 3.0 * ramp(t, b, b + 0.22)) * window(t, b, b + 0.34, 0.02, 0.18)
            put(marks[i], at(foot(i)), r)
            link(spokes[i], FLOOR + V((0, 0.1, 0)), foot(i), ramp(t, b - 0.08, b), window(t, b - 0.08, END - 0.2, 0.03, 0.3))
            j = (i + 2) % 6
            born = max(order[i], order[j]) + 0.03
            link(edges[i], foot(i), foot(j), ramp(t, born, born + 0.14), window(t, born, END - 0.15, 0.03, 0.3))
        final.play(t, fin, END - fin - 0.45)
        for n, ((o, p), ring_, shards) in enumerate(zip(dm.items, frozen, ice)):  # stunned enemies are iced
            v = window(t, fin + 0.08, END, 0.12, 0.25)
            ring_.play(p + V((0, 2.6, 0)), UPV, v, t * 2 + n)
            for c, a in shards:
                out = V((math.cos(a), 0, math.sin(a)))
                put(c, along(p + out * 1.3, V((-out.x * 0.25, 1, -out.z * 0.25))), v)

    return step


# ------------------------------------------------------------------------------------------ buffs: emblem flat to the screen, nothing flies away from the body
EMBLEMS = []


def emblem(symbol):
    pivot = bpy.data.objects.new("STW_EmblemPivot_%d" % len(EMBLEMS), None)
    coll.objects.link(pivot)
    pivot.location = to_bl(T(0, GY + 10.6, 0)).translation
    con = pivot.constraints.new("COPY_ROTATION")
    EMBLEMS.append((pivot, con))

    def flat(polys, m, depth, spin=0.0):
        bm = bmesh.new()
        for poly in polys:
            a = [bm.verts.new((x, y, 0.0)) for x, y in poly]
            b = [bm.verts.new((x, y, 0.04)) for x, y in poly]
            bm.faces.new(a[::-1])
            bm.faces.new(b)
            for i in range(len(poly)):
                j = (i + 1) % len(poly)
                bm.faces.new([a[i], a[j], b[j], b[i]])
        _n[0] += 1
        me = bpy.data.meshes.new("STW_E%d" % _n[0])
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

    def bar(x0, y0, x1, y1, w):
        d = Vector((x1 - x0, y1 - y0))
        n = Vector((-d.y, d.x)).normalized() * w
        return [(x0 + n.x, y0 + n.y), (x1 + n.x, y1 + n.y), (x1 - n.x, y1 - n.y), (x0 - n.x, y0 - n.y)]

    def chevron(cx, cy, s):
        return [bar(cx - s, cy - s * 0.6, cx, cy, 0.07), bar(cx, cy, cx + s, cy - s * 0.6, 0.07)]

    disc = [[(0, 0), (math.cos(i / 32 * math.tau) * 1.75, math.sin(i / 32 * math.tau) * 1.75),
             (math.cos((i + 1) / 32 * math.tau) * 1.75, math.sin((i + 1) / 32 * math.tau) * 1.75)] for i in range(32)]
    parts = [flat(disc, NIGHT, -0.12), flat(arc(1.82, 1.96, 0, math.tau, 56), CYAN, 0.0, 0.0),
             flat(arc(1.52, 1.66, 0.4, 3.5), WHITE, 0.03, -2.0), flat(arc(1.28, 1.4, -1.0, 2.1), BLUE, 0.04, 2.6)]
    if symbol == "intellect":
        gem = [(0, 1.2), (0.7, 0.3), (0.45, -0.65), (0, -1.15), (-0.45, -0.65), (-0.7, 0.3)]
        star4 = [((0.62 if k % 2 == 0 else 0.16) * math.cos(math.pi / 2 + k * math.pi / 4), 0.05 + (0.62 if k % 2 == 0 else 0.16) * math.sin(math.pi / 2 + k * math.pi / 4)) for k in range(8)]
        parts += [flat([gem], CYAN, 0.08), flat([star4], WHITE, 0.14),
                  flat(chevron(-1.05, 0.35, 0.25) + chevron(-1.05, -0.05, 0.25) + chevron(1.05, 0.35, 0.25) + chevron(1.05, -0.05, 0.25), WHITE, 0.12)]
    elif symbol == "flow":
        hands = [bar(0, 0, 0, 0.75, 0.08), bar(0, 0, 0.48, -0.28, 0.08)]
        head_ = [(-0.9, -0.45), (-1.28, -0.2), (-0.84, -0.02)]
        parts += [flat(arc(0.78, 0.9, 0, math.tau, 40), CYAN, 0.08), flat(hands, WHITE, 0.14),
                  flat(arc(1.02, 1.14, math.radians(-200), math.radians(70), 36) + [head_], WHITE, 0.12, -1.5)]
    else:
        drop_ = [(0, 1.15)] + [(0.7 * math.cos(math.radians(35 - k * 250 / 20)), -0.28 + 0.7 * math.sin(math.radians(35 - k * 250 / 20))) for k in range(21)]
        star4 = [((0.4 if k % 2 == 0 else 0.1) * math.cos(math.pi / 2 + k * math.pi / 4), -0.3 + (0.4 if k % 2 == 0 else 0.1) * math.sin(math.pi / 2 + k * math.pi / 4)) for k in range(8)]
        arrows = []
        for x in (-1.1, 1.1):
            arrows += [bar(x, -0.45, x, 0.2, 0.08), [(x - 0.26, 0.15), (x + 0.26, 0.15), (x, 0.55)]]
        parts += [flat([drop_], CYAN, 0.08), flat([star4], WHITE, 0.14), flat(arrows, WHITE, 0.12)]
    born = [False]

    def play(t, t0, t1):
        f = C.frame
        if not born[0]:
            born[0] = True
            if C.start > 0:
                for o, _ in parts:
                    o.hide_viewport = o.hide_render = True
                    o.keyframe_insert("hide_viewport", frame=0)
                    o.keyframe_insert("hide_render", frame=0)
        v = window(t, t0, t1, 0.12, 0.25) * (1 + 0.45 * bell(t, t0 + 0.12, 0.08))
        for o, spin in parts:
            o.hide_viewport = o.hide_render = v < 0.02
            o.keyframe_insert("hide_viewport", frame=f)
            o.keyframe_insert("hide_render", frame=f)
            o.scale = (v * 0.85, v * 0.85, 1)
            o.rotation_euler = (0, 0, spin * t)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    return play


def fx_intellect(tg0):
    cast = SKILLS["Intellect"][1]
    S = cast + 0.35
    circle, em = Circle(), emblem("intellect")
    crown = Ring(1.5, 8, 3, CYAN, WHITE)
    halo = Ring(2.2, 6, 2, WHITE, CYAN, gems=False)
    feet = Ring(2.8, 6, 2, CYAN, BLUE, gems=False)
    mind = [(crystal(0.75, 0.16, (CYAN, WHITE)), i / 5 * math.tau) for i in range(5)]

    def step(t, tg):
        circle.play(t, cast, tg)
        end = BLOCK["Intellect"] - 0.15
        v = window(t, S - 0.1, end, 0.18, 0.3)
        rise = ramp(t, S - 0.25, S + 0.1)
        crown.play(V((0, GY + 0.4 + 5.7 * rise, 0)), UPV, v * (1.5 - 0.5 * rise + 0.3 * bell(t, S + 0.1, 0.08)), t * 1.4)
        halo.play(V((0, GY + 7.2, 0)), UPV, window(t, S + 0.05, end, 0.2, 0.3) * 0.6, -t * 2)
        feet.play(V((0, GY + 0.15, 0)), UPV, window(t, S - 0.2, end, 0.15, 0.3), -t)
        for o, a in mind:  # small crystals circle the head
            aa = a + t * 2.4
            put(o, at(V((math.cos(aa) * 1.7, GY + 5.0 + 0.2 * math.sin(aa * 2), math.sin(aa) * 1.7)), aa), v)
        em(t, S, end)

    return step


def fx_flow(tg0):
    cast = SKILLS["Flow"][1]
    S = cast + 0.45
    circle, em = Circle(), emblem("flow")
    dials = [torus(2.7, 0.09, CYAN, 56), torus(2.3, 0.07, WHITE, 56)]
    ticks = [[rod(0.07 if i % 3 == 0 else 0.04, CYAN if k == 0 else WHITE) for i in range(12)] for k in range(2)]
    hands = [rod(0.09, WHITE), rod(0.12, CYAN)]
    face = [torus(3.4, 0.07, CYAN, 56), torus(2.9, 0.04, BLUE, 56, gaps=5)]
    wheel = [crystal(0.8, 0.17, (CYAN, WHITE)) for _ in range(4)]

    def step(t, tg):
        circle.play(t, cast, tg)
        end = BLOCK["Flow"] - 0.15
        v = window(t, S - 0.15, end, 0.2, 0.3)
        for k, o in enumerate(dials):
            spin = t * (2.6 if k == 0 else -3.8)
            M = at(V((0, GY + 2.0 + 2.0 * k, 0))) @ Matrix.Rotation(0.28 * (1 - 2 * k), 4, "X" if k == 0 else "Z") @ Matrix.Rotation(spin, 4, "Y")
            put(o, M, v)
            rr = (2.7, 2.3)[k]
            for i, tick in enumerate(ticks[k]):
                a = i / 12 * math.tau
                out = V((math.cos(a), 0, math.sin(a)))
                put(tick, M @ along(out * (rr - (0.55 if i % 3 == 0 else 0.3)), out), v, (0.55 if i % 3 == 0 else 0.3) * v, v)
        for i, o in enumerate(face):
            put(o, at(V((0, GY + 0.12, 0)), t * (1 - 2 * i)), v)
        for i, o in enumerate(hands):
            a = -t * (9.0 if i == 0 else 3.0)
            link(o, V((0, GY + 0.2, 0)), V((math.cos(a) * (3.2 - i), GY + 0.2, math.sin(a) * (3.2 - i))), 1.0, v)
        for i, o in enumerate(wheel):
            a = i / 4 * math.tau + t * 5
            put(o, at(V((math.cos(a) * 3.0, GY + 3.0 + 1.2 * math.sin(a), math.sin(a) * 3.0)), a), v)
        em(t, S, end)

    return step


def fx_surge(tg0):
    cast = SKILLS["Surge"][1]
    S = cast + 0.35
    circle, em = Circle(), emblem("surge")
    prisms = [Prism(1.9, 0.35) for _ in range(3)]
    lines = [rod(0.07, CYAN) for _ in range(3)]
    beads = [[crystal(0.7, 0.2, (WHITE, CYAN), 6, 0.5) for _ in range(3)] for _ in range(3)]
    pools = [torus(1.0, 0.06, CYAN, 40) for _ in range(3)]

    def step(t, tg):
        circle.play(t, cast, tg)
        end = BLOCK["Surge"] - 0.15
        v = window(t, S - 0.2, end, 0.2, 0.3)
        chest = V((0, GY + 3.0, 0))
        for i, pr in enumerate(prisms):
            a = i / 3 * math.tau + t * 2.0
            p = V((math.cos(a) * 3.2, GY + 3.2 + 0.4 * math.sin(t * 3 + i * 2), math.sin(a) * 3.2))
            pr.play(p, V((0, 1, 0)), v, t * 3)
            mid = p + V((0, 0.9, 0))
            link(lines[i], mid, chest, ramp(t, S - 0.1, S + 0.15), v)
            for j, o in enumerate(beads[i]):  # mana running IN along the line
                u = (t * 1.5 + j / 3 + i / 9) % 1.0
                s = v * ramp(u, 0, 0.15) * (1 - ramp(u, 0.8, 1.0)) if t > S else 0.0
                put(o, along(mid.lerp(chest, u), chest - mid), s)
        for i, o in enumerate(pools):  # rings closing toward the feet
            u = (t * 0.9 + i / 3) % 1.0
            put(o, at(V((0, GY + 0.14, 0))), (4.2 - 3.4 * u) * v * ramp(u, 0, 0.15) * (1 - ramp(u, 0.85, 1.0)))
        em(t, S, end)

    return step


def fx_barrier(tg0):
    cast = SKILLS["Barrier"][1]
    S = cast + 0.34
    circle = Circle()
    dm = Dummies(((1.0, -7.0),))
    prisms = [Prism(5.0, 0.55) for _ in range(6)]
    rails = [[rod(0.09 if k else 0.07, CYAN if k < 2 else WHITE) for _ in range(6)] for k in range(3)]
    cross = [rod(0.05, BLUE) for _ in range(12)]
    foot = Ring(4.2, 6, 2, CYAN, WHITE, gems=False)
    top = Ring(1.4, 6, 2, WHITE, CYAN, gems=False)
    block = Burst(0.9, 8)
    flash = [rod(0.2, WHITE) for _ in range(6)]

    def step(t, tg):
        circle.play(t, cast, tg)
        end = BLOCK["Barrier"] - 0.15
        brk = end - 0.55  # preview: the shield is used up
        dm.play((), t)
        up = ramp(t, S - 0.06, S + 0.2)
        fly = ramp(t, brk, brk + 0.4)
        lows, mids, highs = [], [], []
        for i, pr in enumerate(prisms):
            a = i / 6 * math.tau + t * 0.35
            out = V((math.cos(a), 0, math.sin(a)))
            base = V((0, GY - 5.0 + 5.2 * up, 0)) + out * (4.0 + 5.0 * fly) + V((0, 3.0 * fly, 0))
            d = (V((0, 1, 0)) - out * 0.22 + out * 1.2 * fly).normalized()
            pr.play(base, d, (1 - fly) if t >= S - 0.06 else 0.0, t)
            lows.append(base + d * 0.6)
            mids.append(base + d * 2.8)
            highs.append(base + d * 5.0)
        apex = V((0, GY + 7.6, 0))
        v = window(t, S + 0.1, brk + 0.05, 0.06, 0.08)
        hurt = bell(t, S + 0.9, 0.06)
        for i in range(6):
            j = (i + 1) % 6
            for k, row in enumerate((lows, mids, highs)):
                link(rails[k][i], row[i], row[j], ramp(t, S + 0.08 + 0.05 * k, S + 0.2 + 0.05 * k), v * (1 + 1.5 * hurt))
            link(cross[i], lows[i], mids[j], ramp(t, S + 0.15, S + 0.3), v)
            link(cross[6 + i], mids[i], highs[j], ramp(t, S + 0.2, S + 0.35), v)
            link(flash[i], highs[i], apex, ramp(t, S + 0.22, S + 0.34), v * 0.35)
        foot.play(V((0, GY + 0.14, 0)), UPV, window(t, S - 0.1, brk + 0.3, 0.15, 0.25), t * 0.8)
        top.play(apex, UPV, v, -t * 2)
        block.play(t, S + 0.9, V((0.4, GY + 3.2, -3.9)), V((0, 0, -1)))

    return step


def fx_blink(tg0):
    cast = SKILLS["Blink"][1]
    S = cast + 0.16
    circle = Circle(5)
    dm = Dummies(((0.0, -4.5),))
    gates = [Ring(3.0, 8, 3, CYAN, WHITE), Ring(3.0, 8, 3, WHITE, CYAN)]
    streak = [rod(0.09, WHITE) for _ in range(5)]
    left = [Prism(3.6, 0.5) for _ in range(3)]
    pops = [Burst(0.9, 10), Burst(0.9, 10)]
    marks = [torus(1.0, 0.07, CYAN, 36) for _ in range(2)]

    def step(t, tg):
        circle.play(t, cast, tg)
        dm.play((), t)
        end = BLOCK["Blink"] - 0.1
        for i, ring_ in enumerate(gates):
            z = 1.4 if i == 0 else 15.0 - 1.4
            born = cast - 0.15 + 0.1 * i
            ring_.play(V((0, GY + 3.1, z)), FW, window(t, born, S + 0.35 + 0.15 * i, 0.12, 0.2), t * (5 - 10 * i))
        for i, o in enumerate(streak):
            y = GY + 0.8 + i * 1.1
            link(o, V(((i % 3 - 1) * 0.8, y, 1.4)), V(((i % 3 - 1) * 0.8, y, 13.6)), ramp(t, S - 0.03, S + 0.07), window(t, S - 0.03, S + 0.24, 0.02, 0.16))
        for i, pr in enumerate(left):  # three shards stay where you stood
            a = i / 3 * math.tau + 0.5
            out = V((math.cos(a), 0, math.sin(a)))
            s = ramp(t, S, S + 0.1) * (1 - ramp(t, end - 0.3, end)) if t >= S else 0.0
            pr.play(out * 1.5 + V((0, GY - 0.5, 0)), V((out.x * 0.35, 1, out.z * 0.35)), s, i)
        pops[0].play(t, S, V((0, GY + 3.0, 0)), UPV)
        pops[1].play(t, S + 0.04, V((0, GY + 3.0, 15.0)), UPV)
        for i, o in enumerate(marks):
            r = (0.8 + 3.2 * ramp(t, S, S + 0.3)) * window(t, S, S + 0.4, 0.02, 0.2)
            put(o, at(V((0, GY + 0.15, 15.0 * i))), r)

    return step


FX = {"Basic": fx_basic, "Orb": fx_orb, "Needle": fx_needle, "Shackle": fx_shackle, "Comet": fx_comet, "Blizzard": fx_blizzard,
      "Slam": fx_slam, "Intellect": fx_intellect, "Flow": fx_flow, "Surge": fx_surge, "Barrier": fx_barrier, "Blink": fx_blink}
SPANS = {}
for sid, _ in LIST:
    a = int(round(START[sid] * FPS))
    b = int(round((START[sid] + BLOCK[sid]) * FPS))
    SPANS[sid] = (a, b - 1)
    C.start, C.frame = a, a
    before = set(o.name for o in coll.objects)
    step = FX[sid](START[sid])
    for f in range(a, b):
        C.frame = f
        step((f - a) / FPS, f / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b)
            o.keyframe_insert("hide_render", frame=b)
scn.timeline_markers.clear()
for sid, label in LIST:
    scn.timeline_markers.new(label, frame=SPANS[sid][0])

me = bpy.data.meshes.new("STW_Floor2")
me.from_pydata([tuple(PB @ V(p)) for p in ((-30, 0, 30), (30, 0, 30), (30, 0, -44), (-30, 0, -44))], [], [(0, 1, 2, 3)])
me.materials.append(mat("STW_Ground", (0.04, 0.055, 0.07), 1.0))
floor_ob = bpy.data.objects.new("STW_Floor2", me)
coll.objects.link(floor_ob)
floor_ob.matrix_world = to_bl(T(0, GY - 0.02, 0))

p0 = to_bl(T(0, GY, 0)).translation
fwd = (to_bl(T(0, GY, -10)).translation - p0).normalized()
side = fwd.cross(V((0, 0, 1))).normalized()
up = V((0, 0, 1))


def camera(name, loc, look_, lens):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (look_ - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    return cam


CAMS = {
    # (view, distance class)
    ("side", "wide"): camera("STA_SideWide", p0 + fwd * 10 + side * 68 + up * 25, p0 + fwd * 10 + up * 10.0, 36),
    ("game", "wide"): camera("STA_GameWide", p0 - fwd * 33 + side * 21 + up * 33, p0 + fwd * 14 + up * 6.0, 32),
    ("side", "mid"): camera("STA_SideMid", p0 + fwd * 8 + side * 42 + up * 14, p0 + fwd * 8 + up * 4.5, 36),
    ("game", "mid"): camera("STA_GameMid", p0 - fwd * 24 + side * 15 + up * 21, p0 + fwd * 8 + up * 3.0, 34),
    ("side", "slam"): camera("STA_SideSlam", p0 + fwd * 11 + side * 48 + up * 20, p0 + fwd * 11 + up * 3.0, 36),
    ("game", "slam"): camera("STA_GameSlam", p0 - fwd * 20 + side * 19 + up * 30, p0 + fwd * 13 + up * 1.5, 36),
    ("side", "back"): camera("STA_SideBack", p0 - fwd * 6 + side * 52 + up * 18, p0 - fwd * 6 + up * 4.0, 36),
    ("game", "back"): camera("STA_GameBack", p0 - fwd * 45 + side * 18 + up * 29, p0 - fwd * 6 + up * 2.0, 36),
    ("side", "near"): camera("STA_SideNear", p0 + side * 30 + fwd * 5 + up * 12, p0 + up * 5.2, 40),
    ("game", "near"): camera("STA_GameNear", p0 - fwd * 22 + side * 13 + up * 17, p0 + up * 4.8, 40),
}
SIZE = {"Basic": "mid", "Orb": "mid", "Needle": "mid", "Shackle": "mid", "Comet": "wide", "Blizzard": "wide", "Slam": "slam",
        "Intellect": "near", "Flow": "near", "Surge": "near", "Barrier": "near", "Blink": "back"}
STATE = {"view": "game", "sid": "Basic"}


def use_camera():
    s = bpy.data.scenes["Idle_StaffReworkAll"]
    s.camera = CAMS[(STATE["view"], SIZE[STATE["sid"]])]
    for _, con in EMBLEMS:
        con.target = s.camera


use_camera()
scn.sync_mode = "FRAME_DROP"
if not scn.world:
    scn.world = bpy.data.worlds.new("STW_World")


def setup_view():
    for area in bpy.context.window_manager.windows[0].screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.shading.type = "SOLID"
            sp.shading.light = "FLAT"
            sp.shading.color_type = "MATERIAL"
            sp.shading.background_type = "VIEWPORT"
            sp.shading.background_color = (0.018, 0.028, 0.045)
            sp.overlay.show_overlays = False
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 28
            sp.region_3d.view_camera_offset = (0.0, 0.0)
            sp.show_region_ui = True
            area.tag_redraw()


class STW_OT_play(bpy.types.Operator):
    bl_idname = "staffrw.play"
    bl_label = "Play"
    sid: bpy.props.StringProperty(default="")
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_StaffReworkAll"]
        context.window.scene = s
        if self.cam:
            STATE["view"] = self.cam
            use_camera()
            return {"FINISHED"}
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        STATE["sid"] = self.sid
        use_camera()
        s.frame_start, s.frame_end = SPANS[self.sid]
        s.render.fps = FPS // 3 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class STW_PT_panel(bpy.types.Panel):
    bl_label = "Staff rework (all moves)"
    bl_idname = "STW_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "StaffRework"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.2
        for sid, label in LIST:
            if sid in ("Orb", "Intellect", "Barrier"):
                col.separator()
            row = col.row(align=True)
            op = row.operator("staffrw.play", text=label, icon="PLAY")
            op.sid, op.slow, op.cam = sid, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("staffrw.play", text="1/3")
            op.sid, op.slow, op.cam = sid, True, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "side"), ("Game view", "game")):
            op = row.operator("staffrw.play", text=text, icon="CAMERA_DATA")
            op.sid, op.slow, op.cam = "", False, cam
        self.layout.label(text="Space = pause")


for cls in (STW_OT_play, STW_PT_panel):
    old = getattr(bpy.types, cls.__name__, None)
    if old:
        bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
for other in ("BR_PT_panel", "SRW_PT_panel"):
    if hasattr(bpy.types, other):
        bpy.utils.unregister_class(getattr(bpy.types, other))
setup_view()
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "StaffRework"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = SPANS["Basic"]
scn.frame_set(SPANS["Basic"][0])

jump = {}
for sid, _ in LIST:
    a, b = SPANS[sid]
    last, worst = None, 0.0
    for f in range(a, b - 2):
        p = staff_tip(f / FPS) - body_off(f / FPS)
        if last is not None:
            worst = max(worst, (p - last).length)
        last = p
    jump[sid] = round(worst, 1)
print("[STAFF REWORK] objects", len(coll.objects), "| IK warnings:", WARN or "none", "| biggest crystal step per frame:", jump)
print("[STAFF REWORK] spans", SPANS)
