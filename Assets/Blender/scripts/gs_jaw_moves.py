"""GREATSWORD second rework - EVERY move (user 2026-12-08 "do all of them"), the poses. Two-handed, heavy, several beats, the edge leads
every cut. gs_jaw_all.py builds the preview with effects from these. Solving is slow, so each move is cached on its own:
set SOLVE = ["name", ...] before exec to solve only some of them in one go.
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


# ================================================================ the rest of the roster
# ---- 1 CINDER CLEAVE (the dash): coil, rush, cut across, cut back, step in and split it
c_coil1 = K2(0.20, "out", -1.15, 0.30, -6, -56, (0.20, 0.30, -1.00), RGT, WIDE, w=(-8, -34), nod=10)
c1 = K2(0.46, "in", -0.78, -0.60, -12, 44, (0.00, 0.35, -1.05), RGT, LUNGE, w=(-14, 34), nod=8)
c1b = K2(0.60, "out", -0.80, -0.55, -10, 66, (-0.12, 0.40, -1.00), (0.70, 0.55, -0.45), LUNGE, w=(-10, 38), nod=6)
c2 = K2(0.80, "in", -0.74, -0.62, -10, -22, (0.10, 0.45, -1.05), (0.65, 0.20, -0.73), LUNGE_R, w=(-12, -16), nod=6)
c_up = K2(1.04, "out", -0.50, -0.10, 10, -34, (0.05, 1.05, -1.00), UPB, STEP, w=(10, -20), nod=-8)
c3 = K2(1.24, "in", -0.95, -0.72, -16, 28, (0.00, 0.12, -1.05), (0.65, 0.20, -0.74), LUNGE, w=(-24, 14), nod=16)
CLEAVE = [c_coil1, HOLD(c_coil1, 0.30, -0.10), c1, HOLD(c1, 0.52), c1b, c2, HOLD(c2, 0.86), c_up, HOLD(c_up, 1.12, 0.05), c3, HOLD(c3, 1.55)]

# ---- 3 MAGMA CRUSHER (stun): a long coil, a wide hew, then the jaw-headed blade comes down like a hammer
m_coil = K2(0.45, "out", -1.05, 0.35, 4, -68, (0.20, 0.45, -1.00), RGT, WIDE, w=(4, -38), nod=2)
m1 = K2(0.82, "in", -0.78, -0.62, -12, 46, (0.00, 0.40, -1.05), RGT, LUNGE, w=(-14, 36), nod=8)
m_lift = K2(1.18, "inout", -0.55, 0.05, 14, -20, (0.00, 1.20, -1.00), UPB, WIDE, w=(14, -12), nod=-14)
m2 = K2(1.46, "in", -1.20, -0.70, -18, 28, (0.00, 0.08, -1.05), (0.65, 0.20, -0.74), LUNGE, w=(-26, 14), nod=18)
CRUSH = [m_coil, HOLD(m_coil, 0.64, -0.14), m1, HOLD(m1, 0.94), m_lift, HOLD(m_lift, 1.30, 0.08), m2, HOLD(m2, 1.90)]

# ---- 5 FLAME WAVE -> two jaws sent running along the ground
w_low = K2(0.30, "out", -1.30, 0.35, -14, -52, (0.15, 0.20, -1.00), RGT, WIDE, w=(-14, -32), nod=14)
w1 = K2(0.52, "in", -0.70, -0.55, -4, 24, (0.00, 0.70, -1.05), (0.45, 0.85, -0.30), LUNGE, w=(-4, 18), nod=-6)
w_top = K2(0.72, "out", -0.45, -0.10, 14, -16, (0.00, 1.15, -1.00), UPB, STEP, w=(12, -10), nod=-12)
w2 = K2(0.98, "in", -1.15, -0.70, -18, 28, (0.00, 0.08, -1.05), (0.65, 0.20, -0.74), LUNGE, w=(-26, 14), nod=16)
WAVE = [w_low, HOLD(w_low, 0.40, -0.10), w1, HOLD(w1, 0.60), w_top, HOLD(w_top, 0.84, 0.06), w2, HOLD(w2, 1.45)]

# ---- 6 LEAP SLAM (stun, on the spot): sink, spring, hang, come down into a ring of teeth
l_coil = K2(0.34, "out", -1.50, 0.30, -16, -30, (0.05, 0.35, -1.00), UPB, WIDE, w=(-14, -20), nod=16)
l_air = K2(0.66, "out", 1.90, -0.10, 18, -6, (0.00, 1.22, -1.00), UPB, SPLIT, w=(16, -4), nod=-14)
l_hit = K2(1.02, "in", -1.40, -0.60, -18, 28, (0.00, 0.05, -1.05), (0.65, 0.18, -0.75), LUNGE, w=(-26, 14), nod=20)
l_press = K2(1.24, "in", -1.60, -0.64, -22, 32, (-0.03, -0.02, -1.05), (0.65, 0.10, -0.76), LUNGE, w=(-28, 16), nod=22)
LEAP = [l_coil, HOLD(l_coil, 0.46, -0.12), l_air, HOLD(l_air, 0.86, 0.22), l_hit, HOLD(l_hit, 1.12), l_press, HOLD(l_press, 1.70)]

# ---- 7 BLAZING BLADE (buff): raise it, the jaw wakes along the blade, two pulses, snap
z_low = K2(0.28, "out", -1.00, 0.10, -8, -24, (0.10, 0.30, -1.00), UPR, WIDE, nod=12)
z_up = K2(0.56, "in", -0.45, 0.00, 8, -8, (0.00, 0.95, -1.00), UP, WIDE, nod=-16)
z_shake = K2(0.92, "inout", -0.60, 0.00, 10, 8, (0.00, 1.05, -1.00), UPL, WIDE, nod=-20)
z_snap = K2(1.18, "in", -0.90, -0.10, -8, -12, (0.00, 0.55, -1.00), UP, WIDE, nod=8)
BLAZE = [z_low, HOLD(z_low, 0.38), z_up, HOLD(z_up, 0.76), z_shake, z_snap, HOLD(z_snap, 1.42)]

# ---- 8 BLOODFIRE RAGE (buff): down over the sword, two heart beats, up with a roar
r_beat = K2(0.74, "in", -1.78, 0.00, -22, -10, (0.00, 0.35, -0.95), (0.45, 0.85, -0.25), KNEEL, w=(-20, -6), nod=34)
RAGE = [plant, HOLD(plant, 0.52, 0.08, "inout"), r_beat, HOLD(r_beat, 0.88, 0.10, "inout"), HOLD(r_beat, 1.00, -0.04, "in"),
        dict(roar, t=1.30), HOLD(roar, 1.75, -0.06)]

# ---- 9 EMBER HEART (party buff): beat the hilt against the chest twice, then lift it for everyone
h_out = K2(0.24, "out", -0.60, 0.05, 6, -8, (0.00, 0.60, -1.20), UP, WIDE, nod=-6)
h_in = K2(0.40, "in", -0.90, 0.00, -10, -8, (0.00, 0.35, -0.80), UPR, WIDE, nod=18)
h_out2 = K2(0.58, "out", -0.60, 0.05, 8, -8, (0.00, 0.62, -1.20), UP, WIDE, nod=-8)
h_in2 = K2(0.74, "in", -1.00, 0.00, -12, -8, (0.00, 0.32, -0.80), UPR, WIDE, nod=20)
h_lift = K2(1.12, "inout", -0.30, 0.00, 14, -6, (0.00, 1.20, -1.00), UP, WIDE, w=(14, -4), nod=-26)
HEART = [h_out, h_in, HOLD(h_in, 0.46), h_out2, h_in2, HOLD(h_in2, 0.80), h_lift, HOLD(h_lift, 1.55, -0.06)]

# ---- 10 PARRY: side on, the blade barred across, waiting
p_set = K2(0.26, "out", -0.85, 0.15, 2, 20, (0.00, 0.55, -1.05), UPL, WIDE, w=(2, 14), nod=4)
p_deep = K2(0.46, "in", -1.05, 0.20, 0, 28, (0.00, 0.50, -1.05), UPL, WIDE, w=(0, 18), nod=6)
PARRY = [p_set, p_deep, HOLD(p_deep, 1.10, 0.05, "inout"), HOLD(p_deep, 1.80, -0.03, "inout")]

# ---- 10b PARRY COUNTER: throw the blow off upward, then bite it down
q_low = K2(0.12, "out", -1.20, 0.05, -8, 40, (-0.10, 0.30, -1.00), UPL, WIDE, w=(-8, 26), nod=8)
q1 = K2(0.30, "in", -0.60, -0.55, 4, -14, (0.05, 0.80, -1.05), (0.45, 0.85, -0.28), LUNGE_R, w=(2, -10), nod=-6)
q_top = K2(0.46, "out", -0.45, -0.20, 14, -32, (0.05, 1.15, -1.00), UPB, STEP, w=(12, -18), nod=-10)
q2 = K2(0.68, "in", -1.15, -0.70, -18, 28, (0.00, 0.08, -1.05), (0.65, 0.18, -0.75), LUNGE, w=(-26, 14), nod=16)
COUNTER = [q_low, q1, HOLD(q1, 0.36), q_top, HOLD(q_top, 0.52), q2, HOLD(q2, 1.05)]

# ---- 11 SANGUINE BULWARK: drive down behind the blade, the jaws close round YOU, hold, burst out
u_up = K2(0.24, "out", -0.40, 0.05, 10, -8, (0.00, 1.15, -1.00), UP, WIDE, nod=-8)
u_down = K2(0.46, "in", -1.45, 0.20, -8, 10, (0.00, 0.30, -1.05), UPL, KNEEL, w=(-8, 8), nod=14)
u_burst = K2(1.98, "in", -0.35, 0.05, 16, -10, (0.00, 1.15, -1.00), UP, WIDE, w=(14, -6), nod=-24)
BULWARK = [u_up, u_down, HOLD(u_down, 1.10, 0.04, "inout"), HOLD(u_down, 1.76, -0.08, "inout"), u_burst, HOLD(u_burst, 2.35, -0.05)]

# name : (label, keys, end, strikes (time, weight), dummy distance or None, travel [(time, studs)])
ROSTER = [
    ("Basic", "Basic x3", BASIC, 3.80, ((0.58, 1.0), (0.84, 0.7), (1.40, 1.0), (1.80, 0.7), (2.52, 1.4), (2.96, 1.9)), 5.6,
     [(0.0, 0), (0.48, -0.2), (0.58, 0.6), (1.24, 0.6), (1.40, 1.1), (2.22, 1.0), (2.52, 1.7), (3.3, 1.7), (3.8, 0)]),
    ("Cleave", "1 Cinder Cleave", CLEAVE, 2.00, ((0.46, 1.1), (0.80, 1.1), (1.24, 1.8)), 11.0,
     [(0.0, 0), (0.30, -0.6), (0.46, 4.6), (0.80, 5.4), (1.24, 6.4), (1.55, 6.4), (2.0, 0)]),
    ("Bite", "2 Molten Twist (bite)", BITE, 3.30, ((0.92, 1.0), (1.10, 1.8), (1.34, 0.8), (1.58, 0.8), (1.80, 0.8), (1.98, 0.8), (2.40, 1.6)), 7.0,
     [(0.0, 0), (0.66, -0.5), (0.92, 2.2), (2.14, 2.2), (2.40, 1.6), (3.3, 0)]),
    ("Crush", "3 Magma Crusher (stun)", CRUSH, 2.35, ((0.82, 1.4), (1.46, 2.2)), 6.4,
     [(0.0, 0), (0.64, -0.2), (0.82, 1.2), (1.30, 1.2), (1.46, 2.0), (1.90, 2.0), (2.35, 0)]),
    ("Devour", "4 Volcanic Plunge (AoE)", DEVOUR, 4.75, ((0.34, 0.8), (1.52, 1.4), (2.04, 1.3), (3.32, 1.8), (3.62, 2.4)), 6.4,
     [(0.0, 0), (1.38, 0), (1.52, 0.8), (2.04, 1.4), (2.66, 1.2), (3.32, 2.4), (4.0, 2.4), (4.75, 0)]),
    ("Wave", "5 Flame Wave", WAVE, 1.90, ((0.52, 1.0), (0.98, 1.8)), 13.0, [(0.0, 0), (0.40, -0.2), (0.52, 0.6), (0.98, 1.2), (1.45, 1.2), (1.9, 0)]),
    ("Leap", "6 Leap Slam (stun)", LEAP, 2.15, ((1.02, 2.4), (1.24, 1.2)), 6.4, [(0.0, 0), (0.46, 0), (1.02, 1.4), (1.70, 1.4), (2.15, 0)]),
    ("Blaze", "7 Blazing Blade (buff)", BLAZE, 1.80, ((0.56, 0.7), (1.18, 1.0)), None, [(0.0, 0), (1.8, 0)]),
    ("Rage", "8 Bloodfire Rage (buff)", RAGE, 2.15, ((0.34, 0.8), (0.74, 0.6), (1.30, 1.6)), None, [(0.0, 0), (2.15, 0)]),
    ("Heart", "9 Ember Heart (buff)", HEART, 1.95, ((0.40, 0.8), (0.74, 1.0), (1.12, 1.2)), None, [(0.0, 0), (1.95, 0)]),
    ("Parry", "10 Parry", PARRY, 2.20, ((0.46, 0.5),), 6.0, [(0.0, 0), (2.2, 0)]),
    ("Counter", "10b Parry counter", COUNTER, 1.45, ((0.30, 1.2), (0.68, 2.0)), 7.6, [(0.0, 0), (0.12, 0), (0.30, 2.2), (0.68, 2.8), (1.05, 2.8), (1.45, 0)]),
    ("Bulwark", "11 Sanguine Bulwark", BULWARK, 2.75, ((0.46, 1.2), (1.98, 1.8)), None, [(0.0, 0), (2.75, 0)]),
]
SRC = {r[0]: r[2] for r in ROSTER}
LABEL = {r[0]: r[1] for r in ROSTER}
END = {r[0]: r[3] for r in ROSTER}
STRIKES = {r[0]: r[4] for r in ROSTER}
DIST = {r[0]: r[5] for r in ROSTER}
TRAVEL = {r[0]: r[6] for r in ROSTER}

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



# ---------------------------------------------------------------- solve (or recall) each move on its own
CACHE_DIR = os.path.join(REPO, "Assets", "Blender", "GreatswordRework2", "pose_cache")
os.makedirs(CACHE_DIR, exist_ok=True)
_own = read("gs_jaw_moves.py")
_solver = _own[:_own.index("# " + "-" * 64 + " the moves")] + _own[_own.index(chr(10) + "# " + "-" * 64 + " dense solve"):]
_solver += "".join(read(n) for n in ("gs_all_onehand.py", "gs_grip_solver.py", "gs_moves_v3.py", "class_idle_common.py"))


def stamp(name):
    what = repr(SRC.get(name)) + repr(END.get(name)) + repr(FIXED_EDGE.get(name))
    return hashlib.sha1((_solver + what).encode("utf-8")).hexdigest()


def recall(name):
    p = os.path.join(CACHE_DIR, name + ".json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        d = json.load(fh)
    if d["stamp"] != STAMPS[name]:
        return None
    return [dict(k, pose={j: Matrix(v) for j, v in k["pose"].items()}) for k in d["keys"]]


def remember(name, keys):
    with open(os.path.join(CACHE_DIR, name + ".json"), "w", encoding="utf-8") as fh:
        json.dump({"stamp": STAMPS[name], "keys": [dict(k, pose={j: [list(r) for r in v] for j, v in k["pose"].items()}) for k in keys]}, fh)


STAMPS = {n: stamp(n) for n in ["Idle"] + list(SRC)}   # before solving: solving writes helper values into the keys
MOVES, SOLVED = {}, []
for name in ["Idle"] + list(SRC):
    keys = recall(name)
    if keys is None:
        if globals().get("SOLVE") is not None and name not in SOLVE:
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            keys = idle_keys() if name == "Idle" else dense(name, SRC[name])
        remember(name, keys)
        SOLVED.append(name)
    MOVES[name] = {"Strike": 0 if name == "Idle" else STRIKES[name][0][0], "Keys": keys}
MISSING = [n for n in ["Idle"] + list(SRC) if n not in MOVES]
print("[GS moves] solved now:", SOLVED, " still missing:", MISSING)
