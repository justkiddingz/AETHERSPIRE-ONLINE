"""GREATSWORD second rework - EXAMPLE moves (user 2026-12-08): heavy, several beats, two-handed, moving idle, the living jaw as a SKILL
effect over the normal sword. Blender preview only, nothing in game.
  exec(open(r"<repo>/Assets/Blender/scripts/gs_jaw_examples.py", encoding="utf-8").read())
Scene "Idle_GsJaw", side panel "Moves" (N): one Play button per move + 1/3 slow.
Two-handed method: only the SWORD PATH is authored (grip on the chest, blade direction); both arms are solved on every frame, so the left
hand never leaves the hilt and the body (twist / lean / legs) does the swinging.
"""
import bpy, bmesh, math, os, io, contextlib, random, json, hashlib
from mathutils import Vector, Matrix

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")


def read(name):
    return open(os.path.join(SCR, name), encoding="utf-8").read()


# ---------------------------------------------------------------- character, rig, idle carry and solver of the in-game moves
base_src = read("gs_all_onehand.py")
base_src = base_src[:base_src.index("# ---------------------------------------------------------------- timeline")]
NSB = {"__name__": "gsjaw", "bpy": bpy}
with contextlib.redirect_stdout(io.StringIO()):
    exec(base_src, NSB)
G = NSB["G"]
K = NSB["SWORD_SCALE"]
G["math"] = math

SOLVER = r'''
LON = -0.52                      # left hand this far under the right hand on the hilt
TIPLEN = 4.9 * SWORD_SCALE / 1.4 * 1.05

def _hand_on(piv, along, turn):
    hr = _idle_spec.holdR
    g = Vector(hr.get("grip", (0, 0, 0))) + Vector((0, along, 0))
    return piv @ T(*g) @ Ry(turn) @ hand_rot(hr.get("shaft", (0, 1, 0)), hr.get("forearm", (0, 0, 1))) @ T(0, HAND_BACK, 0)

def _gap(a, b):
    return min(abs(a - b), 360 - abs(a - b))

def two_solve(base, g, h, e, prev=None, tilts=((0, 0),), shifts=((0, 0, 0),), wild=False):
    """g, h, e in CHEST space (e = BACK edge, opposite to the cut). The sword is placed first, then each hand turns round the hilt."""
    W0 = fk(base)
    inv = _solids(W0)
    F = W0["UpperTorso"] @ _REF.inverted()
    Fi = F.inverted()
    R3 = F.to_3x3()
    h = Vector(h).normalized()
    e = Vector(e)
    e = (e - h * e.dot(h))
    e = e.normalized() if e.length > 1e-4 else h.orthogonal().normalized()
    a1 = h.orthogonal().normalized()
    a2 = h.cross(a1)
    rturns = range(0, 360, 30) if (wild or not prev) else [(prev["rturn"] + d) % 360 for d in (-30, -15, 0, 15, 30)]
    rights = []
    for tx, ty in tilts:
        hh = (h + a1 * tx + a2 * ty).normalized()
        ee = (e - hh * e.dot(hh)).normalized()
        for sh in shifts:
            gg = Vector(g) + Vector(sh)
            gw = (F @ Vector((*gg, 1.0))).to_3d()
            piv = item_frame(tuple(gw), tuple(R3 @ hh), tuple(R3 @ ee))
            fixed = (14 * _blade_hit(piv, inv) + 1.4 * math.hypot(tx, ty) + 1.0 * Vector(sh).length
                     + 3 * max(0.0, GROUND_Y - 0.1 - (piv @ Vector((0, 5.1, 0))).y))
            for rturn in rturns:
                hand = _hand_on(piv, 0.0, rturn)
                for rp in _RPOLES:
                    tr, W, miss = _try("Right", base, hand, rp)
                    elbow = Fi @ W["RightLowerArm"].translation
                    cost = fixed + 14 * _arm_hit(W, "Right", inv) + 12 * miss + 0.6 * _soft(_bend(tr, "Right"))
                    if prev:
                        cost += 1.1 * (elbow - prev["re"]).length + 0.003 * _gap(rturn, prev["rturn"])
                    rights.append((cost, len(rights), tr, W, piv, elbow, gg, hh, ee, rturn))
    rights.sort(key=lambda r: r[:2])
    picked, seen = [], []
    for r in rights:                                   # a few DIFFERENT right holds for the left hand to try
        if len(picked) >= (10 if wild else 3):
            break
        key = (tuple(round(v, 1) for v in r[6]), tuple(round(v, 1) for v in r[7]), r[9])
        if key not in seen:
            seen.append(key)
            picked.append(r)
    turns = range(0, 360, 30) if (wild or not prev) else [(prev["turn"] + d) % 360 for d in (-30, -15, 0, 15, 30)]
    best = None
    for cost, _, tr, W, piv, elbow, gg, hh, ee, rturn in picked:
        for turn in turns:
            hand = _hand_on(piv, LON, turn)
            for lp in _LPOLES:
                tr2, W2, miss = _try("Left", tr, hand, lp)
                le = Fi @ W2["LeftLowerArm"].translation
                c = cost + 14 * _arm_hit(W2, "Left", inv) + 40 * miss + 0.6 * _soft(_bend(tr2, "Left"))
                if prev:
                    c += 1.1 * (le - prev["le"]).length + 0.003 * _gap(turn, prev["turn"])
                if best is None or c < best["cost"]:
                    tr2 = dict(tr2)
                    tr2["Grip"] = fk(tr2)["RightHand"].inverted() @ piv   # how the sword sits in the hand (fk: with the wrist turned)
                    best = {"cost": c, "tr": tr2, "re": elbow.copy(), "le": le.copy(), "turn": turn, "rturn": rturn,
                            "g": gg.copy(), "h": hh.copy()}
    return best
'''
with contextlib.redirect_stdout(io.StringIO()):
    exec(SOLVER, G)
    # fixed chest reference of the authored grips (same one the v3 moves use)
    G["_REF"] = G["fk"]({"Root": G["T"](0.0, -0.28, 0.03) @ G["A"](0, 0, 0), "Waist": G["A"](0, 0, 0)})["UpperTorso"]
T, A, Ry, IDLE, fk = G["T"], G["A"], G["Ry"], G["IDLE0"], G["fk"]

# ---------------------------------------------------------------- the moves (sword path + body)
STAND = ((0.70, 0.30, -28, 0), (-0.72, -0.40, 14, 0))
WIDE = ((0.88, 0.50, -30, 0), (-0.88, -0.55, 14, 0))
LUNGE = ((0.65, 0.45, -35, 0), (-0.58, -0.90, 8, 0))
LUNGE_R = ((0.58, -0.88, -10, 0), (-0.65, 0.45, 30, 0))
STEP = ((0.62, 0.40, -26, 0), (-0.60, -0.90, 10, 0))
SPLIT = ((0.62, 0.55, -20, 1.0), (-0.55, -0.55, 8, 1.2))
KNEEL = ((0.70, 1.05, -18, 0.30), (-0.72, -0.85, 10, 0))


def K2(t, ease, y, z, lean, twist, g, h, feet=STAND, w=None, nod=4, x=0.0):
    wl, wt = w if w is not None else (lean * 0.8, twist * 0.55)
    return {"t": t, "ease": ease, "root": (x, y, z), "ang": (lean, twist), "w": (wl, wt),
            "neck": (nod, max(-45, min(45, -(twist + wt) * 0.65))), "rf": feet[0], "lf": feet[1], "g": g, "h": h}


def HOLD(k, t, dy=-0.07, ease="linear", dg=(0, 0, 0)):
    x, y, z = k["root"]
    return dict(k, t=t, ease=ease, root=(x, y + dy, z), g=tuple(a + b for a, b in zip(k["g"], dg)))


# direction words on the chest: up, up-right, right ... (forward is reached by turning / bending the body)
UP, UPB, UPR, RGT, UPL = (0.05, 1.0, -0.25), (0.15, 0.75, 0.65), (0.70, 0.70, -0.15), (1.0, 0.15, -0.15), (-0.70, 0.70, -0.20)

# ---- BASIC x3 : every hit = wind up, HOLD, strike, freeze, a second shove
a_wind = K2(0.34, "out", -0.62, 0.30, 12, -42, (0.10, 0.90, -1.00), UPB, WIDE, nod=-2)
a_hit = K2(0.58, "in", -0.62, -0.60, -12, 22, (0.05, 0.30, -1.05), (0.65, 0.40, -0.65), LUNGE, w=(-18, 14), nod=10)
a_push = K2(0.84, "in", -0.80, -0.75, -15, 30, (0.02, 0.18, -1.05), (0.65, 0.22, -0.72), LUNGE, w=(-22, 18), nod=12)
b_wind = K2(1.14, "inout", -0.80, -0.30, -14, 56, (-0.15, 0.20, -1.00), UPL, STEP, w=(-18, 30), nod=10)
b_hit = K2(1.40, "in", -0.62, -0.62, -12, -6, (0.05, 0.40, -1.05), (0.60, 0.15, -0.80), LUNGE_R, w=(-12, -6), nod=6)
b_over = K2(1.62, "out", -0.60, -0.30, 8, -48, (0.20, 0.75, -1.00), UPR, WIDE, w=(8, -32), nod=-4)
b_bump = K2(1.80, "in", -0.68, -0.65, -12, 12, (0.05, 0.35, -1.05), (0.65, 0.40, -0.65), LUNGE_R, w=(-18, 8), nod=10)
c_coil = K2(2.12, "out", -1.40, 0.35, -16, -30, (0.05, 0.35, -1.00), UPB, WIDE, w=(-14, -22), nod=16)
c_air = K2(2.36, "out", 0.75, -0.20, 14, -6, (0.0, 1.20, -1.00), UPB, SPLIT, w=(12, -4), nod=-10)
c_hit = K2(2.52, "in", -0.68, -0.70, -14, 24, (0.0, 0.20, -1.05), (0.65, 0.30, -0.70), LUNGE, w=(-22, 12), nod=14)
c_up = K2(2.78, "out", -0.75, -0.45, -8, 2, (0.0, 0.85, -1.00), (0.05, 0.98, -0.20), LUNGE, w=(-6, 2), nod=4)
c_hit2 = K2(2.96, "in", -0.92, -0.75, -18, 30, (0.0, 0.05, -1.05), (0.65, 0.15, -0.75), LUNGE, w=(-26, 16), nod=18)
BASIC = [a_wind, HOLD(a_wind, 0.48, -0.12), a_hit, HOLD(a_hit, 0.70), a_push, HOLD(a_push, 0.92, 0.0),
         b_wind, HOLD(b_wind, 1.24), b_hit, HOLD(b_hit, 1.50), b_over, b_bump, HOLD(b_bump, 1.90),
         c_coil, HOLD(c_coil, 2.22, -0.10), c_air, c_hit, HOLD(c_hit, 2.66), c_up, c_hit2, HOLD(c_hit2, 3.30)]

# ---- BITE : wake the jaw, lunge it into the target, SNAP, shake it twice, rip it out and spit
wake = K2(0.40, "out", -1.05, 0.40, 8, -62, (0.20, 0.45, -1.00), RGT, WIDE, w=(6, -34), nod=0)
lunge = K2(0.92, "in", -0.72, -0.90, -16, 52, (0.10, 0.40, -1.10), RGT, LUNGE, w=(-18, 40), nod=8)
sh_l = K2(1.34, "inout", -0.68, -0.70, -10, 76, (0.05, 0.45, -1.05), RGT, LUNGE, w=(-10, 44), nod=6, x=-0.35)
sh_r = K2(1.58, "inout", -0.84, -0.70, -22, 28, (0.10, 0.30, -1.05), RGT, LUNGE, w=(-22, 22), nod=10, x=0.35)
heave = K2(2.14, "in", -0.95, -0.40, -14, 40, (0.0, 0.15, -1.05), (0.65, 0.35, -0.65), WIDE, w=(-20, 28), nod=14)
toss = K2(2.40, "in", -0.35, 0.10, 18, -22, (0.10, 1.05, -1.00), (0.20, 0.95, 0.20), WIDE, w=(16, -14), nod=-20)
BITE = [wake, HOLD(wake, 0.66, -0.16), lunge, HOLD(lunge, 1.10), sh_l, sh_r, HOLD(sh_l, 1.80, 0.0, "inout"),
        HOLD(sh_r, 1.98, 0.0, "inout"), heave, toss, HOLD(toss, 2.85, -0.05)]

# ---- DEVOUR : roar, sweep, launch, leap, drive it down - the great jaw closes from the ground
plant = K2(0.34, "in", -1.60, 0.0, -18, -10, (0.0, 0.45, -1.00), (0.45, 0.85, -0.25), KNEEL, w=(-16, -6), nod=30)
roar = K2(0.86, "out", -0.40, 0.15, 16, -8, (0.0, 0.85, -1.00), UP, WIDE, w=(14, -4), nod=-30)
s_wind = K2(1.22, "inout", -1.05, 0.35, 4, -66, (0.20, 0.40, -1.00), RGT, WIDE, w=(2, -36), nod=2)
s_hit = K2(1.52, "in", -0.72, -0.65, -14, 50, (0.0, 0.40, -1.05), RGT, LUNGE, w=(-14, 38), nod=8)
s_end = K2(1.72, "out", -0.76, -0.55, -14, 72, (-0.10, 0.35, -1.00), (0.70, 0.55, -0.45), LUNGE, w=(-14, 42), nod=8)
u_hit = K2(2.04, "in", -0.60, -0.60, -6, -4, (0.05, 0.60, -1.05), (0.55, 0.55, -0.62), LUNGE_R, nod=-4)
u_end = K2(2.24, "out", -0.30, -0.20, 14, -34, (0.15, 1.05, -1.00), (0.35, 0.90, 0.20), WIDE, w=(12, -22), nod=-16)
d_coil = K2(2.54, "inout", -1.55, 0.35, -18, -22, (0.0, 0.40, -1.00), UPB, WIDE, w=(-14, -14), nod=14)
d_air = K2(2.92, "out", 1.60, -0.20, 18, -4, (0.0, 1.20, -1.00), UPB, SPLIT, w=(16, -2), nod=-14)
d_hang = HOLD(d_air, 3.14, 0.18)
d_hit = K2(3.32, "in", -0.88, -0.85, -18, 28, (0.0, 0.05, -1.05), (0.65, 0.18, -0.75), LUNGE, w=(-26, 14), nod=18)
d_rise = K2(4.30, "inout", -0.85, -0.30, -8, -18, (0.10, 0.55, -1.00), (0.55, 0.80, -0.10), STEP, nod=-2)
DEVOUR = [plant, HOLD(plant, 0.60, -0.08), roar, HOLD(roar, 1.04, -0.06), s_wind, HOLD(s_wind, 1.38, -0.10), s_hit, HOLD(s_hit, 1.64),
          s_end, u_hit, u_end, d_coil, HOLD(d_coil, 2.66, -0.10), d_air, d_hang, d_hit, HOLD(d_hit, 4.00), d_rise]

SRC = {"Basic": BASIC, "Bite": BITE, "Devour": DEVOUR}
END = {"Basic": 3.80, "Bite": 3.30, "Devour": 4.75}
STRIKES = {"Basic": ((0.58, 1.0), (0.84, 0.7), (1.40, 1.0), (1.80, 0.7), (2.52, 1.4), (2.96, 1.9)),
           "Bite": ((0.92, 1.0), (1.10, 1.8), (1.34, 0.8), (1.58, 0.8), (1.80, 0.8), (1.98, 0.8), (2.40, 1.6)),
           "Devour": ((0.34, 0.8), (1.52, 1.4), (2.04, 1.3), (3.32, 1.8), (3.62, 2.4))}
DIST = {"Basic": 5.6, "Bite": 7.0, "Devour": 6.4}


# ---------------------------------------------------------------- dense solve
def lerp(a, b, u):
    if isinstance(a, (tuple, list)):
        return tuple(lerp(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


EASE = {"in": lambda u: u * u, "out": lambda u: 1 - (1 - u) ** 2, "inout": lambda u: u * u * (3 - 2 * u), "linear": lambda u: u}


def body(k):
    d = {"root": (k["root"], (k["ang"][0], k["ang"][1], 0)), "waist": (k["w"][0], k["w"][1], 0), "neck": (k["neck"][0], k["neck"][1], 0),
         "rf": k["rf"], "lf": k["lf"]}
    return G["solve_idle_key"](d, G["_idle_spec"], "gsjaw")


def key_holds(keys):
    """stage 1: for each authored key find the nearest hold both hands can really make"""
    TILT = [(x, y) for x in (-0.45, -0.22, 0, 0.22, 0.45) for y in (-0.45, -0.22, 0, 0.22, 0.45)]
    SHIFT = [(0, 0, 0), (0, 0, 0.15), (0, -0.2, 0), (0, 0.2, 0), (0.2, 0, 0), (-0.2, 0, 0), (0, 0, -0.15)]
    done, prev = {}, None
    for k in keys:
        sig = (k["root"][0], k["ang"], k["w"], k["g"], k["h"])
        if sig not in done:
            tr = body(k)
            e = Vector((0, 0, -1)) if abs(Vector(k["h"]).normalized().z) < 0.8 else Vector((0, -1, 0))
            first = G["two_solve"](tr, k["g"], k["h"], e, None, tilts=TILT, wild=True)
            done[sig] = G["two_solve"](tr, first["g"], first["h"], e, None, shifts=SHIFT, wild=True)
        best = done[sig]
        k["g2"], k["h2"] = best["g"], best["h"]


# thrusts and the jaw's bite: no cut to follow, the jaws should open up and down
FIXED_EDGE = {"Bite": (0.55, 2.10)}


def edge_track(name, path):
    """world direction of the BACK edge for every frame: opposite to where the blade is travelling, so the sharp edge leads the cut"""
    n = len(path)
    P = [(F @ Vector((*(g + h * 3.2), 1.0))).to_3d() for t, tr, g, h, F in path]
    H = [(F.to_3x3() @ h).normalized() for t, tr, g, h, F in path]
    own = [None] * n
    for i in range(n):
        best = None
        for a, b in ((i - 1, i), (i, i + 1)):      # arriving first: that is the motion that lands the hit
            if a >= 0 and b < n:
                v = (P[b] - P[a]) / max(1e-3, path[b][0] - path[a][0])
                v -= H[i] * v.dot(H[i])
                if v.length > 9.0:
                    best = -v.normalized()
                    break
        own[i] = best
    lo, hi = FIXED_EDGE.get(name, (9e9, -9e9))
    for i in range(n):
        if lo <= path[i][0] <= hi:
            own[i] = Vector((0, 1, 0))
    fast = [i for i in range(n) if own[i] is not None]
    out = [None] * n
    for i in range(n):
        if own[i] is not None:
            out[i] = own[i]
            continue
        before = max((j for j in fast if j < i), default=None)
        after = min((j for j in fast if j > i), default=None)
        if before is not None and (after is None or path[i][0] - path[before][0] <= 0.14):
            out[i] = own[before]                    # hit stop: the blade stays as it landed
        elif after is not None:
            out[i] = own[after]                     # wind up: already turned for the coming cut
        else:
            out[i] = Vector((1, 0, 0))
    # slow frames turn gently into the next cut (never more than 22 degrees a frame)
    for i in range(n - 2, -1, -1):
        if own[i] is None:
            a, b = out[i], out[i + 1]
            ang = a.angle(b, 0.0)
            if ang > math.radians(22):
                axis = b.cross(a)
                axis = axis.normalized() if axis.length > 1e-4 else H[i]
                out[i] = Matrix.Rotation(math.radians(22), 3, axis) @ b
    for i in range(n):
        v = out[i] - H[i] * out[i].dot(H[i])
        out[i] = v.normalized() if v.length > 1e-3 else H[i].orthogonal().normalized()
    return out


def dense(name, keys):
    key_holds(keys)
    step = 1 / 30
    out = [{"t": 0.0, "ease": "linear", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE.items()}}]
    out[0]["pose"]["Grip"] = G["mount_of"](**G["_idle_spec"].holdR)
    times = [keys[0]["t"]]
    f = math.floor(keys[0]["t"] / step) + 1
    while f * step < keys[-1]["t"] - 0.012:
        times.append(f * step)
        f += 1
    stamps = sorted(set(round(t, 4) for t in times + [k["t"] for k in keys]))
    path = []
    for t in stamps:
        i = max(j for j, k in enumerate(keys) if k["t"] <= t + 1e-5)
        a, b = keys[i], keys[min(i + 1, len(keys) - 1)]
        u = 0.0 if b is a or b["t"] == a["t"] else EASE[b["ease"]](min(1.0, (t - a["t"]) / (b["t"] - a["t"])))
        k = {n: lerp(a[n], b[n], u) for n in ("root", "ang", "w", "neck", "rf", "lf")}
        tr = body(k)
        g = a["g2"].lerp(b["g2"], u)
        h = a["h2"].normalized().slerp(b["h2"].normalized(), u, a["h2"])
        F = fk(tr)["UpperTorso"] @ G["_REF"].inverted()
        path.append((t, tr, g, h, F))
    edges = edge_track(name, path)
    prev = None
    for (t, tr, g, h, F), e_world in zip(path, edges):
        e = F.to_3x3().inverted() @ e_world
        sol = G["two_solve"](tr, g, h, e, prev, shifts=((0, 0, 0), (0, 0, 0.12), (0, 0, -0.1), (0, 0.12, 0), (0.12, 0, 0), (-0.12, 0, 0)))
        prev = sol
        out.append({"t": t, "ease": "linear", "twoHand": 1, "pose": sol["tr"]})
    out.append({"t": END[name], "ease": "inout", "twoHand": 0, "pose": {j: m.copy() for j, m in IDLE.items()}})
    return out


# ---------------------------------------------------------------- moving idle: breathing, hips, glances, one hoist of the sword
IDLE_LEN = 5.0


def idle_keys():
    out, carry = [], G["axe_pose"]
    G["_idle_spec"].ref_torso = None
    n = int(IDLE_LEN * 20)
    for i in range(n + 1):
        t = IDLE_LEN * i / n
        ph = (i % n) / n
        breath = math.sin(ph * math.tau * 2)
        sway = math.sin(ph * math.tau)
        hoist = math.sin(math.pi * max(0.0, min(1.0, (t - 3.0) / 0.55)))      # lift it off the shoulder ...
        drop = math.sin(math.pi * max(0.0, min(1.0, (t - 3.55) / 0.35)))       # ... and let it land: the knees take the weight
        look = math.sin(math.pi * max(0.0, min(1.0, (t - 1.2) / 1.4)))
        k = carry(0.0)
        k["root"] = ((0.13 * sway, -0.16 + 0.055 * breath + 0.10 * hoist - 0.22 * drop, 0.0), (1.5 * breath - 5 * drop, 4 * sway, -2.5 * sway))
        k["waist"] = (-2.0 * breath - 4 * drop, 3 * sway, 2.0 * sway)
        k["neck"] = (4 * drop - 2 * breath, -5 * sway + 28 * look, 0)
        grip, head, edge = k["Rhold"]
        grip = Vector(grip) + Vector((0.08 * hoist, 0.06 * breath + 0.50 * hoist - 0.12 * drop, -0.10 * hoist))
        head = Vector(head).normalized() + Vector((0, 0.35 * hoist - 0.18 * drop, 0))
        base = body({"root": k["root"][0], "ang": k["root"][1][:2], "w": k["waist"][:2], "neck": k["neck"][:2], "rf": k["rf"], "lf": k["lf"]})
        base["Root"] = T(*k["root"][0]) @ A(*k["root"][1])
        base["Waist"] = A(*k["waist"])
        base["Neck"] = A(*k["neck"])
        W = fk(base)
        G["solve_legs"](base, W, k, "idle")
        piv = G["item_frame"](tuple(grip), tuple(head.normalized()), edge)
        F = fk(base)["UpperTorso"] @ fk({"Root": T(0.0, -0.14, 0.0), "Waist": A(0, 0, 0)})["UpperTorso"].inverted()
        pose = dict(G["_try"]("Right", base, G["hold_hand"](F @ piv, **G["_idle_spec"].holdR), (0.3, -1, 0.6))[0])
        claw = max(0.0, math.sin(ph * math.tau * 3))
        pose.update({"LeftShoulder": A(25 + 6 * breath + 18 * hoist, 0, -35 - 4 * sway), "LeftElbow": A(95 + 8 * breath - 25 * drop, 0, 0),
                     "LeftWrist": A(25 + 18 * claw * claw, 0, 0), "Grip": G["mount_of"](**G["_idle_spec"].holdR)})
        out.append({"t": round(t, 4), "ease": "linear", "twoHand": 0, "pose": pose})
    return out


# The arm solving is the slow part (minutes), so its result is remembered. Anything ABOVE the timeline section (moves, solver, idle) or in the
# scripts it builds on changes the fingerprint and solves again; effects, camera and dummy changes do not.
CACHE = os.path.join(REPO, "Assets", "Blender", "GreatswordRework2", "gs_jaw_pose_cache.json")
_own = read("gs_jaw_examples.py")
_own = _own[:_own.index(chr(10) + "# ---------------------------------------------------------------- timeline" + chr(10))]   # the real heading
STAMP = hashlib.sha1("".join([_own] + [read(n) for n in ("gs_all_onehand.py", "gs_grip_solver.py", "gs_moves_v3.py", "class_idle_common.py",
                                                         "greatsword_skills.py", "greatsword_skills_v2.py")]).encode("utf-8")).hexdigest()
MOVES = None
if os.path.exists(CACHE):
    with open(CACHE, encoding="utf-8") as fh:
        data = json.load(fh)
    if data["stamp"] == STAMP:
        MOVES = {n: {"Strike": m["Strike"], "Keys": [dict(k, pose={j: Matrix(v) for j, v in k["pose"].items()}) for k in m["Keys"]]}
                 for n, m in data["moves"].items()}
FROM_CACHE = MOVES is not None
if MOVES is None:
    with contextlib.redirect_stdout(io.StringIO()):
        MOVES = {"Idle": {"Strike": 0, "Keys": idle_keys()}}
        for name, keys in SRC.items():
            MOVES[name] = {"Strike": STRIKES[name][0][0], "Keys": dense(name, keys)}
    with open(CACHE, "w", encoding="utf-8") as fh:
        json.dump({"stamp": STAMP, "moves": {n: {"Strike": m["Strike"], "Keys": [
            dict(k, pose={j: [list(r) for r in v] for j, v in k["pose"].items()}) for k in m["Keys"]]} for n, m in MOVES.items()}}, fh)
print("[GS JAW] poses", "from cache" if FROM_CACHE else "solved and cached")
IDLE = MOVES["Idle"]["Keys"][0]["pose"]
for name in SRC:
    for k in (MOVES[name]["Keys"][0], MOVES[name]["Keys"][-1]):
        k["pose"] = {j: m.copy() for j, m in IDLE.items()}

# ---------------------------------------------------------------- timeline
SEGMENTS = [("0 Idle (moving)", "Idle"), ("1 Basic x3 (two hands)", "Basic"), ("2 Jaw bite", "Bite"), ("3 Devour (finisher)", "Devour")]
keys, SPAN_T, start, t = [], [], {}, 0.0
for label, name in SEGMENTS:
    a = t
    start[name] = t
    for k in MOVES[name]["Keys"]:
        keys.append(dict(k, t=round(t + k["t"], 4)))
    t += MOVES[name]["Keys"][-1]["t"] + 0.5
    keys.append({"t": round(t - 0.02, 4), "ease": "linear", "twoHand": 0, "pose": keys[-1]["pose"]})
    SPAN_T.append((label, a, t))
TOTAL = t
SEQ = {"Strike": 0, "Keys": keys}


def curve(c, u):
    if u <= c[0][0]:
        return c[0][1]
    for (a, va), (b, vb) in zip(c, c[1:]):
        if a <= u <= b:
            return va + (vb - va) * (u - a) / (b - a)
    return c[-1][1]


TRAVEL = {"Basic": [(0.0, 0), (0.48, -0.2), (0.58, 0.6), (1.24, 0.6), (1.40, 1.1), (2.22, 1.0), (2.52, 1.7), (3.3, 1.7), (3.8, 0)],
          "Bite": [(0.0, 0), (0.66, -0.5), (0.92, 2.2), (2.14, 2.2), (2.40, 1.6), (3.3, 0)],
          "Devour": [(0.0, 0), (1.38, 0), (1.52, 0.8), (2.04, 1.4), (2.66, 1.2), (3.32, 2.4), (4.0, 2.4), (4.75, 0)]}
_base_world = G["_orig_iwa"]


def world_of(spec_, seq_, u):
    W = _base_world(spec_, seq_, u)
    grip = G["pose_at"](seq_, min(u, spec_.length))[0].get("Grip")
    if grip is not None:
        W["MountR"] = W["RightHand"] @ grip
    for name, a in start.items():
        if name in TRAVEL and a <= u < a + MOVES[name]["Keys"][-1]["t"]:
            B = T(0, 0, -curve(TRAVEL[name], u - a))
            return {k: B @ m for k, m in W.items()}
    return W


G["idle_world_at"] = world_of
spec = G["IdleSpec"]("GsJaw", "Greatsword jaw examples", TOTAL, 1, G["axe_pose"], holdR=G["HOLD_R"], meshesR=("Greatsword",),
                     camera=((-22.0, -10.5, 8.5), (0.0, -4.2, 3.6), 36))
spec.ref_torso = None
with contextlib.redirect_stdout(io.StringIO()):
    G["build_idle_preview"](spec, SEQ)
scn = bpy.context.window.scene
coll = scn.collection
PB, to_bl, FPS, GY = G["PB"], G["to_bl"], G["FPS"], G["GROUND_Y"]
scn.sync_mode = "FRAME_DROP"

# the held sword: the new WIDE blade (same widening as the game, weapon_floors.py), x1.4
swords = [o for o in coll.objects if o.type == "MESH" and "_Greatsword_" in o.name]
pts = [v.co.copy() for o in swords for v in o.data.vertices]
ext = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
LA = ext.index(max(ext))                                            # blade axis
WA = max((i for i in range(3) if i != LA), key=lambda i: ext[i])    # width axis
sign = 1 if max(p[LA] for p in pts) > -min(p[LA] for p in pts) else -1
unit = max(sign * p[LA] for p in pts) / (1.96 * 0.66)               # mesh units per authored metre (x0.66)
for o in swords:
    o.data = o.data.copy()
    mname = o.data.materials[0].name.lower() if o.data.materials else o.name.lower()
    is_blade = any(c in mname or c in o.name.lower() for c in ("steel", "ember"))
    for v in o.data.vertices:
        zz = sign * v.co[LA] / unit / 0.66
        x = v.co[WA]
        ax, half = abs(x), 0.130 * 0.66 * unit
        if is_blade or zz > 0.5:
            v.co[WA] = math.copysign(ax * 2 if ax <= half + 1e-4 else half * 2 + (ax - half) * 1.25, x)
        elif zz > 0.20 and ax > 0.06 * 0.66 * unit:
            v.co[WA] = math.copysign(0.06 * 0.66 * unit + (ax - 0.06 * 0.66 * unit) * 1.4, x)
        v.co *= K

# ---------------------------------------------------------------- effects (Blood Rage helpers of gs_all_fx.py + the jaw)
NS = {"world": world_of}
DUMMY = {n: DIST[n] for n in SRC}
fx_src = read("gs_all_fx.py")
exec(fx_src[fx_src.index("helpers = open("):fx_src.index("# ------------------------------------------------------------------ the moves")])
STEEL = mat("GJW_Black", (0.035, 0.012, 0.03), 1.0)
EDGEM = mat("GJW_Edge", (0.45, 0.30, 0.34), 1.0)
BONE = mat("GJW_Bone", (0.85, 0.74, 0.58), 1.0)
EYEM = mat("GJW_Eye", (1.0, 0.30, 0.02), 2.5)
JB = 0.42


def poly(pts, t, m):
    bm = bmesh.new()
    prism(bm, [(x, z - JB, 0) for x, z in pts], t)
    return obj(bm, m)


def tooth(a, b, tip, t, m):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((a[0], a[1] - JB, 0), (b[0], b[1] - JB, 0), (tip[0], tip[1] - JB, 0),
                                   ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - JB, -t), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - JB, t))]
    for f in ((0, 3, 2), (3, 1, 2), (0, 2, 4), (4, 2, 1), (0, 4, 3), (3, 4, 1)):
        bm.faces.new([v[i] for i in f])
    return obj(bm, m)


class Jaw:
    """the 'kram asura' head the user picked: two halves hinged at the base, teeth inward, an eye"""
    SEAM = [(0.0, JB)] + [(0.065 * (1 if i % 2 else -1), JB + (2.12 - JB) * i / 9) for i in range(1, 9)] + [(0.0, 2.12), (0.02, 2.22)]
    OUTER = [(0.13, JB), (0.2, JB + 0.1), (0.23, 1.0), (0.38, 1.55), (0.47, 1.95), (0.45, 2.24), (0.30, 2.47), (0.13, 2.50), (0.12, 2.33)]

    def __init__(self):
        self.half = []
        for side in (1, -1):
            pts = [(side * x, z) for x, z in self.OUTER] + [(side * 0.008 + x, z) for x, z in reversed(self.SEAM)]
            parts = [poly(pts, 0.16, STEEL)]
            rim = [(side * x, z) for x, z in self.OUTER]
            parts.append(poly(rim + [(x - side * 0.045, z) for x, z in reversed(rim)], 0.19, CRIM))
            for k, i in enumerate(range(2, 9)):
                x, z = self.SEAM[i]
                size = 0.27 if (k + (side > 0)) % 2 else 0.17
                zz = z + (0.05 if side > 0 else -0.05)
                parts.append(tooth((x + side * 0.05, zz - size * 0.42), (x + side * 0.05, zz + size * 0.42), (x - side * size, zz + size * 0.12), 0.075, BONE))
            for x, z in ((0.29, 1.3), (0.40, 1.68), (0.45, 2.05)):
                parts.append(tooth((side * x, z - 0.1), (side * x, z + 0.07), (side * (x + 0.2), z - 0.2), 0.05, BLOOD))
            self.half.append((side, parts))
        self.eye = []
        for rx, rz, t, m in ((0.23, 0.19, 0.20, BLACK), (0.16, 0.13, 0.24, EYEM), (0.035, 0.12, 0.27, BLACK)):
            self.eye.append(poly([(math.cos(i / 10 * math.tau) * rx, JB + 0.06 + math.sin(i / 10 * math.tau) * rz) for i in range(10)], t, m))

    def play(self, M, scale, open_deg, show=1.0, wide=1.5):
        s = scale * show
        M = M @ Matrix.Diagonal((wide, 1.0, 1.0, 1.0))
        for side, parts in self.half:
            piv = T(side * 0.05 * s, 0, 0)
            R = M @ piv @ Matrix.Rotation(-side * math.radians(open_deg), 4, "Z") @ piv.inverted()
            for o in parts:
                put(o, R, s, s, s)
        for o in self.eye:
            put(o, M, s, s, s)


def curve_fx(c):
    return lambda u: curve(c, u)


def held_jaw(name, scale_c, open_c, scale=2.75):
    """jaw wrapped round the held sword; curves are over the move's own time"""
    a = start[name]
    t0, t1 = scale_c[0][0], scale_c[-1][0]

    def build():
        j = Jaw()

        def step(t):
            u = t - a
            M = world(t)["MountR"] @ T(0, 0.95, 0)
            show = curve(scale_c, u) if t0 <= u <= t1 else 0.0
            j.play(M, scale, curve(open_c, u), show)

        return step

    effect(a + t0, a + t1, build)


def S(name, u=0.0):
    return start[name] + u


def target(name, y=3.0):
    return Vector((0.0, GY + y, -DIST[name]))


def front(t, d):
    base = world(t)["LowerTorso"].translation
    return Vector((0.0, GY, base.z - d))


# ---- BASIC: a trail on the real blade path, a splash on contact, the ground giving way more each time
for u, big in STRIKES["Basic"]:
    st = S("Basic", u)
    main = u in (0.58, 1.40, 2.52, 2.96)
    if main:
        cut(st, 0.65 + 0.25 * big, 0.12, 0.03)
    splash(st, target("Basic", 3.4 if u < 2 else 2.2), 0.4 + 0.4 * big)
ground(S("Basic", 0.84), front(S("Basic", 0.84), 4.4), 3.2, 0.5)
ground(S("Basic", 2.52), front(S("Basic", 2.52), 4.6), 4.5, 0.5)
crown(S("Basic", 2.52), front(S("Basic", 2.52), 4.6), 1.9, 7, 2.0, 0.40)
ground(S("Basic", 2.96), front(S("Basic", 2.96), 4.6), 7.5, 0.8)
crown(S("Basic", 2.96), front(S("Basic", 2.96), 4.6), 3.4, 11, 3.8, 0.65)

# ---- BITE
coat(S("Bite", 0.10), S("Bite", 0.55), 0.9)
aura(S("Bite", 0.10), S("Bite", 0.75), S("Bite", 0.40), 14, 0.8, True)
held_jaw("Bite", [(0.28, 0.0), (0.52, 1.12), (0.64, 1.0), (0.80, 1.1), (1.10, 1.35), (2.40, 1.25), (2.70, 1.15), (2.95, 0.0)],
         [(0.28, 2), (0.52, 6), (0.66, 26), (0.92, 42), (1.04, 44), (1.10, 0), (1.34, 5), (1.45, 0), (1.58, 5), (1.70, 0), (1.80, 6),
          (1.90, 0), (1.98, 6), (2.08, 0), (2.30, 0), (2.40, 46), (2.70, 30), (2.95, 5)])
cut(S("Bite", 0.92), 0.7, 0.10, 0.03)
splash(S("Bite", 0.92), target("Bite"), 0.8)
splash(S("Bite", 1.10), target("Bite"), 1.5)
circles(S("Bite", 1.10), target("Bite"), 3, 3.4)
for i, u in enumerate((1.34, 1.58, 1.80, 1.98)):
    splash(S("Bite", u), target("Bite", 2.6 + 0.35 * i), 0.65)
cut(S("Bite", 2.40), 1.3, 0.14, 0.05)
splash(S("Bite", 2.38), target("Bite", 4.2), 1.5)
circles(S("Bite", 2.40), target("Bite", 4.2), 3, 3.0)


# ---- DEVOUR
def great_jaw(t_rise, t_snap, t_end, spot):
    """two heads out of the ground either side of the target, facing each other: they close over it"""
    def build():
        j = Jaw()

        def step(t):
            show = window(t, t_rise, t_end, 0.12, 0.25)
            rise = ramp(t, t_rise, t_rise + 0.2)
            shut = ramp(t, t_snap - 0.07, t_snap)
            opened = (12 + 30 * ramp(t, t_rise, t_snap - 0.12)) * (1 - shut)
            M = Matrix.Translation(spot + Vector((0, -5.5 * (1 - rise) - 0.3, 0))) @ yaw(math.pi / 2)   # opens in the plane the camera sees
            j.play(M, 4.2 * (1 + 0.08 * window(t, t_snap, t_snap + 0.2, 0.02, 0.14)), opened + 1.5, show)

        return step

    effect(t_rise, t_end, build)


n = "Devour"
ground(S(n, 0.34), front(S(n, 0.34), 1.6), 4.0, 0.6)
aura(S(n, 0.40), S(n, 1.30), S(n, 0.86), 36, 1.3, True)
coat(S(n, 0.66), S(n, 1.25), 1.0)
held_jaw(n, [(0.62, 0.0), (0.86, 1.2), (1.05, 1.0), (3.36, 1.05), (3.50, 0.0)],
         [(0.62, 4), (0.86, 40), (1.05, 12), (1.38, 34), (1.52, 0), (1.72, 6), (1.92, 32), (2.04, 0), (2.24, 8), (2.92, 38), (3.14, 44), (3.32, 4), (3.5, 0)])
for u, big in ((1.52, 1.3), (2.04, 1.15), (3.32, 1.35)):
    cut(S(n, u), big, 0.13, 0.04)
    splash(S(n, u), target(n, 2.6 if u < 3 else 1.8), big)
circles(S(n, 1.52), target(n), 3, 3.6)
spot = Vector((0.0, GY, -DIST[n]))
ground(S(n, 3.32), spot, 8.0, 1.0)
great_jaw(S(n, 3.34), S(n, 3.62), S(n, 4.35), spot)
splash(S(n, 3.62), target(n, 5.0), 2.2)
circles(S(n, 3.62), target(n, 4.0), 4, 5.0)
crown(S(n, 3.62), spot, 5.5, 16, 3.6, 0.7)
ground(S(n, 3.62), spot, 11.0, 0.9)

# ---------------------------------------------------------------- dummy, camera shake
def dummy_state(u):
    """(distance, lean back, height) of the training dummy at timeline time u"""
    name = next((n for n, a in start.items() if n in DIST and a - 0.05 <= u < a + MOVES[n]["Keys"][-1]["t"] + 0.4), None)
    if not name:
        return None
    d = u - start[name]
    kick = 0.0
    for h, power in STRIKES[name]:
        if 0 <= d - h < 0.35 and not (name == "Devour" and h < 1):   # the first beat is a stomp, far from the dummy
            kick = max(kick, power * 14 * (1 - (d - h) / 0.35) ** 2)
    up = 0.0
    if name == "Bite" and 2.40 <= d < 3.1:
        up = 3.6 * math.sin(math.pi * (d - 2.40) / 0.7)
        kick += 80 * math.sin(math.pi * (d - 2.40) / 0.7)
    if name == "Devour" and 2.04 <= d < 3.34:
        up = curve([(2.04, 0), (2.5, 2.6), (2.95, 2.9), (3.34, 0.2)], d)
        kick += 30 * math.sin(math.pi * (d - 2.04) / 1.3)
    return DIST[name], kick, up


dummy = G["make_box"]("GsAl_Dummy", (0.8, 4.6, 0.8), G["make_mat"]("GsAl_Straw", (0.80, 0.62, 0.25)), coll)
cam = scn.camera
cam_home = cam.location.copy()
HITS = [(start[n] + h, p) for n in SRC for h, p in STRIKES[n]]
for f in range(int(TOTAL * FPS) + 1):
    u = f / FPS
    st = dummy_state(u)
    dist, kick, up = st if st else (60, 0, 0)
    m = T(0, GY + up, -dist) @ A(kick, 0, 0) @ T(0, 2.3, 0)
    dummy.matrix_world = to_bl(m)
    dummy.keyframe_insert("location", frame=f)
    dummy.keyframe_insert("rotation_quaternion" if dummy.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
    shake = max([p * 0.17 * (1 - (u - h) / 0.2) for h, p in HITS if 0 <= u - h < 0.2] or [0.0])
    cam.location = cam_home + Vector((0, shake * (1 if f % 2 else -1) * 0.6, shake * (1 if (f // 2) % 2 else -1)))
    cam.keyframe_insert("location", frame=f)
SPANS = [(label, int(a * FPS), int(b * FPS) - 1) for label, a, b in SPAN_T]
scn.timeline_markers.clear()
for label, first, _ in SPANS:
    scn.timeline_markers.new(label, frame=first)


for handler in list(bpy.app.handlers.frame_change_pre):     # left over from older preview viewers
    if handler.__name__ == "update" and "RANGES" in handler.__code__.co_names:
        bpy.app.handlers.frame_change_pre.remove(handler)


# ---------------------------------------------------------------- panel
class GSJ_OT_play(bpy.types.Operator):
    bl_idname = "gsjaw.play"
    bl_label = "Play"
    idx: bpy.props.IntProperty(default=0)
    slow: bpy.props.BoolProperty(default=False)

    def execute(self, context):
        s = bpy.data.scenes["Idle_GsJaw"]
        context.window.scene = s
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        s.frame_start, s.frame_end = (SPANS[self.idx][1], SPANS[self.idx][2]) if self.idx >= 0 else (0, SPANS[-1][2])
        s.render.fps = 20 if self.slow else FPS
        s.frame_set(s.frame_start)
        bpy.ops.screen.animation_play()
        return {"FINISHED"}


class GSJ_PT_panel(bpy.types.Panel):
    bl_label = "Greatsword examples"
    bl_idname = "GSJ_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Moves"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.4
        for i, (label, _, _) in enumerate(SPANS):
            row = col.row(align=True)
            op = row.operator("gsjaw.play", text=label, icon="PLAY")
            op.idx, op.slow = i, False
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("gsjaw.play", text="1/3")
            op.idx, op.slow = i, True
        col.separator()
        op = col.operator("gsjaw.play", text="Play all", icon="PLAY")
        op.idx, op.slow = -1, False
        self.layout.label(text="Space = pause")


for old_name in ("GSA_PT_panel", "GSJ_PT_panel", "GSJ_OT_play"):
    old = getattr(bpy.types, old_name, None)
    if old:
        bpy.utils.unregister_class(old)
for cls in (GSJ_OT_play, GSJ_PT_panel):
    bpy.utils.register_class(cls)
gm = next((o for o in coll.objects if o.name.endswith("Ground")), None)
if gm and gm.data.materials:
    gm.data.materials[0] = mat("GBL_Ground", (0.16, 0.15, 0.19), 1.0)
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "IMAGE_EDITOR":
        area.type = "VIEW_3D"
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
        sp.show_region_ui = True
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "Moves"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = 0, SPANS[-1][2]
scn.frame_set(0)

# ---------------------------------------------------------------- measured, not eyeballed
print("[GS JAW] sword axes: blade", LA, "width", WA, "unit", round(unit, 3), "objects", len(swords))
for name in ["Idle"] + list(SRC):
    a, dur = start[name], MOVES[name]["Keys"][-1]["t"]
    arm = blade = gap = 0.0
    low = 99.0
    for i in range(int(dur * 30)):
        u = i / 30
        W = world_of(spec, SEQ, a + u)
        inv = G["_solids"](W)
        arm = max(arm, G["_arm_hit"](W, "Right", inv), G["_arm_hit"](W, "Left", inv))
        blade = max(blade, G["_blade_hit"](W["MountR"], inv))
        low = min(low, (W["MountR"] @ T(0, 5.16, 0)).translation.y - GY)
        if name in SRC and SRC[name][0]["t"] <= u <= SRC[name][-1]["t"]:
            d = min((W["LeftHand"].translation - (W["MountR"] @ T(0, y, 0)).translation).length for y in (-0.75, -0.65, -0.55, -0.45, -0.35))
            gap = max(gap, d)
    print(f"{name:7s} arm-in-body {arm:.2f}  blade-in-body {blade:.2f}  left hand to hilt max {gap:.2f}  tip lowest {low:+.2f}")
    if name in SRC:
        for h, _ in STRIKES[name]:
            W = world_of(spec, SEQ, a + h)
            tip = (W["MountR"] @ T(0, 5.16, 0)).translation
            M0, M1 = world_of(spec, SEQ, a + h - 0.035)["MountR"], W["MountR"]
            v = (M1 @ Vector((0, 3.2, 0))) - (M0 @ Vector((0, 3.2, 0)))
            axis = (M1.to_3x3() @ Vector((0, 1, 0))).normalized()
            v -= axis * v.dot(axis)
            off = math.degrees((M1.to_3x3() @ Vector((-1, 0, 0))).angle(v)) if v.length > 0.25 else None
            print(f"   hit {h:.2f}: tip x {tip.x:+.1f}  y {tip.y - GY:+.1f}  z {tip.z:+.1f}   edge off the cut: "
                  + ("(no cut)" if off is None else f"{off:.0f} deg"))
