"""DAGGER REWORK - the whole set in one preview (user 2026-12-08: black + poison green, A = cuts that hang in the air,
C = flying blades; "ต่อไป dagger"). Language: every attack DRAWS thin cut lines that stay, ghost copies of the Nightfang
blades fly / pin / orbit, and the finisher RIPS every line at once. New 3-hit basic (same StrikeAt 0.20 / 0.20 / 0.34).
One Play button per move (N panel, tab DaggerRework). Preview only, writes no game files.
    exec(open(r"<repo>/Assets/Blender/scripts/dagger_rework_all.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
V = Vector

# ============================================================================================ rig + existing moves
G = {"__name__": "daggerall"}
combo = open(os.path.join(SCR, "dagger_combo.py"), encoding="utf-8").read().split("DC_SPEC, DC_SEQ, DC_MOVES = run()")[0]
skills = open(os.path.join(SCR, "dagger_skills.py"), encoding="utf-8").read().split("def _export_skills")[0]
skills = "\n".join(l for l in skills.split("\n") if not l.startswith("exec(open("))
with contextlib.redirect_stdout(io.StringIO()):
    exec(combo, G)
    exec(skills, G)
K, BK, MS = G["K"], G["BK"], G["MOVES_SRC"]
OLD = dict(MS)
TR_R, TR_L, LOW_R, LOW_L, SPIN_R, SPIN_L = (G[n] for n in ("TR_R", "TR_L", "LOW_R", "LOW_L", "SPIN_R", "SPIN_L"))
G["FPS"] = FPS = 30


def idle(t, ease="inout"):
    return {"t": t, "ease": ease, "idle": True}


def P(t, ease, y, z, lean, turn, R, L, waist=None, neck=None, rf=(0.55, 0.45, -40, 0), lf=(-0.55, -0.55, 22, 0)):
    return K(t, ease, ((0.0, y, z), (lean, turn, 0)), waist or (-lean * 0.6, turn * 0.7, 0), rf, lf, R, L,
             neck=neck or (6, -turn * 0.8, 0))


def hand(x, y, z, head, travel):
    return ((x, y, z), head, travel)


REST_R = hand(0.95, -0.15, -0.45, (0.2, -0.9, -0.6), (-1, 0, -0.3))
REST_L = hand(-0.95, -0.15, -0.45, (-0.2, -0.9, -0.6), (1, 0, 0.3))
THRUST_R = hand(0.50, 0.05, -1.45, G["STAB_HEAD_R"], (-1, 0, 0))
THRUST_L = hand(-0.50, 0.05, -1.45, G["STAB_HEAD_L"], (1, 0, 0))
LUNGE_FEET = dict(rf=(0.55, 0.20, -30, 0), lf=(-0.60, -0.80, 10, 0))

# ------------------------------------------------------------------ basic attack (strike times of the live combo)
BASIC = {
    # 1) right: low outside -> rising cut across to high inside
    "B1": (0.20, [idle(0.0, None),
                  P(0.10, "out", -0.80, 0.05, 12, -30, hand(1.15, -0.55, 0.05, (0.6, -0.7, 0.2), (-1, 0.6, -0.5)), REST_L),
                  P(0.20, "in", -0.62, -0.22, 8, 22, hand(-0.20, 0.45, -1.30, (-0.45, 0.4, -0.8), (-1, 0.7, -0.3)), REST_L),
                  P(0.32, "out", -0.60, -0.20, 6, 28, hand(-0.30, 0.70, -1.10, (-0.5, 0.6, -0.6), (-1, 0.7, 0)), REST_L),
                  idle(0.62)]),
    # 2) left: the same rising cut from the other side
    "B2": (0.20, [idle(0.0, None),
                  P(0.10, "out", -0.80, 0.05, 12, 14, REST_R, hand(-1.15, -0.55, 0.05, (-0.6, -0.7, 0.2), (1, 0.6, -0.5))),
                  P(0.20, "in", -0.62, -0.22, 8, -38, REST_R, hand(0.20, 0.45, -1.30, (0.45, 0.4, -0.8), (1, 0.7, -0.3))),
                  P(0.32, "out", -0.60, -0.20, 6, -44, REST_R, hand(0.30, 0.70, -1.10, (0.5, 0.6, -0.6), (1, 0.7, 0))),
                  idle(0.62)]),
    # 3) both pulled to the ribs, a double thrust, then both rip outward
    "B3": (0.34, [idle(0.0, None),
                  P(0.18, "out", -0.88, 0.22, 10, -8, hand(0.80, -0.05, 0.25, (0.1, -0.2, -1.0), (-1, 0, 0)),
                    hand(-0.80, -0.05, 0.20, (-0.1, -0.2, -1.0), (1, 0, 0))),
                  P(0.34, "in", -0.92, -0.58, 22, -4, THRUST_R, THRUST_L, **LUNGE_FEET),
                  P(0.44, "linear", -0.92, -0.58, 22, -4, THRUST_R, THRUST_L, **LUNGE_FEET),
                  P(0.54, "out", -0.82, -0.40, 8, -6, hand(1.30, 0.30, -0.70, (0.8, 0.1, -0.6), (1, 0.2, 0)),
                    hand(-1.30, 0.30, -0.70, (-0.8, 0.1, -0.6), (-1, 0.2, 0)), **LUNGE_FEET),
                  idle(0.88)]),
}


def old(name, upto=None):
    keys = [dict(k) for k in OLD[name]["Keys"]]
    return keys[:upto] if upto else keys


def at_t(key, t, ease=None):
    k = dict(key, t=t)
    if ease:
        k["ease"] = ease
    return k


_w = old("DaggerWhirl")
_c = old("DaggerCyclone")
_u = old("DaggerUmbral")
_h = old("DaggerHemo")
_n = old("DaggerNerve")
SPREAD_R = hand(1.35, 0.25, -0.55, (0.7, -0.3, -0.6), (1, 0.2, 0))
SPREAD_L = hand(-1.35, 0.25, -0.55, (-0.7, -0.3, -0.6), (-1, 0.2, 0))
DOWN_R = hand(1.20, -0.55, -0.60, (0.5, -0.8, -0.4), (1, -0.4, 0))
DOWN_L = hand(-1.20, -0.55, -0.60, (-0.5, -0.8, -0.4), (-1, -0.4, 0))

# ------------------------------------------------------------------ skills: (keys, beats, finisher time, total preview block)
SKILLS = {
    "Stab": ("DaggerStab", old("DaggerStab", 4) + [
        P(0.28, "in", -0.82, -0.40, 16, -6, THRUST_R, REST_L, **LUNGE_FEET),
        P(0.40, "in", -0.86, -0.50, 18, 10, hand(0.80, -0.10, -0.55, (0.1, -0.5, -1.0), (-1, 0, 0)), THRUST_L, **LUNGE_FEET),
        P(0.49, "out", -0.86, -0.35, 14, 0, hand(0.30, 0.55, -1.05, (-0.3, 0.7, -0.6), (-1, 0, 0)),
          hand(-0.30, 0.55, -1.05, (0.3, 0.7, -0.6), (1, 0, 0)), **LUNGE_FEET),
        P(0.58, "in", -0.90, -0.45, 20, 0, SPREAD_R, SPREAD_L, **LUNGE_FEET),
        P(0.72, "out", -0.98, 0.10, 18, -34, hand(1.00, -0.45, 0.35, (0.4, -0.8, 0.3), (-1, 0, 0)),
          hand(-0.55, -0.35, -0.75, (-0.2, -0.9, -0.4), (1, 0, 0))),
        P(0.86, "in", -0.55, 0.05, 0, -14, hand(1.35, 0.80, -0.20, (0.6, 0.7, -0.3), (1, 0.6, 0)),
          hand(-1.35, -0.55, -0.20, (-0.7, -0.7, -0.2), (-1, -0.6, 0))),
        P(1.05, "linear", -0.55, 0.05, 0, -14, hand(1.36, 0.82, -0.18, (0.6, 0.7, -0.3), (1, 0.6, 0)),
          hand(-1.36, -0.56, -0.18, (-0.7, -0.7, -0.2), (-1, -0.6, 0))),
        idle(1.35)], [0.28, 0.40, 0.58], 0.86, 2.3),
    "Whirl": ("DaggerWhirl", [_w[0], _w[1], at_t(_w[2], 0.45), at_t(_w[3], 1.02),
        P(1.18, "in", -1.00, 0.0, 14, -20, DOWN_R, DOWN_L, rf=(0.80, 0.60, -55, 0), lf=(-0.80, -0.55, 28, 0)),
        P(1.38, "linear", -1.00, 0.0, 14, -20, DOWN_R, DOWN_L, rf=(0.80, 0.60, -55, 0), lf=(-0.80, -0.55, 28, 0)),
        idle(1.65)], [0.52, 0.72, 0.92], 1.18, 2.6),
    "Nerve": ("DaggerNerve", [_n[0], at_t(_n[1], 0.16),
        P(0.30, "in", -0.86, -0.46, 18, 16, hand(0.35, 0.55, -1.38, (-0.1, 0.1, -1.0), (-1, 0, 0)), REST_L, **LUNGE_FEET),
        P(0.45, "in", -0.92, -0.46, 20, -30, REST_R, hand(-0.30, -0.15, -1.40, (0.1, 0.0, -1.0), (1, 0, 0)), **LUNGE_FEET),
        P(0.60, "in", -0.86, -0.48, 18, 18, hand(0.30, 0.15, -1.40, (-0.1, 0.0, -1.0), (-1, 0, 0)), REST_L, **LUNGE_FEET),
        at_t(_n[2], 0.82, "inout"), at_t(_n[3], 1.00, "in"), at_t(_n[4], 1.20),
        idle(1.55)], [0.30, 0.45, 0.60], 1.00, 2.7),
    "Cyclone": ("DaggerCyclone", [_c[0], at_t(_c[1], 0.22), at_t(_c[2], 0.40), at_t(_c[3], 0.48),
        at_t(_c[4], 0.58, "in"), at_t(_c[3], 0.70, "inout"), at_t(_c[5], 0.81, "in"), at_t(_c[3], 0.93, "inout"),
        at_t(_c[6], 1.04, "in"),
        P(1.20, "out", -0.98, 0.0, 16, -10, hand(0.70, -0.65, -0.80, (0.2, -0.9, -0.4), (-1, 0, 0)),
          hand(-0.70, -0.65, -0.80, (-0.2, -0.9, -0.4), (1, 0, 0))),
        P(1.38, "in", -0.42, 0.05, -4, -10, hand(1.05, 0.95, -0.50, (0.3, 0.9, -0.3), (0, 1, 0)),
          hand(-1.05, 0.95, -0.50, (-0.3, 0.9, -0.3), (0, 1, 0))),
        idle(1.75)], [0.58, 0.81, 1.04], 1.38, 3.0),
    "Hemo": ("DaggerHemo", _h[:3] + [at_t(_h[3], 0.60), at_t(_h[4], 0.69), at_t(_h[5], 0.80),
        P(0.90, "out", -0.86, -0.45, 16, 28, hand(1.25, 0.50, -0.55, (0.7, 0.4, -0.6), (-1, -0.2, 0)),
          hand(-0.95, -0.30, -0.80, (-0.4, -0.7, -0.6), (1, 0, 0)), **LUNGE_FEET),
        P(1.00, "in", -0.90, -0.55, 20, -36, hand(0.55, -0.10, -0.95, (-0.6, -0.3, -0.7), (-1, -0.2, 0)),
          hand(-1.30, 0.35, -0.50, (-0.7, 0.3, -0.6), (1, 0, 0)), **LUNGE_FEET),
        P(1.18, "out", -0.99, 0.15, 20, -6, hand(0.55, -0.35, -0.60, (0.1, -0.7, -0.7), (-1, 0, 0)),
          hand(-0.55, -0.35, -0.60, (-0.1, -0.7, -0.7), (1, 0, 0))),
        P(1.32, "in", -0.50, 0.15, -2, -8, SPREAD_R, SPREAD_L),
        P(1.50, "linear", -0.50, 0.15, -2, -8, SPREAD_R, SPREAD_L),
        idle(1.80)], [0.60, 0.80, 1.00], 1.32, 2.9),
    "Umbral": ("DaggerUmbral", _u[:7] + [at_t(_u[7], 1.18),
        P(1.34, "in", -0.40, 0.0, -4, -20, hand(1.30, 0.80, -0.30, (0.7, 0.6, -0.3), (1, 0.6, 0)),
          hand(-1.30, 0.80, -0.30, (-0.7, 0.6, -0.3), (-1, 0.6, 0))),
        P(1.52, "linear", -0.40, 0.0, -4, -20, hand(1.31, 0.82, -0.28, (0.7, 0.6, -0.3), (1, 0.6, 0)),
          hand(-1.31, 0.82, -0.28, (-0.7, 0.6, -0.3), (-1, 0.6, 0))),
        idle(1.85)], [0.80, 0.94, 1.06], 1.34, 3.1),
    "Edge": ("DaggerEdge", old("DaggerEdge"), [0.40], 0.48, 2.4),
    "Tempo": ("DaggerTempo", old("DaggerTempo"), [0.40], 0.50, 2.4),
    "Dance": ("DaggerDance", old("DaggerDance"), [0.60], 0.60, 2.8),
    "Fade": ("DaggerFade", old("DaggerFade"), [0.12], 0.25, 2.2),
    "Smoke": ("DaggerSmoke", old("DaggerSmoke"), [0.25], 0.30, 2.5),
}
ORDER = ["Stab", "Whirl", "Nerve", "Cyclone", "Hemo", "Umbral", "Edge", "Tempo", "Dance", "Fade", "Smoke"]
LIST = [("Basic", "Basic attack x3"), ("Stab", "1 Shadow Stab"), ("Whirl", "2 Dancing Blades"), ("Nerve", "3 Nerve Strike"),
        ("Cyclone", "4 Venom Cyclone"), ("Hemo", "5 Hemorrhage"), ("Umbral", "6 Umbral Flash"), ("Edge", "7 Shadow Edge"),
        ("Tempo", "8 Phantom Tempo"), ("Dance", "9 Shadow Dance"), ("Fade", "10 Fade Step"), ("Smoke", "11 Smoke Veil")]
BASIC_AT = [0.0, 0.75, 1.5]
BASIC_LEN = 3.1

MS.clear()
for name, (strike, keys) in BASIC.items():
    MS[name] = {"Strike": strike, "Keys": keys}
for sid in ORDER:
    MS[sid] = {"Strike": SKILLS[sid][2][0], "Keys": SKILLS[sid][1]}
G["warnings"].clear()
MOVES = G["build_moves"]()
WARN = list(G["warnings"])

START, BLOCK, t0 = {}, {}, 0.0
for sid, _ in LIST:
    dur = BASIC_LEN if sid == "Basic" else SKILLS[sid][4]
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


def sm(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def body(t):
    """dashes / the spin are code in the game: (forward offset z, up offset y, spin) at global time t"""
    for sid, _ in LIST:
        a = START[sid]
        if a <= t < a + BLOCK[sid] - 0.05:
            u = t - a
            if sid == "Stab":
                return -13.2 * sm((u - 0.07) / 0.21), 0.0, 0.0
            if sid == "Hemo":
                k = (u - 0.16) / 0.44
                return -13.2 * sm(k) + 2.6 * sm((u - 1.04) / 0.18), 3.4 * math.sin(math.pi * max(0.0, min(1.0, k))), 0.0
            if sid == "Whirl":
                return 0.0, 0.0, math.tau * 3 * sm((u - 0.42) / 0.62)
            if sid == "Umbral":
                k = max(0.0, min(1.0, (u - 0.36) / 0.68))
                return 0.0, 3.2 * math.sin(math.pi * k), 0.0
            if sid == "Fade":
                return -9.0 * sm((u - 0.12) / 0.18), 0.0, 0.0
            if sid == "Smoke":
                return 11.0 * sm((u - 0.30) / 0.45), 1.6 * math.sin(math.pi * max(0.0, min(1.0, (u - 0.30) / 0.45))), 0.0
    return 0.0, 0.0, 0.0


def moved(spec, move, t):
    W = _iwa(spec, move, t)
    z, y, spin = body(t)
    if z or y or spin:
        B = T(0.0, y, z) @ Matrix.Rotation(spin, 4, "Y")
        W = {k: B @ v for k, v in W.items()}
    return W


G["idle_world_at"] = moved
_idle = G["IDLES"]["Daggers"]
spec = G["IdleSpec"]("DaggerReworkAll", "Nightfang dagger rework", TOTAL, 1, G["dag_pose"], holdR=dict(_idle.holdR),
                     holdL=dict(_idle.holdL), meshesR=("DaggerR",), meshesL=("DaggerL",),
                     camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
spec.ref_torso = None
G["build_idle_preview"](spec, SEQ)

scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, GY = G["PB"], G["to_bl"], G["GROUND_Y"]
for o in list(coll.objects):
    if o.name.endswith("Ground") or o.name.endswith("Camera"):
        bpy.data.objects.remove(o, do_unlink=True)
CHARACTER = [o for o in coll.objects if o.type == "MESH"]

# ============================================================================================ effect kit
helpers = open(os.path.join(SCR, "staff_rework_concepts.py"), encoding="utf-8").read()
helpers = helpers[helpers.index("def mat(name"):helpers.index("# ------------------------------------------------------------------ A: your staff")]
rng = random.Random(31)
UPV = V((0, 1, 0))
FW = V((0, 0, -1))
V0 = V((0, 0, 0))
TARGET, R, END, FIN, CAST, STRIKE = 16.0, 11.0, 3.0, 1.0, 1.0, 1.3
FLOOR = V((0.0, GY + 0.1, 0.0))
exec(helpers)

BLACK = mat("DGW_Black", (0.006, 0.01, 0.006), 1.0)
SHADE = mat("DGW_Shade", (0.012, 0.075, 0.025), 1.0)
MOSS = mat("DGW_Moss", (0.04, 0.3, 0.02), 1.0)
VENOM = mat("DGW_Venom", (0.22, 0.85, 0.03), 1.6)
ACID = mat("DGW_Acid", (0.62, 1.0, 0.16), 2.4)
PALE = mat("DGW_Pale", (0.9, 1.0, 0.75), 3.0)
STRAW = mat("DGW_Straw", (0.35, 0.24, 0.08), 1.0)


def glass(name, rgb, alpha):
    """see-through in the solid viewport (smoke, afterimages)"""
    m = mat(name, rgb, 1.0)
    m.diffuse_color = (*rgb, alpha)
    return m


SMOKE_A = glass("DGW_SmokeA", (0.006, 0.012, 0.008), 0.42)
SMOKE_B = glass("DGW_SmokeB", (0.02, 0.1, 0.035), 0.3)
GHOST = glass("DGW_Ghost", (0.02, 0.2, 0.05), 0.45)


def bell(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


def needle(width, depth, m):
    """a thin two-point sliver along +Y, y -0.5..0.5 (length / width are set by scale)"""
    bm = bmesh.new()
    lo, hi = bm.verts.new((0, -0.5, 0)), bm.verts.new((0, 0.5, 0))
    ring = [bm.verts.new(p) for p in ((width, 0, 0), (0, 0, depth), (-width, 0, 0), (0, 0, -depth))]
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new([lo, ring[j], ring[k]])
        bm.faces.new([ring[k], ring[j], hi])
    return obj(bm, m)


class Cut:
    """A: one cut that stays hanging. black body + venom edge + pale core. born -> hangs thin -> rips (rip) -> gone"""

    def __init__(self, length, width=0.3):
        self.len = length
        self.p = [needle(width * 2.1, width * 0.25, BLACK), needle(width, width * 0.45, VENOM), needle(width * 0.34, width * 0.6, PALE)]
        self.bits = [(crystal(rng.uniform(0.35, 0.8), 0.1, (ACID, VENOM, BLACK)), rng.uniform(-0.45, 0.45), rng.uniform(-1, 1)) for _ in range(5)]

    def play(self, t, born, rip, p, d, size=1.0):
        d = d.normalized()
        grow = ramp(t, born - 0.05, born + 0.03)
        hot = bell(t, born + 0.03, 0.05)
        tear = bell(t, rip + 0.03, 0.05) if rip else 0.0
        end = (rip + 0.14) if rip else born + 0.3
        alive = born - 0.05 <= t < end
        wide = (0.55 + 0.9 * hot + 1.9 * tear) * (1 - ramp(t, end - 0.1, end)) if alive else 0.0
        for i, o in enumerate(self.p):
            w = wide * size * (1.0 if i < 2 else 0.8 + 0.6 * max(hot, tear))
            put(o, along(p, d), w, self.len * size * grow * (1.0, 1.06, 0.92)[i] if wide else 0.0, w)
        side = d.orthogonal().normalized()
        for o, u, v in self.bits:
            at0 = rip if rip else born
            k = ramp(t, at0, at0 + 0.28)
            s = size * (1 - ramp(t, at0 + 0.15, at0 + 0.3)) if at0 <= t < at0 + 0.3 else 0.0
            q = p + d * (u * self.len * size) + side * v * (0.2 + 1.5 * k) + V((0, -0.6 * k * k, 0))
            put(o, along(q, side * v + UPV * 0.3), s)


def blade_mesh():
    """C: a ghost Nightfang blade, tip at +Y (length 1 from grip end to tip), flat in XY"""
    def slab(poly, depth, m):
        bm = bmesh.new()
        a = [bm.verts.new((x, y, -depth)) for x, y in poly]
        b = [bm.verts.new((x, y, depth)) for x, y in poly]
        bm.faces.new(a[::-1])
        bm.faces.new(b)
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            bm.faces.new([a[i], a[j], b[j], b[i]])
        return obj(bm, m)

    body_ = slab([(0.05, 0.28), (0.12, 0.55), (0.09, 0.78), (-0.04, 1.0), (-0.075, 0.74), (-0.06, 0.48), (-0.075, 0.28)], 0.024, BLACK)
    edge = slab([(0.12, 0.55), (0.09, 0.78), (-0.04, 1.0), (0.14, 0.82), (0.185, 0.54), (0.09, 0.27), (0.05, 0.28)], 0.012, ACID)
    spine = slab([(-0.012, 0.34), (0.022, 0.56), (-0.015, 0.82), (-0.03, 0.55)], 0.03, VENOM)
    guard = slab([(0.17, 0.30), (0.0, 0.255), (-0.17, 0.30), (-0.02, 0.215), (0.02, 0.215)], 0.045, MOSS)
    grip = slab([(0.035, 0.24), (0.03, 0.04), (0.0, 0.0), (-0.03, 0.04), (-0.035, 0.24)], 0.03, SHADE)
    return [body_, edge, spine, guard, grip]


class Blade:
    def __init__(self, length=2.8):
        self.len = length
        self.p = blade_mesh()

    def play(self, p, d, s, roll=0.0):
        """p = middle of the blade, d = where the tip points"""
        d = d.normalized()
        M = along(p - d * self.len * 0.6 * s, d, roll)
        for o in self.p:
            put(o, M, self.len * s)


class Splash:
    """impact: a flat venom ring across the hit + drops thrown off"""

    def __init__(self, size, n=7):
        self.s = size
        self.a, self.b = torus(1.0, 0.07, ACID, 28), torus(1.0, 0.1, BLACK, 28, gaps=4)
        self.bits = [(crystal(rng.uniform(0.4, 0.9) * size, 0.13 * size, (VENOM, ACID, BLACK)), V((rng.uniform(-1, 1), rng.uniform(-0.2, 1), rng.uniform(-1, 1))).normalized()) for _ in range(n)]

    def play(self, t, t0, p, d=FW):
        on = t0 <= t < t0 + 0.45
        k = ramp(t, t0, t0 + 0.2)
        r = (0.25 + 1.6 * self.s * k) * (1 - ramp(t, t0 + 0.12, t0 + 0.28)) if on else 0.0
        put(self.a, along(p, d), r)
        put(self.b, along(p, d, t * 4), r * 1.25)
        for o, u in self.bits:
            v = 1 - ramp(t, t0 + 0.2, t0 + 0.44) if on else 0.0
            f = ramp(t, t0, t0 + 0.4)
            put(o, along(p + u * (0.2 + 2.0 * self.s * f) + V((0, -1.6 * f * f, 0)), u), v)


class Drip:
    """what stays on a poisoned / bleeding target: venom drops falling off it + a slow ring at its feet"""

    def __init__(self, n=8):
        self.d = [(crystal(0.55, 0.14, (ACID, VENOM), 5, 0.7), i / n * math.tau, i / n) for i in range(n)]
        self.ring = torus(1.7, 0.07, MOSS, 32, gaps=4)

    def play(self, t, t0, t1, foot):
        v = window(t, t0, t1, 0.2, 0.3)
        put(self.ring, at(foot + V((0, 0.15, 0)), t * 2), v)
        for o, a, ph in self.d:
            u = (t * 1.1 + ph) % 1.0
            s = v * ramp(u, 0, 0.2) * (1 - ramp(u, 0.8, 1.0))
            put(o, along(foot + V((math.cos(a) * 1.2, 4.2 - 3.8 * u * u, math.sin(a) * 1.2)), -UPV), s)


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


def hand_point(tg, side, y=1.1):
    return (G["idle_world_at"](spec, SEQ, tg)["Mount" + side] @ T(0.0, y, 0.0)).translation.copy()


def arc_dir(a):  # unit vector in the screen plane facing the player, a = angle from +X
    return V((math.cos(a), math.sin(a), 0))


class Trail:
    """the thin line each real dagger leaves while it cuts"""

    def __init__(self, n=7):
        self.seg = {s: [needle(0.11, 0.06, ACID) for _ in range(n)] for s in "RL"}

    def play(self, t, tg, a, b, hands="RL"):
        for s in "RL":
            for i, o in enumerate(self.seg[s]):
                t1 = tg - i * 0.022
                on = s in hands and a <= t - i * 0.022 <= b
                p, q = hand_point(t1, s, 1.35), hand_point(t1 - 0.022, s, 1.35)
                d = q - p
                if on and d.length > 0.12:
                    put(o, along((p + q) / 2, d), 1.0 - i / len(self.seg[s]), d.length * 1.5, 1.0 - i / len(self.seg[s]))
                else:
                    put(o, at(p), 0)


NEAR = V((0.0, GY + 3.0, -3.4))
FAR = V((0.0, GY + 3.0, -15.4))
PACK = ((1.0, -6.5), (-6.5, -3.0), (6.0, 3.5), (-4.5, 6.0), (8.5, -4.0), (-2.0, -9.5))


# ------------------------------------------------------------------------------------------ basic: one cut each, the third is an X + 2 blades
def fx_basic(tg0):
    s1, s2, s3 = BASIC_AT[0] + 0.20, BASIC_AT[1] + 0.20, BASIC_AT[2] + 0.34
    dm = Dummies(((0.0, -3.9),))
    c1, c2 = Cut(4.6, 0.2), Cut(4.6, 0.2)
    x = [Cut(6.4, 0.27), Cut(6.4, 0.27)]
    blades = [Blade(2.0), Blade(2.0)]
    hits = [Splash(0.45, 4), Splash(0.45, 4), Splash(1.0, 9)]
    trail = Trail(5)

    def step(t, tg):
        dm.play((s1, s2, s3), t)
        if t < s2 - 0.1:
            trail.play(t, tg, s1 - 0.1, s1 + 0.04, "R")
        elif t < s3 - 0.14:
            trail.play(t, tg, s2 - 0.1, s2 + 0.04, "L")
        else:
            trail.play(t, tg, s3 - 0.1, s3 + 0.2)
        c1.play(t, s1, 0, NEAR + V((0, 0.1, 0.9)), arc_dir(math.radians(142)))
        c2.play(t, s2, 0, NEAR + V((0, 0.1, 0.9)), arc_dir(math.radians(38)))
        rip = s3 + 0.22
        for i, o in enumerate(x):
            o.play(t, s3 + 0.02 * i, rip, NEAR + V((0, 0.2, 0.8 - 0.1 * i)), arc_dir(math.radians(48 if i == 0 else 132)))
        for i, o in enumerate(blades):
            sgn = 1 - 2 * i
            k = ramp(t, s3 - 0.02, rip)
            p = V((sgn * 3.2, GY + 4.6, 1.0)).lerp(NEAR + V((-sgn * 2.4, -1.2, -1.4)), k)
            o.play(p, NEAR - V((sgn * 3.2, GY + 4.6, 1.0)), window(t, s3 - 0.05, rip + 0.06, 0.03, 0.08), t * 20)
        for h, b in zip(hits, (s1, s2, rip)):
            h.play(t, b, NEAR)

    return step


# ------------------------------------------------------------------------------------------ 1 Shadow Stab: dash, two stabs, a cross, then all of it rips
def fx_stab(tg0):
    _, _, beats, fin, _ = SKILLS["Stab"]
    dm = Dummies(((0.0, -15.8),))
    runs = [Cut(12.0, 0.16) for _ in range(3)]
    stabs = [Cut(5.5, 0.22), Cut(5.5, 0.22)]
    cross = [Cut(7.0, 0.26), Cut(7.0, 0.26)]
    late = [Cut(8.0, 0.3), Cut(8.0, 0.3)]
    blades = [Blade(3.2) for _ in range(5)]
    hits = [Splash(0.55), Splash(0.55), Splash(0.8), Splash(1.7, 18)]
    trail = Trail()

    def step(t, tg):
        dm.play(beats + [fin], t)
        trail.play(t, tg, 0.2, fin + 0.1)
        for i, o in enumerate(runs):
            o.play(t, 0.20 + 0.02 * i, fin if i == 1 else 0, V(((i - 1) * 1.1, GY + 1.2 + 1.3 * (i % 2), -7.0)), FW, 1.0)
        stabs[0].play(t, beats[0], fin, FAR + V((0.35, 0.2, 0)), V((0.25, 0.05, -1)))
        stabs[1].play(t, beats[1], fin, FAR + V((-0.35, -0.4, 0)), V((-0.25, -0.05, -1)))
        for i, o in enumerate(cross):
            o.play(t, beats[2] + 0.01 * i, fin, FAR + V((0, 0.2, 1.2)), arc_dir(math.radians(8 if i == 0 else -22)))
        for i, o in enumerate(late):
            o.play(t, fin, 0, FAR + V((0, 0.2, 1.4 - 0.2 * i)), arc_dir(math.radians(55 if i == 0 else 125)), 1.1)
        for i, o in enumerate(blades):  # five blades gather behind the target, then drive in on the finisher
            a = math.radians(-10 + i * 50)
            home = FAR + V((math.cos(a) * 4.2, math.sin(a) * 4.2 + 0.4, -1.6))
            born = 0.40 + 0.07 * i
            k = ramp(t, fin - 0.09, fin)
            p = home.lerp(FAR + (home - FAR) * 0.3, k)
            o.play(p, FAR - home, window(t, born, fin + 0.45, 0.08, 0.15), 0.4)
        for h, b in zip(hits, beats + [fin]):
            h.play(t, b, FAR)

    return step


# ------------------------------------------------------------------------------------------ 2 Dancing Blades: blades spiral out while you spin, then plant at r11
def fx_whirl(tg0):
    _, _, beats, fin, _ = SKILLS["Whirl"]
    dm = Dummies(PACK)
    centre = V((0, GY, 0))
    area = torus(11.0, 0.1, MOSS, 72, gaps=6)
    rings = []
    for k, (r, y, b) in enumerate(zip((5.0, 8.0, 10.5), (2.2, 3.4, 2.8), beats)):
        rings.append((r, y, b, [Cut(r * 0.9, 0.17) for _ in range(6)]))
    blades = [Blade(4.2) for _ in range(8)]
    spokes = [Cut(9.0, 0.2) for _ in range(8)]
    hits = [[Splash(0.5, 4) for _ in beats] for _ in PACK]
    ground = [torus(1.0, 0.03, ACID, 56), torus(1.0, 0.045, BLACK, 56)]

    def step(t, tg):
        dm.play(beats + [fin], t)
        put(area, at(centre + V((0, 0.1, 0)), t), window(t, 0.15, END_ - 0.2, 0.2, 0.3))
        for r, y, b, cuts in rings:  # a ring of cuts is drawn segment by segment and stays until the finisher
            for i, o in enumerate(cuts):
                a = i / 6 * math.tau + r
                p = centre + V((math.cos(a) * r, y + 0.5 * math.sin(a * 2), math.sin(a) * r))
                o.play(t, b - 0.08 + 0.025 * i, fin + 0.02, p, V((-math.sin(a), 0.14, math.cos(a))))
        for i, o in enumerate(blades):
            k = ramp(t, 0.4, fin - 0.1)
            a = i / 8 * math.tau + t * 9.0 * (1 - ramp(t, fin - 0.1, fin)) + ramp(t, fin - 0.1, fin) * (fin * 9.0)
            r = 2.2 + 8.8 * k
            out = V((math.cos(a), 0, math.sin(a)))
            tan = V((-math.sin(a), 0, math.cos(a)))
            down = ramp(t, fin - 0.08, fin + 0.02)
            p = centre + out * r + V((0, 3.0 * (1 - down) + 1.1 * down, 0))
            d = tan.lerp(V((out.x * 0.25, -1, out.z * 0.25)), down)
            o.play(p, d, window(t, 0.32, END_ - 0.25, 0.1, 0.25), 1.57 * (1 - down))
            spokes[i].play(t, fin + 0.03, fin + 0.3, centre + out * 6.0 + V((0, 0.2, 0)), out)
        for j, (x, z) in enumerate(PACK):
            for h, b in zip(hits[j], beats):
                h.play(t, b + 0.02 * j, V((x, GY + 3.0, z)), UPV)
        for i, o in enumerate(ground):
            r = 1 + 10.5 * ramp(t, fin, fin + 0.22)
            v = window(t, fin, fin + 0.5, 0.02, 0.2)
            put(o, at(centre + V((0, 0.2 + 0.05 * i, 0))), r * v * (1 - 0.08 * i))

    return step


# ------------------------------------------------------------------------------------------ 3 Nerve Strike: three blades pin the target, the neck strike closes the net
def fx_nerve(tg0):
    _, _, beats, fin, block = SKILLS["Nerve"]
    dm = Dummies(((0.0, -3.9),))
    mid = V((0, GY + 3.0, -3.9))
    pins = [Blade(3.4) for _ in range(3)]
    pdir = [V((-0.85, 0.45, -0.2)), V((0.85, -0.15, -0.2)), V((-0.2, 0.95, 0.25))]
    jabs = [Cut(4.2, 0.2) for _ in range(3)]
    marks = [Splash(0.5) for _ in range(3)]
    net = [Cut(1.0, 0.34) for _ in range(3)]
    neck = [Cut(7.0, 0.34), Cut(5.0, 0.24)]
    big = Splash(1.6, 16)
    bind = [torus(2.0, 0.08, ACID, 36, gaps=5), torus(1.6, 0.12, BLACK, 36, gaps=3)]
    trail = Trail()

    def step(t, tg):
        end = block - 0.2
        dm.play(beats + [fin], t)
        trail.play(t, tg, 0.22, fin + 0.08)
        ends = []
        for i, (b, o, d) in enumerate(zip(beats, pins, pdir)):
            d = d.normalized()
            fly = ramp(t, b - 0.1, b)
            p = mid + d * (2.5 + 7.0 * (1 - fly))
            o.play(p, -d, window(t, b - 0.1, end, 0.03, 0.25), 0.3)
            ends.append(mid + d * 4.0)
            jabs[i].play(t, b, 0, mid + V((0.5 - 0.5 * i, 0.9 - 0.8 * i, 0.9)), V((0.15 * (1 - i), 0.05, -1)))
            marks[i].play(t, b, mid + d * 0.8, d)
        for i, o in enumerate(net):  # the pins are joined into a triangle = the stun, stays as long as the stun
            p, q = ends[i], ends[(i + 1) % 3]
            o.len = (q - p).length
            o.play(t, fin + 0.04 * i, end - 0.1, (p + q) / 2, q - p, 1.0)
        neck[0].play(t, fin, 0, mid + V((0, 1.2, 1.0)), arc_dir(math.radians(-28)), 1.0)
        neck[1].play(t, fin + 0.03, 0, mid + V((0, 1.2, 0.9)), arc_dir(math.radians(40)), 1.0)
        big.play(t, fin, mid + V((0, 1.2, 0.6)))
        for i, o in enumerate(bind):
            put(o, at(V((0, GY + 1.5 + 3.8 * i, -3.9)), t * (3 - 6 * i)), window(t, fin + 0.1, end, 0.15, 0.25))

    return step


# ------------------------------------------------------------------------------------------ 4 Venom Cyclone: three fans of blades, then a venom web between them
def fx_cyclone(tg0):
    _, _, beats, fin, block = SKILLS["Cyclone"]
    dm = Dummies(PACK)
    centre = V((0, GY, 0))
    fans = []
    for k, (r, n, b) in enumerate(zip((4.0, 7.5, 11.0), (5, 7, 9), beats)):
        group = []
        for i in range(n):
            a = i / n * math.tau + k * 0.45
            group.append((Blade(2.8), a, torus(1.0, 0.08, ACID, 20), Splash(0.45, 4)))
        fans.append((r, b, group))
    web = [Cut(1.0, 0.18) for _ in range(9)]
    spokes = [Cut(1.0, 0.14) for _ in range(9)]
    spikes = [(crystal(rng.uniform(2.0, 4.2), 0.45, (MOSS, VENOM, BLACK)), rng.random() * math.tau, math.sqrt(rng.random()) * 10.5) for _ in range(26)]
    drips = [Drip(6) for _ in PACK]
    area = torus(11.0, 0.1, MOSS, 72, gaps=6)

    def step(t, tg):
        end = block - 0.2
        dm.play([b + 0.16 for b in beats] + [fin], t)
        put(area, at(centre + V((0, 0.1, 0)), -t), window(t, 0.2, end, 0.25, 0.3))
        for r, b, group in fans:
            for o, a, mark, hit in group:
                out = V((math.cos(a), 0, math.sin(a)))
                goal = centre + out * r + V((0, 1.0, 0))
                k = (t - b) / 0.17
                start = centre + V((0, 4.0, 0))
                p = start.lerp(goal, max(0.0, min(1.0, k))) + V((0, 1.6 * math.sin(math.pi * max(0.0, min(1.0, k))), 0))
                d = (out + V((0, -0.2 - 2.4 * ramp(t, b + 0.08, b + 0.17), 0)))
                o.play(p, d, 1.0 - ramp(t, end - 0.25, end) if t >= b else 0.0, t * 18 if t < b + 0.17 else 0.0)
                put(mark, at(centre + out * r + V((0, 0.2, 0))), (0.4 + 1.4 * ramp(t, b + 0.17, b + 0.4)) * window(t, b + 0.17, b + 0.5, 0.02, 0.2))
                hit.play(t, b + 0.17, centre + out * r + V((0, 0.5, 0)), UPV)
        outer = fans[2][2]
        for i in range(9):
            a, c = outer[i][1], outer[(i + 4) % 9][1]
            p = centre + V((math.cos(a) * 11.0, 0.45, math.sin(a) * 11.0))
            q = centre + V((math.cos(c) * 11.0, 0.45, math.sin(c) * 11.0))
            web[i].len = (q - p).length
            web[i].play(t, fin - 0.14 + 0.012 * i, fin + 0.42, (p + q) / 2, q - p)
            spokes[i].len = (p - centre).length
            spokes[i].play(t, fin - 0.12 + 0.012 * i, fin + 0.42, (p + centre + V((0, 0.5, 0))) / 2, p - centre)
        for o, a, r in spikes:
            born = fin + 0.10 * r / 11.0
            up = ramp(t, born, born + 0.1)
            s = up * (1 - 0.7 * ramp(t, fin + 0.55, fin + 0.95)) if born <= t < fin + 0.95 else 0.0
            out = V((math.cos(a), 0, math.sin(a)))
            put(o, along(centre + out * r + V((0, -0.4, 0)), V((out.x * 0.35, 1, out.z * 0.35))), s)
        for drip, (x, z) in zip(drips, PACK):
            drip.play(t, fin + 0.15, end, V((x, GY, z)))

    return step


# ------------------------------------------------------------------------------------------ 5 Hemorrhage: leap in, two X cuts and two more, hop back: the wounds tear open
def fx_hemo(tg0):
    _, _, beats, fin, block = SKILLS["Hemo"]
    dm = Dummies(((0.0, -15.8),))
    mid = V((0, GY + 3.0, -15.8))
    arcs = [Cut(5.5, 0.2) for _ in range(3)]
    marks = []
    for i, (b, angs, y) in enumerate(zip(beats, ((58, 122), (45, 135), (-8, 18)), (-0.2, 0.7, 0.1))):
        for j, a in enumerate(angs):
            marks.append((Cut(6.2 + 0.6 * i, 0.27), b + 0.02 * j, arc_dir(math.radians(a)), V((0, y, 1.1 - 0.12 * (2 * i + j)))))
    stuck = [(Blade(2.8), V((math.cos(a), math.sin(a), 0.55)).normalized()) for a in (0.5, 2.5, -0.35, 3.6)]
    hits = [Splash(0.7), Splash(0.7), Splash(0.7), Splash(1.9, 22)]
    drip = Drip(12)
    land = torus(1.0, 0.05, ACID, 40)
    trail = Trail()

    def step(t, tg):
        end = block - 0.2
        dm.play(beats + [fin], t)
        trail.play(t, tg, 0.4, fin + 0.1)
        for i, o in enumerate(arcs):  # the leap path
            u, w = (i + 0.2) / 3, (i + 1.0) / 3
            p = V((0, GY + 3 + 3.4 * math.sin(math.pi * u), -13.2 * u))
            q = V((0, GY + 3 + 3.4 * math.sin(math.pi * w), -13.2 * w))
            o.len = (q - p).length
            o.play(t, 0.24 + 0.1 * i, 0, (p + q) / 2, q - p, 0.8)
        for o, b, d, off in marks:
            o.play(t, b, fin, mid + off, d)
        for i, (o, d) in enumerate(stuck):
            b = fin
            k = ramp(t, b - 0.12, b)
            p = mid + d * (2.3 + 6.0 * (1 - k))
            o.play(p, -d, window(t, b - 0.12, end, 0.03, 0.25), 0.6)
        for h, b in zip(hits, beats + [fin]):
            h.play(t, b, mid + V((0, 0, 0.8)))
        r = (1 + 3.5 * ramp(t, beats[0], beats[0] + 0.2)) * window(t, beats[0], beats[0] + 0.4, 0.02, 0.2)
        put(land, at(V((0, GY + 0.2, -14.0))), r)
        drip.play(t, fin + 0.1, end, V((0, GY, -15.8)))

    return step


# ------------------------------------------------------------------------------------------ 6 Umbral Flash: leap, blades fan into a dome, rain down, the ground star rips
def fx_umbral(tg0):
    _, _, beats, fin, block = SKILLS["Umbral"]
    dm = Dummies(PACK)
    centre = V((0, GY, 0))
    waves = []
    for k, (r, n, b) in enumerate(zip((10.5, 7.0), (10, 8), (beats[1], beats[2]))):
        waves.append((r, b, [(Blade(3.2), i / n * math.tau + k * 0.3) for i in range(n)]))
    lines = [Cut(21.0, 0.3) for _ in range(5)]
    air = [Cut(7.0, 0.26) for _ in range(6)]
    hits = [Splash(0.7, 6) for _ in PACK]
    ring = [torus(1.0, 0.025, ACID, 72), torus(1.0, 0.05, BLACK, 72)]
    area = torus(11.0, 0.1, MOSS, 72, gaps=6)
    stun = [torus(1.5, 0.08, ACID, 28, gaps=5) for _ in PACK]

    def step(t, tg):
        end = block - 0.2
        dm.play(beats + [fin], t)
        put(area, at(centre + V((0, 0.1, 0)), t * 0.7), window(t, 0.2, end, 0.25, 0.3))
        for i, o in enumerate(air):  # the fling at the apex: cuts around the body in the air
            a = i / 6 * math.tau
            out = V((math.cos(a), 0, math.sin(a)))
            o.play(t, beats[0] + 0.008 * i, fin, centre + out * 4.2 + V((0, 6.4, 0)), V((-math.sin(a), 0.35 * (-1) ** i, math.cos(a))))
        for r, b, group in waves:
            for o, a in group:
                out = V((math.cos(a), 0, math.sin(a)))
                hang = centre + out * r * 0.6 + V((0, 9.5, 0))
                open_ = ramp(t, beats[0] - 0.04, beats[0] + 0.1)
                p = (centre + V((0, 7.0, 0))).lerp(hang, open_)
                drop = ramp(t, b - 0.1, b + 0.02)
                p = p.lerp(centre + out * r + V((0, 0.9, 0)), drop)
                d = out.lerp(V((out.x * 0.2, -1, out.z * 0.2)), ramp(t, b - 0.18, b - 0.06))
                o.play(p, d, window(t, beats[0] - 0.05, end, 0.05, 0.25), 0.0)
        for i, o in enumerate(lines):  # five cuts across the whole circle, laid down by the landing, ripped by the rise
            a = i / 5 * math.pi
            o.play(t, beats[2] + 0.025 * i, fin, centre + V((0, 0.35 + 0.03 * i, 0)), V((math.cos(a), 0, math.sin(a))))
        for j, (x, z) in enumerate(PACK):
            hits[j].play(t, fin, V((x, GY + 3.0, z)), UPV)
            put(stun[j], at(V((x, GY + 5.6, z)), t * 3), window(t, fin + 0.1, end, 0.15, 0.25))
        for i, o in enumerate(ring):
            r = 1 + 10.8 * ramp(t, fin, fin + 0.22)
            v = window(t, fin, fin + 0.55, 0.02, 0.22)
            put(o, at(centre + V((0, 0.25 + 0.05 * i, 0))), r * v * (1 - 0.1 * i))

    return step


# ------------------------------------------------------------------------------------------ buffs: emblem flat to the screen, nothing flies away from the body
EMBLEMS = []


def emblem(symbol):
    pivot = bpy.data.objects.new("DGW_EmblemPivot_%d" % len(EMBLEMS), None)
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
        _n_[0] += 1
        me = bpy.data.meshes.new("DGW_E%d" % _n_[0])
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

    def rot(poly, a, dx=0.0, dy=0.0):
        c, s = math.cos(a), math.sin(a)
        return [(x * c - y * s + dx, x * s + y * c + dy) for x, y in poly]

    dagger = [(0.0, 1.35), (0.24, 0.7), (0.16, -0.35), (0.5, -0.42), (0.5, -0.58), (0.1, -0.6), (0.1, -1.05), (-0.1, -1.05),
              (-0.1, -0.6), (-0.5, -0.58), (-0.5, -0.42), (-0.16, -0.35), (-0.24, 0.7)]
    disc = [[(0, 0), (math.cos(i / 32 * math.tau) * 1.75, math.sin(i / 32 * math.tau) * 1.75),
             (math.cos((i + 1) / 32 * math.tau) * 1.75, math.sin((i + 1) / 32 * math.tau) * 1.75)] for i in range(32)]
    parts = [flat(disc, BLACK, -0.12), flat(arc(1.82, 1.96, 0, math.tau, 56), VENOM, 0.0),
             flat(arc(1.52, 1.66, 0.4, 3.0), ACID, 0.03, -2.2), flat(arc(1.52, 1.66, 3.6, 5.6), ACID, 0.04, -2.2)]
    if symbol == "edge":  # one blade with a glint = sharper (critical)
        glint = [((0.55 if k % 2 == 0 else 0.1) * math.cos(math.pi / 2 + k * math.pi / 4) + 0.55,
                  (0.55 if k % 2 == 0 else 0.1) * math.sin(math.pi / 2 + k * math.pi / 4) + 0.65) for k in range(8)]
        parts += [flat([rot(dagger, -0.7)], VENOM, 0.08), flat([bar(-0.55, -0.62, 0.62, 0.72, 0.05)], PALE, 0.12), flat([glint], PALE, 0.16)]
    elif symbol == "tempo":  # three chevrons = speed
        chev = []
        for x in (-0.85, -0.1, 0.65):
            chev += [bar(x - 0.2, 0.65, x + 0.35, 0.0, 0.14), bar(x + 0.35, 0.0, x - 0.2, -0.65, 0.14)]
        parts += [flat(chev, VENOM, 0.08), flat([bar(-1.4, 0.0, 0.7, 0.0, 0.06)], PALE, 0.14)]
    else:  # crossed blades + a crescent = the dance
        parts += [flat([rot(dagger, -0.75)], VENOM, 0.08), flat([rot(dagger, 0.75)], ACID, 0.11),
                  flat(arc(1.08, 1.2, math.radians(200), math.radians(340), 20), PALE, 0.14)]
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


_n_ = [0]


class Edges:
    """what stays while a dagger buff is on: a lit line along each real blade"""

    def __init__(self):
        self.o = {s: [needle(0.17, 0.07, ACID), needle(0.07, 0.1, PALE)] for s in "RL"}

    def play(self, tg, v):
        for s in "RL":
            a, b = hand_point(tg, s, 0.3), hand_point(tg, s, 1.65)
            for o in self.o[s]:
                put(o, along((a + b) / 2, b - a), v, (b - a).length * 1.15 if v > 0.02 else 0.0, v)


def feet_rings():
    return [torus(2.8, 0.09, VENOM, 56, gaps=6), torus(2.2, 0.06, ACID, 56, gaps=9)]


def play_feet(rings, t, v, z=0.0):
    for i, o in enumerate(rings):
        put(o, at(V((0, GY + 0.12, z)), t * (2 - 4.5 * i)), v)


def fx_edge(tg0):
    _, _, beats, fin, block = SKILLS["Edge"]
    em, edges, feet = emblem("edge"), Edges(), feet_rings()
    pair = [Blade(2.8), Blade(2.8)]
    spark = [Cut(3.6, 0.2), Cut(3.6, 0.2)]

    def step(t, tg):
        end = block - 0.15
        for i, o in enumerate(pair):  # two ghost blades slide along each other over the head, once = whetting
            sgn = 1 - 2 * i
            k = ramp(t, 0.12, fin)
            p = V((sgn * (2.8 - 3.9 * k), GY + 6.4 + 1.1 * k, -0.3))
            o.play(p, V((-sgn * 0.8, 0.6, 0)), window(t, 0.1, fin + 0.18, 0.08, 0.1), 0.0)
            spark[i].play(t, fin, 0, V((0, GY + 7.2, -0.3)), arc_dir(math.radians(40 + 100 * i)))
        edges.play(tg, window(t, fin, end, 0.1, 0.3))
        play_feet(feet, t, window(t, 0.2, end, 0.2, 0.3))
        em(t, fin, end)

    return step


def fx_tempo(tg0):
    _, _, beats, fin, block = SKILLS["Tempo"]
    em, edges, feet = emblem("tempo"), Edges(), feet_rings()
    wheel = [Blade(2.6) for _ in range(4)]
    bands = [torus(2.6, 0.055, ACID, 56, gaps=14), torus(2.2, 0.05, VENOM, 56, gaps=10)]
    pulse = [torus(1.0, 0.06, ACID, 40) for _ in range(2)]

    def step(t, tg):
        end = block - 0.15
        v = window(t, fin - 0.2, end, 0.2, 0.3)
        spin = t * 6.0 + 5.0 * ramp(t, fin, fin + 0.5)
        for i, o in enumerate(wheel):
            a = i / 4 * math.tau + spin
            p = V((math.cos(a) * 3.0, GY + 2.4 + 0.5 * math.sin(a * 2), math.sin(a) * 3.0))
            o.play(p, V((-math.sin(a), 0, math.cos(a))), v, 1.57)
        for i, o in enumerate(bands):
            put(o, at(V((0, GY + 1.5 + 1.9 * i, 0)), -t * (9 + 4 * i)), v)
        for o, b in zip(pulse, (beats[0], fin)):  # the two bounces
            put(o, at(V((0, GY + 0.16, 0))), (0.8 + 3.4 * ramp(t, b, b + 0.25)) * window(t, b, b + 0.35, 0.02, 0.2))
        edges.play(tg, window(t, fin, end, 0.1, 0.3))
        play_feet(feet, t, v)
        em(t, fin, end)

    return step


def fx_dance(tg0):
    _, _, beats, fin, block = SKILLS["Dance"]
    em, edges, feet = emblem("dance"), Edges(), feet_rings()
    ring = [Blade(2.4) for _ in range(6)]
    arcs = [Cut(4.6, 0.2) for _ in range(6)]
    trail = Trail(9)

    def step(t, tg):
        end = block - 0.15
        v = window(t, fin - 0.3, end, 0.25, 0.3)
        for i, o in enumerate(ring):  # a crown of blades hanging tip-down round the dancer
            a = i / 6 * math.tau + t * 1.8
            rise = ramp(t, fin - 0.3, fin)
            p = V((math.cos(a) * 3.2, GY + 1.2 + 3.6 * rise + 0.25 * math.sin(t * 5 + i), math.sin(a) * 3.2))
            o.play(p, V((0, -1, 0)), v, -a)
            arcs[i].play(t, fin + 0.07 * i, 0, V((math.cos(a) * 3.0, GY + 3.2, math.sin(a) * 3.0)), V((-math.sin(a), 0.5, math.cos(a))))
        trail.play(t, tg, fin - 0.1, end - 0.3)
        edges.play(tg, window(t, fin, end, 0.1, 0.3))
        play_feet(feet, t, v)
        em(t, fin, end)

    return step


# ------------------------------------------------------------------------------------------ defense: afterimages (added after), blades, smoke
def fx_fade(tg0):
    _, _, beats, fin, block = SKILLS["Fade"]
    dm = Dummies(((0.0, -5.0),))
    streaks = [Cut(8.6, 0.17) for _ in range(4)]
    guard = [Blade(2.2) for _ in range(3)]
    left = torus(2.0, 0.09, VENOM, 40, gaps=5)

    def step(t, tg):
        end = block - 0.15
        dm.play((), t)
        for i, o in enumerate(streaks):
            o.play(t, 0.17 + 0.015 * i, fin + 0.3, V(((i - 1.5) * 0.8, GY + 0.9 + 1.4 * (i % 3), -4.5)), FW)
        z = body(tg0 + t)[0]
        for i, o in enumerate(guard):  # three blades circle you for as long as you are fading
            a = i / 3 * math.tau + t * 7
            p = V((math.cos(a) * 2.7, GY + 3.0 + math.sin(a), z + math.sin(a) * 2.7))
            o.play(p, V((-math.sin(a), 0.2, math.cos(a))), window(t, 0.15, end, 0.12, 0.25), 1.2)
        put(left, at(V((0, GY + 0.15, 0)), t * 3), window(t, 0.1, 1.2, 0.05, 0.4))

    return step


def blob(radius, m):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius)
    for v in bm.verts:
        v.co *= rng.uniform(0.9, 1.12)
    return obj(bm, m)


def fx_smoke(tg0):
    _, _, beats, fin, block = SKILLS["Smoke"]
    dm = Dummies(((3.0, -3.5), (-3.5, -2.0)))
    puffs = []
    for i in range(64):
        a, r = rng.random() * math.tau, math.sqrt(rng.random()) * 8.0
        puffs.append((blob(rng.uniform(0.6, 1.5), (SMOKE_A, SMOKE_B, SMOKE_A)[i % 3]), a, r, rng.uniform(0.6, 3.4), rng.random()))
    rim = [torus(9.0, 0.11, MOSS, 64, gaps=5), torus(7.6, 0.07, VENOM, 64, gaps=8)]
    cuts = [Cut(5.0, 0.2) for _ in range(5)]
    bomb = Splash(1.4, 16)
    streaks = [Cut(8.0, 0.15) for _ in range(3)]

    def step(t, tg):
        end = block - 0.15
        S = beats[0]
        dm.play((), t)
        bomb.play(t, S, V((0.5, GY + 0.5, -1.2)), UPV)
        for o, a, r, h, ph in puffs:
            k = ramp(t, S + 0.05 * ph, S + 0.35 + 0.1 * ph)
            s = window(t, S + 0.05 * ph, end, 0.12, 0.7) * (0.4 + 0.6 * k)
            aa = a + t * 0.5
            put(o, at(V((math.cos(aa) * r * k, GY + h * k + 0.2 * math.sin(t * 2 + ph * 6), math.sin(aa) * r * k)), t * ph), s)
        for i, o in enumerate(rim):
            put(o, at(V((0, GY + 0.15 + 0.1 * i, 0)), t * (1.5 - 3 * i)), ramp(t, S, S + 0.3) * (1 - ramp(t, end - 0.3, end)))
        for i, o in enumerate(cuts):  # glints of blades moving inside the smoke
            a = i / 5 * math.tau + 0.4
            o.play(t, S + 0.25 + 0.22 * i, 0, V((math.cos(a) * 5.0, GY + 3.6 + 0.6 * (i % 2), math.sin(a) * 5.0)), arc_dir(a * 2.3), 0.8)
        for i, o in enumerate(streaks):
            o.play(t, 0.52 + 0.02 * i, 0, V(((i - 1) * 0.9, GY + 1.6 + 1.1 * i, 6.5)), -FW)

    return step


FX = {"Basic": fx_basic, "Stab": fx_stab, "Whirl": fx_whirl, "Nerve": fx_nerve, "Cyclone": fx_cyclone, "Hemo": fx_hemo,
      "Umbral": fx_umbral, "Edge": fx_edge, "Tempo": fx_tempo, "Dance": fx_dance, "Fade": fx_fade, "Smoke": fx_smoke}
SPANS = {}
END_ = 0.0
for sid, _ in LIST:
    a = int(round(START[sid] * FPS))
    b = int(round((START[sid] + BLOCK[sid]) * FPS))
    SPANS[sid] = (a, b - 1)
    C.start, C.frame = a, a
    END_ = BLOCK[sid]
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


# ------------------------------------------------------------------------------------------ afterimages: frozen copies of the body
def afterimage(sid, when, life, m):
    f = int(round((START[sid] + when) * FPS))
    f1 = f + max(2, int(round(life * FPS)))
    scn.frame_set(f)
    bpy.context.view_layer.update()
    snaps = [(o, o.matrix_world.copy()) for o in CHARACTER if not o.hide_viewport]
    for o, M in snaps:
        c = bpy.data.objects.new("DGW_After", o.data)
        coll.objects.link(c)
        c.matrix_world = M
        for slot in c.material_slots:
            slot.link = "OBJECT"
            slot.material = m
        for frame, hide in ((0, True), (f, False), (f1, True)):
            c.hide_viewport = c.hide_render = hide
            c.keyframe_insert("hide_viewport", frame=frame)
            c.keyframe_insert("hide_render", frame=frame)


for when in (0.14, 0.19, 0.23):
    afterimage("Stab", when, 0.28, GHOST)
for when in (0.28, 0.38, 0.48):
    afterimage("Hemo", when, 0.24, GHOST)
for when in (0.66, 0.98, 1.34, 1.70):
    afterimage("Dance", when, 0.20, GHOST)
for when in (0.13, 0.18, 0.22, 0.27):
    afterimage("Fade", when, 0.55, GHOST)
for when in (0.36, 0.48, 0.60):
    afterimage("Smoke", when, 0.30, GHOST)

scn.timeline_markers.clear()
for sid, label in LIST:
    scn.timeline_markers.new(label, frame=SPANS[sid][0])

me = bpy.data.meshes.new("DGW_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-32, 0, 32), (32, 0, 32), (32, 0, -44), (-32, 0, -44))], [], [(0, 1, 2, 3)])
me.materials.append(mat("DGW_Ground", (0.17, 0.18, 0.2), 1.0))
floor_ob = bpy.data.objects.new("DGW_Floor", me)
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
    ("side", "near"): camera("DGA_SideNear", p0 + side * 30 + fwd * 4 + up * 11, p0 + fwd * 1 + up * 5.0, 40),
    ("game", "near"): camera("DGA_GameNear", p0 - fwd * 21 + side * 12 + up * 17, p0 + fwd * 1.5 + up * 5.0, 38),
    ("side", "dash"): camera("DGA_SideDash", p0 + fwd * 9 + side * 40 + up * 13, p0 + fwd * 9 + up * 3.5, 36),
    ("game", "dash"): camera("DGA_GameDash", p0 - fwd * 18 + side * 17 + up * 21, p0 + fwd * 11 + up * 2.5, 36),
    ("side", "wide"): camera("DGA_SideWide", p0 + side * 52 + up * 26, p0 + up * 2.5, 38),
    ("game", "wide"): camera("DGA_GameWide", p0 - fwd * 33 + side * 14 + up * 33, p0 + fwd * 1 + up * 1.0, 38),
}
SIZE = {"Basic": "near", "Stab": "dash", "Whirl": "wide", "Nerve": "near", "Cyclone": "wide", "Hemo": "dash", "Umbral": "wide",
        "Edge": "near", "Tempo": "near", "Dance": "near", "Fade": "dash", "Smoke": "wide"}
STATE = {"view": "game", "sid": "Basic"}


def use_camera():
    s = bpy.data.scenes["Idle_DaggerReworkAll"]
    s.camera = CAMS[(STATE["view"], SIZE[STATE["sid"]])]
    for _, con in EMBLEMS:
        con.target = s.camera


use_camera()
scn.sync_mode = "FRAME_DROP"
if not scn.world:
    scn.world = bpy.data.worlds.new("DGW_World")


def setup_view():
    for area in bpy.context.window_manager.windows[0].screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.shading.type = "SOLID"
            sp.shading.light = "FLAT"
            sp.shading.color_type = "MATERIAL"
            sp.shading.background_type = "VIEWPORT"
            sp.shading.background_color = (0.1, 0.115, 0.135)
            sp.overlay.show_overlays = False
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 28
            sp.region_3d.view_camera_offset = (0.0, 0.0)
            sp.show_region_ui = True
            area.tag_redraw()


class DGW_OT_play(bpy.types.Operator):
    bl_idname = "daggerrw.play"
    bl_label = "Play"
    sid: bpy.props.StringProperty(default="")
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_DaggerReworkAll"]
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


class DGW_PT_panel(bpy.types.Panel):
    bl_label = "Dagger rework (all moves)"
    bl_idname = "DGW_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "DaggerRework"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.2
        for sid, label in LIST:
            if sid in ("Stab", "Edge", "Fade"):
                col.separator()
            row = col.row(align=True)
            op = row.operator("daggerrw.play", text=label, icon="PLAY")
            op.sid, op.slow, op.cam = sid, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("daggerrw.play", text="1/3")
            op.sid, op.slow, op.cam = sid, True, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "side"), ("Game view", "game")):
            op = row.operator("daggerrw.play", text=text, icon="CAMERA_DATA")
            op.sid, op.slow, op.cam = "", False, cam
        self.layout.label(text="Space = pause")


for cls in (DGW_OT_play, DGW_PT_panel):
    old_cls = getattr(bpy.types, cls.__name__, None)
    if old_cls:
        bpy.utils.unregister_class(old_cls)
    bpy.utils.register_class(cls)
for other in ("BR_PT_panel", "SRW_PT_panel", "STW_PT_panel"):
    if hasattr(bpy.types, other):
        bpy.utils.unregister_class(getattr(bpy.types, other))
setup_view()
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "DaggerRework"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = SPANS["Basic"]
scn.frame_set(SPANS["Basic"][0])

jump = {}
for sid, _ in LIST:
    a, b = SPANS[sid]
    last, worst = None, 0.0
    for f in range(a, b - 2):
        z, y, spin = body(f / FPS)
        B = T(0.0, y, z) @ Matrix.Rotation(spin, 4, "Y")
        p = B.inverted() @ hand_point(f / FPS, "R", 1.3)
        q = B.inverted() @ hand_point(f / FPS, "L", 1.3)
        if last is not None:
            worst = max(worst, (p - last[0]).length, (q - last[1]).length)
        last = (p, q)
    jump[sid] = round(worst, 1)
print("[DAGGER REWORK] objects", len(coll.objects), "| character parts", len(CHARACTER), "| IK warnings:", WARN or "none")
print("[DAGGER REWORK] biggest blade step per frame:", jump)
print("[DAGGER REWORK] spans", SPANS)
