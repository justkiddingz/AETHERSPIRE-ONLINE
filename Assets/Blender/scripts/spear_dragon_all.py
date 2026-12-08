"""SPEAR - "THUNDER DRAGON" (user 2026-12-08: the wind spear was not cool enough -> A thunder dragon, gold + black, ALL moves new).
The hero is a black-and-gold serpent dragon that lives on the spear: it coils, flies out with the thrust, circles, dives and
bites; lightning is the second voice. New stance, new 3-hit basic, 11 new moves, on the real character with the real spear.
Preview only, writes no game files. One Play button per move (N panel, tab SpearDragon).
    exec(open(r"<repo>/Assets/Blender/scripts/spear_dragon_all.py", encoding="utf-8").read())
"""
import bpy, bmesh, math, os, io, contextlib, random
from mathutils import Vector, Matrix, Quaternion

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")
SCR = os.path.join(REPO, "Assets", "Blender", "scripts")
V = Vector

_old = bpy.data.scenes.get("Idle_SpearDragon")
if _old:
    for _o in list(_old.collection.objects):
        bpy.data.objects.remove(_o, do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)

# ============================================================================================ rig + real spear
G = {"__name__": "speardragon"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(os.path.join(SCR, "class_idle_common.py"), encoding="utf-8").read(), G)
    if not bpy.data.collections.get("Spear"):
        exec(open(os.path.join(SCR, "spear_lowpoly.py"), encoding="utf-8").read(), {"__name__": "spear_lib"})
T, A, fk, pose_at, to_bl, GY, MoveSpec = (G[n] for n in ("T", "A", "fk", "pose_at", "to_bl", "GROUND_Y", "MoveSpec"))
body_at, curve_at, warnings = G["body_at"], G["curve_at"], G["warnings"]
PB = G["PB"]
FPS = 30
G["FPS"] = FPS
TIP, BUTT = 1.80 * 2.85, -0.68 * 2.85

IS = G["IdleSpec"]("SpearDragon", "thunder dragon spear", 1.0, 1, None, meshesR=("Spear",),
                   camera=((-8.5, -11.5, 4.2), (0.0, -1.0, 2.2), 34))
IS.ref_torso = None

# ============================================================================================ poses
EDGE, SIDE = (1, 0, 0), (0, 1, 0)


def K(t, ease, rp, rr, wa, grip, head, edge=EDGE, left=1.25, rf=(0.62, 0.55, -50, 0), lf=(-0.5, -0.6, -2, 0), neck=None,
      rpole=None, lpole=None):
    """left = number -> left hand on the shaft that far up from the right hand; ((wrist),(finger),(up)) -> free hand"""
    d = dict(t=t, ease=ease, root=(rp, rr), waist=wa, rf=rf, lf=lf, Rhold=(grip, head, edge),
             neck=neck or (2, -(rr[1] + wa[1]) * 0.8, 0))
    if isinstance(left, tuple):
        d["Lfree"] = left
    else:
        d["Lon"] = left
    if rpole:
        d["rpole"] = rpole
    if lpole:
        d["lpole"] = lpole
    return d


def reach_fit(k):
    """move the spear until both hands are inside the arm reach and the shaft is outside the chest, hips and head"""
    tr = {"Root": T(*k["root"][0]) @ A(*k["root"][1]), "Waist": A(*k["waist"])}
    if "neck" in k:
        tr["Neck"] = A(*k["neck"])
    W = fk(tr)
    shoulders = [(W["UpperTorso"] @ T(s_ * 0.7, 0.507, 0)).translation for s_ in (1, -1)]
    boxes = [(W[n].inverted(), W[n].to_3x3(), V(G["SIZES"][n]) * 0.5 + V((0.1, 0.0, 0.1))) for n in ("UpperTorso", "LowerTorso", "Head")]
    grip, head, edge = k["Rhold"]
    grip, head = V(grip), V(head).normalized()
    for it in range(48):
        piv = G["item_frame"](grip, head, edge)
        worst, where = V((0, 0, 0)), 0.0
        base, axis_ = piv.translation, piv.col[1].xyz
        for j in range(26):
            s_ = BUTT + (TIP - BUTT) * j / 25
            p = base + axis_ * s_
            for inv, rot, half in boxes:
                q = inv @ p
                if abs(q.x) < half.x and abs(q.y) < half.y and abs(q.z) < half.z:
                    dx, dz = half.x - abs(q.x), half.z - abs(q.z)
                    out = V((math.copysign(dx, q.x), 0, 0)) if dx < dz * 0.8 else V((0, 0, -dz if q.z < 0.25 else dz))
                    out = rot @ out
                    if out.length > worst.length:
                        worst, where = out, s_
        if worst.length > 0.01:
            if abs(where) < 1.3:
                grip += worst * 0.5
            else:
                grip += worst * 0.15
                head = (head + worst * (0.35 / where)).normalized()
        wants = [(0, (G["hold_hand"](G["item_frame"](grip, head, edge)) @ T(0, 0.113, 0)).translation)]
        if "Lon" in k:
            wants.append((1, (G["hold_hand"](G["item_frame"](grip, head, edge), slide=k["Lon"]) @ T(0, 0.113, 0)).translation))
        push = V((0, 0, 0))
        for i, p in wants:
            d = p - shoulders[i]
            if d.length > 1.2:
                push -= d.normalized() * (d.length - 1.2) * 0.6
        grip += push
        if push.length < 0.01 and (worst.length <= 0.02 or it > 24):
            break
    k["Rhold"] = (tuple(grip), tuple(head), edge)


def left_frame(k):
    if "Lon" in k:
        return G["hold_hand"](G["item_frame"](*k["Rhold"]), slide=k["Lon"])
    return G["free_hand"](*k["Lfree"])


def swing(a, b, al):
    """spear direction between two keys: turn round the body (yaw / pitch), never through it or the ground"""
    a, b = V(a).normalized(), V(b).normalized()
    if abs(a.y) > 0.93 or abs(b.y) > 0.93 or a.angle(b) < 0.9:
        return tuple(Quaternion().slerp(a.rotation_difference(b), al) @ a)
    ya, yb = math.atan2(a.x, -a.z), math.atan2(b.x, -b.z)
    d = (yb - ya + math.pi) % math.tau - math.pi
    if abs(d) > 2.6:  # nearly opposite: go by the right (spear) side
        d = abs(d) if math.sin(ya + abs(d) / 2) > 0 else -abs(d)
    y = ya + d * al
    pt = math.asin(a.y) + (math.asin(b.y) - math.asin(a.y)) * al
    return (math.sin(y) * math.cos(pt), math.sin(pt), -math.cos(y) * math.cos(pt))


def mix(a, b, al):
    return tuple(x + (y - x) * al for x, y in zip(a, b))


def dense_keys(name, src):
    """an IK pose every frame, interpolated in HAND / SPEAR space, so the game's joint blending cannot swing the spear astray"""
    keys = []
    prev = None
    for i, raw in enumerate(src):
        k = dict(raw)
        reach_fit(k)
        if prev is None:
            keys.append({"t": k["t"], "ease": None, "twoHand": 0, "pose": G["solve_idle_key"](k, IS, f"{name}[{i}]")})
            prev = k
            continue
        n = max(1, int(round((k["t"] - prev["t"]) * FPS)))
        for j in range(1, n + 1):
            al = G["ease"](j / n, k["ease"])
            if j == n:
                m = k
            else:
                m = dict(root=(mix(prev["root"][0], k["root"][0], al), mix(prev["root"][1], k["root"][1], al)),
                         waist=mix(prev["waist"], k["waist"], al), neck=mix(prev["neck"], k["neck"], al),
                         rf=mix(prev["rf"], k["rf"], al), lf=mix(prev["lf"], k["lf"], al),
                         rpole=mix(prev.get("rpole", (0.8, -1, 0.4)), k.get("rpole", (0.8, -1, 0.4)), al),
                         lpole=mix(prev.get("lpole", (-0.8, -1, 0.2)), k.get("lpole", (-0.8, -1, 0.2)), al),
                         Rhold=(mix(prev["Rhold"][0], k["Rhold"][0], al), swing(prev["Rhold"][1], k["Rhold"][1], al),
                                mix(prev["Rhold"][2], k["Rhold"][2], al)))
                if "Lon" in prev and "Lon" in k:
                    m["Lon"] = prev["Lon"] + (k["Lon"] - prev["Lon"]) * al
                reach_fit(m)
            label = f"{name}[{i}.{j}]"
            if "Lon" in m or j == n:
                pose = G["solve_idle_key"](m, IS, label)
            else:
                pose = G["solve_idle_key"](m, IS, label)
                F0, F1 = left_frame(prev), left_frame(k)
                F = F0.to_quaternion().slerp(F1.to_quaternion(), al).to_matrix().to_4x4()
                F.translation = F0.translation.lerp(F1.translation, al)
                G["solve_arm"](pose, fk(pose), "Left", F, m["lpole"], label)
            keys.append({"t": round(prev["t"] + (k["t"] - prev["t"]) * j / n, 4), "ease": "linear", "twoHand": 0, "pose": pose})
        prev = k
    return keys


# the new guard: low, bladed, spear at the hip pointing forward and down, the free left palm held out
LF_PALM = ((-0.75, 0.15, -1.35), (0.1, 0.35, -1.0), (0, 1, 0))
GUARD = K(0.0, None, (0.0, -0.55, 0.1), (4, -38, 0), (-6, -18, 0), (1.12, -0.35, -0.05), (-0.26, -0.26, -1.0), left=LF_PALM,
          rf=(0.7, 0.62, -62, 0), lf=(-0.45, -0.7, -6, 0))


def G0(t, ease="inout"):
    return dict(GUARD, t=t, ease=ease)


RF_W, LF_W = (0.55, 0.6, -45, 0), (-0.45, -0.5, -4, 0)
RF_L, LF_L = (0.55, 0.62, -48, 0), (-0.4, -1.22, 0, 0)
RF_T, LF_T = (0.42, 0.1, -22, 0), (-0.42, -0.15, -4, 0)


def draw(t, ease, low=-0.7, back=0.35):  # spear pulled far back at the hip
    return K(t, ease, (0.08, low, back), (6, -48, 0), (4, -26, 0), (1.05, -0.35, 0.95), (-0.18, 0.04, -1.0), left=1.35, rf=RF_W, lf=LF_W,
             rpole=(1, -0.4, 0.6))


def thrust(t, ease, low=-0.8, z=-0.55, y=-0.15, pitch=0.02, turn=-40):  # spear driven straight out
    return K(t, ease, (0.0, low, z), (-14, turn, 0), (-10, -20, 0), (0.35, y, -1.1), (-0.03, pitch, -1.0), left=0.75, rf=RF_L, lf=LF_L)


def twirl(a, t, y=1.75):  # the spear flat above the head
    return K(t, "linear", (0.0, -0.1, 0.05), (6, -22, 0), (10, -14, 0), (0.28, y, 0.05), (math.cos(a), 0.34, -math.sin(a)), SIDE, left=0.35,
             rf=RF_T, lf=LF_T)


def front_spin(a, t):  # a rotor in front of the chest
    return K(t, "linear", (0.04, -0.7, 0.15), (2, -14, 0), (-2, -10, 0), (0.18, -0.02, -0.75), (math.sin(a), math.cos(a), -0.22), (0, 0, -1),
             left=0.4, rf=RF_W, lf=LF_W)


# ---------------------------------------------------------------- basic (same strike times as the live combo)
MOVES_SRC = {}


def move(name, end, strikes, keys, **kw):
    MOVES_SRC[name] = dict(end=end, strikes=strikes, keys=keys, **kw)


move("B1", 0.55, (0.22,), [G0(0.0, None), draw(0.11, "out", -0.65, 0.25), thrust(0.22, "in"), thrust(0.33, "out"), G0(0.55)])
move("B2", 0.60, (0.26,), [G0(0.0, None),
    K(0.12, "out", (0.05, -0.85, 0.1), (8, -52, 0), (4, -28, 0), (0.95, -0.55, 0.3), (0.35, -0.55, -0.75), left=1.1, rf=RF_W, lf=LF_W),
    K(0.26, "in", (0.0, -0.6, -0.15), (-4, -4, 0), (0, 6, 0), (0.25, 0.35, -0.95), (-0.55, 0.55, -0.62), left=0.9, rf=(0.5, 0.6, -35, 0), lf=(-0.45, -0.95, 8, 0)),
    K(0.40, "out", (0.0, -0.55, -0.15), (-2, 10, 0), (4, 14, 0), (0.0, 0.75, -0.75), (-0.62, 0.74, -0.2), left=0.8, rf=(0.5, 0.6, -35, 0), lf=(-0.45, -0.95, 8, 0)),
    G0(0.60)])
_b3 = [G0(0.0, None)] + [twirl(math.pi / 2 + i / 6 * math.tau, 0.06 + i * 0.033) for i in range(7)]
_b3 += [draw(0.31, "out", -0.7, 0.4), thrust(0.42, "in", -0.95, -0.75, -0.3, -0.02), thrust(0.62, "out", -0.95, -0.75, -0.32, -0.02), G0(0.90)]
move("B3", 0.90, (0.42,), _b3)

# ---------------------------------------------------------------- 1 Dragon Pierce (dash, three jabs, rising rip)
move("Lunge", 1.35, (0.28, 0.40, 0.52, 0.84), [G0(0.0, None),
    draw(0.06, "out", -0.75, 0.35),
    K(0.17, "linear", (0.0, -0.95, -0.2), (-22, -40, 0), (-8, -22, 0), (0.85, -0.45, 0.35), (-0.12, 0.06, -1.0), left=1.3, rf=(0.45, 0.6, -35, 0.55), lf=(-0.35, -0.95, 0, 0)),
    thrust(0.28, "in"), draw(0.34, "out", -0.75, 0.05), thrust(0.40, "in", -0.82, -0.55, 0.15, 0.12), draw(0.46, "out", -0.8, 0.05),
    thrust(0.52, "in", -0.95, -0.55, -0.4, -0.06),
    K(0.70, "out", (0.05, -1.15, 0.0), (14, -58, 0), (8, -30, 0), (1.0, -0.65, 0.5), (0.1, -0.5, -0.85), left=1.15, rf=RF_W, lf=LF_W),
    K(0.84, "in", (0.0, -0.5, -0.1), (8, 8, 0), (10, 12, 0), (0.15, 0.95, -0.65), (-0.2, 0.96, -0.22), left=0.7, rf=(0.5, 0.55, -35, 0), lf=(-0.45, -0.85, 8, 0)),
    K(1.05, "linear", (0.0, -0.5, -0.1), (8, 10, 0), (10, 13, 0), (0.13, 0.98, -0.63), (-0.22, 0.96, -0.18), left=0.7, rf=(0.5, 0.55, -35, 0), lf=(-0.45, -0.85, 8, 0)),
    G0(1.35)], travel=[(0.0, 0), (0.05, 0.5), (0.28, 11.0), (1.35, 11.0)])

# ---------------------------------------------------------------- 2 Dragon Circle (3 turns overhead, then a low crescent sweep)
_c = [G0(0.0, None), twirl(math.pi / 2, 0.30)]
_c += [twirl(math.pi / 2 + i / 8 * math.tau, 0.40 + i * 0.7 / 24) for i in range(1, 25)]
_c += [K(1.24, "out", (0.05, -0.6, 0.15), (4, -70, 0), (0, -34, 0), (0.9, 0.35, 0.35), (0.85, 0.05, 0.5), SIDE, left=1.0, rf=RF_W, lf=LF_W),
       K(1.38, "in", (0.0, -1.05, -0.2), (-14, 20, 0), (-6, 26, 0), (0.45, -0.75, -1.1), (-0.9, -0.16, -0.35), SIDE, left=0.9, rf=(0.75, 0.55, -55, 0), lf=(-0.7, -0.75, 20, 0)),
       K(1.62, "linear", (0.0, -1.05, -0.2), (-14, 24, 0), (-6, 30, 0), (0.4, -0.75, -1.1), (-0.95, -0.16, -0.2), SIDE, left=0.9, rf=(0.75, 0.55, -55, 0), lf=(-0.7, -0.75, 20, 0)),
       G0(1.95)]
move("Circle", 1.95, (0.62, 0.86, 1.10, 1.38), _c)

# ---------------------------------------------------------------- 3 Heaven Nail (three stabs, hop, drive it down)
def stab_down(t, ease):
    return K(t, ease, (0.0, -0.85, -0.45), (-20, -32, 0), (-12, -18, 0), (0.32, 0.25, -1.0), (0.0, -0.24, -1.0), left=0.8, rf=(0.52, 0.7, -42, 0), lf=(-0.38, -1.05, 0, 0))


def stab_up(t, ease):
    return K(t, ease, (0.04, -0.5, 0.05), (-6, -40, 0), (-6, -22, 0), (0.75, 0.75, -0.05), (-0.08, -0.3, -1.0), left=1.0, rf=RF_W, lf=LF_W)


move("Nail", 1.75, (0.36, 0.52, 0.68, 1.12), [G0(0.0, None), stab_up(0.22, "out"), stab_down(0.36, "in"), stab_up(0.44, "out"), stab_down(0.52, "in"),
    stab_up(0.60, "out"), stab_down(0.68, "in"),
    K(0.92, "out", (0.0, -0.2, 0.1), (14, -14, 0), (8, -10, 0), (1.05, 1.2, -0.5), (-0.12, -0.9, -0.42), left=-0.6, rf=(0.45, 0.4, -35, 0.7), lf=(-0.45, -0.35, 0, 0.55)),
    K(1.12, "in", (0.0, -1.35, -0.55), (-32, -12, 0), (-14, -8, 0), (0.85, -0.2, -1.2), (-0.08, -0.95, -0.28), left=-0.6, rf=(0.6, 0.55, -40, 0), lf=(-0.5, -1.1, 8, 0)),
    K(1.42, "linear", (0.0, -1.32, -0.55), (-31, -12, 0), (-13, -8, 0), (0.85, -0.2, -1.2), (-0.08, -0.95, -0.28), left=-0.6, rf=(0.6, 0.55, -40, 0), lf=(-0.5, -1.1, 8, 0)),
    G0(1.75)], lift=[(0.0, 0), (0.74, 0), (0.92, 2.6), (1.0, 2.4), (1.12, 0), (1.75, 0)])

# ---------------------------------------------------------------- 4 Dragon Fangs (four fan jabs, a stepping bite)
_f = [G0(0.0, None), draw(0.28, "out")]
for i, (tm, yw) in enumerate(((0.40, -0.35), (0.52, 0.30), (0.64, -0.18), (0.76, 0.18))):
    _f.append(K(tm, "in", (0.0, -0.75, -0.45), (-10, -40 - yw * 22, 0), (-8, -20 - yw * 20, 0), (0.35 + yw * 0.4, -0.1, -1.05), (yw, 0.04, -1.0), left=0.8, rf=RF_L, lf=LF_L))
    _f.append(K(tm + 0.06, "out", (0.04, -0.65, -0.05), (-2, -46, 0), (0, -26, 0), (0.85, -0.3, 0.1), (-0.12, 0.08, -1.0), left=1.2, rf=RF_W, lf=LF_W))
_f += [draw(0.92, "out", -1.0, 0.5), thrust(1.08, "in", -1.05, -0.85, -0.35, 0.0), thrust(1.30, "out", -1.05, -0.85, -0.37, 0.0), G0(1.60)]
move("Fangs", 1.60, (0.40, 0.52, 0.64, 0.76, 1.08), _f)

# ---------------------------------------------------------------- 5 Dragon Coil (five stabs, spin, the crushing thrust)
_x = [G0(0.0, None), draw(0.28, "out", -0.95, 0.25)]
for i in range(5):
    tm = 0.40 + i * 0.11
    _x.append(thrust(tm, "in", -1.0, -0.45, (-0.45, 0.1, -0.25, 0.25, -0.1)[i], (0.0, 0.1, 0.03, 0.14, 0.05)[i]))
    _x.append(K(tm + 0.055, "out", (0.02, -0.9, -0.1), (-4, -42, 0), (-2, -24, 0), (0.8, -0.4, 0.05), (-0.1, 0.06, -1.0), left=1.2, rf=RF_W, lf=LF_W))
_x += [twirl(math.pi / 2, 0.98), twirl(math.pi, 1.03), twirl(1.5 * math.pi, 1.08), twirl(2 * math.pi, 1.13),
       draw(1.24, "out", -1.1, 0.5), thrust(1.38, "in", -1.1, -0.9, -0.4, 0.0), thrust(1.62, "out", -1.1, -0.9, -0.42, 0.0), G0(1.90)]
move("Coil", 1.90, (0.40, 0.51, 0.62, 0.73, 0.84, 1.38), _x)

# ---------------------------------------------------------------- 6 Heaven Dive (leap high, fall as the dragon)
move("Dive", 1.95, (0.98,), [G0(0.0, None),
    K(0.26, "out", (0.0, -1.2, 0.3), (24, -30, 0), (10, -16, 0), (1.05, -0.65, 0.35), (0.1, -0.35, 0.92), left=-0.8, rf=(0.72, 0.7, -45, 0), lf=(-0.65, -0.5, 0, 0)),
    K(0.50, "out", (0.0, 0.2, 0.0), (-10, -12, 0), (-6, -8, 0), (1.15, 1.25, -0.1), (0.05, 0.55, 0.83), left=-0.5, rf=(0.45, 0.45, -35, 1.0), lf=(-0.45, -0.2, 0, 0.75)),
    K(0.74, "inout", (0.0, 0.2, 0.0), (10, -10, 0), (8, -6, 0), (1.1, 1.3, -0.4), (-0.1, -0.5, -0.86), left=-0.5, rf=(0.45, 0.45, -35, 1.0), lf=(-0.45, -0.2, 0, 0.75)),
    K(0.98, "in", (0.0, -1.45, -0.6), (-36, -10, 0), (-15, -6, 0), (0.85, -0.3, -1.2), (-0.08, -0.92, -0.38), left=-0.6, rf=(0.65, 0.5, -35, 0), lf=(-0.55, -1.1, 8, 0)),
    K(1.45, "linear", (0.0, -1.42, -0.6), (-35, -10, 0), (-14, -6, 0), (0.85, -0.3, -1.2), (-0.08, -0.92, -0.38), left=-0.6, rf=(0.65, 0.5, -35, 0), lf=(-0.55, -1.1, 8, 0)),
    G0(1.95)], travel=[(0.0, 0), (0.3, 0), (0.98, 11.0), (1.95, 11.0)],
    lift=[(0.0, 0), (0.3, 0), (0.55, 6.5), (0.76, 8.0), (0.98, 0), (1.95, 0)])

# ---------------------------------------------------------------- 7 Dragon Mark (the dragon climbs the blade)
move("Mark", 1.15, (0.55,), [G0(0.0, None),
    K(0.22, "out", (0.0, -0.4, 0.05), (2, -10, 0), (0, -8, 0), (0.75, 0.15, -0.75), (-0.82, 0.55, -0.15), left=0.6, rf=RF_W, lf=LF_W),
    K(0.55, "inout", (0.0, -0.4, 0.05), (2, -10, 0), (0, -8, 0), (0.75, 0.2, -0.78), (-0.82, 0.55, -0.15), left=2.0, rf=RF_W, lf=LF_W),
    K(0.72, "out", (0.0, -0.5, 0.0), (4, -26, 0), (2, -14, 0), (1.15, 0.1, -0.35), (0.3, 0.15, -0.94), left=LF_PALM, rf=RF_W, lf=LF_W),
    K(0.90, "linear", (0.0, -0.5, 0.0), (4, -26, 0), (2, -14, 0), (1.15, 0.1, -0.35), (0.3, 0.15, -0.94), left=LF_PALM, rf=RF_W, lf=LF_W),
    G0(1.15)])

# ---------------------------------------------------------------- 8 Tailwind (slam the butt into the ground)
move("Banner", 1.10, (0.46,), [G0(0.0, None),
    K(0.26, "out", (0.0, -0.1, 0.0), (6, -14, 0), (4, -10, 0), (0.95, 0.85, -0.55), (0.02, 1.0, -0.05), left=((-1.35, 0.7, -0.45), (-0.5, 0.8, -0.3), (0, 1, 0)), rf=RF_W, lf=(-0.5, -0.45, -4, 0.7)),
    K(0.46, "in", (0.0, -0.95, 0.0), (-4, -14, 0), (-4, -8, 0), (1.0, -0.3, -0.75), (0.02, 1.0, -0.05), left=((-1.5, -0.1, -0.3), (-0.9, -0.3, -0.2), (0, 1, 0)), rf=(0.75, 0.45, -35, 0), lf=(-0.75, -0.55, 10, 0)),
    K(0.80, "linear", (0.0, -0.95, 0.0), (-4, -14, 0), (-4, -8, 0), (1.0, -0.3, -0.75), (0.02, 1.0, -0.05), left=((-1.5, -0.1, -0.3), (-0.9, -0.3, -0.2), (0, 1, 0)), rf=(0.75, 0.45, -35, 0), lf=(-0.75, -0.55, 10, 0)),
    G0(1.10)])

# ---------------------------------------------------------------- 9 Dragon Ascension (spear to heaven)
move("Ascend", 1.70, (0.80,), [G0(0.0, None),
    K(0.34, "out", (0.0, -1.0, 0.1), (-8, -24, 0), (-8, -14, 0), (0.7, -0.4, -0.55), (0.0, 1.0, 0.0), left=0.7, rf=RF_W, lf=LF_W, neck=(-14, 30, 0)),
    K(0.80, "inout", (0.0, -0.15, 0.05), (10, -6, 0), (6, -4, 0), (0.75, 1.55, -0.2), (0.04, 1.0, 0.02), left=((-1.25, -0.5, -0.3), (-0.4, -0.9, -0.2), (-1, 0, 0)), rf=(0.65, 0.4, -30, 0), lf=(-0.65, -0.4, 12, 0), neck=(22, 8, 0)),
    K(1.30, "linear", (0.0, -0.15, 0.05), (11, -6, 0), (7, -4, 0), (0.75, 1.6, -0.2), (0.04, 1.0, 0.02), left=((-1.25, -0.52, -0.3), (-0.4, -0.9, -0.2), (-1, 0, 0)), rf=(0.65, 0.4, -30, 0), lf=(-0.65, -0.4, 12, 0), neck=(24, 8, 0)),
    G0(1.70)])

# ---------------------------------------------------------------- 10 Lightning Step (spinning vault)
move("Step", 0.90, (0.30,), [G0(0.0, None),
    K(0.14, "out", (0.05, -1.1, 0.2), (8, -30, 0), (4, -18, 0), (1.1, -0.5, 0.25), (0.2, -0.3, 0.93), left=((-0.95, -0.35, -0.9), (0.0, -0.2, -1.0), (0, 1, 0)), rf=RF_W, lf=LF_W),
    K(0.30, "in", (0.0, -0.3, 0.0), (-10, -14, 0), (-6, -8, 0), (1.2, 0.2, 0.15), (0.35, 0.1, 0.93), left=((-1.3, 0.5, -0.5), (-0.6, 0.5, -0.6), (0, 1, 0)), rf=(0.4, 0.45, -35, 0.9), lf=(-0.4, -0.25, -4, 0.8)),
    K(0.60, "linear", (0.0, -0.3, 0.0), (-8, -14, 0), (-6, -8, 0), (1.2, 0.2, 0.15), (0.35, 0.1, 0.93), left=((-1.3, 0.5, -0.5), (-0.6, 0.5, -0.6), (0, 1, 0)), rf=(0.4, 0.45, -35, 0.9), lf=(-0.4, -0.25, -4, 0.8)),
    G0(0.90)], travel=[(0.0, 0), (0.14, 0), (0.6, 9.0), (0.9, 9.0)], lift=[(0.0, 0), (0.14, 0), (0.37, 2.8), (0.6, 0), (0.9, 0)],
    yaw=[(0.0, 0), (0.14, 0), (0.6, 360), (0.9, 360)])

# ---------------------------------------------------------------- 11 Coiling Guard (rotor in front, the dragon rings you)
_w = [G0(0.0, None), front_spin(0.0, 0.30)] + [front_spin(i * math.pi / 3, 0.30 + i * 0.05) for i in range(1, 37)] + [G0(2.45)]
move("Guard", 2.45, (0.30,), _w)

ORDER = ["Lunge", "Circle", "Nail", "Fangs", "Coil", "Dive", "Mark", "Banner", "Ascend", "Step", "Guard"]
LIST = [("Basic", "Basic attack x3"), ("Lunge", "1 Gale Lunge"), ("Circle", "2 Cyclone Sweep"), ("Nail", "3 Pinning Thrust"),
        ("Fangs", "4 Razor Gale"), ("Coil", "5 Rending Flurry"), ("Dive", "6 Skyfall"), ("Mark", "7 Keen Point"),
        ("Banner", "8 Tailwind"), ("Ascend", "9 Storm Avatar"), ("Step", "10 Wind Vault"), ("Guard", "11 Gale Wall")]
BLOCKS = {"Basic": 3.2, "Lunge": 2.4, "Circle": 2.9, "Nail": 2.7, "Fangs": 2.6, "Coil": 3.0, "Dive": 3.0, "Mark": 2.5, "Banner": 2.5,
          "Ascend": 3.4, "Step": 1.9, "Guard": 3.2}
BASIC_AT = [0.0, 0.75, 1.55]

# ============================================================================================ solve + timeline
warnings.clear()
BUILT, SPEC = {}, {}
for name, d in MOVES_SRC.items():
    keys = dense_keys(name, d["keys"])
    BUILT[name] = {"Strike": d["strikes"][0], "Keys": keys}
    SPEC[name] = MoveSpec(name=name, scene="x", keys=[], end=d["end"], strikes=d["strikes"], travel=d.get("travel"),
                          lift=d.get("lift"), yaw=d.get("yaw"))
WARN = sorted(set(warnings))

START, t0 = {}, 0.0
for sid, _ in LIST:
    START[sid] = t0
    t0 = round(t0 + BLOCKS[sid], 4)
TOTAL = t0


def segments(sid):
    return [("B1", BASIC_AT[0]), ("B2", BASIC_AT[1]), ("B3", BASIC_AT[2])] if sid == "Basic" else [(sid, 0.0)]


def current(t):
    """(move name, time inside it) at global time t"""
    sid = LIST[0][0]
    for s, _ in LIST:
        if t >= START[s] - 1e-6:
            sid = s
    u = t - START[sid]
    name, off = segments(sid)[0]
    for n, o in segments(sid):
        if u >= o:
            name, off = n, o
    return name, min(u - off, SPEC[name].end)


def world_of(name, tm):
    tr, _ = pose_at(BUILT[name], tm)
    W = fk(tr)
    W["MountR"] = W["RightHand"] @ G["mount_of"](**IS.holdR)
    W["MountL"] = W["LeftHand"] @ G["mount_of"](**IS.holdL)
    B = body_at(SPEC[name], tm)
    return {k: B @ v for k, v in W.items()}


def preview_world(spec, mv, t):
    return world_of(*current(t))


G["idle_world_at"] = preview_world
IS.length = IS.end = TOTAL
G["build_idle_preview"](IS, None)

scn = bpy.context.window.scene
coll = scn.collection
for o in list(coll.objects):
    if o.name.endswith("Ground") or o.name.endswith("Camera"):
        bpy.data.objects.remove(o, do_unlink=True)
CHARACTER = [o for o in coll.objects if o.type == "MESH"]


def spear_now(name, tm):
    """(grip position, direction to the tip) in the preview's space"""
    sp = world_of(name, tm)["MountR"]
    return sp.translation.copy(), sp.to_3x3().col[1].normalized()


def tip_of(name, tm, at_=TIP):
    p, d = spear_now(name, tm)
    return p + d * at_


# how often the shaft is inside the body (checked every frame, reported at the end)
PEN = {}
SIZES = G["SIZES"]
for name, spec in SPEC.items():
    bad, frames = 0, int(spec.end * FPS) + 1
    for f in range(frames):
        W = world_of(name, f / FPS)
        sp = W["MountR"]
        hit = False
        for part in ("UpperTorso", "LowerTorso", "Head"):
            inv, half = W[part].inverted(), V(SIZES[part]) * 0.5 * 0.82
            for j in range(48):
                q = inv @ (sp @ T(0, BUTT + (TIP - BUTT) * j / 47, 0)).translation
                if abs(q.x) < half.x and abs(q.y) < half.y and abs(q.z) < half.z:
                    hit = True
                    break
            if hit:
                break
        bad += hit
    if bad:
        PEN[name] = f"{bad}/{frames}"

# ============================================================================================ effect kit
helpers = open(os.path.join(SCR, "spear_rework_concepts.py"), encoding="utf-8").read()
helpers = helpers[helpers.index("def mat(name"):helpers.index("def spear_now(")] if "def spear_now(" in helpers else helpers
exec(helpers)
VIS = {}  # object name -> shown last frame


def put(o, M, sx=1.0, sy=None, sz=None):
    """like the shared put, but a part that stays hidden writes nothing (that was most of the build time)"""
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    hide = min(sx, sy, sz) < 0.02
    f = C.frame
    was = VIS.get(o.name)
    if was is None and C.start > 0:
        o.hide_viewport = o.hide_render = True
        o.keyframe_insert("hide_viewport", frame=0)
        o.keyframe_insert("hide_render", frame=0)
        was = False
    if was is None or was == hide:  # visibility changes (or first frame)
        o.hide_viewport = o.hide_render = hide
        o.keyframe_insert("hide_viewport", frame=f)
        o.keyframe_insert("hide_render", frame=f)
    VIS[o.name] = not hide
    if hide:
        return
    o.matrix_world = to_bl(M @ Matrix.Diagonal((sx, sy, sz, 1.0)))
    for path in ("location", "rotation_quaternion", "scale"):
        o.keyframe_insert(path, frame=f)


BLACK = mat("TD_Black", (0.012, 0.009, 0.006), 1.0)
DARK = mat("TD_Dark", (0.075, 0.04, 0.006), 1.0)
BRONZE = mat("TD_Bronze", (0.35, 0.17, 0.008), 1.2)
GOLD = mat("TD_Gold", (1.0, 0.55, 0.015), 1.8)
BRIGHT = mat("TD_Bright", (1.0, 0.85, 0.12), 2.4)
PALE = mat("TD_Pale", (1.0, 0.97, 0.7), 3.4)
DEEP, GREEN, MINT, WHITE = DARK, GOLD, BRIGHT, PALE  # the shared Hit() uses these names
rng = random.Random(11)
UPV = V((0, 1, 0))
FW = V((0, 0, -1))
NEAR, FAR = 7.0, 17.0


def bell(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


def frame(p, d, up=None):  # +Y along d, +Z = up
    y = d.normalized()
    u = up or (UPV if abs(y.y) < 0.93 else V((0, 0, 1)))
    z = (u - y * u.dot(y)).normalized()
    x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = p
    return M


def multi(parts):
    """one object from several convex hulls / solids, each with its own colour: parts = [(material, [points]), ...]"""
    mats = []
    big = bmesh.new()
    for m, pts in parts:
        if m not in mats:
            mats.append(m)
        part = bmesh.new()
        for p in pts:
            part.verts.new(p)
        bmesh.ops.convex_hull(part, input=part.verts)
        verts = {v: big.verts.new(PB @ v.co) for v in part.verts if v.link_faces}
        for f in part.faces:
            try:
                nf = big.faces.new([verts[v] for v in f.verts])
                nf.material_index = mats.index(m)
            except ValueError:
                pass
        part.free()
    bmesh.ops.recalc_face_normals(big, faces=big.faces)
    _n[0] += 1
    me = bpy.data.meshes.new("TD_%d" % _n[0])
    big.to_mesh(me)
    big.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(me.name, me)
    coll.objects.link(o)
    o.rotation_mode = "QUATERNION"
    o["born"] = False
    return o


def mirror(pts):
    return pts + [(-x, y, z) for x, y, z in pts if x != 0]


def spike(base_y, base_z, half, tip, x=0.0, half_x=0.08):
    return [(x - half_x, base_y - half, base_z), (x + half_x, base_y - half, base_z), (x, base_y + half, base_z), tip]


# ------------------------------------------------------------------------------------------ THE DRAGON  (+Y forward, +Z up)
def dragon_head():
    parts = [
        (BLACK, mirror([(0.62, -0.5, 0.05), (0.55, -0.45, 0.55), (0.28, 0.3, 0.62), (0.5, 0.35, 0.1), (0.3, -0.75, 0.3)])),  # skull
        (BLACK, mirror([(0.34, 0.25, 0.05), (0.3, 0.3, 0.45), (0.2, 1.35, 0.3), (0.24, 1.35, 0.05), (0.1, 1.62, 0.22), (0.12, 1.6, 0.06)])),  # snout
        (GOLD, [(0.0, 0.0, 0.66), (0.0, 0.2, 0.84), (0.1, 1.2, 0.36), (-0.1, 1.2, 0.36), (0.0, 1.5, 0.34)]),  # nose ridge
        (GOLD, mirror([(0.12, 1.45, 0.28), (0.2, 1.62, 0.3), (0.1, 1.68, 0.42), (0.14, 1.5, 0.38)])),  # nostrils
    ]
    for s in (-1, 1):
        parts += [
            (GOLD, [(s * 0.2, 0.52, 0.52), (s * 0.58, 0.2, 0.55), (s * 0.55, -0.15, 0.82), (s * 0.34, 0.2, 0.7)]),  # brow
            (PALE, [(s * 0.46, 0.36, 0.42), (s * 0.55, 0.2, 0.52), (s * 0.5, 0.05, 0.4), (s * 0.56, 0.2, 0.34)]),  # eye
            (BRONZE, [(s * 0.34, -0.3, 0.55), (s * 0.54, -0.35, 0.45), (s * 0.4, -0.55, 0.6), (s * 0.78, -1.5, 1.15)]),  # horn root
            (GOLD, [(s * 0.66, -1.2, 0.94), (s * 0.8, -1.28, 0.96), (s * 0.7, -1.22, 1.07), (s * 0.82, -2.35, 1.5)]),  # horn tip
            (GOLD, [(s * 0.72, -1.0, 0.82), (s * 0.78, -1.15, 0.9), (s * 0.68, -1.1, 0.97), (s * 1.1, -1.5, 1.35)]),  # horn fork
            (BRONZE, spike(-0.55, 0.1, 0.22, (s * 1.15, -1.35, 0.15), s * 0.55)),  # cheek frill
            (GOLD, spike(-0.5, -0.12, 0.18, (s * 0.95, -1.25, -0.45), s * 0.5)),
            (GOLD, [(s * 0.2, 1.4, 0.24), (s * 0.26, 1.36, 0.18), (s * 0.55, 1.5, 0.32), (s * 0.5, 1.46, 0.27)]),  # whisker
            (GOLD, [(s * 0.5, 1.45, 0.27), (s * 0.56, 1.5, 0.32), (s * 1.15, 0.55, 0.62), (s * 1.12, 0.6, 0.55)]),
            (GOLD, [(s * 1.1, 0.55, 0.6), (s * 1.16, 0.62, 0.62), (s * 1.35, -0.85, 0.28), (s * 1.32, -0.8, 0.24)]),
        ]
        for y in (0.45, 0.8, 1.15):  # upper teeth
            parts.append((PALE, [(s * 0.27, y - 0.08, 0.07), (s * 0.19, y + 0.08, 0.07), (s * 0.3, y + 0.06, 0.08), (s * 0.27, y, -0.2 - 0.1 * (y > 1.0))]))
    for i, y in enumerate((-0.15, -0.5, -0.8)):  # crest
        parts.append((GOLD, spike(y, 0.56 - 0.07 * i, 0.2, (0.0, y - 0.85, 1.3 - 0.18 * i))))
    return multi(parts)


def dragon_jaw():  # origin = the hinge
    parts = [(BLACK, mirror([(0.42, 0.0, -0.05), (0.34, 0.0, -0.36), (0.2, 1.55, -0.1), (0.22, 1.5, -0.26)])),
             (BRONZE, mirror([(0.2, 0.1, -0.34), (0.1, 1.45, -0.26), (0.14, 0.4, -0.5)])),
             (GOLD, [(0.07, 0.35, -0.46), (-0.07, 0.35, -0.46), (0.0, 0.55, -0.44), (0.0, 0.0, -0.95)])]
    for s in (-1, 1):
        for y in (0.65, 1.05, 1.4):
            parts.append((PALE, [(s * 0.24, y - 0.07, -0.1), (s * 0.18, y + 0.07, -0.1), (s * 0.27, y + 0.05, -0.1), (s * 0.24, y, 0.18)]))
    return multi(parts)


def dragon_segment(i):  # radius 1, length 1.5 along +Y centred
    ring_ = [(math.cos(a) * 0.62, math.sin(a) * 0.62) for a in (k / 6 * math.tau + math.pi / 6 for k in range(6))]
    body = [(x * 1.05, -0.75, z * 1.05) for x, z in ring_] + [(x * 0.82, 0.75, z * 0.82) for x, z in ring_]
    parts = [(BLACK, body),
             (GOLD, mirror([(0.5, -0.6, -0.46), (0.4, 0.7, -0.4), (0.1, -0.6, -0.76), (0.08, 0.7, -0.66)])),  # belly
             (BRIGHT, mirror([(0.2, -0.7, 0.58), (0.14, 0.7, 0.48), (0.04, -0.7, 0.7), (0.03, 0.7, 0.6)])),  # spine line
             (GOLD, spike(0.15, 0.52, 0.42, (0.0, -0.85, 1.35 if i % 2 == 0 else 1.05)))]  # dorsal fin
    for s in (-1, 1):  # scale glints along the flank
        parts.append((GOLD if i % 2 == 0 else DARK, [(s * 0.6, -0.45, 0.12), (s * 0.66, 0.05, -0.02), (s * 0.58, 0.45, 0.1), (s * 0.7, -0.2, 0.2)]))
    return multi(parts)


def dragon_claw(side):  # origin at the shoulder
    s = side
    parts = [(BLACK, [(s * 0.35, -0.2, 0.0), (s * 0.35, 0.2, 0.0), (s * 0.4, 0.0, -0.3), (s * 1.0, -0.35, -0.65), (s * 0.85, -0.45, -0.5)]),
             (BRONZE, [(s * 0.9, -0.45, -0.55), (s * 1.05, -0.3, -0.6), (s * 0.95, -0.35, -0.75), (s * 1.05, 0.35, -1.0)])]
    for dx in (-0.22, 0.0, 0.22):
        parts.append((GOLD, [(s * (1.0 + dx), 0.3, -0.95), (s * (1.12 + dx), 0.35, -1.0), (s * (1.04 + dx), 0.3, -1.1), (s * (1.1 + dx * 1.5), 0.85, -1.2)]))
    return multi(parts)


def dragon_tail():
    parts = [(BLACK, [(0.3, 0.5, 0.0), (-0.3, 0.5, 0.0), (0.0, 0.5, 0.3), (0.0, 0.5, -0.3), (0.0, -0.9, 0.0)])]
    for tip, m in (((0.0, -2.6, 1.0), GOLD), ((0.0, -2.9, 0.05), BRIGHT), ((0.0, -2.4, -0.8), GOLD), ((0.8, -2.2, 0.2), BRONZE), ((-0.8, -2.2, 0.2), BRONZE)):
        parts.append((m, [(0.09, -0.5, 0.0), (-0.09, -0.5, 0.0), (0.0, -0.2, 0.1), tip]))
    return multi(parts)


class Dragon:
    """path(u) = position of a point u studs along the dragon's flight. play(head u, size, visible 0..1, jaw 0..1)"""

    def __init__(self, n=20, claws=True, boost=1.7, wave=0.75):
        self.wave = wave
        self.n = n
        self.boost = boost
        self.head, self.jaw, self.tail = dragon_head(), dragon_jaw(), dragon_tail()
        self.seg = [dragon_segment(i) for i in range(n)]
        self.claws = [(k, [dragon_claw(-1), dragon_claw(1)]) for k in ((2, int(n * 0.62)) if claws else ())]

    def play(self, path, u, size, vis=1.0, jaw=0.3, step=1.0, lead=None):
        def wavy(x):
            q = path(x)
            back = max(0.0, u - x)
            amp = self.wave * size * min(1.0, back / (3.0 * size + 0.1))
            if amp <= 0.001:
                return q
            e = path(x + 0.15) - path(x - 0.15)
            e = e.normalized() if e.length > 1e-5 else FW
            side_ = e.cross(UPV if abs(e.y) < 0.9 else V((0, 0, 1))).normalized()
            up_ = side_.cross(e).normalized()
            ph = back / (size * 1.25) - u * 0.35
            return q + up_ * math.sin(ph) * amp + side_ * math.cos(ph) * amp * 0.8

        def at_u(x):
            p = wavy(x)
            d = wavy(x + 0.15) - wavy(x - 0.15)
            return p, (d.normalized() if d.length > 1e-5 else FW)

        hidden = vis < 0.02 or u <= 0
        size *= self.boost
        p, d = at_u(max(u, 0.0))
        if lead is not None:
            d = lead
        M = frame(p, d)
        s = 0.0 if hidden else size * vis
        put(self.head, M, s * 1.35)
        put(self.jaw, M @ T(0, -0.2 * s * 0 - 0.2, -0.03) @ Matrix.Rotation(-0.8 * jaw, 4, "X"), s * 1.35)
        gap = 0.92 * size * step
        centres = []
        for i, o in enumerate(self.seg):
            x = u - 0.95 * size - i * gap
            k = i / self.n
            r = size * (1.08 - 0.62 * k) * vis
            if hidden or x <= 0:
                put(o, M, 0.0)
                centres.append(None)
                continue
            q, e = at_u(x)
            Mi = frame(q, e)
            centres.append((Mi, r))
            put(o, Mi, r, size * 0.78 * step if vis > 0.12 else 0.0, r)
        for k, pair in self.claws:
            for o in pair:
                if centres[k]:
                    put(o, centres[k][0], centres[k][1])
                else:
                    put(o, M, 0.0)
        x = u - 0.75 * size - self.n * gap + 0.3 * size
        if hidden or x <= 0:
            put(self.tail, M, 0.0)
        else:
            q, e = at_u(x)
            put(self.tail, frame(q, e), size * 0.55 * vis)


# ------------------------------------------------------------------------------------------ paths
def polyline(points):
    """Catmull-Rom through the points, parameterised by distance (keeps going straight after the ends)"""
    pts = [points[0] * 2 - points[1]] + list(points) + [points[-1] * 2 - points[-2]]
    fine = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for j in range(12):
            t = j / 12
            fine.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    fine.append(pts[-2])
    dist = [0.0]
    for a, b in zip(fine, fine[1:]):
        dist.append(dist[-1] + (b - a).length)

    def f(u):
        if u <= 0:
            return fine[0] + (fine[0] - fine[1]).normalized() * -u
        if u >= dist[-1]:
            return fine[-1] + (fine[-1] - fine[-2]).normalized() * (u - dist[-1])
        lo, hi = 0, len(dist) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if dist[mid] <= u else (lo, mid)
        k = (u - dist[lo]) / max(1e-6, dist[hi] - dist[lo])
        return fine[lo].lerp(fine[hi], k)

    f.length = dist[-1]
    return f


def helix_points(base, axis, r0, r1, length, turns, n=40, phase=0.0):
    M = frame(base, axis)
    return [M @ V((math.cos(phase + k / n * turns * math.tau) * (r0 + (r1 - r0) * k / n), length * k / n,
                   math.sin(phase + k / n * turns * math.tau) * (r0 + (r1 - r0) * k / n))) for k in range(n + 1)]


# ------------------------------------------------------------------------------------------ lightning
def bolt_mesh(m, width, kinks, seed):
    r = random.Random(seed)
    pts = [V((0, 0, 0))] + [V((r.uniform(-0.13, 0.13), (i + 1) / (kinks + 1), r.uniform(-0.13, 0.13))) for i in range(kinks)] + [V((0, 1, 0))]
    parts = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        w0 = width * (1 - 0.7 * i / len(pts))
        w1 = width * (1 - 0.7 * (i + 1) / len(pts))
        parts.append((m, [a + V((w0, 0, 0)), a - V((w0, 0, 0)), a + V((0, 0, w0)), a - V((0, 0, w0)),
                          b + V((w1, 0, 0)), b - V((w1, 0, 0)), b + V((0, 0, w1)), b - V((0, 0, w1))]))
    return multi(parts)


class Bolt:
    """a flickering bolt from a to b"""

    def __init__(self, thick=1.0):
        s = rng.randrange(1 << 20)
        self.v = [(bolt_mesh(GOLD, 0.05 * thick, 6, s + i), bolt_mesh(PALE, 0.022 * thick, 6, s + i)) for i in range(3)]

    def play(self, t, t0, t1, a, b, w=1.0):
        on = t0 <= t < t1
        pick = int(t * 30) % 3
        d = b - a
        length = d.length
        k = ramp(t, t0, t0 + 0.04)
        s = w * (1 - 0.65 * ramp(t, t0 + (t1 - t0) * 0.4, t1)) if on and length > 0.05 else 0.0
        for i, (g, p) in enumerate(self.v):
            v = s if i == pick else 0.0
            M = frame(a, d if length > 0.05 else FW)
            put(g, M, v * max(1.0, min(4.0, length * 0.55)), length * (0.35 + 0.65 * k), v * max(1.0, min(4.0, length * 0.55)))
            put(p, M, v * max(1.0, min(4.0, length * 0.55)), length * (0.35 + 0.65 * k), v * max(1.0, min(4.0, length * 0.55)))


class Strike:  # a bolt from the sky + a burst and ring where it lands
    def __init__(self, size=1.0):
        self.s = size
        self.bolt = [Bolt(1.3), Bolt(0.8)]
        self.star = burst(GOLD, 14)
        self.core = burst(PALE, 10)
        self.ring = ring(0.12, BRIGHT)

    def play(self, t, t0, p, height=14.0):
        top = p + V((1.5 * self.s, height, -1.0))
        self.bolt[0].play(t, t0 - 0.03, t0 + 0.16, top, p, self.s)
        self.bolt[1].play(t, t0 + 0.02, t0 + 0.22, top + V((-3, -2, 2)), p, self.s)
        on = t0 <= t < t0 + 0.4
        k = ramp(t, t0, t0 + 0.12)
        s = self.s * (1 - ramp(t, t0 + 0.1, t0 + 0.3)) * (0.4 + 0.6 * k) if on else 0.0
        put(self.star, at(p + V((0, 0.12, 0))), 2.6 * s, 1.0 if s else 0.0, 2.6 * s)
        put(self.core, at(p + V((0, 0.18, 0))) @ Matrix.Rotation(0.5, 4, "Y"), 1.5 * s, 1.0 if s else 0.0, 1.5 * s)
        r = self.s * (0.6 + 3.4 * ramp(t, t0, t0 + 0.3)) * (1 - ramp(t, t0 + 0.22, t0 + 0.38)) if on else 0.0
        put(self.ring, at(p + V((0, 0.1, 0))), r, 1.0 if r else 0.0, r)


class Cracks:  # lightning running along the ground
    def __init__(self, n, length, ang0=0.0):
        self.b = [(Bolt(1.0), ang0 + i / n * math.tau + rng.uniform(-0.2, 0.2), length * rng.uniform(0.75, 1.0)) for i in range(n)]

    def play(self, t, t0, c, life=0.7):
        for i, (b, a, l) in enumerate(self.b):
            k = 0.35 + 0.65 * ramp(t, t0, t0 + 0.16)
            b.play(t, t0 + 0.004 * i, t0 + life, c, c + V((math.cos(a) * l * k, 0.05, math.sin(a) * l * k)), 0.8)


class Fang:  # a flat gold slash needle
    def __init__(self, length, width=0.3, m=None):
        self.l = length
        self.o = [multi([(m or GOLD, [(0, -0.5, 0), (width / length, 0, 0), (-width / length, 0, 0), (0, 0, 0.03), (0, 0.5, 0)])]),
                  multi([(PALE, [(0, -0.46, 0), (width * 0.4 / length, 0, 0), (-width * 0.4 / length, 0, 0), (0, 0, 0.045), (0, 0.46, 0)])])]

    def play(self, t, t0, p, d, life=0.28):
        on = t0 <= t < t0 + life
        s = ramp(t, t0, t0 + 0.05) * (1 - ramp(t, t0 + life * 0.55, t0 + life)) if on else 0.0
        for o in self.o:
            put(o, frame(p, d), s * self.l, self.l * (0.4 + 0.6 * ramp(t, t0, t0 + 0.08)) if s else 0.0, s * self.l)


def dummy(x, z, d=None):
    o = multi([(mat("TD_Straw", (0.36, 0.25, 0.07), 1.0), [(sx, sy, sz) for sx in (-0.8, 0.8) for sy in (-2.5, 2.2) for sz in (-0.5, 0.5)]),
               (mat("TD_Straw", (0.36, 0.25, 0.07), 1.0), [(sx, sy, sz) for sx in (-1.7, 1.7) for sy in (0.5, 1.0) for sz in (-0.25, 0.25)])])
    return o, V((x, GY + 2.5, z))


EMBLEMS = []


def emblem(symbol):
    pivot = bpy.data.objects.new("TD_Emblem_%d" % len(EMBLEMS), None)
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
        me = bpy.data.meshes.new("TD_E%d" % _n[0])
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        o = bpy.data.objects.new(me.name, me)
        coll.objects.link(o)
        o.parent = pivot
        o.location = (0, 0, depth)
        return o, spin

    def arc(r0, r1, a0, a1, n=24):
        return [[(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0), (math.cos(b) * r1, math.sin(b) * r1),
                 (math.cos(a) * r1, math.sin(a) * r1)] for a, b in ((a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n) for i in range(n))]

    disc = [[(0, 0), (math.cos(i / 32 * math.tau) * 1.75, math.sin(i / 32 * math.tau) * 1.75),
             (math.cos((i + 1) / 32 * math.tau) * 1.75, math.sin((i + 1) / 32 * math.tau) * 1.75)] for i in range(32)]
    parts = [flat(disc, BLACK, -0.12), flat(arc(1.82, 1.98, 0, math.tau, 56), GOLD, 0.0),
             flat(arc(1.52, 1.66, 0.4, 2.6), BRIGHT, 0.03, -2.0), flat(arc(1.52, 1.66, 3.5, 5.7), BRIGHT, 0.04, -2.0)]
    spear = [(0.0, 1.4), (0.38, 0.7), (0.12, 0.35), (0.55, 0.2), (0.5, 0.0), (0.11, 0.12), (0.11, -1.25), (-0.11, -1.25), (-0.11, 0.12),
             (-0.5, 0.0), (-0.55, 0.2), (-0.12, 0.35), (-0.38, 0.7)]
    zig = [(0.25, 1.3), (-0.55, -0.05), (-0.05, -0.05), (-0.3, -1.35), (0.6, 0.2), (0.08, 0.2), (0.55, 1.3)]
    head = [(0.0, -1.1), (0.34, -0.55), (0.55, 0.25), (1.15, 1.2), (0.42, 0.72), (0.0, 0.95), (-0.42, 0.72), (-1.15, 1.2), (-0.55, 0.25), (-0.34, -0.55)]
    if symbol == "mark":
        parts += [flat([spear], GOLD, 0.08), flat([[(x * 0.4, y * 0.8 + 0.1) for x, y in spear]], PALE, 0.13)]
    elif symbol == "banner":
        chev = [[(-0.95, y - 0.35), (0.0, y + 0.3), (0.95, y - 0.35), (0.95, y - 0.05), (0.0, y + 0.62), (-0.95, y - 0.05)] for y in (-0.75, -0.05, 0.65)]
        parts += [flat(chev, GOLD, 0.08), flat([[(x * 0.45, y * 0.45) for x, y in zig]], PALE, 0.14)]
    else:
        parts += [flat([head], GOLD, 0.08), flat([[(0.14, 0.1), (0.42, 0.38), (0.34, 0.06)], [(-0.14, 0.1), (-0.42, 0.38), (-0.34, 0.06)]], PALE, 0.14),
                  flat([[(x * 0.3, y * 0.42 - 0.35) for x, y in zig]], BRIGHT, 0.16)]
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


class Trail:  # a gold ribbon behind the spear head
    def __init__(self, name, n=9):
        self.name = name
        self.seg = [multi([(GOLD if i < 6 else BRONZE, [(0.5, 0, 0), (-0.5, 0, 0), (0.5, 1, 0), (-0.5, 1, 0), (0, 0.5, 0.06)])]) for i in range(n)]

    def play(self, tm, a, b, width=0.55):
        on = a <= tm <= b + 0.12
        for i, o in enumerate(self.seg):
            t1, t0_ = tm - i * 0.014, tm - (i + 1) * 0.014
            if not on or t0_ < a or t1 > b:
                put(o, at(V((0, 0, 0))), 0.0)
                continue
            p1, p0 = tip_of(self.name, t1, TIP - 0.35), tip_of(self.name, t0_, TIP - 0.35)
            d = p1 - p0
            if d.length < 0.06:
                put(o, at(p0), 0.0)
                continue
            w = width * (1 - i / len(self.seg))
            put(o, frame(p0, d), w, d.length, w)


# ============================================================================================ effects per move
def hand_coil(dr, name, tm, vis, size=0.34, turns=2.2, grow=1.0, spin=8.0, t=0.0, jaw=0.35):
    """the dragon wound round the spear, head just past the tip"""
    p, d = spear_now(name, tm)
    path = polyline(helix_points(p - d * 1.2, d, 0.75, 0.55, TIP + 1.3, turns, 36, t * spin))
    dr.play(path, path.length * grow, size, vis, jaw, lead=d)


def fx_basic():
    trails = [Trail("B1"), Trail("B2"), Trail("B3")]
    d = [dummy(0, -NEAR)]
    hits = [Hit(0.55), Hit(0.7), Hit(1.1)]
    spark = [[Bolt(0.8) for _ in range(3)] for _ in range(3)]
    mini = Dragon(9, claws=False, boost=1.15)
    bite = Dragon(12, boost=1.25)
    last = Strike(0.8)
    fang2 = Fang(6.5, 0.45)

    def step(t):
        for o, p in d:
            put(o, at(p), 1.0)
        for i, (name, off) in enumerate(zip(("B1", "B2", "B3"), BASIC_AT)):
            tm = t - off
            S = SPEC[name].strikes[0]
            live = 0 <= tm <= SPEC[name].end
            trails[i].play(tm if live else -1, (S - 0.12) if i < 2 else 0.06, S + 0.04, 0.5 + 0.1 * i)
            hp = V((0, GY + 3.2, -NEAR))
            hits[i].play(tm, S, hp, FW)
            for j, b in enumerate(spark[i]):
                a = j * 2.2 + i
                b.play(tm, S, S + 0.2, hp, hp + V((math.cos(a) * 2.4, math.sin(a) * 2.0, -0.8)), 0.55)
        tm = t - BASIC_AT[1]
        fang2.play(tm, 0.26, V((0, GY + 3.3, -NEAR + 0.4)), V((-0.55, 0.8, -0.1)))
        S = SPEC["B2"].strikes[0]
        path = polyline([V((0.9, GY + 1.0, -NEAR + 2.6)), V((0.2, GY + 2.2, -NEAR + 0.6)), V((-0.5, GY + 4.4, -NEAR - 0.2)), V((-1.0, GY + 7.2, -NEAR + 0.4))])
        mini.play(path, path.length * ramp(tm, S - 0.08, S + 0.28) * 1.25, 0.5, window(tm, S - 0.08, S + 0.36, 0.05, 0.14), 0.5)
        tm = t - BASIC_AT[2]
        S = SPEC["B3"].strikes[0]
        path = polyline([V((0.4, GY + 3.0, -2.6)), V((-1.1, GY + 4.2, -4.0)), V((1.0, GY + 3.4, -5.6)), V((0, GY + 3.2, -NEAR - 1.0)), V((-0.5, GY + 4.6, -NEAR - 4.0))])
        bite.play(path, path.length * ramp(tm, S - 0.2, S + 0.1), 0.85, window(tm, S - 0.2, S + 0.42, 0.05, 0.18), 1.0 - ramp(tm, S - 0.02, S + 0.06))
        last.play(tm, S + 0.04, V((0, GY + 0.1, -NEAR)), 11.0)

    return step


# 1 -- the dragon flies out of the lunge; three jabs spit lightning; the rising rip sends it up through the target
def fx_lunge():
    S1, S2, S3, FIN = SPEC["Lunge"].strikes
    d = [dummy(0, -FAR)]
    fly, rise = Dragon(18), Dragon(22)
    jabs = [Hit(0.6), Hit(0.6), Hit(0.7)]
    bolts = [[Bolt(0.9) for _ in range(3)] for _ in range(3)]
    fangs = [Fang(7.0, 0.35) for _ in range(3)]
    lines = [(Fang(4.0, 0.12), rng.uniform(-2.2, 2.2), rng.uniform(-1.8, 2.4), rng.random()) for _ in range(10)]
    sky = Strike(1.3)
    crack = Cracks(8, 5.0)
    trail = Trail("Lunge", 12)

    def step(t):
        for o, p in d:
            put(o, at(p), 1.0)
        hp = V((0, GY + 3.2, -FAR))
        path = polyline([V((0.6, GY + 2.2, 1.0)), V((-1.3, GY + 3.8, -4.0)), V((1.2, GY + 3.0, -10.0)), V((0, GY + 3.1, -FAR - 0.5)), V((-0.6, GY + 5.0, -FAR - 5.0))])
        fly.play(path, path.length * (0.05 + 1.02 * ramp(t, 0.03, 0.36)), 0.8, window(t, 0.02, 0.62, 0.05, 0.16), 1.0 - ramp(t, S1 - 0.03, S1 + 0.05))
        for o, x, y, ph in lines:
            born = 0.05 + ph * 0.18
            o.play(t, born, V((x, GY + 3 + y, -3 - 8 * ramp(t, born, born + 0.2))), FW, 0.2)
        for i, s in enumerate((S1, S2, S3)):
            jabs[i].play(t, s, hp + V((0, (0, 0.8, -0.6)[i], 0)), FW)
            fangs[i].play(t, s, hp, V(((0.9, -0.9, 0.2)[i], (0.4, 0.5, 1.0)[i], -0.2)))
            for j, b in enumerate(bolts[i]):
                a = j * 2.1 + i * 1.3
                b.play(t, s, s + 0.16, hp, hp + V((math.cos(a) * 3.0, math.sin(a) * 2.6, rng.uniform(-1.0, 1.0) * 0)), 0.5)
        trail.play(t if t <= SPEC["Lunge"].end else -1, 0.68, FIN + 0.06, 1.0)
        up = polyline([V((0.8, GY + 0.2, -FAR + 3.0)), V((-1.8, GY + 1.8, -FAR + 0.4)), V((0.0, GY + 3.0, -FAR - 1.7)), V((1.7, GY + 4.6, -FAR + 0.2)),
                       V((0.0, GY + 6.4, -FAR + 1.0)), V((-0.6, GY + 10.5, -FAR - 0.5)), V((0.2, GY + 16.0, -FAR - 1.0))])
        rise.play(up, up.length * 1.15 * ramp(t, FIN - 0.2, FIN + 0.55), 1.05, window(t, FIN - 0.2, FIN + 0.8, 0.05, 0.22), 0.9)
        sky.play(t, FIN + 0.02, V((0, GY + 0.1, -FAR)), 15.0)
        crack.play(t, FIN + 0.02, V((0, GY + 0.15, -FAR)))

    return step


# 2 -- the dragon runs the circle round you; every turn strikes; then it widens and bites the ring shut
def fx_circle():
    S1, S2, S3, FIN = SPEC["Circle"].strikes
    spots = [(0, -NEAR), (7.5, 1.5), (-6.5, 4.5), (-6.0, -5.5)]
    d = [dummy(x, z) for x, z in spots]
    dr = Dragon(30)
    head = Dragon(10, claws=False)
    hits = [[Strike(0.55) for _ in spots] for _ in (S1, S2, S3)]
    arcs = [[Bolt(0.9) for _ in range(10)] for _ in (S1, S2, S3)]
    rim = [ring(0.05, GOLD), ring(0.03, PALE)]
    fin = Cracks(14, 11.0)
    pillars = [Strike(1.0) for _ in range(8)]
    pts = [V((math.cos(-a) * r, GY + h, math.sin(-a) * r)) for a, r, h in
           ((k / 24 * math.tau * 2.4, 4.0 + 5.5 * k / 24, 5.6 - 3.2 * k / 24) for k in range(25))]
    path = polyline(pts)

    def step(t):
        for o, p in d:
            put(o, at(p), 1.0)
        dr.play(path, path.length * ramp(t, 0.34, FIN + 0.22), 1.05, window(t, 0.34, FIN + 0.5, 0.1, 0.2), 0.7)
        hp0 = polyline([V((math.cos(-k / 8 * math.tau) * 2.2, GY + 7.4, math.sin(-k / 8 * math.tau) * 2.2)) for k in range(9)])
        head.play(hp0, hp0.length * ramp(t, 0.12, 0.8) * 1.2, 0.45, window(t, 0.12, 0.9, 0.08, 0.2))
        for i, s in enumerate((S1, S2, S3)):
            for h, (x, z) in zip(hits[i], spots):
                h.play(t, s, V((x, GY + 0.15, z)), 12.0)
            for j, b in enumerate(arcs[i]):
                a0, a1 = j / 10 * math.tau + i, (j + 1) / 10 * math.tau + i
                r = 5.0 + 2.5 * i
                b.play(t, s, s + 0.18, V((math.cos(a0) * r, GY + 2.6, math.sin(a0) * r)), V((math.cos(a1) * r, GY + 2.6, math.sin(a1) * r)), 0.6)
        for i, o in enumerate(rim):
            r = 11.0 * ramp(t, 0.4, 0.7) * (1 - ramp(t, FIN + 0.5, FIN + 0.8))
            put(o, at(V((0, GY + 0.12 + 0.05 * i, 0))) @ Matrix.Rotation(t * (2 - 4 * i), 4, "Y"), r * (1 - 0.1 * i), 1.0 if r else 0.0, r * (1 - 0.1 * i))
        fin.play(t, FIN, V((0, GY + 0.15, 0)), 0.8)
        for i, s_ in enumerate(pillars):
            a = i / 8 * math.tau + 0.4
            s_.play(t, FIN + 0.015 * i, V((math.cos(a) * 10.0, GY + 0.15, math.sin(a) * 10.0)), 12.0)

    return step


# 3 -- three thunder nails round the target; you leap; the dragon dives down the spear and pins it
def fx_nail():
    S1, S2, S3, FIN = SPEC["Nail"].strikes
    d = [dummy(0, -NEAR)]
    hp = V((0, GY + 3.0, -NEAR))
    hits = [Hit(0.5) for _ in range(3)]
    nails = []
    for i in range(3):
        a = i / 3 * math.tau + 0.5
        foot = V((math.cos(a) * 3.0, GY + 0.1, -NEAR + math.sin(a) * 3.0))
        nails.append((foot, Fang(6.5, 0.7), Strike(0.6)))
    web = [Bolt(1.0) for _ in range(9)]
    dive = Dragon(24)
    big = Strike(1.4)
    crack = Cracks(12, 7.0)
    blade_ = multi([(GOLD, [(0.75, 1.6, 0), (-0.75, 1.6, 0), (0, 4.6, 0), (0, 0, 0), (0, 1.6, 0.18), (0, 1.6, -0.18)]),
                    (PALE, [(0.25, 1.6, 0.2), (-0.25, 1.6, 0.2), (0, 4.0, 0.12), (0, 0.4, 0.12), (0, 1.6, 0.28)])])

    def step(t):
        for o, p in d:
            put(o, at(p), 1.0)
        for i, s in enumerate((S1, S2, S3)):
            foot, nail, strike = nails[i]
            hits[i].play(t, s, hp, FW)
            nail.play(t, s, foot + V((0, 3.0, 0)), (V((0, GY + 0.1, -NEAR)) - foot) * 0.15 - UPV, FIN + 0.55 - s)
            strike.play(t, s, foot, 12.0)
        on = window(t, S3, FIN + 0.5, 0.05, 0.2)
        for j, b in enumerate(web):
            i = j % 3
            a, c = nails[i][0], nails[(i + 1) % 3][0]
            h = V((0, 1.0 + 1.8 * (j // 3), 0))
            b.play(t, S3 + 0.02 * j, FIN + 0.5, a + h, c + h, 0.55 * on)
        path = polyline([V((-3.0, GY + 13.0, -NEAR + 8.0)), V((2.2, GY + 15.0, -NEAR + 3.0)), V((-1.5, GY + 12.0, -NEAR - 2.0)),
                         V((0.4, GY + 8.5, -NEAR + 0.8)), V((0, GY + 3.6, -NEAR)), V((0, GY + 0.6, -NEAR - 2.5))])
        dive.play(path, path.length * (0.1 + 0.9 * ramp(t, 0.72, FIN + 0.02)), 0.82, window(t, 0.72, FIN + 0.42, 0.1, 0.25), 1.0 - 0.6 * ramp(t, FIN - 0.04, FIN + 0.04))
        v = window(t, FIN - 0.03, FIN + 0.75, 0.03, 0.25)
        put(blade_, at(V((0, GY + 0.1, -NEAR))), 1.25 * v)
        big.play(t, FIN, V((0, GY + 0.15, -NEAR)), 18.0)
        crack.play(t, FIN, V((0, GY + 0.15, -NEAR)), 0.8)

    return step


# 4 -- every jab spits a small dragon head out in a fan; the stepping thrust sends the great one down the middle
def fx_fangs():
    strikes = SPEC["Fangs"].strikes
    angles = (-30, 26, -12, 14)
    spots = [(-5.5, -9.0), (0, -NEAR), (5.5, -9.0)]
    d = [dummy(x, z) for x, z in spots]
    minis = [Dragon(8, claws=False, boost=1.5) for _ in range(4)]
    muzzle = [Hit(0.35) for _ in range(4)]
    hits = [[Hit(0.45) for _ in spots] for _ in range(2)]
    great = Dragon(24)
    fan = [Fang(9.0, 0.25) for _ in range(6)]
    end = [Strike(0.9) for _ in spots]
    crack = [Cracks(6, 3.5) for _ in spots]

    def step(t):
        for o, p in d:
            put(o, at(p), 1.0)
        for i in range(4):
            s, a = strikes[i], math.radians(angles[i])
            dirv = V((math.sin(a), 0, -math.cos(a)))
            side = V((dirv.z, 0, -dirv.x))
            o_ = V((0, GY + 3.2, -1.8))
            path = polyline([o_ - dirv * 2.0, o_ + dirv * 2.5 + side * 0.9, o_ + dirv * 6.0 - side * 0.9, o_ + dirv * 10.0 + side * 0.5, o_ + dirv * 14.0])
            minis[i].play(path, path.length * (0.12 + 0.88 * ramp(t, s - 0.03, s + 0.24)), 0.58, window(t, s - 0.04, s + 0.34, 0.03, 0.12), 0.9)
            muzzle[i].play(t, s, o_ + dirv * 1.6, dirv)
        for k, s in enumerate((strikes[1], strikes[3])):
            for h, (x, z) in zip(hits[k], spots):
                h.play(t, s + 0.12, V((x, GY + 3.2, z)), V((x, 0, z)).normalized())
        S = strikes[4]
        for i, o in enumerate(fan):
            a = math.radians(-35 + i * 14)
            dirv = V((math.sin(a), 0, -math.cos(a)))
            o.play(t, S, V((0, GY + 0.4, 0)) + dirv * (3 + 6 * ramp(t, S, S + 0.2)), dirv, 0.4)
        path = polyline([V((0.5, GY + 2.4, 2.0)), V((-1.8, GY + 4.2, -2.5)), V((1.8, GY + 3.0, -6.5)), V((-0.6, GY + 3.4, -10.5)), V((0, GY + 3.6, -16.0))])
        great.play(path, path.length * (0.08 + 1.0 * ramp(t, S - 0.1, S + 0.3)), 1.2, window(t, S - 0.12, S + 0.55, 0.05, 0.22), 1.0)
        for i, (x, z) in enumerate(spots):
            end[i].play(t, S + 0.14 + 0.02 * i, V((x, GY + 0.15, z)), 13.0)
            crack[i].play(t, S + 0.14, V((x, GY + 0.15, z)))

    return step


# 5 -- the dragon winds round the target, one loop per stab, then squeezes and bites down
def fx_coil():
    strikes = SPEC["Coil"].strikes
    FIN = strikes[-1]
    d = [dummy(0, -NEAR)]
    c = V((0, GY, -NEAR))
    hp = V((0, GY + 3.0, -NEAR))
    hits = [Hit(0.5) for _ in range(5)] + [Hit(1.5)]
    fangs = [Fang(5.0, 0.25) for _ in range(5)]
    dr = Dragon(30, wave=0.15)
    zap = [Bolt(0.9) for _ in range(10)]
    end = Strike(1.5)
    crack = Cracks(10, 6.0)
    cross = [Fang(10.0, 0.6), Fang(10.0, 0.6)]

    def step(t):
        for o, p in d:
            put(o, at(p), 1.0)
        for i, s in enumerate(strikes[:5]):
            hits[i].play(t, s, hp + V((0, (-0.9, 0.5, -0.2, 0.9, 0.1)[i], 0.6)), FW)
            fangs[i].play(t, s, hp, V(((1, -1, 0.7, -0.7, 0.1)[i], (0.3, 0.4, -0.8, 0.8, 1.0)[i], 0)))
            for j in range(2):
                a = j * 3.0 + i * 1.9
                zap[i * 2 + j].play(t, s, s + 0.14, hp, hp + V((math.cos(a) * 2.6, math.sin(a) * 2.4, 0)), 0.5)
        squeeze = 1.0 - 0.45 * ramp(t, 1.0, FIN - 0.05)
        pts = [c + V((math.cos(k / 8 * math.tau) * 2.9 * squeeze, 0.4 + k / 8 * 1.45, math.sin(k / 8 * math.tau) * 2.9 * squeeze)) for k in range(33)]
        pts += [c + V((2.6, 8.2, 1.0)), c + V((0.4, 8.6, 3.0)), c + V((0, 5.0, 0.6))]
        path = polyline(pts)
        prog = 0.0
        for i, s in enumerate(strikes[:5]):
            prog += ramp(t, s - 0.06, s + 0.05) * 0.145
        prog += 0.2 * ramp(t, 0.98, FIN - 0.16) + 0.095 * ramp(t, FIN - 0.14, FIN)
        dr.play(path, path.length * prog, 0.52, window(t, 0.3, FIN + 0.5, 0.1, 0.25), 0.4 + 0.6 * window(t, 1.05, FIN, 0.15, 0.04))
        hits[5].play(t, FIN, hp, -UPV)
        cross[0].play(t, FIN + 0.02, hp, V((0.8, 0.8, 0)), 0.5)
        cross[1].play(t, FIN + 0.05, hp, V((-0.8, 0.8, 0)), 0.5)
        end.play(t, FIN + 0.02, V((0, GY + 0.15, -NEAR)), 15.0)
        crack.play(t, FIN + 0.02, V((0, GY + 0.15, -NEAR)))

    return step


# 6 -- the dragon rises with the leap and comes down as the strike: a crater of lightning
def fx_dive():
    S = SPEC["Dive"].strikes[0]
    spots = [(0, -FAR + 3), (6.0, -FAR - 1.0), (-5.5, -FAR - 3.0), (-3.5, -FAR + 6.0)]
    d = [dummy(x, z) for x, z in spots]
    c = V((0, GY + 0.15, -15.0))
    up, down = Dragon(20), Dragon(26)
    take = Strike(0.8)
    big = Strike(2.2)
    crack = [Cracks(14, 11.0), Cracks(10, 7.0, 0.3)]
    ringers = [Strike(0.8) for _ in range(8)]
    rim = [ring(0.06, GOLD), ring(0.05, PALE)]
    after = [Strike(0.6) for _ in spots]

    def step(t):
        for o, p in d:
            put(o, at(p), 1.0)
        take.play(t, 0.30, V((0, GY + 0.15, 0)), 8.0)
        p1 = polyline([V((-2.0, GY + 0.5, 1.5)), V((1.8, GY + 3.5, -0.5)), V((-1.2, GY + 7.5, -3.0)), V((1.0, GY + 11.5, -6.5)), V((0, GY + 13.5, -9.5))])
        up.play(p1, p1.length * 1.2 * ramp(t, 0.28, 0.8), 0.8, window(t, 0.28, 0.82, 0.08, 0.1), 0.5)
        p2 = polyline([V((-11.0, GY + 13.0, -3.0)), V((-6.0, GY + 16.0, -9.0)), V((1.0, GY + 14.0, c.z + 1.0)), V((2.0, GY + 8.0, c.z - 1.0)), V((0, GY + 2.2, c.z)), V((-1.5, GY + 0.4, c.z - 4.0))])
        down.play(p2, p2.length * (0.12 + 0.88 * ramp(t, 0.68, S + 0.02)), 1.05, window(t, 0.68, S + 0.4, 0.08, 0.18), 1.0 - 0.5 * ramp(t, S - 0.05, S))
        big.play(t, S, c, 20.0)
        crack[0].play(t, S, c, 0.85)
        crack[1].play(t, S + 0.14, c, 0.6)
        for i, o in enumerate(rim):
            r = (1.0 + 10.0 * ramp(t, S + 0.05 * i, S + 0.28 + 0.05 * i)) * (1 - ramp(t, S + 0.7, S + 1.0)) if t >= S + 0.05 * i else 0.0
            put(o, at(c + V((0, 0.05 * i, 0))), r, 1.0 if r else 0.0, r)
        for i, s_ in enumerate(ringers):
            a = i / 8 * math.tau
            s_.play(t, S + 0.12 + 0.012 * i, c + V((math.cos(a) * 9.0, 0, math.sin(a) * 9.0)), 14.0)
        for i, (x, z) in enumerate(spots):
            after[i].play(t, S + 0.34 + 0.03 * i, V((x, GY + 0.15, z)), 12.0)

    return step


# 7 -- a small dragon slides up the shaft with the left hand and settles round the blade
def fx_mark():
    S = SPEC["Mark"].strikes[0]
    dr = Dragon(14, claws=False, boost=1.2, wave=0.0)
    em = emblem("mark")
    glint = [Fang(2.4, 0.28, BRIGHT), Fang(1.7, 0.2, BRIGHT)]
    zap = [Bolt(0.8) for _ in range(5)]
    rim = ring(0.06, GOLD)

    def step(t):
        tm = min(t, SPEC["Mark"].end)
        grow = 0.15 + 0.85 * ramp(t, 0.18, S + 0.1)
        hand_coil(dr, "Mark", tm, window(t, 0.15, 2.0, 0.12, 0.3), 0.3, 2.6, grow, 3.0, t)
        tip = tip_of("Mark", tm)
        for i, o in enumerate(glint):
            o.play(t, S + 0.05 + 0.05 * i, tip, V((1, 0.2 + i, 0.2)), 0.45)
        for i, b in enumerate(zap):
            a = i * 1.3 + t * 3
            b.play(t, S, S + 0.5, tip, tip + V((math.cos(a) * 1.6, math.sin(a) * 1.6, math.sin(a * 2) * 0.8)), 0.45)
        em(t, S, 2.2)
        r = 3.2 * ramp(t, S, S + 0.25) * (1 - ramp(t, 1.3, 1.6))
        put(rim, at(V((0, GY + 0.12, 0))) @ Matrix.Rotation(t * 2, 4, "Y"), r, 1.0 if r else 0.0, r)

    return step


# 8 -- the butt hits the ground: two dragons spiral out round you and your friends
def fx_banner():
    S = SPEC["Banner"].strikes[0]
    ds = [Dragon(16, claws=False, wave=0.3), Dragon(16, claws=False, wave=0.3)]
    em = emblem("banner")
    hit = Strike(0.9)
    crack = Cracks(9, 6.0)
    rim = [ring(0.05, GOLD), ring(0.04, PALE)]
    paths = [polyline([V((math.cos(k / 8 * math.tau + off) * (1.4 + 0.2 * k), GY + 0.6 + 0.36 * k, math.sin(k / 8 * math.tau + off) * (1.4 + 0.2 * k))) for k in range(17)])
             for off in (0.0, math.pi)]

    def step(t):
        hit.play(t, S, V((1.0, GY + 0.15, -1.0)), 11.0)
        crack.play(t, S, V((1.0, GY + 0.15, -1.0)))
        for dr, path in zip(ds, paths):
            dr.play(path, path.length * 1.15 * ramp(t, S, S + 1.15), 0.55, window(t, S, S + 1.45, 0.08, 0.3), 0.5)
        for i, o in enumerate(rim):
            r = (1 + 13.0 * ramp(t, S + 0.1 * i, S + 0.55 + 0.1 * i)) * (1 - ramp(t, S + 0.8, S + 1.1)) if t >= S + 0.1 * i else 0.0
            put(o, at(V((0, GY + 0.12 + 0.05 * i, 0))), r, 1.0 if r else 0.0, r)
        em(t, S + 0.05, 2.2)

    return step


# 9 -- lightning strikes the raised spear; the great dragon climbs round you and roars above your head
def fx_ascend():
    S = SPEC["Ascend"].strikes[0]
    dr = Dragon(34)
    em = emblem("storm")
    sky = [Strike(1.0), Strike(1.4), Strike(0.8), Strike(0.8), Strike(0.8), Strike(0.8)]
    tipz = [Bolt(1.4) for _ in range(6)]
    crack = Cracks(12, 8.0)
    rim = [ring(0.06, GOLD), ring(0.04, PALE)]
    orbit_ = [Bolt(0.8) for _ in range(8)]
    pts = [V((math.cos(k / 10 * math.tau) * (4.2 - 1.2 * k / 30), GY + 0.3 + 0.31 * k, math.sin(k / 10 * math.tau) * (4.2 - 1.2 * k / 30))) for k in range(31)]
    pts += [V((-2.0, GY + 11.5, -1.5)), V((0.0, GY + 12.6, -4.5))]
    path = polyline(pts)

    def step(t):
        tm = min(t, SPEC["Ascend"].end)
        tip = tip_of("Ascend", tm)
        sky[0].play(t, 0.40, V((0, GY + 0.15, 0)), 20.0)
        for i, b in enumerate(tipz):
            a = i / 6 * math.tau + t * 5
            b.play(t, 0.42 + 0.02 * i, S + 0.3, tip + V((math.cos(a) * 4.0, 9.0, math.sin(a) * 4.0)), tip, 0.7)
        sky[1].play(t, S, V((0, GY + 0.15, 0)), 22.0)
        crack.play(t, S, V((0, GY + 0.15, 0)), 0.8)
        for i, s_ in enumerate(sky[2:]):
            a = i / 4 * math.tau + 0.6
            s_.play(t, S + 0.15 + 0.08 * i, V((math.cos(a) * 7.0, GY + 0.15, math.sin(a) * 7.0)), 14.0)
        dr.play(path, path.length * 1.02 * ramp(t, 0.35, 1.7), 1.15, window(t, 0.35, 2.85, 0.15, 0.45), 0.25 + 0.75 * window(t, 1.55, 2.4, 0.15, 0.3))
        for i, o in enumerate(rim):
            r = (2 + 5.0 * ramp(t, S, S + 0.3) - 1.2 * i) * (1 - ramp(t, 2.6, 3.0)) if t >= S else 0.0
            put(o, at(V((0, GY + 0.12 + 0.05 * i, 0))) @ Matrix.Rotation(t * (1.5 - 3 * i), 4, "Y"), r, 1.0 if r else 0.0, r)
        for i, b in enumerate(orbit_):
            a = i / 8 * math.tau + t * 4
            p = V((math.cos(a) * 2.4, GY + 1.0 + (i % 4) * 1.4, math.sin(a) * 2.4))
            b.play(t, S + 0.2, 3.0, p, p + V((-math.sin(a) * 1.6, 0.8, math.cos(a) * 1.6)), 0.35)
        em(t, S + 0.35, 3.1)

    return step


# 10 -- you become the bolt: a zigzag, ghost bodies, the dragon's tail whipping after you
def fx_step():
    spec = SPEC["Step"]
    dr = Dragon(18, claws=False)
    zig = [Bolt(1.6) for _ in range(5)]
    go, land = Strike(0.7), Strike(0.8)
    pts = [V((0, GY + 3.0, 1.5))] + [V((x, GY + y, z)) for x, y, z in ((1.6, 4.4, -1.6), (-1.4, 5.4, -4.0), (1.3, 4.6, -6.6), (0, 3.0, -9.0), (0, 2.6, -11.5))]
    path = polyline(pts)

    def step(t):
        go.play(t, 0.15, V((0, GY + 0.15, 0)), 9.0)
        prev = V((0, GY + 2.8, 0))
        for i, b in enumerate(zig):
            u = (i + 1) / 5
            p = V(((1.2 if i % 2 else -1.2) * (i < 4), GY + 2.8 + 1.4 * math.sin(math.pi * u), -9.0 * u))
            b.play(t, 0.16 + 0.07 * i, 0.55 + 0.07 * i, prev, p, 0.7)
            prev = p
        dr.play(path, path.length * (0.08 + 0.92 * ramp(t, 0.14, 0.72)), 0.6, window(t, 0.14, 0.95, 0.05, 0.25), 0.4)
        land.play(t, 0.62, V((0, GY + 0.15, -9.0)), 11.0)

    return step


# 11 -- the rotor draws lightning and the dragon coils a wall round you for as long as you guard
def fx_guard():
    S = SPEC["Guard"].strikes[0]
    dr = Dragon(34, wave=0.25)
    disc = [ring(0.1, GOLD), ring(0.07, PALE)]
    zap = [Bolt(1.0) for _ in range(12)]
    rim = ring(0.07, GOLD)
    start = Strike(0.9)
    pts = [V((math.cos(k / 12 * math.tau) * 4.0, GY + 1.3 + 1.7 * (k / 36) + 0.5 * math.sin(k / 12 * math.tau * 2), math.sin(k / 12 * math.tau) * 4.0)) for k in range(61)]
    path = polyline(pts)

    def step(t):
        v = window(t, S - 0.05, 2.4, 0.1, 0.3)
        start.play(t, S, V((0, GY + 0.15, 0)), 11.0)
        c = V((0, GY + 3.4, -2.3))
        for i, o in enumerate(disc):
            r = (2.5 - 0.7 * i) * v
            put(o, along(c, FW, t * (14 - 28 * i)), r, min(r, 1.0), r)
        for i, b in enumerate(zap):
            born = S + 0.16 * i
            a = i * 2.4
            b.play(t, born, born + 0.2, c, c + V((math.cos(a) * 2.8, math.sin(a) * 2.8, -0.2)), 0.5)
        dr.play(path, path.length * (0.1 + 0.9 * ramp(t, 0.15, 2.5)), 0.82, v, 0.5)
        r = 4.2 * ramp(t, S, S + 0.25) * (1 - ramp(t, 2.2, 2.6))
        put(rim, at(V((0, GY + 0.12, 0))) @ Matrix.Rotation(-t * 2.5, 4, "Y"), r, 1.0 if r else 0.0, r)

    return step


FX = {"Basic": fx_basic, "Lunge": fx_lunge, "Circle": fx_circle, "Nail": fx_nail, "Fangs": fx_fangs, "Coil": fx_coil, "Dive": fx_dive,
      "Mark": fx_mark, "Banner": fx_banner, "Ascend": fx_ascend, "Step": fx_step, "Guard": fx_guard}
ONLY = set(filter(None, os.environ.get("TD_ONLY", "").split(",")))
SPANS = {}
for sid, _ in LIST:
    a = int(round(START[sid] * FPS))
    b = int(round((START[sid] + BLOCKS[sid]) * FPS))
    SPANS[sid] = (a, b - 1)
    C.start, C.frame = a, a
    before = set(o.name for o in coll.objects)
    if ONLY and sid not in ONLY:  # quick rebuild while fixing: effects of the listed moves only
        continue
    step = FX[sid]()
    for f in range(a, b):
        C.frame = f
        step((f - a) / FPS)
    for o in coll.objects:
        if o.name not in before and o.type == "MESH":
            o.hide_viewport = o.hide_render = True
            o.keyframe_insert("hide_viewport", frame=b)
            o.keyframe_insert("hide_render", frame=b)


# ------------------------------------------------------------------------------------------ ghost bodies (the dashes)
def glass(name, rgb, alpha):
    m = mat(name, rgb, 1.0)
    m.diffuse_color = (*rgb, alpha)
    return m


GHOST = glass("TD_Ghost", (1.0, 0.55, 0.02), 0.33)


def afterimage(sid, when, life):
    f = int(round((START[sid] + when) * FPS))
    f1 = f + max(2, int(round(life * FPS)))
    scn.frame_set(f)
    bpy.context.view_layer.update()
    for o, M in [(o, o.matrix_world.copy()) for o in CHARACTER if not o.hide_viewport]:
        c = bpy.data.objects.new("TD_After", o.data)
        coll.objects.link(c)
        c.matrix_world = M
        for slot in c.material_slots:
            slot.link = "OBJECT"
            slot.material = GHOST
        for frame_, hide in ((0, True), (f, False), (f1, True)):
            c.hide_viewport = c.hide_render = hide
            c.keyframe_insert("hide_viewport", frame=frame_)
            c.keyframe_insert("hide_render", frame=frame_)


for when in (0.1, 0.16, 0.22):
    afterimage("Lunge", when, 0.28)
for when in (0.18, 0.28, 0.38, 0.48):
    afterimage("Step", when, 0.25)
for when in (0.82, 0.9):
    afterimage("Dive", when, 0.22)

# ============================================================================================ floor, cameras, panel
scn.timeline_markers.clear()
for sid, label in LIST:
    scn.timeline_markers.new(label, frame=SPANS[sid][0])
me = bpy.data.meshes.new("TD_Floor")
me.from_pydata([tuple(PB @ V(p)) for p in ((-34, 0, 34), (34, 0, 34), (34, 0, -46), (-34, 0, -46))], [], [(0, 1, 2, 3)])
me.materials.append(mat("TD_Ground", (0.15, 0.16, 0.2), 1.0))
floor_ob = bpy.data.objects.new("TD_Floor", me)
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
    ("side", "near"): camera("TDA_SideNear", p0 + side * 27 + fwd * 4 + up * 10, p0 + fwd * 3.5 + up * 4.5, 40),
    ("game", "near"): camera("TDA_GameNear", p0 - fwd * 9 + side * 18 + up * 13, p0 + fwd * 4.0 + up * 3.5, 38),
    ("side", "dash"): camera("TDA_SideDash", p0 + fwd * 9 + side * 44 + up * 15, p0 + fwd * 9 + up * 6.0, 35),
    ("game", "dash"): camera("TDA_GameDash", p0 - fwd * 8 + side * 29 + up * 20, p0 + fwd * 9 + up * 3.0, 36),
    ("side", "wide"): camera("TDA_SideWide", p0 + side * 54 + up * 27, p0 + up * 4.0, 38),
    ("game", "wide"): camera("TDA_GameWide", p0 - fwd * 22 + side * 26 + up * 27, p0 + fwd * 1 + up * 2.5, 38),
}
SIZE = {"Basic": "near", "Lunge": "dash", "Circle": "wide", "Nail": "near", "Fangs": "dash", "Coil": "near", "Dive": "dash",
        "Mark": "near", "Banner": "wide", "Ascend": "wide", "Step": "dash", "Guard": "near"}
STATE = {"view": "game", "sid": "Basic"}


def use_camera():
    s = bpy.data.scenes["Idle_SpearDragon"]
    s.camera = CAMS[(STATE["view"], SIZE[STATE["sid"]])]
    for _, con in EMBLEMS:
        con.target = s.camera


use_camera()
scn.sync_mode = "FRAME_DROP"


def setup_view():
    for area in bpy.context.window_manager.windows[0].screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.shading.type = "SOLID"
            sp.shading.light = "FLAT"
            sp.shading.color_type = "MATERIAL"
            sp.shading.background_type = "VIEWPORT"
            sp.shading.background_color = (0.16, 0.19, 0.27)
            sp.overlay.show_overlays = False
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 28
            sp.region_3d.view_camera_offset = (0.0, 0.0)
            sp.show_region_ui = True
            area.tag_redraw()


class TDS_OT_play(bpy.types.Operator):
    bl_idname = "speardragon.play"
    bl_label = "Play"
    sid: bpy.props.StringProperty(default="")
    slow: bpy.props.BoolProperty(default=False)
    cam: bpy.props.StringProperty(default="")

    def execute(self, context):
        s = bpy.data.scenes["Idle_SpearDragon"]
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


class TDS_PT_panel(bpy.types.Panel):
    bl_label = "Spear: thunder dragon"
    bl_idname = "TDS_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "SpearDragon"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 1.2
        for sid, label in LIST:
            if sid in ("Lunge", "Mark", "Step"):
                col.separator()
            row = col.row(align=True)
            op = row.operator("speardragon.play", text=label, icon="PLAY")
            op.sid, op.slow, op.cam = sid, False, ""
            sub = row.row(align=True)
            sub.scale_x = 0.5
            op = sub.operator("speardragon.play", text="1/3")
            op.sid, op.slow, op.cam = sid, True, ""
        col.separator()
        row = col.row(align=True)
        for text, cam in (("Side view", "side"), ("Game view", "game")):
            op = row.operator("speardragon.play", text=text, icon="CAMERA_DATA")
            op.sid, op.slow, op.cam = "", False, cam
        self.layout.label(text="Space = pause")


for cls in (TDS_OT_play, TDS_PT_panel):
    old_cls = getattr(bpy.types, cls.__name__, None)
    if old_cls:
        bpy.utils.unregister_class(old_cls)
    bpy.utils.register_class(cls)
for other in ("BR_PT_panel", "SRW_PT_panel", "STW_PT_panel", "DGW_PT_panel"):
    if hasattr(bpy.types, other):
        bpy.utils.unregister_class(getattr(bpy.types, other))
setup_view()
for area in bpy.context.window_manager.windows[0].screen.areas:
    if area.type == "VIEW_3D":
        for region in area.regions:
            if region.type == "UI":
                try:
                    region.active_panel_category = "SpearDragon"
                except (AttributeError, TypeError):
                    pass
scn.frame_start, scn.frame_end = SPANS["Basic"]
scn.frame_set(SPANS["Basic"][0])
print("[SPEAR DRAGON] objects", len(coll.objects), "| IK warnings:", WARN or "none")
print("[SPEAR DRAGON] shaft inside body (frames):", PEN or "none")
print("[SPEAR DRAGON] spans", SPANS)
